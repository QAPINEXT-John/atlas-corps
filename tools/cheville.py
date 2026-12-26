#!/usr/bin/env python3
"""Vraie cheville droite de l'atlas, vue de l'extérieur et agrandie, pour « Une entorse » -> www/sain-cheville.json.
Repère du modèle : X vers les orteils, Y vers le haut, Z vers celui qui regarde ; origine au milieu du ligament qui lâche le plus souvent."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *
import trimesh
K = 4.4
D = {d['n']: d for f in ('os', 'articulations') for d in load(f) if 'n' in d}
def cote(n):
    v, t = dec(D[n]); m = trimesh.Trimesh(v, t, process=True); return [c for c in m.split(only_watertight=False) if c.vertices[:, 0].mean() < 0 and len(c.vertices) > 8]
def loc(v): return np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1)
lig = cote('Ligaments externes de la cheville')
for c in lig: print('ligament', len(c.vertices), loc(c.vertices).min(0).round(4), loc(c.vertices).max(0).round(4))
if __name__ == '__main__' and len(sys.argv) > 1:
    O = np.array([float(x) for x in sys.argv[1].split(',')]); out = []
    for n, y in (('Tibias', .19), ('Fibulas (péronés)', .19), ('Talus', 1), ('Calcanéus', 1), ('Naviculaire, cuboïde et cunéiformes', 1), ('Métatarsiens', 1)):
        for c in cote(n):
            v, f = c.vertices, c.faces
            if y < 1: k = (v[:, 1][f] < y + .03).all(1); c = trimesh.Trimesh(v, f[k], process=True)
            c = trimesh.Trimesh(*trimesh.remesh.subdivide_loop(c.vertices, c.faces, iterations=2 if n in ('Tibias', 'Fibulas (péronés)', 'Talus', 'Calcanéus') else 1), process=False)
            out.append(enc((loc(c.vertices) - O) * K, c.faces))
    json.dump(out, open(W + 'sain-cheville.json', 'w'), separators=(',', ':')); print(len(out), 'os', os.path.getsize(W + 'sain-cheville.json') // 1024, 'Ko')
