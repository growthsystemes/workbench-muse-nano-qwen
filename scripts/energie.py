"""Recalcule results/energie.json depuis data/gpu/*.csv et les essais. Usage : python3 scripts/energie.py [--write]"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ('muse', 'nano', 'qwen', 'qwen-passage-1')


def compute():
    out = {}
    for run in RUNS:
        rows = [{k: float(v) for k, v in r.items() if v} for r in csv.DictReader((ROOT/f'data/gpu/{run}.csv').open())]
        trials = [json.loads(line) for line in (ROOT/f'data/{run}/trials.jsonl').open()]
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
        total = {'tokens': sum(t['output'] for t in trials), 'temps': sum(t['ms'] for t in trials)}
        for profile in ('light', 'high'):
            part = [t for t in trials if t['profile'] == profile]
            good = sum(t['ok'] for t in part)
            share = {'tokens': sum(t['output'] for t in part)/total['tokens'], 'temps': sum(t['ms'] for t in part)/total['temps']}
            res['modes'][profile] = dict(essais=len(part), reussites=good,
                                         **{f'wh_par_1000_reussites_{k}': 1000*wh*v/good for k, v in share.items()})
        out[run] = json.loads(json.dumps(res), parse_float=lambda x: round(float(x), 2))
    return out


if __name__ == '__main__':
    result, path = compute(), ROOT/'results/energie.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    assert json.loads(path.read_text()) == result
    print('Énergie : chiffres recalculés, identiques à results/energie.json')
