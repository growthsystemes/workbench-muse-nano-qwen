"""Dessine figures/*.svg depuis les données publiées. Bibliothèque standard. Usage : python3 scripts/figures.py [--check]"""
import csv, json, math, sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    '': dict(bg='#ffffff', ink='#191919', soft='#666666', grid='#e7e7e7', axis='#c2c2c2', muse='#257de0', nano='#f47230', qwen='#00b894',
             bad='#dc3c3d', less='#2370cd', more='#dc3c3d', mid='#c9c9c9', panel='#f6f6f6', heat=('#0e3d7e', '#1b64be', '#519ced', '#9dc8f7', '#cce3fd', '#f1f1f1')),
    '-sombre': dict(bg='#191919', ink='#efefef', soft='#9c9c9c', grid='#303030', axis='#474747', muse='#338ced', nano='#e76624', qwen='#00a888',
                    bad='#eb6263', less='#338ced', more='#dc3c3d', mid='#5a5a5a', panel='#222222', heat=('#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e', '#262626'))}
NAMES = dict(muse='Muse', nano='Nano', qwen='Qwen')
MODE = {('muse', 'light'): 'Muse léger', ('muse', 'high'): 'Muse fort', ('nano', 'light'): 'Nano léger', ('nano', 'high'): 'Nano fort',
        ('qwen', 'light'): 'Qwen sans raisonnement', ('qwen', 'high'): 'Qwen avec raisonnement'}
ORDER = list(MODE)
FAMILY = dict(multi_domain='Multi-domaines', calendar='Agenda', email='Courriels', customer_relationship_manager='CRM', analytics='Analyse', project_management='Projets')


def fr(x, d=0):
    return f'{x:,.{d}f}'.replace(',', '\u202f').replace('.', ',')


class Svg:
    def __init__(self, w, h, title, sub, c):
        self.w, self.h, self.c, self.title, self.items = w, h, c, title, []
        self.text(28, 38, title, 21, weight=650)
        for i, line in enumerate(sub.split('\n')):
            self.text(28, 62+19*i, line, 14, 'soft')

    def col(self, k):
        return self.c.get(k, k)

    def text(self, x, y, s, size=13, fill='ink', anchor='start', weight=400, extra=''):
        self.items.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{self.col(fill)}" text-anchor="{anchor}" font-weight="{weight}"{extra}>{escape(str(s))}</text>')

    def rect(self, x, y, w, h, fill, r=0, op=1, stroke=None):
        if w > 0 and h > 0:
            s = f' stroke="{self.col(stroke)}"' if stroke else ''
            o = f' fill-opacity="{op}"' if op != 1 else ''
            self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{self.col(fill)}"{o}{s}/>')

    def bar(self, x, y, w, h, fill, op=1):
        """Barre horizontale : base droite à gauche, bout arrondi à droite."""
        r = min(4, w)
        o = f' fill-opacity="{op}"' if op != 1 else ''
        self.items.append(f'<path d="M{x:.1f} {y:.1f}h{w-r:.1f}q{r} 0 {r} {r}v{h-2*r:.1f}q0 {r} {-r} {r}h{-(w-r):.1f}z" fill="{self.col(fill)}"{o}/>')

    def line(self, x1, y1, x2, y2, stroke='grid', w=1, dash=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.items.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{self.col(stroke)}" stroke-width="{w}"{d}/>')

    def path(self, pts, stroke, w=2, op=1, close=None):
        d = 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        if close is not None:
            self.items.append(f'<path d="{d}L{pts[-1][0]:.1f} {close:.1f}L{pts[0][0]:.1f} {close:.1f}Z" fill="{self.col(stroke)}" fill-opacity="0.10"/>')
        self.items.append(f'<path d="{d}" fill="none" stroke="{self.col(stroke)}" stroke-width="{w}" stroke-opacity="{op}" stroke-linejoin="round" stroke-linecap="round"/>')

    def dot(self, x, y, fill, r=6, hollow=False):
        f, s = ('bg', fill) if hollow else (fill, 'bg')
        self.items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{self.col(f)}" stroke="{self.col(s)}" stroke-width="{2.5 if hollow else 2}"/>')

    def arrow(self, pts, stroke='soft'):
        self.path(pts, stroke, 1.6)
        (x0, y0), (x, y) = pts[-2:]
        a = math.atan2(y-y0, x-x0)
        p = ' '.join(f'{x-9*math.cos(a+s):.1f},{y-9*math.sin(a+s):.1f}' for s in (-.45, .45))
        self.items.append(f'<polygon points="{x:.1f},{y:.1f} {p}" fill="{self.col(stroke)}"/>')

    def out(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.title)}" '
                f'font-family="system-ui, -apple-system, \'Segoe UI\', \'Liberation Sans\', Arial, sans-serif"><rect width="{self.w}" height="{self.h}" rx="10" fill="{self.c["bg"]}"/>\n'
                + '\n'.join(self.items)+'\n</svg>\n')


