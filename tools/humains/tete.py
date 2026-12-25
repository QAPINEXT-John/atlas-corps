"""tete issue de scans (ICT FaceKit, MIT) posee sur le corps ajuste a l'atlas"""
from ict import *; from humain import *
import sys
MIX={'h':{1:-1.45,0:-.05,2:.35,3:-.35,4:.5,6:-.5,9:.6,12:.5,17:.8,23:-.7},'f':{0:1.75,1:-.85,2:-.25,3:-1.0,5:-.5,8:.6,10:-.6,15:.7,21:.8}}
EXP={'h':{'eyeBlink_L':.16,'eyeBlink_R':.16,'eyeSquint_L':.22,'eyeSquint_R':.22,'mouthSmile_L':.10,'mouthSmile_R':.10,'browDown_L':.12,'browDown_R':.12},'f':{'eyeBlink_L':.13,'eyeBlink_R':.13,'eyeSquint_L':.15,'eyeSquint_R':.15,'mouthSmile_L':.20,'mouthSmile_R':.20}}
def shape(s):
    v=M.astype(float).copy()
    for i,w in MIX[s].items(): v+=w*ID[i]
    for e,w in EXP[s].items(): v+=w*(rd(e+'.obj')[0]-M)
    return v
# symetrie approchee : appariement par le visage moyen
def symm(v,k=.75):
    q=M*[-1,1,1]; j=cKDTree(M).query(q)[1]; m=v[j]*[-1,1,1]; return v*(1-k/2)+m*k/2
LM68=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443]
def head(s):
    d=pickle.load(open(f'hum_{s}.pkl','rb')); v=symm(shape(s))/100
    eL=v[21451:22221].mean(0); eR=v[23021:23791].mean(0)
    if eL[0]<eR[0]: eL,eR=eR,eL
    def ball(q): S=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q**2).sum(1),rcond=None)[0]; return S[:3],float(np.sqrt(S[3]+S[:3]@S[:3]))
    A,ra=ball(v[21451:22221]); B,rb=ball(v[23021:23791]); 
    if A[0]<B[0]: A,B=B,A
    em0=(A+B)/2; em=d['em']; k=np.linalg.norm(d['cl']-d['cr'])/np.linalg.norm(A-B); top=v[:11248,1].max()-em0[1]; ky=d['Hh']/top; print(s,'yeux',k.round(3),'crane',ky.round(3),'rayon oeil',ra)
    K=(k+ky)/2; v=(v-em0)*K; 
    c,s_=np.cos(np.radians(PIT[s])),np.sin(np.radians(PIT[s])); v=v@np.array([[1,0,0],[0,c,-s_],[0,s_,c]]).T+em
    return v,d,K*ra
PIT={'h':-2,'f':-2}
if __name__=='__main__':
    from clay import clay
    L=[];C=[]
    T=tri(14034)
    for s in 'hf':
        v,d,_=head(s); p,t=d['p'],d['t']; n=len(p); m=np.concatenate([p,v[:14062]]); tt=np.concatenate([t[(d['hws'][t]<.4).all(1)],T+n])
        L+=[(m,tt)]*1; C+=[d['em']-[0,.06,0]]
        L+=[(np.concatenate([p]),t)]; C+=[d['em']-[0,.06,0]]
    clay(L,'t1.png',4,460,h=.42,c=C); clay(L,'t2.png',4,460,cam=(1,.0,.25),h=.42,c=C)
    import cv2; cv2.imwrite('t.png',np.vstack([cv2.imread('t1.png'),cv2.imread('t2.png')]))
