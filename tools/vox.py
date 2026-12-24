import numpy as np
from scipy import ndimage as nd
from skimage import measure
def inside(v,t,o,h,n,ax=1):
    """voxels dans un maillage fermé : parité le long de l'axe ax"""
    a,b=[i for i in range(3) if i!=ax]; G=np.zeros((n[a],n[b],n[ax]+1),np.int16)
    P=(v-o)/h; P=P+np.array([1.3e-4,2.1e-4,1.7e-4])
    for T in P[t]:
        x,y,z=T[:,a],T[:,b],T[:,ax]; i0,i1=max(0,int(np.ceil(x.min()))),min(n[a]-1,int(np.floor(x.max()))); j0,j1=max(0,int(np.ceil(y.min()))),min(n[b]-1,int(np.floor(y.max())))
        if i1<i0 or j1<j0: continue
        I,J=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1),indexing='ij'); d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d)<1e-12: continue
        u=((y[1]-y[2])*(I-x[2])+(x[2]-x[1])*(J-y[2]))/d; w=((y[2]-y[0])*(I-x[2])+(x[0]-x[2])*(J-y[2]))/d; m=(u>=0)&(w>=0)&(u+w<=1)
        if not m.any(): continue
        k=np.clip(np.ceil(u*z[0]+w*z[1]+(1-u-w)*z[2])[m].astype(int),0,n[ax]); np.add.at(G,(I[m],J[m],k),1)
    # parité en venant du côté + (l'extérieur)
    tot=G.sum(2,keepdims=True); c=np.cumsum(G,2)[:,:,:n[ax]]; r=((tot-c)%2)==1
    return np.moveaxis(r,2,ax) if ax!=2 else r
def surf(m,o,h,s=.8,lv=.6):
    f=nd.gaussian_filter(np.pad(m,2).astype('f4'),s); v,t,_,_=measure.marching_cubes(f,lv); v=(v-2)*h+o
    p=v[t]; vol=np.einsum('ij,ij->i',p[:,0]-o,np.cross(p[:,1]-o,p[:,2]-o)).sum(); return v,(t if vol>0 else t[:,::-1])
def tube(P,R,N=14):
    P=np.array(P,float); R=np.broadcast_to(R,len(P)); V=[];T=[]; ref=None
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d); a=ref-d*(ref@d) if ref is not None else np.cross(d,[.3,.2,.9]); a/=np.linalg.norm(a); ref=a; b=np.cross(d,a)
        for j in range(N): w=j/N*2*np.pi; V.append(p+R[i]*(np.cos(w)*a+np.sin(w)*b))
    for i in range(len(P)-1):
        for j in range(N): q,r=i*N+j,i*N+(j+1)%N; T+=[[q,r,q+N],[r,r+N,q+N]]
    n=len(V); V+=[P[0],P[-1]]; m=(len(P)-1)*N
    for j in range(N): T+=[[n,(j+1)%N,j],[n+1,m+j,m+(j+1)%N]]
    return np.array(V),np.array(T)
def spline(P,n=60):
    from scipy.interpolate import splprep,splev
    P=np.array(P,float); tck,_=splprep(P.T,s=0,k=min(3,len(P)-1)); return np.array(splev(np.linspace(0,1,n),tck)).T
def deci(v,t,target):
    if len(t)<=target: return v,t
    import bpy
    me=bpy.data.meshes.new('x'); me.from_pydata((v*1000).tolist(),[],t.tolist()); ob=bpy.data.objects.new('x',me); bpy.context.scene.collection.objects.link(ob)
    k=ob.modifiers.new('d','DECIMATE'); k.ratio=target/len(t); bpy.context.view_layer.update(); m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles()
    r=np.array([x.co[:] for x in m.vertices])/1000,np.array([x.vertices[:] for x in m.loop_triangles]); bpy.data.objects.remove(ob); return r
