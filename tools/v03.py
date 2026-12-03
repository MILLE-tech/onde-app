"""v0.3 : iTunes en JSONP, YouTube via page relais https (GitHub Pages), Top France retiré."""
import re
f = 'src/app.html'
s = open(f).read()

def rep(old, new, count=1):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, count)

# 1. iTunes en JSONP (pas de CORS, pas de CapacitorHttp)
rep("async function itSearch(q,lim=25){const r=await fetch(`https://itunes.apple.com/search?term=${encodeURIComponent(q)}&country=FR&media=music&entity=song&limit=${lim}`);if(!r.ok)throw new Error('http');const j=await r.json();",
    "function jsonp(url){return new Promise((res,rej)=>{const cb='_cb'+Date.now()+Math.random().toString(36).slice(2),sc=document.createElement('script');const clean=()=>{clearTimeout(tm);delete window[cb];sc.remove()};const tm=setTimeout(()=>{clean();rej(new Error('timeout'))},12000);window[cb]=j=>{clean();res(j)};sc.onerror=()=>{clean();rej(new Error('net'))};sc.src=url+'&callback='+cb;document.head.appendChild(sc)})}\n"
    "async function itSearch(q,lim=25){const j=await jsonp(`https://itunes.apple.com/search?term=${encodeURIComponent(q)}&country=FR&media=music&entity=song&limit=${lim}`);")
# tried seulement si la requête a abouti
rep("t.tried=1;try{const r=await itSearch(t.t+' '+t.a,5);", "try{const r=await itSearch(t.t+' '+t.a,5);t.tried=1;")

# 2. Top France retiré
s = re.sub(r"  const top=TOP\.length\?.*?\n", "  const top='';\n", s, count=1)
s = re.sub(r"  \$\{h1!==undefined\?`<button class=\"hero\".*?:''\}\n", "", s, count=1)
rep("render();loadTop();", "render();")

# 3. YouTube : relais https + plusieurs candidats intégrables
rep("let ytp=null,ytReady=null,ytApiOk=false,playTok=0;",
    "const RELAY='https://mille-tech.github.io/onde-app/yt.html';\n"
    "let ytp=null,ytReady=null,ytApiOk=false,playTok=0,ytWhy='',ytCur=null,ytFrame=null;")
old_load = s[s.index("function ytLoad(){"):s.index("async function ytFind(t)")]
s = s.replace(old_load,
"function ytPost(m){try{ytFrame&&ytFrame.contentWindow.postMessage(Object.assign({onde:1},m),'*')}catch(e){}}\n"
"function ytLoad(){if(ytReady)return ytReady;ytReady=new Promise(res=>{let done=false;const ok=v=>{if(done)return;done=true;ytApiOk=v;if(!v){ytReady=null;ytWhy='lecteur YouTube injoignable'}res()};\n"
"  window.addEventListener('message',function h(e){const m=e.data;if(!ytFrame||e.source!==ytFrame.contentWindow||!m||!m.onde)return;\n"
"    if(m.ev==='ready'){ytp={t:0,d:0,playVideo(){ytPost({cmd:'play'})},pauseVideo(){ytPost({cmd:'pause'})},seekTo(x){ytPost({cmd:'seek',t:x})},setVolume(v){ytPost({cmd:'vol',v})},loadVideoById(id){this.t=0;this.d=0;ytPost({cmd:'load',id,vol:S.vol})},getCurrentTime(){return this.t},getDuration(){return this.d}};ok(true)}\n"
"    else if(m.ev==='time'&&ytp){ytp.t=m.t;ytp.d=m.d}\n"
"    else if(m.ev==='state'&&S.src==='yt'){if(m.s===0){if(S.rep===2)ytp.seekTo(0);else next()}if(m.s===1&&!S.play){S.play=true;renderNow()}if(m.s===2&&S.play){S.play=false;renderNow()}}\n"
"    else if(m.ev==='error'&&S.src==='yt'&&ytCur){const c=ytCur;if(c.tok!==playTok)return;c.k++;if(c.ids[c.k]){ytp.loadVideoById(c.ids[c.k]);return}ytWhy='vidéo YouTube bloquée ('+m.code+')';S.src='';fallback(c.tok,c.i)}});\n"
"  ytFrame=document.createElement('iframe');ytFrame.allow='autoplay; encrypted-media; picture-in-picture';ytFrame.src=RELAY;$('yt').appendChild(ytFrame);setTimeout(()=>ok(false),12000)});return ytReady}\n")

old_find = s[s.index("async function ytFind(t)"):s.index("function pauseAll()")]
s = s.replace(old_find,
"async function ytFind(t){const k=norm(t.a+'|'+t.t);if(Array.isArray(YTC[k])&&YTC[k].length)return YTC[k];if(!S.ytk){ytWhy='ajoute ta clé YouTube dans Réglages';return null}\n"
"  try{const r=await fetch(`https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&videoEmbeddable=true&videoCategoryId=10&maxResults=4&q=${encodeURIComponent(t.a+' '+t.t)}&key=${encodeURIComponent(S.ytk.trim())}`);const j=await r.json();\n"
"    if(j.error){ytWhy='YouTube : '+String(j.error.message||'erreur').replace(/<[^>]+>/g,'').slice(0,70);return null}\n"
"    const ids=(j.items||[]).map(x=>x.id&&x.id.videoId).filter(Boolean);if(!ids.length){ytWhy='aucune vidéo YouTube';return null}YTC[k]=ids;try{localStorage.setItem('onde-yt',JSON.stringify(YTC))}catch(e){}return ids}catch(e){ytWhy='YouTube injoignable';return null}}\n")

old_start = s[s.index("async function startPlay()"):s.index("async function fallback(")]
s = s.replace(old_start,
"async function startPlay(){const tok=++playTok,i=S.cur,t=T[i];if(!t)return;pauseAll();ytWhy='';\n"
"  const ids=await ytFind(t);if(tok!==playTok)return;\n"
"  if(ids){await ytLoad();if(tok!==playTok)return;\n"
"    if(ytApiOk){S.src='yt';if(t.full)t.d=t.full;ytCur={tok,i,ids,k:0};renderNow();ytp.loadVideoById(ids[0]);return}}\n"
"  fallback(tok,i)}\n")
rep("toast('Titre introuvable dans le catalogue')}}",
    "toast(ytWhy?'Lecture impossible : '+ytWhy:'Pas d’extrait pour ce titre')}}")
rep("if(t.prev){au.src=t.prev;", "if(t.prev){if(ytWhy&&S.ytk)toast('Extrait 30 s : '+ytWhy);au.src=t.prev;")

# 4. le wrapper YouTube contient maintenant une iframe relais
open(f, 'w').write(s)
print('ok', len(s))
