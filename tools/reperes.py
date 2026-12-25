import json,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
def comps(e):
    v=np.array(e['v']).reshape(-1,3); f=np.array(e['i']).reshape(-1,3)
    u,inv=np.unique(np.round(v,5),axis=0,return_inverse=True); f=inv.ravel()[f]
    k,l=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(u),)*2),directed=False)
    return [q for q in (u[l==c] for c in range(k)) if len(q)>=12 and q[:,0].mean()>-.002]
def ends(q):
    c=q.mean(0); d=np.linalg.svd(q-c,full_matrices=False)[2][0]; t=(q-c)@d; return c+d*t.min(),c+d*t.max()
R=lambda p:[round(float(x),3) for x in p]; out={}
for s,sx in(('h','man'),('f','woman')):
    o={k:sum([comps(e) for e in L],[]) for k,L in json.load(open(f'lm{sx}.json')).items()}; r={}
    for key,mc,ph in(('m','Métacarpiens','Phalanges de la main'),('p','Métatarsiens','Phalanges du pied')):
        M=[np.array(ends(q)) for q in o[mc]]; P=[np.array(ends(q)) for q in o[ph]]; C=np.mean([p.mean(0) for p in P],0)
        M=[m if np.linalg.norm(m[1]-C)<np.linalg.norm(m[0]-C) else m[::-1] for m in M]  # base, tête
        left=list(range(len(P))); ch=[]
        for m in M: ch.append([m])
        for _ in range(3):  # rattache la phalange la plus proche du bout de chaque rayon
            D=sorted((min(np.linalg.norm(P[i][a]-c[-1][1]) for a in(0,1)),i,k) for k,c in enumerate(ch) for i in left); uk=set();ui=set()
            for d,i,k in D:
                if d<.016 and i not in ui and k not in uk:
                    p=P[i]; e=ch[k][-1][1]; ch[k].append(p if np.linalg.norm(p[0]-e)<np.linalg.norm(p[1]-e) else p[::-1]); ui.add(i);uk.add(k);left.remove(i)
        assert not left,(s,key,left,[len(c) for c in ch])
        # 1 = pouce / gros orteil : seul rayon à deux phalanges, puis dans l'ordre d'éloignement
        th=[c for c in ch if len(c)==3]; assert len(th)==1,[len(c) for c in ch]
        ot=sorted([c for c in ch if len(c)==4],key=lambda c:np.linalg.norm(c[0][1]-th[0][0][1])); ch=th+ot
        r[key]=[[R(c[0][0])]+[R(b[1]) for b in c] for c in ch]
    ul=ends(max(o['Ulna (cubitus)'],key=len)); r['c']=R(max(ul,key=lambda p:p[1]))
    r['o']=R(o['Globe oculaire'][0].mean(0)); r['n']=R(np.mean([q.mean(0) for q in o['Cartilages du nez']],0)*[0,1,1]); 
    e=np.mean([q.mean(0) for q in o['Osselets de l’oreille']],0); r['e']=R(e+[.03,-.004,-.004]); r['d']=R(np.mean([q.mean(0) for q in o['Dents']],0))
    r['t']=R(ends(o['Calcanéus'][0])[int(ends(o['Calcanéus'][0])[1][2]<ends(o['Calcanéus'][0])[0][2])]); r['k']=R(o['Talus'][0].mean(0)); out[s]=r
    for k,v in r.items(): print(s,k,v)
json.dump(out,open('lm.json','w'),separators=(',',':')); print(len(open('lm.json').read()))
