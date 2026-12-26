"""Metrics include completed failures. Use only complete, matched blocks for quality."""
from collections import Counter, defaultdict
from statistics import median, quantiles


def complete_blocks(rows):
    by_id={t['id']:t for t in rows}
    if len(by_id)!=len(rows):
        raise ValueError('Duplicate trial')
    size=0
    while all(i in by_id for i in range(size,size+106)):
        batch=[by_id[i] for i in range(size,size+106)]
        for profile in ('high','light'):
            selected=[t for t in batch if t['profile']==profile]
            if len(selected)!=53 or len({t['group'] for t in selected})!=53:
                raise ValueError('Unbalanced block')
        if len({(t['case'],t['seed']) for t in batch})!=53:
            raise ValueError('Unmatched profiles')
        size+=106
    return size//106


def score(rows):
    if not rows:
        return {'n':0}
    ms=[t['ms'] for t in rows]
    n=len(rows)
    wins=sum(t['ok'] for t in rows)
    return dict(n=n,correct=wins,pct=round(100*wins/n,2),technical=sum(t['error'] for t in rows),
                wrong_state=sum(not t['state'] and not t['error'] for t in rows),
                wrong_state_final=sum(t['terminal'] and not t['state'] and not t['error'] for t in rows),
                side_effects=sum(t['side_effect'] for t in rows),
                no_terminal=sum(not t['terminal'] for t in rows),
                no_tools=sum(not t['tools'] for t in rows),
                format_error=sum(t['format_errors']>0 for t in rows),
                turn_limit=sum(t['stop']=='agent_turn_limit' for t in rows),
                truncated=sum(t['cuts']>0 for t in rows),max_output=max(t['peak'] for t in rows),
                calls=sum(t['calls'] for t in rows),tokens=sum(t['output'] for t in rows),
                tokens_per_success=round(sum(t['output'] for t in rows)/wins,1) if wins else None,
                p50_s=round(median(ms)/1000,2),
                p90_s=round(quantiles(ms,n=10,method='inclusive')[-1]/1000,2) if n>1 else None)


def summarize(rows):
    blocks=complete_blocks(rows)
    result={'completed':len(rows),'complete_blocks':blocks,'total_errors':sum(t['error'] for t in rows)}
    for profile in ('high','light'):
        completed=[t for t in rows if t['profile']==profile]
        first=[t for t in completed if t['block']<min(10,blocks)]
        repeats=defaultdict(list)
        for t in completed:
            if t['block']<blocks:
                repeats[t['case']].append(t['ok'])
        result[profile]=dict(all=score(completed),primary=score(first),
                            repeated=sum(len(v)>1 for v in repeats.values()),
                            unstable=sum(len(set(v))>1 for v in repeats.values()))
    return result
