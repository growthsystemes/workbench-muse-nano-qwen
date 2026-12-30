"""Build the public aggregate from matched trials. Never serialize a raw record."""
import argparse
import csv
import hashlib
import itertools
import json
import sys
from statistics import median
from collections import Counter, defaultdict
from pathlib import Path

import complements
import energie

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'protocol'))
from report import complete_blocks, score, latency
import window
from datetime import date, datetime

NAMES = {'muse': 'Muse Glimmer 1.5 30B', 'nano': 'Mistral 5 Nano', 'qwen': 'Qwen 4 35B'}
DOMAINS = dict(multi_domain=190, calendar=90, email=70, customer_relationship_manager=70,
               analytics=70, project_management=40)
OUT = ROOT / 'results/site-benchmarks.json'


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def schedule():
    raw = (ROOT / 'data/schedule.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == (ROOT / 'protocol/schedule.sha256').read_text().strip(),
            'Schedule mismatch')
    return {t['id']: t for t in json.loads(raw)}


def verify_trials(rows, plan):
    require(len(rows) == len({t['id'] for t in rows}), 'Duplicate ID')
    for t in rows:
        require(t['id'] in plan and all(t[k] == v for k, v in plan[t['id']].items()), 'Unexpected trial')
        require(t['ok'] == (t['state'] and t['terminal'] and not t['error']), 'Inconsistent verdict')
        require(t['ms'] >= 0 and not t.get('censored'), 'Missing duration')


def matched(rows):
    index = {(t['case'], t['seed']): t for t in rows}
    require(len(rows) == len(index) == 530 and {t['seed'] for t in rows} == {42}, 'Incomplete or duplicate lot')
    require(Counter(t['family'] for t in rows) == DOMAINS, 'Unexpected domain counts')
    groups = Counter((t['group'], t['family']) for t in rows)
    require(len(groups) == len({g for g, _ in groups}) == 53 and set(groups.values()) == {10}, 'Bad templates')
    require(complete_blocks(rows, (rows[0]['profile'],)) == 10, 'Incomplete blocks')
    return index


def duel(a, b, x, y):
    require(x.keys() == y.keys(), 'Mismatched trials')
    delta, family, counts = defaultdict(int), {}, Counter()
    for key, t in x.items():
        other = y[key]
        g = t['group']
        require((g, t['family']) == (other['group'], other['family']), 'Template mismatch')
        family[g] = t['family']
        delta[g] += t['ok'] - other['ok']
        counts[t['ok'], other['ok']] += 1
    return dict(a=a, b=b, n=len(x), onlyA=counts[True, False], onlyB=counts[False, True],
                both=counts[True, True], neither=counts[False, False],
                interval95=complements.bootstrap(delta, family, raw=True))


def configuration(model, profile, rows, energy):
    mode = {'high': 'on', 'light': 'off'}[profile] if model == 'qwen' else profile
    s = score(rows)
    deadlines = {str(d*1000): sum(t['ok'] and t['ms'] <= d*1000 for t in rows) for d in complements.SECONDS}
    return dict(id=f'{model}-{mode}', model=model, name=NAMES[model], mode=mode, n=s['n'],
                successes=s['correct'], wrongChanges=s['side_effects'], technicalErrors=s['technical'],
                noResponse=s['no_terminal'], timeouts=s['timeouts'], censored=s['censored'],
                latencyMs=s['latencyMs'], successLatencyMs=s['successLatencyMs'],
                successesByDeadlineMs=deadlines, byDomain=s['byDomain'], outputTokens=s['totals']['output'],
                calls=s['calls'], inputTokens=s['totals']['inputs'], cachedTokens=s['totals']['cached'],
                reasoningTokens=s['totals']['reasoning'], coverage=s['coverage'],
                coverageReason='cache-coverage-unknown' if s['coverage']['cached'] is None else (
                    'partial-usage' if any(x != 1 for x in s['coverage'].values()) else None),
                energy=energy)


def campaign(configs, pairs, windows, *, isolated=False, measured='2026-12-25', published='2026-12-26'):
    version = 'wb-isolated-v2' if isolated else 'wb2h-v1'
    return dict(schemaVersion=1, campaignId=f'{version}-{measured}', measured=measured, published=published,
                benchmark='WorkBench', version=version, gpu='NVIDIA RTX PRO 6000 Blackwell', powerLimitW=450,
                workers=15, tasks=530, repetitions=1, qualityScope='matched-530',
                configurations=configs, modelEnergy=windows,
                duels=[duel(a, b, pairs[a], pairs[b]) for a, b in itertools.combinations(pairs, 2)],
                loadPoints=None, loadReason='single-concurrency',
                tariff=dict(eurPerKWh=0.1624, date='2026-08',
                            source='https://entreprises.selectra.info/energie/fournisseurs/edf/tarifs-bleu-professionnel'))


