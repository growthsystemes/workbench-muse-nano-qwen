"""Metrics include completed failures. Use only complete, matched blocks for quality."""
from collections import Counter, defaultdict
from statistics import median, quantiles


def complete_blocks(rows, profiles=('high', 'light')):
    """Count the complete prefix even when filtering leaves holes in the IDs."""
    blocks = defaultdict(list)
    if len({t['id'] for t in rows}) != len(rows):
        raise ValueError('Duplicate trial')
    for t in rows:
        if t['profile'] not in profiles or t['block'] != t['id'] // 106:
            raise ValueError('Unexpected block or profile')
        blocks[t['block']].append(t)
    count = 0
    while count in blocks:
        batch = blocks[count]
        if len(batch) < 53 * len(profiles):
            break
        for profile in profiles:
            selected = [t for t in batch if t['profile'] == profile]
            if len(selected) != 53 or len({t['group'] for t in selected}) != 53:
                raise ValueError('Unbalanced block')
        if len({(t['case'], t['seed']) for t in batch}) != 53:
            raise ValueError('Unmatched profiles')
        count += 1
    return count


def latency(ms):
    if not ms:
        return None
    q = quantiles(ms, n=100, method='inclusive') if len(ms) > 1 else ms * 99
    return dict(p50=median(ms), p90=q[89], p95=q[94])


def counters(rows):
    calls = sum(t['calls'] for t in rows)
    totals, coverage = {}, {}
    for key in ('inputs', 'cached', 'output', 'reasoning'):
        measured = 'measured_' + key
        known = all(measured in t for t in rows)
        if key in ('inputs', 'output') and not known:
            # Legacy trials with a failed call lack per-call usage.
            count = sum(t['calls'] for t in rows if not t['error'])
        else:
            count = sum(t[measured] for t in rows) if known else None
        coverage[key] = count / calls if calls and count is not None else None
        totals[key] = sum(t[key] for t in rows) if coverage[key] == 1 else None
    return dict(calls=calls, measured_reasoning=sum(t['measured_reasoning'] for t in rows),
                measured_cached=sum(t['measured_cached'] for t in rows) if coverage['cached'] is not None else None,
                coverage=coverage, totals=totals)


def score(rows):
    if not rows:
        return {'n':0}
    ms=[t['ms'] for t in rows]
    n=len(rows)
    wins=sum(t['ok'] for t in rows)
    domains = Counter(t['family'] for t in rows)
    correct = Counter(t['family'] for t in rows if t['ok'])
    usage = counters(rows)
    tokens = usage['totals']['output']
    return dict(latencyMs=latency(ms), successLatencyMs=latency([t['ms'] for t in rows if t['ok']]),
                byDomain={k: dict(n=domains[k], successes=correct[k]) for k in sorted(domains)},
                timeouts=sum(t.get('timeout', False) for t in rows),
                censored=sum(t.get('censored', False) for t in rows),
                **usage, n=n,correct=wins,pct=round(100*wins/n,2),technical=sum(t['error'] for t in rows),
                wrong_state=sum(not t['state'] and not t['error'] for t in rows),
                wrong_state_final=sum(t['terminal'] and not t['state'] and not t['error'] for t in rows),
                side_effects=sum(t['side_effect'] for t in rows),
                no_terminal=sum(not t['terminal'] for t in rows),
                no_tools=sum(not t['tools'] for t in rows),
                format_error=sum(t['format_errors']>0 for t in rows),
                turn_limit=sum(t['stop']=='agent_turn_limit' for t in rows),
                truncated=sum(t['cuts']>0 for t in rows),max_output=max(t['peak'] for t in rows),
                tokens=tokens,
                tokens_per_success=round(tokens/wins,1) if wins and tokens is not None else None,
                p50_s=round(median(ms)/1000,2),
                p90_s=round(quantiles(ms,n=10,method='inclusive')[-1]/1000,2) if n>1 else None)


def summarize(rows, profiles=('high','light')):
    blocks=complete_blocks(rows, profiles)
    result={'completed':len(rows),'complete_blocks':blocks,'total_errors':sum(t['error'] for t in rows)}
    for profile in profiles:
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
