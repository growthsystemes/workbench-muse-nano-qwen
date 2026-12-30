"""Frozen, time-boxed WorkBench comparison. The only generation limit is the server's."""
import collections
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import asdict
from hashlib import sha256
import json
import math
import multiprocessing
import os
from pathlib import Path
import random
import sys
import time
import signal
import window

ISOLATED = False

ROOT = Path(os.environ.get('HARNESS_ROOT', Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(ROOT / 'benchmarks/qwen_swarm'))
import benchmark as b
import research as r
from research_workbench import WorkbenchLimits, sandbox

VERSION = 'wb2h-v1'
MODELS = {'muse': b.GLIMMER, 'nano': b.NANO, 'qwen': b.MODEL}
SEEDS = (42, 1051, 2077, 3191, 4211, 5381)
PROFILES = ('high', 'light')
SYSTEM = b.SYSTEM + ' ' + b.GLIMMER_DIRECTIVES
SAMPLING = dict(temperature=1.0, top_p=0.95, top_k=64, stream=False)
WORKERS = 15
EXPECTED = 'a92845ccc09514f2d3c7f4e47960a4f12bff832f9aae0b9533f10a9c0d19a3cd'


def prepare(cache):
    cases = r.data.load(cache, 'workbench', 'holdout', None, 42, case_limit=530)
    digest = sha256()
    groups = collections.defaultdict(list)
    for c in cases:
        digest.update(json.dumps(asdict(c), sort_keys=True).encode() + b'\n')
        groups[r.group_id(c)].append(c.id)
    if digest.hexdigest() != EXPECTED or len(groups) != 53 or any(len(g) != 10 for g in groups.values()):
        raise ValueError('WorkBench holdout changed')
    rng = random.Random(20261225)
    for group in groups.values():
        rng.shuffle(group)
    schedule = []
    for repeat, seed in enumerate(SEEDS):
        for index in range(10):
            keys = sorted(groups)
            rng.shuffle(keys)
            for i, group in enumerate(keys):
                pair = PROFILES if (i + index + repeat) % 2 == 0 else PROFILES[::-1]
                for profile in pair:
                    schedule.append(dict(id=len(schedule), block=10*repeat+index, case=groups[group][index],
                                         seed=seed, profile=profile))
    return {c.id:c for c in cases},schedule


def payload(model,profile,prompt,seed):
    return dict(model=model, messages=[dict(role='system',content=SYSTEM),dict(role='user',content=prompt)],
                seed=seed, **SAMPLING, **b.reasoning_controls(model,profile=='high'))


class StopRun(Exception):
    pass


def identity(url,model):
    entries = b.request_json(url+'/models',None,None,15)['data']
    entry = next((e for e in entries if e['id']==model),None)
    roots = {model}
    if model == 'Qwen/Qwen4-35B-A3B':
        roots.add('Qwen/Qwen4-35B-A3B-FP8')
    if not entry or entry.get('root') not in roots:
        raise StopRun('Unexpected model root for requested model')
    return {k:entry.get(k) for k in ('id','root','max_model_len')}


def call(profile,prompt,cap,seed):
    if not math.isinf(cap):
        raise StopRun('Unexpected harness cap')
    body = payload(MODEL,profile,prompt,seed)
    start = time.time()
    clock = time.monotonic()
    remaining = min(END-clock, TASK_END-clock) if ISOLATED else DEADLINE-start
    if ISOLATED and TASK_END <= clock+1:
        raise TimeoutError('Task limit')
    if remaining <= 1:
        raise StopRun('clock')
    url = URL+'/chat/completions'
    reply = (window.stream(url, body, remaining, EVENT, clock) if ISOLATED and STREAM
             else b.request_json(url,body,None,remaining))
    if reply.get('model') != MODEL or reply.get('system_fingerprint') != FP:
        raise StopRun('Model or server fingerprint changed')
    choice,usage = reply['choices'][0],reply['usage']
    msg = choice['message']
    meta = dict(input_tokens=usage['prompt_tokens'],output_tokens=usage['completion_tokens'],
                cached_input_tokens=(usage.get('prompt_tokens_details') or {}).get('cached_tokens'),
                reasoning_tokens=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens'),
                model_ms=round((time.monotonic()-clock)*1000),started_at=start,request_seed=seed,
                finish=choice['finish_reason'],prompt_sha256=sha256(json.dumps(body['messages'],sort_keys=True).encode()).hexdigest())
    return msg.get('content') or '',meta


def trial(item, submitted=None):
    global TASK_END
    clock = time.monotonic()
    timings = dict(queueMs=(clock-submitted)*1000 if submitted else 0, modelMs=0, toolsMs=0)
    events = []
    def task_timeout(*_):
        raise TimeoutError('Task limit')
    def measured(prompt, cap, seed):
        global EVENT
        turn = len(events)+1
        EVENT = dict(requestId=f"{RUN_ID}-{item['id']}-{turn}", trialId=item['id'], turn=turn, attempt=1,
                     started=window.utc(), firstTokenMs=None, firstVisibleMs=None, error=None,
                     inputs=None, cached=None, output=None, reasoning=None)
        events.append(EVENT)
        before = time.monotonic()
        try:
            # Socket timeouts alone do not bound the duration of a live stream.
            signal.signal(signal.SIGALRM, task_timeout)
            signal.setitimer(signal.ITIMER_REAL, max(.001, TASK_END-time.monotonic()))
            text, meta = call(item['profile'], prompt, cap, seed)
            EVENT.update(inputs=meta['input_tokens'], cached=meta['cached_input_tokens'],
                         output=meta['output_tokens'], reasoning=meta['reasoning_tokens'], finish=meta['finish'])
            return text, meta
        except Exception as exc:
            EVENT['error'] = 'timeout' if isinstance(exc, TimeoutError) or time.monotonic() >= TASK_END else type(exc).__name__
            raise
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            elapsed = (time.monotonic()-before)*1000
            timings['modelMs'] += elapsed
            EVENT.update(ended=window.utc(), elapsedMs=elapsed)
            window.log_event(DEST, EVENT)
    if ISOLATED:
        TASK_END = clock + TASK_SECONDS
        original = WORK.dispatch
        def dispatch(tool):
            before = time.monotonic()
            try:
                return original(tool)
            finally:
                timings['toolsMs'] += (time.monotonic()-before)*1000
        WORK.dispatch = dispatch
    case = CASES[item['case']]
    start = time.time()
    def complete(prompt,cap,seed):
        return call(item['profile'],prompt,cap,seed)
    try:
        row = r.evaluate(case,'workbench','solo',item['seed'],math.inf,measured if ISOLATED else complete,WORK,
                         workbench_limits=WorkbenchLimits(agent_turns=20,turn_tokens=math.inf))
    finally:
        if ISOLATED:
            WORK.dispatch = original
    if ISOLATED and any(e['error'] == 'StopRun' for e in events):
        raise StopRun('Identity or deadline changed')
    # The harness stops its timer before replaying the judge.
    timings['totalMs'] = row['ms'] + timings['queueMs']
    timings['startMonotonic'] = clock
    timings['endMonotonic'] = time.monotonic()
    steps = row['steps']
    answer = row['answer'] or {}
    metrics = row['metrics']
    names = [(s.get('tool_call') or {}).get('name') for s in steps if s.get('tool_call')]
    names = [name if name in WORK.tools else "unknown" for name in names if isinstance(name,str)]
    # Only compact metrics and tool names leave the worker. Never export model reasoning.
    return dict(**item, timings=timings, timeout=any(e['error']=='timeout' for e in events),group=row['group'],family=row['family'],expected=len(case.gold['actions']),
                ok=row['correct'],error=row['error'],error_type=row['error_detail'],ms=row['ms'],start=start,
                end=time.time(),terminal=bool(metrics.get('terminal')),state=bool(metrics.get('state_matches')),
                side_effect=bool(metrics.get('side_effects')),stop=answer.get('stop_reason'),
                tools=names,writes=sum(n in WORK.write_tools for n in names),
                format_errors=sum(bool(s.get('format_error')) for s in steps),
                cuts=sum(s.get('finish')=='length' for s in steps),calls=len(events) if ISOLATED else len(steps),
                measured_inputs=sum(e['inputs'] is not None for e in events) if ISOLATED else len(steps),
                measured_output=sum(e['output'] is not None for e in events) if ISOLATED else len(steps),
                measured_cached=sum(s.get('cached_input_tokens') is not None for s in steps),
                output=sum(s.get('output_tokens',0) for s in steps),inputs=sum(s.get('input_tokens',0) for s in steps),
                cached=sum(s.get('cached_input_tokens') or 0 for s in steps),
                reasoning=sum(s.get('reasoning_tokens') or 0 for s in steps),
                measured_reasoning=sum(s.get('reasoning_tokens') is not None for s in steps),
                peak=max((s.get('output_tokens',0) for s in steps),default=0),
                first_prompt=steps[0].get('prompt_sha256') if steps else None)


def save(path,data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
    tmp.replace(path)


def isolated():
    global ISOLATED, MODEL, URL, FP, WORK, CASES, END, TASK_SECONDS, DEST, STREAM, RUN_ID
    from report import summarize
    ISOLATED = True
    env = os.environ
    target, profile, RUN_ID = env['TARGET'], env['PROFILE'], env['RUN_ID']
    if not RUN_ID or Path(RUN_ID).name != RUN_ID or RUN_ID in ('.','..'):
        raise ValueError('Invalid RUN_ID')
    workers = int(env.get('WORKERS', '15'))
    passes = int(env.get('PASSES', '1'))
    seeds = [int(x) for x in env.get('SEEDS', '42').split(',')]
    safety = int(env.get('SAFETY_SECONDS', '86400'))
    TASK_SECONDS = int(env.get('TASK_SECONDS', '3600'))
    load = env.get('SERIES', 'quality') == 'load'
    STREAM = env.get('STREAM', '0') == '1'
    if workers not in window.LEVELS or min(safety,TASK_SECONDS) <= 0 or (not load and (workers>15 or STREAM)):
        raise ValueError('Invalid limits')
    if target == 'qwen' and not isinstance(SYSTEM, dict):
        raise ValueError('Use qwen/campagne.py')
    MODEL = MODELS[target]
    URL = env['URL'].rstrip('/')
    if env.get('SERIES','quality') not in ('quality','load') or env.get('STREAM','0') not in ('0','1'):
        raise ValueError('Invalid SERIES or STREAM')
    metadata = json.loads(Path(env['BENCH_METADATA']).read_text())
    for key in ('revision','quantization','tokenizer','chatTemplate','engine','speculative',
                'cache','gpu','memoryMiB','powerLimitW','driver','reservedMiB'):
        if key not in metadata or metadata[key] is None or metadata[key] == '':
            raise ValueError('Missing metadata: '+key)
    if target != 'qwen' and isinstance(SYSTEM, dict):
        raise ValueError('Qwen settings on a different model')
    cache = Path(env.get('CACHE_DIR', '/work/cache')).resolve()
    CASES, full = prepare(cache)
    encode = lambda v: json.dumps(v,sort_keys=True,separators=(',',':')).encode()
    if sha256(encode(full)).hexdigest() != Path(__file__).with_name('schedule.sha256').read_text().strip():
        raise StopRun('Schedule mismatch')
    schedule = window.isolate(full, profile, seeds, passes)
    DEST = Path(env.get('RESULTS_DIR','/runs')).resolve()/RUN_ID
    DEST.mkdir(parents=True, exist_ok=False)
    digest = sha256(encode(schedule)).hexdigest()
    (DEST/'schedule.json').write_bytes(encode(schedule))
    (DEST/'schedule.sha256').write_text(digest+'\n')
    (DEST/'requests.jsonl').touch()
    server = identity(URL,MODEL)
    meter = window.Window(DEST, env['BENCH_SAMPLE'])
    common = dict(version=window.VERSION, campaignId=RUN_ID, windowId=RUN_ID+'-gpu',
                  target=target, profile=profile, workers=workers, planned=len(schedule),
                  series='load' if load else 'quality', passes=passes, seeds=seeds[:passes], stream=STREAM)
    manifest = dict(**common, model=MODEL, server=server, metadata=metadata, schedule=digest,
                    bundle=env['ASSETS_SHA'], selection=EXPECTED, sampling=SAMPLING, system=SYSTEM,
                    controls=b.reasoning_controls(MODEL,profile=='high'), turns=20, taskSeconds=TASK_SECONDS,
                    safetySeconds=safety, warmup='one-ready-42')
    save(DEST/'manifest.json',manifest)
    results, pending = [], {}
    reason, cursor, peak = 'incomplete', 0, 0
    def interrupt(*_):
        raise KeyboardInterrupt
    previous_signal = signal.signal(signal.SIGTERM, interrupt)
    def state():
        done = {t['id'] for t in results}
        return dict(**common, reason=reason, dispatched=cursor, completed=len(results), peak=peak,
                    interrupted=cursor-len(done), unfinished=[t['id'] for t in schedule if t['id'] not in done])
    save(DEST/'status.json',state())
    try:
        initial = window.snapshot(meter.command)
        if initial['requetes_en_cours'] or initial['requetes_en_attente']:
            raise StopRun('Server busy before warm-up')
        probe = b.request_json(URL+'/chat/completions',payload(MODEL,profile,'Return FINAL: "ready".',42),None,120)
        FP = probe.get('system_fingerprint')
        if not FP or probe.get('model') != MODEL or probe['choices'][0]['finish_reason'] != 'stop':
            raise StopRun('Warm-up failed')
        with sandbox(r.data.dataset_dir(cache,'workbench')) as WORK, (DEST/'trials.jsonl').open('x') as out:
            pool = ProcessPoolExecutor(workers,mp_context=multiprocessing.get_context('fork'))
            try:
                first = meter.record(drain=True)
                END = meter.start + safety
                manifest.update(fp=FP, started=first['utc'])
                save(DEST/'manifest.json', manifest)
                check = meter.start + 15
                while cursor<len(schedule) or pending:
                    now = time.monotonic()
                    if now >= END:
                        raise StopRun('Safety timeout')
                    if now >= check:
                        if identity(URL,MODEL) != server:
                            raise StopRun('Server changed')
                        meter.record()
                        check = now+15
                    while cursor<len(schedule) and len(pending)<workers:
                        item = schedule[cursor]
                        pending[pool.submit(trial,item,time.monotonic())] = item['id']
                        cursor += 1
                    finished,_ = wait(pending,timeout=min(1,END-now),return_when=FIRST_COMPLETED)
                    for future in finished:
                        result = future.result()
                        if pending.pop(future) != result['id']:
                            raise StopRun('Invalid trial')
                        print(json.dumps(result,allow_nan=False),file=out,flush=True)
                        results.append(result)
                    if sum(t['error'] for t in results[-30:]) >= 5:
                        raise StopRun('Transport errors')
                last = meter.record(drain=True)
                if time.monotonic() > END or identity(URL, MODEL) != server:
                    raise StopRun('Invalid end of window')
                gap = last['tokens_generes']-first['tokens_generes']-sum(t['output'] for t in results)
                requests = last['requetes']-first['requetes']-sum(t['calls'] for t in results)
                save(DEST/'serveur.json',dict(start=first,end=last,tokenGap=gap,requestGap=requests))
                active = 0
                for _,change in sorted([(t['timings']['startMonotonic'],1) for t in results]+[(t['timings']['endMonotonic'],-1) for t in results]):
                    active += change
                    peak = max(active,peak)
                reason = 'counter-mismatch' if gap or requests else 'schedule_complete'
            finally:
                if pending:
                    for proc in list(pool._processes.values()):
                        if proc.is_alive(): proc.terminate()
                pool.shutdown(wait=True,cancel_futures=True)
    except BaseException as exc:
        reason = str(exc) if isinstance(exc, StopRun) else type(exc).__name__
        raise
    finally:
        signal.signal(signal.SIGTERM, previous_signal)
        final = state()
        if meter.rows:
            final.update(started=meter.rows[0]['utc'],ended=meter.rows[-1]['utc'],elapsed=meter.rows[-1]['seconde'])
        save(DEST/'status.json', final)
        save(DEST/'manifest.json', dict(manifest, **final))
        save(DEST/'summary.json',summarize(results,(profile,)))
    if reason != 'schedule_complete':
        raise StopRun(reason)


def run():
    if os.environ.get('PROFILE'):
        return isolated()
    if any(k in os.environ for k in ('BENCH_SAMPLE', 'BENCH_LEASE', 'BENCH_METADATA')):
        raise ValueError('Missing PROFILE for isolated campaign')
    global MODEL,URL,FP,WORK,CASES,DEADLINE
    started=time.time()
    DEADLINE=started+7020
    model_key=os.environ['TARGET']
    MODEL=MODELS[model_key]
    URL=os.environ['URL'].rstrip('/')
    cache=Path('/work/cache')
    dest=Path('/runs')/os.environ['RUN_ID']
    dest.mkdir(exist_ok=False)
    CASES,schedule=prepare(cache)
    manifest=json.dumps(schedule,sort_keys=True,separators=(',',':')).encode()
    if sha256(manifest).hexdigest() != Path(__file__).with_name('schedule.sha256').read_text().strip():
        raise StopRun('Schedule mismatch')
    server=identity(URL,MODEL)
    probe=b.request_json(URL+'/chat/completions',payload(MODEL,'light','Return FINAL: "ready".',42),None,120)
    FP=probe.get('system_fingerprint')
    if probe.get('model')!=MODEL or not FP or probe['choices'][0]['finish_reason']!='stop':
        raise StopRun('Failed uncapped preflight')
    sources=r.data.fingerprint(cache,'workbench')
    info=dict(version=VERSION,model=MODEL,server=server,fp=FP,started=started,deadline=DEADLINE,
              bundle=os.environ['ASSETS_SHA'],data=sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest(),
              schedule=sha256(manifest).hexdigest(),selection=EXPECTED,sampling=SAMPLING,system=SYSTEM,workers=WORKERS,
              profiles={p:b.reasoning_controls(MODEL,p=='high') for p in PROFILES},turns=20)
    save(dest/'manifest.json',info)
    print('MANIFEST',json.dumps(info),flush=True)
    (dest/'schedule.json').write_bytes(manifest)
    results=[]
    pending={}
    reason='schedule_complete'
    check=0
    cursor=0
    with sandbox(r.data.dataset_dir(cache,'workbench')) as WORK, (dest/'trials.jsonl').open('x') as out:
        pool=ProcessPoolExecutor(WORKERS,mp_context=multiprocessing.get_context('fork'))
        try:
            while True:
                now=time.time()
                if now>=DEADLINE:
                    reason='time'
                    break
                if now>=check:
                    if identity(URL,MODEL)!=server:
                        raise StopRun('Server changed')
                    check=now+60
                    print('PROGRESS',round(now-started),len(results),cursor,flush=True)
                while len(pending)<WORKERS and cursor<len(schedule) and time.time()<DEADLINE-105:
                    pending[pool.submit(trial,schedule[cursor])]=cursor
                    cursor+=1
                if not pending:
                    if cursor<len(schedule): reason='time'
                    break
                done,_=wait(pending,timeout=5,return_when=FIRST_COMPLETED)
                for future in done:
                    result=future.result()
                    pending.pop(future)
                    if result['end']>DEADLINE: continue
                    line=json.dumps(result,allow_nan=False,separators=(',',':'))
                    print(line,file=out,flush=True)
                    print('TRIAL',line,flush=True)
                    results.append(result)
                if sum(t['error'] for t in results[-30:])>=5:
                    raise StopRun('Transport errors')
        except StopRun as e:
            reason=str(e)
        finally:
            # Close ongoing HTTP requests at the wall deadline, without waiting on long generations.
            for proc in list(pool._processes.values()):
                if proc.is_alive(): proc.terminate()
            pool.shutdown(wait=True,cancel_futures=True)
    state=dict(reason=reason,elapsed=round(time.time()-started),dispatched=cursor,completed=len(results),
               unfinished=sorted(set(range(cursor))-{t['id'] for t in results}))
    save(dest/'status.json',state)
    print('STATUS',json.dumps(state),flush=True)
    from report import summarize
    summary=summarize(results)
    save(dest/'summary.json',summary)
    print('SUMMARY',json.dumps(summary),flush=True)
    if reason not in ('time','clock','schedule_complete'):
        raise SystemExit(1)


if __name__=='__main__':
    run()
