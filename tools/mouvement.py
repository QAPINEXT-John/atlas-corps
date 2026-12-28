#!/usr/bin/env python3
"""Modèles de « Bouger » -> www/mouv-*.json (muscles principaux, os, peau) et www/mouv-*-plus.json (les autres muscles, chargés à la demande).
Côté gauche de l'atlas, homme ; app.js le déforme pour la femme. Une articulation j a un centre c, un axe a, un parent p et une table t (avancement -> degrés).
Chaque sommet porte 4 octets : w (part de la rotation de son articulation), g (glissement, signé), b (gonflement, signé), et pour la peau l'opacité, sinon le mode ;
et, s'il y a plusieurs articulations, le numéro de la sienne (n2). Modes : 0 tourne de w ; 85 ligne droite entre le corps fixe et l'os ; 170 entre l'os parent et l'os.
Les os suivent les angles des sources. Les muscles f et e sont calculés par muscles.py à quelques poses (K.k) : chaque sommet garde alors
l'écart D avec la rotation simple ci-dessus, et sa normale ; app.js passe d'une pose à l'autre. Les doigts restent géométriques (voir main). Option « voir » : /tmp/mv.png"""
import sys, base64
from lib3 import *
import trimesh
from scipy.spatial import cKDTree
import muscles
DB = {f: load(f) for f in ('muscles', 'os', 'articulations', 'corps')}
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
EXT = float(sys.argv[sys.argv.index('ext') + 1]) if 'ext' in sys.argv else 25.      # le bras tourne un peu vers l'extérieur en montant
GM, BM = .045, .010      # 127 = 45 mm de glissement, 10 mm de gonflement
U = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def morceaux(n, f, mini=20, milieu=0):
    r = []
    for d in DB[f]:
        if d['n'] != n or d.get('z') == 'f': continue
        for c in trimesh.Trimesh(*dec(d), process=True).split(only_watertight=False):
            if len(c.vertices) > mini and (milieu or c.vertices[:, 0].mean() > .004): r.append(c)
    assert r, n; return r
gauche = lambda *a, **k: trimesh.util.concatenate(morceaux(*a, **k))
def cercle(P):      # cercle dans le plan (y, z)
    A = np.c_[2 * P[:, 1:], np.ones(len(P))]; y, z, c = np.linalg.lstsq(A, (P[:, 1:] ** 2).sum(1), rcond=None)[0]; return y, z, np.sqrt(c + y * y + z * z)
def rot(P, C, a, t):
    q = P - C; t = np.broadcast_to(t, len(P)); c, s = np.cos(t)[:, None], np.sin(t)[:, None]; return C + q * c + np.cross(a, q) * s + (q @ a)[:, None] * a * (1 - c)
def plie(V, N, A, I, K, k):
    """même calcul que le shader de app.js"""
    J, pv = K['j'], K.get('v'); w, g, b = A[:, 0] / 255., (A[:, 1] - 128.) / 127 * GM, (A[:, 2] - 128.) / 127 * BM; mo = np.zeros(len(V)) if K.get('peau') else A[:, 3]
    an = [np.radians(np.interp(k, *zip(*j['t']))) for j in J]; q = V + np.array([0, 1, 0]) * (g * k)[:, None] + N * (b * k)[:, None]; r = np.zeros_like(V)
    def plein(P, j):
        while j >= 0: P = rot(P, np.array(J[j]['c']), np.array(J[j]['a']), an[j]); j = J[j]['p']
        return P
    if pv: q = rot(q, np.array(pv['c']), np.array(pv['a']), w * np.radians(np.interp(k, *zip(*pv['t']))))
    for j in range(len(J)):
        m = I == j
        if not m.any(): continue
        C, a = np.array(J[j]['c']), np.array(J[j]['a']); x = plein(rot(q[m], C, a, w[m] * an[j]), J[j]['p']); f = plein(q[m], j); p = plein(q[m], J[j]['p']); W_ = w[m][:, None]
        r[m] = np.where((mo[m] < 40)[:, None], x, np.where((mo[m] < 130)[:, None], q[m] * (1 - W_) + f * W_, p * (1 - W_) + f * W_))
    return r
MOD = {}
def peau(test):
    m = trimesh.Trimesh(*dec(DB['corps'][0]), process=True); m = max(m.split(only_watertight=False), key=lambda c: len(c.faces)); m = m.submesh([np.flatnonzero(test(m.triangles_center))], append=True); return max(m.split(only_watertight=False), key=lambda c: len(c.faces))
