#!/usr/bin/env python3
"""Referme la grande ouverture laissée dans l'estomac du modèle d'origine (organes.json). Sans effet si elle est déjà fermée."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import load, dec, enc, W
from collections import Counter
L = load('organes'); r = next(d for d in L if d['n'] == 'Estomac'); v, t = dec(r)
q, i = np.unique(np.round(v, 5), axis=0, return_inverse=True); t = i.ravel()[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
c = Counter(tuple(sorted((int(a[k]), int(a[(k+1) % 3])))) for a in t for k in range(3)); dr = {(int(a[k]), int(a[(k+1) % 3])) for a in t for k in range(3)}
nx = {b: a for a, b in dr if c[tuple(sorted((a, b)))] == 1}; B = []
while nx:
    s = next(iter(nx)); l = [s]; k = nx.pop(s)
    while k in nx: l.append(k); k = nx.pop(k)
    B.append(l)
for l in B: print(len(l), q[l].mean(0).round(3), 'rayon', np.linalg.norm(q[l]-q[l].mean(0), axis=1).mean().round(4))
l = max(B, key=lambda l: (len(l) > 8)*np.linalg.norm(q[l]-q[l].mean(0), axis=1).mean()); P = q[l]; m = P.mean(0); ra = np.linalg.norm(P-m, axis=1).mean()
if ra < .012: raise SystemExit('déjà fermé')
near = q[np.linalg.norm(q-m, axis=1) < ra*1.7]; A = np.c_[2*near, np.ones(len(near))]; s = np.linalg.lstsq(A, (near**2).sum(1), rcond=None)[0]; o = s[:3]; R = np.sqrt(s[3]+o@o); print('sphère', o.round(3), R.round(3))
V = [q]; n = len(q); N = 9; ring = [np.array(l)]; K = len(l)
for k in range(1, N):
    f = 1-k/N; X = m+(P-m)*f; d = X-o; S = o+d/np.linalg.norm(d, axis=1)[:, None]*R; w = min(1, k/3)
    e = o+(P-o)/np.linalg.norm(P-o, axis=1)[:, None]*R-P                        # écart du bord à la sphère, repris en fondu
    V.append(S-e*(1-k/N)**2); ring.append(np.arange(n, n+K)); n += K
V.append((o+(m-o)/np.linalg.norm(m-o)*R)[None]); T = [t]
for a, b in zip(ring, ring[1:]):
    for j in range(K): h = (j+1) % K; T.append([[a[j], a[h], b[h]], [a[j], b[h], b[j]]])
T.append([[ring[-1][j], ring[-1][(j+1) % K], n] for j in range(K)]); q2 = np.vstack(V); t2 = np.vstack([np.array(x) for x in T])
def nor(t): return np.cross(q2[t[:, 1]]-q2[t[:, 0]], q2[t[:, 2]]-q2[t[:, 0]])
ne = t2[len(t):]; ed = {(int(a[k]), int(a[(k+1) % 3])) for a in t for k in range(3)}
if (int(ne[0][0]), int(ne[0][1])) in ed: t2[len(t):] = ne[:, ::-1]
# raccord sans bosse : surface biharmonique, qui prolonge la courbure du bord
from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import spsolve
i = np.r_[t2[:, 0], t2[:, 1], t2[:, 2]]; j = np.r_[t2[:, 1], t2[:, 2], t2[:, 0]]; M = coo_matrix((np.ones(len(i)*2), (np.r_[i, j], np.r_[j, i])), shape=(len(q2),)*2).tocsr(); M.data[:] = 1
d = np.asarray(M.sum(1)).ravel(); X = diags(1/d) @ M - diags(np.ones(len(q2))); X = (X.T @ X - .06*(diags(d) @ X + (diags(d) @ X).T)/12).tocsr(); u = np.arange(len(q), len(q2)); k = np.arange(len(q)); q2[u] = spsolve(X[u][:, u].tocsc(), -(X[u][:, k] @ q2[k]))
r.update(enc(q2, t2)); json.dump(L, open(W+'organes.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('estomac refermé', len(q2))
