import pickle,numpy as np,sys
from vox import *
from lib3 import dec,load
O=pickle.load(open('qx.pkl','rb')); X=lambda k:next(O[q] for q in O if q.split(':',1)[1]==k); mt=lambda f:[O[q] for q in O if f(q.split(':',1)[1])]
def J(L): 
    V=[];T=[];o=0
    for v,t in L: V.append(v);T.append(t+o);o+=len(v)
    return np.concatenate(V),np.concatenate(T)
def bouche(m):
    v,t=m; e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); q=np.sort(e,1); _,i,c=np.unique(q,axis=0,return_index=True,return_counts=True); b=e[i[c==1]]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    k,l=cc(coo_matrix((np.ones(len(b)),(b[:,0],b[:,1])),shape=(len(v),)*2),directed=False); V=[v];T=[t];n=len(v)
    for j in np.unique(l[b[:,0]]):
        z=b[l[b[:,0]]==j]; p=v[np.unique(z)].mean(0); V.append(p[None]); T.append(np.stack([z[:,1],z[:,0],np.full(len(z),n)],1)); n+=1; print('  trou',len(z),p.round(3))
    return np.concatenate(V),np.concatenate(T)
class G:
    def __init__(s,lo,hi,h): s.h=h; s.o=np.array(lo,float); s.n=np.ceil((np.array(hi)-s.o)/h).astype(int); s.X,s.Y,s.Z=np.meshgrid(*[s.o[i]+h*np.arange(s.n[i]) for i in range(3)],indexing='ij',sparse=True)
    def vx(s,m,maj=False):
        v,t=m
        if maj: r=sum(inside(v,t,s.o,s.h,s.n,a).astype(int) for a in range(3))>=2
        else: r=inside(v,t,s.o,s.h,s.n,1)
        return r
    def D(s,m): return nd.distance_transform_edt(~m)*s.h*1000
    def S(s,m,T,sg=1.0,lv=.6): return deci(*surf(m,s.o,s.h,sg,lv),T)
def big(m):
    L,k=nd.label(m); return L==1+np.argmax(nd.sum(m,L,range(1,k+1))) if k else m
def view(P,M,g,pl,name):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    L=np.zeros(g.n,np.uint8)
    for i,(k,m) in enumerate(M.items(),1): L[m]=i
    f,a=plt.subplots(1,len(pl),figsize=(7*len(pl),7))
    for x,(ax,c) in zip(np.atleast_1d(a),pl):
        i=int((c-g.o[ax])/g.h); x.imshow(np.take(L,i,ax).T if ax!=0 else L[i],origin='lower',cmap='tab20',vmin=0,vmax=19,interpolation='nearest'); x.set_title(f'{"xyz"[ax]}={c}')
    plt.tight_layout(); plt.savefig(name,dpi=45); print(name,{i:k for i,k in enumerate(M,1)})
