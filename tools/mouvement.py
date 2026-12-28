#!/usr/bin/env python3
"""Modèles de « Mouvement » -> www/mouv-coude.json et www/mouv-genou.json : os, muscles et peau du bras ou de la jambe gauche de l'atlas.
Chaque sommet porte 4 octets : w (part de la rotation, 0 à 1), g (glissement le long du membre, signé), b (gonflement, signé), libre.
Déformation simplifiée : une seule charnière, pas un calcul de muscles. Option « voir » : /tmp/mv.png"""
import sys, base64
from lib3 import *
import trimesh
DB = {f: load(f) for f in ('muscles', 'os', 'articulations', 'corps')}
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
GM, BM = .045, .010      # 127 = 45 mm de glissement, 10 mm de gonflement
def gauche(n, f, mini=20):
    r = []
    for d in DB[f]:
        if d['n'] != n or d.get('z') == 'f': continue
        for c in trimesh.Trimesh(*dec(d), process=True).split(only_watertight=False):
            if len(c.vertices) > mini and c.vertices[:, 0].mean() > .004: r.append(c)
    assert r, n; return trimesh.util.concatenate(r)
def cercle(P):      # cercle dans le plan (y, z)
    A = np.c_[2 * P[:, 1:], np.ones(len(P))]; y, z, c = np.linalg.lstsq(A, (P[:, 1:] ** 2).sum(1), rcond=None)[0]; return y, z, np.sqrt(c + y * y + z * z)
def rot(P, C, a, t):
    q = P - C; c, s = np.cos(t)[:, None], np.sin(t)[:, None]; return C + q * c + np.cross(a, q) * s + a * (q @ a)[:, None] * (1 - c)
def plie(m, A, C, a, ang, k):
    """même calcul que le shader de app.js"""
    w, g, b = A[:, 0] / 255., (A[:, 1] - 128.) / 127 * GM, (A[:, 2] - 128.) / 127 * BM
    return rot(m.vertices + np.array([0, 1, 0]) * (g * k)[:, None] + m.vertex_normals * (b * k)[:, None], C, a, w * ang)
MOD = {}
def modele(k, C, a, maxi, sens, os_, mus, peau_):
    C, a = np.array(C), np.array(a, float); a /= np.linalg.norm(a); R = []; MU = []
    s_ = lambda V: C[1] - V[:, 1]                       # distance sous l'articulation
    for n, f, w in os_: m = gauche(n, f); R.append((n, 'o' if f == 'os' else 'c', m, np.full(len(m.vertices), w * 255.), None, None))
    for n, t, wf, gl, go, av in mus:
        m = gauche(n, 'muscles').subdivide_loop(1); V = m.vertices; u = (V[:, 1].max() - V[:, 1]) / np.ptp(V[:, 1]); w = wf(s_(V))
        g = gl * S(u, .02, .70) * (1 - S(u, .72, .97)); d = np.clip(m.vertex_normals @ np.array([.35, 0, av]) + .25, 0, 1); b = go * np.sin(np.pi * np.clip(u / .85, 0, 1)) ** 1.6 * d
        R.append((n, t, m, w * 255, g, b)); MU.append((V, b))
    m = peau_(); V = m.vertices; from scipy.spatial import cKDTree
    T = cKDTree(np.concatenate([v for v, _ in MU])); B = np.concatenate([b for _, b in MU]); d, i = T.query(V, k=6); b = B[i].mean(1) * np.exp(-(d.mean(1) / .03) ** 2)
    R.append(('Peau', 'p', m, None, None, b)); MOD[k] = (C, a, maxi, sens, R); return R
