"""Recalcule les chiffres publiés depuis data/*/trials.jsonl. Bibliothèque standard, aucun appel à un modèle."""
import hashlib, json
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT/'data/schedule.json').read_bytes()
schedule = json.loads(raw)
assert hashlib.sha256(raw).hexdigest() == (ROOT/'protocol/schedule.sha256').read_text().strip()
for title, analysis, qwen in (('Résultats de référence', 'results/analysis.json', 'qwen'),
                              ('Premier passage de Qwen', 'results/qwen-passage-1/analysis.json', 'qwen-passage-1')):
    runs = dict(muse='muse', nano='nano', qwen=qwen)
    print('\n'+title)
    info = json.loads((ROOT/analysis).read_text())
    first = {}
    print('modèle profil  réussites  %     effets  médiane  p90     tokens/réussite')
    for m in ('muse', 'nano', 'qwen'):
        rows = [json.loads(l) for l in (ROOT/f'data/{runs[m]}/trials.jsonl').open()]
        status = json.loads((ROOT/f'data/{runs[m]}/status.json').read_text())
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

pilot = [json.loads(l) for l in (ROOT/'data/qwen-pilote/trials.jsonl').open()]
print('\nPilote Qwen, réussites sur 160')
for arm in sorted({t['profile'] for t in pilot}):
    v = [t for t in pilot if t['profile'] == arm]
    assert len(v) == 160
    print(f"{arm:18} {sum(t['ok'] for t in v)}")
import csv
listed = {(r['modele'], r['profil'], r['case']) for r in csv.DictReader((ROOT/'results/echecs.csv').open())}
failed = {(m, t['profile'], t['case']) for m in ('muse', 'nano', 'qwen')
          for t in map(json.loads, (ROOT/f'data/{m}/trials.jsonl').open()) if t['block'] < 10 and not t['ok']}
assert listed == failed
print(f'\n{len(failed)} échecs classés')
import energie
assert energie.compute() == json.loads((ROOT/'results/energie.json').read_text())
print('Énergie recalculée')
import complements, figures
assert complements.compute() == json.loads((ROOT/'results/complements.json').read_text())
print('Compléments recalculés')
d = figures.data()
for f in figures.FIGURES:
    for suffix, colors in figures.THEMES.items():
        assert (ROOT/f'figures/{f.__name__.replace("_", "-")}{suffix}.svg').read_text() == f(d, colors).out(), f.__name__
print(f'{len(figures.FIGURES)} figures conformes aux données')
import subprocess, sys
subprocess.run([sys.executable, str(ROOT/'scripts/raisonnement.py'), '--check'], check=True)

import export_site
public, audit = export_site.historical()
if export_site.OUT.read_text() != export_site.serialize(public):
    raise ValueError('Run scripts/export_site.py to refresh results/site-benchmarks.json')
print('Export agrégé vérifié.')
if len(sys.argv) > 1:
    for folder in sys.argv[1:]:
        meta, rows, config, report = export_site.load_window(Path(folder))
        print(export_site.serialize(report))
print('Tous les contrôles passent.')
