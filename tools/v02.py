import re,sys
p='src/app.html';s=open(p).read()
def rep(a,b):
    global s
    assert a in s, 'MISSING: '+a[:80]
    s=s.replace(a,b,1)
def block(start,end_marker,new):
    """replace from start (inclusive) to end_marker (exclusive)"""
    global s
    i=s.index(start); j=s.index(end_marker,i+len(start))
    s=s[:i]+new+s[j:]

# ---------- CSS ----------
rep(".mini{position:absolute;left:10px;right:10px;bottom:86px;",".mini{position:absolute;left:10px;right:10px;bottom:calc(84px + env(safe-area-inset-bottom,0px));")
rep(".view{flex:1;overflow-y:auto;padding:8px 18px 160px;",".view{flex:1;overflow-y:auto;padding:8px 18px calc(170px + env(safe-area-inset-bottom,0px));")
rep(".toast{",""".cv img{width:100%;height:100%;object-fit:cover;display:block}
.mos img{width:100%;height:100%;object-fit:cover;display:block}
.empty{color:var(--mute);font-size:14px;padding:10px 0 20px}
.src{display:inline-flex;align-items:center;gap:5px;font-size:11px;font-weight:700;color:var(--mute);margin-top:4px}
.ytslot{width:100%;aspect-ratio:16/9;border-radius:12px;background:#000}
#ytwrap{position:absolute;z-index:5;border-radius:12px;overflow:hidden;background:#000;box-shadow:0 18px 40px rgba(0,0,0,.4)}
#ytwrap.dock{left:14px;right:14px;height:200px;bottom:calc(150px + env(safe-area-inset-bottom,0px));z-index:3}
#ytwrap iframe{width:100%;height:100%;display:block;border:0}
.add{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;flex:none;color:var(--acc)}
.toast{""")
# YouTube container in the device
rep('<section class="sheet" id="queue"></section>','<div id="ytwrap" hidden><div id="yt"></div></div>\n    <section class="sheet" id="queue"></section>')