def finir(k, wpeau, fondu):
    C, a, maxi, sens, R = MOD[k]; out = []
    for n, t, m, w, g, b in R:
        V = m.vertices; z = np.zeros(len(V)); w = wpeau(C[1] - V[:, 1]) * 255 if w is None else w
        A = np.stack([w, 128 + (z if g is None else g) / GM * 127, 128 + (z if b is None else b) / BM * 127, fondu(V) * 255 if t == 'p' else z], 1).round().clip(0, 255)
        out.append((n, t, m, A))
    J = [dict(n=n, t=t, a=base64.b64encode(A.astype('u1').tobytes()).decode(), **enc(m.vertices, m.faces)) for n, t, m, A in out]
    J[0].update(C=[round(float(x), 5) for x in C], A=[round(float(x), 5) for x in a * sens], M=maxi, G=GM, B=BM)
    f = W + 'mouv-' + k + '.json'; json.dump(J, open(f, 'w'), separators=(',', ':'), ensure_ascii=False); print(k, len(J), 'éléments', sum(len(m.vertices) for _, _, m, _ in out), 'sommets', len(open(f).read()) // 1024, 'Ko'); return out
def peau(test, sub=1):
    m = trimesh.Trimesh(*dec(DB['corps'][0]), process=True); m = max(m.split(only_watertight=False), key=lambda c: len(c.faces)); c = m.triangles_center; m = m.submesh([np.flatnonzero(test(c))], append=True); return max(m.split(only_watertight=False), key=lambda c: len(c.faces))
# --- coude : charnière au centre du bas de l'humérus
h = gauche('Humérus', 'os').vertices; bas = h[h[:, 1] < 1.103]; y, z, r = cercle(bas[bas[:, 1] < 1.098]); print('coude', round(y, 4), round(z, 4), 'rayon', round(r, 4))
main = ['Os scaphoïde', 'Os lunatum', 'Triquetrum et pisiforme', 'Trapèze et trapézoïde', 'Capitatum et hamatum', 'Métacarpiens', 'Phalanges de la main']
fl = lambda a, b, h=1.: (lambda s: h * S(s, a, b))
modele('coude', [.218, y, z], [1, .06, -.10], 140, -1, [('Humérus', 'os', 0), ('Scapulas (omoplates)', 'os', 0), ('Clavicules', 'os', 0), ('Radius', 'os', 1), ('Ulna (cubitus)', 'os', 1)] + [(n, 'os', 1) for n in main],
       [('Muscle biceps brachial', 'f', fl(-.045, .040), .036, .0075, 1), ('Muscle brachial', 'f', fl(-.040, .035), .016, .004, 1), ('Muscle brachio-radial', 'f', fl(-.085, .045), .006, .004, .6),
        ('Muscle triceps brachial', 'e', fl(-.080, -.012), -.018, -.0035, -1), ('Muscle anconé', 'e', fl(-.035, .015), 0, 0, -1)],
       lambda: peau(lambda c: (c[:, 0] > np.interp(c[:, 1], [1.17, 1.28, 1.40], [.165, .165, .125]) ) & (c[:, 1] < 1.47)))
finir('coude', fl(-.055, .055), lambda V: 1 - S(np.interp(V[:, 1], [1.10, 1.17, 1.28, 1.40], [0, .195, .20, .17]) - V[:, 0], 0, .03))
# --- genou : charnière au centre de l'arrière des condyles du fémur
f = gauche('Fémurs', 'os').vertices; c = f[(f[:, 1] < .470) & (f[:, 2] < -.030) | (f[:, 1] < .437)]; y, z, r = cercle(c); print('genou', round(y, 4), round(z, 4), 'rayon', round(r, 4))
pied = ['Talus', 'Calcanéus', 'Naviculaire, cuboïde et cunéiformes', 'Métatarsiens', 'Phalanges du pied']
RO = .84; q = lambda s: RO * S(s, -.105, -.018) + (1 - RO) * S(s, .030, .075)
modele('genou', [.088, y, z], [1, 0, 0], 130, 1, [('Fémurs', 'os', 0), ('Os coxaux (bassin)', 'os', 0), ('Rotules', 'os', RO), ('Tibias', 'os', 1), ('Fibulas (péronés)', 'os', 1)] + [(n, 'os', 1) for n in pied] + [('Ménisque médial', 'articulations', 1), ('Ménisque latéral', 'articulations', 1), ('Tendon d’Achille', 'muscles', 1)],
       [('Muscle droit fémoral', 'e', q, -.034, -.005, 1), ('Muscle vaste latéral', 'e', q, -.028, -.004, 1), ('Muscle vaste médial', 'e', q, -.028, -.004, 1), ('Muscle vaste intermédiaire', 'e', q, -.022, -.002, 1),
        ('Muscle biceps fémoral', 'f', fl(-.075, .045), .036, .006, -1), ('Muscle semi-tendineux', 'f', fl(-.075, .060), .036, .005, -1), ('Muscle semi-membraneux', 'f', fl(-.070, .050), .032, .005, -1),
        ('Muscle gastrocnémien', 'f', fl(-.050, .025), 0, .002, -1), ('Muscle poplité', 'f', fl(-.018, .030), 0, .001, -1)],
       lambda: peau(lambda c: (c[:, 0] > .002) & (c[:, 0] < np.interp(c[:, 1], [.7, .8, 1.0], [.3, .195, .18])) & (c[:, 1] < .99)))
finir('genou', fl(-.080, .080), lambda V: 1 - S(V[:, 1], .80, .96))
if 'voir' in sys.argv:
    COL = dict(o=(190, 215, 232), c=(215, 200, 150), f=(60, 170, 255), e=(235, 140, 90), p=(150, 130, 170)); L = []
    for k, c0, h in (('coude', (.2, 1.12, .06), .95), ('genou', (.09, .52, -.12), 1.1)):
        C, a, maxi, sens, _ = MOD[k]; J = json.load(open(W + 'mouv-' + k + '.json'))
        for ang in (0, .4, .75, 1):
            it = []
            for d in J:
                if d['t'] == 'p': continue
                v, t = dec(d); m = trimesh.Trimesh(v, t, process=False); A = np.frombuffer(base64.b64decode(d['a']), 'u1').reshape(-1, 4).astype(float); it.append((plie(m, A, C, a * sens, np.radians(maxi) * ang, ang), t, COL[d['t']]))
            L.append(render(it, c0, h, 1.25 if k == 'coude' else 1.5, 0, (430, 620)))
    cv2.imwrite('/tmp/mv.png', np.vstack([np.hstack(L[:4]), np.hstack(L[4:])]))