def data():
    d = dict(trials={r: [json.loads(x) for x in (ROOT/f'data/{r}/trials.jsonl').open()] for r in NAMES},
             gpu={r: [{k: float(v or 0) for k, v in x.items()} for x in csv.DictReader((ROOT/f'data/gpu/{r}.csv').open())] for r in NAMES},
             more=json.loads((ROOT/'results/complements.json').read_text()), energy=json.loads((ROOT/'results/energie.json').read_text()),
             templates=json.loads((ROOT/'data/gabarits.json').read_text()), fails=list(csv.DictReader((ROOT/'results/echecs.csv').open())),
             start={r: json.loads((ROOT/f'data/{r}/manifest.json').read_text())['started'] for r in NAMES})
    d['first'] = {(r, p): [t for t in d['trials'][r] if t['profile'] == p and t['block'] < 10] for r, p in ORDER}
    return d


def median(v):
    v = sorted(v)
    return (v[len(v)//2]+v[(len(v)-1)//2])/2


def protocole(d, c):
    s = Svg(1000, 560, 'Comment le banc fonctionne', 'Un agent seul traite chaque demande dans un bureau simulé, remis à zéro à chaque essai.', c)

    def box(x, y, w, h, title, lines):
        s.rect(x, y, w, h, 'panel', 8, stroke='axis')
        s.text(x+18, y+28, title, 15, weight=650)
        for i, t in enumerate(lines):
            s.text(x+18, y+50+19*i, t, 13, 'soft')
    box(28, 110, 206, 128, '530 demandes', ['53 gabarits × 10 variantes', '93 où il ne faut rien écrire', 'même ordre pour tous'])
    box(28, 262, 206, 128, '3 modèles × 2 modes', ['Muse et Nano : léger, fort', 'Qwen : sans, avec', 'raisonnement'])
    s.rect(290, 96, 420, 310, 'bg', 12, stroke='axis')
    s.text(310, 124, 'Un essai · 20 tours au plus', 13, 'soft', weight=600)
    box(304, 142, 158, 108, 'Modèle', ['lit la demande,', 'choisit une action'])
    box(538, 142, 158, 108, 'Outils', ['26 fonctions :', 'lire ou écrire'])
    box(418, 290, 164, 92, 'Bureau simulé', ['courriels, agenda,', 'CRM, tâches, trafic'])
    s.arrow([(462, 178), (536, 178)]); s.text(499, 168, 'appel', 12, 'soft', 'middle')
    s.arrow([(538, 222), (464, 222)]); s.text(500, 241, 'résultat', 12, 'soft', 'middle')
    s.arrow([(620, 250), (620, 334), (584, 334)])
    box(766, 110, 206, 128, 'Juge', ['compare l’état final', 'à l’état attendu, puis exige', 'une réponse de clôture'])
    box(766, 262, 206, 128, 'Un essai publié', ['réussite, outils appelés,', 'durée, tokens, écritures', 'en trop'])
    s.arrow([(234, 174), (288, 174)]); s.arrow([(234, 326), (288, 326)])
    s.arrow([(710, 174), (764, 174)]); s.arrow([(869, 238), (869, 260)])
    s.rect(28, 436, 944, 92, 'panel', 8, stroke='axis')
    s.text(46, 464, 'Une seule carte RTX PRO 6000 · deux heures par modèle · 15 essais en parallèle', 15, weight=650)
    s.text(46, 488, 'Toutes les 15 secondes : puissance, activité du calcul et de la mémoire, tokens, file d’attente, cache.', 13, 'soft')
    s.text(46, 509, 'Les deux modes tournent ensemble : la carte mesure le modèle, pas chaque mode séparément.', 13, 'soft')
    s.arrow([(394, 436), (394, 252)])
    return s


def compromis(d, c):
    s = Svg(1000, 520, 'Muse léger réussit autant que les meilleurs, bien plus vite', 'Réussite sur 530 tâches selon la durée médiane d’un essai. Barres : intervalle à 95 %.', c)
    x0, x1, y0, y1 = 90, 960, 440, 105
    X = lambda v: x0+(x1-x0)*(math.log(v)-math.log(7))/(math.log(75)-math.log(7))
    Y = lambda v: y0-(y0-y1)*(v-68)/32
    for v in range(70, 101, 5):
        s.line(x0, Y(v), x1, Y(v)); s.text(x0-10, Y(v)+4, f'{v} %', 13, 'soft', 'end')
    for v in (8, 10, 15, 20, 30, 40, 60):
        s.line(X(v), y0, X(v), y0+5, 'axis'); s.text(X(v), y0+22, f'{v} s', 13, 'soft', 'middle')
    s.line(x0, y0, x1, y0, 'axis')
    s.text(x1, y0+44, 'Durée médiane d’un essai, échelle logarithmique', 13, 'soft', 'end')
    place = {('muse', 'light'): (14, 5, 'start'), ('muse', 'high'): (-14, 22, 'end'), ('nano', 'light'): (14, 5, 'start'),
             ('nano', 'high'): (14, -8, 'start'), ('qwen', 'light'): (16, 5, 'start'), ('qwen', 'high'): (0, 68, 'middle')}
    for k in ORDER:
        r, p = k
        x, (ok, lo, hi) = X(median([t['ms'] for t in d['first'][k]])/1000), d['more']['reglages'][f'{r} {p}']['reussite_ic95']
        s.line(x, Y(lo), x, Y(hi), r, 2)
        s.dot(x, Y(ok), r, 8, hollow=p == 'high')
        dx, dy, a = place[k]
        s.text(x+dx, Y(ok)+dy, MODE[k], 14, anchor=a, weight=600)
        s.text(x+dx, Y(ok)+dy+17, f'{fr(ok, 1)} %', 13, 'soft', a)
    s.dot(96, 496, 'soft', 6); s.text(110, 501, 'Mode léger ou sans raisonnement', 13, 'soft')
    s.dot(346, 496, 'soft', 6, True); s.text(360, 501, 'Mode fort ou avec raisonnement', 13, 'soft')
    return s


def temps(d, c):
    s = Svg(1000, 450, 'En 20 secondes, Muse léger a déjà réussi 83 % des tâches', 'Part des 530 tâches réussies en moins de temps que la durée indiquée (échelle logarithmique).', c)
    y0, y1 = 360, 110
    Y = lambda v: y0-(y0-y1)*v/100
    for i, r in enumerate(NAMES):
        x0 = 74+i*312
        X = lambda v: x0+270*(math.log(v)-math.log(4))/(math.log(600)-math.log(4))
        s.text(x0, 98, NAMES[r], 15, weight=650)
        for v in (0, 25, 50, 75, 100):
            s.line(x0, Y(v), x0+270, Y(v), 'axis' if v == 0 else 'grid')
            if i == 0:
                s.text(x0-8, Y(v)+4, f'{v} %', 13, 'soft', 'end')
        for v, n in ((5, '5 s'), (20, '20 s'), (60, '1 min'), (300, '5 min')):
            s.line(X(v), y0, X(v), y0+5, 'axis'); s.text(X(v), y0+21, n, 13, 'soft', 'middle')
        for p in ('high', 'light'):
            done = sorted(t['ms']/1000 for t in d['first'][r, p] if t['ok'])
            pts = [(X(4), Y(0))]
            for q in range(1, 201):
                sec = 4*(600/4)**(q/200)
                pts.append((X(sec), Y(sum(v <= sec for v in done)/5.3)))
            s.path(pts, r, 3 if p == 'light' else 2, 1 if p == 'light' else .55)
            at = d['more']['reglages'][f'{r} {p}']['reussite_en_moins_de_s']['20']
            s.dot(X(20), Y(at), r, 5, hollow=p == 'high')
            left = p == 'light'
            s.text(X(20)+(-10 if left else 10), Y(at)+(-6 if left else 16), f'{MODE[r, p].split(" ", 1)[1].capitalize() if r != "qwen" else ("Sans" if left else "Avec")} {fr(at)} %', 13, anchor='end' if left else 'start', weight=600)
    s.text(74, 410, 'Trait épais : léger ou sans raisonnement. Trait fin : fort ou avec raisonnement.', 13, 'soft')
    s.text(74, 430, 'Un échec n’est jamais compté : chaque courbe plafonne au taux de réussite du réglage.', 13, 'soft')
    return s


def gabarits(d, c):
    ok, fam = defaultdict(int), {}
    for k in ORDER:
        for t in d['first'][k]:
            ok[t['group'], k] += t['ok']; fam[t['group']] = t['family']
    close = [k for k in ORDER if k != ('qwen', 'light')]
    rows = []
    for f in FAMILY:
        g = sorted((x for x in fam if fam[x] == f), key=lambda x: (sum(ok[x, k] for k in close), d['templates'][x]['libelle']))
        rows += [('f', f)]+[('g', x) for x in g]
    h = 150+sum(30 if k == 'f' else 20 for k, _ in rows)+30
    s = Svg(1000, h, 'Les échecs se concentrent sur quelques types de demandes', 'Réussites sur 10 variantes, par gabarit. Une case sans chiffre vaut 10 sur 10.', c)
    x0, w = 420, 88
    for i, k in enumerate(ORDER):
        a, b = NAMES[k[0]], MODE[k].split(' ')[1]
        s.text(x0+w*i+w/2, 100, a, 13, anchor='middle', weight=650); s.text(x0+w*i+w/2, 117, b, 13, 'soft', 'middle')
    y = 128
    for kind, v in rows:
        if kind == 'f':
            s.text(28, y+21, FAMILY[v], 14, weight=650); y += 30
            continue
        s.text(44, y+14, d['templates'][v]['libelle'], 13)
        for i, k in enumerate(ORDER):
            n = ok[v, k]
            j = 5 if n == 10 else 4 if n == 9 else 3 if n >= 7 else 2 if n >= 5 else 1 if n >= 3 else 0
            s.rect(x0+w*i+1, y+1, w-2, 18, c['heat'][j], 3)
            if n < 10:
                light = (j <= 1) == (c['bg'] == '#ffffff')
                s.text(x0+w*i+w/2, y+14.5, n, 12, '#ffffff' if light else '#0b0b0b', 'middle', 600)
        y += 20
    s.text(28, h-16, 'Seuil, écart, croissance : la demande dépend d’un indicateur de trafic. Retard : elle dépend des tâches en retard.', 13, 'soft')
    return s


def echecs(d, c):
    known, n = Counter(), defaultdict(Counter)
    for f in d['fails']:
        cat = f['categorie']
        name = ('Trop agi' if 'trop' in cat or cat.startswith('ecrit alors') else
                'Pas assez agi' if cat.startswith('rien') or 'incompl' in cat else 'Pas de clôture' if 'cloture' in cat else 'Action mal exécutée')
        n[f['modele'], f['profil']][name] += 1; known[cat] += 1
    assert len(known) == 7, known
    s = Svg(1000, 430, 'Muse et Nano en font trop, Qwen n’en fait pas assez', 'Nombre d’échecs sur 530 tâches, selon leur nature.', c)
    mid, u = 640, 3.2
    for i, k in enumerate(ORDER):
        y = 122+i*44
        a, b, e, f = (n[k][z] for z in ('Pas assez agi', 'Action mal exécutée', 'Trop agi', 'Pas de clôture'))
        s.text(28, y+16, MODE[k], 14, weight=600)
        s.text(238, y+16, f'{a+b+e+f} échecs', 13, 'soft')
        x = mid-b*u/2
        s.rect(x-a*u-2, y, a*u, 22, 'less', 4); s.rect(x, y, b*u, 22, 'mid', 4); s.rect(x+b*u+2, y, e*u, 22, 'more', 4)
        if b*u > 24:
            s.text(mid, y+16, b, 13, '#0b0b0b' if c['bg'] == '#ffffff' else '#ffffff', 'middle', 600)
        s.text(x-a*u-9, y+16, a, 13, anchor='end', weight=600); s.text(x+b*u+e*u+9, y+16, e, 13, weight=600)
    for x, name, col in ((400, 'Pas assez agi', 'less'), (560, 'Action mal exécutée', 'mid'), (760, 'Trop agi', 'more')):
        s.rect(x, 85, 12, 12, col, 3); s.text(x+18, 96, name, 13, 'soft')
    s.text(28, 400, f'Hors barres : {sum(v["Pas de clôture"] for v in n.values())} échecs sans réponse finale. Détail par tâche dans results/echecs.csv.', 13, 'soft')
    return s


def signature(d, c):
    s = Svg(1000, 400, 'Muse sollicite le calcul, Nano et Qwen sollicitent la mémoire', 'Moyennes sur deux heures, 15 essais en parallèle, même carte.', c)
    g = d['more']['gpu']
    panels = (('Unités de calcul matriciel', 'part du temps actives', 'calcul_matriciel_pct', 1), ('Mémoire de la carte', 'part du temps en transfert', 'memoire_active_pct', 1),
              ('Puissance', 'part de la limite de 450 W', 'puissance_w', 1/4.5), ('Cache des conversations', 'part de l’espace réservé', 'cache_kv_pct', 1))
    for i, (t, sub, key, k) in enumerate(panels):
        x, y = 28+(i % 2)*486, 100+(i//2)*146
        s.text(x, y, t, 15, weight=650); s.text(x+394, y, sub, 13, 'soft', 'end')
        for j, r in enumerate(NAMES):
            v, yy = g[r][key]['moyenne']*k, y+16+j*32
            s.text(x, yy+16, NAMES[r], 13)
            s.rect(x+54, yy, 340, 22, 'panel', 4); s.bar(x+54, yy, 3.4*v, 22, r)
            s.text(x+404, yy+16, f'{fr(v, 1 if key == "cache_kv_pct" else 0)} %', 14, weight=600)
    s.text(28, 386, 'Le cache est réservé d’avance : la mémoire « occupée » (84 à 94 Gio) ne dit pas ce que les 15 essais utilisent vraiment.', 13, 'soft')
    return s


def chronologie(d, c):
    s = Svg(1000, 520, 'Deux heures de carte, minute par minute', 'Moyenne glissante sur une minute. La signature de chaque modèle reste stable du début à la fin.', c)
    for i, r in enumerate(NAMES):
        x0, rows = 74+i*312, d['gpu'][r]
        X = lambda t: x0+270*t/7020
        s.text(x0, 98, NAMES[r], 15, weight=650)
        for title, y0, top, unit, series in (('Puissance', 270, 500, 'W', (('puissance_w', r, 1),)),
                                             ('Activité', 460, 80, '%', (('memoire_active_pct', r, 1), ('calcul_matriciel_pct', r, .5)))):
            Y = lambda v: y0-130*v/top
            for v in ((0, 150, 300) if unit == 'W' else (0, 20, 40, 60)):
                s.line(x0, Y(v), x0+270, Y(v), 'axis' if v == 0 else 'grid')
                if i == 0:
                    s.text(x0-8, Y(v)+4, f'{v} {unit}', 13, 'soft', 'end')
            if unit == 'W':
                s.line(x0, Y(450), x0+270, Y(450), 'soft', 1.5, '6 4')
                s.text(x0+270, Y(450)-6, 'Limite 450 W', 12, 'soft', 'end')
            for key, col, op in series:
                v = [x[key] for x in rows]
                pts = [(X(rows[j]['seconde']), Y(sum(v[max(0, j-2):j+2])/len(v[max(0, j-2):j+2]))) for j in range(len(v))]
                s.path(pts, col, 2, op, y0 if unit == 'W' else None)
                if unit == '%':
                    m = sum(v)/len(v)
                    s.text(x0+270, Y(m)-13, ('Mémoire' if key[0] == 'm' else 'Calcul')+f' {fr(m)} %', 13, anchor='end', weight=600)
        for v, n in ((0, '0'), (1800, '30 min'), (3600, '1 h'), (5400, '1 h 30')):
            s.text(X(v), 480, n, 13, 'soft', 'middle')
    s.text(74, 506, 'En bas, trait plein : mémoire en transfert. Trait pâle : unités de calcul matriciel actives.', 13, 'soft')
    return s


def decodage(d, c):
    v = d['more']['serveur']
    s = Svg(1000, 440, 'Qwen calcule le plus vite chaque passe, mais n’en tire qu’un token', 'Une passe est un calcul complet du modèle. Muse et Nano y vérifient des tokens proposés d’avance.', c)
    for i, (title, key, unit, dec, top) in enumerate((('Durée d’une passe', 'ms_par_passe', 'ms', 0, 60), ('Tokens obtenus par passe', 'tokens_par_passe', '', 1, 4), ('Temps par token', 'ms_par_token', 'ms', 1, 26))):
        x = 28+i*320
        s.text(x, 104, title, 15, weight=650)
        for j, r in enumerate(NAMES):
            y = 118+j*30
            s.text(x, y+16, NAMES[r], 13); s.bar(x+50, y, 170*v[r][key]/top, 20, r)
            s.text(x+58+170*v[r][key]/top, y+15, f'{fr(v[r][key], dec)} {unit}', 13, weight=600)
        if i:
            s.text(x-26, 152, '÷' if i == 1 else '=', 22, 'soft', 'middle')
    s.text(28, 246, 'Tokens proposés d’avance et acceptés, selon leur rang', 15, weight=650)
    y0, Y = 396, lambda p: 396-125*p/80
    for p in (0, 20, 40, 60, 80):
        s.line(74, Y(p), 700, Y(p), 'axis' if p == 0 else 'grid'); s.text(66, Y(p)+4, f'{p} %', 13, 'soft', 'end')
    for r in ('muse', 'nano'):
        a = v[r]['acceptation_pct'][:7]
        pts = [(114+j*90, Y(p)) for j, p in enumerate(a)]
        s.path(pts, r, 2)
        for x, y in pts:
            s.dot(x, y, r, 5)
        s.text(pts[-1][0]+12, pts[-1][1]+(5 if r == 'muse' else 14), f'{NAMES[r]} {fr(a[-1], 1)} %', 13, weight=600)
    for j in range(7):
        s.text(114+j*90, y0+20, j+1, 13, 'soft', 'middle')
    for i, t in enumerate(('Propositions perdues :', f'Muse {fr(v["muse"]["propositions_perdues_pct"])} %, Nano {fr(v["nano"]["propositions_perdues_pct"])} %.', 'Qwen n’en fait aucune : son', 'serveur produit exactement', 'un token par passe.')):
        s.text(756, 286+i*20, t, 13, 'ink' if i < 2 else 'soft')
    s.text(700, y0+38, 'Rang du token proposé', 13, 'soft', 'end')
    return s


def temps_modele(d, c):
    s = Svg(1000, 290, 'Neuf dixièmes du temps servent à écrire des tokens', 'Répartition des 15 places d’essai pendant deux heures.', c)
    parts = (('generation_pct', 'Génération', 1), ('lecture_pct', 'Lecture de la demande', .55), ('autre_pct', 'Reste', .25))
    for j, r in enumerate(NAMES):
        v, y, x = d['more']['serveur'][r], 112+j*44, 100
        s.text(28, y+19, NAMES[r], 14, weight=600)
        for key, name, op in parts:
            w = 8.6*v[key]
            s.rect(x, y, w-2, 28, r, 4, op)
            if w > 60:
                s.text(x+12, y+19, f'{fr(v[key])} %', 13, '#ffffff' if op == 1 else 'ink', weight=600)
            elif key == 'autre_pct':
                s.text(x+8, y+19, f'{fr(v[key])} %', 12, weight=600)
            x += w
    x = 100
    for (_, name, op), w in zip(parts, (110, 190, 0)):
        s.rect(x, 82, 12, 12, 'soft', 3, op); s.text(x+18, 93, name, 13, 'soft'); x += w
    s.text(28, 266, 'Reste : outils du bureau simulé, réseau, préparation des requêtes et fin de campagne. L’attente en file est inférieure à 0,2 %.', 13, 'soft')
    return s


def couloirs(d, c):
    s = Svg(1000, 610, 'Les dix premières minutes, essai par essai', 'Chaque ligne est une des 15 places. Chaque barre est un essai, de sa demande à sa réponse.', c)
    span, x0, w = 600, 96, 868
    for m in range(0, 11, 2):
        x = x0+w*m/10
        s.line(x, 104, x, 556, 'grid'); s.text(x, 574, f'{m} min', 13, 'soft', 'middle')
    for i, r in enumerate(NAMES):
        top, t0, lanes = 112+i*156, d['start'][r], [0]*15
        t0 = min(t['start'] for t in d['trials'][r])
        s.text(28, top+14, NAMES[r], 15, weight=650)
        shown = done = 0
        for t in sorted(d['trials'][r], key=lambda t: t['start']):
            a, b = t['start']-t0, t['end']-t0
            if a >= span:
                break
            free = [j for j, v in enumerate(lanes) if v <= a+.5]
            j = free[0] if free else min(range(15), key=lambda j: lanes[j])
            lanes[j], shown = b, shown+1
            done += b <= span
            x, e = x0+w*a/span, x0+w*min(b, span)/span
            s.rect(x, top+j*8.4, max(1.5, e-x-1.2), 7, r, 2, 1 if t['profile'] == 'high' else .45)
            if not t['ok'] and b <= span:
                s.rect(e-5, top+j*8.4, 4, 7, 'bad', 1)
        s.text(28, top+34, fr(done), 14, weight=600); s.text(28, top+51, 'essais', 13, 'soft'); s.text(28, top+67, 'terminés', 13, 'soft')
    for x, op, name in ((96, .45, 'Léger ou sans raisonnement'), (340, 1, 'Fort ou avec raisonnement')):
        s.rect(x, 83, 22, 8, 'soft', 2, op); s.text(x+29, 92, name, 13, 'soft')
    s.rect(580, 82, 5, 10, 'bad', 1); s.text(592, 92, 'Fin en échec', 13, 'soft')
    return s


def relecture(d, c):
    s = Svg(1000, 440, 'Relire les essais les plus longs trouve beaucoup d’échecs', 'Part des échecs trouvés, selon la part d’essais relus en commençant par ceux qui ont généré le plus de tokens.', c)
    y0 = 370
    Y = lambda v: y0-250*v/100
    for i, r in enumerate(NAMES):
        x0 = 74+i*312
        X = lambda v: x0+270*v/100
        s.text(x0, 98, NAMES[r], 15, weight=650)
        for v in (0, 25, 50, 75, 100):
            s.line(x0, Y(v), x0+270, Y(v), 'axis' if v == 0 else 'grid')
            if i == 0:
                s.text(x0-8, Y(v)+4, f'{v} %', 13, 'soft', 'end')
        s.line(X(0), Y(0), X(100), Y(100), 'soft', 1.5, '6 4')
        s.text(X(72), Y(56), 'Au hasard', 12, 'soft')
        for v in (0, 20, 50, 100):
            s.text(X(v), y0+20, f'{v} %', 13, 'soft', 'middle')
        for p in ('high', 'light'):
            rows = sorted(d['first'][r, p], key=lambda t: -t['output'])
            bad, seen, pts = sum(not t['ok'] for t in rows), 0, [(X(0), Y(0))]
            for q, t in enumerate(rows, 1):
                seen += not t['ok']
                pts.append((X(100*q/530), Y(100*seen/bad)))
            s.path(pts, r, 3 if p == 'light' else 2, 1 if p == 'light' else .55)
        s.text(x0+270, Y(25), '20 % relus trouvent :', 13, 'soft', 'end')
        for j, p in enumerate(('light', 'high')):
            v = d['more']['reglages'][f'{r} {p}']['echecs_trouves_en_relisant_pct']['20']
            s.dot(X(20), Y(v), r, 5, hollow=p == 'high')
            name = MODE[r, p].split(' ')[1]
            s.text(x0+270, Y(16-9*j), f'{name} : {fr(v)} % des échecs', 13, anchor='end', weight=600)
    s.text(74, 420, 'Points : 20 % des essais relus. Trait épais : léger ou sans raisonnement. Trait fin : fort ou avec raisonnement.', 13, 'soft')
    return s


def raisonnement(d, c):
    s = Svg(1000, 360, 'Qwen 4 gagne surtout sur les séries d’actions',
            'Réussite sur les mêmes demandes avec les graines 42 et 1051. Les deux groupes sont disjoints.', c)
    groups = [
        ('Deux écritures ou plus attendues', lambda t: t['expected'] >= 2),
        ('Création directe d’un événement ou ajout d’un prospect',
         lambda t: d['templates'][t['group']]['libelle'] in ('Créer un événement', 'Ajouter un prospect')),
    ]
    for i, (name, keep) in enumerate(groups):
        y = 103 + 119*i
        s.text(28, y, name, 16, weight=650)
        for j, profile in enumerate(('light', 'high')):
            rows = [t for t in d['trials']['qwen'] if t['seed'] in (42, 1051) and t['profile'] == profile and keep(t)]
            n, ok = len(rows), sum(t['ok'] for t in rows)
            yy = y + 28 + j*33
            s.text(28, yy+5, ('Sans raisonnement', 'Avec raisonnement')[j], 15)
            s.rect(200, yy-9, 590, 18, 'grid', 4)
            s.bar(200, yy-9, 590*ok/n, 18, ('less', 'qwen')[j])
            s.text(970, yy+5, f'{ok}/{n}  ·  {fr(100*ok/n, 1)} %', 16, anchor='end', weight=600)
    s.text(28, 336, 'Les deux gabarits de création ont été repérés après lecture des résultats. Les 40 essais portent sur 20 demandes.', 14, 'soft')
    return s


FIGURES = (raisonnement, protocole, compromis, temps, gabarits, echecs, signature, chronologie, decodage, temps_modele, couloirs, relecture)

if __name__ == '__main__':
    d, folder = data(), ROOT/'figures'
    folder.mkdir(exist_ok=True)
    for f in FIGURES:
        for suffix, colors in THEMES.items():
            path, svg = folder/f'{f.__name__.replace("_", "-")}{suffix}.svg', f(d, colors).out()
            if '--check' in sys.argv:
                assert path.read_text() == svg, path.name
            else:
                path.write_text(svg)
    print(f'{len(FIGURES)} figures, versions claire et sombre')
