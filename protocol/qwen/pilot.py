import json, multiprocessing, os, random, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import reglages as g
x = g.x

if __name__ == '__main__':
    x.DEADLINE = time.time() + 3300
    x.MODEL, x.URL = x.MODELS['qwen'], os.environ['URL'].rstrip('/')
    cache = Path('/work/cache')
    out = Path('/runs')/os.environ['RUN_ID']
    out.mkdir()
    cases = x.r.data.load(cache, 'workbench', 'dev', None, 42)
    x.CASES = {c.id: c for c in cases}
    held = {x.r.group_id(c) for c in x.r.data.load(cache, 'workbench', 'holdout', None, 42, case_limit=530)}
    assert len(cases) == 160 and not held & {x.r.group_id(c) for c in cases}
    g.install({a: a for a in g.ARMS})
    server = x.identity(x.URL, x.MODEL)
    probe = x.b.request_json(x.URL+'/chat/completions', x.payload(x.MODEL, 'light-hist-qwen', 'Return FINAL: "ready".', 42), None, 120)
    x.FP = probe['system_fingerprint']
    rng = random.Random(20261226)
    ids = sorted(x.CASES); rng.shuffle(ids)
    items = []
    for k in ids:
        arms = list(g.ARMS); rng.shuffle(arms)
        items += [dict(id=len(items)+i, block=0, case=k, seed=42, profile=a) for i, a in enumerate(arms)]
    print('MANIFEST', json.dumps(dict(server=server, fp=x.FP, system=x.SYSTEM, sampling=x.SAMPLING, n=len(items))), flush=True)
    done = 0
    with x.sandbox(x.r.data.dataset_dir(cache, 'workbench')) as x.WORK, (out/'trials.jsonl').open('x') as f:
        with ProcessPoolExecutor(x.WORKERS, mp_context=multiprocessing.get_context('fork')) as pool:
            for fut in as_completed([pool.submit(x.trial, i) for i in items]):
                line = json.dumps(fut.result(), separators=(',', ':'))
                print(line, file=f, flush=True); print('TRIAL', line, flush=True)
    assert x.identity(x.URL, x.MODEL) == server
    print('DONE', flush=True)
