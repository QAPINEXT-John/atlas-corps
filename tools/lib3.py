import json,base64,numpy as np,cv2
W='/home/claude/atlas/www/'
def load(f): return json.load(open(W+f+'.json'))
def dec(r):
    q=np.frombuffer(base64.b64decode(r['p']),'<u2').reshape(-1,3).astype('f8'); t=np.frombuffer(base64.b64decode(r['i']),'<u2' if r['w']==2 else '<u4').reshape(-1,3).astype(int)
    return np.array(r['o'])+q/65535*r['s'],t
def enc(a,t):
    lo=a.min(0); s=float((a.max(0)-lo).max()) or 1; q=np.round((a-lo)/s*65535).astype('<u2'); t=t.astype('<u2' if len(a)<65536 else '<u4')
    return dict(o=[round(float(x),5) for x in lo],s=round(s,6),v=len(a),w=t.dtype.itemsize,p=base64.b64encode(q.tobytes()).decode(),i=base64.b64encode(t.tobytes()).decode())
def render(items,c,h,az=0.,el=0.,size=(500,700)):
    """items: (verts,tris,bgr,alpha) ; vue orthographique"""
    W_,H=size;im=np.full((H,W_,3),(32,18,29),np.uint8);k=H/h
    ca,sa=np.cos(az),np.sin(az);ce,se=np.cos(el),np.sin(el)
    R=np.array([[ca,0,-sa],[-sa*se,ce,-ca*se],[sa*ce,se,ca*ce]])
    P=[];Z=[];C=[]
    for v,t,col in items:
        p=(v-np.array(c))@R.T; q=p[t]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        keep=n[:,2]>-0.02; l=np.clip(.35+.65*(n@np.array([-.35,.45,.82])),.2,1)
        P.append(np.stack([W_/2+q[...,0]*k,H/2-q[...,1]*k],-1)[keep]);Z.append(q[...,2].mean(1)[keep]);C.append((l[:,None]*np.array(col))[keep])
    P=np.concatenate(P);Z=np.concatenate(Z);C=np.concatenate(C)
    for i in np.argsort(Z): cv2.fillConvexPoly(im,np.round(P[i]*8).astype(np.int32),C[i].tolist(),cv2.LINE_AA,3)
    return im
