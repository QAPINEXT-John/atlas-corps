import bpy,re,numpy as np,pickle,logging
def grab(o,world,dg=None):
    m=o.evaluated_get(dg).to_mesh() if dg else o.data; m.calc_loop_triangles()
    v=np.array([o.matrix_world@x.co for x in m.vertices])[:,[0,2,1]]*[1,1,-1]; t=np.array([x.vertices[:] for x in m.loop_triangles])
    if np.linalg.det(np.array(o.matrix_world)[:3,:3])<0: t=t[:,::-1]
    q=np.round(v*1e6).astype(int); _,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); v=v[ix]; t=inv.ravel()[t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); _,c=np.unique(e,axis=0,return_counts=True)
    p=v[t]-v.mean(0); vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6*1e6
    print('#',o.name,len(v),len(t),'ouverts',(c==1).sum(),'>2',(c>2).sum(),'vol ml',round(vol,2),v.min(0).round(4),v.max(0).round(4)); return v,t
E1={}
for f,rx in(('nerv.blend',r'(Anterior chamber of eyeball|Anterior segment of eyeball|Cornea|Iris|Lens|Optic nerve \(II\)|Posterior segment of eyeball|Retina|Sclera|Suspensory ligament of eyeball|Vitreous body)\.l$'),):
    bpy.ops.wm.open_mainfile(filepath=f); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH' and (re.match(rx,o.name) or re.search(r'macula|fovea|optic disc|zonul|choroid$|ciliary body|conjunct|pupil',o.name,re.I)) and len(o.data.polygons)>5: E1[o.name]=grab(o,1,dg)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/src/hra/VH_F_Kidney_L.glb'); bpy.ops.import_scene.gltf(filepath='/home/claude/src/hra/VH_F_Ureter_L.glb'); bpy.ops.import_scene.gltf(filepath='/home/claude/src/hra/3d-vh-f-blood-vasculature.glb'); bpy.context.view_layer.update(); R={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=re.sub(r'^VH_F_|\.\d+$','',o.name)
    if re.search(r'kidney.*L|renal|ureter|segmental|interlobar|calyx|calyc',n,re.I) and not re.search(r'_R(_|$)|suprar',n): R[n]=grab(o,1)
pickle.dump((E1,R),open('oe.pkl','wb'))
