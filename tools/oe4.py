import pickle,json,numpy as np
from lib3 import *
E,R=pickle.load(open('oe.pkl','rb'));X=pickle.load(open('oe3.pkl','rb')); c=E['Sclera.l'][0]; c=(c.min(0)+c.max(0))/2
O=np.array([0,1.2,0]); unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def edges(t):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); s=np.sort(e,1); _,i,n=np.unique(s,axis=0,return_index=True,return_counts=True); return e[i[n==1]]
def shell(v,t,k):  # feuille -> paroi fermée
    n=len(v); b=edges(t); return np.concatenate([v,v*k]),np.concatenate([t,t[:,::-1]+n,np.stack([b[:,1],b[:,0],b[:,0]+n],1),np.stack([b[:,1],b[:,0]+n,b[:,1]+n],1)])
def tube(P,Ra,N=28):
    P=np.array(P,float); V=[];T=[]; u=np.array([0,1.,0])
    for i,p in enumerate(P):
        d=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); a=unit(np.cross(u,d)); b=np.cross(d,a)
        for j in range(N): w=j/N*2*np.pi; V.append(p+Ra[i]*(np.cos(w)*a+np.sin(w)*b))
    for i in range(len(P)-1):
        for j in range(N):
            q,r=i*N+j,i*N+(j+1)%N; T+=[[q,r,q+N],[r,r+N,q+N]]
    n=len(V); V+=[P[0],P[-1]]; m=(len(P)-1)*N
    for j in range(N): T+=[[n,(j+1)%N,j],[n+1,m+j,m+(j+1)%N]]
    return np.array(V),np.array(T)
e=lambda n:(E[n+'.l'][0]-c,E[n+'.l'][1])
# œil : unités du modèle, agrandi 4 fois
sv,st=e('Sclera'); scl=shell(sv,st,.915)
a,at=X['art'][0]-c,X['art'][1]; r=np.linalg.norm(a,axis=1); keep=(r[at]<.0136).all(1); at=at[keep]; a=unit(a)*(.00938+np.clip(r-.0124,-.0006,.0008)*.35)[:,None]
z=X['zon'][0].copy(); z[:,0]*=-1; zt=X['zon'][1][:,::-1]; lz=(z.min(0)+z.max(0))/2; l=e('Lens')[0]; lc=(l.min(0)+l.max(0))/2; z=z-lz; z=z+np.array([lc[0],lc[1],lz[2]-c[2]])
d=unit(np.array([-.0040,0,-.0088])); T0=[d*.0093,d*.0103,d*.0116,d*.0131,[-.0056,.0002,-.0161],[-.0072,.0016,-.0195],[-.0096,.0038,-.0228],[-.0125,.0064,-.0252]]; ner=tube(T0,[.0008,.0009,.0013,.0019,.002,.002,.002,.002])
vb,vt=e('Vitreous body'); vb=vb-vb.mean(0)*0; fo=unit(np.array([.003,-.0001,-.0094]))
rv,rt=e('Retina'); rr=np.linalg.norm(rv,axis=1); m=((unit(rv)@fo)>np.cos(.0021/.0095))&(rr<.0102); mt=rt[m[rt].all(1)]; ids=np.unique(mt); mp=-np.ones(len(rv),int); mp[ids]=range(len(ids)); mac=shell(rv[ids]*.9965,mp[mt],1.004); print('macula',len(ids),len(mt),'normales vers centre',np.mean(np.einsum('ij,ij->i',np.cross(rv[mt][:,1]-rv[mt][:,0],rv[mt][:,2]-rv[mt][:,0]),rv[mt].mean(1))<0))
EY=[('Cornée',[e('Cornea')],'La fenêtre transparente à l’avant de l’œil.','#bfe3f2',.38),
('Sclère',[scl],'Le blanc de l’œil : une coque solide.','#f1ece2',1),
('Iris',[e('Iris')],'La partie colorée, qui règle l’entrée de la lumière.','#8a5a34',1),
('Cristallin',[e('Lens')],'La lentille qui fait la mise au point.','#f6e6a8',1),
('Fibres du cristallin',[(z,zt)],'Des fils très fins qui tiennent le cristallin.','#ffffff',1),
('Corps ciliaire',[e('Anterior segment of eyeball')],'Un anneau de muscle qui change la forme du cristallin.','#b0523f',1),
('Choroïde',[e('Posterior segment of eyeball')],'La couche de vaisseaux qui nourrit la rétine.','#8c2f34',1),
('Rétine',[(rv,rt)],'La couche qui capte la lumière.','#f0a070',1),
('Macula',[mac],'La petite zone de la vision précise.','#ffd23f',1),
('Artère de la rétine',[(a,at)],'Nourrit l’intérieur de la rétine.','#d8262c',1),
('Départ du nerf optique',[ner],'Emmène l’image vers le cerveau.','#ffe08a',1),
('Humeur aqueuse',[e('Anterior chamber of eyeball')],'Le liquide clair à l’avant de l’œil.','#8fd0f0',.2),
('Corps vitré',[(vb,vt)],'Le gel transparent qui remplit l’œil.','#cfe4ee',.12)]
kc=R['kidney_capsule_L'][0]; k0=(kc.min(0)+kc.max(0))/2
g=lambda *P:[(R[n][0]-k0,R[n][1]) for n in R if any(n.startswith(p) for p in P) and 'right' not in n]
def dedans(L,mm):
    o=[]
    for v,t in L:
        n=np.zeros_like(v); f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        for k in range(3): np.add.at(n,t[:,k],f)
        o.append((v-n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-15)*mm*1e-3,t))
    return o
