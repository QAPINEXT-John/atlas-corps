#!/usr/bin/env python3
"""Modèles de « Sain ou abîmé » : www/sain-genou.json (genou sans rotule) et www/sain-os.json (os spongieux en 3 stades, calculé)."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import load, dec, enc, W
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter
from skimage import measure
import fast_simplification as fs
def save(f, L): json.dump(L, open(W + f, 'w'), separators=(',', ':')); print(f, [(r['n'], r['v']) for r in L], os.path.getsize(W + f)//1024, 'Ko')
def lisse(v, t, k=12):
    """Taubin : enlève les marches du scan sans rétrécir."""
    q, inv = np.unique(np.round(v, 6), axis=0, return_inverse=True); inv = inv.ravel(); t = inv[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    i = np.r_[t[:, 0], t[:, 1], t[:, 2]]; j = np.r_[t[:, 1], t[:, 2], t[:, 0]]; M = coo_matrix((np.ones(len(i)*2), (np.r_[i, j], np.r_[j, i])), shape=(len(q),)*2).tocsr(); M.data[:] = 1; d = np.asarray(M.sum(1)).ravel()[:, None]; d[d == 0] = 1; v = q.copy()
    for _ in range(k):
        for f in (.6, -.62): v += f*(M @ v/d - v)
    return v, t
R = {r['n']: dec(r) for r in load('genou-ouvert')}; G = []
for n, k in (('Bas du fémur', 'femur'), ('Haut du tibia', 'tibia'), ('Haut de la fibula', 'tibia'), ('Ménisque interne', 'men'), ('Ménisque externe', 'men')): G.append(dict(n=k, **enc(*(R[n] if k == 'men' else lisse(*R[n])))))
from scipy.spatial import cKDTree as KD
v, t = lisse(*R['Cartilage du genou'], 8); da = KD(R['Rotule du genou'][0]).query(v)[0]; os_ = np.minimum(KD(R['Bas du fémur'][0]).query(v)[0], KD(R['Haut du tibia'][0]).query(v)[0])
ft = KD(R['Bas du fémur'][0]).query(v)[0] < KD(R['Haut du tibia'][0]).query(v)[0]; rot = (da < os_ + .0006) & (v[:, 2] > .006); T = t[~rot[t].any(1)]
for k, m in (('cf', ft), ('ct', ~ft)):                                  # on retire le cartilage de la rotule, puis on sépare fémur et tibia
    tt = T[m[T].sum(1) >= 2]; u, ix = np.unique(tt, return_inverse=True); a, ix = v[u], ix.reshape(-1, 3)
    if k == 'cf':                                                       # centre de la poulie : collé à la rotule dans le scan, on l'épaissit depuis l'os
        b, bt = lisse(*R['Bas du fémur']); N = np.zeros_like(b); fn = np.cross(b[bt[:, 1]] - b[bt[:, 0]], b[bt[:, 2]] - b[bt[:, 0]])
        for c in range(3): np.add.at(N, bt[:, c], fn)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; e = ((b[:, 0] + .001)/.0205)**2 + ((b[:, 1] - 1.201)/.0165)**2; z = (e < 1) & (b[:, 2] > .004) & (N[:, 2] > .2)
        bt = bt[z[bt].all(1)]; u, bi = np.unique(bt, return_inverse=True); h = .0019*np.clip((1 - e[u])*4, 0, 1); ix = np.r_[ix, bi.reshape(-1, 3) + len(a)]; a = np.r_[a, b[u] + N[u]*h[:, None]]
    G.append(dict(n=k, **enc(a, ix)))
save('sain-genou.json', G)
# os spongieux : plaques d'un labyrinthe régulier déformé, amincies puis percées
n = 150; ax = np.linspace(-1.08, 1.08, n); X, Y, Z = np.meshgrid(ax, ax, ax, indexing='ij'); rng = np.random.default_rng(5)
def noise(s): g = gaussian_filter(rng.standard_normal((n,)*3), s, mode='wrap'); return g / g.std()
A, B, C, H = noise(13), noise(13), noise(13), noise(7); w = 11
gx, gy, gz = w*X + .75*A, w*.82*Y + .75*B, w*X*0 + w*Z + .75*C
gy2 = np.sin(gx)*np.cos(gy) + np.sin(gy)*np.cos(gz) + np.sin(gz)*np.cos(gx); O = []
rr = np.sqrt(X**2 + Z**2); cyl = np.maximum(rr/.80, np.abs(Y)/.98)
for D, th in ((0, .58), (.5, .42), (1, .31)):
    f = th - np.abs(gy2 + .12*H)                                        # épaisseur des plaques
    f = np.minimum(f, ((1.45 - .74*D) - (H*.55 + np.abs(np.sin(gx*.5 + gy*.5))*.85*D))*.6)   # trous
    f = np.minimum(f, (1 - cyl)*9)
    f = gaussian_filter(f, .7 + .35*D); a, tt, _, _ = measure.marching_cubes(f, 0, spacing=(ax[1]-ax[0],)*3); a += ax[0]
    k = connected_components(coo_matrix((np.ones(len(tt)*2), (np.r_[tt[:, 0], tt[:, 1]], np.r_[tt[:, 1], tt[:, 2]])), shape=(len(a),)*2), directed=False)[1]
    keep = np.bincount(k); keep = keep > keep.max()*.12; tt = tt[keep[k[tt[:, 0]]]]
    a, tt = fs.simplify(a.astype('f4'), tt.astype('i4'), target_count=min(len(tt), 70000)); u, ix = np.unique(tt, return_inverse=True); a, tt = a[u], ix.reshape(-1, 3)
    p = a[tt]; vol = np.einsum('ij,ij->', p[:, 0], np.cross(p[:, 1], p[:, 2]))/6; tt = tt if vol > 0 else tt[:, ::-1]; print(D, 'volume', round(abs(vol)/(np.pi*.64*1.96), 2))
    O.append(dict(n='os', D=D, **enc(a*.1, tt)))
save('sain-os.json', O)
# dos : 5e vertèbre lombaire et contour du disque du dessus, mis à plat et agrandis 2 fois. Le disque et la hernie sont dessinés dans app.js.
def morceau(r, c):
    v, t = dec(r); q, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); t = inv.ravel()[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    l = connected_components(coo_matrix((np.ones(len(t)*2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(len(q),)*2), directed=False)[1]
    k = min((k for k in np.unique(l[t[:, 0]]) if (l == k).sum() > 50), key=lambda k: abs(q[l == k][:, 1].mean() - c)); t = t[l[t[:, 0]] == k]; u, i = np.unique(t, return_inverse=True); return q[u], i.reshape(-1, 3)
def fin(v, t):
    """Coupe chaque triangle en 4, puis arrondit."""
    e = np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1); u, i = np.unique(e, axis=0, return_inverse=True); m = i.ravel().reshape(3, -1).T + len(v); w = np.r_[v, v[u].mean(1)]
    return lisse(w, np.r_[np.c_[t[:, 0], m[:, 0], m[:, 2]], np.c_[t[:, 1], m[:, 1], m[:, 0]], np.c_[t[:, 2], m[:, 2], m[:, 1]], m], 4)
osL = {r['n']: r for r in load('os')}; arL = {r['n']: r for r in load('articulations')}
dv, dt = morceau(arL['Disques intervertébraux'], .998); vv, vt = morceau(osL['Vertèbres lombaires (L1 à L5)'], .985); c0 = dv.mean(0); ax_ = np.linalg.svd(dv - c0)[2][2]; ax_ *= np.sign(ax_[1]); print('axe du disque', ax_.round(3))
a = -np.arctan2(ax_[2], ax_[1]); Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); put = lambda v: ((v - c0) @ Rx.T)*2 + [0, 1.2, .022]
for _ in range(2): vv, vt = fin(vv, vt)
vv = put(vv); d = put(dv); th = np.arctan2(d[:, 2] - .022, d[:, 0]); rr = np.hypot(d[:, 0], d[:, 2] - .022); T0 = np.linspace(0, 2*np.pi, 72, endpoint=False); O = []
for s in T0: w = np.abs(np.angle(np.exp(1j*(th - s)))) < .14; O.append(rr[w].max() if w.any() else np.nan)
O = np.array(O); O = (O + O[(-np.arange(72) + 36) % 72])/2; O = (np.roll(O, 1) + 2*O + np.roll(O, -1))/4   # symétrique et lissé
print('disque : épaisseur', np.ptp(d[:, 1]).round(4), 'rayons', O.min().round(4), O.max().round(4), 'vertèbre', vv.min(0).round(3), vv.max(0).round(3), len(vv))
r0 = dict(n='vertebre', **enc(vv, vt)); r0['c'] = [round(float(x), 5) for x in O]; save('sain-dos.json', [r0])
