import bpy,re,numpy as np,pickle
exec(open('oe.py').read().split('E1={}')[0])
O={}
S=[('joi.blend',r'(Anterior cruciate ligament|Posterior cruciate ligament|Lateral meniscus|Medial meniscus|Fibular collateral ligament|Tibial collateral ligament|Infrapatellar fat pad|Transverse ligament of knee|.*meniscotibial.*|Patellar ligament|.*meniscofemoral.*)\.l$'),
('mus.blend',r'(Patellar ligament|Suprapatellar bursa|Rectus femoris.*|Quadriceps.*|Vastus intermedius.*)\.l$'),
('skel.blend',r'(Femur|Tibia|Patella|Fibula)\.l$'),
('nerv.blend',r'(White matter of telencephalon|Medulla oblongata|Midbrain|Pons)\.[lr]$'),
('vis.blend',r'(Stomach|Duodenum|Oesophagus|Trachea|.*obe of (left|right) lung|.*bronchus.*|Adenohypophysis|Neurohypophysis)$'),
('cv.blend',r'.*(segmental|lobar|lingular) artery of (left|right) lung$|.*vein of (left|right) lung$|(Left|Right) pulmonary artery.*|.*pulmonary vein.*|Pulmonary trunk|Bifurcation of pulm.*')]
for f,rx in S:
    bpy.ops.wm.open_mainfile(filepath=f); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH' and re.match(rx,o.name) and len(o.data.polygons)>5: O[f[:3]+':'+o.name]=grab(o,1,dg)
pickle.dump(O,open('qx.pkl','wb'))
