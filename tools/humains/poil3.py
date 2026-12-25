from peau3 import *
def Y9(d): x,y,z=d[...,0],d[...,1],d[...,2]; return np.stack([0*x+.282095,.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)],-1)
def prt(P,Nn,bv,tris,T0fn=None,m=128,seed=1,far=.6):
    """transfert de lumiere : ciel vu par chaque sommet, projete en harmoniques spheriques, avec un rebond"""
    rg=np.random.default_rng(seed); u=(np.arange(m)+.5)/m; ph=np.arange(m)*2.399963; r=np.sqrt(u); L=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u)],1); T=np.zeros((len(P),9),'f4'); hv=[];ht=[]
    a=np.where(abs(Nn[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]); tx=np.cross(a,Nn); tx/=np.linalg.norm(tx,axis=1)[:,None]; ty=np.cross(Nn,tx); rc=bv.ray_cast
    for i in range(len(P)):
        an=rg.random()*6.283; c,s=np.cos(an),np.sin(an); l=np.stack([L[:,0]*c-L[:,1]*s,L[:,0]*s+L[:,1]*c,L[:,2]],1); D=l[:,:1]*tx[i]+l[:,1:2]*ty[i]+l[:,2:]*Nn[i]; o=Vector(P[i]+Nn[i]*.0007); vis=np.ones(m)
        for j,q in enumerate(D.tolist()):
            h=rc(o,q,far)[2]
            if h is not None: vis[j]=0; hv.append(i); ht.append(h)
        T[i]=(Y9(D)*vis[:,None]).mean(0)
    return T,np.array(hv,int),np.array(ht,int)
def cheveux(o,x):
    s=o['s'];fem=s=='f';d=o['d'];em=o['em'];Q=x['Q'];rg=np.random.default_rng(7); p=o['hv'][:11248]; t=tri(11144); nn=nrm(p,t); r=p-em; Hh=p[:,1].max()-em[1]; zc=em[2]-.088
    az=np.degrees(np.arctan2(abs(r[:,0]),p[:,2]-zc)); ear=(abs(r[:,0])>.071)&(r[:,1]<.030)&(r[:,1]>-.055)&(r[:,2]<-.055)&(r[:,2]>-.115); earr=cKDTree(p[ear]).query(p)[0]<.004
    HL=lambda a:np.interp(a,[0,16,32,46,58,70,80,90,100,112,128,150,180],np.array([.63,.65,.61,.50,.30,.13,.06,.10,.20,-.05,-.55,-.80,-.86] if not fem else [.60,.61,.56,.44,.26,.10,.03,.12,.18,-.05,-.50,-.74,-.80])*Hh)
    hn=(noise(p,75,3)-.5)*.013+(noise(p,260,4)-.5)*.006; sc=ss(-.004,.007,r[:,1]-HL(az)+hn)*(~earr)*(r[:,1]>-.115); hc=np.array([.205,.155,.125]) if not fem else np.array([.265,.190,.145])
    kt=cKDTree(p); nq=lambda z,k=4:(lambda dd,i:(p[i].mean(1),(lambda m:m/np.linalg.norm(m,axis=1)[:,None])(nn[i].mean(1))))(*kt.query(z,k=k))
    tc=p[t].mean(1); ar=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)*ss(.10,.55,sc[t].mean(1))*(1+1.2*(sc[t].mean(1)<.95)); K=9 if not fem else 12; S=11000 if not fem else 9500
    f=rg.choice(len(t),S,p=ar/ar.sum()); w3=rg.dirichlet([1,1,1],S); ro=np.einsum('ij,ijk->ik',w3,p[t[f]]); rr=ro-em; aZ=np.degrees(np.arctan2(abs(rr[:,0]),ro[:,2]-zc)); topn=ss(.050,.092,rr[:,1]); part=em[0]+(.026 if fem else .034); lay=rg.random(S); dl=rr[:,1]-HL(aZ)
    if not fem:
        sg=np.where(ro[:,0]>em[0],1.,-1.); T_=np.maximum(ss(.30,.60,topn),ss(62,40,aZ)); ln=(.011+.030*topn+.006*ss(140,100,aZ)*(1-topn))*rg.uniform(.8,1.15,S)*(.55+.45*ss(0,.012,dl)); hgt=(.0010+.0035*lay)*(1-T_)+T_*(.003+.010*lay+.004*ss(-.02,.05,ro[:,2]-zc+.02))
        top_=np.stack([np.full(S,-.70),np.full(S,.12),np.full(S,.18)],1); front=ss(.055,.095,ro[:,2]-zc)[:,None]; top_=top_*(1-front)+np.array([-.85,.42,-.10])*front; side=np.stack([sg*.02,-.90*np.ones(S),-.45*np.ones(S)],1); comb=side*(1-T_[:,None])+top_*T_[:,None]; wd=rg.uniform(.0009,.0017,S)*(.55+.45*T_)
    else:
        sg=np.where(ro[:,0]+rg.normal(0,.0008,S)>part,1.,-1.); yend=em[1]-.215+rg.normal(0,.016,S)-.02*lay; ln=np.maximum(.05,(ro[:,1]-yend)*1.10+.060*ss(.05,.11,rr[:,1])); hgt=.003+.011*lay+.003*topn
        drift=rg.uniform(0,.16,S); comb=np.stack([sg*1.0,.10*np.ones(S),-.30-.5*(aZ<50)],1); wd=rg.uniform(.0014,.0026,S)
    Z=K*3; pts=np.zeros((S,Z,3)); q=ro.copy(); prev=None; wv=rg.normal(0,1,(S,3)); 
    for i in range(Z):
        pts[:,i]=q; u=i/(Z-1); c,m=nq(q); cb=comb.copy()
        if fem: g=ss(.02,.42,u+.32*(1-topn)); cb=cb*(1-g[:,None])+np.stack([np.where(q[:,2]>zc,sg*.07*(1-u),-sg*drift*(u>.3)),-np.ones(S),-.06*np.ones(S)],1)*g[:,None]
        T=cb-m*(cb*m).sum(1)[:,None]*(1. if not fem else .9); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; T+=rg.normal(0,.04,(S,3))+wv*(.13 if not fem else .025)
        if prev is not None: T=.5*T+.5*prev
        T/=np.linalg.norm(T,axis=1)[:,None]; prev=T; q=q+T*(ln/(Z-1))[:,None]; c,m=nq(q); h=((q-c)*m).sum(1); want=hgt*ss(0,.30,u+.05)
        fall=fem&(q[:,1]<em[1]-.03); pull=np.where(fall,np.maximum(0,want-h),want-h); q=q+m*pull[:,None]
        if fem:
            fz=q[:,2]-(em[2]-.020); k=(q[:,1]<em[1]+.050)&(fz>0); q[k,2]-=fz[k]*.55; k=q[:,1]<em[1]+.01; q[k,0]=em[0]+np.sign(q[k,0]-em[0])*np.maximum(abs(q[k,0]-em[0]),np.where(q[k,2]>em[2]-.07,.069,0))
            # epaules : les pointes restent devant la peau
    pts=pts[:,(np.linspace(0,1,K)**(1. if not fem else 1.4)*(Z-1)).round().astype(int)]; of=pts-pts[:,:1]; key=ro.copy(); key[:,0]+=np.where(sg>0,.5,-.5) if fem else np.where(topn>.4,0,sg*.5); kk=cKDTree(key).query(key,k=16)[1]
    for _ in range(2): of=.35*of+.65*of[kk].mean(1)
    of+=np.linspace(0,1,K)[None,:,None]**1.4*rg.normal(0,.0034 if fem else .0024,(S,1,3)); pts=ro[:,None]+of; q=pts.reshape(-1,3); c,m=nq(q); h=((q-c)*m).sum(1); lim=np.repeat(.0008+.30*hgt,K)*np.tile(np.r_[0,np.ones(K-1)],S); q=q+m*np.maximum(0,lim-h)[:,None]
    if fem: # collision avec les epaules
        bp=d['p'];bn=nrm(bp,d['t']); low=q[:,1]<em[1]-.10; kb=cKDTree(bp); dd,i=kb.query(q[low]); hh=((q[low]-bp[i])*bn[i]).sum(1); lm=np.repeat(.002+.008*lay,K)[low]; q[low]=q[low]+bn[i]*np.where(dd<.05,np.maximum(0,lm-hh),0)[:,None]
    pts=q.reshape(S,K,3); shade=np.clip(rg.normal(.5,.11,S)-.28*(1-lay),0,1); Pt=[pts];Wd=[wd];Sh=[shade*(1 if not fem else .85)]; B=BVHTree.FromPolygons([tuple(z) for z in p],t.tolist()); sn=lambda q:(lambda h:(np.array(h[0]),np.array(h[1])))(B.find_nearest(Vector(q)))
    from scipy.interpolate import CubicSpline
    for side,br in((-1,Q[17:22]),(1,Q[22:27])):    # sourcils, du nez vers la tempe
        br=br[::-1] if side<0 else br; br=br if abs(br[0][0]-em[0])<abs(br[-1][0]-em[0]) else br[::-1]; cs=CubicSpline(np.linspace(0,1,5),br); m=250 if not fem else 210
        for j in range(m):
            a=rg.random(); c=cs(a); tg=cs(a,1); tg/=np.linalg.norm(tg); th=(.0042 if not fem else .0030)*(1-.55*a)*(.6+.4*ss(0,.12,a)); c=c+np.array([0,rg.uniform(-1,1)*th-.0010-(.0012 if fem else .0022)*np.sin(np.pi*a),0]); L=rg.uniform(.0055,.0095)*(1-.35*a)*(.6+.4*ss(0,.1,a)); lo=(c[1]-cs(a)[1])<0; up=(1.25-1.3*a)*(1 if lo else .35)-.25*(not lo); z=[]
            for k in range(K):
                u=k/(K-1); g=c+tg*L*u+np.array([0,1,0])*up*L*(u-.5*u*u); n0=sn(g); z.append(n0[0]+n0[1]*(.0002+.0009*np.sin(np.pi*u*.8)))
            Pt.append(np.array(z)[None]);Wd.append([rg.uniform(.00007,.00015)]);Sh.append([rg.uniform(.22,.6)])
    for a_,cE in((36,o['eR'] if abs(o['eR'][0]-Q[36][0])<abs(o['eL'][0]-Q[36][0]) else o['eL']),(42,o['eL'] if abs(o['eL'][0]-Q[42][0])<abs(o['eR'][0]-Q[42][0]) else o['eR'])):
        E=Q[a_:a_+6]; sd=np.sign(cE[0]-em[0])
        for up,ids in((1,[0,1,2,3]),(0,[0,5,4,3])):
            cs=CubicSpline([0,.33,.67,1],E[ids]); m=(70 if fem else 58) if up else 34
            for j in range(m):
                a=(j+rg.random())/m*.94+.03; c=sn(cs(a))[0]; outw=(c-cE)/np.linalg.norm(c-cE); lat=np.array([1,0,0])*((c[0]-cE[0])/.012); L=((.0088 if fem else .0070) if up else .0042)*rg.uniform(.7,1.1)*(.65+.35*np.sin(np.pi*np.clip(a if E[0][0]*sd>E[3][0]*sd else 1-a,0,1)*.9+.25)); D=np.array([0,-.12 if up else -.25,.95])+.45*outw+.35*lat; D/=np.linalg.norm(D); u=np.linspace(0,1,K)[:,None]
                Pt.append((c+D*L*u+np.array([0,1. if up else -.35,.0])*L*(.62 if up else .5)*u**2)[None]);Wd.append([.00012 if up else .00007]);Sh.append([.05])
    return np.concatenate(Pt),np.concatenate(Wd),np.concatenate(Sh),S,sc,hc
