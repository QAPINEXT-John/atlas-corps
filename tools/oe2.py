import bpy,re,numpy as np,pickle
exec(open('oe.py').read().split('E1={}')[0])
E,R=pickle.load(open('oe.pkl','rb')); c=E['Sclera.l'][0]; c=(c.min(0)+c.max(0))/2
v=E['Optic nerve (II).l'][0]; r=np.linalg.norm(v-c,axis=1); i=np.argsort(r)[:200]; print('# nerf',r.min(),(v[i]-c).mean(0).round(4))
v=E['Retina.l'][0]; print('# retine r',np.percentile(np.linalg.norm(v-c,axis=1),[0,5,50,95,100]).round(5))
v=E['Vitreous body.l'][0]-c; r=np.linalg.norm(v,axis=1); b=v[:,2]<-.006; j=np.argsort(np.where(b,-r,1))[:6]; print('# fosse',(v[j]).round(4),r[j].round(5),np.median(r[b]).round(5))
bpy.ops.wm.open_mainfile(filepath='cv.blend')
for o in bpy.data.objects:
    if o.type=='MESH' and re.search(r'retina|ciliary.*(vein|arter)|vorticose',o.name,re.I) and o.name.endswith('.l'): print('#',o.name,len(o.data.polygons))
def dec_(name,file,ratio):
    global cur
    if cur!=file: bpy.ops.wm.open_mainfile(filepath=file); cur=file
    o=bpy.data.objects[name]; m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; bpy.context.view_layer.update(); return grab(o,1,bpy.context.evaluated_depsgraph_get())
cur='cv.blend'; X={}
X['art']=dec_('Central retinal artery.l','cv.blend',.2); 
X['zon']=dec_('Zonular fibres.r','nerv.blend',.16)
v=X['art'][0]-c; r=np.linalg.norm(v,axis=1); print('# artere r',np.percentile(r,[0,5,50,95,100]).round(4)); k=np.argsort(np.abs(r-.0125))[:60]; print('# entree artere',v[k].mean(0).round(4))
pickle.dump(X,open('oe3.pkl','wb'))
