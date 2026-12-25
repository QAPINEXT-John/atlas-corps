import sys,pickle,bpy,re,json,base64,numpy as np
from mhlib import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
from mathutils.bvhtree import BVHTree
from mathutils import Vector
WT=json.loads(re.sub(r',\s*([}\]])',r'\1',open(D+'rigs/default_weights.mhw').read()))['weights']
SK=json.load(open(D+'rigs/default.mhskel'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bw(pat,n):
    o=np.zeros(n)
    for b,L in WT.items():
        if re.match(pat,b): L=np.array(L); np.add.at(o,L[:,0].astype(int),L[:,1])
    return np.clip(o,0,1)
def kid(b): return b=='head' or bool(SK['bones'][b]['parent'] and kid(SK['bones'][b]['parent']))
def mag(f,n):
    V=np.zeros((n,3)); tgt(V,f,1.); m=np.linalg.norm(V,axis=1); return m/m.max()
def nrm(v,t):
    n=np.zeros_like(v); c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for k in range(3): np.add.at(n,t[:,k],c)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def b64(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def quant(a):
    lo=a.reshape(-1,3).min(0); s=float((a.reshape(-1,3).max(0)-lo).max()); return [round(float(x),5) for x in lo],round(s,6),np.round((a-lo)/s*65535).astype('<u2')
U='expression/units/caucasian/'
LR=lambda n,w:[('eyes/l-eye-'+n,w),('eyes/r-eye-'+n,w)]
CH=lambda n,w:[('cheek/l-cheek-'+n,w),('cheek/r-cheek-'+n,w)]
TR={'h':[('head/head-oval',.35),('head/head-rectangular',.2),('head/head-fat-decr',.35),('chin/chin-bones-incr',.35),('chin/chin-width-incr',.15),('chin/chin-prominent-incr',.2),('nose/nose-scale-horiz-decr',.45),('nose/nose-point-width-decr',.4),('nose/nose-width2-decr',.3),('nose/nose-greek-incr',.15),('mouth/mouth-angles-up',.25),(U+'mouth-corner-puller',.10),('mouth/mouth-lowerlip-volume-decr',.25),('mouth/mouth-scale-horiz-incr',.12),('eyebrows/eyebrows-trans-down',.15)]+LR('height2-incr',.35)+LR('height1-incr',.2)+LR('bag-decr',.5)+CH('bones-incr',.18),
 'f':[('head/head-oval',.55),('head/head-fat-decr',.35),('chin/chin-width-decr',.30),('chin/chin-triangle',.15),('nose/nose-scale-horiz-decr',.5),('nose/nose-point-width-decr',.5),('nose/nose-width2-decr',.35),('nose/nose-volume-decr',.3),('nose/nose-point-up',.2),('mouth/mouth-angles-up',.3),(U+'mouth-corner-puller',.14),('mouth/mouth-upperlip-volume-incr',.3),('mouth/mouth-lowerlip-volume-decr',.15)]+LR('bag-decr',.5)+LR('corner2-up',.15)+CH('bones-incr',.2)+CH('volume-incr',.1)}
def face(sex):
    g='female' if sex=='f' else 'male'; V=base()[0]
    for e,k in(('caucasian',.62),('asian',.14),('african',.24)): tgt(V,f'macrodetails/{e}-{g}-young',k)
    m,w=('averagemuscle','averageweight'); tgt(V,f'macrodetails/universal-{g}-young-{m}-{w}',1); tgt(V,f'macrodetails/proportions/{g}-young-{m}-{w}-idealproportions',.8)
    for f,k in TR[sex]: tgt(V,f,k)
    return V*.1
def build(sex):
    fem=sex=='f'; w,F,G,tj=pickle.load(open(f'fit_{sex}.pkl','rb')); n=len(w); rg=np.random.default_rng(3)
    V,_,_,_=adult('female' if fem else 'male',{'average':1} if fem else {'average':.55,'max':.45},{'average':.8,'max':.2} if fem else {'average':1}); V=V*.1
    fb=[f for (f,u),g in zip(F,G) if g=='body']; bod=np.unique(np.concatenate(fb)); loc=np.full(n,-1);loc[bod]=np.arange(len(bod)); Q=np.array([[loc[i] for i in f] for f in fb])
    # graphe
    e=np.concatenate([np.c_[Q[:,a],Q[:,(a+1)%4]] for a in range(4)]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(bod),)*2).tocsr(); A.data[:]=1; L=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    # 1. forme : l'ecart entre la base et l'ajustement est lisse, la tete redevient symetrique
    N=pickle.load(open(f'mh_{sex}.pkl','rb'))[0]
    d=(w-N)[bod]
    for _ in range(14): d=.5*d+.5*(L@d)
    P=N.copy(); P[bod]+=d
    hw=np.zeros(n)
    for b in WT:
        if kid(b): x=np.array(WT[b]); np.add.at(hw,x[:,0].astype(int),x[:,1])
    hd=np.where((hw>.95))[0]; hb=np.intersect1d(hd,bod)
    X=np.c_[V[hb],np.ones(len(hb))]; M=np.linalg.lstsq(X,w[hb],rcond=None)[0]; M[0,1:3]=0; M[1,0]=M[2,0]=0   # symetrique
    cx=w[hb][:,0].mean(); M[3,0]=cx-(V[hb][:,0].mean()*M[0,0]); 
    VF=face(sex); a=VF[hb];b_=V[hb]; VF=(VF-a.mean(0))*(np.ptp(b_[:,1])/np.ptp(a[:,1]))+b_.mean(0); ey=lambda q:q[SK['joints'][SK['bones']['eye.L']['head']]].mean(0); VF[:,1]+=(b_[:,1].max()-VF[hb][:,1].max()); VF[:,2]+=(ey(V)-ey(VF))[2]; 
    fx=.955-(.075 if fem else .035)*ss(ey(VF)[1]+.0,ey(VF)[1]-.095,VF[:,1]); VF[:,0]*=1-(1-fx)*ss(-.12,-.0,VF[:,2]-ey(VF)[2]); H=np.c_[VF,np.ones(n)]@M; print(sex,'tete echelle',M[:3].round(3).tolist(),'ecart max mm',(1000*np.linalg.norm(H-w,axis=1)[hb]).max().round(1))
    b=hw[bod].copy(); 
    for _ in range(12): b=.5*b+.5*(L@b)
    b=np.where(hw[bod]>.99,np.maximum(b,.0),b); P[bod]=P[bod]*(1-b[:,None])+H[bod]*b[:,None]
    help_=np.setdiff1d(np.arange(n),bod); P[help_]=H[help_]
    # pointes aplaties sous le soutien-gorge
    nip=mag('breast/nipple-size-incr',n)[bod]
    if fem:
        pk=nip>.6; m=cKDTree(P[bod][pk]).query(P[bod])[0]<.024; q=P[bod].copy()
        for _ in range(60): q[m]=(L@q)[m]
        P[bod]=q
    # 2. subdivision
    def sub(a):
        me=bpy.data.meshes.new('x'); me.from_pydata([tuple(z) for z in a],[],Q.tolist()); ob=bpy.data.objects.new('x',me); bpy.context.scene.collection.objects.link(ob); mo=ob.modifiers.new('s','SUBSURF'); mo.levels=1; dg=bpy.context.evaluated_depsgraph_get(); m2=ob.evaluated_get(dg).to_mesh()
        o=np.empty(len(m2.vertices)*3,'f4'); m2.vertices.foreach_get('co',o); f=np.array([list(p.vertices) for p in m2.polygons]); bpy.data.objects.remove(ob); return o.reshape(-1,3).astype(float),f
    p,q=sub(P[bod]*10); p/=10; t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); vo,_=sub(V[bod]*10); vo/=10
    def m3(*a): a=list(a)+[np.zeros(n)]*(3-len(a)); return sub(np.stack([x[bod] if len(x)==n else x for x in a],1)*10)[0]/10
    arm=bw(r'(upperarm|lowerarm|wrist|metacarpal|finger)',n); hand=bw(r'(wrist|metacarpal|finger)',n); foot=bw(r'(foot|toe)',n)
    lipU=mag('mouth/mouth-upperlip-height-incr',n); lipL=mag('mouth/mouth-lowerlip-height-incr',n); brow=mag('eyebrows/eyebrows-trans-up',n)
    a1=m3(arm,hand,foot); a2=m3(lipU,lipL,brow); a3=m3(mag('breast/nipple-size-incr',n),hw,hw); arm,hand,foot=a1.T; lipU,lipL,brow=a2.T; nipm,hws,_=a3.T
    nn=nrm(p,t); print(sex,'sommets',len(p),'triangles',len(t))
    # 3. ombre propre
    bv=BVHTree.FromPolygons([tuple(z) for z in p],t.tolist()); D_=rg.normal(size=(40,3)); D_/=np.linalg.norm(D_,axis=1)[:,None]; ao=np.zeros(len(p))
    for i in range(len(p)):
        c=0;k=0;o=Vector(p[i]+nn[i]*.0015); g=D_@nn[i]
        for z in np.where(g>.15)[0]: k+=g[z]; c+=g[z]*(bv.ray_cast(o,Vector(D_[z]),.22)[0] is not None)
        ao[i]=1-c/k
    e2=np.concatenate([np.c_[q[:,x],q[:,(x+1)%4]] for x in range(4)]); A2=sp.coo_matrix((np.ones(len(e2)*2),(np.r_[e2[:,0],e2[:,1]],np.r_[e2[:,1],e2[:,0]])),(len(p),)*2).tocsr(); A2.data[:]=1; L2=sp.diags(1/np.asarray(A2.sum(1)).ravel())@A2
    for _ in range(3): ao=.5*ao+.5*(L2@ao)
    # 4. teintes
    skin=np.array([.83,.635,.535] if fem else [.76,.565,.46]); C=np.tile(skin,(len(p),1)); mix=lambda c,a:C.__setitem__(slice(None),C*(1-a[:,None])+np.array(c)*a[:,None])
    el,er=[P[sorted({i for (f,u),g in zip(F,G) if g==f'helper-{s}-eye' for i in f})] for s in 'lr']
    def ball(v): S=np.linalg.lstsq(np.c_[2*v,np.ones(len(v))],(v**2).sum(1),rcond=None)[0]; return S[:3],float(np.sqrt(S[3]+S[:3]@S[:3]))
    (cl,rl),(cr,rr)=ball(el),ball(er); em=(cl+cr)/2; hk=p[hws>.9]; Hh=hk[:,1].max()-em[1]; print(sex,'yeux',cl.round(3),cr.round(3),round(rl,4),'crane',round(Hh,3))
    r=p-em; nz=hk[(abs(hk[:,0]-em[0])<.02)&(hk[:,1]<em[1])&(hk[:,1]>em[1]-.06)]; nose=nz[nz[:,2].argmax()]; print('nez',nose.round(3))
    gs=lambda c,s:np.exp(-((p-np.array(c))**2/np.array(s)**2).sum(1))
    red=[.86,.47,.40]
    for s in(1,-1): mix(red,(.20 if fem else .13)*gs([em[0]+s*.036,em[1]-.040,nose[2]-.025],[.017,.014,.022]))
    mix(red,.30*gs(nose,[.014,.014,.022])); mix(red,.16*np.clip(hand*1.0,0,1)); mix(red,.16*foot)
    for k in('elL','elR'): mix(red,.16*gs(np.array(tj[k])-[0,0,.03],[.04,.035,.04]))
    for k in('knL','knR'): mix(red,.16*gs(np.array(tj[k])+[0,0,.04],[.045,.045,.05]))
    for s in(cl,cr): mix([.66,.44,.38],.10*gs(s+[0,-.013,.012],[.02,.008,.02])+.13*gs(s+[0,.012,.012],[.02,.007,.02]))
    mouth=(abs(r[:,0])<.032)&(p[:,1]<nose[1]-.006)&(p[:,1]>nose[1]-.055)&(p[:,2]>nose[2]-.045); lip=np.maximum(lipU,lipL)
    LP=np.where(mouth,lip,0); 
    pickle.dump(dict(p=p,t=t,vo=vo,lipU=lipU,lipL=lipL,brow=brow,nip=nipm,nn=nn,ao=ao,em=em,nose=nose,hws=hws,cl=cl,cr=cr,rl=rl,rr=rr,Hh=Hh,P=P,C=C,arm=arm,hand=hand,foot=foot,tj=tj,L2=L2,V=V),open(f'hum_{sex}.pkl','wb'))
if __name__=='__main__':
    for s in 'hf': build(s)
