"""Calcul des muscles de « Bouger » (appelé par mouvement.py) : équilibre à chaque pose, pas de dynamique.
Comme dans les logiciels de biomécanique, un muscle est un faisceau de fibres tendues d'une attache à l'autre, qui s'enroulent autour des os sans s'en approcher plus qu'au repos.
Les tendons (parties fines) gardent leur longueur, le ventre prend le reste. La chair est ensuite reconstruite autour des fibres, à volume constant.
Rien n'impose la longueur : elle sort du calcul. On en tire le bras de levier (dL/dangle), comparé à des mesures publiées."""
import numpy as np, trimesh
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def normales(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); r = np.stack([np.bincount(F.ravel(), np.repeat(n[:, i], 3), len(V)) for i in range(3)], 1); return r / (np.linalg.norm(r, axis=1)[:, None] + 1e-15)
def volume(V, F, c, nc): return np.bincount(c[F[:, 0]], np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])) / 6, nc)
class Muscle:
    def __init__(s, m, org, ins, uni=0):
        """m : maillage ; org, ins : masques des sommets collés à l'os d'origine et à l'os d'insertion"""
        s.V0 = V = np.array(m.vertices); s.F = F = np.array(m.faces); N = len(V); s.ins = ins; s.uni = uni; s.fix = org | ins
        E = m.edges_unique; s.nc, s.comp = sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(len(E)), E.T), (N, N)), directed=False); s.N0 = normales(V, F); s.vol0c = volume(V - V.mean(0), F, s.comp, s.nc)
        s.rig = 0 if org.any() and ins.any() else 1 if ins.any() else 2          # un morceau attaché d'un seul côté suit simplement cet os
        if s.rig: s.P0 = V[:1, None]; s.att = np.ones(N); L = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); s.A = sparse.diags(1 / np.asarray(L.sum(1)).ravel()) @ L; return
        # champ u : 0 à l'origine, 1 à l'insertion ; son gradient donne le sens des fibres
        L = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); s.A = sparse.diags(1 / np.asarray(L.sum(1)).ravel()) @ L; G = sparse.diags(np.asarray(L.sum(1)).ravel()) - L; lib = ~s.fix; u = np.where(ins, 1., 0.); u[lib] = spsolve(G[lib][:, lib].tocsc(), -(G[lib][:, ~lib] @ u[~lib])); s.u = u
        t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a2 = np.einsum('ij,ij->i', n, n) + 1e-20; g = sum(u[F[:, i]][:, None] * np.cross(n, t[:, (i + 2) % 3] - t[:, (i + 1) % 3]) for i in range(3)) / a2[:, None]; s.gF = g
        f = np.stack([np.bincount(F.ravel(), np.repeat(g[:, i], 3), N) for i in range(3)], 1)
        for _ in range(8): f = s.A @ f * .7 + f * .3
        s.f = f / (np.linalg.norm(f, axis=1)[:, None] + 1e-15)
        # épaisseur le long du muscle : fin = tendon, épais = ventre
        th = np.full(N, .002); h, ir, it = m.ray.intersects_location(V - s.N0 * .0004, -s.N0, multiple_hits=False); th[ir] = np.minimum(np.linalg.norm(h - V[ir], axis=1), .09); b = np.clip((u * 20).astype(int), 0, 19); pr = np.array([np.median(th[b == i]) if (b == i).any() else 0 for i in range(20)]); s.prof = np.convolve(np.pad(pr, 1, 'edge'), [.25, .5, .25], 'valid') / pr.max(); s.brins()
    K = 41
    def brins(s, n=60, pas=.026):
        """fibres : on suit le gradient de u sur la surface dans chaque morceau, puis on regroupe par tranches de largeur"""
        m = trimesh.Trimesh(s.V0, s.F, process=False); g = s.gF / (np.linalg.norm(s.gF, axis=1)[:, None] + 1e-15); uF = s.u[s.F].mean(1); c = m.triangles_center; U_ = np.linspace(0, 1, s.K); s.P0, s.cb = [], []
        for q in range(s.nc):
            dep = np.flatnonzero((abs(uF - .5) < .06) & (s.comp[s.F[:, 0]] == q))
            if not len(dep): continue
            dep = dep[np.linspace(0, len(dep) - 1, min(n, len(dep))).astype(int)]; H = [[(.5 if 0 else uF[f], c[f])] for f in dep]; mq = m
            for sg in (1, -1):
                p, f = c[dep].copy(), dep.copy(); viv = np.ones(len(dep), bool)
                for _ in range(220):
                    r, _, f2 = trimesh.proximity.closest_point(mq, p + sg * g[f] * .004)
                    for x in np.flatnonzero(viv): H[x].append((uF[f2[x]], r[x]))
                    viv &= (uF[f2] > .015) & (uF[f2] < .985); p, f = r, f2
                    if not viv.any(): break
            L = []
            for h in H:
                h = sorted(h, key=lambda t: t[0]); uu = np.array([t[0] for t in h]); pp = np.array([t[1] for t in h])
                if uu[0] < .12 and uu[-1] > .88: L.append(np.stack([np.interp(U_, uu, pp[:, a]) for a in range(3)], 1))
            L = np.array(L); assert len(L), 'pas de fibre complète'; mi = L[:, s.K // 2]; d = np.linalg.svd(mi - mi.mean(0))[2][0]; x = (mi - mi.mean(0)) @ d; k = int(np.clip(round(np.ptp(x) / pas), 1, 9)); lim = np.linspace(x.min(), x.max(), k + 1); lim[-1] += 1
            for a, b in zip(lim, lim[1:]):
                o = (x >= a) & (x < b)
                if o.any():
                    G = L[o].mean(0)
                    for _ in range(6): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4
                    s.P0.append(G); s.cb.append(q)
        s.P0 = np.array(s.P0); s.cb = np.array(s.cb); s.ds0 = np.linalg.norm(np.diff(s.P0, axis=1), axis=2); s.Lb0 = s.ds0.sum(1); s.L0 = float(np.median(s.Lb0)); um = (U_[1:] + U_[:-1]) / 2; s.ven = S(np.interp(um * 20 - .5, range(20), s.prof), .25, .55) + .02
        # poids de chaque sommet sur les fibres de son morceau, au même niveau u
        fu = s.u * (s.K - 1); s.k0 = np.clip(fu.astype(int), 0, s.K - 2); s.fr = fu - s.k0; C = s.interp(s.P0); d = np.linalg.norm(C - s.V0, axis=2); d[(s.cb[:, None] != s.comp[None]) & (not s.uni)] = 9; sg = np.maximum(d.min(0), .008) * .9; w = np.exp(-((d - d.min(0)) / sg) ** 2 * 1.2); w[d > 8] = 0; s.w = w / w.sum(0); s.t0 = s.tang(s.P0)
        # attaches : le sommet suit l'os, avec un fondu
        a = s.fix.astype(float)
        for _ in range(5): a = np.maximum(s.A @ a, s.fix)
        s.att = a; s.moit = s.u > .5
    def interp(s, X): return X[:, s.k0] * (1 - s.fr)[None, :, None] + X[:, s.k0 + 1] * s.fr[None, :, None]
    def tang(s, P): t = np.gradient(P, axis=1); return t / (np.linalg.norm(t, axis=2)[:, :, None] + 1e-12)
    def libre(s, obst):
        if not obst: return []
        d = np.array([tree.query(s.P0.reshape(-1, 3))[0].reshape(s.P0.shape[:2]) for B, BN, tree in obst]); return list(np.minimum(np.minimum(d, .045), np.where(d > d.min(0) + 1e-9, d.min(0) * .6, d)))
    def tendre(s, P, a, b, obst, mg, n=500, pou=()):
        """fibre la plus courte entre a et b, contacts compris ; les noeuds glissent pour respecter tendon et ventre"""
        P = P.copy(); B_, K = len(P), s.K
        for it in range(n):
            P[:, 0], P[:, -1] = a, b; Q = P.copy(); Q[:, 1:-1] = (P[:, :-2] + P[:, 2:]) / 2; P = P * .2 + Q * .8
            if it % 3 == 0:
                pt = P.reshape(-1, 3); dp = np.zeros_like(pt)
                for (B, BN, tree), g in zip(obst, mg):
                    d, q = tree.query(pt); v = pt - B[q]; sd = np.einsum('ij,ij->i', v, BN[q]); dedans = (sd < 0) & (d < .03); dr = np.where(dedans[:, None], BN[q], v / (d[:, None] + 1e-9)); h = np.where(dedans, g.ravel() + d, np.clip(g.ravel() - d, 0, None)); x = dr * h[:, None]; dp = np.where((np.linalg.norm(x, axis=1) > np.linalg.norm(dp, axis=1))[:, None], x, dp)
                P = (pt + dp * .8).reshape(P.shape); P[:, 0], P[:, -1] = a, b
            for c in pou:                # la fibre coulisse dans la poulie : c'est le noeud le plus proche qui est retenu
                e = np.linalg.norm(P - c[:, None], axis=2); nd = e[:, 2:-2].argmin(1) + 2; z = np.arange(B_); l = e[z, nd]; dv = (c - P[z, nd]) * np.clip(1 - .004 / (l + 1e-9), 0, 1)[:, None]
                for o, f_ in ((0, 1.), (-1, .6), (1, .6)): P[z, nd + o] += dv * f_
            if it % 10 == 9:             # tendon à longueur fixe, le ventre absorbe
                ds = np.linalg.norm(np.diff(P, axis=1), axis=2); L = ds.sum(1); lt = (s.ds0 * (1 - s.ven)).sum(1); lv = (s.ds0 * s.ven).sum(1); lam = np.clip((L - lt) / lv, .3, 3); cib = s.ds0 * (1 - s.ven + s.ven * lam[:, None]); cib *= (L / cib.sum(1))[:, None]; sc = np.c_[np.zeros(B_), np.cumsum(ds, 1)]; st = np.c_[np.zeros(B_), np.cumsum(cib, 1)]
                P = np.array([np.stack([np.interp(st[i], sc[i], P[i, :, c]) for c in range(3)], 1) for i in range(B_)])
        return P
    def preparer(s, obst, pou=(), jeu=1.):
        """au repos la corde tendue n'est pas tout à fait la fibre réelle : on garde l'écart et on le reporte"""
        s.mg = [g * jeu for g in s.libre(obst)]; T0 = s.P0
        for n in (3000, 500): T0 = s.tendre(T0, s.P0[:, 0], s.P0[:, -1], obst, s.mg, n, pou)
        s.ec = s.P0 - T0; s.T = T0; s.tT = s.tang(T0); s.Lt0 = np.linalg.norm(np.diff(T0, axis=1), axis=2).sum(1)
    def poser(s, obst, fO, fI, axe, ang, pou=()):
        """fO, fI : mouvement des os d'origine et d'insertion ; axe, ang : rotation de l'un par rapport à l'autre ; RO rotation de l'os d'origine"""
        O, RO = fO; I, _ = fI; a, b = O(s.P0[:, 0]), I(s.P0[:, -1]); s.a_, s.b_ = a, b; P = s.tendre(s.T if not hasattr(s, 'Tp') else s.Tp, a, b, obst, s.mg, pou=pou); s.Tp = P; t = s.tang(P); Bn, K = P.shape[:2]
        # part de rotation déjà faite à chaque noeud : l'angle cumulé de la courbe
        rx = lambda X, th: rotv(X, axe, th); tr = np.linalg.norm(np.diff(t, axis=1), axis=2); cu = np.c_[np.zeros(Bn), np.cumsum(tr, 1)]; w = cu / (cu[:, -1:] + 1e-9) if ang else cu * 0; lin = np.linspace(0, 1, K); w = .5 * w + .5 * lin
        R = np.zeros((Bn, K, 3, 3))
        for i in range(3): e = np.zeros((Bn * K, 3)); e[:, i] = 1; R[..., i] = rotv(RO(e), axe, (w * ang).ravel()).reshape(Bn, K, 3)
        tb = np.einsum('bkij,bkj->bki', R, s.tT); v = np.cross(tb, t); c = np.einsum('bki,bki->bk', tb, t); X = np.zeros((Bn, K, 3, 3)); X[..., 0, 1], X[..., 0, 2], X[..., 1, 0], X[..., 1, 2], X[..., 2, 0], X[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]
        R = (np.eye(3) + X + X @ X / (1.02 + c)[..., None, None]) @ R; P = P + np.einsum('bkij,bkj->bki', R, s.ec)
        ds = np.linalg.norm(np.diff(P, axis=1), axis=2) / s.ds0; la = np.c_[ds[:, :1], (ds[:, 1:] + ds[:, :-1]) / 2, ds[:, -1:]]
        for _ in range(4): la[:, 1:-1] = (la[:, :-2] + 2 * la[:, 1:-1] + la[:, 2:]) / 4
        s.lam = la; mu = np.clip(la, .35, 3) ** -.5; C, C0, T0 = s.interp(P), s.interp(s.P0), s.interp(s.t0); Rv = R[:, s.k0] * (1 - s.fr)[None, :, None, None] + R[:, s.k0 + 1] * s.fr[None, :, None, None]; La, Mu = (x[:, s.k0] * (1 - s.fr) + x[:, s.k0 + 1] * s.fr for x in (la, mu)); of = s.V0[None] - C0; al = np.einsum('bvi,bvi->bv', of, T0)[..., None] * T0; fx = np.ones(s.nc); bon = np.where(s.moit[:, None], I(s.V0), O(s.V0))
        for _ in range(5):
            Y = C + np.einsum('bvij,bvj->bvi', Rv, al * La[..., None] + (of - al) * (Mu * fx[s.comp])[..., None]); Y = np.einsum('bv,bvi->vi', s.w, Y); Y = Y * (1 - s.att)[:, None] + bon * s.att[:, None]; vv = volume(Y - Y.mean(0), s.F, s.comp, s.nc); fx *= np.clip(s.vol0c / np.maximum(vv, 1e-9), .6, 1.6) ** .5
        s.vr = vv / s.vol0c
        s.gon = np.einsum('bv,bv->v', s.w, np.linalg.norm(of - al, axis=2) * (Mu * fx[s.comp] - 1)); s.Y, s.Rv = Y, np.einsum('bv,bvij->vij', s.w, Rv); s.L = float(np.median(np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1))); return Y
