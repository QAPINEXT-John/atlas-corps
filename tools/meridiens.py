#!/usr/bin/env python3
"""Méridiens (tradition chinoise) -> ajoutés dans www/trajets.json (à relancer après trajets.py) et www/vues.json. Points posés sur la peau de l'atlas d'après les descriptions de l'OMS
(distances en « cun », proportions du corps). Côté gauche de la personne (x>0). Tracé approximatif : à faire vérifier par un acupuncteur."""
from trajets import *
import trimesh, os
NB = lambda f, i=0: trimesh.Trimesh(*dec(load(f)[i]), process=True)
def garde(m): return max(m.split(only_watertight=False), key=lambda c: len(c.faces))
PEAU = {'h': garde(NB('corps')), 'f': garde(NB('femme-corps'))}
sd = lambda a: np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])      # 0 devant, 90 côté, 180 dos
def tir(p, d, S=PEAU['h']):
    """du dehors vers le point intérieur p : première peau rencontrée"""
    p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d); h, _, _ = S.ray.intersects_location([p], [d], multiple_hits=True)
    if not len(h): return trimesh.proximity.closest_point(S, [p])[0][0]   # déjà dehors : la peau la plus proche
    return h[np.linalg.norm(h - p, axis=1).argmin()]
def os_(n, test): v, t = get(n, 'os'); c = [x for x in trimesh.Trimesh(v, t, process=True).split(only_watertight=False) if x.vertices[:, 0].mean() > 0]; return min(c, key=lambda x: test(x.vertices.mean(0))).vertices
FR, DO = sd(0), sd(180); C = {}
def P(k, p, d=FR): C[k] = tir(p, d)
# --- Poumon : avant-bras = 12 cun du poignet au coude, bras = 9 cun du pli de l'aisselle au coude
def bras(y): return np.array([np.interp(y, [.86, 1.10, 1.40], [.268, .235, .165]), y, np.interp(y, [.86, 1.10, 1.40], [.012, -.022, -.03])])
P('P2', [.146, 1.385, .0]); P('P1', [.150, 1.360, .0]); P('P3', bras(1.233), sd(38)); P('P4', bras(1.211), sd(36)); P('P5', bras(1.100), sd(22)); P('P6', bras(.998), sd(32)); P('P7', bras(.888), sd(62)); P('P8', bras(.876), sd(30)); P('P9', bras(.857), sd(28))
m1 = os_('Métacarpiens', lambda c: -c[0]); ph = os_('Phalanges de la main', lambda c: -c[0] + 0 * c[1])
P('P10', m1.mean(0), [.35, .1, .9]); P('P11', ph[ph[:, 1] < np.quantile(ph[:, 1], .5)].mean(0), [.95, 0, -.3])
# --- Estomac
for k, x, y in (('E1', .031, 1.581), ('E2', .031, 1.571), ('E3', .031, 1.549), ('E4', .031, 1.525), ('E13', .108, 1.396), ('E14', .117, 1.380), ('E15', .117, 1.360), ('E16', .117, 1.336), ('E17', .117, 1.277), ('E18', .112, 1.256), ('E19', .058, 1.187), ('E21', .058, 1.135), ('E25', .058, 1.029), ('E27', .058, .962), ('E30', .058, .866), ('E31', .104, .850), ('E32', .112, .597), ('E34', .106, .511)): P(k, [x, y, 0])
P('E5', [.0, 1.522, .02], [.75, -.12, .62]); P('E6', [.0, 1.528, .0], [.93, 0, .32]); P('E7', [.0, 1.568, .0], [.95, 0, .28]); P('E8', [.0, 1.600, .0], [.62, .62, .52])
P('E9', [.0, 1.473, -.01], sd(36)); P('E12', [.080, 1.400, .0], [.05, .85, .5]); P('E35', [.086, .419, -.02], sd(28)); P('E36', [.083, .347, -.03], sd(34)); P('E37', [.083, .276, -.03], sd(34)); P('E40', [.086, .250, -.03], sd(56)); P('E41', [.079, .088, -.035], [.05, .45, .9])
mt = lambda q: os_('Métatarsiens', lambda c: abs(c[0] - q)); M = sorted([x.vertices for x in trimesh.Trimesh(*get('Métatarsiens', 'os'), process=True).split(only_watertight=False) if x.vertices[:, 0].mean() > 0 and len(x.vertices) > 20], key=lambda v: v[v[:, 2].argmax()][0])
T = sorted([x.vertices for x in trimesh.Trimesh(*get('Phalanges du pied', 'os'), process=True).split(only_watertight=False) if x.vertices[:, 0].mean() > 0 and len(x.vertices) > 6], key=lambda v: v[:, 0].mean())
UP = [0, 1, 0]; tete_ = [m[m[:, 2] > np.quantile(m[:, 2], .85)].mean(0) for m in M]; base = [m[m[:, 2] < np.quantile(m[:, 2], .15)].mean(0) for m in M]
P('E42', (base[1] + base[2]) / 2 + [0, 0, -.004], UP); P('E43', (tete_[1] + tete_[2]) / 2 + [0, 0, -.012], UP); P('E44', (tete_[1] + tete_[2]) / 2 + [0, -.004, .012], UP)
bout = lambda i: max((t for t in T if abs(t[:, 0].mean() - (tete_[i][0] + (.004 if i == 1 else .004))) < .011), key=lambda v: v[:, 2].max())
b2, b5 = bout(1), bout(4); P('E45', b2.mean(0), [.55, .8, .1])
# --- Vessie : 3 cun entre le milieu du dos et le bord de l'omoplate (0,075 m)
P('V1', [.0155, 1.597, .0]); P('V2', [.017, 1.612, .0])
for k, x, a in (('V3', .014, 38), ('V4', .034, 40), ('V6', .034, 66), ('V7', .034, 88), ('V8', .034, 112), ('V9', .031, 168)): P(k, [x, 1.612, -.012], [0, np.sin(np.radians(a)), np.cos(np.radians(a))])
for k, x, y in (('V10', .030, 1.530), ('V11', .0375, 1.425), ('V13', .0375, 1.376), ('V15', .0375, 1.320), ('V18', .0375, 1.198), ('V20', .0375, 1.140), ('V23', .0375, 1.050), ('V25', .0375, .998), ('V28', .036, .955), ('V30', .036, .905), ('V36', .080, .805), ('V37', .080, .640), ('V40', .080, .435), ('V42', .075, 1.376), ('V43', .075, 1.355), ('V47', .075, 1.198), ('V52', .075, 1.050), ('V54', .075, .905), ('V55', .080, .387), ('V57', .080, .245)): P(k, [x, y, -.04 if y > .5 else -.03], DO)
P('V58', [.085, .229, -.035], sd(143)); P('V60', [.085, .062, -.062], sd(112)); P('V62', [.09, .045, -.045], sd(90)); P('V64', M[4][M[4][:, 0].argmax()] + [-.01, 0, 0], [1, -.1, 0]); P('V67', b5.mean(0), [.75, .6, .1])
# --- Gros intestin : bord de l'index, côté pouce du bras, épaule, cou, nez
P('GI1', [.317, .712, .079], [.9, 0, -.3]); P('GI3', [.296, .779, .028], [.85, 0, -.35]); P('GI4', [.300, .806, .03], [.3, 0, -1]); P('GI5', [.283, .856, .012], [.75, 0, -.5]); P('GI7', bras(.958), sd(108)); P('GI10', bras(1.060), sd(88)); P('GI11', bras(1.108), sd(76))
P('GI14', bras(1.260), sd(90)); P('GI15', [.165, 1.393, -.025], [.75, .35, .5]); P('GI16', [.140, 1.395, -.030], UP); P('GI17', [0, 1.462, -.015], sd(78)); P('GI18', [0, 1.497, -.012], sd(64)); P('GI19', [.009, 1.5415, 0]); P('GI20', [.0225, 1.553, 0])
# --- Rate : bord interne du pied et de la jambe (1 cun = 0,0225 m sous le genou), ventre, côté du thorax
P('Rt1', [.081, .014, .121], [-.75, .6, .1]); P('Rt3', [.068, .022, .070], [-1, 0, 0]); P('Rt4', [.070, .035, .034], [-1, -.1, 0]); P('Rt5', [.072, .060, -.016], [-1, 0, .35]); P('Rt6', [.079, .142, -.038], sd(-95)); P('Rt8', [.080, .290, -.035], sd(-88)); P('Rt9', [.082, .385, -.030], sd(-82))
P('Rt10', [.088, .510, -.010], sd(-40)); P('Rt11', [.088, .641, -.010], sd(-52)); P('Rt12', [.102, .866, 0]); P('Rt13', [.116, .888, 0]); P('Rt14', [.116, .986, 0]); P('Rt15', [.116, 1.029, 0]); P('Rt16', [.116, 1.108, 0])
for k, y in (('Rt17', 1.268), ('Rt18', 1.308), ('Rt19', 1.341), ('Rt20', 1.368)): P(k, [.108, y, 0], sd(24))
# --- Coeur et Intestin grêle : bord du petit doigt
P('C3', [.222, 1.104, -.040], sd(-62)); P('C5', bras(.877), sd(-46)); P('C7', [.247, .858, .012]); P('C8', [.250, .790, .028]); P('C9', [.230, .728, .076], [.85, 0, -.45])
P('IG1', [.230, .728, .076], [-.85, 0, -.45]); P('IG3', [.242, .787, .034], [-1, 0, -.15]); P('IG5', [.252, .856, .008], sd(-112)); P('IG7', bras(.958), sd(-125)); P('IG8', [.202, 1.110, -.035], sd(-160)); P('IG9', [.145, 1.315, -.050], DO); P('IG10', [.148, 1.372, -.050], DO); P('IG11', [.110, 1.345, -.060], DO)
P('IG12', [.105, 1.385, -.050], [0, .75, -.65]); P('IG13', [.075, 1.388, -.050], [0, .4, -.9]); P('IG14', [.075, 1.412, -.040], [0, .5, -.85]); P('IG15', [.050, 1.430, -.040], [0, .4, -.9]); P('IG16', [0, 1.495, -.015], sd(92)); P('IG17', [0, 1.522, 0], sd(84)); P('IG18', [.046, 1.556, .030]); P('IG19', [0, 1.572, .003], [1, 0, .08])
# --- Rein : plante, cheville interne, mollet, puis de chaque côté de la ligne du milieu
P('R1', [.095, .020, .058], [0, -1, 0]); P('R2', [.066, .043, -.002], [-1, -.15, 0]); P('R6', [.074, .054, -.035], [-1, 0, 0]); P('R3', [.078, .078, -.066], [-1, 0, 0]); P('R7', [.080, .126, -.066], sd(-100)); P('R9', [.080, .197, -.050], sd(-115)); P('R10', [.080, .437, -.030], sd(-125)); P('R-a', [.086, .640, -.020], sd(-108)); P('R-b', [.034, .800, 0])
for k, x, y in (('R11', .0146, .862), ('R14', .0146, .962), ('R16', .0146, 1.029), ('R19', .0146, 1.135), ('R21', .0146, 1.187), ('R22', .058, 1.238), ('R24', .058, 1.304), ('R27', .058, 1.388)): P(k, [x, y, 0])
# --- Maître du coeur et Triple réchauffeur : milieu du bras, devant et derrière
P('MC1', [.122, 1.285, 0], sd(14)); P('ax', [.150, 1.335, 0]); P('MC2', bras(1.255), sd(-4)); P('MC3', [.224, 1.100, -.040]); P('MC4', bras(.958), sd(-2)); P('MC6', bras(.897), sd(-3)); P('MC7', bras(.857), sd(-5)); P('MC8', [.279, .785, .030]); P('MC9', [.286, .706, .088], [0, -1, .2])
P('TR1', [.258, .714, .088], [-.8, 0, -.55]); P('TR3', [.250, .790, .025], DO); P('TR4', bras(.857), sd(-172)); P('TR5', bras(.897), DO); P('TR8', bras(.938), sd(-178)); P('TR10', [.215, 1.135, -.035], DO); P('TR12', bras(1.230), sd(172)); P('TR13', bras(1.325), sd(152)); P('TR14', [.163, 1.390, -.045], [.55, .3, -.78]); P('TR15', [.085, 1.402, -.040], [0, .8, -.55])
P('TR16', [0, 1.522, -.020], sd(108)); P('TR17', [0, 1.549, -.020], sd(96)); P('TR19', [0, 1.590, -.046], sd(95)); P('TR20', [0, 1.622, -.016], [1, .12, 0]); P('TR21', [0, 1.584, .006], [1, 0, .1]); P('TR22', [0, 1.600, .020], [1, 0, .2]); P('TR23', [.020, 1.611, .030], [.75, 0, .66])
# --- Vésicule biliaire : deux allers-retours sur la tête, flanc, côté de la jambe
P('VB1', [.020, 1.594, .025], [.8, 0, .6]); P('VB2', [0, 1.560, .006], [1, 0, .1]); P('VB4', [0, 1.622, .022], [.9, .22, .36]); P('VB7', [0, 1.612, .010], [1, .05, .1]); P('VB8', [0, 1.612, -.014], [.86, .5, 0]); P('VB10', [0, 1.600, -.050], sd(112)); P('VB12', [0, 1.553, -.034], sd(112))
P('VB13', [.030, 1.612, -.012], [.25, .62, .75]); P('VB14', [.031, 1.632, 0]); P('VB15', [.031, 1.612, -.012], [0, .66, .75]); P('VB17', [.031, 1.612, -.012], UP); P('VB18', [.031, 1.612, -.020], [0, .75, -.66]); P('VB19', [.031, 1.590, -.030], DO); P('VB20', [0, 1.550, -.030], sd(143)); P('VB21', [.092, 1.395, -.030], UP)
P('VB24', [.100, 1.167, 0], sd(10)); P('VB25', [.060, 1.062, -.020], sd(112)); P('VB26', [.050, 1.029, 0], sd(86)); P('VB28', [.100, .945, 0], sd(40)); P('VB29', [.090, .888, 0], sd(76)); P('VB30', [.100, .857, -.040], sd(150)); P('VB31', [.100, .590, -.015], sd(90)); P('VB33', [.092, .503, -.020], sd(92)); P('VB34', [.095, .388, -.035], sd(70))
P('VB37', [.090, .170, -.045], sd(78)); P('VB39', [.090, .125, -.045], sd(94)); P('VB40', [.085, .055, -.020], [.9, .3, .35]); P('VB41', [.112, .030, .020], [.25, 1, 0]); P('VB43', [.121, .015, .070], UP); P('VB44', [.133, .012, .109], [.6, .8, 0])
# --- Foie
P('F1', [.081, .014, .121], [.55, .83, 0]); P('F2', [.0855, .015, .092], UP); P('F3', [.0805, .040, .040], UP); P('F4', [.070, .078, -.025], [-.5, .2, .85]); P('F5', [.078, .190, -.035], sd(-58)); P('F6', [.079, .242, -.035], sd(-70)); P('F7', [.082, .385, -.035], sd(-108)); P('F8', [.082, .445, -.020], sd(-98)); P('F9', [.088, .530, -.015], sd(-86)); P('F10', [.082, .800, 0], sd(-38)); P('F12', [.073, .850, 0]); P('F13', [.070, 1.062, 0], sd(70)); P('F14', [.098, 1.209, 0], sd(10))
# --- les deux lignes du milieu
for k, y in (('VG3', .997), ('VG4', 1.050), ('VG6', 1.140), ('VG9', 1.253), ('VG12', 1.376), ('VG14', 1.436), ('VG15', 1.535), ('VG16', 1.560)): P(k, [0, y, -.030], DO)
for k, a in (('VG18', 150), ('VG20', 92), ('VG22', 62), ('VG24', 42)): P(k, [0, 1.612, -.012], [0, np.sin(np.radians(a)), np.cos(np.radians(a))])
P('VG-a', [0, 1.600, .030]); P('VG25', [0, 1.557, .060]); P('VG26', [0, 1.5425, .030])
for k, y in (('VC2', .862), ('VC4', .930), ('VC6', .980), ('VC8', 1.029), ('VC12', 1.135), ('VC15', 1.210), ('VC17', 1.277), ('VC20', 1.368), ('VC22', 1.408), ('VC23', 1.487), ('VC24', 1.511)): P(k, [0, y, 0])
# --- là où le modèle n'a pas de peau : le bras collé au torse au-dessus de 1,17 m, le pli des fesses et l'entrejambe. Points posés d'après les côtes, le coccyx et le pubis, sans projection sur la peau.
INT = dict(C1=[.158, 1.305, -.015], C2=[.180, 1.167, -.030], Rt21=[.156, 1.182, -.010], VB22=[.158, 1.243, -.005], VG1=[0, .822, -.092], VG2=[0, .868, -.102])
C.update({k: np.array(v) for k, v in INT.items()}); C['VC1'] = np.array([0, .784, -.015]); LIBRE = set(INT) | {'VC1'}
def torse():
    """enveloppe du torse sans les bras : côtes et muscles du flanc, plus 7 mm de peau"""
    V = np.concatenate([get(n, f)[0] for n, f in (('Muscle dentelé antérieur', 'muscles'), ('Muscle oblique externe', 'muscles'), ('Vraies côtes (1 à 7)', 'os'), ('Fausses côtes (8 à 10)', 'os'))] + [(lambda v: v[abs(v[:, 0]) < .13])(get('Muscle grand pectoral', 'muscles')[0])])
    m = trimesh.convex.convex_hull(V[(V[:, 1] > 1.08) & (V[:, 1] < 1.40)]).subdivide_to_size(.02); m.vertices += m.vertex_normals * .007; return m
