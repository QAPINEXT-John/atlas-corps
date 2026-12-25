import sys; sys.path.insert(0,'.')
from mhlib import *; from lib3 import *
from scipy.spatial import cKDTree
import pickle,base64,bpy,re
exec(open('fit.py').read().split("mv,mt=dec")[0].split("import pickle")[1])
SK=json.load(open(D+'rigs/default.mhskel')); 
import re as _r
WT=json.loads(_r.sub(r',\s*([}\]])',r'\1',open(D+'rigs/default_weights.mhw').read()))['weights']
def grid():
    r=load('forme'); r=r[0] if isinstance(r,list) else r; u=np.frombuffer(base64.b64decode(r['d']),'<i2').astype(float); n=r['n']; d=np.cumsum(u.reshape(-1,n[1]),1).reshape(3,n[0],n[2],n[1])*1e-4
    from scipy.ndimage import map_coordinates
    def f(P):
        P=np.asarray(P,float); c=((P-np.array(r['o']))/r['h'])[:,[0,2,1]].T; return P+np.stack([map_coordinates(d[k],c,order=1,mode='nearest') for k in range(3)],1)
    return f
bend=grid()
# articulations de l'atlas (repere atlas)
bpy.ops.wm.open_mainfile(filepath='skel.blend'); B={}
for o in bpy.data.objects:
    if o.type=='MESH' and re.search(r'\.[lr]$',o.name) and re.search('phalan|metacarp|metatar|Humerus|Radius|Ulna|Femur|Tibia|Talus|Lunate',o.name):
        v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; B[o.name]=np.stack([v[:,0],v[:,2],-v[:,1]],1)
def ends(n,near):
    v=B[n]; c=v.mean(0); u=np.linalg.svd(v-c,full_matrices=False)[2][0]; s=(v-c)@u; L=np.ptp(s); a=v[s<s.min()+.1*L]; b=v[s>s.max()-.1*L]; a,b=[(q.min(0)+q.max(0))/2 for q in(a,b)]
    return (a,b) if np.linalg.norm(a-near)<np.linalg.norm(b-near) else (b,a)
OR=['first','second','third','fourth','fifth']; J={}
for S,q in(('L','l'),('R','r')):
    sh=B['Humerus.'+q]; J['sh'+S]=(lambda v:(v.min(0)+v.max(0))/2)(sh[sh[:,1]>sh[:,1].max()-.045]); J['el'+S]=(lambda v:(v.min(0)+v.max(0))/2)(sh[sh[:,1]<sh[:,1].min()+.02]); J['wr'+S]=B['Lunate bone.'+q].mean(0)
    fe=B['Femur.'+q]; J['hi'+S]=(lambda v:v[v[:,0]*(1 if v[:,0].mean()>0 else -1)<np.percentile(abs(v[:,0]),30)].mean(0))(fe[fe[:,1]>fe[:,1].max()-.05]); J['kn'+S]=(lambda v:(v.min(0)+v.max(0))/2)(fe[fe[:,1]<fe[:,1].min()+.03]); J['an'+S]=B['Talus.'+q].mean(0)
    for part,p,k0 in(('hand','f','wr'),('foot','t','an')):
        meta='metacarpal' if part=='hand' else 'metatarsal'
        for i,o in enumerate(OR,1):
            ch=[f'{o.capitalize()} {meta} bone.{q}']+[f'{x} phalanx of {o} finger of {part}.{q}' for x in(('Proximal','Distal') if i==1 else('Proximal','Middle','Distal'))]
            pr=J[k0+S]; E=[]
            for c in ch: e=ends(c,pr); E.append(e); pr=e[1]
            pts=[E[0][0]]+[(E[a][1]+E[a+1][0])/2 for a in range(len(E)-1)]+[E[-1][1]]; J[f'{p}{i}{S}']=np.array(pts)