def crop(L,f): return [(v,t[f(v+k0)[t].all(1)]) for v,t in L]
KI=[('Capsule du rein',g('kidney_capsule'),'Une enveloppe fine et solide.','#d9a08c',1),
('Cortex du rein',dedans(g('outer_cortex'),.15),'La couche externe, où le sang est filtré.','#b5493f',1),
('Colonnes du rein',dedans(g('renal_column'),.3),'Du cortex qui descend entre les pyramides.','#c76a55',1),
('Pyramides du rein',dedans(g('renal_pyramid'),.6),'Des cônes qui concentrent l’urine.','#8e2f45',1),
('Sinus du rein',g('hilum_of'),'Le creux central, où passent les vaisseaux.','#f0d08a',1),
('Calices du rein',g('minor_calyx','major_calyx'),'Des entonnoirs qui recueillent l’urine.','#ffe07a',1),
('Bassinet',g('renal_pelvis'),'Le réservoir où l’urine se rassemble.','#ffd23f',1),
('Départ de l’uretère',crop(g('left_ureter'),lambda v:v[:,1]>.165),'Le tuyau qui descend vers la vessie.','#f4c95a',1),
('Arrivée de l’artère rénale',g('left_renal_artery'),'Amène le sang à filtrer.','#e8463a',1),
('Départ de la veine rénale',crop(g('left_renal_vein'),lambda v:v[:,0]>.012),'Ramène le sang nettoyé.','#4f7fe0',1)]
I=[x for x in json.load(open(W+'index.json')) if x['g'] not in('ce','cr')]
for fn,gr,L,S in(('oeil-ouvert','ce',EY,4),('rein-ouvert','cr',KI,1)):
    Q=[]
    for n,ps,ds,col,al in L:
        V=[];Tt=[];o=0
        for v,t in ps: 
            u=np.unique(t); mp=np.zeros(len(v),int); mp[u]=range(len(u)); V.append(v[u]*S+O);Tt.append(mp[t]+o);o+=len(u)
        assert n not in[x['n'] for x in I],n
        r_=dict(n=n,g=gr,d=ds,k=col,**enc(np.concatenate(V),np.concatenate(Tt))); 
        if al<1:r_['a']=al
        Q.append(r_); print(n,sum(map(len,Tt)),np.concatenate(V).min(0).round(3),np.concatenate(V).max(0).round(3))
    json.dump(Q,open(W+fn+'.json','w'),ensure_ascii=False,separators=(',',':')); I+=[dict(n=r_['n'],g=gr,d=r_['d'],f=fn) for r_ in Q]
json.dump(I,open(W+'index.json','w'),ensure_ascii=False)
u,s,w=np.linalg.svd(kc-k0,full_matrices=False); print('axes rein\n',w.round(3)); 
hv=R['hilum_of_kidney_L'][0]-k0; print('hile',hv.mean(0).round(4),'artere',R['left_renal_artery'][0].mean(0)-k0,'bassinet',R['renal_pelvis_L'][0].mean(0)-k0)
