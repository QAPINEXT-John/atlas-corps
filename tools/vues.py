#!/usr/bin/env python3
"""Vignettes de l'onglet « En action », prises dans l'appli elle-même -> www/vues.json (images webp en base64)."""
import base64, http.server, json, os, threading
import cv2, numpy as np
from playwright.sync_api import sync_playwright
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=W, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8127), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
js = open(W + '/app.js', encoding='utf-8').read().replace("\nrequestAnimationFrame(frame);", "\nrequestAnimationFrame(frame);self.__a={wait,parts,frame,go:cmGo,get tr(){return tr}};")
TEMPS = {'g-os': (.10, .48, .72, .97), 'g-coupure': (.14, .42, .66, .97), 'g-entorse': (.17, .42, .68, .97), 'v-coude': (.02, .40, .69, .88), 'v-genou': (.02, .60, .70, .90), 'v-epaule': (.02, .47, .70, .90), 'v-cheville': (.02, .45, .72, .90), 'v-main': (.02, .47, .62, .85), 'v-poignet': (.02, .47, .62, .72), 'v-hanche': (.02, .37, .52, .77), 'v-cou': (.02, .47, .60, .73), 'v-dos': (.02, .37, .50, .77), 'v-machoire': (.02, .45, .64, .85)}
LARGE = {'coeur': 1.1, 'peau': 1.1, 'g-os': .62, 'g-coupure': .95, 'g-entorse': .95, 'v-coude': 1.2, 'v-genou': 1.2, 'v-epaule': 1.2, 'v-cheville': 1.2, 'v-main': 1.2, 'v-poignet': 1.2, 'v-hanche': 1.2, 'v-cou': 1.2, 'v-dos': 1.2, 'v-machoire': 1.2}
def enc(m, q=80): return 'data:image/webp;base64,' + base64.b64encode(cv2.imencode('.webp', m, [cv2.IMWRITE_WEBP_QUALITY, q])[1]).decode()
out = {k: v for k, v in json.load(open(W + '/vues.json')).items() if k[:3] == 'me-'}  # méridiens : tools/meridiens.py
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport=dict(width=412, height=839), device_scale_factor=1.5, has_touch=True)
    g.on('pageerror', lambda e: print('ERR', e)); g.add_init_script("localStorage['atlas-guide']='1'")
    g.route('**/app.js', lambda r: r.fulfill(body=js, content_type='text/javascript')); g.goto('http://127.0.0.1:8127/')
    g.wait_for_function('self.__a&&__a.parts.length>100&&!__a.wait.length', timeout=200000)
    g.add_style_tag(content='#sp,#help,#home,#sex,#toast,#load,#lab{visibility:hidden!important}')
    def shot(k, s, w, h):
        g.evaluate("s=>{const a=__a,q=a.tr;q.play=false;if(q.d.g){const e=document.getElementById('gs');e.value=s;e.dispatchEvent(new Event('input'))}else{q.gi=q.i;q.s=s}let t=performance.now()+3000;for(let j=0;j<4;j++){if(!q.d.g)q.s=s;a.frame(t+=400)}}", s); g.wait_for_timeout(120)
        g.screenshot(path='/tmp/v.png', timeout=90000); m = cv2.imread('/tmp/v.png'); y1 = g.evaluate("document.getElementById('tj').getBoundingClientRect().top")
        c = (56 + y1) / 2; f = LARGE.get(k, 1.); hh = min(y1 - 60, 412 * f * h / w); ww = min(412, hh * w / h); hh = ww * h / w; z = 1.5
        return cv2.resize(m[int((c - hh / 2) * z):int((c + hh / 2) * z), int((206 - ww / 2) * z):int((206 + ww / 2) * z)], (w, h), interpolation=cv2.INTER_AREA)
    for x in json.load(open(W + '/sain.json', encoding='utf-8'))['q']:
        k = x['k']; g.evaluate("k=>{__a.go(k)}", k); g.wait_for_function('__a.tr&&!__a.tr.wait&&!__a.wait.length', timeout=200000)
        m = np.hstack([shot(k, s, 180, 180) for s in TEMPS[k]]) if x.get('g') else shot(k, x['e'][0]['s'], 330, 220)
        out[k] = enc(m); cv2.imwrite(f'/tmp/v_{k}.png', m); print(k, len(out[k]) // 1024, 'Ko')
    b.close()
json.dump(out, open(W + '/vues.json', 'w'), separators=(',', ':')); print('vues.json', os.path.getsize(W + '/vues.json') // 1024, 'Ko')