# ---------- data ----------
block("const T=[","let uid=0;","""const T=[],PL=[],SP=[];
const P=[{n:'Toi',k:'toi',c:'a1',w:''}];
const F=[];
const ini=x=>x.k==='toi'?'A':x.n[0];
const pp=k=>P.find(x=>x.k===k)||{n:k};
const avs=()=>`<span class="pair">${P.map(x=>`<span class="av ${x.c}">${ini(x)}</span>`).join('')}</span>`;
const norm=s=>(s||'').toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
function addT(o){const k=T.findIndex(x=>(o.id&&x.id===o.id)||(norm(x.t)===norm(o.t)&&norm(x.a)===norm(o.a)));if(k>-1){const x=T[k];if(!x.art&&o.art)x.art=o.art;if(!x.prev&&o.prev)x.prev=o.prev;return k}T.push(o);return T.length-1}
/* catalogue Apple (recherche, pochettes, extraits) */
const hi=u=>u?u.replace(/\\/\\d+x\\d+bb\\./,'/600x600bb.'):'';
const fromIT=r=>({t:r.trackName,a:r.artistName,al:r.collectionName||'',d:30,full:Math.round((r.trackTimeMillis||0)/1000),art:hi(r.artworkUrl100),prev:r.previewUrl||'',id:'it'+r.trackId,by:'toi'});
async function itSearch(q,lim=25){const r=await fetch(`https://itunes.apple.com/search?term=${encodeURIComponent(q)}&country=FR&media=music&entity=song&limit=${lim}`);if(!r.ok)throw new Error('http');const j=await r.json();return (j.results||[]).filter(x=>x.kind==='song').map(fromIT)}
async function resolve(i){const t=T[i];if(!t||(t.art&&t.prev)||t.tried)return;t.tried=1;try{const r=await itSearch(t.t+' '+t.a,5);const m=r.find(x=>norm(x.t)===norm(t.t))||r[0];if(m){t.art=t.art||m.art;t.prev=t.prev||m.prev;t.al=m.al;t.full=m.full}}catch(e){}}
let TOP=[],topErr=false;
async function loadTop(){try{const r=await fetch('https://rss.applemarketingtools.com/api/v2/fr/music/most-played/30/songs.json');const j=await r.json();TOP=j.feed.results.map(x=>addT({t:x.name,a:x.artistName,d:30,art:hi(x.artworkUrl100),prev:'',id:'it'+x.id,by:'toi'}));}catch(e){topErr=true}if(S.tab==='home')render()}
/* résolution des pochettes en arrière-plan (limite Apple ~20 requêtes/min) */
const RQ=[];let rqOn=false;
function want(ids){ids.forEach(i=>{if(T[i]&&!T[i].art&&!T[i].tried&&!RQ.includes(i))RQ.push(i)});if(!rqOn)rqRun()}
async function rqRun(){rqOn=true;while(RQ.length){const i=RQ.shift();await resolve(i);document.querySelectorAll(`[data-ti="${i}"]`).forEach(el=>{el.innerHTML=cover(T[i])});saveMine();saveLiked();await new Promise(r=>setTimeout(r,3200))}rqOn=false}
const cvi=(i,cls='',st='')=>cv(T[i],cls,st).replace('<span class="cv','<span data-ti="'+i+'" class="cv');
""")
# lyrics: real (LRCLIB)
block("const LP=[","let lyIdx=-1;","""function lyrics(i){return (S.ly&&S.ly.i===i&&S.ly.lines)||[]}
async function fetchLyrics(i){const t=T[i];S.ly={i,loading:1};renderNow();try{const r=await fetch(`https://lrclib.net/api/get?artist_name=${encodeURIComponent(t.a)}&track_name=${encodeURIComponent(t.t)}`);const j=r.ok?await r.json():{};const lines=(j.syncedLyrics||'').split('\\n').map(l=>{const m=l.match(/^\\[(\\d+):(\\d+(?:\\.\\d+)?)\\]\\s*(.*)$/);return m?{s:+m[1]*60+ +m[2],l:m[3]}:null}).filter(x=>x&&x.l);S.ly={i,lines:lines.length?lines:null,plain:j.plainLyrics||''}}catch(e){S.ly={i,lines:null,plain:''}}if(S.lyr)renderNow()}
""")
# remove synth engine
block("/* moteur audio : musique originale générée en direct */","function cover(o){","")
# cover with real artwork
rep("function cover(o){","function cover(o){\n  if(o.art)return `<img src=\"${String(o.art).replace(/[\"<>]/g,'')}\" alt=\"\" loading=\"lazy\">`;\n  if(!o.h){const h=hs((o.a||'')+(o.t||''));o.h=[h%360,(h%360+40)%360];o.p='ini';o.ini=(o.a||o.t||'?').split(/\\s+/).slice(0,2).map(w=>w[0]||'').join('').toUpperCase()}")
# state
block("const S={","try{const v=JSON.parse","const S={tab:'home',cur:-1,pos:0,play:false,shuf:false,rep:0,liked:new Set(),q:[],jam:false,lib:'Playlists',ui:'spotify',mode:'sombre',ac:0,pip:true,shufDef:false,vol:80,lyr:false,mine:[],ytk:'',src:'',res:[],recent:[],ly:null,sel:new Set()};\n")
rep("['ui','mode','ac','pip','shufDef'].forEach","['ui','mode','ac','pip','shufDef','ytk'].forEach")
rep("shufDef:S.shufDef}))}catch(e){}};","shufDef:S.shufDef,ytk:S.ytk}))}catch(e){}};\nfunction saveLiked(){try{localStorage.setItem('onde-liked',JSON.stringify([...S.liked].map(i=>{const t=T[i];return {t:t.t,a:t.a,art:t.art||'',prev:t.prev||'',id:t.id||''}})))}catch(e){}}\ntry{(JSON.parse(localStorage.getItem('onde-liked')||'[]')).forEach(o=>S.liked.add(addT({...o,d:30,by:'toi'})))}catch(e){}")
# jam card
rep("function jamCard(){return S.jam?`<button class=\"jamcard nb\" data-go=\"jam\">${avs()}<span><b>Jam du soir · ${P.length} en ligne</b><small>${esc(T[S.cur].t)}, en direct pour tous</small></span></button>`:''}",
"function jamCard(){return S.jam?`<button class=\"jamcard nb\" data-go=\"jam\">${avs()}<span><b>Jam en cours · ${P.length}/10</b><small>${T[S.cur]?esc(T[S.cur].t):'Ajoute des titres à la file'}</small></span></button>`:''}")
# views
block("function home(){","function search(){","""function home(){
  const h=new Date().getHours(),g=h<12?'Bonjour':h<18?'Bon après-midi':'Bonsoir',A=S.ui==='apple';
  const lists=[...(S.liked.size?[`<button class="${A?'tile':'qk'}" data-liked="1">${cv({t:'Titres likés',a:'',h:[accHue(),(accHue()+30)%360],p:'heart'})}${A?`<b>Titres likés</b><small>${S.liked.size} titres</small>`:'<span>Titres likés</span>'}</button>`]:[]),...S.mine.map((p,k)=>`<button class="${A?'tile':'qk'}" data-mine="${k}">${mosaic(p.ids)}${A?`<b>${esc(p.t)}</b><small>${p.ids.length} titres</small>`:`<span>${esc(p.t)}</span>`}</button>`)];
  const top=TOP.length?`<h2>Top France${A?' ›':''}</h2><div class="row">${TOP.map((i,k)=>`<button class="tile" data-play="${i}" data-ctx="top" data-k="${k}">${cvi(i)}<b>${esc(T[i].t)}</b><small>${esc(T[i].a)}</small></button>`).join('')}</div>`:`<p class="empty">${topErr?'Pas de connexion : le Top France n’a pas pu être chargé.':'Chargement du Top France…'}</p>`;
  const rec=S.recent.length?`<h2>Écoutés récemment${A?' ›':''}</h2><div class="row">${S.recent.map(i=>`<button class="tile" data-play="${i}">${cvi(i)}<b>${esc(T[i].t)}</b><small>${esc(T[i].a)}</small></button>`).join('')}</div>`:'';
  const noLists=!lists.length?`<button class="imp nb" data-act="import"><span class="dot">${ic('dl',18)}</span><span style="flex:1">Importe tes playlists Spotify<small>Fichier d’export Spotify ou liste collée</small></span></button>`:'';
  if(A){const h1=TOP[0];return `<div class="top"><h1 class="xl">Écouter</h1>${me()}</div>
  ${h1!==undefined?`<button class="hero" data-play="${h1}" data-ctx="top" data-k="0">${cvi(h1)}<span><small>N°1 EN FRANCE</small>${esc(T[h1].t)} · ${esc(T[h1].a)}</span></button>`:''}
  ${jamCard()}${rec}${lists.length?`<h2>Tes playlists ›</h2><div class="row">${lists.join('')}</div>`:noLists}${top}`}
  return `<div class="top"><h1>${g}</h1>${me()}</div>
  ${jamCard()}${lists.length?`<div class="quick">${lists.slice(0,6).join('')}</div>`:noLists}${rec}${top}`;
}
""")
block("function search(){","function library(){","""function search(){
  const G=[['Pop',340],['Rap FR',14],['Électro',260],['Jazz',30],['Chill',180],['Rock',0],['Afro',45],['Classique',210]];
  return `<div class="top"><h1 class="${S.ui==='apple'?'xl':''}">Rechercher</h1>${me()}</div>
  <label class="search nb on">${ic('search')}<input id="q" placeholder="Titres, artistes" autocomplete="off" enterkeyhint="search"></label>
  <div id="res"><h2>Parcourir</h2><div class="genres">${G.map(([n,h])=>`<button class="genre" data-genre="${n}" style="background:hsl(${h} 55% 42%)">${n}<i></i></button>`).join('')}</div></div>`;
}
let sTok=0;
async function doSearch(q){const tok=++sTok,box=$('res');if(!box)return;box.innerHTML='<p class="empty">Recherche…</p>';
  try{const r=await itSearch(q,30);if(tok!==sTok||!$('res'))return;S.res=r.map(addT);
    box.innerHTML=S.res.length?S.res.map((i,k)=>`<div class="li"><button data-play="${i}" data-ctx="res" data-k="${k}" style="display:flex;gap:12px;align-items:center;flex:1;text-align:left;overflow:hidden">${cvi(i)}<div style="overflow:hidden"><b>${esc(T[i].t)}</b><small>${esc(T[i].a)}${T[i].al?' · '+esc(T[i].al):''}</small></div></button><button class="add nb" data-addq="${i}" aria-label="Ajouter à la file">${ic('plus',18)}</button></div>`).join(''):`<p class="empty">Aucun résultat pour « ${esc(q)} »</p>`}
  catch(e){if(tok===sTok&&$('res'))$('res').innerHTML='<p class="empty">Pas de connexion. Vérifie ton réseau et réessaie.</p>'}}
""")
block("function library(){","function jam(){","""function library(){
  const Fi=['Playlists','Titres','Artistes'],L2=[...S.liked];
  let body='';
  if(S.lib==='Playlists')body=(S.liked.size?`<button class="li" data-liked="1">${cv({t:'Titres likés',a:'',h:[accHue(),(accHue()+30)%360],p:'heart'})}<div><b>Titres likés</b><small>${S.liked.size} titre${S.liked.size>1?'s':''}</small></div></button>`:'')+S.mine.map((p,k)=>`<button class="li" data-mine="${k}">${mosaic(p.ids)}<div><b>${esc(p.t)}</b><small>Ta playlist · ${p.ids.length} titres</small></div></button>`).join('')||'<p class="empty">Aucune playlist pour l’instant. Importe tes playlists Spotify ou aime des titres avec le cœur.</p>';
  if(S.lib==='Titres')body=L2.length?L2.map(i=>`<button class="li ${i===S.cur?'cur':''}" data-play="${i}">${cvi(i)}<div><b>${esc(T[i].t)}</b><small>${esc(T[i].a)}</small></div><span class="heart on">${ic('heart',18)}</span></button>`).join(''):'<p class="empty">Les titres que tu aimes avec le cœur apparaissent ici.</p>';
  if(S.lib==='Artistes'){const ids=[...L2,...S.mine.flatMap(p=>p.ids)],seen=new Map();ids.forEach(i=>{if(!seen.has(T[i].a))seen.set(T[i].a,i)});body=seen.size?[...seen].map(([a,i])=>`<button class="li" data-q="${esc(a)}">${cvi(i,'','border-radius:50%')}<div><b>${esc(a)}</b><small>Artiste</small></div></button>`).join(''):'<p class="empty">Aucun artiste pour l’instant.</p>'}
  return `<div class="top"><h1 class="${S.ui==='apple'?'xl':''}">Bibliothèque</h1><button class="ib nb" data-act="import" aria-label="Importer">${ic('plus')}</button>${me()}</div>
  <div class="chips">${Fi.map(f=>`<button class="chip nb ${S.lib===f?'on':''}" data-lib="${f}">${f}</button>`).join('')}</div>
  ${S.lib==='Playlists'?`<button class="imp nb" data-act="import"><span class="dot">${ic('dl',18)}</span><span style="flex:1">Importer mes playlists Spotify<small>${S.mine.length?S.mine.length+' playlist'+(S.mine.length>1?'s':'')+' importée'+(S.mine.length>1?'s':''):'Fichier d’export Spotify ou liste collée'}</small></span>${ic('back',18).replace('m15 6-6 6 6 6','m9 6 6 6-6 6')}</button>`:''}${body}`;
}
""")
block("function jam(){","function uiPrev(","""function jam(){
  if(!S.jam)return `<div class="top"><h1>Jam</h1>${me()}</div>
  <div class="jamhead"><span class="pair"><span class="av a1">A</span><span class="av" style="background:var(--card);color:var(--mute)">+</span></span><h1>Écoutez ensemble</h1><p style="color:var(--mute)">De 2 à 10 personnes, chacun chez soi, même titre au même moment. Gratuit, avec un compte Onde.</p></div>
  <button class="btn nb wide" data-act="startjam">Démarrer un Jam</button>`;
  return `<div class="top"><h1>Jam</h1><button class="btn nb" data-act="endjam">Quitter</button></div>
  <div class="jamhead">${avs()}<h1>Ton Jam</h1><p><span class="pulse"></span>${P.length}/10 · ${S.play?'en écoute':'en pause'}</p></div>
  <div class="panel nb"><b>Inviter des amis</b><small style="display:block;color:var(--mute);font-size:13px;margin-top:4px">Les comptes Onde et les invitations arrivent dans la prochaine version. Tout le monde pourra contrôler la lecture.</small></div>
  <h2 style="margin-bottom:2px">File partagée</h2><p style="color:var(--mute);font-size:13px;margin-bottom:8px">Dans l'ordre d'ajout. Tout le monde peut la modifier.</p>
  ${S.q.length?S.q.map((i,k)=>`<div class="li"><button data-play="${i}" style="display:flex;gap:12px;align-items:center;flex:1;text-align:left;overflow:hidden">${cvi(i)}<div style="overflow:hidden"><b>${esc(T[i].t)}</b><small>Ajouté par toi</small></div></button><button class="ib" data-up="${k}" aria-label="Monter" ${k?'':'disabled style="opacity:.25"'}>${ic('back',18).replace('m15 6-6 6 6 6','m6 15 6-6 6 6')}</button><button class="ib" data-rm="${k}" aria-label="Retirer">${ic('x',18)}</button></div>`).join(''):'<p class="empty">La file est vide. Ajoute des titres avec le bouton + dans la recherche.</p>'}`;
}
""")
block("function plData(){","function pl(){","""function plData(){const v=S.pv;if(v.m!==undefined){const p=S.mine[v.m];return {t:p.t,ids:p.ids,sub:'Toi',cov:mosaic(p.ids,'width:220px;height:220px')}}
  return {t:'Titres likés',ids:[...S.liked],sub:'Toi',cov:cv({t:'Titres likés',a:'',h:[accHue(),(accHue()+30)%360],p:'heart'},'','width:220px;height:220px')}}
""")
rep("function pl(){const d=plData(),tot=d.ids.reduce((a,i)=>a+T[i].d,0);","function pl(){const d=plData();setTimeout(()=>want(d.ids.slice(0,40)),300);")
rep("<p>${esc(d.sub)} · ${d.ids.length} titres · ${Math.round(tot/60)} min</p>","<p>${esc(d.sub)} · ${d.ids.length} titre${d.ids.length>1?'s':''}</p>")
rep("<span class=\"n\">${k+1}</span>${cv(T[i])}","<span class=\"n\">${k+1}</span>${cvi(i)}")
rep("const u=[...new Set(ids)].slice(0,4);if(u.length<4)return cv(T[ids[0]],'',st);return `<span class=\"cv mos\" style=\"${st}\">${u.map(i=>`<span>${cover(T[i])}</span>`).join('')}</span>`",
    "const u=[...new Set(ids)].slice(0,4);if(!u.length)return cv({t:'',a:'',h:[accHue(),accHue()],p:'waves'},'',st);if(u.length<4)return cvi(ids[0],'',st);return `<span class=\"cv mos\" style=\"${st}\">${u.map(i=>`<span data-ti=\"${i}\">${cover(T[i])}</span>`).join('')}</span>`")
