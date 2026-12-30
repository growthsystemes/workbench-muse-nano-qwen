"""Recalcule results/complements.json : deux graines, budgets, relecture, serveur, GPU. Usage : python3 scripts/complements.py [--write]"""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ('muse', 'nano', 'qwen')
MODES = ('light', 'high')
SECONDS = (5, 10, 20, 30, 60, 120, 300, 600)
SLOTS, WINDOW = 15, 7020


def load(run):
    return [json.loads(line) for line in (ROOT/f'data/{run}/trials.jsonl').read_text().splitlines()]


def bootstrap(delta, family, seed=20261225, *, raw=False):
    """Intervalle à 95 %, tirage par gabarit, stratifié par domaine. delta : {gabarit: somme sur ses 10 tâches}."""
    rng, strata = random.Random(seed), defaultdict(list)
    for g in sorted(delta):
        strata[family[g]].append(delta[g])
    draws = sorted(sum(sum(rng.choices(v, k=len(v))) for v in strata.values())/5.3 for _ in range(2000))
    if raw:
        return [draws[50], draws[1949]]
    return [round(sum(delta.values())/5.3, 2), round(draws[50], 2), round(draws[1949], 2)]


def auc(scores, bad):
    """Probabilité qu'un échec ait un score plus élevé qu'une réussite."""
    fail, good = [s for s, b in zip(scores, bad) if b], [s for s, b in zip(scores, bad) if not b]
    return sum((f > g) + (f == g)/2 for f in fail for g in good)/len(fail)/len(good)


def compute():
    trials = {r: load(r) for r in RUNS}
    server = json.loads((ROOT/'data/gpu/serveur.json').read_text())
    family = {t['group']: t['family'] for t in trials['muse']}
    group = {t['case']: t['group'] for t in trials['muse']}
    ok = defaultdict(dict)
    for r in RUNS:
        for t in trials[r]:
            ok[r, t['profile'], t['seed']][t['case']] = t['ok']

    def total(r, p, seeds):
        d = defaultdict(float)
        for s in seeds:
            for case, v in ok[r, p, s].items():
                d[group[case]] += v/len(seeds)
        return d

    out = dict(reglages={}, deux_graines={}, serveur={}, gpu={})
    for r in RUNS:
        for p in MODES:
            v = [t for t in trials[r] if t['profile'] == p and t['block'] < 10]
            bad = [not t['ok'] for t in v]
            longest = sorted(v, key=lambda t: -t['output'])
            pairs = defaultdict(dict)
            for t in trials[r]:
                if t['profile'] == p:
                    pairs[t['case']][t['seed']] = t
            split = [(x[42], x[1051]) for x in pairs.values() if 42 in x and 1051 in x and x[42]['ok'] != x[1051]['ok']]
            every = [t for t in trials[r] if t['profile'] == p]
            fmt = [t for t in every if t['format_errors']]
            out['reglages'][f'{r} {p}'] = dict(
                reussite_ic95=bootstrap(total(r, p, (42,)), family),
                reussite_en_moins_de_s={s: round(sum(t['ok'] and t['ms'] <= 1000*s for t in v)/5.3, 1) for s in SECONDS},
                auc_tokens=round(auc([t['output'] for t in v], bad), 3),
                echecs_trouves_en_relisant_pct={q: round(100*sum(not t['ok'] for t in longest[:530*q//100])/sum(bad), 1) for q in (10, 20, 30)},
                meme_tache_verdicts_opposes=len(split),
                echec_plus_long_que_reussite=sum((a if b['ok'] else b)['output'] > (b if b['ok'] else a)['output'] for a, b in split),
                part_tokens_10pct_plus_longs=round(100*sum(t['output'] for t in longest[:53])/sum(t['output'] for t in v), 1),
                essais_avec_erreur_de_format=len(fmt), dont_reussis=sum(t['ok'] for t in fmt), essais=len(every))
    full = [(r, p) for r in ('muse', 'qwen') for p in MODES]
    for r, p in full:
        out['deux_graines'][f'{r} {p}'] = round(sum(total(r, p, (42, 1051)).values())/5.3, 2)
    for a, b in ((full[0], full[1]), (full[0], full[3]), (full[1], full[3]), (full[3], full[2])):
        x, y = total(*a, (42, 1051)), total(*b, (42, 1051))
        out['deux_graines'][' '.join(a)+' - '+' '.join(b)] = bootstrap({g: x[g]-y[g] for g in family}, family)
    for r in RUNS:
        s, slots = server[r], SLOTS*WINDOW
        sec, pas = s['secondes'], s['passes']
        spec = s['speculatif']
        out['serveur'][r] = dict(
            generation_pct=round(100*sec['generation']/slots, 1), lecture_pct=round(100*sec['lecture']/slots, 1),
            attente_pct=round(100*sec['attente']/slots, 2), autre_pct=round(100*(slots-sec['generation']-sec['lecture']-sec['attente'])/slots, 1),
            ms_par_passe=round(1000*pas['secondes']/pas['nombre'], 1),
            tokens_par_passe=round((s['tokens']['generes']-s['requetes'])/pas['nombre'], 2),
            ms_par_token=round(1000*pas['secondes']/(s['tokens']['generes']-s['requetes']), 1),
            acceptation_pct=[round(100*a/b, 1) for a, b in zip(spec['acceptes'], spec['proposes'])] if spec else None,
            propositions_perdues_pct=round(100*(1-sum(spec['acceptes'])/sum(spec['proposes'])), 1) if spec else None,
            tokens_lus_hors_cache_millions=round((s['tokens']['entree']-s['tokens']['cache'])/1e6, 1))
        rows = list(csv.DictReader((ROOT/f'data/gpu/{r}.csv').open()))
        out['gpu'][r] = {k: dict(moyenne=round(sum(float(x[k]) for x in rows)/len(rows), 1), max=round(max(float(x[k]) for x in rows), 1))
                         for k in ('puissance_w', 'calcul_matriciel_pct', 'memoire_active_pct', 'moteur_actif_pct', 'cache_kv_pct')}
    return json.loads(json.dumps(out))


if __name__ == '__main__':
    result, path = compute(), ROOT/'results/complements.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    assert json.loads(path.read_text()) == result
    print('Compléments : chiffres recalculés, identiques à results/complements.json')