TOR = {'h': torse()}; TOR['f'] = trimesh.Trimesh(bend(TOR['h'].vertices), TOR['h'].faces, process=False)
def libre(a, b, k, s, torse_):
    L = a + (b - a) * np.linspace(0, 1, k + 1)[:, None]
    if torse_:
        for _ in range(16): Q = trimesh.proximity.closest_point(TOR[s], L)[0]; Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; Q[0], Q[-1] = a, b; L = Q
    return L
def peau(A, S, n=3, N=None):
    """ligne qui passe par les points A en restant sur la peau"""
    out = [A[0][None]]; ix = [0]; li = set()
    for x, (a, b) in enumerate(zip(A[:-1], A[1:])):
        k = max(3, int(np.linalg.norm(b - a) / .004)); u = LIBRE & set(N[x:x + 2]) if N else 0
        if u: L = libre(a, b, k, 'h' if S is PEAU['h'] else 'f', u & {'Rt21', 'VB22'}); out.append(L[1:]); li.update(range(ix[-1] + (N[x] not in LIBRE), ix[-1] + k + (N[x + 1] in LIBRE))); ix.append(ix[-1] + k); continue
        L = a + (b - a) * np.linspace(0, 1, k + 1)[:, None]
        for j in range(24): Q = trimesh.proximity.closest_point(S, L)[0]; Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; Q[0], Q[-1] = a, b; L = Q
        L[1:-1] = trimesh.proximity.closest_point(S, L[1:-1])[0]; out.append(L[1:]); ix.append(ix[-1] + k)
    L = np.concatenate(out); q, _, f = trimesh.proximity.closest_point(S, L); d = S.face_normals[f] * .0018; d[sorted(li)] = 0; return L + d, ix
