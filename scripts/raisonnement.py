"""Recalcule les tables et l’explorateur de results/raisonnement. Python 3.10+."""
import argparse
import collections as C
import io
import csv
import json
from pathlib import Path
import random
import statistics

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true', help='Comparer aux résultats publiés sans écrire')
args = parser.parse_args()
SRC = Path(__file__).resolve().parents[1]
OUT = SRC / 'results/raisonnement'
if not args.check:
    OUT.mkdir(exist_ok=True)
G = json.loads((SRC/'data/gabarits.json').read_text(encoding='utf8'))
RUNS = [('muse','M'),('nano','N'),('qwen','Q'),('qwen-passage-1','P'),('qwen-pilote','D')]
PROFILES=['Ml','Mh','Nl','Nh','Ql','Qh']
SEEDS=[42,1051]
pairs=[('Ml','Mh'),('Nl','Nh'),('Ql','Qh')]
data={}
rows=[]
for run,letter in RUNS:
    with (SRC/'data'/run/'trials.jsonl').open(encoding='utf8') as f:
        for i,line in enumerate(f,1):
            a=json.loads(line)
            m=letter+{'light':'l','high':'h'}.get(a['profile'],a['profile'])
            g=G.get(a['group'],{})
            text=g.get('modele','')
            typ='autre'
            if '{natural_language_time}' in text and ('schedule' in text or text.startswith('Create')):
                typ='fixe'
            elif 'earliest time' in text or 'first time' in text:
                typ='libre'
            elif g.get('libelle')=='Ajouter un prospect':
                typ='prospect'
            t=a['tools']
            w=[u for u in t if u.split('.')[-1].startswith(('add_','create_','update_','delete_','send_','forward_','reply_'))]
            assert len(w)==a['writes'] and a['ok']==(a['state'] and a['terminal'] and not a['error'])
            search=None
            if 'calendar.create_event' in t:
                search='calendar.search_events' in t[:t.index('calendar.create_event')]
            e=a['expected']
            a.update(m=m,run=run,line=i,grp=g.get('libelle','Pilote'),typ=typ,search=search,w=w,
                     miss=0==len(w)<e,partial=0<len(w)<e,more=len(w)>e,
                     post=bool(w and t[-1] not in w),se=a['side_effect'])
            d=data.setdefault((m,a['seed']),{})
            assert a['case'] not in d
            d[a['case']]=a
            rows.append(a)
assert len(rows)==10934
for s in SEEDS:
    for m in PROFILES+['Pl','Ph']:
        if m.startswith('N') and s!=42: continue
        assert data[m,s].keys()==data['Ml',42].keys()
assert [sum(a['ok'] for a in data[m,42].values()) for m in PROFILES]==[490,481,481,488,403,479]

def publish(filename, content):
    path = OUT / filename
    if args.check:
        if path.read_text(encoding='utf8') != content:
            raise ValueError(f"{filename} ne correspond pas au calcul")
    else:
        path.write_text(content, encoding='utf8', newline='\n')