# settings
rep("""  <h3>Comptes</h3>
  <button class="imp nb" data-act="import"><span class="dot">${ic('dl',18)}</span><span style="flex:1">Importer depuis Spotify<small>${S.spc?'Compte connecté':'Non connecté'}</small></span></button>
  <p style="color:var(--mute);font-size:12px;text-align:center;margin-top:16px">Onde est gratuite · version maquette</p>""",
"""  <h3>Écoute en entier (YouTube)</h3>
  <div class="panel nb"><p style="font-size:13px;color:var(--mute);margin-bottom:10px">${S.ytk?'Clé enregistrée : les titres se lancent en entier dans le lecteur YouTube.':'Sans clé, Onde joue des extraits de 30 s. Colle ta clé API YouTube pour écouter les titres en entier.'}</p><input id="ytk" class="fld nb on" placeholder="Clé API YouTube" value="${esc(S.ytk)}" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="btn nb wide" data-act="ytsave">Enregistrer</button></div>
  <h3>Bibliothèque</h3>
  <button class="imp nb" data-act="import"><span class="dot">${ic('dl',18)}</span><span style="flex:1">Importer depuis Spotify<small>Fichier d’export ou liste collée</small></span></button>
  <p style="color:var(--mute);font-size:12px;text-align:center;margin-top:16px">Onde est gratuite et sans pub · Catalogue et pochettes : Apple Music · Paroles : LRCLIB</p>""")