def calcul(K, L, specs, cles):
    """remplace le réglage à la main des muscles de L par le calcul ; rend les longueurs relatives"""
    J = [dict(j, a=U(j['a'])) for j in K['j']]; KK = {**K, 'j': J}
    def mouv(j, w, k):
        if j is None: return lambda X: np.array(X, float)
        def f(X): n = len(X); A = np.zeros((n, 4)); A[:, 0] = 255 * w; A[:, 1:3] = 128; return plie(np.array(X, float), np.zeros((n, 3)), A, np.full(n, j), KK, k)
        return f
    M_ = muscles.calculer(specs, cles, mouv, J[-1]['a']); G_ = {}
    for s in M_: G_.setdefault(s.sp['n'], []).append(s)
    for s in M_:                # une pointe isolée n'est pas du muscle : le déplacement d'un sommet suit celui de ses voisins
        if not s.sp.get('lis'): continue
        for c, o in enumerate(s.out):
            d = o[1] - s.V0; k_ = (1 - s.att)[:, None] * .6
            for _ in range(5): d = d * (1 - k_) + (s.A @ d) * k_
            s.out[c] = (o[0], s.V0 + d, muscles.normales(s.V0 + d, s.F)) + o[3:]
    for g in G_.values():       # deux morceaux d'un même muscle restent bord à bord : près du voisin, on fait la moyenne des deux déplacements
        if len(g) < 2 or not g[0].sp.get('joint'): continue
        old = [[o[1] - s.V0 for o in s.out] for s in g]; T_ = [cKDTree(s.V0) for s in g]
        for a, s in enumerate(g):
            W_ = np.zeros(len(s.V0)); q_ = np.zeros((len(cles), len(s.V0), 3))
            for b in range(len(g)):
                if b == a: continue
                d, i = T_[b].query(s.V0, k=5); w = np.exp(-(d.mean(1) / .016) ** 2); m_ = np.exp(-(d - d[:, :1]) / .004); m_ /= m_.sum(1)[:, None]; W_ += w
                for c in range(len(cles)): q_[c] += w[:, None] * np.einsum('nk,nki->ni', m_, old[b][c][i])
            for _ in range(3): W_ = s.A @ W_; q_ = np.stack([s.A @ x for x in q_])
            for c in range(len(cles)): o = s.out[c]; y = s.V0 + (old[a][c] + q_[c]) / (1 + W_)[:, None]; s.out[c] = (o[0], y, muscles.normales(y, s.F)) + o[3:]
    for s in M_:                # un muscle posé sur un autre ne le traverse pas : ses sommets restent au-dessus de lui comme au repos
        for x in s.sp.get('sur', []):
            for me in G_[M_[x].sp['n']]:
                fa = me.F[(muscles.normales(me.V0, me.F)[me.F].mean(1)[:, 2] < -.2)]; sd0 = None
                for c in sorted(range(len(cles)), key=lambda c: abs(cles[c])):
                    m2 = trimesh.Trimesh(me.out[c][1], fa, process=False); y = s.out[c][1]; p, d, f_ = trimesh.proximity.closest_point(m2, y); sd = np.einsum('ij,ij->i', y - p, m2.face_normals[f_]); bv = np.linalg.norm(y - p, axis=1)
                    if sd0 is None: sd0 = np.where(bv < .02, np.clip(sd, .0028, .004), 0)
                    po = np.where((bv < .03) & (sd > -.028), np.clip(np.maximum(sd0, .0028) - sd, 0, None), 0) * (bv < abs(sd) + .002)
                    for _ in range(2): po = np.maximum(po, s.A @ po)
                    y = y + m2.face_normals[f_] * po[:, None] * (1 - s.att)[:, None]; o = s.out[c]; s.out[c] = (o[0], y, muscles.normales(y, s.F)) + o[3:]
    out = []; ang = np.array([sum(np.interp(c, *zip(*j['t'])) for j in J) for c in cles]); z0 = cles.index(0); K['k'] = cles; Lg = {}
    for e in L:
        g = G_.get(e[0])
        if not g: out.append(e); continue
        V = np.concatenate([s.V0 for s in g]); off = np.cumsum([0] + [len(s.V0) for s in g]); m = trimesh.Trimesh(V, np.concatenate([s.F + o for s, o in zip(g, off)]), process=False); wf = POIDS[e[0]](V); w, i = wf if isinstance(wf, tuple) else (wf, e[6]); w = np.broadcast_to(w, len(V)); mo = 0 if e[7] is None else e[7]
        A = np.stack([(w * 255).round(), 0 * w + 128, 0 * w + 128, 0 * w + mo], 1); D = []; NN = []
        for q, c in enumerate(cles): Y = np.concatenate([s.out[q][1] for s in g]); D.append(Y - plie(V, V * 0, A, np.broadcast_to(i, len(V)), KK, c)); NN.append(np.concatenate([s.out[q][2] for s in g]))
        if len(g) > 1: print('     par morceau', [' '.join('%.2f' % (s.out[q][3] / s.out[z0][3]) for q in range(0, len(cles), 2)) for s in g])
        vol = np.array([s.vol0c.sum() for s in g]); l = np.array([sum(v * s.out[q][3] / s.out[z0][3] for v, s in zip(vol, g)) / vol.sum() for q in range(len(cles))]); Lg[e[0]] = l.round(3).tolist(); ab = np.array([sum(v * s.out[q][3] for v, s in zip(vol, g)) / vol.sum() for q in range(len(cles))]); lev = -np.diff(ab) / np.radians(np.diff(ang)) * 100
        print('  %-38s longueur %s  levier cm %s  volume %.2f-%.2f  écart repos %.1f mm' % (e[0], ' '.join('%.2f' % x for x in l), ' '.join('%.1f' % x for x in lev), min(s.out[q][4] for s in g for q in range(len(cles))), max(s.out[q][5] for s in g for q in range(len(cles))), np.abs(D[z0]).max() * 1000)); D[z0] = D[z0] * 0
        gon = np.concatenate([s.out[-1 if cles[-1] else 0][6] for s in g]); out.append((e[0], e[1], m, w, None, gon.clip(-BM, BM), i, e[7], np.array(D), np.array(NN), Lg[e[0]]))
    return out
