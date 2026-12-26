#!/usr/bin/env python3
"""Appendice de la femme : absent du modèle d'origine. Tube simple, ajouté au bas du cæcum (tracé approximatif)."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import load, dec, enc, W
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree as KD
C = np.array([[-.0945, .905, .014], [-.092, .892, .013], [-.085, .879, .008], [-.0755, .870, .001], [-.0665, .8655, -.008], [-.0605, .858, -.016], [-.0615, .848, -.021]])
u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S = CubicSpline(u, C); n, m = 46, 14; t = np.linspace(0, u[-1], n); P = S(t); T = S(t, 1); T /= np.linalg.norm(T, axis=1)[:, None]
e = np.array([0, 0, 1.]); V = []; F = []
for i in range(n):
    e = e - T[i]*(e @ T[i]); e /= np.linalg.norm(e); b = np.cross(T[i], e); k = i/(n-1); r = (.0034 - .0006*k)*(1 + .05*np.sin(k*31))*np.sqrt(max(0, 1 - max(0, (k - .95)/.05)**2)) + 1e-5
    for j in range(m): a = 2*np.pi*j/m; V.append(P[i] + r*(np.cos(a)*e + np.sin(a)*b))
for i in range(n-1):
    for j in range(m): a = i*m+j; b = i*m+(j+1) % m; F += [[a, b, b+m], [a, b+m, a+m]]
V = np.array(V); F = np.array(F); L = [d for d in load('femme-organes') if d['n'] != 'Appendice']; c = dec(next(d for d in L if d['n'] == 'Côlon et rectum'))[0]
h = next(d for d in load('organes') if d['n'] == 'Appendice'); print('longueur mm', round(u[-1]*1e3), 'bout au côlon mm', (KD(c).query(P[[0, 10, 20, 30, 45]])[0]*1e3).round(1))
f = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); o = V[F].mean(1) - np.repeat((P[:-1]+P[1:])/2, 2*m, 0)
if ((f*o).sum(1) > 0).mean() < .5: F = F[:, ::-1]
L.insert([d['n'] for d in L].index('Côlon et rectum')+1, dict(n='Appendice', g='o2', d=h['d'], k=h['k'], x=1, z='f', **enc(V, F))); json.dump(L, open(W+'femme-organes.json', 'w'), ensure_ascii=False, separators=(',', ':'))
s = open(W+'index.json', encoding='utf-8').read(); I = [x for x in json.loads(s) if not (x['n'] == 'Appendice' and x.get('z') == 'f')]; i = max(k for k, x in enumerate(I) if x['n'] == 'Côlon et rectum'); I.insert(i+1, dict(n='Appendice', g='o2', d=h['d'], z='f', f='organes'))
json.dump(I, open(W+'index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':') if '", "' not in s[:200] else None); print(len(I))
