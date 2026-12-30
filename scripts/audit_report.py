"""Private historical chart inventory with measured values and reconciliation."""
import argparse
from pathlib import Path
from export_site import historical, serialize


def report(data, audit):
    def fmt(n, digits=1):
        return f'{n:,.{digits}f}'.replace(',', ' ').replace('.', ',') if n is not None else 'indisponible'
    lines = [
        '# WorkBench · Rapport de contrôle des 25 et 26 décembre 2026',
        '', '## Qualité et délais', '',
        'Le classement, les barres et les duels utilisent les 530 mêmes cas par configuration. '
        'Le lot de référence réunit les blocs 0 à 9, graine 42, dans data/{muse,nano,qwen}/trials.jsonl. '
        'Chaque domaine conserve ses effectifs. Les 53 gabarits ont dix variantes chacun.',
        '', '| Configuration | Réussites | En 20 s | Modifications erronées | P50 (s) | P90 (s) | P95 (s) | Tokens par réussite |',
        '|---|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for r in data['configurations']:
        p = r['latencyMs']
        tokens = r['outputTokens']/r['successes'] if r['successes'] and r['outputTokens'] is not None else None
        lines.append(f"| {r['id']} | {r['successes']} | {r['successesByDeadlineMs']['20000']} | {r['wrongChanges']} | "
                     f"{fmt(p['p50']/1000)} | {fmt(p['p90']/1000)} | {fmt(p['p95']/1000)} | {fmt(tokens)} |")
    lines += ['', 'Les durées et les tokens incluent les échecs. Le cache historique par appel est inconnu. '
              'La courbe utilise les effectifs cumulés à 5, 10, 20, 30, 60, 120, 300 et 600 secondes.',
              '', '## Électricité du GPU', '',
              'Chaque fichier data/gpu/{modèle}.csv couvre 7 020 secondes, deux profils et plusieurs graines. '
              'La limite de puissance est de 450 W. L’écart de tokens est rapporté au compteur serveur. '
              'Les requêtes encore actives en fin de fenêtre excluent une attribution par profil.',
              '', '| Modèle | Relevés | Compteur (Wh) | Intégrale (Wh) | Tokens serveur | Écart (%) | En cours | kWh / million | € / million |',
              '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for name,a in audit.items():
        m = a['measurement']
        if not m:
            lines.append(f"| {name} | {a['samples']} | {a['reason']} | — | — | — | — | — | — |")
            continue
        lines.append(f"| {name} | {a['samples']} | {fmt(m['wh'],2)} | {fmt(a['integratedWh'],2)} | "
                     f"{fmt(m['generatedTokens'],0)} | {fmt(a['tokenGapPct'],2)} | {a['running']} | "
                     f"{fmt(m['kWhPerMillion'],5)} | {fmt(m['kWhPerMillion']*data['tariff']['eurPerKWh'],5)} |")
    lines += ['', 'Le tarif de référence est de 0,1624 €/kWh hors TVA. Le graphique de compromis utilise le milieu brut '
              'des deux estimations historiques par mode, au prorata des tokens ou du temps. Le comparateur conserve les deux bornes. '
              'Le coût complet et la capacité à charge variable restent à mesurer.',
              '', '## Duels sur 530 cas', '',
              'Appariement par cas et graine. Les intervalles reposent sur 2 000 tirages de gabarits stratifiés par domaine. '
              'Un intervalle contenant zéro ne permet pas de départager les configurations.',
              '', '| A | B | A seul | B seul | Deux réussites | Deux échecs | Écart (points) | IC à 95 % (points) |',
              '|---|---|---:|---:|---:|---:|---:|---:|']
    for d in data['duels']:
        low, high = d['interval95']
        lines.append(f"| {d['a']} | {d['b']} | {d['onlyA']} | {d['onlyB']} | {d['both']} | {d['neither']} | "
                     f"{fmt(100*(d['onlyA']-d['onlyB'])/d['n'],2)} | {fmt(low,2)} à {fmt(high,2)} |")
    lines += ['', '## Graine 1051 hors classement', '']
    for name,a in audit.items():
        lines.append('- '+name+' · '+', '.join(f"{p} {v['successes']}/{v['n']}" for p,v in a['repeats1051'].items()))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    folder = parser.parse_args().directory
    folder.mkdir(exist_ok=True,parents=True)
    data, audit = historical()
    (folder/'rapport.md').write_text(report(data,audit))
    (folder/'audit.json').write_text(serialize(audit))
