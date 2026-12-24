import bpy,re,numpy as np,pickle,logging
bpy.ops.wm.read_factory_settings(use_empty=True)
H='/home/claude/src/hra/'
bpy.ops.import_scene.gltf(filepath=H+'VH_F_Heart.glb'); bpy.ops.import_scene.gltf(filepath=H+'3d-vh-f-blood-vasculature.glb')
bpy.context.view_layer.update(); out={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=re.sub(r'^VH_F_|\.\d+$','',o.name)
    v=np.array([o.matrix_world@x.co for x in o.data.vertices])[:,[0,2,1]]*[1,1,-1]
    o.data.calc_loop_triangles(); t=np.array([x.vertices[:] for x in o.data.loop_triangles])
    heart='heart' in ' '.join(m.name.lower() for m in o.data.materials) or re.search('atrium|ventric|valve|papill',n)
    if not heart and not re.search('aort|pulmon|vena_cava',n): continue
    # soudure
    q=np.round(v*1e5).astype(int); _,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); v=v[ix]; t=inv.ravel()[t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); _,c=np.unique(e,axis=0,return_counts=True)
    p=v[t]; vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
    print('#',n,len(v),len(t),'ouverts',(c==1).sum(),'nonmanif',(c>2).sum(),'vol ml',round(vol*1e6,1),v.min(0).round(3),v.max(0).round(3)); out[n]=(v,t)
pickle.dump(out,open('hc0.pkl','wb'))