# render search wiring
rep("""if(S.tab==='search'){const q=$('q');q.oninput=()=>{const v=q.value.trim().toLowerCase();const r=T.map((t,i)=>[t,i]).filter(([t])=>(t.t+' '+t.a).toLowerCase().includes(v));$('res').innerHTML=!v?'':r.length?r.map(([t,i])=>`<button class="li" data-play="${i}">${cv(t)}<div><b>${esc(t.t)}</b><small>Titre · ${esc(t.a)}</small></div></button>`).join(''):`<p style="color:var(--mute);padding:20px 0">Aucun résultat pour « ${esc(q.value)} »</p>`;if(!v)render()}}""",
"""if(S.tab==='search'){const q=$('q');let dt;q.oninput=()=>{clearTimeout(dt);const v=q.value.trim();if(v.length<2){if(!v)render();return}dt=setTimeout(()=>doSearch(v),350)};if(S.sq){q.value=S.sq;doSearch(S.sq);S.sq=''}}""")
# renderNow
rep("function renderNow(){\n  const t=T[S.cur],A=S.ui==='apple',dk=isDark();","function renderNow(){\n  const t=T[S.cur],A=S.ui==='apple',dk=isDark();\n  if(!t){$('mini').hidden=true;$('ytwrap').hidden=true;return}$('mini').hidden=false;")
rep("${S.jam?`${ic('jam',13)} Jam du soir · ${P.length} en ligne`:esc(t.a)}","${S.jam?`${ic('jam',13)} Jam · ${P.length}/10`:esc(t.a)}")
rep("hsl(${t.h[0]} 60% 45%)","${t.h?`hsl(${t.h[0]} 60% 45%)`:'var(--acc)'}")
rep("<small>${S.jam?'Lecture depuis le Jam':'Lecture depuis la bibliothèque'}</small><b>${S.jam?'Jam du soir':'Titres likés'}</b>","<small>${S.jam?'Lecture depuis le Jam':'En lecture'}</small><b>${S.src==='yt'?'YouTube':'Extrait 30 s · Apple Music'}</b>")
rep("<div class=\"art\">${cv(t,S.play?'':'paused')}</div>","<div class=\"art\">${S.src==='yt'?'<div id=\"ytslot\" class=\"ytslot\"></div>':cv(t,S.play?'':'paused')}</div>")
rep("<span class=\"live\"><span class=\"pulse\"></span>Léa, Tom et Inès écoutent</span>","<span class=\"live\"><span class=\"pulse\"></span>Jam en cours</span>")
i=s.index("${S.lyr&&t.imp?`<section class=\"lyr\">"); j=s.index("</section>`:''}`;",i)+len("</section>`:''}`;")
s=s[:i]+"""${S.lyr?`<section class="lyr"><div class="status" style="padding-inline:4px"><span>9:41</span><span></span></div><div class="lyh">${cv(t)}<div><b>${esc(t.t)}</b><small>${esc(t.a)}</small></div>${S.src==='yt'&&lyrics(S.cur).length?'<span class="lysync"><span class="pulse"></span>Synchronisé</span>':''}<button class="ib nb" data-act="lyrics" aria-label="Fermer les paroles">${ic('down')}</button></div>${(()=>{const L=S.ly&&S.ly.i===S.cur?S.ly:null;if(!L||L.loading)return '<p style="margin:auto;color:var(--mute)">Recherche des paroles…</p>';if(L.lines)return `<div class="lyl" id="lyl">${L.lines.map((x,k)=>`<button data-seek="${x.s}" id="ly${k}">${esc(x.l)}</button>`).join('')}</div>${S.src!=='yt'?'<p style="color:var(--mute);font-size:12px;text-align:center;padding:8px 0">Synchronisation active avec l’écoute en entier (YouTube).</p>':''}`;if(L.plain)return `<div class="lyl" style="padding:20px 0;white-space:pre-wrap;font-size:20px;font-weight:700;line-height:1.4">${esc(L.plain)}</div>`;return '<p style="margin:auto;color:var(--mute)">Paroles introuvables pour ce titre.</p>'})()}</section>`:''}`;"""+s[j:]
rep("const sk=$('seek');sk.oninput=()=>{S.pos=+sk.value;tick(true)};","const sk=$('seek');sk.oninput=()=>{seekTo(+sk.value)};")
rep("const vo=$('vol');if(vo)vo.oninput=()=>{S.vol=+vo.value;if(mst)mst.gain.value=S.vol/100*.22;","const vo=$('vol');if(vo)vo.oninput=()=>{S.vol=+vo.value;au.volume=S.vol/100;try{ytp&&ytp.setVolume(S.vol)}catch(e){};")
rep("renderQueue();tick(true);\n}","renderQueue();tick(true);setTimeout(placeYT,30);\n}")
rep("function renderQueue(){\n  const t=T[S.cur];","function renderQueue(){\n  const t=T[S.cur];if(!t)return;")
rep("${S.jam?` · ajouté par ${T[i].by==='toi'?'toi':esc(pp(T[i].by).n)}`:''}","")
# imports keep art
rep("function addPl(name,tr,nosave){const ids=tr.slice(0,400).map(x=>{const h=hs(x.t+x.a);T.push({t:x.t,a:x.a,d:150+h%110,h:[h%360,(h%360+40)%360],p:'ini',ini:(x.a||x.t).split(/\\s+/).slice(0,2).map(w=>w[0]||'').join('').toUpperCase(),by:'toi',imp:1});return T.length-1});S.mine.push({t:name,ids,tr:tr.slice(0,400)});if(!nosave)saveMine()}",
    "function addPl(name,tr,nosave){const ids=tr.slice(0,1000).map(x=>addT({t:x.t,a:x.a,d:30,art:x.art||'',prev:x.prev||'',by:'toi',imp:1}));S.mine.push({t:name,ids});if(!nosave)saveMine()}")