def yeux(o):
    """deux globes : calotte avant, uv = direction"""
    P=[];Nn=[];U=[];I=[]; an=np.r_[np.linspace(0,.62,16),np.linspace(.70,1.75,12)]; M=40
    for c in(o['eL'],o['eR']):
        b=sum(len(x) for x in P); y=np.radians(2.2)*-np.sign(c[0]-o['em'][0]); R=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
        g=np.array([[np.sin(a)*np.cos(t),np.sin(a)*np.sin(t),np.cos(a)] for a in an for t in np.linspace(0,2*np.pi,M,endpoint=False)]); bul=1+.035*ss(.52,.0,np.repeat(an,M))[:,None]; n=g.copy(); P.append((g*bul*o['ro'])@R.T+c);Nn.append(n@R.T);U.append(g[:,:2]*(np.repeat(an,M)/np.maximum(np.sin(np.repeat(an,M)),1e-6))[:,None])
        for i in range(1,len(an)):
            for j in range(M): a=b+i*M+j;a2=b+i*M+(j+1)%M; I+=[[a-M,a,a2],[a-M,a2,a2-M]]
    return np.concatenate(P),np.concatenate(Nn),np.concatenate(U),np.array(I)
if __name__=='__main__':
    import time
    for s in 'hf':
        t0=time.time(); o=pickle.load(open(f'c3_{s}.pkl','rb')); x=pickle.load(open(f'tx_{s}.pkl','rb')); v=o['v']
        def ball(q): S=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q**2).sum(1),rcond=None)[0]; return S[:3],float(np.sqrt(S[3]+S[:3]@S[:3]))
        (o['eL'],r1),(o['eR'],r2)=ball(v[21451:22221]),ball(v[23021:23791]); o['ro']=(r1+r2)/2*1.0; print(s,'globes',o['eL'].round(4),o['eR'].round(4),round(r1,4),round(r2,4))
        h=cheveux(o,x); eye=yeux(o); B,H=o['B'],o['H']; P=np.concatenate([B['p'],H['p']]);N_=np.concatenate([B['n'],H['n']]);tt=np.concatenate([B['t'],H['t']+len(B['p'])])
        kP,inv=np.unique(np.round(P,5),axis=0,return_index=True)[1],np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel(); no=len(P); ey0=len(P); AP=np.concatenate([P,eye[0]]);At=np.concatenate([tt,eye[3]+ey0]); bv=BVHTree.FromPolygons([tuple(z) for z in AP],At.tolist())
        T,hv_,ht=prt(P[kP],N_[kP],bv,At); Te,_,_=prt(eye[0],eye[1],BVHTree.FromPolygons([tuple(z) for z in P],tt.tolist()),tt,m=160)
        full=np.concatenate([T[inv],Te]); dc=full[:, :]; Tt=dc[At].mean(1); add=np.zeros_like(T); np.add.at(add,hv_,Tt[ht]); T1=T+add/128*.42; Tt=np.concatenate([T1[inv],Te])[At].mean(1); print('rebond',round(time.time()-t0),'s')
        # la lumiere se diffuse dans la peau : lissage sur la surface
        e=inv[tt]; E=np.concatenate([e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]]); n=len(kP); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A; hd=(kP>=len(B['p']))
        T1=.6*T1+.4*(L@T1); Ts=T1.copy()
        for i in range(7): Ts=np.where(hd[:,None]|(i<2),.45*Ts+.55*(L@Ts),Ts)
        # raccord du cou : une seule lumiere pour les deux surfaces
        nB=len(B['p']); q=P[kP]; h_=q[:,1]-o['em'][1]+.36*(q[:,2]-o['em'][2]+.06)+.150; nr=(abs(q[:,0]-o['em'][0])<.12)&(q[:,1]>o['em'][1]-.24)&(h_<.05); isB=kP<nB; dH=cKDTree(q[~isB]).query(q)[0]; tuck=isB&nr&(dH<.0045); ok=nr&~tuck; kn=cKDTree(q[ok]); zz=np.where(nr&(h_<.035)&(h_>-.03)&((dH<.02)))[0]; dd,ii=kn.query(q[zz],k=14); ww=np.exp(-(dd/.007)**2)+1e-6; ww/=ww.sum(1)[:,None]; fd=(ss(.035,.015,h_[zz])*ss(.020,.006,dH[zz]))[:,None]
        for X in(T1,Ts): X[zz]=X[zz]*(1-fd)+np.einsum('ij,ijk->ik',ww,X[ok][ii])*fd
        o['T']=T1[inv];o['Ts']=Ts[inv];o['eye']=eye;o['Te']=Te;o['hair']=h
        dh=cKDTree(h[0][:h[3]].reshape(-1,3)).query(P)[0]; o['ho']=1-.5*ss(.014,.001,dh)
        pickle.dump(o,open(f'c4_{s}.pkl','wb')); print(s,'fini',round(time.time()-t0),'s',o['T'][:,0].min(),o['T'][:,0].max())
