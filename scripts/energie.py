"""Recalcule results/energie.json depuis data/gpu/*.csv et les essais. Usage : python3 scripts/energie.py [--write]"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ('muse', 'nano', 'qwen', 'qwen-passage-1')


def allocation(trials, profile, wh):
    part = [t for t in trials if t['profile'] == profile]
    good = sum(t['ok'] for t in part)
    if not good:
        return None, 'zero-successes'
    estimates = {}
    for name,key in (('tokens','output'), ('temps','ms')):
        total = sum(t[key] for t in trials)
        if not total:
            return None, 'invalid-delta'
        estimates[name] = 1000*wh*(sum(t[key] for t in part)/total)/good
    return estimates, None


def compute():
    out = {}
    for run in RUNS:
        rows = [{k: float(v) for k, v in r.items() if v} for r in csv.DictReader((ROOT/f'data/gpu/{run}.csv').read_text().splitlines())]
        trials = [json.loads(line) for line in (ROOT/f'data/{run}/trials.jsonl').read_text().splitlines()]
        col = lambda k: [r[k] for r in rows if k in r]
        mean = lambda k: sum(col(k))/len(col(k))
        seconds, watts = rows[-1]['seconde'], mean('puissance_w')
        wh, tokens = watts*seconds/3600, col('tokens_generes')[-1]
        ok = sum(t['ok'] for t in trials)
        res = dict(puissance_moyenne_w=watts, puissance_max_w=max(col('puissance_w')), energie_wh=wh,
                   energie_compteur_wh=col('energie_j')[-1]/3600, frequence_moyenne_mhz=mean('frequence_mhz'),
                   temperature_max_c=max(col('temperature_c')), memoire_max_gio=max(col('memoire_mio'))/1024,
                   tokens_par_seconde=tokens/seconds, joules_par_token=wh*3600/tokens,
                   cache_pct=100*col('tokens_cache')[-1]/col('tokens_entree')[-1],
                   tokens_hors_campagne_pct=100*(1-sum(t['output'] for t in trials)/tokens),
                   essais=len(trials), reussites=ok, wh_par_1000_reussites=1000*wh/ok, modes={})
        for profile in ('light', 'high'):
            part = [t for t in trials if t['profile'] == profile]
            estimates, reason = allocation(trials, profile, wh)
            if reason:
                raise ValueError(reason)
            res['modes'][profile] = dict(essais=len(part), reussites=sum(t['ok'] for t in part),
                                         **{f'wh_par_1000_reussites_{k}':v for k,v in estimates.items()})
        out[run] = json.loads(json.dumps(res), parse_float=lambda x: round(float(x), 2))
    return out


def meter(rows, seconds, *, closed=False):
    """Same-window deltas only. Refuse resets even when the last value recovered."""
    from math import isfinite, isclose
    def reject(reason):
        return dict(measurement=None, reason=reason)
    if len(rows) < 2 or seconds <= 0:
        return reject('empty-window')
    try:
        values = [[float(r[k]) for k in ('seconde', 'energie_j', 'tokens_generes', 'puissance_w')] for r in rows]
        if not all(isfinite(x) and x >= 0 for row in values for x in row):
            return reject('invalid-reading')
        if values[0][0] != 0 or not isclose(values[-1][0], seconds):
            return reject('missing-boundary')
        if closed and any(float(r[k]) != 0 for r in (rows[0], rows[-1])
                          for k in ('requetes_en_cours', 'requetes_en_attente')):
            return reject('busy-boundary')
    except (TypeError, KeyError, ValueError):
        return reject('missing-reading')
    integral = 0
    for a, b in zip(values, values[1:]):
        if b[0] <= a[0] or b[1] < a[1] or b[2] < a[2]:
            return reject('counter-reset')
        integral += (b[0] - a[0]) * (a[3] + b[3]) / 7200
    wh = (values[-1][1] - values[0][1]) / 3600
    tokens = values[-1][2] - values[0][2]
    if not tokens or not wh or not tokens.is_integer():
        return reject('invalid-delta')
    return dict(measurement=dict(wh=wh, generatedTokens=int(tokens), kWhPerMillion=wh*1000/tokens),
                integratedWh=integral, reason=None)


if __name__ == '__main__':
    result, path = compute(), ROOT/'results/energie.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    assert json.loads(path.read_text()) == result
    print('Énergie : chiffres recalculés, identiques à results/energie.json')
