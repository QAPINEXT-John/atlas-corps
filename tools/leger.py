#!/usr/bin/env python3
"""Allège les deux corps d'accueil : points rangés par voisinage, écarts entre voisins, octets forts et faibles séparés.
Géométrie et cheveux : identiques à l'ordre près (vérifié ici). Lumière précalculée : arrondie au pas de 4 sur 256. Lecture : b64() dans app.js."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *
import gzip
B = lambda s: np.frombuffer(base64.b64decode(s), 'u1')
def ecrit(d, w):   # entiers -> petits nombres positifs -> base64
    m, h = (65535, 32768) if w == 2 else (255, 128); d = ((d.astype('i8') + h) & m) - h; z = np.where(d < 0, -2 * d - 1, 2 * d)
    return base64.b64encode((np.concatenate([z >> 8, z & 255]) if w == 2 else z).astype('u1').tobytes()).decode()
def lit(s, w):
    a = B(s).astype('i8'); n = len(a) // w; z = a[:n] * 256 + a[n:] if w == 2 else a; return np.where(z & 1, -(z + 1) // 2, z // 2)
def tas(a, w): return [w, a.shape[1], ecrit(np.diff(a.astype('i8'), axis=0, prepend=0).T.ravel(), w)]
def morton(p):
    q = ((p - p.min(0)) / np.ptp(p, axis=0).max() * 1023).astype('u8'); r = np.zeros(len(q), 'u8')
    for b in range(10):
        for a in range(3): r |= ((q[:, a] >> np.uint64(b)) & np.uint64(1)) << np.uint64(3 * b + a)
    return r
def go(f):
    d = load(f); x = d[0]
    if not isinstance(x['p'], str): return print(f, 'déjà allégé')
    a0 = len(gzip.compress(open(W + f + '.json', 'rb').read(), 6)); P = B(x['p']).view('<u2').reshape(-1, 3); nv = len(P); I = B(x['i']).view('<u2').reshape(-1, 3).astype(int)
    o = np.lexsort((morton(P.astype(float)), np.arange(nv) >= x['f'])); new = np.empty(nv, int); new[o] = np.arange(nv)
    T = new[I]; k = T.argmin(1); T = np.stack([T[np.arange(len(T)), (k + j) % 3] for j in range(3)], 1); T = T[np.lexsort((T[:, 1], T[:, 0]))]
    e = np.concatenate([np.diff(T[:, 0], prepend=0), T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]]); s = ecrit(e, 2); r = lit(s, 2).reshape(3, -1); q = np.cumsum(r[0]); assert (np.stack([q, q + r[1], q + r[2]], 1) & 65535 == T).all()
    x['i'] = ['i', s]
    for k, w in dict(p=2, n=1, u=2, t=1, a=1).items():
        v = B(x[k]); v = (v.view('<u2') if w == 2 else v).reshape(nv, -1)
        if k == 't': v = (np.round(v.view('i1') / 4) * 4).clip(-128, 124).astype('i1').view('u1')
        x[k] = tas(v[o], w); c = x[k][1]; assert (np.cumsum(lit(x[k][2], w).reshape(c, -1).T, axis=0) & (65535 if w == 2 else 255) == v[o]).all(), k
    h = x['h']; n, K = h['n'], h['k']; H = B(h['p']).view('<u2').reshape(n, K, 3).astype('i8'); mo = np.lexsort((morton(H[:, 0].astype(float)), np.arange(n) >= h.get('b', n))); H = H[mo]
    D = np.concatenate([H[:, :1], np.diff(H, axis=1)[:, :1], np.diff(H, n=2, axis=1)], 1); D[:, 0] = np.diff(D[:, 0], axis=0, prepend=0); D[:, 1] = np.diff(D[:, 1], axis=0, prepend=0); h['p'] = ['h', K, ecrit(D.transpose(1, 2, 0).ravel(), 2)]
    for k in 'wt': v = B(h[k]); assert len(v) == n; h[k] = base64.b64encode(v[mo].tobytes()).decode()
    s = json.dumps(d, separators=(',', ':')); open(W + f + '.json', 'w').write(s); print(f, a0 // 1024, '->', len(gzip.compress(s.encode(), 6)) // 1024, 'Ko compressé')
if __name__ == '__main__': go('humain'); go('femme-humain')
