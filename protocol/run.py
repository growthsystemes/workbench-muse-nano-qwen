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

ROOT = Path(__file__).resolve().parents[2]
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
    remaining = DEADLINE-start
    if remaining <= 1:
        raise StopRun('clock')
    reply = b.request_json(URL+'/chat/completions',body,None,remaining)
    if reply.get('model') != MODEL or reply.get('system_fingerprint') != FP:
        raise StopRun('Model or server fingerprint changed')
    choice,usage = reply['choices'][0],reply['usage']
    msg = choice['message']
    meta = dict(input_tokens=usage['prompt_tokens'],output_tokens=usage['completion_tokens'],
                cached_input_tokens=(usage.get('prompt_tokens_details') or {}).get('cached_tokens'),
                reasoning_tokens=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens'),
                model_ms=round((time.time()-start)*1000),started_at=start,request_seed=seed,
                finish=choice['finish_reason'],prompt_sha256=sha256(json.dumps(body['messages'],sort_keys=True).encode()).hexdigest())
    return msg.get('content') or '',meta


def trial(item):
    case = CASES[item['case']]
    start = time.time()
    def complete(prompt,cap,seed):
        return call(item['profile'],prompt,cap,seed)
    row = r.evaluate(case,'workbench','solo',item['seed'],math.inf,complete,WORK,
                     workbench_limits=WorkbenchLimits(agent_turns=20,turn_tokens=math.inf))
    steps = row['steps']
    answer = row['answer'] or {}
    metrics = row['metrics']
    names = [(s.get('tool_call') or {}).get('name') for s in steps if s.get('tool_call')]
    names = [name if name in WORK.tools else "unknown" for name in names if isinstance(name,str)]
    # Only compact metrics and tool names leave the worker. Never export model reasoning.
    return dict(**item,group=row['group'],family=row['family'],expected=len(case.gold['actions']),
                ok=row['correct'],error=row['error'],error_type=row['error_detail'],ms=row['ms'],start=start,
                end=time.time(),terminal=bool(metrics.get('terminal')),state=bool(metrics.get('state_matches')),
                side_effect=bool(metrics.get('side_effects')),stop=answer.get('stop_reason'),
                tools=names,writes=sum(n in WORK.write_tools for n in names),
                format_errors=sum(bool(s.get('format_error')) for s in steps),
                cuts=sum(s.get('finish')=='length' for s in steps),calls=len(steps),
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


def run():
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