def historical():
    plan = schedule()
    configs, pairs, windows, audit = [], {}, [], {}
    for model in NAMES:
        rows = complements.load(model)
        status = json.loads((ROOT / f'data/{model}/status.json').read_text())
        verify_trials(rows, plan)
        require(len(rows) == status['completed'] and status['elapsed'] == 7020, 'Window mismatch')
        csv_path = ROOT / f'data/gpu/{model}.csv'
        readings = list(csv.DictReader(csv_path.read_text().splitlines())) if csv_path.exists() else []
        check = energie.meter(readings, 7020)
        window = f'{model}-mixed-7020'
        windows.append(dict(model=model, windowId=window, scope='mixed', seconds=7020, method='meter',
                            measurement=check['measurement'], reason=check['reason']))
        audit[model] = dict(samples=len(readings), interrupted=len(status['unfinished']),
                            running=int(readings[-1]['requetes_en_cours']) if readings else None, repeats1051={}, **check)
        if check['measurement']:
            tokens = check['measurement']['generatedTokens']
            audit[model]['tokenGapPct'] = 100*(1-sum(t['output'] for t in rows)/tokens)
        for profile in (('high', 'light') if model == 'qwen' else ('light', 'high')):
            subset = [t for t in rows if t['profile'] == profile]
            repeat = [t for t in subset if t['seed'] == 1051]
            audit[model]['repeats1051'][profile] = dict(n=len(repeat), successes=sum(t['ok'] for t in repeat))
            primary = [t for t in subset if t['block'] < 10 and t['seed'] == 42]
            bounds, reason = None, check['reason']
            if not reason and len(readings) == 469 and all(float(t['seconde']) == i*15 for i,t in enumerate(readings)):
                watts = sum(float(r['puissance_w']) for r in readings)/len(readings)
                estimates, reason = energie.allocation(rows, profile, watts*7020/3600)
                if estimates:
                    bounds = sorted(estimates.values())
            elif not reason:
                reason = 'missing-reading'
            energy = dict(scope='mixed', windowId=window, method='allocation-v1', seconds=7020,
                          whPer1000=bounds, reason=reason)
            config = configuration(model, profile, primary, energy)
            pairs[config['id']] = matched(primary)
            configs.append(config)
    return campaign(configs, pairs, windows), audit


