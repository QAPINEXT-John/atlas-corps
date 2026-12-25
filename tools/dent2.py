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
a=np.linalg.svd(lo-lo.mean(0),full_matrices=False)[2][0]; x=a-y*(a@y); x/=np.linalg.norm(x); x*=-np.sign(x[2]); z=np.cross(x,y); v=np.stack([v@x,v@y,v@z],1); v-=(v.min(0)+v.max(0))/2
yl=v[:,1].min(); q_=v[(v[:,1]<yl+7.5)&(v[:,1]>yl+2)]; g_=q_[q_[:,0]<0].mean(0); d_=q_[q_[:,0]>0].mean(0); w_=np.arctan2(d_[2]-g_[2],d_[0]-g_[0]); cw,sw=np.cos(w_),np.sin(w_)
v=np.stack([v[:,0]*cw+v[:,2]*sw,v[:,1],-v[:,0]*sw+v[:,2]*cw],1); v[:,2]-=(-g_[0]*sw+g_[2]*cw); print('racines',g_.round(1),d_.round(1)); v[:,[0,1]]-=((v.min(0)+v.max(0))/2)[[0,1]]; print('taille mm',np.ptp(v,0).round(1))
h=.12; top,ap=v[:,1].max(),v[:,1].min(); yC=top-7.6; yB=yC-1.8; bot=ap-5.5; HX=10.5; HZ=7.2; o=np.array([-HX-1,bot-1.2,-HZ-3.5]); n=np.ceil((np.array([HX+1,top+1,HZ+3.5])-o)/h).astype(int)
Tt=inside(v,t,o,h,n); Tt=nd.binary_fill_holes(nd.binary_opening(Tt)); X,Y,Z=[o[i]+h*np.arange(n[i]) for i in range(3)]; yy=Y[None,:,None]
di=nd.distance_transform_edt(Tt)*h; do=nd.distance_transform_edt(~Tt)*h
th=2.1*np.clip((yy-yC)/4.5,0,1)**.6; em=Tt&(yy>yC)&(di<th)
pu=Tt&(di>3.05-.25*np.clip(yC-yy,0,3))&(yy>yC-4.2)&(yy<top-4.8)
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
pm=pu.copy(); pu=nd.binary_closing(np.pad(pu,14),nd.generate_binary_structure(3,1),iterations=11)[14:-14,14:-14,14:-14]&(di>.5)
g1=nd.gaussian_filter(pu.astype('f4'),4.5)>.46; g2=nd.gaussian_filter(pu.astype('f4'),1.4)>.42; bas=np.clip((yy-(yC-4.5))/1.5,0,1); pu=np.where(bas>.5,g1,g2)|(nd.gaussian_filter(pm.astype('f4'),1.4)>.5); L,k=nd.label(pu); pu=L==(1+np.argmax(nd.sum(pu,L,range(1,k+1)))); pu&=di>.3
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
from skimage.graph import route_through_array
dp=nd.distance_transform_edt(pu)*h; cost=np.where(pu,1/(dp+.05)**2*(1+8*np.clip(zz-.1,0,3)),1e4); J=lambda p:tuple(np.round((np.array(p)-o)/h).astype(int)); ny=ap-2.6
ch=np.argwhere(pu&(np.abs(yy-(top-5.6))<.3)); cz=o[2]+h*ch[:,2].mean(); cx=o[0]+h*ch[:,0].mean()
def chemin(sg):
    m=pu&((xx<0) if sg<0 else (xx>0)); w=np.argwhere(m); b=w[w[:,1]==w[:,1].min()].mean(0).round().astype(int); b=w[np.argmin(np.abs(w-b).sum(1))]; e=ch[np.argmin(np.abs(o[0]+h*ch[:,0]-(cx+sg*1.1))+np.abs(o[2]+h*ch[:,2]+.4))]
    P=np.array(route_through_array(cost,b,e,fully_connected=True)[0])*h+o; Q=nd.gaussian_filter1d(P,6,axis=0,mode='nearest')[::6]*[1,1,1]; Q[:,2]=np.minimum(Q[:,2],.2); return Q
NE=[];VA=[]
for sg in(-1,1):
    P=chemin(sg); print('canal',P[0].round(1),P[-1].round(1),'z',P[:,2].min().round(1),P[:,2].max().round(1))
    # écart limité à la place disponible dans le canal
    r=nd.map_coordinates(dp,((P-o)/h).T,order=1); of=np.clip(r-.12,.05,.32)[:,None]*np.array([1,0,0]); ra=np.clip(r*.42,.07,.2)
    for L_,k_,dy in((NE,1,0),(VA,-1,-1.25)):
        Q=np.vstack([[P[0][0]*.8,ny+dy,-.6],P[0]-[0,1.0,.1],P+k_*of]); L_.append(tube(spline(Q[np.r_[True,np.linalg.norm(np.diff(Q,axis=0),axis=1)>1e-4]],90),np.interp(np.linspace(0,1,90),np.linspace(0,1,len(ra)+2),np.r_[.2,.14,ra]),10))
tr=lambda y,r:tube(spline([[-HX+.1,y,-.6],[-4,y+.2,-.6],[4,y-.1,-.6],[HX-.1,y,-.6]]),r)
R['Nerf de la dent']=[tr(ny,.6),*NE]; R['Vaisseaux de la dent']=[tr(ny-1.25,.5),*VA]
pickle.dump((R,dict(top=top,ap=ap,yC=yC,bot=bot)),open('dent.pkl','wb')); print(top,ap,yC,bot)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L=np.zeros(Tt.shape,int); 
for i,m in enumerate((os_,gu,li,ce,de,em,pu),1): L[m]=i
f,a=plt.subplots(1,3,figsize=(18,9)); K=n[2]//2
for q,e in zip(a,(L[:,:,K].T,L[n[0]//2-25,:,:],L[:,:,K+12].T)): q.imshow(e,origin='lower',cmap='tab10',vmin=0,vmax=9)
plt.tight_layout(); plt.savefig('dent.png',dpi=50)
