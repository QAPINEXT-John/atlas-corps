#!/usr/bin/env python3
"""Écrit www/version.json (version + empreinte de chaque fichier). À lancer avant chaque publication."""
import hashlib, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'www')
rel = json.load(open(os.path.join(R, 'release.json'), encoding='utf-8'))
a = os.path.join(W, 'app.js'); s = open(a, encoding='utf-8').read(); s2 = re.sub(r"const VER='[^']*'", "const VER='%s'" % rel['version'], s); assert "const VER='" in s; open(a, 'w', encoding='utf-8').write(s2)
files = {}
for d, _, fs in os.walk(W):
    for f in fs:
        p = os.path.join(d, f); q = os.path.relpath(p, W).replace(os.sep, '/')
        if q in ('version.json', 'Atlas.apk') or f.startswith('.'): continue
        b = open(p, 'rb').read(); files[q] = {'h': hashlib.sha256(b).hexdigest(), 's': len(b)}
json.dump({'version': rel['version'], 'base': rel['base'], 'apkMin': rel['apkMin'], 'files': dict(sorted(files.items()))}, open(os.path.join(W, 'version.json'), 'w', encoding='utf-8'), indent=1)
m = os.path.join(R, 'android/AndroidManifest.xml'); s = open(m, encoding='utf-8').read()
open(m, 'w', encoding='utf-8').write(re.sub(r'versionName="[^"]*"', 'versionName="%s"' % rel['version'], s))
print('Version', rel['version'], '·', len(files), 'fichiers ·', rel['base'])
