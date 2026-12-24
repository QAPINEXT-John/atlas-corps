import pickle,numpy as np
from vox import *
O=pickle.load(open('od.pkl','rb')); v,t=O['Lower first molar tooth.l']
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
e=np.concatenate([t[:,[0,1]],t[:,[1,2]]]); k_,l_=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False)
b_=max(range(k_),key=lambda i:np.ptp(v[l_==i],0).prod()); u_=np.where(l_==b_)[0]; m_=-np.ones(len(v),int); m_[u_]=range(len(u_)); t=m_[t[l_[t[:,0]]==b_]]; v=v[u_]; print('exterieur',len(t))
c=(v.min(0)+v.max(0))/2; v=(v-c)*1000
# redresser : axe long = y, racines côte à côte = x, joue vers langue = z
u,s,w=np.linalg.svd(v-v.mean(0),full_matrices=False); y=w[0]*np.sign(w[0][1]); lo=v[(v-v.mean(0))@y<np.percentile((v-v.mean(0))@y,12)]
a=np.linalg.svd(lo-lo.mean(0),full_matrices=False)[2][0]; x=a-y*(a@y); x/=np.linalg.norm(x); x*=-np.sign(x[2]); z=np.cross(x,y); v=np.stack([v@x,v@y,v@z],1); v-=(v.min(0)+v.max(0))/2; print('taille mm',np.ptp(v,0).round(1))
h=.12; top,ap=v[:,1].max(),v[:,1].min(); yC=top-7.6; yB=yC-1.8; bot=ap-5.5; HX=10.5; HZ=7.2; o=np.array([-HX-1,bot-1.2,-HZ-3.5]); n=np.ceil((np.array([HX+1,top+1,HZ+3.5])-o)/h).astype(int)
Tt=inside(v,t,o,h,n); Tt=nd.binary_fill_holes(nd.binary_opening(Tt)); X,Y,Z=[o[i]+h*np.arange(n[i]) for i in range(3)]; yy=Y[None,:,None]
di=nd.distance_transform_edt(Tt)*h; do=nd.distance_transform_edt(~Tt)*h
th=2.1*np.clip((yy-yC)/4.5,0,1)**.6; em=Tt&(yy>yC)&(di<th)
pu=Tt&(di>3.05)&(yy>yC-3.3)&(yy<top-4.8)
cen=[]
for j in range(n[1]):
    if Y[j]>yC-1.5 or Y[j]<ap+.35: continue
    S=Tt[:,j,:]; L,k=nd.label(S)
    for i in range(1,k+1):
        M=L==i
        if M.sum()<12: continue
        d=nd.distance_transform_edt(M)*h; r=d.max(); 
        # deux racines encore soudées : deux maxima
        I=np.argwhere(M); xm=(I[:,0].min()+I[:,0].max())/2; parts=[M] if np.ptp(I[:,0])*h<6 else [M&(np.arange(n[0])[:,None]<xm),M&(np.arange(n[0])[:,None]>=xm)]
        for Q in parts:
            dq=np.where(Q,d,0); rq=dq.max(); q=dq>rq-max(.28,rq*.27); pu[:,j,:]|=q; m=nd.center_of_mass(q); cen.append((o[0]+h*m[0],Y[j],o[2]+h*m[1]))
pu=nd.gaussian_filter(pu.astype('f4'),1.6)>.42; L,k=nd.label(pu); pu=L==(1+np.argmax(nd.sum(pu,L,range(1,k+1)))); pu&=di>.3
ce=Tt&(yy<yC)&(di<.32)&~pu; de=Tt&~em&~pu&~ce
li=~Tt&(do<.4)&(yy<yC-.6)
zz=Z[None,None,:]; xx=X[:,None,None]; prof=np.clip((yy-bot)/3,0,1)**.5
blk=(np.abs(xx)<HX)&(yy>bot)
os_=blk&(np.abs(zz)<HZ*prof*np.where(yy>yB-3,1-.35*np.clip((yy-yB+3)/3,0,1)**2,1))&(yy<yB+.25*np.sin(xx*.6))&~Tt&~li
gt=yC+1.1-.5*np.clip(do,0,3.2); zg=HZ*prof+1.6-3.2*np.clip((yy-yB+3)/5,0,1)**2
gu=blk&(yy>yB-7)&(yy<gt)&(np.abs(zz)<np.maximum(zg,0))&~Tt&~li&~os_
gu|=blk&(yy>=yB-.1)&(yy<gt)&(do<1.5)&~Tt&~li&~os_
R={}
for k,m,T,s in(('Émail',em,12000,.8),('Dentine',de,20000,.8),('Pulpe',pu,8000,.8),('Cément',ce,14000,.6),('Ligament de la dent',li,16000,.6),('Os de la mâchoire',os_,14000,1),('Gencive',gu,8000,1.2)):
    q=surf(m,o,h,1.0,{'Pulpe':.8,'Ligament de la dent':.6,'Cément':.55,'Dentine':.72,'Émail':.68}.get(k,.62)); q=deci(*q,T); R[k]=q; print(k,int(m.sum()*h**3),'mm3',len(q[1]))
C=np.array(cen); C=C[np.argsort(C[:,1])]; ny=ap-2.6; tr=lambda dz,r:[tube(spline([[-HX-.8,ny,dz],[-4,ny+.2,dz],[4,ny-.1,dz],[HX+.8,ny,dz]]),r)]
def pulpe(dx,dz,r):
    out=[]
    for sg in(-1,1):
        Q=C[(np.sign(C[:,0])==sg)]; Q=Q[::8]; bs=np.array([Q[0][0]*.7,ny,dz*3]); P=np.vstack([bs,Q[0]-[0,1.2,0],Q+[dx,0,dz],[Q[-1][0]*.6+dx,yC+.2,dz],[Q[-1][0]*.25+dx,yC+1.3,dz*2]]); out.append(tube(spline(P,70),np.linspace(r*1.15,r*.6,70),10))
    return out
R['Nerf de la dent']=[*tr(.55,.62),*pulpe(.12,.13,.17)]; R['Vaisseaux de la dent']=[*tr(-.75,.5),*pulpe(-.13,-.12,.15)]
pickle.dump((R,dict(top=top,ap=ap,yC=yC,bot=bot)),open('dent.pkl','wb')); print(top,ap,yC,bot)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L=np.zeros(Tt.shape,int); 
for i,m in enumerate((os_,gu,li,ce,de,em,pu),1): L[m]=i
f,a=plt.subplots(1,3,figsize=(18,9)); K=n[2]//2
for q,e in zip(a,(L[:,:,K].T,L[n[0]//2-25,:,:],L[:,:,K+12].T)): q.imshow(e,origin='lower',cmap='tab10',vmin=0,vmax=9)
plt.tight_layout(); plt.savefig('dent.png',dpi=50)