SYS = [('Muscle', 'muscles', .03), ('Nerf', 'nerfs', .03), ('Artère', 'arteres', .025), ('Veine', 'veines', .025), ('Os', 'os', .03)]
def dessous(p, n=4):
    R = {}
    for s, f, r in SYS:
        if f not in DB: DB[f] = load(f)
        L = []
        for d in DB[f]:
            if d.get('z') == 'f': continue
            v, t = dec(d); lo, hi = v.min(0), v.max(0)
            if ((p < lo - r) | (p > hi + r)).any(): continue
            k = np.linalg.norm(v[t].mean(1) - p, axis=1).min() if len(t) else 9
            k = min(k, np.linalg.norm(v - p, axis=1).min())
            if k < r: L.append((round(k * 1000), d['n']))
        R[s] = sorted(L)[:n]
    return R
CO = dict(P='#8fd6ff', E='#ffbe3d', V='#a79bff')
def M(k, n, d, t, o, h, a, **q): return dict(p=k, n=n, d=d, t=t, o=o.split('|'), h=h, a=a, e=9, m=0, **q)
# lignes : points de passage dans l'ordre ; chaque liste après la première est une nouvelle branche (saut)
LI = dict(P=['P1 P2 P3 P4 P5 P6 P7 P8 P9 P10 P11'], E=['E1 E2 E3 E4 E5 E6 E7 E8', 'E5 E9 E12 E13 E14 E15 E16 E17 E18 E19 E21 E25 E27 E30 E31 E32 E34 E35 E36 E37 E40 E41 E42 E43 E44 E45'],
          V=['V1 V2 V3 V4 V6 V7 V8 V9 V10 V11 V13 V15 V18 V20 V23 V25 V28 V30 V36 V37 V40', 'V10 V42 V43 V47 V52 V54 V40 V55 V57 V58 V60 V62 V64 V67'])
LI.update({k: [v] for k, v in dict(GI='GI1 GI3 GI4 GI5 GI7 GI10 GI11 GI14 GI15 GI16 GI17 GI18 GI19 GI20', RT='Rt1 Rt3 Rt4 Rt5 Rt6 Rt8 Rt9 Rt10 Rt11 Rt12 Rt13 Rt14 Rt15 Rt16 Rt17 Rt18 Rt19 Rt20 Rt21', C='C1 C2 C3 C5 C7 C8 C9',
    IG='IG1 IG3 IG5 IG7 IG8 IG9 IG10 IG11 IG12 IG13 IG14 IG15 IG16 IG17 IG18 IG19', R='R1 R2 R6 R3 R7 R9 R10 R-a R-b R11 R14 R16 R19 R21 R22 R24 R27', MC='MC1 ax MC2 MC3 MC4 MC6 MC7 MC8 MC9', TR='TR1 TR3 TR4 TR5 TR8 TR10 TR12 TR13 TR14 TR15 TR16 TR17 TR19 TR20 TR21 TR22 TR23',
    VB='VB1 VB2 VB4 VB7 VB8 VB10 VB12 VB13 VB14 VB15 VB17 VB18 VB19 VB20 VB21 E12 ax VB22 VB24 VB25 VB26 VB28 VB29 VB30 VB31 VB33 VB34 VB37 VB39 VB40 VB41 VB43 VB44', F='F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F12 F13 F14',
    VG='VG1 VG2 VG3 VG4 VG6 VG9 VG12 VG14 VG15 VG16 VG18 VG20 VG22 VG24 VG-a VG25 VG26', VC='VC1 VC2 VC4 VC6 VC8 VC12 VC15 VC17 VC20 VC22 VC23 VC24').items()})
