import pickle,json,numpy as np
from lib3 import *
D=pickle.load(open('hc0.pkl','rb'));DB=pickle.load(open('hc0b.pkl','rb'))
# nom | pièces | rôle | couleur (r = sang rouge, b = sang bleu)
P='''Oreillette droite|right_cardiac_atrium|Reçoit le sang bleu qui revient de tout le corps.|#5d78c4
Ventricule droit|right_ventricle|Envoie le sang vers les poumons.|#6a86d6
Oreillette gauche|left_cardiac_atrium|Reçoit le sang rouge qui revient des poumons.|#d8584c
Ventricule gauche|left_ventricle|La pompe principale : envoie le sang dans tout le corps.|#c8453f
Cloison entre les ventricules|interventricular_septum|Mur de muscle qui sépare le sang rouge du sang bleu.|#9a5bb0
Valve tricuspide|tricuspid_valve|Porte entre l’oreillette et le ventricule droits.|#f4e3b8
Valve mitrale|mitral_valve|Porte entre l’oreillette et le ventricule gauches.|#f4e3b8
Valve pulmonaire|pulmonary_valve|Porte de sortie vers les poumons.|#f4e3b8
Valve aortique|aortic_valve|Porte de sortie vers le corps.|#f4e3b8
Muscles papillaires|papillary_muscle_of_heart_ant,papillary_muscle_of_heart_antlat,papillary_muscle_of_heart_med,papillary_muscle_of_heart_pos,papillary_muscle_of_heart_posmed|Piliers qui retiennent les valves pendant le battement.|#e88f6a
Départ de l’aorte|ascending_aorta,aortic_arch|Sortie du sang rouge vers tout le corps.|#e8604f
Tronc pulmonaire|pulmonary_trunk,pulmonary_artery_L,pulmonary_artery_R|Emmène le sang bleu vers les poumons.|#7d97e0
Arrivée des veines caves|superior_vena_cava,inferior_vena_cava_a|Ramènent le sang bleu de tout le corps.|#4f69b4
Arrivée des veines pulmonaires|pulmonary_vein_L_inf,pulmonary_vein_L_sup,pulmonary_vein_R_inf,pulmonary_vein_R_sup|Ramènent le sang rouge des poumons.|#e07a6c'''
c1=[dec(r)[0] for r in load('coeur') if r['n']=='Cœur'][0]; t0=(c1.min(0)+c1.max(0))/2
h=np.concatenate([D[k][0] for k in('left_ventricle','right_ventricle','right_cardiac_atrium','left_cardiac_atrium')]); mv=t0-(h.min(0)+h.max(0))/2; print('decalage',mv);D0=D;D=DB
R=[]
for l in P.split('\n'):
    n,k,d,c=l.split('|'); V=[];Tt=[];o=0
    for x in k.split(','): v,t=D[x]; V.append(v+mv);Tt.append(t+o);o+=len(v)
    R.append(dict(n=n,g='cq',d=d,k=c,**enc(np.concatenate(V),np.concatenate(Tt))))
json.dump(R,open(W+'coeur-ouvert.json','w'),ensure_ascii=False,separators=(',',':'))
I=[x for x in json.load(open(W+'index.json')) if x['g']!='cq']+[dict(n=r['n'],g='cq',d=r['d'],f='coeur-ouvert') for r in R]
s=open(W+'index.json').read(); json.dump(I,open(W+'index.json','w'),ensure_ascii=False,separators=(',',':') if '", "' not in s[:200] else None)
lv=D['left_ventricle'][0]; m,tr=D['mitral_valve'][0].mean(0),D['tricuspid_valve'][0].mean(0); ap=lv[np.argmax(np.linalg.norm(lv-m,axis=1))]
q=np.cross(ap-m,tr-m); q/=np.linalg.norm(q); q*=np.sign(q[2]); A=np.concatenate([D[k][0] for k in D if k in P])+mv
for nm,nn in(('q',q),('f',np.array([0,.28,.96]))): 
    nn=nn/np.linalg.norm(nn); H=(h+mv)@nn; print(nm,nn.round(4),'coeur',H.min().round(4),H.max().round(4),'mitrale',((m+mv)@nn).round(4),'aort',((D['aortic_valve'][0].mean(0)+mv)@nn).round(4))
print('centre',t0)
