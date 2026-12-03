"""v0.4 : catalogue Deezer (JSONP) en premier + iTunes en secours, erreurs visibles, barre vide corrigée, récents mémorisés."""
f = 'src/app.html'
s = open(f).read()

def rep(old, new):
    global s
    assert old in s, old[:90]
    s = s.replace(old, new, 1)

# [hidden] doit toujours masquer (le mini-lecteur vide restait visible)
rep("#ytwrap{position:absolute;", "[hidden]{display:none!important}\n#ytwrap{position:absolute;")

# Deezer d'abord, iTunes ensuite
rep("async function itSearch(q,lim=25){",
    "const fromDZ=r=>({t:r.title,a:(r.artist&&r.artist.name)||'',al:(r.album&&r.album.title)||'',d:30,full:r.duration||0,art:(r.album&&(r.album.cover_xl||r.album.cover_big))||'',prev:r.preview||'',id:'dz'+r.id,by:'toi'});\n"
    "let catErr='';\n"
    "async function dzSearch(q,lim){const j=await jsonp(`https://api.deezer.com/search?q=${encodeURIComponent(q)}&limit=${lim}&output=jsonp`);if(j&&j.error)throw new Error('deezer '+(j.error.message||''));return (j.data||[]).filter(x=>x.type==='track'||x.title).map(fromDZ)}\n"
    "async function itSearch(q,lim=25){let e1='';try{const r=await dzSearch(q,lim);if(r.length){catErr='';return r}}catch(e){e1=e.message}\n"
    "  try{const r=await itSearch0(q,lim);catErr='';return r}catch(e){catErr='Deezer : '+(e1||'0 résultat')+' / Apple : '+e.message;throw e}}\n"
    "async function itSearch0(q,lim=25){")

# erreur de recherche visible
rep("catch(e){if(tok===sTok&&$('res'))$('res').innerHTML='<p class=\"empty\">Pas de connexion. Vérifie ton réseau et réessaie.</p>'}}",
    "catch(e){if(tok===sTok&&$('res'))$('res').innerHTML=`<p class=\"empty\">Recherche impossible.<br><small>${esc(catErr||e.message)}</small></p>`}}")

# récents mémorisés
rep("S.recent=[i,...S.recent.filter(x=>x!==i)].slice(0,12);",
    "S.recent=[i,...S.recent.filter(x=>x!==i)].slice(0,12);try{localStorage.setItem('onde-recent',JSON.stringify(S.recent.map(k=>{const t=T[k];return {t:t.t,a:t.a,al:t.al||'',art:t.art||'',prev:t.prev||'',full:t.full||0,id:t.id||''}})))}catch(e){}")
rep("try{(JSON.parse(localStorage.getItem('onde-liked')||'[]'))",
    "try{S.recent=(JSON.parse(localStorage.getItem('onde-recent')||'[]')).map(o=>addT({...o,d:30,by:'toi'}))}catch(e){}\n"
    "try{(JSON.parse(localStorage.getItem('onde-liked')||'[]'))")

# clé YouTube : nettoyer espaces / guillemets collés
rep("&key=${encodeURIComponent(S.ytk.trim())}", "&key=${encodeURIComponent(S.ytk.replace(/[^A-Za-z0-9_-]/g,''))}")
rep("if(j.error){ytWhy='YouTube : '+String(j.error.message||'erreur')",
    "if(j.error){ytWhy=/API key not valid/i.test(j.error.message||'')?'clé YouTube invalide, recopie-la dans Réglages':'YouTube : '+String(j.error.message||'erreur')")

open(f, 'w').write(s)
print('ok', len(s))
