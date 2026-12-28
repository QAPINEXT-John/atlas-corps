#!/usr/bin/env python3
"""Modèles de « Bouger » -> www/mouv-*.json (muscles principaux, os, peau) et www/mouv-*-plus.json (les autres muscles, chargés à la demande).
Côté gauche de l'atlas, homme ; app.js le déforme pour la femme. Une articulation j a un centre c, un axe a, un parent p et une table t (avancement -> degrés).
Chaque sommet porte 4 octets : w (part de la rotation de son articulation), g (glissement, signé), b (gonflement, signé), et pour la peau l'opacité, sinon le mode ;
et, s'il y a plusieurs articulations, le numéro de la sienne (n2). Modes : 0 tourne de w ; 85 ligne droite entre le corps fixe et l'os ; 170 entre l'os parent et l'os.
Mouvements simplifiés : posés à la main d'après les angles des sources, pas calculés. Option « voir » : /tmp/mv.png"""
import sys, base64
from lib3 import *
import trimesh
from scipy.spatial import cKDTree
DB = {f: load(f) for f in ('muscles', 'os', 'articulations', 'corps')}
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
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
def ecrire(k, K, L, plus, peau_, wp, alpha):
    """L : (nom, type, maillage, w, g, b, i, mode) ; type o os, c cartilage ou tendon, f et e les deux groupes, n autres muscles, p peau"""
    z = lambda m, x, d=0.: np.full(len(m.vertices), d) if x is None else np.broadcast_to(np.asarray(x, float), len(m.vertices))
    ref = [(m.vertices, z(m, b)) for n, t, m, w, g, b, i, mo in L if t in 'fe']; T = cKDTree(np.concatenate([v for v, _ in ref])); B = np.concatenate([b for _, b in ref])
    d, i = T.query(peau_.vertices, k=6); b = B[i].mean(1) * np.exp(-(d.mean(1) / .03) ** 2); w, ii, mo = wp(peau_.vertices); L = L + [('Peau', 'p', peau_, w, None, b, ii, alpha(peau_.vertices, z(peau_, w)))]
    K['j'] = [dict(c=[round(float(x), 5) for x in j['c']], a=[round(float(x), 5) for x in U(j['a'])], p=j['p'], t=j['t']) for j in K['j']]
    def sortie(L, f, tete):
        out = []
        for n, t, m, w, g, b, i, mo in L:
            A = np.stack([z(m, w) * 255, 128 + z(m, g) / GM * 127, 128 + z(m, b) / BM * 127, z(m, mo) * 255 if t == 'p' else z(m, mo)], 1).round().clip(0, 255); I = z(m, i).astype('u1'); o = dict(n=n, t=t, a=base64.b64encode(A.astype('u1').tobytes()).decode(), **enc(m.vertices, m.faces))
            if len(K['j']) > 1: o['n2'] = base64.b64encode(I.tobytes()).decode()
            out.append(o); MOD.setdefault(k, (K, []))[1].append((n, t, m, A, I))
        if tete: out[0]['K'] = {**K, 'G': GM, 'B': BM}
        s = json.dumps(out, separators=(',', ':'), ensure_ascii=False); open(W + f, 'w').write(s); print(f, len(out), 'éléments', sum(len(x[2].vertices) for x in L), 'sommets', len(s) // 1024, 'Ko')
    sortie(L, 'mouv-' + k + '.json', 1)
    if plus: sortie(plus, 'mouv-' + k + '-plus.json', 0)
os_ = lambda n, w=1, i=0, f='os', t='o': (n, t, gauche(n, f), w, None, None, i, None)
def muscle(n, t, wf, gl=0, go=0, av=1, i=0, mode=None, fin=1, lisse=1):
    """gl : glissement du ventre vers le haut, go : gonflement, av : côté libre (+ devant, - derrière)"""
    m = gauche(n, 'muscles'); m = m.subdivide_loop(1) if lisse else m; V = m.vertices; u = (V[:, 1].max() - V[:, 1]) / np.ptp(V[:, 1]) / fin; r = wf(V); w, i = r if isinstance(r, tuple) else (r, i)
    d = np.clip(m.vertex_normals @ np.array([.35, 0, av]) + .25, 0, 1); return (n, t, m, w, gl * S(u, .02, .70) * (1 - S(u, .72, .97)), go * np.sin(np.pi * np.clip(u / .85, 0, 1)) ** 1.6 * d, i, mode)
def autres(noms, wf): return [muscle(n, 'n', wf, lisse=0) for n in noms]
FAIRE = [a for a in sys.argv[1:] if a != 'voir'] or ['coude', 'genou', 'cheville', 'epaule', 'main']
main = ['Os scaphoïde', 'Os lunatum', 'Triquetrum et pisiforme', 'Trapèze et trapézoïde', 'Capitatum et hamatum', 'Métacarpiens', 'Phalanges de la main']; pied = ['Talus', 'Calcanéus', 'Naviculaire, cuboïde et cunéiformes', 'Métatarsiens', 'Phalanges du pied']
AVB = ['Muscle rond pronateur', 'Muscle fléchisseur radial du carpe', 'Muscle long palmaire', 'Muscle fléchisseur ulnaire du carpe', 'Muscles extenseurs radiaux du carpe', 'Muscles extenseurs des doigts', 'Muscle extenseur ulnaire du carpe', 'Muscle fléchisseur superficiel des doigts', 'Muscle fléchisseur profond des doigts', 'Muscle long fléchisseur du pouce', 'Muscle supinateur', 'Muscles profonds du pouce et de l’index']
JB = ['Muscle soléaire', 'Muscle tibial antérieur', 'Muscle long extenseur des orteils', 'Muscle long fibulaire', 'Muscle court fibulaire', 'Muscle tibial postérieur', 'Muscle long fléchisseur des orteils', 'Muscle long fléchisseur de l’hallux', 'Muscle long extenseur de l’hallux']
if 'coude' in FAIRE:        # charnière au centre du bas de l'humérus
    h = gauche('Humérus', 'os').vertices; y, z_, r = cercle(h[h[:, 1] < 1.098]); C = [.218, y, z_]; s = lambda V: C[1] - V[:, 1]; fl = lambda a, b: (lambda V: S(s(V), a, b))
    ecrire('coude', dict(M=140, j=[dict(c=C, a=-U([1, .06, -.10]), p=-1, t=[[0, 0], [1, 140]])]),
        [os_('Humérus', 0), os_('Scapulas (omoplates)', 0), os_('Clavicules', 0), os_('Radius'), os_('Ulna (cubitus)')] + [os_(n) for n in main] +
        [muscle('Muscle biceps brachial', 'f', fl(-.045, .040), .036, .0075), muscle('Muscle brachial', 'f', fl(-.040, .035), .016, .004), muscle('Muscle brachio-radial', 'f', fl(-.085, .045), .006, .004, .6),
         muscle('Muscle triceps brachial', 'e', fl(-.080, -.012), -.018, -.0035, -1), muscle('Muscle anconé', 'e', fl(-.035, .015), 0, 0, -1)],
        autres(AVB, fl(-.035, .030)) + autres(['Muscle deltoïde', 'Muscle coraco-brachial', 'Muscle supra-épineux', 'Muscle infra-épineux', 'Muscle grand rond', 'Muscle petit rond'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > np.interp(c[:, 1], [1.17, 1.28, 1.40], [.165, .165, .125])) & (c[:, 1] < 1.47)), lambda V: (fl(-.055, .055)(V), 0, 0),
        lambda V, w: 1 - S(np.interp(V[:, 1], [1.10, 1.17, 1.28, 1.40], [0, .195, .20, .17]) - V[:, 0], 0, .03))
if 'genou' in FAIRE:        # charnière au centre de l'arrière des condyles, plus un pivot du tibia (v) autour du condyle interne : 6 degrés dès 30 degrés, 15 à fond
    f = gauche('Fémurs', 'os').vertices; c = f[(f[:, 1] < .470) & (f[:, 2] < -.030) | (f[:, 1] < .437)]; y, z_, r = cercle(c); C = [.088, y, z_]; s = lambda V: C[1] - V[:, 1]; fl = lambda a, b: (lambda V: S(s(V), a, b)); RO = .84; q = lambda V: RO * S(s(V), -.105, -.018) + (1 - RO) * S(s(V), .030, .075)
    ecrire('genou', dict(M=130, v=dict(c=[.066, y, z_ + .002], a=[0, -1, 0], t=[[0, 0], [.23, 6], [1, 15]]), j=[dict(c=C, a=[1, 0, 0], p=-1, t=[[0, 0], [1, 130]])]),
        [os_('Fémurs', 0), os_('Os coxaux (bassin)', 0), os_('Rotules', RO), os_('Tibias'), os_('Fibulas (péronés)')] + [os_(n) for n in pied] + [os_(n, 1, 0, 'articulations', 'c') for n in ('Ménisque médial', 'Ménisque latéral')] + [os_('Tendon d’Achille', 1, 0, 'muscles', 'c')] +
        [muscle('Muscle droit fémoral', 'e', q, -.034, -.005), muscle('Muscle vaste latéral', 'e', q, -.028, -.004), muscle('Muscle vaste médial', 'e', q, -.028, -.004), muscle('Muscle vaste intermédiaire', 'e', q, -.022, -.002),
         muscle('Muscle biceps fémoral', 'f', fl(-.075, .045), .036, .006, -1), muscle('Muscle semi-tendineux', 'f', fl(-.075, .060), .036, .005, -1), muscle('Muscle semi-membraneux', 'f', fl(-.070, .050), .032, .005, -1), muscle('Muscle gastrocnémien', 'f', fl(-.050, .025), 0, .002, -1), muscle('Muscle poplité', 'f', fl(-.018, .030), 0, .001, -1)],
        autres(JB, fl(-.02, .02)) + autres(['Muscle sartorius', 'Muscle gracile'], fl(-.075, .060)) + autres(['Tractus ilio-tibial'], fl(-.08, .05)) + autres(['Muscle long adducteur', 'Muscle grand adducteur', 'Muscle court adducteur', 'Muscle pectiné', 'Muscle grand fessier', 'Muscle moyen fessier', 'Muscle tenseur du fascia lata'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > .002) & (c[:, 0] < np.interp(c[:, 1], [.7, .8, 1.0], [.3, .195, .18])) & (c[:, 1] < .99)), lambda V: (fl(-.080, .080)(V), 0, 0), lambda V, w: 1 - S(V[:, 1], .80, .96))
if 'cheville' in FAIRE:     # charnière d'une malléole à l'autre ; + pointe du pied, - pied relevé
    C = [.092, .066, -.040]; s = lambda V: C[1] - V[:, 1]
    # devant, le pied commence plus haut que derrière : on mesure le long d'un plan penché
    p = lambda V: s(V) + .55 * (V[:, 2] - C[2]); fl = lambda a, b: (lambda V: S(p(V), a, b)); ach = lambda V: S(s(V), -.022, .012)
    ecrire('cheville', dict(M=50, j=[dict(c=C, a=U([.95, -.20, -.12]), p=-1, t=[[-.4, -20], [0, 0], [1, 50]])]),
        [os_('Tibias', 0), os_('Fibulas (péronés)', 0), os_('Fémurs', 0), os_('Rotules', 0)] + [os_(n) for n in pied] + [('Tendon d’Achille', 'c', (m := gauche('Tendon d’Achille', 'muscles').subdivide_loop(1)), ach(m.vertices), .034 * S(m.vertices[:, 1], .070, .100) - .006 * S(m.vertices[:, 1], .12, .22), None, 0, None)] +
        [muscle('Muscle gastrocnémien', 'f', lambda V: V[:, 0] * 0, .029, .006, -1, fin=1.25), muscle('Muscle soléaire', 'f', ach, .030, .004, -1, fin=1.35)] +
        [muscle(n, 'e', fl(-.012, .045), -.016, -.003, 1) for n in ('Muscle tibial antérieur', 'Muscle long extenseur des orteils', 'Muscle long extenseur de l’hallux')],
        autres(['Muscle long fibulaire', 'Muscle court fibulaire', 'Muscle tibial postérieur', 'Muscle long fléchisseur des orteils', 'Muscle long fléchisseur de l’hallux', 'Muscles superficiels de la plante', 'Muscles courts extenseurs des orteils'], lambda V: S(s(V), -.03, .02)) + autres(['Muscle poplité'], lambda V: V[:, 0] * 0),
        peau(lambda c: (c[:, 0] > .002) & (c[:, 1] < .56)), lambda V: (fl(-.045, .050)(V), 0, 0), lambda V, w: 1 - S(V[:, 1], .46, .54))
if 'epaule' in FAIRE:       # clavicule autour du sternum, omoplate autour du bout de la clavicule, bras autour du centre de la tête de l'humérus
    h = gauche('Humérus', 'os').vertices; t = h[h[:, 1] > 1.365]; t = t[t[:, 0] < np.median(t[:, 0])]; A = np.c_[2 * t, np.ones(len(t))]; H = np.linalg.lstsq(A, (t ** 2).sum(1), rcond=None)[0][:3]; print('tête', H.round(3))
    cl = gauche('Clavicules', 'os').vertices; SC, AC = cl[cl[:, 0] < cl[:, 0].min() + .012].mean(0), cl[cl[:, 0] > cl[:, 0].max() - .012].mean(0); sc = gauche('Scapulas (omoplates)', 'os').vertices; Z = [-np.sin(np.radians(32)), 0, np.cos(np.radians(32))]   # le bras monte dans le plan de l'omoplate, incliné vers l'avant
    J = [dict(c=SC, a=Z, p=-1, t=[[0, 0], [.2, 2], [.6, 13], [1, 21]]), dict(c=AC, a=Z, p=0, t=[[0, 0], [.2, 2], [.6, 13], [1, 29]]), dict(c=H, a=Z, p=1, t=[[0, 0], [.2, 26], [.6, 64], [1, 100]])]     # total 150 : 100 pour le bras, 50 pour l'omoplate
    To, Ts = cKDTree(np.concatenate([sc, cl[cl[:, 0] > .07]])), cKDTree(np.concatenate([gauche(n, 'os', milieu=1).vertices for n in ('Vertèbres thoraciques (T1 à T12)', 'Vertèbres cervicales (C3 à C7)', 'Os occipital')]))
    def trap(V): a, b = Ts.query(V)[0], To.query(V)[0]; return S(a / (a + b), .12, .88)
    bord = lambda y: np.interp(y, [1.17, 1.28, 1.40], [.165, .165, .125]); fixe = [(n, 'o', gauche(n, 'os', milieu=1) if n[0] == 'V' and n[1] == 'e' or n == 'Sternum' else gauche(n, 'os'), 0, None, None, 0, None) for n in ('Vertèbres thoraciques (T1 à T12)', 'Vertèbres cervicales (C3 à C7)', 'Sternum', 'Vraies côtes (1 à 7)', 'Fausses côtes (8 à 10)', 'Cartilages des côtes')]
    for x in fixe:                                      # les côtes reculent de quelques mm dans le dos : sans ça elles percent le trapèze étiré
        V = x[2].vertices.copy(); V[:, 2] += .010 * S(-V[:, 2], .02, .07) * ('Vert' not in x[0]); x[2].vertices = V
    P_ = h[(h[:, 1] > 1.29) & (h[:, 1] < 1.34)].mean(0); vers = lambda R: (lambda V: 1 - S(np.linalg.norm(V - P_, axis=1), .012, R))
    ecrire('epaule', dict(M=150, j=J), fixe + [os_('Clavicules', 1, 0), os_('Scapulas (omoplates)', 1, 1), os_('Humérus', 1, 2)] +
        [muscle('Muscle deltoïde', 'f', lambda V: S(H[1] + .022 - V[:, 1], -.020, .135), .006, .004, 0, i=2), muscle('Muscle supra-épineux', 'f', lambda V: S(V[:, 0], .125, .162), 0, .002, -1, i=2), muscle('Muscle trapèze', 'f', trap, 0, .009, -1, i=1, mode=85), muscle('Muscle dentelé antérieur', 'f', lambda V: 1 - S(cKDTree(sc).query(V)[0], .004, .075), 0, .001, 0, i=1, mode=85),
         muscle('Muscle grand pectoral', 'e', vers(.17), 0, -.002, 1, i=2, mode=85), muscle('Muscle grand dorsal', 'e', vers(.30), 0, .008, -1, i=2, mode=85)],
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
        [muscle('Muscle fléchisseur superficiel des doigts', 'f', mou, .014, .003, 1, fin=.62), muscle('Muscle fléchisseur profond des doigts', 'f', mou, .014, .003, 1, fin=.62), muscle('Muscle long fléchisseur du pouce', 'f', mou, .009, .002, 1, fin=.6), muscle('Muscles lombricaux de la main', 'f', mou), muscle('Muscles extenseurs des doigts', 'e', mou, -.012, -.002, -1, fin=.62), muscle('Muscles profonds du pouce et de l’index', 'e', mou, -.006, -.001, -1, fin=.6)],
        autres(['Muscles superficiels de la paume', 'Muscles interosseux de la main', 'Muscles profonds de la paume', 'Muscle carré pronateur', 'Muscle brachio-radial', 'Muscle anconé', 'Muscle supinateur'] + AVB[:5] + ['Muscle extenseur ulnaire du carpe'], mou),
        peau(lambda c: (c[:, 0] > .15) & (c[:, 1] < 1.16)), lambda V: (*mou(V), 0), lambda V, w: 1 - S(V[:, 1], 1.08, 1.15))
if 'voir' in sys.argv:
    COL = dict(o=(190, 215, 232), c=(215, 200, 150), f=(40, 150, 255), e=(235, 140, 90), n=(110, 90, 130)); L = []
    VUE = dict(coude=((.2, 1.12, .06), .95, 1.25, (0, .4, .75, 1)), genou=((.09, .52, -.12), 1.1, 1.5, (0, .23, .7, 1)), cheville=((.09, .27, .02), .68, 1.35, (0, 1, .4, -.4)), epaule=((.10, 1.36, 0), .85, 2.75, (0, .25, .6, 1)), main=((.27, .86, .03), .42, .75, (0, .4, .7, 1)))
    for k in FAIRE:
        K, E_ = MOD[k]; c0, h, az, ks = VUE[k]
        for tp in ('ofec', 'ofecn') if len(FAIRE) == 1 else ('ofec',):
            L.append(np.hstack([render([(plie(m.vertices, m.vertex_normals, A.astype(float), I, K, a), m.faces, COL[t]) for n, t, m, A, I in E_ if t in tp], c0, h, az, 0, (430, 520)) for a in ks]))
    cv2.imwrite('/tmp/mv.png', np.vstack(L))
