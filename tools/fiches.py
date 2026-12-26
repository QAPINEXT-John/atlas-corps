#!/usr/bin/env python3
"""tools/fiches/*.txt -> www/fiches.json. Une ligne par element : Nom|O:...|T:...  (voir TITRES dans app.js)."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'tools/fiches'); out = {}
noms = {r['n'] for r in json.load(open(os.path.join(R, 'www/index.json'), encoding='utf-8'))}
for f in sorted(os.listdir(D)):
    for l in open(os.path.join(D, f), encoding='utf-8').read().strip().split('\n'):
        n, *c = l.split('|'); assert n in noms and n not in out, n
        out[n] = {x[0]: x[2:] for x in c}; assert all(x[1] == ':' and x[0] in 'OITSMRKPLVCADZ' for x in c), n
json.dump(out, open(os.path.join(R, 'www/fiches.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'fiches')