CO.update(GI='#e6e2ff', RT='#ffe45c', C='#ff5a52', IG='#ff9a86', R='#4f86ff', MC='#ff6fb0', TR='#ffa1d8', VB='#8fdc6a', F='#3fb98a', VG='#ff7a2e', VC='#4fd8cf')
MIL = ('VG', 'VC')   # lignes du milieu : pas de deuxième côté
OMS = ['Emplacement des points', 'OMS, 2008', 'https://medbox.org/dl/627a4de115110145a1723f64']; LIEU = ['Description des points utilisée ici', 'Atlas of Acupuncture Points', 'https://chiro.org/acupuncture/ABSTRACTS/Acupuncture_Points.pdf']
USA = ['Usages traditionnels', 'Meridians, présentation', 'https://www.slideshare.net/slideshow/meridians-50178225/50178225']; NOMS = ['Sens des noms', 'Liste des points d’acupuncture', 'https://wiki.riteme.site/wiki/Shenmen']
RIEN = ['Pas de structure du corps retrouvée', 'PMC3687598', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3687598']; FASC = ['Une piste étudiée : les fascias', 'PMC3092510', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3092510']
TXM = [dict(k='me-poumon', me=1, n='Méridien du Poumon', s='De la poitrine au pouce', r='11 points, dont 6 expliqués', l='P', src=[OMS, LIEU, USA, NOMS, RIEN, FASC], e=[
 M('P1', 'P1, Zhongfu', 'Sous la clavicule, près de l’épaule', 'Son nom veut dire « assemblée du milieu ». La tradition le relie à la toux, à l’asthme et au haut du dos.', 'Muscle grand pectoral|Muscle petit pectoral|Nerf pectoral latéral', .5, .25),
 M('P5', 'P5, Chize', 'Dans le pli du coude, côté pouce', '« Marais du coude ». Il est au bord du tendon du biceps. La tradition le relie à la toux et à la gorge.', 'Muscle biceps brachial|Muscle brachio-radial|Nerf radial|Veine céphalique', .42, .4),
 M('P7', 'P7, Lieque', 'Au-dessus du poignet, côté pouce', '« Suite interrompue » : la ligne fait un petit écart ici. La tradition le relie au rhume, à la nuque raide et à la migraine.', 'Radius|Rameau superficiel du nerf radial|Artère radiale|Muscle brachio-radial', .3, .8),
 M('P9', 'P9, Taiyuan', 'Dans le pli du poignet, côté pouce', '« Grand gouffre ». Il est juste à côté de l’endroit où on prend le pouls. La tradition le relie aux vaisseaux et à la toux grasse.', 'Artère radiale|Os scaphoïde|Muscle fléchisseur radial du carpe|Rameau superficiel du nerf radial', .26, .45),
 M('P10', 'P10, Yuji', 'Au milieu du bord charnu du pouce', '« Bord du poisson », à cause de la forme bombée de la base du pouce. La tradition le relie à la gorge et à la voix.', 'Muscles superficiels de la paume|Métacarpiens|Artères des doigts', .24, .5),
 M('P11', 'P11, Shaoshang', 'Au coin de l’ongle du pouce', 'C’est la fin de la ligne. La tradition le relie au mal de gorge et à la fièvre.', 'Phalanges de la main|Nerfs digitaux dorsaux (radial)|Artères des doigts', .2, 1.0)]),
dict(k='me-estomac', me=1, n='Méridien de l’Estomac', s='De l’œil au deuxième orteil', r='45 points, dont 8 expliqués', l='E', src=[OMS, LIEU, USA, NOMS, RIEN, FASC], e=[
 M('E1', 'E1, Chengqi', 'Juste sous l’œil, à l’aplomb de la pupille', 'La ligne part d’ici et descend le long du visage. La tradition le relie aux yeux rouges et à la paupière qui saute.', 'Muscle orbiculaire de l’œil|Globe oculaire|Maxillaires', .26, .3),
 M('E4', 'E4, Dicang', 'À côté du coin de la bouche', 'La tradition le relie aux petites secousses du visage. Dessous passe le vrai nerf qui commande ces muscles : le nerf facial.', 'Muscle orbiculaire de la bouche|Nerf facial (VII)|Artère faciale', .24, .5),
 M('E8', 'E8, Touwei', 'Au coin du front, dans les cheveux', 'Une branche remonte devant l’oreille et s’arrête ici. La tradition le relie au mal de tête et aux vertiges.', 'Muscle temporal|Os frontal|Artère temporale superficielle', .28, .75),
 M('E12', 'E12, Quepen', 'Dans le creux au-dessus de la clavicule', 'La ligne repart de la mâchoire et descend vers la poitrine. La tradition le relie à la toux et à la gorge.', 'Clavicules|Artère subclavière|Nerfs supraclaviculaires', .42, .3),
 M('E25', 'E25, Tianshu', 'À côté du nombril', '« Pivot du ciel ». La tradition le relie au ventre gonflé, à la constipation et à la diarrhée.', 'Muscle droit de l’abdomen|Muscle oblique externe|Intestin grêle', .5, .2),
 M('E36', 'E36, Zusanli', 'Sous le genou, juste à côté du tibia', 'Un des points les plus connus. La tradition le relie à la digestion et à la fatigue.', 'Muscle tibial antérieur|Tibias|Artère tibiale antérieure', .5, .55),
 M('E41', 'E41, Jiexi', 'Devant la cheville, entre deux tendons', 'La tradition le relie à la cheville douloureuse et au mal de tête.', 'Muscle long extenseur de l’hallux|Artère tibiale antérieure|Nerf fibulaire profond|Talus', .28, .45, f=1.25),
 M('E45', 'E45, Lidui', 'Au coin de l’ongle du deuxième orteil', 'C’est la fin de la ligne. La tradition le relie au mal de dents et aux cauchemars.', 'Phalanges du pied|Nerfs digitaux dorsaux (fibulaire superficiel)|Artères des orteils', .26, .5, f=1.0)]),
dict(k='me-vessie', me=1, n='Méridien de la Vessie', s='De l’œil au petit orteil, par le dos', r='67 points, dont 9 expliqués', l='V', src=[OMS, LIEU, USA, NOMS, ['Trajet de la Vessie', 'Université de Worcester', 'https://worc-9.eprints-hosting.org/4347/1/Meridian%20Master%20Class%20Final.pdf'], RIEN, FASC], e=[
 M('V1', 'V1, Jingming', 'Au coin intérieur de l’œil', 'C’est la ligne la plus longue. Elle monte sur le front et passe par-dessus la tête. La tradition relie ce point à la vue.', 'Muscle orbiculaire de l’œil|Globe oculaire|Os nasaux', .26, .2),
 M('V10', 'V10, Tianzhu', 'Dans la nuque, au bord du trapèze', '« Pilier du ciel ». Ici la ligne se sépare en deux. La tradition le relie à la nuque raide et au mal de tête.', 'Muscle trapèze|Muscles splénius|Nerf grand occipital', .4, 2.8),
 M('V13', 'V13, Feishu', 'Entre la colonne et l’omoplate', 'Son nom veut dire « point du poumon ». Dans la tradition, chaque grand organe a son point le long du dos.', 'Muscle trapèze|Muscles rhomboïdes', .5, 2.9),
 M('V23', 'V23, Shenshu', 'Dans le bas du dos, à côté de la 2e lombaire', '« Point du rein ». La tradition le relie au mal de dos et aux oreilles qui sifflent.', 'Muscle grand dorsal|Muscle ilio-costal|Muscle longissimus', .5, 2.9),
 M('V40', 'V40, Weizhong', 'Au milieu du pli derrière le genou', 'Les deux branches se retrouvent ici. La tradition le relie au mal de dos et aux crampes de la jambe.', 'Muscle gastrocnémien|Nerf tibial|Veine poplitée|Petite veine saphène', .45, 2.9),
 M('V43', 'V43, Gaohuang', 'Près du bord de l’omoplate', 'C’est la deuxième branche, plus loin de la colonne. La tradition le relie à la toux qui dure et à la faiblesse.', 'Muscle trapèze|Muscles rhomboïdes|Scapulas (omoplates)', .55, 2.9),
 M('V57', 'V57, Chengshan', 'Sous le muscle du mollet', 'Il est là où le muscle du mollet devient tendon. La tradition le relie au mal de dos et à la constipation.', 'Muscle gastrocnémien|Tendon d’Achille|Nerf sural|Petite veine saphène', .45, 2.8),
 M('V60', 'V60, Kunlun', 'Entre la cheville et le tendon d’Achille', 'Il porte le nom d’une montagne de Chine. La tradition le relie au talon, au dos et à la nuque.', 'Fibulas (péronés)|Nerf sural|Tendon d’Achille|Petite veine saphène', .28, 2.1),
 M('V67', 'V67, Zhiyin', 'Au coin de l’ongle du petit orteil', 'C’est la fin de la ligne. La tradition le relie au mal de tête et au nez bouché.', 'Phalanges du pied|Nerfs digitaux dorsaux (fibulaire superficiel)|Artères des orteils', .26, 1.2, f=1.05)])]
