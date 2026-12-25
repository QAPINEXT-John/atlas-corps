from poil3 import *; import io
from PIL import Image
def webp(a,q,**k): f=io.BytesIO(); Image.fromarray(a).save(f,'WEBP',quality=q,method=6,**k); return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
def rs(a,n): return cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA)
u8=lambda a:np.clip(np.round(a),0,255).astype('u1'); W='/home/claude/atlas/www/'
def pore_map():
    q=pores(); q=cv2.GaussianBlur(np.pad(q,8,'wrap').astype('f4'),(0,0),.7)[8:-8,8:-8]; dx=(np.roll(q,-1,1)-np.roll(q,1,1))/2; dy=(np.roll(q,-1,0)-np.roll(q,1,0))/2; s=dx.std()*3.2; return np.dstack([u8(128+dx/s*127),u8(128-dy/s*127),u8(128+q*36)])
def eye_map(s):
    a=Image.open('/home/claude/dl/mhd/package/public/data/proxies/eyes/HighPolyEyes/textures/'+('brownlight_eye' if s=='h' else 'grey_eye')+'.png').convert('RGB'); a=np.asarray(a)[212:512,0:300].astype('f4'); a=cv2.resize(a,(512,512),interpolation=cv2.INTER_CUBIC); return a
def out(s):
    o=pickle.load(open(f'c4_{s}.pkl','rb')); x=pickle.load(open(f'tx_{s}.pkl','rb')); B,H=o['B'],o['H']; P=np.concatenate([B['p'],H['p']]);N_=np.concatenate([B['n'],H['n']]); U=np.concatenate([B['u'],H['u']]); fl=np.r_[np.zeros(len(B['p'])),np.ones(len(H['p']))]; t=np.concatenate([B['t'],H['t']+len(B['p'])]); 
    # tissu : epaisseur
    d=o['d']; p0=d['p'];sd,_=dessous(s,d,p0,d['vo'],d['arm'],d['foot'],d['hws']); P[:len(B['p'])]+=B['n']*(.0014*ss(-.001,.004,sd))[B['i']][:,None]
    oo,ss_,qp=quant(P); eP,eN,eU,eT=o['eye']; hP,hW,hS,nb,sc,hc=o['hair']; ho,hs,hq=quant(hP); eo,es,eq=quant(eP); q8=lambda T:np.clip(np.round(T*380),-127,127).astype('i1')
    # teinte du cuir chevelu dans la texture de la tete
    N=2048; k,ti,bc=raster(H['t'],H['u'],N); sv=np.zeros(len(o['hv'])); sv[:11248]=sc; w=np.einsum('ij,ij->i',bc,sv[H['i']][ti]); im=x['H'][0].reshape(-1,3).copy(); pp=np.einsum('ij,ijk->ik',bc,o['hv'][H['i']][ti]); w=np.clip(w*(.75+.5*fbm(pp,900,77,1)),0,1); im[k]=im[k]*(1-w[:,None]*.86)+lin(np.array(hc)*.9)*w[:,None]*.86
    # sous les sourcils
    im=im.reshape(N,N,3); cb=u8(srgb(np.clip(x['B'][0],0,1))*255); ch=u8(srgb(np.clip(im,0,1))*255); ax=np.dstack([u8(x['B'][1][:,:,0]*255),u8(x['B'][1][:,:,1]*255),u8(x['H'][1][:,:,1]*255)]); tr=u8(rs(x['B'][1][:,:,2],1024)*255)
    D=dict(o=oo,s=ss_,p=b64(qp),i=b64(t.astype('<u2')),n=b64(np.clip(np.round(N_*127),-127,127).astype('i1')),u=b64(np.clip(np.round(U*65535),0,65535).astype('<u2')),f=int(len(B['p'])),t=b64(np.c_[q8(o['T']),q8(o['Ts'])]),a=b64(u8(o['ho']*255)),
      cb=webp(cb,82),ch=webp(ch,86),ax=webp(np.dstack([ax[::2,::2,1]]*2+[ax[::2,::2,2]]),88),sd=webp(np.dstack([ax[:,:,0]]*3),90),
      e=dict(o=eo,s=es,p=b64(eq),n=b64(np.round(eN*127).astype('i1')),u=b64(np.round(eU*8000).astype('<i2')),i=b64(eT.astype('<u2')),t=b64(q8(o['Te'])),m=webp(u8(eye_map(s)),88)),
      h=dict(o=ho,s=hs,n=len(hP),k=hP.shape[1],p=b64(hq),w=b64(np.round(np.sqrt(hW)*4000).clip(1,255).astype('u1')),t=b64(np.round(hS*255).astype('u1')),c=np.round(hc,3).tolist(),a=[round(float(o['em'][0]),4),round(float(o['em'][1]+.02),4),round(float(o['em'][2]-.088),4)],b=nb))
    fn=W+('femme-humain' if s=='f' else 'humain')+'.json'; json.dump([D],open(fn,'w'),separators=(',',':')); print(fn,os.path.getsize(fn),{k:len(D[k]) for k in('p','i','n','u','t','cb','ch','ax')},len(json.dumps(D['h'])),len(P))
if __name__=='__main__':
    for s in 'hf': out(s)
    json.dump({'m':webp(pore_map(),92)},open(W+'grain.json','w')); print(os.path.getsize(W+'grain.json'))
