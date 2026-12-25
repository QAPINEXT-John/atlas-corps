"""assemble corps (MakeHuman, CC0) + tete (ICT, MIT) : sommets, uv, normales"""
from tete import *
XS={'h':.905,'f':.89}
def uvobj():
    vt=[];f=[]
    for l in open(I+'generic_neutral_mesh.obj'):
        if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '): f.append([int(x.split('/')[1])-1 for x in l.split()[1:]])
    return np.array(vt),f
def bodyuv(s):
    _,F,G,_=pickle.load(open(f'fit_{s}.pkl','rb')); U=base()[1]; k=[i for i,g in enumerate(G) if g=='body']; bod=np.unique(np.concatenate([F[i][0] for i in k])); loc={b:i for i,b in enumerate(bod)}
    me=bpy.data.meshes.new('x'); me.from_pydata([(0,0,0)]*len(bod),[],[[loc[j] for j in F[i][0]] for i in k]); l=me.uv_layers.new(); l.data.foreach_set('uv',np.concatenate([U[F[i][1]] for i in k]).ravel())
    ob=bpy.data.objects.new('x',me); bpy.context.scene.collection.objects.link(ob); mo=ob.modifiers.new('s','SUBSURF'); mo.levels=1; m2=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q=np.array([list(p.vertices) for p in m2.polygons]); u=np.empty(len(q)*8,'f4'); m2.uv_layers[0].data.foreach_get('uv',u); bpy.data.objects.remove(ob); return q,u.reshape(-1,4,2)
def assemble(s):
    v,d,ro=head(s); em=d['em']; v[:,0]=(v[:,0]-em[0])*1; 
    # largeur : tout sauf la zone des yeux garde l'ecart des yeux de l'atlas
    r=v[:,1:]-em[1:]; far=ss(.034,.062,abs(v[:,0])); v[:,0]=v[:,0]*(1-(1-XS[s])*far)+em[0]
    p,t=d['p'],d['t']; hf=lambda q:q[:,1]-em[1]+.36*(q[:,2]-em[2]+.06)+(.150 if s=='h' else .150)
    if s=='f':
        L2=d['L2']; pk=d['nip']>.35; dm=cKDTree(p[pk]).query(p)[0]; m_=ss(.050,.008,dm)[:,None]; p=p.copy()
        for _ in range(45): p=p*(1-m_*.6)+(L2@p)*m_*.6
        d['p']=p
    q,u=bodyuv(s); assert (np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])==t).all()
    # 1. le bas du cou des scans rejoint la surface du corps
    nh=14062; hv=v[:nh]; T=tri(14034); h=hf(hv); B=BVHTree.FromPolygons([tuple(x) for x in p],t[(d['hws'][t]<.999).all(1)|(hf(p)[t]<.085).all(1)].tolist()); D=np.zeros((nh,3)); k=np.where((h<.075)&(h>-.05)&(np.arange(nh)<11248))[0]
    for i in k: D[i]=np.array(B.find_nearest(Vector(hv[i]))[0])-hv[i]
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(nh,nh)).tocsr(); A.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    Ds=D.copy()
    for _ in range(12): Ds=.5*Ds+.5*(L@Ds)
    w=ss(.068,.026,h); hv=hv+(Ds*(1-ss(.034,.022,h))[:,None]+D*ss(.034,.022,h)[:,None])*w[:,None]
    for _ in range(6): x=L@hv; m=((h>.026)&(h<.075)&(np.arange(nh)<11248))[:,None]; hv=np.where(m,.5*hv+.5*x,hv)
    for _ in range(8): # sommets regulierement repartis sur la surface du cou
        x=L@hv
        for i in np.where((h<.03)&(h>-.04)&(np.arange(nh)<11248))[0]: z=B.find_nearest(Vector(.5*hv[i]+.5*x[i]))[0]; hv[i]=z
    print(s,'ecart au raccord mm',(1000*np.linalg.norm(D[k][h[k]<.01],axis=1)).mean().round(1))
    kh=(h[T]>-.010).all(1); T=T[kh]
    # 2. corps sans la tete
    hb=hf(p); near=(d['hws']>.02)|(abs(p[:,0]-em[0])<.085)&(p[:,1]>em[1]-.2); hide=near&(hb>.05)
    drop=(near&(hb>.020)); kq=~drop[q].any(1); q=q[kq];u=u[kq]
    nb=nrm(p,t); p=p-nb*(.0009*ss(-.012,-.002,np.where(near,hb,-1)))[:,None]
    # 3. sommets dedoubles aux coutures uv
    vt,fu=uvobj(); Tu=np.array([[f[0],f[a],f[a+1]] for f in fu[:14034] for a in range(1,len(f)-1)])[kh]
    def pack(tv,tu,uv,src,nn):
        key=np.c_[tv.ravel(),tu.ravel()]; kk,inv=np.unique(key,axis=0,return_inverse=True); return src[kk[:,0]],nn[kk[:,0]],uv[kk[:,1]],inv.reshape(-1,3),kk[:,0]
    uu,ui=np.unique(np.round(u.reshape(-1,2),5),axis=0,return_inverse=True); ui=ui.reshape(-1,4)
    tb=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); tu=np.concatenate([ui[:,[0,1,2]],ui[:,[0,2,3]]])
    nh_=nrm(hv,tri(14034)); 
    # normales continues au raccord
    kt=cKDTree(p[~hide]); dd,ii=kt.query(hv,k=6); nbm=nb[~hide][ii].mean(1); nbm/=np.linalg.norm(nbm,axis=1)[:,None]; w=ss(.040,.018,h)*(np.arange(nh)<11248); nh_=nh_*(1-w[:,None])+nbm*w[:,None]; nh_/=np.linalg.norm(nh_,axis=1)[:,None]+1e-9
    bp,bn,bu,bt,bi=pack(tb,tu,uu,p,nb); hp,hn,hu,ht,hi=pack(T,Tu,vt,hv,nh_)
    out=dict(s=s,em=em,ro=ro,B=dict(p=bp,n=bn,u=bu,t=bt,i=bi),H=dict(p=hp,n=hn,u=hu,t=ht,i=hi),v=v,hv=hv,d=d,hf=hf); print(s,'corps',len(bp),len(bt),'tete',len(hp),len(ht)); return out
def save(s): o=assemble(s); o.pop('hf'); pickle.dump(o,open(f'c3_{s}.pkl','wb')); return o
if __name__=='__main__':
    from clay import clay
    L=[];C=[]
    for s in 'hf': o=save(s); a,b=o['B'],o['H']; L.append((np.concatenate([a['p'],b['p']]),np.concatenate([a['t'],b['t']+len(a['p'])]))); C.append(o['em']-[0,.07,0])
    clay(L*2,'t1.png',2,560,h=.40,c=C*2,cam=(.5,0,1)); clay(L,'t2.png',2,560,cam=(1,.0,-.4),h=.40,c=C)
    import cv2; a=cv2.imread('t1.png')[:560]; cv2.imwrite('t.png',np.hstack([a,cv2.imread('t2.png')]))