ST = [OMS, LIEU, USA, NOMS, RIEN, FASC]
def L_(k, l, n, s_, tot, e): TXM.append(dict(k='me-' + k, me=1, n=n, s=s_, r='%d points, dont %d expliqués' % (tot, len(e)), l=l, src=ST, e=e))
L_('gros-intestin', 'GI', 'Méridien du Gros intestin', 'De l’index au nez', 20, [
 M('GI1', 'GI1, Shangyang', 'Au coin de l’ongle de l’index, côté pouce', 'Le départ de la ligne. La tradition le relie au mal de gorge, au mal de dents et au bout du doigt engourdi.', 'Phalanges de la main|Nerfs digitaux dorsaux (radial)|Artères des doigts', .26, .7),
 M('GI4', 'GI4, Hegu', 'Sur le dos de la main, entre le pouce et l’index', '« Vallée de la jonction ». Un des points les plus connus. La tradition le relie au mal de tête, aux yeux et au ventre.', 'Muscles interosseux de la main|Métacarpiens|Nerfs digitaux dorsaux (radial)|Arcades et artères de la main', .28, 2.7),
 M('GI11', 'GI11, Quchi', 'Au bout du pli du coude, côté extérieur', '« Étang du virage ». La tradition le relie à la fièvre, à la gorge et au coude douloureux.', 'Muscle brachio-radial|Muscles extenseurs radiaux du carpe|Nerf radial|Humérus', .4, 1.2),
 M('GI15', 'GI15, Jianyu', 'Au sommet de l’épaule, devant', 'Il est dans le creux qui se forme quand on lève le bras. La tradition le relie à l’épaule douloureuse.', 'Muscle deltoïde|Muscle supra-épineux|Humérus', .45, .7),
 M('GI20', 'GI20, Yingxiang', 'Juste à côté de l’aile du nez', '« Accueil des parfums ». La tradition le relie au nez bouché.', 'Muscles zygomatiques|Cartilages du nez|Maxillaires|Artère faciale', .26, .4)])
L_('rate', 'RT', 'Méridien de la Rate', 'Du gros orteil au côté du torse', 21, [
 M('Rt1', 'Rt1, Yinbai', 'Au coin de l’ongle du gros orteil', '« Blanc caché ». Le départ de la ligne. La tradition le relie aux règles abondantes et aux cauchemars.', 'Phalanges du pied|Nerfs digitaux dorsaux (fibulaire superficiel)|Veines du pied', .26, -.5, f=1.1),
 M('Rt3', 'Rt3, Taibai', 'Sur le bord intérieur du pied, derrière le gros orteil', '« Grand blanc ». La tradition le relie au mal de ventre et à la diarrhée.', 'Métatarsiens|Muscles superficiels de la plante|Artères plantaires', .28, -1.0, f=1.3),
 M('Rt6', 'Rt6, Sanyinjiao', 'Au-dessus de la cheville, côté intérieur', '« Rencontre des trois yin » : trois lignes de la jambe passent par ici. La tradition le relie aux règles, au sommeil et à la digestion.', 'Tibias|Muscle long fléchisseur des orteils|Artère tibiale postérieure|Grande veine saphène', .36, -1.1),
 M('Rt9', 'Rt9, Yinlingquan', 'Sous le genou, côté intérieur', '« Source de la colline yin ». La tradition le relie au genou douloureux et à la diarrhée.', 'Tibias|Grande veine saphène|Muscle gracile|Nerf saphène', .42, -.9),
 M('Rt10', 'Rt10, Xuehai', 'Au-dessus du genou, côté intérieur', '« Mer du sang ». Il est sur la bosse du muscle de la cuisse. La tradition le relie aux règles et à l’eczéma.', 'Muscle vaste médial|Rameaux cutanés antérieurs du nerf fémoral', .5, -.4),
 M('Rt15', 'Rt15, Daheng', 'Sur le ventre, au niveau du nombril', '« Grande horizontale ». Il est à l’extérieur des tablettes de chocolat. La tradition le relie à la constipation et à la diarrhée.', 'Muscle oblique externe|Muscle oblique interne|Muscle transverse de l’abdomen|Nerfs intercostaux', .55, .4),
 M('Rt21', 'Rt21, Dabao', 'Sur le côté du torse, sous l’aisselle', '« Grande étreinte ». C’est la fin de la ligne. La tradition le relie aux membres faibles ou douloureux.', 'Fausses côtes (8 à 10)|Muscles intercostaux externes|Muscle dentelé antérieur|Muscle oblique externe', .6, .9)])
L_('coeur', 'C', 'Méridien du Cœur', 'De l’aisselle au petit doigt', 9, [
 M('C1', 'C1, Jiquan', 'Au creux de l’aisselle', '« Source la plus haute ». La tradition le relie à la poitrine serrée et aux émotions.', 'Muscle grand pectoral|Muscle dentelé antérieur', .5, .2),
 M('C3', 'C3, Shaohai', 'Au bout du pli du coude, côté petit doigt', '« Petite mer ». La tradition le relie à l’anxiété et au stress.', 'Muscle rond pronateur|Muscle brachial|Humérus|Veines basilique et médiane de l’avant-bras', .4, -.2),
 M('C7', 'C7, Shenmen', 'Dans le pli du poignet, côté petit doigt', '« Porte de l’esprit ». La tradition le relie à l’anxiété, au sommeil et aux palpitations.', 'Muscle fléchisseur ulnaire du carpe|Nerf ulnaire|Artère ulnaire|Triquetrum et pisiforme', .28, -.1),
 M('C9', 'C9, Shaochong', 'Au coin de l’ongle du petit doigt', '« Petit élan ». C’est la fin de la ligne. La tradition le relie aux palpitations.', 'Phalanges de la main|Nerfs digitaux dorsaux (ulnaire)|Artères des doigts', .26, 0)])
L_('intestin-grele', 'IG', 'Méridien de l’Intestin grêle', 'Du petit doigt à l’oreille, par l’omoplate', 19, [
 M('IG1', 'IG1, Shaoze', 'Au coin de l’ongle du petit doigt, côté extérieur', '« Petit marais ». Le départ de la ligne. La tradition le relie au mal de tête et au mal de gorge.', 'Phalanges de la main|Nerfs digitaux dorsaux (ulnaire)|Artères des doigts', .26, -.5),
 M('IG3', 'IG3, Houxi', 'Sur le bord de la main, sous le petit doigt', '« Ruisseau de derrière ». Ferme le poing : il est au bout du pli. La tradition le relie à la nuque raide.', 'Métacarpiens|Rameau dorsal du nerf ulnaire|Muscles superficiels de la paume|Veines de la main', .28, -.7),
 M('IG8', 'IG8, Xiaohai', 'Derrière le coude, entre deux bosses d’os', 'Son nom veut dire « petite mer ». Dessous passe le vrai nerf qui fait mal quand on se cogne le coude : le nerf ulnaire. La tradition le relie au coude et au bras.', 'Nerf ulnaire|Muscle triceps brachial|Ulna (cubitus)|Humérus', .4, 3.5),
 M('IG11', 'IG11, Tianzong', 'Au milieu de l’omoplate', '« Rassemblement du ciel ». La tradition le relie à l’épaule et au bras douloureux.', 'Muscle infra-épineux|Muscle trapèze|Scapulas (omoplates)', .5, 2.8),
 M('IG19', 'IG19, Tinggong', 'Juste devant l’oreille', '« Palais de l’ouïe ». Un creux s’y forme quand on ouvre la bouche. La tradition le relie aux oreilles qui sifflent.', 'Mandibule|Artère temporale superficielle|Muscle masséter|Os temporaux', .28, 1.2)])
L_('rein', 'R', 'Méridien du Rein', 'De la plante du pied à la clavicule', 27, [
 M('R1', 'R1, Yongquan', 'Sous le pied, dans le creux de l’avant', '« Source jaillissante ». C’est le seul point sous le pied. La tradition le relie au mal de tête et aux vertiges.', 'Muscles superficiels de la plante|Nerfs digitaux plantaires communs (médial)|Métatarsiens|Artères plantaires', .3, -.5, f=2.3),
 M('R3', 'R3, Taixi', 'Entre la cheville et le tendon d’Achille, côté intérieur', '« Grand ruisseau ». La tradition le relie au bas du dos, aux oreilles qui sifflent et au sommeil.', 'Nerf tibial|Artère tibiale postérieure|Muscle long fléchisseur des orteils|Tendon d’Achille', .3, -1.5),
 M('R10', 'R10, Yingu', 'Derrière le genou, côté intérieur', '« Vallée du yin ». Il est entre deux tendons que l’on sent en pliant la jambe. La tradition le relie à l’impuissance.', 'Muscle semi-tendineux|Muscle semi-membraneux|Muscle gastrocnémien', .42, 3.6),
 M('R16', 'R16, Huangshu', 'Tout près du nombril', 'La ligne monte ici juste à côté du milieu du ventre. La tradition le relie au ventre gonflé.', 'Ligne blanche|Muscle droit de l’abdomen|Intestin grêle', .5, .1),
 M('R27', 'R27, Shufu', 'Sous la clavicule, près du sternum', 'C’est la fin de la ligne. La tradition le relie à la toux et à l’asthme.', 'Clavicules|Muscle grand pectoral|Muscle subclavier|Sternum', .42, .15)])