def load_window(path):
    def read(name):
        return json.loads((path/name).read_text())
    def lines(name):
        return [json.loads(line) for line in (path/name).read_text().splitlines()]
    meta, status, server = read('manifest.json'), read('status.json'), read('serveur.json')
    target, profile = meta['target'], meta['profile']
    require(target in NAMES and profile in complements.MODES, 'Unknown configuration')
    require(meta['version'] == window.VERSION and meta['turns'] == 20 and meta['warmup'] == 'one-ready-42',
            'Incompatible protocol')
    require(all(meta[k] == v for k, v in status.items()) and status['reason'] == 'schedule_complete'
            and not status['unfinished'] and not status['interrupted'], 'Incomplete window')
    frozen = json.loads((ROOT / f'data/{target}/manifest.json').read_text())
    require(all(meta[k] == frozen[k] for k in ('selection', 'sampling', 'system', 'model'))
            and meta['controls'] == frozen['profiles'][profile], 'Changed model or sampling')
    plan = read('schedule.json')
    digest = hashlib.sha256((path/'schedule.json').read_bytes()).hexdigest()
    require(digest == meta['schedule'] == (path/'schedule.sha256').read_text().strip(), 'Schedule fingerprint')
    require(plan == window.isolate(schedule().values(), profile, meta['seeds'], meta['passes']), 'Changed schedule')
    rows, requests = lines('trials.jsonl'), lines('requests.jsonl')
    require(len(rows) == len(plan) == status['completed'] == status['planned'], 'Incomplete lot')
    verify_trials(rows, {t['id']:t for t in plan})
    require(len({r['requestId'] for r in requests}) == len(requests), 'Duplicate request')
    by_trial = defaultdict(list)
    for r in requests:
        by_trial[r['trialId']].append(r)
    require(set(by_trial) == {t['id'] for t in rows}, 'Unmatched request')
    for t in rows:
        calls = by_trial[t['id']]
        require(len(calls) == t['calls'] and sum(r['output'] or 0 for r in calls) == t['output'], 'Call mismatch')
        for k in ('output', 'inputs', 'cached', 'reasoning'):
            require(sum(r[k] is not None for r in calls) == t['measured_'+k], 'Missing coverage')
    with (path/'gpu.csv').open() as f:
        samples = list(csv.DictReader(f))
    require(samples and samples[0]['utc'] == status['started'] and samples[-1]['utc'] == status['ended'],
            'Missing GPU boundary')
    for sample, key in ((samples[0], 'start'), (samples[-1], 'end')):
        require(all(float(sample[k]) == server[key][k] for k in window.FIELDS), 'Server boundary mismatch')
    elapsed = status['elapsed']
    check = energie.meter(samples, elapsed, closed=True)
    m = check['measurement']
    for key in ('tokens_entree','requetes'):
        require(all(float(b[key]) >= float(a[key]) for a,b in zip(samples,samples[1:])), 'Counter reset')
    require(m and not server['tokenGap'] and not server['requestGap']
            and m['generatedTokens'] == sum(t['output'] for t in rows)
            and server['end']['requetes']-server['start']['requetes'] == len(requests),
            check['reason'] or 'Unexplained counter discrepancy')
    passed = sum(t['ok'] for t in rows)
    costs = [1000*m['wh']/passed]*2 if passed else None
    config = configuration(target, profile, rows, dict(scope='isolated', method='meter', seconds=elapsed,
                           windowId='', measurement=m, whPer1000=costs, reason=None if costs else 'zero-successes'))
    config['energy']['windowId'] = config['id']
    def peak(field):
        return max(float(s[field]) for s in samples)
    def observed(field):
        return latency([r[field] for r in requests if r[field] is not None])
    wall = [r['timings']['totalMs'] for r in rows]
    audit = dict(config=config['id'], samples=len(samples), seconds=elapsed, tasks=len(rows), successes=passed,
                 integratedWh=check['integratedWh'], wh=m['wh'], workers=meta['workers'], achieved=status['peak'],
                 userMs=latency(wall), firstTokenMs=observed('firstTokenMs'), firstVisibleMs=observed('firstVisibleMs'),
                 queueMs=latency([r['timings']['queueMs'] for r in rows]),
                 tokensPerSecond=m['generatedTokens']/elapsed,
                 medianRequestTokensPerSecond=median(
                     r['output']*1000/r['elapsedMs'] for r in requests if r['output'] is not None and r['elapsedMs'] > 0),
                 tasksPerHour=3600*len(rows)/elapsed, successesPerHour=3600*passed/elapsed,
                 within20=sum(t['ok'] and ms<=20000 for t,ms in zip(rows,wall)),
                 errors=config['technicalErrors'], timeouts=config['timeouts'],
                 peakWatts=peak('puissance_w'), usedMiB=peak('memoire_mio'),
                 reservedMiB=peak('memoire_reservee_mio'), kvPct=peak('cache_kv_pct'))
    audit.update(tokens=m['generatedTokens'], workerQueueMs=audit.pop('queueMs'),
                 serverQueuePeak=peak('requetes_en_attente'), modelMs=latency([r['timings']['modelMs'] for r in rows]),
                 toolsMs=latency([r['timings']['toolsMs'] for r in rows]))
    return meta, rows, config, audit


def isolated(paths, published):
    profiles, pairs, audits, conditions, dates = {}, {}, {}, set(), []
    for path in paths:
        meta, rows, config, audit = load_window(path)
        key = config['id']
        require(key not in profiles, 'Duplicate configuration')
        require(meta['series']=='quality' and meta['workers']==15 and meta['seeds']==[42]
                and meta['passes']==1 and not meta['stream'], 'Incompatible quality series')
        hardware = meta['metadata']
        require(hardware['powerLimitW']==450 and 'RTX PRO 6000 Blackwell' in hardware['gpu'], 'Wrong GPU')
        conditions.add((hardware['gpu'], hardware['powerLimitW'], hardware['cache'], meta['taskSeconds']))
        dates.append(datetime.fromisoformat(meta['started']).date())
        profiles[key] = config
        pairs[key] = matched(rows)
        audits[key] = audit
    require(len(conditions) == 1 and len(profiles)==6, 'Need six comparable windows')
    require(date.fromisoformat(published) >= max(dates), 'Invalid publication date')
    order = ['muse-light','muse-high','nano-light','nano-high','qwen-on','qwen-off']
    return campaign([profiles[k] for k in order], {k:pairs[k] for k in order}, [],
                    isolated=True, measured=min(dates).isoformat(), published=published), audits


def serialize(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--isolated', nargs=6, type=Path)
    parser.add_argument('--published')
    args = parser.parse_args()
    if args.isolated:
        if not args.output or args.output.resolve() == OUT.resolve() or not args.published:
            parser.error('Separate --output and --published required for isolated campaigns')
        data, audit = isolated(args.isolated, args.published)
    else:
        data, audit = historical()
    output = args.output or OUT
    if args.check:
        require(output.read_text() == serialize(data), 'Stale site export')
    else:
        output.write_text(serialize(data))
    if args.audit:
        args.audit.write_text(serialize(audit))
    print(output, len(data['configurations']), 'configurations,', len(data['duels']), 'duels')