def genou():
    g=G([.024,.365,-.075],[.132,.545,.050],.0006); A={r['n']:dec(r) for r in load('articulations')}
    c=np.array([.076,.44,-.02]); cr=((g.X-c[0])/.05)**4+((g.Z-c[2])/.055)**4<1; cr=cr&(g.Y>.378)&(g.Y<.53)
    F,Ti,Pa,Fi=[g.vx(X(k+'.l'))&cr for k in('Femur','Tibia','Patella','Fibula')]; Ti&=~F; 
    left=lambda n:(lambda v,t:(v,t[v[t].mean(1)[:,0]>0]))(*A[n])
    mi,me=left('Ménisque médial'),left('Ménisque latéral'); Mi=g.vx(mi)&~F&~Ti; Me=g.vx(me)&~F&~Ti
    dF,dT,dP=g.D(F),g.D(Ti),g.D(Pa); os_=F|Ti|Pa|Fi; near=np.minimum(np.minimum(dT,dP),np.minimum(g.D(Mi),g.D(Me)))
    ca=~os_&~Mi&~Me&(((dF<2.3)&(near<11)&(g.Y>.418))|((dT<2.2)&(dF<9)&(g.Y>.424))|((dP<2.4)&(dF<11)))
    ca&=(g.D(F)<2.3)|(g.D(Ti)<2.2)|(g.D(Pa)<2.4)
    pv=X('Patella.l')[0]; bas=pv[pv[:,1]<np.percentile(pv[:,1],8)].mean(0); haut=pv[pv[:,1]>np.percentile(pv[:,1],92)].mean(0)
    tv=X('Tibia.l')[0]; q=tv[(tv[:,1]<.405)&(tv[:,1]>.385)]; tub=q[np.argmax(q[:,2])]; print('rotule',bas.round(4),haut.round(4),'tuberosite',tub.round(4))
    def ruban(P,w,e):
        v,t=tube(spline(P,40),1.0,20); Q=spline(P,40); 
        for i in range(40): s=v[i*20:(i+1)*20]-Q[i]; s=s/np.linalg.norm(s,axis=1,keepdims=True); v[i*20:(i+1)*20]=Q[i]+np.stack([s[:,0]*w,s[:,1]*e,s[:,2]*e],1)
        v[-2]=Q[0];v[-1]=Q[-1]; return v,t
    tr=ruban([bas+[0,.004,.004],(bas+tub)/2+[0,0,.004],tub+[0,-.004,.001]],.013,.0025); tq=ruban([haut+[0,-.003,.002],haut+[0,.02,.006],haut+[0,.055,.012]],.017,.0033)
    M={'Bas du fémur':F,'Haut du tibia':Ti,'Rotule':Pa,'Haut de la fibula':Fi,'cart':ca,'mi':Mi,'me':Me}
    view(0,M,g,[(0,.055),(0,.076),(0,.095),(2,-.03)],'q_genou.png')
    osd=g.D(os_)<.7; li=lambda m,T:[g.S(big(g.vx(m)&~osd),T,.7,.5)]
    bl=nd.binary_closing(np.pad(F|Ti|Mi,24),nd.generate_binary_structure(3,1),iterations=20)[24:-24,24:-24,24:-24]|os_; db=g.D(bl); zc=-.022
    lmi=~bl&(db<3.4)&(db>.6)&(g.X<.055)&(g.Y>.386)&(g.Y<.460)&(np.abs(g.Z-zc)<.0062); lmi=big(lmi); print('ligament interne',lmi.sum()*g.h**3*1e6)
    P={'Bas du fémur':[g.S(F,16000)],'Haut du tibia':[g.S(Ti,14000)],'Rotule du genou':[g.S(Pa,4000)],'Haut de la fibula':[g.S(Fi,3000)],'Cartilage du genou':[g.S(ca,22000,.8,.5)],'Ménisque interne':[mi],'Ménisque externe':[me],'Croisé avant':li(left('Ligament croisé antérieur'),2500),'Croisé arrière':li(left('Ligament croisé postérieur'),2500),'Ligament interne du genou':[g.S(lmi,4000,1.,.5)],'Ligament externe du genou':[left('Ligament collatéral latéral du genou')],'Graisse sous la rotule':[left('Coussinet graisseux du genou')],'Tendon de la rotule':[tr],'Tendon du quadriceps':[tq]}
    return P,c+[0,.012,0],1.0
def poumon():
    lb={'Lobe supérieur droit':'Superior lobe of right lung','Lobe moyen droit':'Middle lobe of right lung','Lobe inférieur droit':'Inferior lobe of right lung','Lobe supérieur gauche':'Superior lobe of left lung','Lobe inférieur gauche':'Inferior lobe of left lung'}
    g=G([-.135,1.16,-.088],[.135,1.436,.106],.0012); M={k:g.vx(X(v),True) for k,v in lb.items()}; vu=np.zeros(g.n,bool); P={}
    for k in M: m=M[k]&~vu; m=nd.binary_opening(m); m=big(m); M[k]=m; vu|=g.D(m)<1.4; print(k,round(m.sum()*g.h**3*1e6),'ml')
    view(0,M,g,[(2,0.),(2,-.02),(1,1.3),(0,.07)],'q_poumon.png')
    for k in M: P[k]=[g.S(M[k],9000,1.1,.55)]
    Tr=X('Trachea'); P['Arbre des bronches']=mt(lambda n:'bronchus' in n.lower()); P['Bas de la trachée']=[(Tr[0],Tr[1][(Tr[0][Tr[1]][:,:,1]<1.425).all(1)])]
    P['Artères dans les poumons']=mt(lambda n:'rtery of' in n and 'lung' in n)+[X('Left pulmonary artery'),X('Right pulmonary artery'),X('Bifurcation of pulmonary trunk')]
    P['Veines dans les poumons']=mt(lambda n:'vein of' in n and 'lung' in n)+mt(lambda n:'pulmonary vein' in n)
    return P,np.array([0,1.3,.005]),.55
