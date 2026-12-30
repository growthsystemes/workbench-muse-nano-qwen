"""Private telemetry for wb-isolated-v2. No prompts, text or reasoning logged."""
import csv
import json
import math
import subprocess
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen

VERSION = 'wb-isolated-v2'
LEVELS = (1, 5, 10, 15, 25, 50, 100)
FIELDS = ('energie_j', 'puissance_w', 'tokens_generes', 'tokens_entree', 'requetes',
          'requetes_en_cours', 'requetes_en_attente', 'memoire_mio', 'memoire_reservee_mio', 'cache_kv_pct')


def utc():
    return datetime.now(timezone.utc).isoformat()


def isolate(schedule, profile, seeds, passes):
    if profile not in ('light', 'high') or not 1 <= passes <= len(seeds):
        raise ValueError('Check PROFILE, SEEDS and PASSES')
    selected = [dict(t, seed=seeds[t['block']//10]) for t in schedule
                if t['profile'] == profile and t['block'] < 10*passes]
    if len(selected) != 530*passes:
        raise ValueError('Incomplete schedule')
    return selected


def snapshot(command):
    raw = json.loads(subprocess.check_output([command], timeout=10))
    if raw.get('exclusive') is not True:
        raise ValueError('Dedicated window not confirmed')
    sample = {key: float(raw[key]) for key in FIELDS}
    if not all(math.isfinite(x) and x >= 0 for x in sample.values()):
        raise ValueError('Invalid telemetry')
    return sample


class Window:
    def __init__(self, path, command):
        self.command = command
        self.path = path
        self.start = None
        self.rows = []

    def record(self, drain=False):
        until = time.monotonic() + 120
        while True:
            sample = snapshot(self.command)
            now = time.monotonic()
            if not drain or not (sample['requetes_en_cours'] or sample['requetes_en_attente']):
                break
            if now >= until:
                raise TimeoutError('Queue did not drain')
            time.sleep(1)
        if self.start is None:
            self.start = now
        row = dict(utc=utc(), seconde=now-self.start, **sample)
        with (self.path/'gpu.csv').open('a') as f:
            writer = csv.DictWriter(f, fieldnames=row)
            if not self.rows:
                writer.writeheader()
            writer.writerow(row)
        self.rows.append(row)
        return row


def stream(url, body, remaining, event, start):
    """Streaming is opt-in for load tests only. Never persist chunk contents."""
    data = json.dumps(dict(body, stream=True, stream_options={'include_usage': True})).encode()
    request = Request(url, data=data, headers={'Content-Type': 'application/json', 'X-Request-Id': event['requestId']})
    text, usage, finish = [], None, None
    with urlopen(request, timeout=remaining) as response:
        for line in response:
            if not line.startswith(b'data:'):
                continue
            if line[5:].strip() == b'[DONE]':
                break
            chunk = json.loads(line[5:])
            usage = chunk.get('usage') or usage
            for choice in chunk['choices']:
                delta = choice.get('delta') or {}
                elapsed = (time.monotonic()-start)*1000
                content = delta.get('content')
                if content or delta.get('reasoning') or delta.get('reasoning_content'):
                    if event['firstTokenMs'] is None:
                        event['firstTokenMs'] = elapsed
                if content:
                    if event['firstVisibleMs'] is None:
                        event['firstVisibleMs'] = elapsed
                    text.append(content)
                finish = choice.get('finish_reason') or finish
        else:
            raise ValueError('Incomplete stream')
    if not usage or not finish:
        raise ValueError('Missing stream metrics')
    return dict(model=chunk['model'], system_fingerprint=chunk.get('system_fingerprint'), usage=usage,
                choices=[dict(message=dict(content=''.join(text)), finish_reason=finish)])


def log_event(dest, event):
    # One short append per call, shared between forked workers on the local filesystem.
    with (dest/'requests.jsonl').open('ab', buffering=0) as f:
        f.write((json.dumps(event, allow_nan=False)+'\n').encode())