L_('maitre-du-coeur', 'MC', 'Méridien du Maître du cœur', 'De la poitrine au majeur', 9, [
 M('MC1', 'MC1, Tianchi', 'Sur la poitrine, à côté du mamelon', '« Étang du ciel ». Cette ligne porte le nom de l’enveloppe du cœur. La tradition le relie à la toux et à la poitrine serrée.', 'Muscle grand pectoral|Nerf pectoral latéral|Vraies côtes (1 à 7)', .5, .25),
 M('MC3', 'MC3, Quze', 'Au milieu du pli du coude', '« Marais du virage ». Il est à côté du tendon du biceps. La tradition le relie au cœur, à la toux et à l’estomac.', 'Muscle biceps brachial|Artère brachiale|Veine médiane du coude|Nerf médian', .4, .1),
 M('MC6', 'MC6, Neiguan', 'Au-dessus du poignet, entre deux tendons', '« Barrière intérieure ». La tradition le relie aux nausées et au mal des transports. Les bracelets contre le mal des transports appuient ici.', 'Nerf médian|Muscle long palmaire|Muscle fléchisseur radial du carpe|Muscle fléchisseur superficiel des doigts', .3, 0),
 M('MC8', 'MC8, Laogong', 'Au milieu de la paume', '« Palais du labeur ». Ferme le poing : c’est là que tombe le bout du majeur. La tradition le relie aux aphtes.', 'Muscles lombricaux de la main|Nerfs digitaux palmaires communs (médian)|Arcades et artères de la main|Métacarpiens', .26, 0),
 M('MC9', 'MC9, Zhongchong', 'Au bout du majeur', '« Élan du milieu ». C’est la fin de la ligne. La tradition le relie au coup de chaleur.', 'Phalanges de la main|Nerfs digitaux palmaires propres (médian)|Artères des doigts', .26, .1)])
L_('triple-rechauffeur', 'TR', 'Méridien du Triple réchauffeur', 'De l’annulaire au sourcil, par l’épaule', 23, [
 M('TR1', 'TR1, Guanchong', 'Au coin de l’ongle de l’annulaire', 'Le Triple réchauffeur n’est pas un organe : il n’existe que dans la tradition chinoise. Elle relie ce point au mal de gorge et au mal de tête.', 'Phalanges de la main|Nerfs digitaux dorsaux (ulnaire)|Artères des doigts', .26, -.4),
 M('TR5', 'TR5, Waiguan', 'Au-dessus du poignet, côté dos de la main', '« Barrière extérieure ». Il est en face de MC6, de l’autre côté du bras. La tradition le relie au mal de tête et aux yeux rouges.', 'Muscles extenseurs des doigts|Radius|Ulna (cubitus)|Nerf interosseux postérieur', .3, 3.1),
 M('TR10', 'TR10, Tianjing', 'Juste au-dessus de la pointe du coude', '« Puits du ciel ». La tradition le relie à la migraine.', 'Muscle triceps brachial|Humérus', .42, 3.0),
 M('TR14', 'TR14, Jianliao', 'Derrière l’épaule', '« Creux de l’os de l’épaule ». La tradition le relie au bras que l’on n’arrive plus à lever.', 'Muscle deltoïde|Muscle infra-épineux|Scapulas (omoplates)', .45, 2.4),
 M('TR17', 'TR17, Yifeng', 'Derrière le lobe de l’oreille', '« Paravent ». La tradition le relie aux oreilles qui sifflent.', 'Muscle sterno-cléido-mastoïdien|Os temporaux|Nerf facial (VII)|Nerf grand auriculaire', .28, 1.7),
 M('TR23', 'TR23, Sizhukong', 'Au bout du sourcil', '« Creux du bambou de soie ». C’est la fin de la ligne. La tradition le relie aux yeux rouges et à la paupière qui saute.', 'Muscle orbiculaire de l’œil|Os frontal|Os zygomatiques|Nerf facial (VII)', .26, .8)])
L_('vesicule-biliaire', 'VB', 'Méridien de la Vésicule biliaire', 'Du coin de l’œil au quatrième orteil, par le côté', 44, [
 M('VB1', 'VB1, Tongziliao', 'Au coin extérieur de l’œil', 'Le départ de la ligne. Elle fait des allers-retours sur le côté de la tête. La tradition relie ce point au mal de tête et aux yeux.', 'Muscle orbiculaire de l’œil|Os zygomatiques|Globe oculaire', .26, .7),
 M('VB14', 'VB14, Yangbai', 'Sur le front, au-dessus du sourcil', '« Yang blanc ». La tradition le relie aux yeux et au front douloureux.', 'Muscle occipito-frontal|Os frontal|Nerf ophtalmique (V1)', .28, .4),
 M('VB20', 'VB20, Fengchi', 'Dans la nuque, sous le bord du crâne', '« Étang du vent ». La tradition le relie au rhume et au mal de tête.', 'Muscle trapèze|Muscles sous-occipitaux|Os occipital|Nerf grand occipital', .32, 2.7),
 M('VB21', 'VB21, Jianjing', 'En haut de l’épaule, à mi-chemin du cou', '« Puits de l’épaule ». C’est l’endroit où l’on masse souvent les épaules. La tradition le relie à la nuque raide.', 'Muscle trapèze|Nerfs supraclaviculaires|Platysma', .5, .5, f=1.2),
 M('VB30', 'VB30, Huantiao', 'Sur la fesse, vers l’extérieur', '« Cercle du saut ». La tradition le relie au bas du dos et aux jambes engourdies.', 'Muscle grand fessier|Muscle piriforme|Nerf sciatique|Fémurs', .55, 2.5),
 M('VB34', 'VB34, Yanglingquan', 'Sous le genou, côté extérieur', '« Source de la colline yang ». Il est juste devant la tête du péroné. La tradition le relie au genou et à l’épaule.', 'Fibulas (péronés)|Muscle long fibulaire|Muscle long extenseur des orteils|Nerf fibulaire commun', .42, 1.2),
 M('VB44', 'VB44, Zuqiaoyin', 'Au coin de l’ongle du quatrième orteil', 'C’est la fin de la ligne. La tradition le relie à la migraine et aux oreilles qui sifflent.', 'Phalanges du pied|Nerfs digitaux dorsaux (fibulaire superficiel)|Artères des orteils', .26, .8, f=1.0)])
L_('foie', 'F', 'Méridien du Foie', 'Du gros orteil aux côtes', 14, [
 M('F1', 'F1, Dadun', 'Au coin de l’ongle du gros orteil, côté deuxième orteil', '« Grand et épais ». Le départ de la ligne. La tradition le relie au mal de tête.', 'Phalanges du pied|Nerfs digitaux dorsaux (fibulaire profond)|Artères des orteils', .26, .3, f=1.0),
 M('F3', 'F3, Taichong', 'Sur le dessus du pied, entre les deux premiers orteils', '« Élan suprême ». Un des points les plus connus. La tradition le relie au mal de tête et aux vertiges.', 'Artère dorsale du pied|Nerf fibulaire profond|Métatarsiens|Muscles courts extenseurs des orteils', .3, .2, f=1.05),
 M('F8', 'F8, Ququan', 'Au bout du pli du genou, côté intérieur', '« Source du virage ». La tradition le relie au bas-ventre et à la vessie.', 'Muscle sartorius|Muscle gracile|Nerf saphène|Grande veine saphène', .42, -1.4),
 M('F13', 'F13, Zhangmen', 'Sur le côté du ventre, sous les côtes', 'Il est au bout de la 11e côte, qui n’est accrochée à rien devant. La tradition le relie à la diarrhée.', 'Muscle oblique externe|Muscle oblique interne|Côtes flottantes (11 et 12)', .5, .8),
 M('F14', 'F14, Qimen', 'Sous la poitrine, entre deux côtes', '« Porte du cycle ». C’est la fin de la ligne. La tradition le relie à la dépression.', 'Muscle grand pectoral|Muscle oblique externe|Muscles intercostaux externes|Vraies côtes (1 à 7)', .5, .3)])
