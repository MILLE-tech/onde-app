import sys
src=sys.argv[1];s=open(src).read()
s='<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="theme-color" content="#161618"><style>body{margin:0}html,body{height:100%}</style></head><body>\n'+s+'\n</body></html>\n'
s=s.replace('<div class="status"><span>9:41</span><span style="display:flex;gap:6px;align-items:center">','<div class="status" style="display:none"><span>9:41</span><span style="display:flex;gap:6px;align-items:center">',1)
s=s.replace('</style>','.stage{padding:0!important;gap:0!important;display:block!important}.device{width:100vw!important;height:100vh!important;min-height:0!important;border-radius:0!important;box-shadow:none!important;padding-top:env(safe-area-inset-top)}.player,.sheet,.lyr{padding-top:env(safe-area-inset-top)!important}.player .status,.sheet .status,.lyr .status{display:none!important}\n</style>',1)
open('www/index.html','w').write(s)
