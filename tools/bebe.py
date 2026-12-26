#!/usr/bin/env python3
"""Bébé simplifié, tête en bas (formes fondues ensemble) -> www/bebe.json. Vu de profil : visage et genoux vers -x, dos vers +x, y vers le haut."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import enc
from skimage import measure
n = 150; lo = np.array([-.62, -1.0, -.5]); hi = np.array([.55, .86, .5]); st = (hi - lo).max() / n
ax = [np.arange(lo[i], hi[i] + st, st) for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
def ell(c, r, rz=0):
    q = P - np.array(c); a, b = np.cos(rz), np.sin(rz); q = np.stack([q[..., 0]*a + q[..., 1]*b, -q[..., 0]*b + q[..., 1]*a, q[..., 2]], -1) / np.array(r)
    k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def cap(a, b, r0, r1):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None]*d, axis=-1) - (r0 + (r1 - r0)*t)
def su(a, b, k): h = np.clip(.5 + .5*(b - a)/k, 0, 1); return b*(1 - h) + a*h - k*h*(1 - h)
f = ell([.06, -.58, 0], [.315, .345, .27])                      # crâne
f = su(f, ell([-.12, -.47, 0], [.17, .17, .17]), .10)           # visage
f = su(f, ell([-.285, -.475, 0], [.035, .032, .032]), .03)      # nez
f = su(f, ell([-.225, -.375, 0], [.05, .04, .07]), .05)         # menton
for y in (-.415, -.44): f = su(f, ell([-.262, y, 0], [.022, .014, .045]), .015)
f = su(f, cap([.10, -.30, 0], [.14, -.12, 0], .13, .16), .10)   # nuque
f = su(f, ell([.13, .02, 0], [.225, .30, .235]), .10)           # buste
f = su(f, ell([.09, .34, 0], [.25, .27, .225]), .12)            # ventre, fesses
g = None
for s in (-1, 1):
    f = su(f, ell([.05, -.53, .262*s], [.05, .07, .025], .3), .02)                                   # oreille
    f = su(f, cap([.04, .46, .13*s], [-.30, .20, .165*s], .125, .085), .06)                          # cuisse
    f = su(f, cap([-.30, .20, .165*s], [-.16, .56, .07*s], .082, .055), .035)                         # jambe
    f = su(f, cap([-.15, .585, .07*s], [-.31, .655, .10*s], .05, .038), .035)                         # pied
    f = su(f, cap([.08, -.14, .20*s], [-.12, .06, .255*s], .078, .062), .05)                          # bras
    f = su(f, cap([-.12, .06, .255*s], [-.27, -.20, .13*s], .058, .044), .03)                         # avant-bras
    f = su(f, ell([-.285, -.245, .115*s], [.052, .06, .045]), .02)                                    # main
    e = ell([-.262, -.515, .085*s], [.03, .008, .035]); f = np.maximum(f, -e + .0)                    # paupière
v, t, _, _ = measure.marching_cubes(f, 0, spacing=(st,)*3, step_size=2); v += lo; t = t[:, ::-1] if False else t
a = v[t]; vol = np.einsum('ij,ij->', a[:, 0], np.cross(a[:, 1], a[:, 2])); t = t if vol > 0 else t[:, ::-1]
v -= (v.max(0) + v.min(0)) / 2; v /= np.abs(v[:, 1]).max()
json.dump([dict(n='Bébé', **enc(v, t))], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../www/bebe.json'), 'w'), separators=(',', ':')); print(len(v), v.min(0), v.max(0))
