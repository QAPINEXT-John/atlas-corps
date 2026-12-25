from corps3 import *; import ctypes,cv2
from scipy import ndimage as nd
RL=ctypes.CDLL('./rast.so'); S_='/home/claude/dl/mhd/package/public/data/skins/'
def raster(t,uv,N):
    id_=np.full(N*N,-1,'i4'); bc=np.full((N*N,4),-9,'f4'); t=np.ascontiguousarray(t,'i4'); uv=np.ascontiguousarray(uv,'f4'); P=lambda a,ty:a.ctypes.data_as(ctypes.POINTER(ty)); RL.rast(N,len(t),P(t,ctypes.c_int),P(uv,ctypes.c_float),P(id_,ctypes.c_int),P(bc,ctypes.c_float)); k=np.where(id_>=0)[0]; return k,t[id_[k]],bc[k,:3]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def noise(P,f,seed):
    g=np.random.default_rng(seed).random((64,64,64)).astype('f4'); return nd.map_coordinates(g,(P*f%64).T,order=1,mode='grid-wrap')
def fbm(P,f,seed,o=4): return sum(noise(P+i*3.7,f*2**i,seed+i)/2**i for i in range(o))/sum(1/2**i for i in range(o))
def fill(img,m,it=24):
    """etend les couleurs hors des iles"""
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return img[tuple(i)]
SK_={'h':[.755,.575,.480],'f':[.800,.610,.520]}
UL={'h':[.86,.86,.84],'f':[.86,.84,.83]}
def nails(vo,vn,V,n0):
    nail=np.zeros(len(vo)); rel=np.zeros(len(vo)); J=lambda q:V[SK['joints'][q]].mean(0); kt=cKDTree(vo)
    for S in 'LR':
        for f,N_ in(('finger',5),('toe',5)):
            k1=J(SK['bones'][f'{f}2-1.{S}']['head']);k2=J(SK['bones'][f'{f}5-1.{S}']['head'])
            for i in range(1,N_+1):
                last=2 if (f=='toe' and i==1) else 3; B=SK['bones'][f'{f}{i}-{last}.{S}']; a=J(B['head']);b=J(B['tail']); x=b-a; l=np.linalg.norm(x); x/=l; ix=np.array(kt.query_ball_point((a+b)/2,l*1.1)); 
                if len(ix)<9: continue
                if f=='toe': dors=np.array([0,1.,0])
                else: s=k2-k1; dors=np.cross(x,s); dors/=np.linalg.norm(dors); dors*=np.sign(dors[1]) if i>1 else 1
                if f=='finger' and i==1: c=V[SK['joints'][SK['bones'][f'finger2-3.{S}']['tail']]].mean(0); s=(a+b)/2-c; dors=s-x*(s@x); dors/=np.linalg.norm(dors)
                dors=dors-x*(dors@x); dors/=np.linalg.norm(dors); side=np.cross(x,dors); q=vo[ix]-a; h=(q@x)/l; m=vn[ix]@dors>.45
                if not m.any(): continue
                y=q@side; tip=np.percentile(h[abs(y)<l*.4],99.7); hw=np.percentile(abs(y[m]),97)*.80; z0=tip-.64; ax_=np.clip(abs(y)/hw,0,1); base_=z0+.13*ax_**2.2; sd=np.minimum(np.minimum(h-base_,tip-.02-h)*l,hw-abs(y))
                nail[ix]=np.maximum(nail[ix],m*ss(-.00012,.00022,sd)*ss(.35,.5,vn[ix]@dors)); lun=(h-base_)*l; rel[ix]=np.where(m&(sd>0),np.clip(lun/.010,0,1),rel[ix])
    return nail,rel
def dessous(s,d,p,vo,arm,foot,hws):
    """distance signee au bord des sous-vetements (m), evaluee en tout point"""
    fem=s=='f'; tj=d['tj']; V0=d['vo'];P0=d['p']; cx=(tj['hiL'][0]+tj['hiR'][0])/2; x=p[:,0]-cx; y=p[:,1]
    crotch=(lambda k:P0[k][V0[k][:,1].argmin(),1])((abs(V0[:,0])<.002)&(d['arm']<.1)&(d['foot']<.1)); hip=(tj['hiL'][1]+tj['hiR'][1])/2; zf=ss(-.02,.02,p[:,2]+.02)
    if fem: top=hip+.052; sdc=np.minimum(top-y,(y-(crotch-.004+.66*np.maximum(0,abs(x)-.030)*(zf+(1-zf)*.60)))*.83); band=top-y
    else: top=hip+.080; sdc=np.minimum(top-y,y-(crotch-.075)); band=top-y
    if fem:
        k=d['nip']>.5; sp_=P0[(P0[:,2]>.05)&(abs(P0[:,0]-cx)<.03)&(abs(P0[:,1]-1.2)<.05)][:,0].mean(); nx=np.abs(P0[k][:,0]-sp_).mean(); ny=P0[k][:,1].mean(); xb=abs(p[:,0]-sp_); fr=ss(-.05,-.01,p[:,2])
        tf=ny+.006+.050*np.exp(-((xb-nx)/.043)**2)+.010*ss(.09,.15,xb); tb=ny-.016; top_=tf*fr+tb*(1-fr); bot=ny-.064+.010*(1-fr); b1=np.minimum((top_-y)*.8,y-bot); wd=.0072; sx=nx*(.95*fr+.80*(1-fr)); strap=np.minimum(wd-abs(xb-sx),y-(ny+.0)*fr-(ny-.05)*(1-fr)); strap=np.where(arm>.6,-.05,strap)
        up=np.maximum(b1,strap); h_=.0; sdc=np.where(y>1.05,up,sdc); band=np.where(y>1.05,np.where(strap>b1,.05,np.maximum(y-bot,0)),band)
    return np.where((arm>.35)&(y<1.33)|(hws>.3),-.05,sdc),band
