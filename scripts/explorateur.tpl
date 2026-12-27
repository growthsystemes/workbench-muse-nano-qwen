<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WorkBench · Explorateur des traces</title>
<style>
*{box-sizing:border-box}body{background:#f4f4ef;color:#172e3e;font:16px/1.45 system-ui;margin:0}main{max-width:1220px;margin:auto;padding:28px 4vw}h1{font:normal clamp(30px,5vw,47px) Georgia;margin:9px 0}h2{font-size:21px;margin:6px 0 0;overflow-wrap:anywhere}small,label,.meta{font-size:13px;color:#425b67}label{display:flex;flex-direction:column;gap:4px}select,input,button{background:white;border:1px solid #adbfbf;border-radius:6px;color:inherit;font:inherit;padding:9px;min-width:0}button{cursor:pointer}button:disabled{opacity:.4}button:hover:not(:disabled){background:#d4ede8}.controls,.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(204px,100%),1fr));gap:10px;margin:20px 0}.grid{grid-template-columns:repeat(2,minmax(0,1fr));margin:12px 0}.nav{display:flex;align-items:center;gap:8px}#cas{flex:1}article{background:white;border:1px solid #d6e0df;padding:15px;border-radius:8px;overflow-wrap:anywhere}.flow{display:flex;align-items:center;flex-wrap:wrap;gap:5px;margin:14px 0}.tool{font:12px/1.65 monospace;padding:4px 6px;border-radius:3px;background:#edf2f6}.write{background:#ffdfbc;color:#733921}.yes,.no{font-weight:bold;font-size:13px;color:#106451}.no{color:#ac3220}.head{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap}a{color:#14665b}.quick{display:flex;gap:7px;flex-wrap:wrap;margin:15px 0}.quick button{font-size:13px}.eyebrow{font-weight:bold;color:#17675e;letter-spacing:1.6px;font-size:12px}#count{margin:12px 0}p{max-width:920px;margin:10px 0}section{border-top:1px solid #cbd6d3;margin-top:22px;padding-top:12px}@media(max-width:720px){.grid{grid-template-columns:1fr}}
</style>
<main>
<div class="eyebrow">WORKBENCH &nbsp; / &nbsp; 25–26 DÉC. 2026</div>
<h1>Rejouer les traces, appel par appel</h1>
<p>10 934 essais consultables hors ligne. Les cases orangées représentent des appels d’écriture. Le banc publie les noms des outils, sans leurs arguments ni les textes de réponse.</p>
<div class="quick"><button data-case="calendar/108">Heure imposée</button><button data-case="calendar/84">Annulation en série</button><button data-case="multi_domain/129">17 écritures pour 1</button><button data-case="multi_domain/131">Création puis suppression</button><button data-case="customer_relationship_manager/25">Nouveau prospect</button></div>
<div class="controls">
<label>Campagne<select id="run"><option value="ref">Comparaison principale</option><option value="q">Qwen · les deux passages</option><option value="pilot">Pilote · 8 réglages</option></select></label>
<label>Graine<select id="seed"><option>42</option><option>1051</option><option>2077</option><option>3191</option><option value="all">Toutes</option></select></label>
<label>Cas à examiner<select id="filter"><option value="all">Tous les cas</option><option value="switch">Verdicts différents</option><option value="fix">Heure fixe et recherche</option><option value="more">Réussite avec surplus</option><option value="partial">Écritures partielles</option><option value="side">Effet de bord</option><option value="ko">Échec partout</option></select></label>
<label>Identifiant, gabarit ou outil<input type="search" id="query" placeholder="Ex. create_event"></label>
</div>
<div id="count" aria-live="polite"></div><div class="nav"><button id="prev" aria-label="Cas précédent">←</button><select id="cas" aria-label="Tâche"></select><button id="next" aria-label="Cas suivant">→</button></div>
<section id="detail"></section>
<p class="meta">Les filtres sélectionnent des tâches et affichent tous les essais correspondants de la campagne et de la graine choisies. Une graine partielle peut laisser certains profils absents. L’effet de bord désigne un état métier modifié avec résultat incorrect, hors graphiques. « Fin » indique la présence d’une réponse finale. Un appel peut être rejeté par l’outil.</p>
<a href="https://github.com/growthsystemes/workbench-muse-nano-qwen/tree/20a681fcd64274e30d5d578bd54e0acde169814d">Dépôt et protocole ↗</a>
</main><script>
const data=__DATA__;
const $=id=>document.getElementById(id);
const names={Ml:'Muse léger',Mh:'Muse fort',Nl:'Nano léger',Nh:'Nano fort',Ql:'Qwen sans',Qh:'Qwen avec',Pl:'Qwen sans · passage 1',Ph:'Qwen avec · passage 1'};
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let grouped;
function render(){
 const old=$('cas').value, q=$('query').value.toLowerCase().trim(),f=$('filter').value;
 const mode=$('run').value;
 grouped=new Map();
 for(const a of data){
  if(!(mode==='ref'?'MNQ':mode==='q'?'PQ':'D').includes(a[0][0])||($('seed').value!=='all'&&a[1]!= $('seed').value))continue;
  if(!grouped.has(a[2]))grouped.set(a[2],[]);
  grouped.get(a[2]).push(a);
 }
 for(const [k,v] of grouped){
  const show={all:true,switch:v.some(a=>a[5])&&v.some(a=>!a[5]),fix:v.some(a=>a[16]==='fixe'&&a[17]),more:v.some(a=>a[5]&&a[13].length>a[4]),partial:v.some(a=>a[13].length&&a[13].length<a[4]),side:v.some(a=>a[8]),ko:v.every(a=>!a[5])}[f];
  if(!show||!v.some(a=>[a[2],a[3],...a[12]].join(' ').toLowerCase().includes(q)))grouped.delete(k);
 }
 const keys=[...grouped.keys()].sort((a,b)=>a.localeCompare(b,'fr',{numeric:true}));
 $('cas').replaceChildren(...keys.map(k=>new Option(k+' · '+grouped.get(k)[0][3],k)));
 if(grouped.has(old))$('cas').value=old;
 const trials=[...grouped.values()].flat();
 $('count').textContent=trials.length?keys.length+' tâches · '+trials.length+' essais · '+trials.filter(a=>a[5]).length+' réussites · '+trials.filter(a=>a[8]).length+' effets de bord':'Aucun essai pour cette sélection.';
 detail();
}
function detail(){
 const rows=grouped.get($('cas').value)||[],i=$('cas').selectedIndex;
 $('prev').disabled=i<=0;$('next').disabled=i<0||i===grouped.size-1;
 if(!rows.length){$('detail').replaceChildren();return}
 rows.sort((a,b)=>a[1]-b[1]||Object.keys(names).indexOf(a[0])-Object.keys(names).indexOf(b[0])||a[0].localeCompare(b[0]));
 let html='<div class="eyebrow">'+esc(rows[0][2])+'</div><h2>'+esc(rows[0][3])+'</h2><p>Nombre d’actions de référence <b>'+rows[0][4]+'</b></p><div class="grid">';
 for(const [m,s,id,g,e,ok,state,end,se,calls,out,ms,t,w,line,run] of rows){
 const url='https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/20a681fcd64274e30d5d578bd54e0acde169814d/data/'+run+'/trials.jsonl#L'+line;
 html+='<article><div class="head"><b>'+esc(names[m]||m.slice(1))+' · '+s+'</b><span class="'+(ok?'yes':'no')+'">'+(ok?'Réussite':'Échec')+(se?' · effet de bord':'')+'</span></div><div class="meta">'+calls+' tours · '+w.length+' écriture(s) · '+out.toLocaleString('fr')+' tokens · '+(ms/1000).toFixed(1)+' s</div><div class="flow">'+(t.map(u=>'<span title="'+esc(u)+'" class="tool '+(w.includes(u)?'write':'')+'">'+esc(u.split('.').pop())+'</span>').join(' → ')||'Aucun appel enregistré')+'</div><div class="meta">État '+(state?'correct':'incorrect')+' · Fin '+(end?'oui':'non')+' · <a target="_blank" rel="noopener" href="'+url+'">'+esc(run)+' L'+line+' ↗</a></div></article>';
 }
 $('detail').innerHTML=html+'</div>';
}
for(const id of ['run','seed','filter','query'])$(id).oninput=()=>{if(id==='run')$('seed').value='42';render()};
$('cas').onchange=detail;
for(const step of [-1,1])$(step===1?'next':'prev').onclick=()=>{$('cas').selectedIndex+=step;detail()};
function focusCase(k){$('run').value='ref';$('seed').value='42';$('filter').value='all';$('query').value='';render();$('cas').value=k;detail()}
document.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>focusCase(b.dataset.case));
focusCase('calendar/108');
</script></html>
