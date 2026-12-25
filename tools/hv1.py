import pickle,numpy as np
from vox import *
D=pickle.load(open('hc0.pkl','rb')); o,h,n,M=pickle.load(open('hv0.pkl','rb')); S=M['interventricular_septum']
dl=lambda m,mm:nd.distance_transform_edt(~m)*h*1000<=mm
def big(m,it=1):
    m=nd.binary_opening(m,iterations=it); L,k=nd.label(m); s=nd.sum(m,L,range(1,k+1)); print('  morceaux ml',np.sort(s*h**3*1e6)[::-1][:4].round(2)); return L==1+np.argmax(s)
val=M['aortic_valve']|M['mitral_valve']|M['tricuspid_valve']|M['pulmonary_valve']
PM=M['papillary_muscle_of_heart_antlat']|M['papillary_muscle_of_heart_posmed']|M['papillary_muscle_of_heart_ant']; pd=dl(PM,.6)
S=big(S&~M['aortic_valve']&~pd)
LV=big(M['left_ventricle']&~dl(S,.6)&~pd,3)
RV=big(M['right_ventricle']&~dl(S,.6)&~pd&~dl(LV,.6),2)
RA=big(M['right_cardiac_atrium']&~dl(RV,.5)&~dl(LV,.5)&~dl(S,.5),1)
E={}
for k,m,T in(('interventricular_septum',S,14000),('left_ventricle',LV,26000),('right_ventricle',RV,24000),('right_cardiac_atrium',RA,16000)):
    E[k]=deci(*surf(m,o,h,1.1,.52),T); print(k,round(m.sum()*h**3*1e6,1),'ml',len(E[k][1]))
D={**D,**E}; pickle.dump(D,open('hc0b.pkl','wb'))
