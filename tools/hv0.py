import pickle,numpy as np
from vox import *
D=pickle.load(open('hc0.pkl','rb')); K=[k for k in D if any(w in k for w in('atrium','ventric','valve','papill','ascending','arch','pulmonary_trunk'))]
A=np.concatenate([D[k][0] for k in K if 'arch' not in k]); h=.0005; o=A.min(0)-.003; n=np.ceil((A.max(0)+.003-o)/h).astype(int); print(n)
M={}
for k in K:
    v,t=D[k]; e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); _,c=np.unique(e,axis=0,return_counts=True)
    R=[inside(v,t,o,h,n,a) for a in range(3)]; m=(R[0].astype(int)+R[1]+R[2])>=2; M[k]=m; print(k,'ouverts',(c==1).sum(),'ml',[round(r.sum()*h**3*1e6,1) for r in R],round(m.sum()*h**3*1e6,1))
ks=list(M)
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        x=(M[a]&M[b]).sum()*h**3*1e6
        if x>.05: print('chevauche',a,b,round(x,2),'ml')
pickle.dump((o,h,n,M),open('hv0.pkl','wb'))