def pores():
    L='/home/claude/dl/three/examples/models/gltf/LeePerrySmith/'; a=cv2.imread(L+'Infinite-Level_02_Disp_NoSmoothUV-4096.jpg',0).astype('f4')
    a=a[620:620+640,3330:3330+640]; a=a-cv2.GaussianBlur(a,(0,0),7); a=np.clip(a,-3*a.std(),3*a.std()); n=512; o=64
    w=np.ones((640,640),'f4'); r=ss(0,1,(np.arange(128)+.5)/128); q=a[:n,:n].copy()
    for ax in(0,1):   # raccord : fondu conservant le contraste
        b=a if ax==0 else np.concatenate([q,q2],1) if False else a
    f=lambda A:(lambda z:np.concatenate([(A[:128]*np.sqrt(r)[:,None]+A[n:n+128]*np.sqrt(1-r)[:,None]),A[128:n]]))(0)
    q=f(f(a).T).T; q=q-q.mean(); return q/q.std()
def paint(s,N=2048):
    o=pickle.load(open(f'c3_{s}.pkl','rb')); d=o['d']; em=o['em']; fem=s=='f'; rg=np.random.default_rng(5); sk=lin(np.array(SK_[s])); out={}
    # ---------- corps
    B=o['B']; k,ti,bc=raster(B['t'],B['u'],N); A=lambda X:np.einsum('ij,ij...->i...',bc,X[B['i']][ti].astype('f4')); p=A(d['p']);vo=A(d['vo']);vn=A(nrm(d['vo'],d['t'])); arm,hand,foot,hws,nip=[A(d[q]) for q in('arm','hand','foot','hws','nip')]
    t=cv2.imread(S_+('young_caucasian_female/textures/young_lightskinned_female_diffuse.png' if fem else 'young_caucasian_male/textures/young_lightskinned_male_diffuse.png'))[:,:,::-1]; t=lin(cv2.resize(t,(N,N),interpolation=cv2.INTER_CUBIC).astype('f4')/255).reshape(-1,3)[k]
    tor=(arm<.1)&(foot<.1)&(abs(p[:,1]-1.15)<.12); C=t/np.median(t[tor],0); C=np.clip(C,.08,2.0)**np.array([.62,.60,.60]); lu=C.mean(1)[:,None]; C=lu*(C/lu)**.45; C=C*sk
    f1=fbm(p,26,1);f2=fbm(p,140,9); C*=1+(f1-.5)[:,None]*np.array([.10,.24,.26])+(f2-.5)[:,None]*np.array([.06,.13,.14])
    red=lambda w,c=(1.02,.70,.66):C.__imul__(1+w[:,None]*(np.array(c)-1))
    red(.26*hand); red(.24*foot); 
    for q in('elL','elR'): red(.18*np.exp(-((p-np.array(d['tj'][q])-[0,0,-.03])**2/np.array([.035,.03,.035])**2).sum(1)))
    for q in('knL','knR'): red(.16*np.exp(-((p-np.array(d['tj'][q])-[0,0,.04])**2/np.array([.045,.045,.05])**2).sum(1)))
    if not fem: a_=ss(.16,.80,nip+(f2-.5)*.25)*.72; C=C*(1-a_[:,None])+lin(np.array([.60,.40,.345]))*(1+(f2-.5)[:,None]*.5)*a_[:,None]
    # grains de beaute, taches
    m=rg.choice(len(B['p']),70 if not fem else 45); kt=cKDTree(B['p'][m]); dd,i=kt.query(p); rr=np.where(rg.random(len(m))<.18,rg.uniform(.0010,.0016,len(m)),rg.uniform(.0004,.0009,len(m)))[i]; sp_=ss(1.15,.6,dd/rr); C=C*(1-sp_[:,None]*np.array([.45,.62,.66]))
    nl,rel=nails(vo,vn,d['V'],0); nc=lin(np.array([.90,.70,.64]))*(1-rel[:,None])**0; nc=nc*(1-ss(.18,.05,rel)[:,None]*np.array([-.02,-.16,-.16])); nc=np.where((rel>.93)[:,None],lin(np.array([.90,.84,.79])),nc); C=C*(1-nl[:,None]*.88)+nc*nl[:,None]*.88; edge=np.clip(1-abs(nl-.45)/.45,0,1)*(nl>0); C*=1-.25*edge[:,None]
    sdc,band=dessous(s,d,p,vo,arm,foot,hws); print(s,'ongles',int((nl>.5).sum()),'tissu',int((sdc>0).sum()))
    im=np.zeros((N*N,3),'f4'); im[k]=C; mk=np.zeros(N*N,bool); mk[k]=1; mk=mk.reshape(N,N); im=fill(im.reshape(N,N,3),mk); ax=np.zeros((N*N,3),'f4'); trim=((band>0)&(band<(.030 if not fem else .012))&(sdc>0)).astype('f4'); ax[k]=np.stack([np.clip(sdc/.02*.5+.5,0,1),np.clip(.42+.55*nl+.05*hand,0,1),trim],1); ax=fill(ax.reshape(N,N,3),mk); out['B']=(im,ax)
    # couleur du cou, pour raccorder la tete
    hb=p[:,1]-em[1]+.36*(p[:,2]-em[2]+.06)+.150; nk=(abs(hb)<.012)&(hws<.9)&(abs(p[:,0]-em[0])<.085); cn=np.median(C[nk],0); nz=(hws<.95)&(p[:,1]>em[1]-.24)&(abs(p[:,0]-em[0])<.13); NK=(cKDTree(p[nz]),C[nz]); print('cou',srgb(cn).round(3),'peau',srgb(np.median(C[tor],0)).round(3))
    # ---------- tete
    H=o['H']; k,ti,bc=raster(H['t'],H['u'],N); A=lambda X:np.einsum('ij,ij...->i...',bc,X[H['i']][ti].astype('f4')); p=A(o['hv']); r=p-em; sx=abs(r[:,0]); base_=sk*.35+cn*.65; hh=o0=r[:,1]+.36*(r[:,2]+.06)+.150
    C=np.tile(base_.astype('f4'),(len(p),1)); red=lambda w,c=(1.03,.66,.60):C.__imul__(1+w[:,None]*(np.array(c)-1))
    v=o['v']; g=lambda c,w:np.exp(-((np.stack([sx,p[:,1],p[:,2]],1)-np.array([abs(c[0]-em[0]),c[1],c[2]]))**2/np.array(w)**2).sum(1)); L68=[int(x) for x in open('/home/claude/dl/ict/README.md').read().split('Multi-PIE 68 point facial landmarks indices:')[1].split('\n')[2].split(',')]; assert len(L68)==68; Q=v[L68]
    nose=Q[30]; mth=Q[48:60].mean(0); chin=Q[8]; f1=fbm(p,30,2);f2=fbm(p,170,5);f3=fbm(p,700,7,2)
    face=ss(-.055,-.015,r[:,2])
    red(.42*g([em[0]+.040,nose[1]+.004,em[2]-.004],[.020,.018,.030])*(.7+.6*f1)); red(.45*g(nose,[.012,.012,.02])); red(.30*g([em[0]+.012,nose[1]-.004,nose[2]-.012],[.008,.008,.012])); red(.25*g(chin+[0,.012,0],[.018,.012,.02])); red(.16*g([em[0],em[1]+.018,em[2]+.014],[.012,.014,.02]))
    ear=Q[0]; red(.55*ss(.070,.082,sx)*ss(-.035,-.055,r[:,2])*ss(-.055,-.03,r[:,1])*ss(.035,.02,r[:,1]))
    C*=1+.06*(g([em[0],em[1]+.05,em[2]+.02],[.05,.022,.05]))[:,None]   # front plus clair
    for (cx,cy,cz),(w,c) in {(em[0]+.031,em[1]-.0125,em[2]+.012):(.42 if not fem else .30,(.90,.74,.78)),(em[0]+.030,em[1]+.012,em[2]+.012):(.45,(.92,.74,.72)),(em[0]+.014,em[1]-.004,em[2]+.008):(.35,(.88,.70,.70))}.items(): red(w*g([cx,cy,cz],[.016,.0062,.014] if cx-em[0]>.02 else [.005,.008,.014]),c)
    C*=1+(f1-.5)[:,None]*np.array([.12,.26,.28])+(f2-.5)[:,None]*np.array([.08,.17,.18])+(f3-.5)[:,None]*np.array([.05,.10,.10])
    # contours dans le plan de la texture : levres, yeux
    uvof=np.zeros((len(o['hv']),2)); uvof[H['i']]=H['u']; pix=lambda ids:np.stack([uvof[ids][:,0]*N,(1-uvof[ids][:,1])*N],1)
    from scipy.interpolate import splprep,splev
    def poly(P_,sm=0): P_=np.r_[P_,P_[:1]]; tck,_=splprep(P_.T,s=sm,per=1); return np.stack(splev(np.linspace(0,1,240),tck),1)
    def sdf(P_): m=np.zeros((N,N),'u1'); cv2.fillPoly(m,[np.round(P_*16).astype('i4')],255,cv2.LINE_AA,4); m=m>127; return (nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)).ravel()[k]
    px=np.linalg.norm(pix(L68)[48]-pix(L68)[54])/np.linalg.norm(Q[48]-Q[54]); lp=poly(pix(L68[48:60])); so=sdf(lp)/px; si=sdf(poly(pix(L68[60:68])))/px; print('px/mm',px/1000)
    lm=ss(-.0014,.0012,so+(f3-.5)*.0008); lc=lin(np.array([.66,.36,.34] if fem else [.62,.42,.375])); lt=lc*(1+(f2-.5)[:,None]*.4+(fbm(p*[3.2,.55,1],420,31,2)-.5)[:,None]*.35); a=lm[:,None]*(.80 if fem else .62); C=C*(1-a)+lt*a; C*=(1-.35*ss(-.0012,.0004,si)*lm)[:,None]
    ey=[]
    for a_,b_ in((36,42),(42,48)): e=sdf(poly(pix(L68[a_:b_])))/px; ey.append(e)
    e=np.maximum(*ey); mg=ss(-.0022,-.0002,e); red(.55*mg,(.92,.62,.60)); red(.8*ss(-.0004,.0008,e),(1.0,.60,.58))
    # cuir chevelu et barbe
    if not fem:
        J=ss(-.034,-.060,r[:,1]+.10*np.clip(.045-sx,0,1)*0)*ss(-.085,-.055,r[:,2])*ss(-.150,-.118,r[:,1]-.35*np.minimum(0,r[:,2]+.02)); J=np.maximum(J*ss(.018,.034,sx+.9*np.maximum(0,-(p[:,1]-mth[1]+.004))),ss(.0,.004,p[:,1]-Q[51][1]-.0005)*ss(.017,.012,p[:,1]-Q[51][1])*ss(.030,.022,sx)*face); J*=1-lm; st=np.maximum(noise(p,2300,40),noise(p+.7,1900,41)); C=C*(1-J[:,None]*(.12+.34*ss(.78,.93,st)[:,None])*np.array([.88,.86,.74]))
        out['J']=J
    m=np.where((H['p'][:,1]>em[1]-.11))[0]; m=rg.choice(m,22 if not fem else 60); dd,i=cKDTree(H['p'][m]).query(p); rr=(rg.uniform(.0004,.0009,len(m)))[i]; w=ss(1.2,.5,dd/rr)*(.75 if not fem else .40); C=C*(1-w[:,None]*np.array([.45,.62,.66]))
    j=np.where(hh<.05)[0]; dd,i=NK[0].query(p[j],k=3); w=ss(.05,.018,hh[j])[:,None]; C[j]=C[j]*(1-w)+NK[1][i].mean(1)*w
    im=np.zeros((N*N,3),'f4'); im[k]=C; mk=np.zeros(N*N,bool); mk[k]=1; mk=mk.reshape(N,N); im=fill(im.reshape(N,N,3),mk); tz=np.maximum(g(nose,[.016,.03,.03]),.7*g([em[0],em[1]+.045,em[2]+.02],[.035,.02,.04])); gl=np.clip(.42+.22*tz+.40*lm*(1 if fem else .6)+.30*ss(-.001,.0006,e),0,1); ax=np.zeros((N*N,3),'f4'); ax[k]=np.stack([np.zeros(len(k)),gl,lm*0+0],1); ax=fill(ax.reshape(N,N,3),mk); out['H']=(im,ax); out['Q']=Q; out['uv']=uvof
    return o,out
if __name__=='__main__':
    q=pores(); cv2.imwrite('pore.png',np.clip(128+q*38,0,255).astype('u1'))
    for s in 'hf':
        o,x=paint(s); pickle.dump(x,open(f'tx_{s}.pkl','wb'))
        cv2.imwrite(f'tx_{s}.png',np.hstack([cv2.resize((srgb(np.clip(x[z][0],0,1))*255).astype('u1')[:,:,::-1],(900,900),interpolation=cv2.INTER_AREA) for z in 'BH']))
    a=cv2.imread('tx_h.png');b=cv2.imread('tx_f.png'); cv2.imwrite('txa.png',np.vstack([a,b]))