def rotv(X, a, t):
    t = np.broadcast_to(t, len(X)); c, si = np.cos(t)[:, None], np.sin(t)[:, None]; return X * c + np.cross(a, X) * si + (X @ a)[:, None] * a * (1 - c)
def porte(mere):
    """mouvement d'une attache posée sur un autre muscle déjà calculé (chef court du biceps, mollet sur le tendon d'Achille)"""
    T = cKDTree(mere.V0)
    def I(X):
        d, q = T.query(X, k=6); w = 1 / (d + 1e-4); w /= w.sum(1)[:, None]; return np.einsum('nk,nki->ni', w, mere.Y[q] + np.einsum('nkij,nkj->nki', mere.Rv[q], X[:, None] - mere.V0[q]))
    return I
def dense(m, pas=.009):
    while m.edges_unique_length.max() > pas: m = m.subdivide_to_size(pas)
    return trimesh.Trimesh(m.vertices, m.faces, process=True)
def axe_angle(R, ref):
    """rotation -> axe et angle ; ref : axe de la pose d'avant, pour ne pas changer de sens près de 180 degrés"""
    from scipy.spatial.transform import Rotation
    v = Rotation.from_matrix(R).as_rotvec(); t = np.linalg.norm(v)
    if t < 1e-6: return ref, 0.
    a = v / t; return (-a, 2 * np.pi - t) if a @ ref < 0 and t > 1.6 else (a, t)