rep("function saveMine(){try{localStorage.setItem('onde-mine',JSON.stringify(S.mine.map(p=>({t:p.t,tr:p.tr}))))}catch(e){}}",
    "function saveMine(){try{localStorage.setItem('onde-mine',JSON.stringify(S.mine.map(p=>({t:p.t,tr:p.ids.map(i=>({t:T[i].t,a:T[i].a,art:T[i].art||'',prev:T[i].prev||''}))}))))}catch(e){}}")
# tick, play engine
rep("function tick(force){\n  const t=T[S.cur],pc=S.pos/t.d*100;","function tick(force){\n  const t=T[S.cur];if(!t)return;const pc=Math.min(100,S.pos/(t.d||30)*100);")
rep("const ll=$('lyl');if(ll&&!t.imp){","const ll=$('lyl');if(ll&&S.src==='yt'&&lyrics(S.cur).length&&$('lybar')){")
rep("const ll=$('lyl');if(ll&&S.src==='yt'&&lyrics(S.cur).length&&$('lybar')){$('lybar').style.width=pc+'%';$('lyt').textContent=fmt(S.pos);","const ll=$('lyl');if(ll&&S.src==='yt'&&lyrics(S.cur).length){")
block("function playIdx(i){","document.addEventListener('click',e=>{","""function playIdx(i){
  const k=S.q.indexOf(i);if(k>-1)S.q.splice(k,1);
  if(S.cur>=0&&i!==S.cur&&!S.q.includes(S.cur)&&S.jam)S.q.push(S.cur);
  S.cur=i;S.pos=0;S.play=true;S.ly=null;S.recent=[i,...S.recent.filter(x=>x!==i)].slice(0,12);render();startPlay();if(S.lyr)fetchLyrics(i);
}
function next(){
  if(!S.q.length){S.pos=0;S.play=false;pauseAll();renderNow();return}
  playIdx(S.q[S.shuf?Math.floor(Math.random()*S.q.length):0]);
}
/* lecture : YouTube (titre entier, lecteur officiel visible) ou extrait Apple 30 s */
const au=new Audio();au.preload='auto';au.volume=S.vol/100;
au.ontimeupdate=()=>{if(S.src==='pv'){S.pos=au.currentTime;tick()}};
au.onended=()=>{if(S.src!=='pv')return;if(S.rep===2){au.currentTime=0;au.play()}else next()};
let ytp=null,ytReady=null,ytApiOk=false,playTok=0;
const YTC=(()=>{try{return JSON.parse(localStorage.getItem('onde-yt')||'{}')}catch(e){return {}}})();
function ytLoad(){if(ytReady)return ytReady;ytReady=new Promise(res=>{window.onYouTubeIframeAPIReady=()=>{ytApiOk=true;res()};const sc=document.createElement('script');sc.src='https://www.youtube.com/iframe_api';sc.onerror=()=>res();document.head.appendChild(sc);setTimeout(res,8000)});return ytReady}
async function ytFind(t){const k=norm(t.a+'|'+t.t);if(YTC[k])return YTC[k];if(!S.ytk)return null;
  try{const r=await fetch(`https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&videoCategoryId=10&maxResults=1&q=${encodeURIComponent(t.a+' '+t.t+' audio')}&key=${encodeURIComponent(S.ytk)}`);const j=await r.json();
    if(j.error){toast('YouTube : '+String(j.error.message||'erreur').replace(/<[^>]+>/g,'').slice(0,60));return null}
    const id=j.items&&j.items[0]&&j.items[0].id&&j.items[0].id.videoId;if(id){YTC[k]=id;try{localStorage.setItem('onde-yt',JSON.stringify(YTC))}catch(e){}}return id||null}catch(e){return null}}
function pauseAll(){try{au.pause()}catch(e){}try{ytp&&ytp.pauseVideo&&ytp.pauseVideo()}catch(e){}}
function placeYT(){const w=$('ytwrap');if(!w)return;const on=S.src==='yt'&&T[S.cur];w.hidden=!on;if(!on)return;const open=$('player').classList.contains('open'),sl=$('ytslot');
  if(open&&sl){const r=sl.getBoundingClientRect(),d=$('dev').getBoundingClientRect();w.className='';Object.assign(w.style,{left:(r.left-d.left)+'px',top:(r.top-d.top)+'px',width:r.width+'px',height:r.height+'px',right:'',bottom:''})}
  else{w.className='dock';Object.assign(w.style,{left:'',top:'',width:'',height:'',right:'',bottom:''})}}
async function startPlay(){const tok=++playTok,i=S.cur,t=T[i];if(!t)return;pauseAll();
  let vid=null;if(S.ytk)vid=await ytFind(t);if(tok!==playTok)return;
  if(vid){await ytLoad();if(tok!==playTok)return;
    if(ytApiOk&&window.YT&&YT.Player){S.src='yt';if(t.full)t.d=t.full;renderNow();
      if(!ytp)ytp=new YT.Player('yt',{width:'100%',height:'100%',videoId:vid,playerVars:{autoplay:1,playsinline:1,rel:0,modestbranding:1},events:{onReady:e=>{try{e.target.setVolume(S.vol);e.target.playVideo()}catch(x){}},onStateChange:e=>{if(e.data===0){if(S.rep===2)ytp.seekTo(0);else next()}if(e.data===1&&!S.play){S.play=true;renderNow()}if(e.data===2&&S.play){S.play=false;renderNow()}},onError:()=>{toast('Vidéo indisponible, extrait 30 s à la place');delete YTC[norm(t.a+'|'+t.t)];S.src='';fallback(tok,i)}}});
      else ytp.loadVideoById(vid);
      return}}
  fallback(tok,i)}
async function fallback(tok,i){const t=T[i];await resolve(i);if(tok!==playTok)return;S.src='pv';t.d=30;renderNow();
  if(t.prev){au.src=t.prev;au.volume=S.vol/100;try{await au.play()}catch(e){S.play=false;renderNow()}}else{S.play=false;renderNow();toast('Titre introuvable dans le catalogue')}}
function seekTo(x){S.pos=x;if(S.src==='yt'){try{ytp.seekTo(x,true)}catch(e){}}else{try{au.currentTime=x}catch(e){}}tick(true)}
setInterval(()=>{if(S.src==='yt'&&ytp&&ytp.getCurrentTime){try{S.pos=ytp.getCurrentTime()||0;const du=ytp.getDuration();if(du&&T[S.cur])T[S.cur].d=du;tick()}catch(e){}}},500);

""")
# click handler
rep("document.addEventListener('click',e=>{\n  audioStart();","document.addEventListener('click',e=>{")
rep("[data-pd],[data-pp],[data-up],#mini');","[data-pd],[data-pp],[data-up],[data-addq],[data-genre],[data-liked],[data-q],#mini');")
rep("if(d.play!==undefined){e.stopPropagation();playIdx(+d.play);","if(d.play!==undefined){e.stopPropagation();const k=+d.k;if(d.ctx==='top')S.q=TOP.slice(k+1);if(d.ctx==='res')S.q=S.res.slice(k+1);playIdx(+d.play);")
rep("  if(d.pl!==undefined){if(S.shufDef)S.shuf=true;playIdx(PL[+d.pl].p==='heart'?[...S.liked][0]:(+d.pl*3)%T.length);toast('Lecture : '+PL[+d.pl].t+(S.shufDef?' (aléatoire)':''));return}\n","  if(d.addq!==undefined){e.stopPropagation();const i=+d.addq;if(S.cur<0)return playIdx(i);if(!S.q.includes(i))S.q.push(i);renderQueue();toast('Ajouté à la file : '+T[i].t);return}\n  if(d.genre){S.sq=d.genre;S.tab='search';render();return}\n  if(d.q!==undefined){S.sq=b.dataset.q;S.tab='search';render();return}\n  if(d.liked){S.pv={liked:1};S.tab='pl';render();return}\n")
rep("  if(d.dj){S.dj=d.dj;render();toast(d.dj==='moi'?'Tu es le DJ':'Tout le monde peut contrôler');return}\n","")
i=s.index("  if(d.inv){"); j=s.index("  if(d.mine!==undefined)",i); s=s[:i]+s[j:]
rep("  if(d.pd!==undefined){S.pv={d:+d.pd};S.tab='pl';render();return}\n","")
rep("if(d.seek!==undefined){e.stopPropagation();S.pos=+d.seek;tick(true);return}","if(d.seek!==undefined){e.stopPropagation();if(S.src==='yt')seekTo(+d.seek);return}")
rep("    if(a==='toggle')S.play=!S.play;","    if(a==='toggle'){if(S.cur<0)return;S.play=!S.play;if(S.src==='yt'){try{S.play?ytp.playVideo():ytp.pauseVideo()}catch(x){}}else if(S.src==='pv'){S.play?au.play().catch(()=>{}):au.pause()}else if(S.play)startPlay()}")
rep("if(a==='prev'){if(S.pos>3)S.pos=0;else return playIdx((S.cur+T.length-1)%T.length)}","if(a==='prev'){if(S.pos>3||S.recent.length<2)seekTo(0);else return playIdx(S.recent[1])}")
rep("toast(S.liked.has(S.cur)?'Ajouté aux Titres likés':'Retiré des Titres likés')}","toast(S.liked.has(S.cur)?'Ajouté aux Titres likés':'Retiré des Titres likés');saveLiked()}")
rep("    if(a==='close'){$('player').classList.remove('open');return}","    if(a==='close'){$('player').classList.remove('open');placeYT();return}")
rep("    if(a==='spconnect'){S.spc=true;renderImport();toast('Compte Spotify connecté (simulé)');return}\n","    if(a==='ytsave'){S.ytk=($('ytk').value||'').trim();save();render();toast(S.ytk?'Clé YouTube enregistrée':'Clé YouTube retirée');return}\n")
i=s.index("    if(a==='doimport'){"); j=s.index("\n",i)+1; s=s[:i]+s[j:]
rep("if(a==='lyrics'){S.lyr=!S.lyr;renderNow();return}","if(a==='lyrics'){S.lyr=!S.lyr;if(S.lyr&&!(S.ly&&S.ly.i===S.cur))fetchLyrics(S.cur);else renderNow();return}")
rep("if(a==='cast'){toast('Ce téléphone · Enceinte salon · Voiture');return}","if(a==='cast'){toast('Lecture sur ce téléphone');return}")
rep("toast('Léa, Tom et Inès ont rejoint')","toast('Jam démarré')")
rep("  if(b.id==='mini')$('player').classList.add('open');","  if(b.id==='mini'){$('player').classList.add('open');setTimeout(placeYT,400)}")
rep("for(const id of ['imp','queue','player'])if($(id).classList.contains('open')){$(id).classList.remove('open');break}","for(const id of ['imp','queue','player'])if($(id).classList.contains('open')){$(id).classList.remove('open');placeYT();break}")
rep("mq.addEventListener?.('change',()=>{if(S.mode==='auto')render()});\nrender();","mq.addEventListener?.('change',()=>{if(S.mode==='auto')render()});\nrender();loadTop();")
# notes/title
rep("<title>Onde, maquette d'écoute</title>","<title>Onde</title>")
open(p,'w').write(s)
print('ok',len(s))
