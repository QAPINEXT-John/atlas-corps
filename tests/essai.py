#!/usr/bin/env python3
"""Vérifie l'atlas avant publication. À lancer après android/build.sh : python3 tests/essai.py  (environ 4 minutes, il faut playwright).
Sort en erreur si : une donnée renvoie à un élément absent, une animation ne s'ouvre pas, une source manque, le hors ligne ne marche pas, ou la page signale une erreur."""
import hashlib, http.server, json, os, sys, threading, time
from playwright.sync_api import sync_playwright
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www'); J = lambda f: json.load(open(os.path.join(W, f), encoding='utf-8')); KO = []
def dis(ok, t): print('ok  ' if ok else 'RATÉ', t); ok or KO.append(t)
# 1. données
V = J('version.json'); dis(all(hashlib.sha256(open(os.path.join(W, f), 'rb').read()).hexdigest() == x['h'] for f, x in V['files'].items()), 'version.json à jour')
noms = {e['n'] for e in J('index.json')}; q, sa, tr, c3 = J('quand.json'), J('sain.json'), J('trajets.json'), J('causes3d.json')
dis(not [a for l in q['l'].values() for a in l if a not in noms], 'situations : éléments connus'); dis(not [k for k, v in c3.items() for a in v['a'] + v['b'] if a[0] != '?' and a not in noms], 'causes 3D : éléments connus')
dis(all(v.get('s') for v in c3.values()) and all(x.get('r') for x in q['q'] + sa['q']) and all(x.get('src') for x in tr['t']), 'une source partout')
dis(all(u.startswith('https://') for v in c3.values() for _, u in v['s']) and all(x[2].startswith('https://') for t in tr['t'] for x in t['src']), 'liens en https'); dis(set(J('vues.json')) == {x['k'] for x in sa['q']} | {t['k'] for t in tr['t'] if t.get('me')}, 'une vignette par modèle')
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=W, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8125), S); threading.Thread(target=srv.serve_forever, daemon=True).start()
PRET = "!document.getElementById('go').hidden||document.getElementById('load').hidden"; LU = "document.getElementById('tm').textContent.includes(' sur ')&&!document.getElementById('tj').hidden"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    def page(w=300, h=560, sw='block'):
        c = b.new_context(viewport=dict(width=w, height=h), is_mobile=True, has_touch=True, service_workers=sw); g = c.new_page(); g.er = []
        g.on('pageerror', lambda e: g.er.append(str(e)[:200])); g.on('console', lambda m: g.er.append(m.text[:200]) if m.type == 'error' else None); g.goto('http://localhost:8125/'); g.wait_for_function(PRET, timeout=200000); g.evaluate("document.getElementById('go').click()"); return g
    # 2. toutes les animations, homme et femme
    g = page(); X = g.evaluate
    for sx in ('man', 'woman'):
        X(f"document.getElementById('{sx}').click()"); g.wait_for_timeout(2500); X("document.querySelector('[data-t=traj]').click()"); n = 0
        for f, s in (('si', '.sit2 button'), ('gu', '.film'), ('mv', '.film'), ('cm', '.duo button'), ('tr', '.route'), ('me', '.mer button')):
            X(f"document.querySelector('[data-f={f}]').click()"); g.wait_for_selector(s, timeout=30000)
            for k in X("[...document.querySelectorAll('#sb [data-q],#sb [data-c],#sb [data-r]')].map(e=>e.dataset.q?'q='+e.dataset.q:e.dataset.c?'c='+e.dataset.c:'r='+e.dataset.r)"):
                X("k=>document.querySelector('#sb [data-'+k+']').click()", k)
                try: g.wait_for_function(LU, timeout=60000); n += 1
                except Exception: dis(False, f'{sx} {k} ne s’ouvre pas')
                if X("document.getElementById('tr').hidden"): dis(False, f'{sx} {k} sans bouton Sources')
                X("document.getElementById('tq').click()"); g.wait_for_selector(s, timeout=30000)
        X("document.getElementById('close').click()"); dis(n == len(q['q']) + len(sa['q']) + len(tr['t']), f'{sx} : {n} animations')
    # 3. organes ouverts, recherche
    X("document.querySelector('[data-t=ouvrir]').click()"); N = X("document.querySelectorAll('#og button').length")
    for i in range(N):
        X("document.querySelector('[data-t=ouvrir]').click()"); g.wait_for_selector('#og button'); X("i=>document.querySelectorAll('#og button')[i].click()", i); g.wait_for_function("document.body.classList.contains('inn')", timeout=60000)
    dis(N == 9, f'{N} organes ouverts'); X("document.querySelector('[data-t=find]').click()"); g.locator('#q').fill('platre'); g.wait_for_selector('#sb .it', timeout=30000); dis('guérit' in X("document.getElementById('sb').textContent"), 'recherche sans accent'); dis(not g.er, 'aucune erreur ' + str(g.er[:3])); g.context.close()
    # 4. hors ligne : on ouvre, on coupe, on rouvre
    g = page(sw='allow'); X = g.evaluate; g.wait_for_function("navigator.serviceWorker.controller", timeout=20000); g.reload(); g.wait_for_function(PRET, timeout=200000); X("document.querySelector('[data-t=traj]').click()"); g.wait_for_selector('.sit2 button'); g.wait_for_timeout(1500)
    g.context.set_offline(True); srv.shutdown(); srv.server_close(); g.er.clear(); g.reload(); g.wait_for_function(PRET, timeout=60000); X("document.querySelector('[data-t=traj]').click()"); g.wait_for_selector('.sit2 button', timeout=20000); dis(True, 'marche sans réseau'); b.close()
print('\nTout est bon.' if not KO else '\nÀ corriger : ' + ' ; '.join(KO)); sys.exit(bool(KO))