POIDS = {}
def ecrire(k, K, L, plus, peau_, wp, alpha):
    """L : (nom, type, maillage, w, g, b, i, mode) ; type o os, c cartilage ou tendon, f et e les deux groupes, n autres muscles, p peau"""
    z = lambda m, x, d=0.: np.full(len(m.vertices), d) if x is None else np.broadcast_to(np.asarray(x, float), len(m.vertices))
    ref = [(m.vertices, z(m, b)) for n, t, m, w, g, b, i, mo, *_ in L if t in 'fe']; T = cKDTree(np.concatenate([v for v, _ in ref])); B = np.concatenate([b for _, b in ref])
    d, i = T.query(peau_.vertices, k=6); b = B[i].mean(1) * np.exp(-(d.mean(1) / .03) ** 2); w, ii, mo = wp(peau_.vertices); L = L + [('Peau', 'p', peau_, w, None, b, ii, alpha(peau_.vertices, z(peau_, w)))]
    K['j'] = [dict(c=[round(float(x), 5) for x in j['c']], a=[round(float(x), 5) for x in U(j['a'])], p=j['p'], t=j['t']) for j in K['j']]
    def sortie(L, f, tete):
        out = []
        for n, t, m, w, g, b, i, mo, *calc in L:
            lin = COURSE.get(n)
            if calc: b = None
            A = np.stack([z(m, w) * 255, 128 + z(m, g) / GM * 127, 128 + z(m, b) / BM * 127, z(m, mo) * 255 if t == 'p' else z(m, mo)], 1).round().clip(0, 255); I = z(m, i).astype('u1'); o = dict(n=n, t=t, a=base64.b64encode(A.astype('u1').tobytes()).decode(), **enc(m.vertices, m.faces))
            if len(K['j']) > 1: o['n2'] = base64.b64encode(I.tobytes()).decode()
            if calc:
                D, NN, lg = calc; e = float(np.abs(D).max()) + 1e-9; o.update(D=base64.b64encode((D / e * 32767).round().astype('<i2').tobytes()).decode(), N=base64.b64encode((NN * 127).round().astype('i1').tobytes()).decode(), e=round(e, 6))
                if k != 'epaule' and n != 'Muscle poplité': o['L'] = lg     # épaule et poplité : bras de levier trop loin des mesures publiées, on n'affiche pas la longueur
            if lin is not None: tx = K['j'][-1]['t']; am = tx[-1][1]; o['L'] = [round(1 + lin * (float(np.interp(c, *zip(*tx))) / am), 3) for c in K.setdefault('k', [0, .25, .5, .75, 1])]
            out.append(o); MOD.setdefault(k, (K, []))[1].append((n, t, m, A, I, calc))
        if tete: out[0]['K'] = {**K, 'G': GM, 'B': BM}
        s = json.dumps(out, separators=(',', ':'), ensure_ascii=False); open(W + f, 'w').write(s); print(f, len(out), 'éléments', sum(len(x[2].vertices) for x in L), 'sommets', len(s) // 1024, 'Ko')
    sortie(L, 'mouv-' + k + '.json', 1)
    if plus: sortie(plus, 'mouv-' + k + '-plus.json', 0)
os_ = lambda n, w=1, i=0, f='os', t='o': (n, t, gauche(n, f), w, None, None, i, None)
def muscle(n, t, wf, gl=0, go=0, av=1, i=0, mode=None, fin=1, lisse=1):
    """gl : glissement du ventre vers le haut, go : gonflement, av : côté libre (+ devant, - derrière)"""
    if t in 'fe': POIDS[n] = wf
    m = gauche(n, 'muscles'); m = m.subdivide_loop(1) if lisse else m; V = m.vertices; u = (V[:, 1].max() - V[:, 1]) / np.ptp(V[:, 1]) / fin; r = wf(V); w, i = r if isinstance(r, tuple) else (r, i)
    d = np.clip(m.vertex_normals @ np.array([.35, 0, av]) + .25, 0, 1); return (n, t, m, w, gl * S(u, .02, .70) * (1 - S(u, .72, .97)), go * np.sin(np.pi * np.clip(u / .85, 0, 1)) ** 1.6 * d, i, mode)
def sp(n, o, i, obs, fo=lambda V: V[:, 0] > -9, fi=lambda V: V[:, 0] > -9, seul=None, **k):
    """une fiche de calcul par morceau du muscle ; un petit maillage est affiné"""
    r = []
    for q, c in enumerate([gauche(n, 'muscles')] if k.get('uni') else sorted(morceaux(n, 'muscles'), key=lambda c: c.vertices[:, 1].min())):
        if seul is None or q in seul: r.append(dict(n=n, m=c.subdivide_loop(1) if len(c.vertices) < 520 else c, o=o, i=i, obs=obs, fo=fo, fi=fi, **k))
    return r
haut = lambda y: (lambda V: V[:, 1] > y); bas_ = lambda y: (lambda V: V[:, 1] < y); bout = lambda V: V[:, 1] < V[:, 1].min() + .012
def course(n, t, wf, J, av=1, i=0, doigt=None):
    """muscle à longs tendons (doigts, orteils) : la course vient de la géométrie, somme sur les articulations traversées de (distance du tendon à l'axe) x (angle).
    Chaque point du tendon glisse de la course des articulations situées après lui ; le ventre se raccourcit d'autant et s'épaissit à volume constant"""
    m = gauche(n, 'muscles').subdivide_loop(1); V = m.vertices; r = wf(V); w, i = r if isinstance(r, tuple) else (r, i); w = np.broadcast_to(w, len(V)); I = np.broadcast_to(i, len(V)); y = V[:, 1]; L_ = float(np.ptp(y)); sg = 1 if t == 'f' else -1
    ch = doigt or [[0]]; dq = np.full(len(V), -1) if doigt else np.zeros(len(V), int); tot = []; G_ = np.zeros(len(V)); ex = {}
    for q, js in enumerate(ch):
        if doigt: dq[np.isin(I, js) & (w > 0)] = q
        for j in js:
            c, a = np.array(J[j]['c']), U(J[j]['a']); v = V - c; d = np.linalg.norm(v - (v @ a)[:, None] * a, axis=1); pr = np.argsort(np.linalg.norm(v, axis=1))[:14]; ok = np.linalg.norm(v[pr], axis=1) < (.016 if doigt else .06)
            ex[j] = float(np.median(d[pr][ok])) * np.radians(J[j]['t'][-1][1]) if ok.sum() > 3 else 0.
        if sum(ex[j] for j in js): tot.append(sum(ex[j] for j in js))
    e = float(np.mean(tot))
    if doigt:
        G_[:] = e
        for q, js in enumerate(ch):     # dans le doigt : seulement les articulations qui restent après le point
            for k_, j in enumerate(js): s_ = dq == q; s_ &= I == j; G_[s_] = sum(ex[x] for x in js[k_ + 1:]) + ex[j] * (1 - w[s_])
    else: G_ = e * (1 - w)
    u = (y.max() - y) / L_; ve = .55 if doigt else .75; G_ = G_ * S(u, .02, ve); A_ = m.edges_unique
    for _ in range(6): s_ = np.bincount(A_.ravel(), np.r_[G_[A_[:, 1]], G_[A_[:, 0]]].reshape(2, -1).T.ravel(), len(V)); G_ = .5 * G_ + .5 * s_ / np.bincount(A_.ravel(), minlength=len(V))
    if doigt: G_ *= S(y, .79, .87)       # passé le poignet, le tendon glisse dans sa gaine : sa forme ne change plus
    f = ((1 - sg * e / (L_ * ve)) ** -.5 - 1) * .009; go = f * np.sin(np.pi * np.clip(u / ve, 0, 1)) * np.clip(m.vertex_normals @ np.array([.35, 0, av]) + .25, 0, 1); print('  %-38s course %.0f mm, par doigt %s, longueur %.2f' % (n, e * 1000, np.round(np.array(tot) * 1000), 1 - sg * e / L_)); COURSE[n] = -sg * e / L_
    return (n, t, m, w, np.clip(sg * G_, -GM, GM), go, i, None)
COURSE = {}
def autres(noms, wf): return [muscle(n, 'n', wf, lisse=0) for n in noms]
FAIRE = [a for a in sys.argv[1:] if a in ('coude', 'genou', 'cheville', 'epaule', 'main')] or ['coude', 'genou', 'cheville', 'epaule', 'main']
main = ['Os scaphoïde', 'Os lunatum', 'Triquetrum et pisiforme', 'Trapèze et trapézoïde', 'Capitatum et hamatum', 'Métacarpiens', 'Phalanges de la main']; pied = ['Talus', 'Calcanéus', 'Naviculaire, cuboïde et cunéiformes', 'Métatarsiens', 'Phalanges du pied']
AVB = ['Muscle rond pronateur', 'Muscle fléchisseur radial du carpe', 'Muscle long palmaire', 'Muscle fléchisseur ulnaire du carpe', 'Muscles extenseurs radiaux du carpe', 'Muscles extenseurs des doigts', 'Muscle extenseur ulnaire du carpe', 'Muscle fléchisseur superficiel des doigts', 'Muscle fléchisseur profond des doigts', 'Muscle long fléchisseur du pouce', 'Muscle supinateur', 'Muscles profonds du pouce et de l’index']
JB = ['Muscle soléaire', 'Muscle tibial antérieur', 'Muscle long extenseur des orteils', 'Muscle long fibulaire', 'Muscle court fibulaire', 'Muscle tibial postérieur', 'Muscle long fléchisseur des orteils', 'Muscle long fléchisseur de l’hallux', 'Muscle long extenseur de l’hallux']
if 'coude' in FAIRE:        # charnière au centre du bas de l'humérus
    h = gauche('Humérus', 'os').vertices; y, z_, r = cercle(h[h[:, 1] < 1.098]); C = [.218, y, z_]; s = lambda V: C[1] - V[:, 1]; fl = lambda a, b: (lambda V: S(s(V), a, b))
    K = dict(M=140, j=[dict(c=C, a=-U([1, .06, -.10]), p=-1, t=[[0, 0], [1, 140]])]); hu, sc, ra, ul = (gauche(n, 'os') for n in ('Humérus', 'Scapulas (omoplates)', 'Radius', 'Ulna (cubitus)')); H_, S_, R_, U_ = ('h', hu, None, 1), ('s', sc, None, 1), ('r', ra, 0, 1), ('u', ul, 0, 1); ob = [(hu, None, 1), (ra, 0, 1), (ul, 0, 1)]
    sps = sp('Muscle brachial', [H_], [U_, R_], ob, haut(1.235), bas_(1.07)) + sp('Muscle biceps brachial', [S_, H_], [R_], ob, haut(1.33), bas_(1.064), seul=[0]) + sp('Muscle biceps brachial', [S_, H_], [], ob, haut(1.33), bout, seul=[1], mere=1) + sp('Muscle brachio-radial', [H_], [R_], ob, haut(1.16), bas_(.885)) + sp('Muscle triceps brachial', [H_, S_], [U_], ob, haut(1.26), bas_(1.115)) + sp('Muscle anconé', [H_], [U_], ob, haut(1.10), bas_(1.035))
    ecrire('coude', K, calcul(K,
        [os_('Humérus', 0), os_('Scapulas (omoplates)', 0), os_('Clavicules', 0), os_('Radius'), os_('Ulna (cubitus)')] + [os_(n) for n in main] +
        [muscle('Muscle biceps brachial', 'f', fl(-.045, .040), .036, .0075), muscle('Muscle brachial', 'f', fl(-.040, .035), .016, .004), muscle('Muscle brachio-radial', 'f', fl(-.085, .045), .006, .004, .6),
         muscle('Muscle triceps brachial', 'e', fl(-.080, -.012), -.018, -.0035, -1), muscle('Muscle anconé', 'e', fl(-.035, .015), 0, 0, -1)], sps, [x / 7 for x in range(8)]),
        autres(AVB, fl(-.035, .030)) + autres(['Muscle deltoïde', 'Muscle coraco-brachial', 'Muscle supra-épineux', 'Muscle infra-épineux', 'Muscle grand rond', 'Muscle petit rond'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > np.interp(c[:, 1], [1.17, 1.28, 1.40], [.165, .165, .125])) & (c[:, 1] < 1.47)), lambda V: (fl(-.055, .055)(V), 0, 0),
        lambda V, w: 1 - S(np.interp(V[:, 1], [1.10, 1.17, 1.28, 1.40], [0, .195, .20, .17]) - V[:, 0], 0, .03))
if 'genou' in FAIRE:        # charnière au centre de l'arrière des condyles, plus un pivot du tibia (v) autour du condyle interne : 6 degrés dès 30 degrés, 15 à fond
    f = gauche('Fémurs', 'os').vertices; c = f[(f[:, 1] < .470) & (f[:, 2] < -.030) | (f[:, 1] < .437)]; y, z_, r = cercle(c); C = [.088, y, z_]; s = lambda V: C[1] - V[:, 1]; fl = lambda a, b: (lambda V: S(s(V), a, b)); RO = .84; q = lambda V: RO * S(s(V), -.105, -.018) + (1 - RO) * S(s(V), .030, .075)
    K = dict(M=130, v=dict(c=[.066, y, z_ + .002], a=[0, -1, 0], t=[[0, 0], [.23, 6], [1, 15]]), j=[dict(c=C, a=[1, 0, 0], p=-1, t=[[0, 0], [1, 130]])]); fe, bs, ro, ti, pe = (gauche(n, 'os') for n in ('Fémurs', 'Os coxaux (bassin)', 'Rotules', 'Tibias', 'Fibulas (péronés)')); F_, B_, T_, P_ = ('f', fe, None, 1), ('b', bs, None, 1), ('t', ti, 0, 1), ('p', pe, 0, 1); od = [(fe, None, 1), (ro, 0, RO), (ti, 0, 1)]; oa = [(fe, None, 1), (ti, 0, 1), (pe, 0, 1)]
    sps = [x for n, y in (('Muscle vaste intermédiaire', .70), ('Muscle vaste latéral', .70), ('Muscle vaste médial', .66), ('Muscle droit fémoral', .88)) for x in sp(n, [F_, B_], [T_, ('r', ro, 0, RO)], od, haut(y), bas_(.415), di=.012, do=.012, pou=[([.090, .468, .012], 0, RO), ([.090, .428, .010], 0, RO)])]
    sps += sp('Muscle biceps fémoral', [B_, F_], [P_, T_], oa, haut(.66), bas_(.425), do=.012, di=.010) + sp('Muscle semi-tendineux', [B_], [T_], oa, haut(.77), bas_(.375), do=.015, di=.012) + sp('Muscle semi-membraneux', [B_], [T_], oa, haut(.76), bas_(.42), do=.015, di=.010) + sp('Muscle gastrocnémien', [F_], [('t', ti, 0, 1)], [(fe, None, 1)], haut(.465), bout, do=.012, di=.2) + sp('Muscle poplité', [F_], [T_], [(fe, None, 1)], haut(.445), bas_(.385), do=.010, di=.010)
    ecrire('genou', K, calcul(K,
        [os_('Fémurs', 0), os_('Os coxaux (bassin)', 0), os_('Rotules', RO), os_('Tibias'), os_('Fibulas (péronés)')] + [os_(n) for n in pied] + [os_(n, 1, 0, 'articulations', 'c') for n in ('Ménisque médial', 'Ménisque latéral')] + [os_('Tendon d’Achille', 1, 0, 'muscles', 'c')] +
        [muscle('Muscle droit fémoral', 'e', q, -.034, -.005), muscle('Muscle vaste latéral', 'e', q, -.028, -.004), muscle('Muscle vaste médial', 'e', q, -.028, -.004), muscle('Muscle vaste intermédiaire', 'e', q, -.022, -.002),
         muscle('Muscle biceps fémoral', 'f', fl(-.075, .045), .036, .006, -1), muscle('Muscle semi-tendineux', 'f', fl(-.075, .060), .036, .005, -1), muscle('Muscle semi-membraneux', 'f', fl(-.070, .050), .032, .005, -1), muscle('Muscle gastrocnémien', 'f', fl(-.050, .025), 0, .002, -1), muscle('Muscle poplité', 'f', fl(-.018, .030), 0, .001, -1)], sps, [x / 6 for x in range(7)]),
        autres(JB, fl(-.02, .02)) + autres(['Muscle sartorius', 'Muscle gracile'], fl(-.075, .060)) + autres(['Tractus ilio-tibial'], fl(-.08, .05)) + autres(['Muscle long adducteur', 'Muscle grand adducteur', 'Muscle court adducteur', 'Muscle pectiné', 'Muscle grand fessier', 'Muscle moyen fessier', 'Muscle tenseur du fascia lata'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > .002) & (c[:, 0] < np.interp(c[:, 1], [.7, .8, 1.0], [.3, .195, .18])) & (c[:, 1] < .99)), lambda V: (fl(-.080, .080)(V), 0, 0), lambda V, w: 1 - S(V[:, 1], .80, .96))
if 'cheville' in FAIRE:     # charnière d'une malléole à l'autre ; + pointe du pied, - pied relevé
    C = [.092, .066, -.040]; s = lambda V: C[1] - V[:, 1]
    # devant, le pied commence plus haut que derrière : on mesure le long d'un plan penché
    p = lambda V: s(V) + .55 * (V[:, 2] - C[2]); fl = lambda a, b: (lambda V: S(p(V), a, b)); ach = lambda V: S(s(V), -.022, .012); POIDS['Tendon d’Achille'] = ach
    K = dict(M=50, j=[dict(c=C, a=U([.95, -.20, -.12]), p=-1, t=[[-.4, -20], [0, 0], [1, 50]])]); fe, ti, pe, ca, ta = (gauche(n, 'os') for n in ('Fémurs', 'Tibias', 'Fibulas (péronés)', 'Calcanéus', 'Talus')); av_ = [(n, gauche(n, 'os'), 0, 1) for n in ('Naviculaire, cuboïde et cunéiformes', 'Métatarsiens', 'Phalanges du pied')]; tb = [(ti, None, 1), (pe, None, 1), (ca, 0, 1), (ta, 0, 1)]
    ach_m = gauche('Tendon d’Achille', 'muscles'); hautA = ach_m.vertices[:, 1].max()
    sps = [dict(n='Tendon d’Achille', m=ach_m, o=[], i=[('c', ca, 0, 1)], obs=tb, fo=haut(hautA - .012), fi=bas_(.062), di=.010, fixe=1, tO=lambda d: (lambda X: X + np.array([0, d, 0])))]
    sps += sp('Muscle soléaire', [('t', ti, None, 1), ('p', pe, None, 1)], [], tb, haut(.33), bout, mere=0, do=.012) + sp('Muscle gastrocnémien', [('f', fe, None, 1)], [], tb, haut(.465), bout, mere=0, do=.012, lis=1)
    sps += sp('Muscle tibial antérieur', [('t', ti, None, 1), ('p', pe, None, 1)], av_, tb + [(x[1], 0, 1) for x in av_], haut(.33), bas_(.055), do=.012, di=.008, pou=[([.085, .105, -.018], None), ([.075, .068, .008], 0)]) + sp('Muscle long extenseur de l’hallux', [('p', pe, None, 1), ('t', ti, None, 1)], av_[2:], tb + [(x[1], 0, 1) for x in av_], haut(.23), lambda V: V[:, 2] > .075, do=.02, di=.012, pou=[([.092, .105, -.018], None), ([.085, .068, .012], 0)])
    ecrire('cheville', K, calcul(K,
        [os_('Tibias', 0), os_('Fibulas (péronés)', 0), os_('Fémurs', 0), os_('Rotules', 0)] + [os_(n) for n in pied] + [('Tendon d’Achille', 'c', (m := gauche('Tendon d’Achille', 'muscles').subdivide_loop(1)), ach(m.vertices), .034 * S(m.vertices[:, 1], .070, .100) - .006 * S(m.vertices[:, 1], .12, .22), None, 0, None)] +
        [muscle('Muscle gastrocnémien', 'f', lambda V: V[:, 0] * 0, .029, .006, -1, fin=1.25), muscle('Muscle soléaire', 'f', ach, .030, .004, -1, fin=1.35)] +
        [muscle(n, 'e', fl(-.012, .045), -.016, -.003, 1) for n in ('Muscle tibial antérieur', 'Muscle long extenseur de l’hallux')] + [course('Muscle long extenseur des orteils', 'e', fl(-.012, .045), K['j'])], sps, [-.4, -.2, 0, .25, .5, .75, 1]),
        autres(['Muscle long fibulaire', 'Muscle court fibulaire', 'Muscle tibial postérieur', 'Muscle long fléchisseur des orteils', 'Muscle long fléchisseur de l’hallux', 'Muscles superficiels de la plante', 'Muscles courts extenseurs des orteils'], lambda V: S(s(V), -.03, .02)) + autres(['Muscle poplité'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > .002) & (c[:, 1] < .56)), lambda V: (fl(-.045, .050)(V), 0, 0), lambda V, w: 1 - S(V[:, 1], .46, .54))
if 'epaule' in FAIRE:       # clavicule autour du sternum, omoplate autour du bout de la clavicule, bras autour du centre de la tête de l'humérus
    h = gauche('Humérus', 'os').vertices; t = h[h[:, 1] > 1.365]; t = t[t[:, 0] < np.median(t[:, 0])]; A = np.c_[2 * t, np.ones(len(t))]; H = np.linalg.lstsq(A, (t ** 2).sum(1), rcond=None)[0][:3]; print('tête', H.round(3))
    cl = gauche('Clavicules', 'os').vertices; SC, AC = cl[cl[:, 0] < cl[:, 0].min() + .012].mean(0), cl[cl[:, 0] > cl[:, 0].max() - .012].mean(0); sc = gauche('Scapulas (omoplates)', 'os').vertices; Z = [-np.sin(np.radians(32)), 0, np.cos(np.radians(32))]   # le bras monte dans le plan de l'omoplate, incliné vers l'avant
    J = [dict(c=SC, a=Z, p=-1, t=[[0, 0], [.17, 2], [.5, 11], [1, 25]]), dict(c=AC, a=Z, p=0, t=[[0, 0], [.17, 2], [.5, 13], [1, 35]]), dict(c=H, a=Z, p=1, t=[[0, 0], [.17, 26], [.5, 66], [1, 120]])]     # total 180 : 120 pour le bras, 60 pour l'omoplate
    # omoplate : on cherche les axes de la clavicule et de l'omoplate qui la gardent à la même distance des côtes (elle glisse dessus), pour 60 degrés de bascule au total
    from scipy.optimize import minimize
    cq = gauche('Vraies côtes (1 à 7)', 'os').vertices; cq2 = np.concatenate([cq, gauche('Fausses côtes (8 à 10)', 'os').vertices]); Tq = cKDTree(cq2); so = sc[::6]; d0 = Tq.query(so)[0]; Zu = U(Z); Yu = np.array([0, 1., 0]); Lu = np.cross(Yu, Zu); so_ = [d0 < .035][0]
    def axes(x): return U(Zu + x[1] * Yu + x[2] * Lu), x[0], U(Zu + x[3] * Yu + x[4] * Lu), 60 - x[0]
    def cout(x):
        a1, t1, a2, t2 = axes(x); e = 0
        for f in (.45, 1): v = rot(rot(so, AC, a2, np.radians(t2 * f)), SC, a1, np.radians(t1 * f)); d = Tq.query(v)[0]; e += ((np.minimum(d, .08) - d0)[so_] ** 2).mean() * 1e4
        return e + .02 * (x[1:] ** 2).sum() + .004 * (x[0] - 20) ** 2
    x = min((minimize(cout, [22, r, 0, p, 0], method='Nelder-Mead', options=dict(maxiter=500)) for r in (0, .6) for p in (0, -.6)), key=lambda o: o.fun).x; a1, t1, a2, t2 = axes(x); print('omoplate : clavicule %.0f degrés' % t1, a1.round(2), 'omoplate %.0f degrés' % t2, a2.round(2), 'coût %.2f contre %.2f' % (cout(x), cout(np.array([25., 0, 0, 0, 0]))))
    J[0].update(a=a1, t=[[0, 0], [.17, .06 * t1], [.5, .42 * t1], [1, t1]]); J[1].update(a=a2, t=[[0, 0], [.17, .06 * t2], [.5, .42 * t2], [1, t2]])
    # bras : à chaque pose, l'angle qui l'écarte du corps du nombre de degrés affiché (à 180, il est à la verticale)
    P_ = h[(h[:, 1] > 1.10) & (h[:, 1] < 1.20)].mean(0); T_ = np.linspace(0, 1, 9); Zz = Zu; from scipy.spatial.transform import Rotation as Ro
    dh = U(P_ - H); DR = Ro.from_rotvec(Zu * np.pi); q_ = np.cross(DR.apply(dh), Yu); DR = Ro.from_rotvec(U(q_) * np.arcsin(np.linalg.norm(q_))) * DR
    t12 = lambda f: Ro.from_rotvec(a1 * np.radians(np.interp(f, *zip(*J[0]['t'])))) * Ro.from_rotvec(a2 * np.radians(np.interp(f, *zip(*J[1]['t'])))); v3 = (t12(1).inv() * DR * Ro.from_rotvec(U(P_ - H) * np.radians(EXT))).as_rotvec(); 
    if v3 @ Zu < 0: v3 = v3 * (1 - 2 * np.pi / np.linalg.norm(v3))
    a3 = U(v3); dh = U(P_ - H); elev = lambda f, t: np.degrees(np.arccos(np.clip(-(t12(f) * Ro.from_rotvec(a3 * np.radians(t))).apply(dh)[1], -1, 1))); g_ = np.linspace(0, np.degrees(np.linalg.norm(v3)), 400)
    t3 = [0.] + [float(g_[np.argmin([abs(elev(f, t) - (elev(0, 0) * (1 - f) + 180 * f)) for t in g_])]) for f in T_[1:-1]] + [float(g_[-1])]; J[2].update(a=a3, t=[[round(float(f), 4), round(t, 2)] for f, t in zip(T_, t3)]); print('bras', a3.round(2), np.round(t3), 'écart du corps', [round(float(elev(f, t))) for f, t in zip(T_, t3)])
    To, Ts = cKDTree(np.concatenate([sc, cl[cl[:, 0] > .07]])), cKDTree(np.concatenate([gauche(n, 'os', milieu=1).vertices for n in ('Vertèbres thoraciques (T1 à T12)', 'Vertèbres cervicales (C3 à C7)', 'Os occipital')]))
    def trap(V): a, b = Ts.query(V)[0], To.query(V)[0]; return S(a / (a + b), .12, .88)
    bord = lambda y: np.interp(y, [1.17, 1.28, 1.40], [.165, .165, .125]); fixe = [(n, 'o', gauche(n, 'os', milieu=1) if n[0] == 'V' and n[1] == 'e' or n == 'Sternum' else gauche(n, 'os'), 0, None, None, 0, None) for n in ('Vertèbres thoraciques (T1 à T12)', 'Vertèbres cervicales (C3 à C7)', 'Sternum', 'Vraies côtes (1 à 7)', 'Fausses côtes (8 à 10)', 'Cartilages des côtes')]
    P_ = h[(h[:, 1] > 1.29) & (h[:, 1] < 1.34)].mean(0); vers = lambda R: (lambda V: 1 - S(np.linalg.norm(V - P_, axis=1), .012, R))
    K = dict(M=180, j=J); hu, scp, clv = gauche('Humérus', 'os'), gauche('Scapulas (omoplates)', 'os'), gauche('Clavicules', 'os'); cot = trimesh.util.concatenate([x[2] for x in fixe if 'côtes' in x[0] or x[0] == 'Sternum']); ver = trimesh.util.concatenate([x[2] for x in fixe if x[0][0] == 'V' and x[0][1] == 'e']); HU, SC_, CL, CO_, VE = ('h', hu, 2, 1), ('s', scp, 1, 1), ('c', clv, 0, 1), ('r', cot, None, 1), ('v', ver, None, 1); tous = [(hu, 2, 1), (scp, 1, 1), (cot, None, 1)]
    sps = sp('Muscle supra-épineux', [SC_], [HU], [], lambda V: V[:, 0] < .11, lambda V: V[:, 0] > .165, do=.012, di=.010) + sp('Muscle dentelé antérieur', [CO_], [SC_], [(cot, None, 1)], lambda V: V[:, 2] > -.02, lambda V: V[:, 2] < -.06, do=.012, di=.010)
    sps += sp('Muscle deltoïde', [SC_, CL], [HU], [(hu, 2, 1)], haut(1.375), bas_(1.30), do=.014, di=.012, jeu=.8, joint=1)
    sps += sp('Muscle grand pectoral', [CO_, CL], [HU], [(hu, 2, 1), (cot, None, 1)], lambda V: V[:, 0] < V[:, 0].min() + .045, lambda V: V[:, 0] > .160, do=.03, di=.014, joint=1, lis=1)
    sps += sp('Muscle grand dorsal', [VE], [HU], tous, lambda V: (V[:, 0] < .012) | (V[:, 1] < V[:, 1].min() + .02), lambda V: V[:, 0] > .150, do=.2, di=.012, joint=1, lis=1)
    sps += sp('Muscle trapèze', [VE], [SC_, CL], [(scp, 1, 1), (cot, None, 1)], lambda V: V[:, 0] < .012, lambda V: (V[:, 0] > .055) & (V[:, 1] > 1.335 + .45 * (V[:, 0] - .06)), do=.2, di=.012, joint=1, lis=1, sur=[len(sps) - 1])
    ecrire('epaule', K, calcul(K, fixe + [os_('Clavicules', 1, 0), os_('Scapulas (omoplates)', 1, 1), os_('Humérus', 1, 2)] +
        [muscle('Muscle deltoïde', 'f', lambda V: S(H[1] + .022 - V[:, 1], -.020, .135), .006, .004, 0, i=2), muscle('Muscle supra-épineux', 'f', lambda V: S(V[:, 0], .125, .162), 0, .002, -1, i=2), muscle('Muscle trapèze', 'f', trap, 0, .009, -1, i=1, mode=85), muscle('Muscle dentelé antérieur', 'f', lambda V: 1 - S(cKDTree(sc).query(V)[0], .004, .075), 0, .001, 0, i=1, mode=85),
         muscle('Muscle grand pectoral', 'e', vers(.17), 0, -.002, 1, i=2, mode=85), muscle('Muscle grand dorsal', 'e', vers(.30), 0, .008, -1, i=2, mode=85)], sps, [x / 8 for x in range(9)]),
        [muscle(n, 'n', lambda V: S(V[:, 0], .115, .160), i=2, mode=170, lisse=0) for n in ('Muscle infra-épineux', 'Muscle petit rond', 'Muscle grand rond')] + [muscle('Muscle biceps brachial', 'n', lambda V: 1 + V[:, 0] * 0, i=2, lisse=0), muscle('Muscle triceps brachial', 'n', lambda V: 1 + V[:, 0] * 0, i=2, lisse=0), muscle('Muscle brachial', 'n', lambda V: 1 + V[:, 0] * 0, i=2, lisse=0)] +
        [muscle(n, 'n', trap, i=1, mode=85, lisse=0) for n in ('Muscles rhomboïdes', 'Muscle élévateur de la scapula')] + [muscle('Muscle sterno-cléido-mastoïdien', 'n', lambda V: V[:, 0] * 0, lisse=0)],
        peau(lambda c: (c[:, 0] > -.05) & (c[:, 1] > 1.02) & (c[:, 1] < 1.53)), lambda V: (S(V[:, 0] - bord(V[:, 1]), -.030, .040), 2, 85),
        lambda V, w: S(V[:, 0], -.045, .03) * S(V[:, 1], 1.03, 1.12) * (1 - S(V[:, 1], 1.44, 1.52)) * (1 - 3.6 * w * (1 - w)))
if 'main' in FAIRE:         # 3 articulations par doigt, de l'auriculaire (0) au pouce (4)
    mc = sorted(morceaux('Métacarpiens', 'os'), key=lambda c: c.vertices[:, 0].mean()); ph = morceaux('Phalanges de la main', 'os'); cen = lambda m: m.vertices.mean(0); J, OSP, seg = [], [], []; bouts = lambda m, d, x=.10: (lambda s: m.vertices[s > np.quantile(s, 1 - x)].mean(0))(m.vertices @ d)
    print(len(mc), 'métacarpiens', len(ph), 'phalanges')
    for d in range(5):
        ch = [mc[d]]; reste = [p for p in ph if not any(p is q for q in OSP)]
        for _ in range(2 if d == 4 else 3):
            k_ = min(reste, key=lambda p: cKDTree(p.vertices).query(ch[-1].vertices)[0].min() + (0 if len(ch) < 2 or np.dot(cen(p) - cen(ch[-1]), cen(ch[-1]) - cen(ch[-2])) > 0 else 1)); ch.append(k_); OSP.append(k_); reste = [p for p in reste if p is not k_]
        c_ = [cen(x) for x in ch]; D = [U(b - a) for a, b in zip(c_, c_[1:])]; O = [bouts(a, u) for a, u in zip(ch, D)]; pts = np.array(c_ + O); n = np.linalg.svd(pts - pts.mean(0))[2][2]; n = n * np.sign(np.dot(np.cross(n, D[-1]), [0, .3, 1] if d < 4 else [-1, 0, .6]))
        if d < 4: n = U(n * [1, 1, 0] + [0, 0, 0]) if abs(n[2]) > .5 else n
        b0 = len(J); print('doigt', d, 'axe', n.round(2), [o.round(3).tolist() for o in O])
        if d < 4:
            an = [72 + 4 * (3 - d), 92, 58]; J += [dict(c=o, a=n, p=(b0 + i - 1 if i else -1), t=[[0, 0], [1, x]]) for i, (o, x) in enumerate(zip(O, an))]
        else:
            base = mc[4].vertices[(mc[4].vertices @ D[0]).argsort()[:30]].mean(0); J += [dict(c=base, a=[-.25, -.95, -.05], p=-1, t=[[0, 0], [.35, 6], [1, 46]]), dict(c=O[0], a=n, p=b0, t=[[0, 0], [.45, 0], [1, 38]]), dict(c=O[1], a=n, p=b0 + 1, t=[[0, 0], [.45, 0], [1, 48]])]
        for i, x in enumerate(ch): seg.append((x, d, i, b0))
    # sommets mous : segment osseux le plus proche, puis position par rapport aux articulations de ce doigt
    TT = cKDTree(np.concatenate([x.vertices for x, *_ in seg])); QI = np.concatenate([[i] * len(x.vertices) for i, (x, *_) in enumerate(seg)]); DIR = [None] * len(J)
    for x, d, i, b0 in seg:
        ax = [y for y, e, *_ in seg if e == d]; k0 = i if d == 4 else i - 1
        if k0 >= 0: DIR[b0 + k0] = U(cen(ax[i]) - (cen(ax[i - 1]) if i else J[b0]['c']))
    def doigts(V, R=.007):
        q = QI[TT.query(V)[1]]; w, ii = np.zeros(len(V)), np.zeros(len(V))
        for v, k_ in enumerate(q):
            x, d, i, b0 = seg[k_]; k0 = i if d == 4 else i - 1; der = b0 + 2
            for j in (k0 + 1, k0):                       # articulation au bout, puis celle d'avant
                j_ = b0 + j
                if j < 0 or j_ > der: continue
                s = np.dot(V[v] - J[j_]['c'], DIR[j_]); r_ = R * (1.6 if j == 0 else 1)
                if j == k0 or s > -r_: w[v], ii[v] = S(s, -r_, r_), j_; break
            else: ii[v] = b0
        return w, ii
    av = lambda V: V[:, 1] > .872
    def mou(V): w, i = doigts(V); w[av(V)] = 0; return w, i
    rig = [(('Métacarpiens' if i == 0 else 'Phalanges de la main'), 'o', x, 1. if d == 4 or i else 0., None, None, b0 + (i if d == 4 else max(0, i - 1)), None) for x, d, i, b0 in seg]
    ecrire('main', dict(M=100, j=J), [os_(n, 0) for n in ['Radius', 'Ulna (cubitus)', 'Humérus'] + main[:5]] + rig +
        [course('Muscle fléchisseur superficiel des doigts', 'f', mou, J, 1, 0, [[3 * d, 3 * d + 1] for d in range(4)]), course('Muscle fléchisseur profond des doigts', 'f', mou, J, 1, 0, [[3 * d, 3 * d + 1, 3 * d + 2] for d in range(4)]), course('Muscle long fléchisseur du pouce', 'f', mou, J, 1, 0, [[13, 14]]), muscle('Muscles lombricaux de la main', 'f', mou), course('Muscles extenseurs des doigts', 'e', mou, J, -1, 0, [[3 * d, 3 * d + 1, 3 * d + 2] for d in range(4)]), course('Muscles profonds du pouce et de l’index', 'e', mou, J, -1, 0, [[13, 14]])],
        autres(['Muscles superficiels de la paume', 'Muscles interosseux de la main', 'Muscles profonds de la paume', 'Muscle carré pronateur', 'Muscle brachio-radial', 'Muscle anconé', 'Muscle supinateur'] + AVB[:5] + ['Muscle extenseur ulnaire du carpe'], mou),
        peau(lambda c: (c[:, 0] > .15) & (c[:, 1] < 1.16)), lambda V: (*mou(V), 0), lambda V, w: 1 - S(V[:, 1], 1.08, 1.15))
VAZ = float(sys.argv[sys.argv.index('az') + 1]) if 'az' in sys.argv else 2.75
if 'voir' in sys.argv:
    COL = dict(o=(190, 215, 232), c=(215, 200, 150), f=(40, 150, 255), e=(235, 140, 90), n=(110, 90, 130)); L = []
    VUE = dict(coude=((.2, 1.12, .06), .95, 1.25, (0, .4, .75, 1)), genou=((.09, .52, -.12), 1.1, 1.5, (0, .23, .7, 1)), cheville=((.09, .27, .02), .68, 1.35, (0, 1, .4, -.4)), epaule=((.10, 1.36, 0), .85, VAZ, (0, .33, .6, 1)), main=((.27, .86, .03), .42, .75, (0, .4, .7, 1)))
    for k in FAIRE:
        K, E_ = MOD[k]; c0, h, az, ks = VUE[k]
        for tp in ('ofec', 'ofecn') if len(FAIRE) == 1 else ('ofec',):
            L.append(np.hstack([render([(plie(m.vertices, m.vertex_normals, A.astype(float), I, K, a) + (np.array([[np.interp(a, K['k'], c[0][:, v, x]) for x in range(3)] for v in range(len(m.vertices))]) if c else 0), m.faces, COL[t]) for n, t, m, A, I, c in E_ if t in tp], c0, h, az, 0, (430, 520)) for a in ks]))
    cv2.imwrite('/tmp/mv.png', np.vstack(L))
    if 'gros' in sys.argv:
        K, E_ = MOD[FAIRE[0]]; pz = lambda a: [((plie(m.vertices, m.vertex_normals, A.astype(float), I, K, a) + (np.stack([[np.interp(a, K['k'], c[0][:, v, x]) for x in range(3)] for v in range(len(m.vertices))]) if c else 0)), m.faces, COL[t]) for n, t, m, A, I, c in E_ if t in 'ofec']; c0 = VUE[FAIRE[0]][0]
        cv2.imwrite('/tmp/gros.png', np.vstack([np.hstack([render(pz(a), c0, .62, az, 0, (560, 620)) for a in (.5, .75, 1)]) for az in (2.75, .6)]))