L_('gouverneur', 'VG', 'Vaisseau gouverneur', 'Du coccyx à la lèvre, par le sommet du crâne', 28, [
 M('VG1', 'VG1, Changqiang', 'Entre le coccyx et l’anus', 'Le départ de la ligne. Elle remonte ensuite tout le long de la colonne vertébrale.', 'Coccyx|Sacrum|Plancher pelvien', .4, 2.8),
 M('VG4', 'VG4, Mingmen', 'Au milieu du bas du dos, sous la 2e lombaire', '« Porte de la vie ». Cette ligne est au milieu du corps : il n’y en a qu’une. La tradition relie ce point aux règles et à l’impuissance.', 'Vertèbres lombaires (L1 à L5)|Muscle longissimus|Muscle grand dorsal', .5, 2.9),
 M('VG14', 'VG14, Dazhui', 'À la base du cou, sous la bosse de la nuque', '« Grande vertèbre ». La bosse est la 7e vertèbre du cou. La tradition le relie à la fièvre et à la nuque raide.', 'Vertèbres cervicales (C3 à C7)|Vertèbres thoraciques (T1 à T12)|Muscle trapèze', .42, 2.9),
 M('VG16', 'VG16, Fengfu', 'Dans la nuque, sous la bosse du crâne', '« Palais du vent ». La tradition le relie à la nuque raide et au rhume.', 'Os occipital|Muscle trapèze|Muscles sous-occipitaux', .32, 2.9),
 M('VG20', 'VG20, Baihui', 'Au sommet du crâne', '« Cent réunions ». Il est à mi-chemin entre le haut des deux oreilles. La tradition le relie aux vertiges, au sommeil et au mal de tête.', 'Aponévrose épicrânienne|Os pariétaux|Sinus veineux du cerveau', .34, .5, f=.95),
 M('VG26', 'VG26, Renzhong', 'Entre le nez et la lèvre', '« Milieu de la personne ». La tradition le relie à l’évanouissement et au coup de chaleur.', 'Muscle orbiculaire de la bouche|Maxillaires|Dents', .26, .3)])
L_('conception', 'VC', 'Vaisseau conception', 'De l’entrejambe au menton, par le milieu', 24, [
 M('VC1', 'VC1, Huiyin', 'À l’entrejambe, juste devant l’anus', 'Le départ de la ligne. Elle passe ensuite devant le pubis et monte tout droit sur le ventre.', 'Plancher pelvien|Os coxaux (bassin)', .45, .3),
 M('VC4', 'VC4, Guanyuan', 'Au milieu du ventre, sous le nombril', '« Barrière de l’origine ». Cette ligne est au milieu du corps : il n’y en a qu’une. La tradition relie ce point à la fatigue et aux règles.', 'Ligne blanche|Muscle droit de l’abdomen|Intestin grêle', .5, .1),
 M('VC6', 'VC6, Qihai', 'Un peu sous le nombril', '« Mer du qi ». La tradition le relie à la fatigue et au mal de ventre.', 'Ligne blanche|Muscle droit de l’abdomen|Intestin grêle', .5, .1),
 M('VC8', 'VC8, Shenque', 'Le nombril lui-même', '« Palais de l’esprit ». La tradition le relie à la digestion.', 'Ligne blanche|Muscle droit de l’abdomen|Intestin grêle', .5, .1),
 M('VC12', 'VC12, Zhongwan', 'Entre le nombril et le bas du sternum', 'Son nom désigne le milieu du haut du ventre. La tradition le relie aux vomissements et à la diarrhée.', 'Ligne blanche|Estomac|Foie', .5, .1),
 M('VC17', 'VC17, Danzhong', 'Au milieu de la poitrine', '« Milieu de la poitrine ». Il est entre les deux mamelons. La tradition le relie à l’asthme et aux palpitations.', 'Sternum|Muscle grand pectoral|Cœur', .5, .1),
 M('VC22', 'VC22, Tiantu', 'Dans le creux en bas du cou', 'Il est juste au-dessus du sternum. La tradition le relie à la toux et au mal de gorge.', 'Sternum|Muscle sterno-cléido-mastoïdien|Trachée', .4, .1),
 M('VC24', 'VC24, Chengjiang', 'Dans le creux entre la lèvre et le menton', 'C’est la fin de la ligne. La tradition le relie aux gencives gonflées.', 'Muscle orbiculaire de la bouche|Mandibule|Abaisseurs de la lèvre et muscle du menton', .26, .25)])
ORDRE = ['poumon', 'gros-intestin', 'estomac', 'rate', 'coeur', 'intestin-grele', 'vessie', 'rein', 'maitre-du-coeur', 'triple-rechauffeur', 'vesicule-biliaire', 'foie', 'gouverneur', 'conception']
TXM.sort(key=lambda t: ORDRE.index(t['k'][3:]))   # ordre traditionnel, le même que QI dans app.js
MOITIE = [PEAU['f'].submesh([np.flatnonzero(q)], append=True) for q in (lambda x: (x > -.007, x < -.007))(PEAU['f'].triangles_center[:, 0])] + [PEAU['f']]   # femme : gauche, droite, entière (sinon un point de la cuisse part sur l'autre jambe)
def trace(t, s, dr=0):
    S = PEAU[s]; c = {k: v * [-1, 1, 1] if k in INT else trimesh.proximity.closest_point(PEAU['h'], [v * [-1, 1, 1]])[0][0] for k, v in C.items()} if dr else C; B = {k: (v if s == 'h' else bend(v[None])[0] if k in INT else trimesh.proximity.closest_point(MOITIE[dr if abs(v[0]) > .002 else 2], bend(v))[0][0]) for k, v in c.items()}; Q = []; W = []; cut = []; n = 0; noms = []
    for l in LI[t['l']]:
        l = l.split(); q, ix = peau([B[k] for k in l], S, N=l)
        if n: cut.append(n)
        Q.append(q); W += [n + i for i in ix]; noms += l; n += len(q)
    K = []; last = -1
    for e in t['e']: j = next(w for w, m in zip(W, noms) if m == e['p'] and w > last and not (cut and m == LI[t['l']][1].split()[0] and w >= cut[0])); K.append(j); last = j
    I = [0]
    for a, b in zip(K, K[1:]): c = [x for x in cut if a < x <= b]; I.append(c[0] if c else (a + b) // 2)
    return dict(i=I, k=K, w=sorted(set(W) - set(cut)), p=np.round(np.concatenate(Q) * 1e4).astype(int).ravel().tolist()), cut
def tube(L, r=.0011, n=6):
    """tuyau fin autour de la ligne L"""
    K = [L[0]]; [K.append(x) for x in L[1:-1] if np.linalg.norm(x - K[-1]) > .007]; L = np.array(K + [L[-1]]); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
    u = np.cross(d[0], [0, 0, 1.] if abs(d[0][2]) < .9 else [1., 0, 0]); V = []
    for p, q in zip(L, d): u = u - q * (u @ q); u /= np.linalg.norm(u); w = np.cross(q, u); V.append(p + r * (np.cos(A_ := np.arange(n) * 2 * np.pi / n)[:, None] * u + np.sin(A_)[:, None] * w))
    i = np.arange((len(L) - 1) * n).reshape(-1, n); j = np.roll(i, -1, 1); m = len(L) * n
    F = [np.stack([i, j, j + n], -1).reshape(-1, 3), np.stack([i, j + n, i + n], -1).reshape(-1, 3), [[m, k, (k - 1) % n] for k in range(n)], [[m + 1, m - n + (k - 1) % n, m - n + k] for k in range(n)]]
    return np.concatenate(V + [L[:1], L[-1:]]), np.concatenate(F)
def tas_(X):
    n = 0; V, F = [], []
    for v, f in X: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)