print({k:np.round(v,3).tolist() for k,v in J.items() if k.endswith('L') and k[0] not in 'ft'}, np.round(J['f2L'],3).tolist())
eye=dec({r['n']:r for r in load('nerfs')}['Globe oculaire'])[0]; teeth=dec({r['n']:r for r in load('os')}['Dents'])[0]
J['eyL']=eye[eye[:,0]>0].mean(0);J['eyR']=eye[eye[:,0]<0].mean(0)
def mrot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def rot(u,t): u=u/np.linalg.norm(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def frame(x,s): x=x/np.linalg.norm(x); z=np.cross(x,s); z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
def go(sex):
    fem=sex=='f'; V,U,F,G=adult('female' if fem else 'male',{'average':1} if fem else {'average':.55,'max':.45},{'average':.8,'max':.2} if fem else {'average':1})
    tj={k:(bend(np.atleast_2d(v)).reshape(np.shape(v)) if fem else v) for k,v in J.items()}
    if fem: tv,tt=dec(load('femme-corps')[0])
    else: tv,tt=dec(json.load(open('skin.json'))[0])
    P=V*.1; jp=lambda n:P[SK['joints'][n]].mean(0); h=lambda b:jp(SK['bones'][b]['head']); tl=lambda b:jp(SK['bones'][b]['tail'])
    # 1. mise a l'echelle du tronc
    def tor(): return np.array([h('upperleg01.L'),h('upperleg01.R'),h('upperarm01.L'),h('upperarm01.R'),h('eye.L'),h('eye.R')])
    Q=np.array([tj[k] for k in('hiL','hiR','shL','shR','eyL','eyR')]); A=tor()
    for k in range(3):
        if k==2: P[:,2]+=(Q[:,2]-A[:,2]).mean(); continue
        X=np.c_[A[:,k],np.ones(6)]; s=np.linalg.lstsq(X,Q[:,k],rcond=None)[0]; P[:,k]=P[:,k]*s[0]+s[1]; print(sex,'axe',k,s.round(3)); 
        if k==1: P[:,2]*=s[0]; A=tor()
    # 2. pose des membres par os
    T={}
    for S in 'LR':
        o=lambda b:b+'.'+S
        def seg(a,b,ta,tb,R=None,wide=1.):
            d=b-a;e=tb-ta;l=np.linalg.norm(e)/np.linalg.norm(d); u=d/np.linalg.norm(d); R0=mrot(d,e) if R is None else mrot(R@d,e)@R
            return R0,R0@(wide*np.eye(3)+(l-wide)*np.outer(u,u)),a,ta
        put=lambda b,t:T.__setitem__(o(b),(t[1],t[2],t[3]))
        for arm in(1,0):
            if arm: a,b,c=h(o('upperarm01')),h(o('lowerarm01')),h(o('wrist')); ta,tb,tc=[tj[k+S] for k in('sh','el','wr')]; m1,m2,mm=h(o('finger2-1')),h(o('finger5-1')),h(o('finger3-1')); t1,t2,tm=tj['f2'+S][1],tj['f5'+S][1],tj['f3'+S][1]
            else: a,b,c=h(o('upperleg01')),h(o('lowerleg01')),h(o('foot')); ta,tb,tc=[tj[k+S] for k in('hi','kn','an')]; m1,m2,mm=h(o('toe1-1')),h(o('toe5-1')),h(o('toe3-1')); t1,t2,tm=tj['t1'+S][1],tj['t5'+S][1],tj['t3'+S][1]
            u=seg(a,b,ta,tb); f=seg(b,c,tb,tc); RH=frame(tm-tc,t2-t1)@frame(mm-c,m2-m1).T; ls=np.linalg.norm(tm-tc)/np.linalg.norm(mm-c); ws=np.linalg.norm(t2-t1)/np.linalg.norm(m2-m1); fr=frame(mm-c,m2-m1); H=(RH,RH@fr@np.diag([ls,ws,(ls+ws)/2])@fr.T,c,tc)
            ax=(tc-tb)/np.linalg.norm(tc-tb); p=lambda x:x-ax*(ax@x); s0,s1=p(f[0]@(m2-m1)),p(RH@(m2-m1)); th=np.arctan2(ax@np.cross(s0,s1),s0@s1); print(sex,S,'bras' if arm else 'jambe','torsion',round(np.degrees(th)),'ech',round(ls,2),round(ws,2))
            up=(tb-ta)/np.linalg.norm(tb-ta); tw=lambda t,ax,x:(t[0],rot(ax,x)@t[1],t[2],t[3])
            if arm:
                put('upperarm01',tw(u,up,.1*th));put('upperarm02',tw(u,up,.25*th));put('lowerarm01',tw(f,ax,.5*th));put('lowerarm02',tw(f,ax,.85*th));put('wrist',H)
                for i in range(1,5): put(f'metacarpal{i}',H)
            else:
                put('upperleg01',u);put('upperleg02',tw(u,up,.3*th));put('lowerleg01',tw(f,ax,.55*th));put('lowerleg02',tw(f,ax,.85*th));put('foot',H)
            for i in range(1,6):
                n='finger' if arm else 'toe'; Q_=tj[('f' if arm else 't')+str(i)+S]; ks=[1,2,3] if (arm or i>1) else [1,2]
                for k in ks:
                    b_=f'{n}{i}-{k}'; j=(k-1) if (arm and i==1) else k; e=tl(o(b_)); R=RH; t=seg(h(o(b_)),e,Q_[j],Q_[j+1],R,(ls+ws)/2); put(b_,t)
    # tete : echelle uniforme calee sur les yeux et la hauteur du crane
    kid=lambda b:b=='head' or (SK['bones'][b]['parent'] and kid(SK['bones'][b]['parent']))
    bod=np.unique([i for (f,u),g in zip(F,G) if g=='body' for i in f]); eL,eR=h('eye.L'),h('eye.R'); e0=(eL+eR)/2; e1=(tj['eyL']+tj['eyR'])/2
    v0=V*.1; k0=np.linalg.norm(tj['eyL']-tj['eyR'])/np.linalg.norm(v0[SK['joints'][SK['bones']['eye.L']['head']]].mean(0)-v0[SK['joints'][SK['bones']['eye.R']['head']]].mean(0))
    k1=(tv[:,1].max()-e1[1])/(v0[bod,1].max()-v0[SK['joints'][SK['bones']['eye.L']['head']]].mean(0)[1]); kk=(k0+k1)/2; print(sex,'tete',k0.round(3),k1.round(3))
    dg=np.array([np.ptp(P[bod,j])/np.ptp(v0[bod,j]) for j in range(3)]); Mh=np.diag(kk/dg)
    for b in SK['bones']:
        if kid(b): T[b]=(Mh,e0,e1)
    N=np.zeros_like(P); W=np.zeros(len(P))
    for b,L in WT.items():
        L=np.array(L); i=L[:,0].astype(int); w=L[:,1]
        if b in T: M,a,t=T[b]; q=(P[i]-a)@M.T+t
        else: q=P[i]
        N[i]+=w[:,None]*q; W[i]+=w
    m=W>0; N[m]/=W[m][:,None]; N[~m]=P[~m]; 
    pickle.dump((N,P,U,F,G,tj,tv,tt),open(f'mh_{sex}.pkl','wb')); return N,F,G,tv,tt