def calculer(specs, cles, mouv, axe0, essai=None):
    """specs : dict(n, m maillage, o/i [(nom, maillage, art, part)], fo/fi filtres sur les sommets, mere, obs [(maillage, art, part)], pou [(point, art)]).
    mouv(art, part, k) -> fonction qui déplace des points avec l'os. Rend, par muscle, positions, normales et longueurs à chaque clé"""
    dens = {}
    def os3(m):
        if id(m) not in dens: x = dense(m); dens[id(m)] = (np.array(x.vertices), np.array(x.vertex_normals), cKDTree(x.vertices))
        return dens[id(m)]
    M_ = []
    for sp in specs:
        V = sp['m'].vertices; masque = lambda L, f, d: (np.min([os3(o[1])[2].query(V)[0] for o in L], 0) < d) & f(V)
        o = masque(sp['o'], sp['fo'], sp.get('do', .007)) if sp['o'] else sp['fo'](V); i = sp['fi'](V) if sp.get('mere') is not None or not sp['i'] else masque(sp['i'], sp['fi'], sp.get('di', .007)); s = Muscle(sp['m'], o & ~i, i, sp.get('uni', 0)); s.sp = sp; M_.append(s); s.axe = np.array(axe0, float); s.out = []; print('  ', sp['n'], len(V), 'attaches', o.sum(), i.sum(), 'fibres', len(s.P0), ['', 'RIGIDE insertion', 'RIGIDE origine'][s.rig], V.min(0).round(3), V.max(0).round(3), flush=True)
    def attache(L, k):
        if len(L) == 1: return mouv(L[0][2], L[0][3], k)
        def f(X): q = np.argmin([os3(o[1])[2].query(X)[0] for o in L], 0); return np.where((q == 0)[:, None], mouv(L[0][2], L[0][3], k)(X), sum((q == z)[:, None] * mouv(L[z][2], L[z][3], k)(X) for z in range(1, len(L)))) 
        return f
    rotde = lambda f: f(np.eye(3) * .01) - f(np.zeros((3, 3)))
    ordre = sorted(range(len(cles)), key=lambda q: (cles[q] < 0, abs(cles[q])))          # part du repos dans les deux sens
    for q in ordre:
        k = cles[q]
        for s in M_:
            sp = s.sp; ob = []
            for m, j, w in sp['obs']: B, BN, T = os3(m); g = mouv(j, w, k); v = g(B); ob.append((v, g(B + BN * .01) - v, cKDTree(v))); ob[-1] = (v, ob[-1][1] / .01, ob[-1][2])
            for x in sp.get('sur', []):     # muscle posé sur un autre, déjà calculé : on n'en garde que la face tournée vers l'arrière
                me = M_[x]; f_ = me.N0[:, 2] < -.2; y_ = me.out[-1][1]; ob.append((y_[f_], normales(y_, me.F)[f_], cKDTree(y_[f_])))
            fO = attache(sp['o'], k) if sp['o'] else sp['tO'](k); RO = (rotde(mouv(sp['o'][0][2], sp['o'][0][3], k)) / .01).T if sp['o'] else np.eye(3)
            if sp.get('mere') is not None: me = M_[sp['mere']]; fI = porte(me); R = me.Rv[cKDTree(me.V0).query(s.V0[s.ins])[1]].mean(0); u_, _, v_ = np.linalg.svd(R); RI = u_ @ v_
            else: fI = attache(sp['i'], k); RI = (rotde(mouv(sp['i'][0][2], sp['i'][0][3], k)) / .01).T
            if s.rig: y = (fI if s.rig == 1 else fO)(s.V0); s.Y = y; s.out.append((q, y, normales(y, s.F), 1., 1., 1., np.zeros(len(y)))); continue
            if k < 0 and not getattr(s, 'neg', 0): s.neg = 1; l_ = np.linspace(0, 1, s.K)[None, :, None]; q_ = s.T.reshape(-1, 3); s.Tp = fO(q_).reshape(s.T.shape) * (1 - l_) + fI(q_).reshape(s.T.shape) * l_; s.axe = np.array(axe0, float)
            s.axe, t = axe_angle(RI @ RO.T, s.axe) if k else (s.axe, 0.); pou = [(np.linalg.norm(s.P0 - np.array(c)[None, None], axis=2).mean(0).argmin(), mouv(j, *(w or [1]), k)) for c, j, *w in sp.get('pou', [])] + [(abs(s.P0[:, :, 1].mean(0) - y_).argmin(), mouv(j, 1, k)) for y_, j in sp.get('pouy', [])]; pou = [g(s.P0[:, nd]) for nd, g in pou]
            if k == 0: s.preparer(ob, pou, sp.get('jeu', 1.))
            elif sp.get('suit'):        # départ de la pose : chaque noeud suit l'os dont il est le plus proche au repos, pour rester du bon côté
                co = [(o[1], o[2], o[3]) for o in list(sp['o']) + list(sp['i'])] + list(sp['obs']); q_ = s.T.reshape(-1, 3); nr = np.argmin([os3(m)[2].query(q_)[0] for m, j, w in co], 0); po_ = np.stack([mouv(j, w, k)(q_) for m, j, w in co])
                Y_ = po_[nr, np.arange(len(q_))].reshape(s.T.shape); Y_[:, 0], Y_[:, -1] = fO(s.T[:, 0]), fI(s.T[:, -1])
                for _ in range(3): Y_[:, 1:-1] = (Y_[:, :-2] + 2 * Y_[:, 1:-1] + Y_[:, 2:]) / 4
                s.Tp = Y_
            if sp.get('fixe'):          # tendon seul : son bout libre monte ou descend pour garder la même longueur
                d0, d1 = s.dh if hasattr(s, 'dh') else 0., None; x0 = d0; y = s.poser(ob, (sp['tO'](x0), lambda e: e), (fI, 0), s.axe, t, pou); L0 = s.out[0][3] if s.out else s.L; e0 = s.L - L0; x1 = x0 - e0
                for _ in range(4):
                    y = s.poser(ob, (sp['tO'](x1), lambda e: e), (fI, 0), s.axe, t, pou); e1 = s.L - L0
                    if abs(e1) < 1e-4 or abs(e1 - e0) < 1e-7: break
                    x0, x1, e0 = x1, x1 - e1 * (x1 - x0) / (e1 - e0), e1
                s.dh = x1
            else: y = s.poser(ob, (fO, lambda e, RO=RO: e @ RO.T), (fI, 0), s.axe, t, pou)
            if essai and sp['i'] and any(o[2] is not None and o[2] >= essai[0] for o in sp['i']):    # bras de levier comme dans les publications : on tourne la seule articulation étudiée de 3 degrés de chaque côté
                ja, ce, ax = essai; pa = mouv(ja, 0, k); mo = lambda j: j is not None and j >= ja; pj = [c[1] for c in sp.get('pou', [])] + [c[1] for c in sp.get('pouy', [])]; ck, ak = pa(np.array([ce]))[0], pa(np.array([ce, ce + ax])); ak = ak[1] - ak[0]; l_ = []
                for dt in (-.0524, .0524):
                    tn = lambda X: ck + rotv(X - ck, ak, dt); o2 = [(tn(B), rotv(BN, ak, dt), cKDTree(tn(B))) if j is not None and j >= ja else o_ for (B, BN, T), o_, (m, j, w) in zip(ob, ob, sp['obs'])] + ob[len(sp['obs']):]; P = s.tendre(s.Tp, tn(s.a_) if mo(sp['o'][0][2]) else s.a_, tn(s.b_), o2, s.mg, pou=[tn(p) if mo(j) else p for p, j in zip(pou, pj)]); l_.append(np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1))
                s.lev = getattr(s, 'lev', {}); s.lev[k] = (l_[0] - l_[1]) / .1048 * 100
            s.out.append((q, y, normales(y, s.F), s.L, float(s.vr.min()), float(s.vr.max()), s.gon))
    for s in M_: s.out.sort(key=lambda t: t[0])
    return M_