def couche(J_):
    """les mêmes lignes en couche de l'atlas, des deux côtés : www/meridiens.json, femme-meridiens.json et index.json"""
    b = trimesh.creation.icosphere(2, .0032); IX = [x for x in load('index') if x['g'][:2] != 'qi']; brut = open(W + 'index.json', encoding='utf-8').read()[:200]; QUI = dict(P='le Poumon', E='l’Estomac', V='la Vessie', GI='le Gros intestin', RT='la Rate', C='le Cœur', IG='l’Intestin grêle', R='le Rein', MC='l’enveloppe du cœur', TR='le Triple réchauffeur', VB='la Vésicule biliaire', F='le Foie', VG='le dos', VC='le ventre')
    for s in 'hf':
        R = []
        for g, t in enumerate(TXM):
            d = J_['p'][t['k']][s]; q = np.array(d['p']).reshape(-1, 3) / 1e4; D = trace(t, s, 1)[0]; m = np.array(D['p']).reshape(-1, 3) / 1e4; st = next(x for x in J_['t'] if x['k'] == t['k'])['e']; co = lambda d: [0] + [d['i'][i] for i, e in enumerate(st) if e.get('j')] + [len(d['p']) // 3]
            de = 'Ligne de l’acupuncture, ' + t['s'][0].lower() + t['s'][1:] + '. La tradition chinoise la relie à ' + QUI[t['l']] + ', mais on n’a jamais trouvé de canal dans le corps qui lui corresponde.'
            E = [(t['n'], de.replace('à le ', 'au ').replace('relie à le', 'relie au'), dict(P='#3fa9ff', E='#f39a12', V='#7c66ff', GI='#b9b2f0', RT='#f2cf1d', C='#ff3b33', IG='#ff7d63', R='#2f6bff', MC='#ff4a9c', TR='#f58ccb', VB='#6fcf45', F='#1fa574', VG='#ff6212', VC='#2cc4ba')[t['l']], [tube(L[a:z]) for L, o in ((q, d), (m, D))[:1 if t['l'] in MIL else 2] for a, z in zip(co(o), co(o)[1:])])]
            E += [(e['n'], e['d'] + '. ' + e['t'], '#ffffff', [(b.vertices + q[k], b.faces), (b.vertices + m[l], b.faces)][:1 if t['l'] in MIL else 2]) for e, k, l in zip(t['e'], d['k'], D['k'])]
            for n, x, k, X in E:
                R.append(dict(n=n, g='qi%d' % (g + 1), d=x, k=k, x=1, z=s, **enc(*tas_(X))))
                if s == 'h': IX.append(dict(n=n, g='qi%d' % (g + 1), d=x, x=1, f='meridiens'))
        json.dump(R, open(W + ('' if s == 'h' else 'femme-') + 'meridiens.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    json.dump(IX, open(W + 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':') if '", "' not in brut else None); print(len(IX), 'éléments')
CTRL = [('le poignet', .857, .02025, 'P7 1.5 P8 1 P6 7 GI7 5 C5 1 IG7 5 MC4 5 MC6 2 TR5 2 TR8 4'), ('le pli du coude', 1.1, .0222, 'C2 3'), ('le pli de l’aisselle', 1.299, .0222, 'P3 -3 P4 -4 MC2 -2'), ('GI11', 1.108, .0211, 'GI10 -2 GI14 7'), ('l’olécrane', 1.111, .0222, 'TR10 1 TR12 5'), ('TR14', 1.39, .0222, 'TR13 -3'),
        ('le nombril, vers le haut', 1.029, .0264, 'E19 6 E21 4 E25 0 Rt15 0 Rt16 3 R16 0 R19 4 R21 6 VC12 4 VC15 7'), ('le nombril, vers le bas', 1.029, .0334, 'E27 -2 Rt14 -1.3 R11 -5 R14 -2 VC4 -3 VC6 -1.5'), ('le haut de la rotule', .465, .02205, 'Rt10 2 Rt11 8 E32 6 E34 2'), ('le pli du genou', .437, .0221, 'VB31 7 VB33 3 V55 -2.1 V57 -8.7'),
        ('la malléole interne', .075, .0238, 'Rt6 3 F5 5 F6 7 R7 2.1 R9 5.1'), ('la malléole externe', .055, .0239, 'VB37 5 VB39 3 E40 8 V58 7.3'), ('E35', .419, .0239, 'E36 -3 E37 -6'),
        ('sous une vertèbre', 0, 0, 'V13 1.378 V15 1.321 V18 1.200 V20 1.142 V23 1.050 V25 .998 V42 1.378 V43 1.354 V47 1.200 V52 1.050 VG3 .998 VG4 1.050 VG6 1.142 VG9 1.255 VG12 1.378 VG14 1.438 IG11 1.354'), ('entre deux côtes', 0, 0, 'E15 1.36 E16 1.337 E18 1.256 F14 1.209 VB24 1.167 R22 1.237 R24 1.303 VC17 1.270 VC20 1.369')]
LARG = 'E15 4 E16 4 E17 4 E18 4 E19 2 E21 2 E25 2 E27 2 E30 2 Rt12 3.5 Rt13 4 Rt14 4 Rt15 4 Rt16 4 R11 .5 R14 .5 R16 .5 R19 .5 R21 .5 R22 2 R24 2 R27 2 F12 2.5 F14 4 VB24 4 MC1 5'
def controle():
    """écart entre chaque point et la distance écrite dans les sources, sur l'homme, en cun"""
    pire = []
    for nom, y0, u, l in CTRL:
        l = l.split()
        for k, n in zip(l[::2], l[1::2]): pire.append((abs(C[k][1] - (y0 + float(n) * u if u else float(n))) / (u or .025), k, nom))
    l = LARG.split(); pire += [(abs(C[k][0] / .0292 - float(n)), k, 'la ligne du milieu') for k, n in zip(l[::2], l[1::2])]
    pire.sort(reverse=True); print(len(pire), 'distances,', len({k for _, k, _ in pire}), 'points ; écart moyen %.2f cun' % np.mean([p[0] for p in pire])); [print('  %.2f cun  %s depuis %s' % p) for p in pire[:9]]; return pire
if __name__ == '__main__':
    if 'controle' in sys.argv: controle(); sys.exit()
    if 'couche' in sys.argv: couche(load('trajets')); sys.exit()
    noms = {e['n'] for e in load('index')}; J_ = load('trajets'); J_['t'] = [t for t in J_['t'] if not t.get('me')]; J_['p'] = {k: v for k, v in J_['p'].items() if k[:3] != 'me-'}; V_J = load('vues')
    tout = [(f, d) for f in ('muscles', 'nerfs', 'arteres', 'veines', 'os') for d in load(f) if d.get('z') != 'f']
    for t in TXM:
        J_['p'][t['k']] = {}
        for s in 'hf': J_['p'][t['k']][s], cut = trace(t, s)
        for x, e in enumerate(t['e']):
            if J_['p'][t['k']]['h']['i'][x] in cut: e['j'] = 1
            e['c'] = CO[t['l']]; D = []
            for o in e['o']:
                assert o in noms, o; g = [np.linalg.norm(dec(d)[0] - C[e['p']], axis=1).min() for f, d in tout if d['n'] == o]; D.append(round(min(g) * 1000) if g else None)
            print(e['p'], list(zip(D, e['o'])))
        S = PEAU['h']; q = np.array(J_['p'][t['k']]['h']['p']).reshape(-1, 3) / 1e4; b = trimesh.creation.icosphere(1, .0062); g = trimesh.creation.icosphere(1, .0135); c = tuple(int(CO[t['l']][i:i + 2], 16) * 1.0 for i in (5, 3, 1))
        L = [q[0]]; [L.append(x) for x in q if np.linalg.norm(x - L[-1]) > .006]
        it = [(S.vertices, S.faces, (142, 122, 158))] + [(b.vertices + x, b.faces, c) for x in L] + [(g.vertices + q[j], g.faces, (245, 245, 250)) for j in J_['p'][t['k']]['h']['k']]
        im = render(it, (0, .855, 0), 1.86, dict(P=.35, E=.4, V=np.pi - .35, GI=.8, RT=-.2, IG=np.pi - .5, TR=np.pi - .8, VB=1.1, F=-.2, VG=np.pi - .5).get(t['l'], .2), 0, (640, 1400)); im = cv2.resize(im, (320, 700), interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/' + t['k'] + '.png', im); V_J[t['k']] = 'data:image/webp;base64,' + base64.b64encode(cv2.imencode('.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 80])[1]).decode()
        J_['t'].append({k: v for k, v in t.items() if k != 'l'})
    json.dump(J_, open(W + 'trajets.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False); json.dump(V_J, open(W + 'vues.json', 'w'), separators=(',', ':')); print(os.path.getsize(W + 'trajets.json') // 1024, 'Ko'); couche(J_)
