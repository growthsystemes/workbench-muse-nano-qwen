"""Recalcule les chiffres publiés depuis data/*/trials.jsonl. Bibliothèque standard, aucun appel à un modèle."""
import hashlib, json
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parents[1]
info = json.loads((ROOT/'results/analysis.json').read_text())
raw = (ROOT/'data/schedule.json').read_bytes()
schedule = json.loads(raw)
assert hashlib.sha256(raw).hexdigest() == (ROOT/'protocol/schedule.sha256').read_text().strip()
first = {}
print('modèle profil  réussites  %     effets  médiane  p90     tokens/réussite')
for m in ('muse', 'nano', 'qwen'):
    rows = [json.loads(l) for l in (ROOT/f'data/{m}/trials.jsonl').open()]
    status = json.loads((ROOT/f'data/{m}/status.json').read_text())
    assert len(rows) == len({t['id'] for t in rows}) == status['completed']
    for t in rows:
        assert all(t[k] == v for k, v in schedule[t['id']].items())
        assert t['ok'] == (t['terminal'] and t['state'] and not t['error'])
    for p in ('high', 'light'):
        v = [t for t in rows if t['block'] < 10 and t['profile'] == p]
        first[m, p] = {t['case']: t['ok'] for t in v}
        assert len(v) == len(first[m, p]) == 530
        ok = sum(t['ok'] for t in v)
        ms = [t['ms'] for t in v]
        got = dict(correct=ok, side_effects=sum(t['side_effect'] for t in v),
                   p50_s=round(median(ms)/1000, 2),
                   p90_s=round(quantiles(ms, n=10, method='inclusive')[-1]/1000, 2),
                   tokens_per_success=round(sum(t['output'] for t in v)/ok, 1))
        ref = info['by_model'][m][p]['primary']
        assert all(ref[k] == x for k, x in got.items()), (m, p, got)
        print(f"{m:6} {p:6} {ok}/530   {100*ok/530:.1f}  {got['side_effects']:>5}  {got['p50_s']:>7}  {got['p90_s']:>6}  {got['tokens_per_success']:>8}")
for name, ref in info['paired'].items():
    w = name.split()
    a, b = ((w[0], 'high'), (w[0], 'light')) if name.endswith('high - light') else ((w[0], w[3]), (w[2], w[3]))
    x, y = first[a], first[b]
    assert ref['wins'] == sum(x[c] and not y[c] for c in x) and ref['losses'] == sum(y[c] and not x[c] for c in x), name
print('Tous les contrôles passent.')
