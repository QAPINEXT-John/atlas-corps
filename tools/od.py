import bpy,re,numpy as np,pickle
exec(open('oe.py').read().split('E1={}')[0])
O={}
for f,rx in(('nerv.blend',r'(Auditory tube|Chorda tympani|Cochlea|Cochlear nerve|Tympanic membrane|Vestibular nerve|Vestibule|Vestibulocochlear nerve \(VIII\)|Facial nerve.*)\.l$'),('skel.blend',r'(Incus|Malleus|Stapes|Temporal bone|Lower first molar tooth|Upper first molar tooth|Upper medial incisor)\.l$'),('mus.blend',r'(Stapedius.*|Tensor tympani.*|Auricular.*)\.l$'),('cv.blend',r'(Internal carotid artery)\.l$')):
    bpy.ops.wm.open_mainfile(filepath=f); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH' and re.match(rx,o.name) and len(o.data.polygons)>5: O[o.name]=grab(o,1,dg)
pickle.dump(O,open('od.pkl','wb'))
