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
    p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d); h, _, _ = S.ray.intersects_location([p], [d], multiple_hits=True); assert len(h), p
    return h[np.linalg.norm(h - p, axis=1).argmin()]
def os_(n, test): v, t = get(n, 'os'); c = [x for x in trimesh.Trimesh(v, t, process=True).split(only_watertight=False) if x.vertices[:, 0].mean() > 0]; return min(c, key=lambda x: test(x.vertices.mean(0))).vertices
FR, DO = sd(0), sd(180); C = {}
def P(k, p, d=FR): C[k] = tir(p, d)
# --- Poumon : avant-bras = 12 cun du poignet au coude, bras = 9 cun du pli de l'aisselle au coude
def bras(y): return np.array([np.interp(y, [.86, 1.10, 1.40], [.268, .235, .165]), y, np.interp(y, [.86, 1.10, 1.40], [.012, -.022, -.03])])
P('P2', [.125, 1.383, .0]); P('P1', [.131, 1.360, .0]); P('P3', bras(1.233), sd(38)); P('P4', bras(1.211), sd(36)); P('P5', bras(1.100), sd(22)); P('P6', bras(.998), sd(32)); P('P7', bras(.888), sd(62)); P('P8', bras(.876), sd(30)); P('P9', bras(.857), sd(28))
m1 = os_('Métacarpiens', lambda c: -c[0]); ph = os_('Phalanges de la main', lambda c: -c[0] + 0 * c[1])
P('P10', m1.mean(0), [.35, .1, .9]); P('P11', ph[ph[:, 1] < np.quantile(ph[:, 1], .5)].mean(0), [.95, 0, -.3])
# --- Estomac
for k, x, y in (('E1', .031, 1.581), ('E2', .031, 1.571), ('E3', .031, 1.549), ('E4', .031, 1.525), ('E13', .098, 1.384), ('E14', .108, 1.360), ('E15', .112, 1.332), ('E16', .115, 1.304), ('E17', .117, 1.277), ('E18', .108, 1.243), ('E19', .050, 1.165), ('E21', .050, 1.120), ('E25', .050, 1.029), ('E27', .050, .980), ('E30', .050, .905), ('E31', .104, .850), ('E32', .112, .604), ('E34', .106, .511)): P(k, [x, y, 0])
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
for k, x, y in (('V10', .030, 1.530), ('V11', .0375, 1.425), ('V13', .0375, 1.376), ('V15', .0375, 1.320), ('V18', .0375, 1.210), ('V20', .0375, 1.152), ('V23', .0375, 1.054), ('V25', .0375, 1.001), ('V28', .036, .955), ('V30', .036, .905), ('V36', .080, .805), ('V37', .080, .640), ('V40', .080, .435), ('V42', .075, 1.376), ('V43', .075, 1.355), ('V47', .075, 1.210), ('V52', .075, 1.054), ('V54', .075, .905), ('V55', .080, .387), ('V57', .080, .245)): P(k, [x, y, -.04 if y > .5 else -.03], DO)
P('V58', [.085, .222, -.035], sd(143)); P('V60', [.085, .062, -.062], sd(112)); P('V62', [.09, .045, -.045], sd(90)); P('V64', M[4][M[4][:, 0].argmax()] + [-.01, 0, 0], [1, -.1, 0]); P('V67', b5.mean(0), [.75, .6, .1])
def peau(A, S, n=3):
    """ligne qui passe par les points A en restant sur la peau"""
    out = [A[0][None]]; ix = [0]
    for a, b in zip(A[:-1], A[1:]):
        k = max(3, int(np.linalg.norm(b - a) / .004)); L = a + (b - a) * np.linspace(0, 1, k + 1)[:, None]
        for j in range(24): Q = trimesh.proximity.closest_point(S, L)[0]; Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; Q[0], Q[-1] = a, b; L = Q
        L[1:-1] = trimesh.proximity.closest_point(S, L[1:-1])[0]; out.append(L[1:]); ix.append(ix[-1] + k)
    L = np.concatenate(out); q, _, f = trimesh.proximity.closest_point(S, L); return L + S.face_normals[f] * .0018, ix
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
def trace(t, s, dr=0):
    S = PEAU[s]; c = {k: trimesh.proximity.closest_point(PEAU['h'], [v * [-1, 1, 1]])[0][0] for k, v in C.items()} if dr else C; B = {k: (v if s == 'h' else trimesh.proximity.closest_point(S, bend(v))[0][0]) for k, v in c.items()}; Q = []; W = []; cut = []; n = 0; noms = []
    for l in LI[t['l']]:
        l = l.split(); q, ix = peau([B[k] for k in l], S)
        if n: cut.append(n)
        Q.append(q); W += [n + i for i in ix]; noms += l; n += len(q)
    K = []; last = -1
    for e in t['e']: j = next(w for w, m in zip(W, noms) if m == e['p'] and w > last and not (cut and m == LI[t['l']][1].split()[0] and w >= cut[0])); K.append(j); last = j
    I = [0]
    for a, b in zip(K, K[1:]): c = [x for x in cut if a < x <= b]; I.append(c[0] if c else (a + b) // 2)
    return dict(i=I, k=K, w=sorted(set(W) - set(cut)), p=np.round(np.concatenate(Q) * 1e4).astype(int).ravel().tolist()), cut
def tube(L, r=.0011, n=7):
    """tuyau fin autour de la ligne L"""
    K = [L[0]]; [K.append(x) for x in L[1:-1] if np.linalg.norm(x - K[-1]) > .005]; L = np.array(K + [L[-1]]); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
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
    b = trimesh.creation.icosphere(2, .0032); IX = [x for x in load('index') if x['g'][:2] != 'qi']; brut = open(W + 'index.json', encoding='utf-8').read()[:200]; QUI = dict(P='le Poumon', E='l’Estomac', V='la Vessie')
    for s in 'hf':
        R = []
        for g, t in enumerate(TXM):
            d = J_['p'][t['k']][s]; q = np.array(d['p']).reshape(-1, 3) / 1e4; D = trace(t, s, 1)[0]; m = np.array(D['p']).reshape(-1, 3) / 1e4; st = next(x for x in J_['t'] if x['k'] == t['k'])['e']; co = lambda d: [0] + [d['i'][i] for i, e in enumerate(st) if e.get('j')] + [len(d['p']) // 3]
            de = 'Ligne de l’acupuncture, ' + t['s'][0].lower() + t['s'][1:] + '. La tradition chinoise la relie à ' + QUI[t['l']] + ', mais on n’a jamais trouvé de canal dans le corps qui lui corresponde.'
            E = [(t['n'], de.replace('à le ', 'au '), dict(P='#3fa9ff', E='#f39a12', V='#7c66ff')[t['l']], [tube(L[a:z]) for L, o in ((q, d), (m, D)) for a, z in zip(co(o), co(o)[1:])])]
            E += [(e['n'], e['d'] + '. ' + e['t'], '#ffffff', [(b.vertices + q[k], b.faces), (b.vertices + m[l], b.faces)]) for e, k, l in zip(t['e'], d['k'], D['k'])]
            for n, x, k, X in E:
                R.append(dict(n=n, g='qi%d' % (g + 1), d=x, k=k, x=1, z=s, **enc(*tas_(X))))
                if s == 'h': IX.append(dict(n=n, g='qi%d' % (g + 1), d=x, x=1, f='meridiens'))
        json.dump(R, open(W + ('' if s == 'h' else 'femme-') + 'meridiens.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    json.dump(IX, open(W + 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':') if '", "' not in brut else None); print(len(IX), 'éléments')
if __name__ == '__main__':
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
        im = render(it, (0, .855, 0), 1.86, dict(P=.35, E=.4, V=np.pi - .35)[t['l']], 0, (640, 1400)); im = cv2.resize(im, (320, 700), interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/' + t['k'] + '.png', im); V_J[t['k']] = 'data:image/webp;base64,' + base64.b64encode(cv2.imencode('.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 80])[1]).decode()
        J_['t'].append({k: v for k, v in t.items() if k != 'l'})
    json.dump(J_, open(W + 'trajets.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False); json.dump(V_J, open(W + 'vues.json', 'w'), separators=(',', ':')); print(os.path.getsize(W + 'trajets.json') // 1024, 'Ko'); couche(J_)