def export(name, table):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=table[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(table)
    publish(name + '.csv', buf.getvalue())


def paired(m,n,s,u=None):
    target=data[n,u or s]
    p=[(a,target[k]) for k,a in data[m,s].items() if k in target]
    assert all((a['group'],a['expected'])==(b['group'],b['expected']) for a,b in p)
    return p

def metrics(q):
    z=dict(n=len(q))
    for k in ['ok','se','miss','partial','more','post','output','terminal','cuts']:
        z[k]=sum(a[k] for a in q)
    z.update(ok_plus=sum(a['more'] and a['ok'] for a in q),
             surplus_ok=sum(max(0,a['writes']-a['expected']) for a in q if a['ok']),
             ok_sans=sum(a['miss'] and a['ok'] for a in q),
             se_partiel=sum(a['se'] and a['partial'] for a in q),
             partiel_un=sum(a['partial'] and a['writes']==1 for a in q),
             partiel_fin=sum(a['partial'] and a['terminal'] for a in q),
             tours_max=max((a['calls'] for a in q),default=0),
             tours_mediane=statistics.median(a['calls'] for a in q) if q else None)
    return z

def transition(p):
    z=dict(n=len(p))
    for label,va,vb in [('gain',False,True),('perte',True,False),('deux_ok',True,True),('deux_ko',False,False)]:
        q=[(a,b) for a,b in p if a['ok']==va and b['ok']==vb]
        z[label]=len(q)
        z['jetons_'+label]=sum(b['output']-a['output'] for a,b in q)
    z.update(delta_ok=z['gain']-z['perte'],delta_se=sum(b['se']-a['se'] for a,b in p),
             delta_tokens=sum(b['output']-a['output'] for a,b in p),
             meme_sequence=sum(a['tools']==b['tools'] for a,b in p),
             post_A=sum(a['post'] and a['ok'] and b['ok'] for a,b in p),
             post_B=sum(b['post'] and a['ok'] and b['ok'] for a,b in p))
    return z

filters={'total':lambda a:True,'aucune':lambda a:a['expected']==0,'une':lambda a:a['expected']==1,
         '0-1':lambda a:a['expected']<2,'2+':lambda a:a['expected']>=2,
         '2-5':lambda a:2<=a['expected']<=5,'6+':lambda a:a['expected']>=6,
         'partiel':lambda a:a['partial'],'direct':lambda a:a['grp'] in ('Créer un événement','Ajouter un prospect'),
         'hors_direct':lambda a:a['grp'] not in ('Créer un événement','Ajouter un prospect'),
         'fixe':lambda a:a['typ']=='fixe','prospect':lambda a:a['typ']=='prospect',
         'analyse':lambda a:a['family']=='analytics'}
for typ in ('fixe','libre'):
    for v in (True,False):
        filters[typ+('_avec' if v else '_sans')]=lambda a,t=typ,x=v:a['typ']==t and a['search']==x
summary=[]
for (m,s),d in data.items():
    for label,keep in filters.items():
        summary.append(dict(profil=m,graine=s,segment=label,**metrics([a for a in d.values() if keep(a)])))
for s in SEEDS:
    for label,keep in filters.items():
        summary.append(dict(profil='profils_complets',graine=s,segment=label,**metrics(
            [a for m in PROFILES if len(data[m,s])==530 for a in data[m,s].values() if keep(a)])))
export('segments',summary)
trans=[]
for m,n in pairs+[('Pl','Ql'),('Ph','Qh'),('Ml','Qh')]:
    for s in SEEDS:
        p=paired(m,n,s)
        for label,keep in filters.items():
            if label.endswith(('_avec','_sans')) or label=='partiel': continue
            trans.append(dict(A=m,B=n,graine=s,segment=label,**transition([(a,b) for a,b in p if keep(a)])))
        for g in G:
            q=[(a,b) for a,b in p if a['group']==g]
            trans.append(dict(A=m,B=n,graine=s,segment=G[g]['libelle'],**transition(q)))
for profile in ['light-old','light-qwen','light-qwen0','high-qwen']:
    mode,param=profile.split('-')
    m,n=[f'D{mode}-{x}-{param}' for x in ['muse','hist']]
    trans.append(dict(A=m,B=n,graine=42,segment='pilote',**transition(paired(m,n,42))))
export('transitions',trans)
switch=[]
for m in ['Ml','Mh','Ql','Qh']:
    for a,b in paired(m,m,42,1051):
        if a['typ']!='fixe' or {a['search'],b['search']}!={True,False}:continue
        x,y=(a,b) if a['search'] else (b,a)
        switch.append(dict(profil=m,cas=x['case'],gabarit=x['grp'],graine_avec=x['seed'],ok_avec=x['ok'],
                           graine_sans=y['seed'],ok_sans=y['ok']))
export('agenda_paires',switch)
plans=[]
for m,n in pairs:
    # Apprendre le choix du mode sur les neuf autres variantes, graine 42.
    by_group = C.defaultdict(dict)
    for x, y in paired(m, n, 42):
        by_group[x['group']][x['case']] = x['ok'] - y['ok']
    assert all(len(group)==10 for group in by_group.values())
    for s in SEEDS:
        p=paired(m,n,s)
        if len(p)!=530:continue
        for rule in ['leger','fort','direct','historique']:
            def light(a):
                if rule=='historique':
                    group = by_group[a['group']]
                    return sum(group.values()) - group[a['case']] >= 2
                return rule=='leger' or (rule=='direct' and filters['direct'](a))
            q=[a if light(a) else b for a,b in p]
            plans.append(dict(modele=m[0],graine=s,regle=rule,n_leger=sum(a['m']==m for a in q),**metrics(q)))
export('simulation',plans)
agree=[]
for s in SEEDS:
    p=paired('Ml','Qh',s)
    for k in ['tools','w','writes']:
        for v in [True,False]:
            q=[(a,b) for a,b in p if (a[k]==b[k])==v]
            agree.append(dict(graine=s,critere=k,accord=v,**transition(q),
                              se_Ml=sum(a['se'] for a,b in q),se_Qh=sum(b['se'] for a,b in q)))
export('accord',agree)
# Rééchantillonnage conjoint des gabarits par domaine. Le poids d'un
# gabarit s'applique à toutes ses variantes, graines et configurations.
domains=C.defaultdict(list)
for g in G:
    domains[next(x['family'] for x in data['Ml',42].values() if x['group']==g)].append(g)
rng=random.Random(27122026)
draws=[C.Counter(g for gs in domains.values() for g in rng.choices(gs,k=len(gs))) for _ in range(5000)]
def interval(label,p,key,selector):
    stat=C.defaultdict(lambda:[0,0])
    for a,b in p:
        if selector(a):
            r=stat[a['group']]
            r[0]+=b[key]-a[key]
            r[1]+=1
    def score(draw):
        den=sum(draw[g]*v[1] for g,v in stat.items())
        if den:return 100*sum(draw[g]*v[0] for g,v in stat.items())/den
    vals=sorted(v for d in draws if (v:=score(d)) is not None)
    return dict(comparaison=label,mesure=key,paires=sum(v[1] for v in stat.values()),gabarits=len(stat),
                points=round(score(C.Counter(G.keys())),2),bas=round(vals[int(.025*len(vals))],2),
                haut=round(vals[int(.975*len(vals))],2),tirages=len(vals))
ci=[]
for m,n in pairs+[('Ml','Qh'),('Pl','Ql'),('Ph','Qh')]:
    p=paired(m,n,42)+([] if m=='Nl' else paired(m,n,1051))
    for field in ['ok','se']:
        for label in ['total','0-1','2+']:
            ci.append(interval(f'{n}-{m} {label}',p,field,filters[label]))
export('intervalles',ci)
# Index des appels. Les noms complets restent disponibles dans les JSONL.
out=[dict(run=a['run'],ligne=a['line'],profil=a['m'],graine=a['seed'],cas=a['case'],gabarit=a['grp'],
          type=a['typ'],attendu=a['expected'],ecritures=a['writes'],recherche_avant_creation=a['search'],
          ok=a['ok'],etat=a['state'],fin=a['terminal'],effet=a['se'],tours=a['calls'],jetons=a['output'],
          ms=a['ms'],sequence=' > '.join(a['tools'])) for a in rows]
export('traces',out)
template = SRC / 'scripts/explorateur.tpl'
packed=[[a['m'],a['seed'],a['case'],a['grp'],a['expected'],a['ok'],a['state'],a['terminal'],a['se'],
             a['calls'],a['output'],a['ms'],a['tools'],a['w'],a['line'],a['run'],a['typ'],a['search']] for a in rows]
payload=json.dumps(packed,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
publish('explorateur.html', template.read_text(encoding='utf8').replace('__DATA__',payload))
print(len(rows),'traces vérifiées.',len(switch),'paires avec changement de recherche agenda.')