def cerveau():
    g=G([-.076,1.535,-.106],[.076,1.706,.088],.0008); C={r['n']:dec(r) for r in load('cerveau')}
    W=g.vx(X('White matter of telencephalon.l'))|g.vx(X('White matter of telencephalon.r')); f=lambda n:g.vx(C[n],True)
    deep={n:f(n) for n in('Corps calleux','Thalamus','Hypothalamus','Hippocampe','Amygdale','Noyau caudé','Putamen','Globus pallidus','Fornix et corps mamillaires','Ventricules latéraux','Troisième ventricule','Quatrième ventricule','Cervelet')}
    tr=np.zeros(g.n,bool)
    for n in('Medulla oblongata','Pons','Midbrain'):
        for s in 'lr': tr|=g.vx(X(f'{n}.{s}'),True)
    pickle.dump((g.o,g.h,g.n,W,deep,tr),open('cerv.pkl','wb'))
    ven=deep['Ventricules latéraux']|deep['Troisième ventricule']|deep['Quatrième ventricule']; cv=nd.binary_closing(np.pad(deep['Cervelet'],6),iterations=4)[6:-6,6:-6,6:-6]&~tr&~ven
    ng=deep['Noyau caudé']|deep['Putamen']|deep['Globus pallidus']; hf=deep['Hippocampe']|deep['Fornix et corps mamillaires']
    cc=deep['Corps calleux']; prof=cc|ven|ng|hf|deep['Thalamus']|deep['Hypothalamus']|deep['Amygdale']
    co=nd.binary_closing(np.pad(prof|tr,14),iterations=9)[14:-14,14:-14,14:-14]
    # ordre : ce qui est profond passe avant
    R={};vu=np.zeros(g.n,bool)
    for n,m in (('Ventricules du cerveau',ven),('Hypothalamus du cerveau',deep['Hypothalamus']),('Thalamus du cerveau',deep['Thalamus']),('Hippocampe et fornix',hf),('Amygdale du cerveau',deep['Amygdale']),('Noyaux gris profonds',ng),('Corps calleux du cerveau',cc),('Tronc cérébral',tr),('Cervelet en coupe',cv),('Matière blanche',W)):
        m=m&~vu; R[n]=m; vu|=m
    gr=(g.D(W)<3.3)&~vu&~co&(np.abs(g.X)>.0015)&(g.D(cv|tr)>1.2); gr=nd.binary_opening(gr); R['Matière grise']=big(gr[:g.n[0]//2]) if 0 else gr
    view(0,R,g,[(0,.0025),(0,.02),(2,0.),(1,1.63)],'q_cerveau.png'); print({k:round(m.sum()*g.h**3*1e6,1) for k,m in R.items()})
    T={'Matière grise':90000,'Matière blanche':80000,'Cervelet en coupe':16000,'Tronc cérébral':9000}
    P={k:[g.S(m,T.get(k,6000),.8,{'Matière grise':.58,'Matière blanche':.66}.get(k,.6))] for k,m in R.items()}
    P['Hypophyse du cerveau']=[X('Adenohypophysis'),X('Neurohypophysis')]
    return P,np.array([0,1.628,-.009]),.72
def estomac():
    from skimage.graph import MCP_Geometric
    g=G([-.075,1.07,-.022],[.110,1.262,.094],.0008); S=big(nd.binary_fill_holes(g.vx(bouche(X('Stomach'))))); Du=big(nd.binary_fill_holes(g.vx(bouche(X('Duodenum')))))&~S
    oe=X('Oesophagus')[0]; e=oe[oe[:,1]<oe[:,1].min()+.004].mean(0); dS=nd.distance_transform_edt(S)*g.h*1000; ii=np.argwhere(S); P3=ii*g.h+g.o
    a=P3[np.argmin(np.linalg.norm(P3-e,axis=1))]; dd=g.D(Du)[S]; b=P3[dd<dd.min()+1.5].mean(0); print('oeso',e.round(3),'cardia',a.round(3),'pylore',b.round(3),'ecart',dd.min())
    ix=lambda p:tuple(np.clip(np.round((np.array(p)-g.o)/g.h).astype(int),0,g.n-1))
    def snap(p): return tuple(ii[np.argmin(np.linalg.norm(P3-p,axis=1))])
    geo,_=MCP_Geometric(np.where(S,1.,1e6)).find_costs([snap(b)]); geo=np.where(S,geo*g.h*1000,0); L=geo.max(); gv=geo[S]; print('longueur mm',L)
    bn=np.clip((gv/4).astype(int),0,60); cx=np.array([P3[bn==k].mean(0) if (bn==k).sum()>30 else [np.nan]*3 for k in range(bn.max()+1)]); ok=~np.isnan(cx[:,0]); K=np.arange(len(cx)); cx=np.stack([np.interp(K,K[ok],cx[ok,q]) for q in range(3)],1); cx=nd.gaussian_filter1d(cx,2.5,axis=0)
    ta=np.gradient(cx,axis=0); ta/=np.linalg.norm(ta,axis=1,keepdims=True)+1e-9; U=np.zeros_like(ta); r=np.array([0,0,1.])
    for k in K: r=r-ta[k]*(r@ta[k]); r/=np.linalg.norm(r); U[k]=r
    Vv=np.cross(ta,U); t=np.clip(gv/4,0,len(cx)-1); C=lambda A:np.stack([np.interp(t,K,A[:,q]) for q in range(3)],1); w=P3-C(cx); an=np.arctan2((w*C(Vv)).sum(1),(w*C(U)).sum(1))
    pc=np.linalg.svd(np.vstack([cx,e])-cx.mean(0),full_matrices=False)[2][2]; pc*=np.sign(pc[2]); print('normale',pc.round(3),'k',(pc@cx.mean(0)).round(4),'centre',cx.mean(0).round(3))
    ph=np.zeros(g.n,'f4'); ph[S]=.5+.5*np.sin(an*12+1.5*np.sin(gv/13)+.8*np.sin(gv/6+an*3)); ph=nd.gaussian_filter(ph,1.0)
    P0=np.stack(np.broadcast_arrays(g.X,g.Y,g.Z),-1); dpy=np.linalg.norm(P0-b,axis=-1)*1000; dca=np.linalg.norm(P0-a,axis=-1)*1000
    tm=2.6+4.5*np.exp(-(dpy/9)**2)+1.0*np.exp(-(dca/9)**2); amp=4.6*(1-np.exp(-(dpy/16)**2))*(1-.7*np.exp(-(dca/16)**2)); th=tm+1.6+amp*np.clip(ph-.25,0,1)
    def canal(p,q,rr):
        l=np.ones(g.n,bool)
        for x in np.linspace(p,q,200): l[ix(x)]=0
        return nd.distance_transform_edt(l)*g.h*1000<rr
    ins=cx[min(6,len(cx)-1)]; di=nd.gaussian_filter(np.where(S,dS,0),2); near=(dca<26)&S; pi=P0[near][np.argmax(dS[near])]; 
    ouv=canal(e+(e-pi)*.3,pi,4.6)|canal(b+(b-cx[4])*1.2,cx[4],3.0)
    lum=(S&(dS>th))|(ouv&S); mu=S&(dS<tm)&~lum; mq=S&~mu&~lum
    ew=nd.binary_fill_holes(g.vx(X('Oesophagus'),True)); oz=canal(e+[0,.0,0],oe[(oe[:,1]>1.235)&(oe[:,1]<1.245)].mean(0),30); 
    dD=nd.distance_transform_edt(Du)*g.h*1000; keep=np.linalg.norm(P0-b,axis=-1)<.052; du=Du&keep&(dD<2.6)&~ouv
    yn=P3[:,1]; niv=np.percentile(yn[lum[S]],24); li=lum&(g.Y<niv)&(dpy>12)&S; li=big(li)
    M={'Muscle de l’estomac':mu,'Muqueuse de l’estomac':mq,'Suc gastrique':li,'Début du duodénum':du}
    view(0,M,g,[(2,float(b[2])),(2,.035),(2,.05),(1,1.17),(0,.05)],'q_estomac.png'); print({k:round(m.sum()*g.h**3*1e6,1) for k,m in M.items()},'niveau',niv)
    eo=X('Oesophagus'); jo=tube(spline([e+[0,.012,0],e,a+(pi-a)*.18],20),np.linspace(.0085,.0095,20),24)
    P={'Muscle de l’estomac':[g.S(mu,24000,1.,.52)],'Muqueuse de l’estomac':[g.S(mq,42000,1.,.52)],'Suc gastrique':[g.S(li,12000,1.,.6)],'Début du duodénum':[g.S(du,12000)],'Bas de l’œsophage':[(eo[0],eo[1][(eo[0][eo[1]][:,:,1]<1.262).all(1)]),jo]}
    return P,np.array([.022,1.165,.036]),.75
if __name__=='__main__':
    for n in sys.argv[1:]: r=globals()[n](); pickle.dump(r,open(f'q_{n}.pkl','wb'))
