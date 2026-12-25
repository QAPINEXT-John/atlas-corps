import pickle,json,numpy as np
from vox import *
from lib3 import dec,enc,load,W
O=pickle.load(open('od.pkl','rb')); h=.00035; o=np.array([.028,1.546,-.034]); n=np.ceil((np.array([.097,1.608,.021])-o)/h).astype(int); X,Y,Z=np.meshgrid(*[o[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij',sparse=True)
g=lambda k:O[k+'.l']; V=lambda k:nd.binary_fill_holes(inside(*g(k),o,h,n))
hv,ht=dec(load('humain')[0]); hv=hv+[0,.007,0]; ht=ht[(hv[ht].max(1)[:,0]>.02)&(hv[ht].min(1)[:,1]<1.62)&(hv[ht].max(1)[:,1]>1.53)]
head=inside(hv,ht,o,h,n,0)
bone=nd.binary_closing(np.pad(V('Temporal bone'),6),iterations=5)[6:-6,6:-6,6:-6]; bone=nd.binary_fill_holes(bone)
lab=V('Cochlea')|V('Vestibule'); 
for q in('Cochlea','Vestibule'): 
    p=np.round((g(q)[0]-o)/h).astype(int); lab[tuple(p.T)]=1
lab=nd.binary_closing(lab,iterations=1); D=lambda m:nd.distance_transform_edt(~m)*h*1000
dl=D(lab); bone|=dl<2.2
oss=np.zeros_like(lab)
for q in('Malleus','Incus','Stapes'): oss[tuple(np.round((g(q)[0]-o)/h).astype(int).T)]=1
ty=g('Tympanic membrane')[0]; tc=ty.mean(0); print('tympan',tc)
path=spline([tc+[.0004,-.0003,0],[.055,1.5765,-.0055],[.063,1.5760,-.0077],[.0705,1.5715,-.0092],[.0795,1.5695,-.0112]],80)
line=np.ones_like(lab); line[tuple(np.round((spline(path,900)-o)/h).astype(int).T)]=0; dc=nd.distance_transform_edt(line)*h*1000
cut_t=(X-tc[0])*.93+(Y-tc[1])*.33>-.0002   # le conduit s'arrête au tympan, qui est incliné
lum=(dc<3.7)&cut_t; wall=(dc<4.7)&(dc>=3.7)&cut_t&head
mid=((X-.0452)/.0036)**2+((Y-1.5795)/.0072)**2+((Z+.004)/.0062)**2<1; mid|=(D(oss)<1.3); mid&=~cut_t|(D(oss)<1.3)
tub=spline([[.0445,1.5772,.0005],[.038,1.5785,.0045],[.0325,1.5795,.0062],[.0265,1.5800,.0085]],50); tl=np.ones_like(lab); tl[tuple(np.clip(np.round((spline(tub,600)-o)/h).astype(int),0,n-1).T)]=0; dt=nd.distance_transform_edt(tl)*h*1000
R2=((X-.052)/.034)**4+((Y-1.580)/.0215)**4+((Z+.006)/.0225)**4
os_=bone&(R2<1)&(X>.0305)&~lum&~wall&~mid&(dl>.35)&(dt>1.5)
fl=head&~bone&~lum&~wall&~mid&(X>.05)&((R2<1)|(X>.0805))&(dl>1)
L,k=nd.label(fl); fl=L==(1+np.argmax(nd.sum(fl,L,range(1,k+1)))); L,k=nd.label(os_); os_=L==(1+np.argmax(nd.sum(os_,L,range(1,k+1))))
inv=lambda q:(g(q)[0],g(q)[1][:,::-1]); near=lambda q,c,r:(g(q)[0],g(q)[1][(np.linalg.norm(g(q)[0][g(q)[1]].mean(1)-c,axis=1)<r)])
os_&=~(nd.binary_dilation(os_&~nd.binary_opening(os_,iterations=7),iterations=2)&(Y<1.5715)); L,k=nd.label(os_); os_=L==(1+np.argmax(nd.sum(os_,L,range(1,k+1))))
cc_=np.array([.034,1.581,-.004])
tv,tt_=g('Tympanic membrane'); tn=np.zeros_like(tv); f_=np.cross(tv[tt_[:,1]]-tv[tt_[:,0]],tv[tt_[:,2]]-tv[tt_[:,0]])
for q in range(3): np.add.at(tn,tt_[:,q],f_)
tym=(tv+tn/(np.linalg.norm(tn,axis=1,keepdims=True)+1e-15)*.00015,tt_)
P=[('Pavillon de l’oreille',[deci(*surf(fl,o,h,1,.66),26000)],'La partie visible, qui capte les sons.','#d9a184'),
('Conduit auditif',[deci(*surf(wall,o,h,.8,.52),12000)],'Le couloir qui mène au tympan.','#efc3a6'),
('Tympan',[tym],'Une peau très fine qui vibre avec le son.','#ff5f9e'),
('Marteau',[g('Malleus')],'Premier osselet, collé au tympan.','#ffe0a0'),('Enclume',[g('Incus')],'Osselet du milieu.','#f0b860'),('Étrier',[g('Stapes')],'Le plus petit os du corps.','#ff9d5c'),
('Trompe d’Eustache',[tube(spline([[.0445,1.5772,.0005],[.038,1.5785,.0045],[.0325,1.5795,.0062]],20),np.linspace(.0011,.0016,20),18),g('Auditory tube')],'Relie l’oreille au fond du nez et équilibre la pression.','#e59aa0'),
('Canaux de l’équilibre',[inv('Vestibule')],'Trois boucles qui sentent les mouvements de la tête.','#7ec8ff'),
('Cochlée',[inv('Cochlea')],'L’escargot qui transforme le son en signal nerveux.','#4f8ff0'),
('Nerf de l’oreille interne',[near(q,cc_,.017) for q in('Cochlear nerve','Vestibular nerve')],'Emmène le son et l’équilibre vers le cerveau.','#ffd23f'),
('Os du rocher',[deci(*surf(os_,o,h,1,.55),16000)],'L’os très dur qui protège l’oreille interne.','#d9c9a4')]
(Rd,inf)=pickle.load(open('dent.pkl','rb')); mm=lambda x:[(v/1000,t) for v,t in (x if isinstance(x,list) else [x])]
DE=[('Émail','La coque blanche, la matière la plus dure du corps.','#f7f4ea'),('Dentine','Le gros de la dent, sous l’émail.','#ecca86'),('Pulpe','Le cœur vivant de la dent.','#e0505a'),('Cément','Une fine couche qui recouvre la racine.','#b99a6b'),('Ligament de la dent','Des fibres qui accrochent la dent à l’os.','#7fc8c0'),('Gencive','Protège la base de la dent.','#e88a94'),('Os de la mâchoire','Le socle où la racine est plantée.','#d8c8a8'),('Nerf de la dent','Donne la douleur quand la dent est touchée.','#ffd23f'),('Vaisseaux de la dent','Nourrissent la dent par la pointe des racines.','#e8463a')]
I=[x for x in json.load(open(W+'index.json')) if x['g'] not in('co','cd')]; C0=np.array([0,1.2,0])
for fn,gr,L,S,c in(('oreille-ouverte','co',P,2.3,np.array([.055,1.577,-.004])),('dent-ouverte','cd',[(a,mm(Rd[a]),b,k) for a,b,k in DE],4.2,np.array([0,-.0027,0]))):
    Q=[]
    for nm,ps,ds,col in L:
        vv=[];tt=[];f=0
        for v,t in ps: u=np.unique(t); m=np.zeros(len(v),int); m[u]=range(len(u)); vv.append((v[u]-c)*S+C0); tt.append(m[t]+f); f+=len(u)
        assert nm not in[x['n'] for x in I],nm
        Q.append(dict(n=nm,g=gr,d=ds,k=col,**({'a':.38} if nm=='Trompe d’Eustache' else {}),**enc(np.concatenate(vv),np.concatenate(tt)))); a=np.concatenate(vv); print(nm,sum(map(len,tt)),a.min(0).round(3),a.max(0).round(3))
    json.dump(Q,open(W+fn+'.json','w'),ensure_ascii=False,separators=(',',':')); I+=[dict(n=r['n'],g=gr,d=r['d'],f=fn) for r in Q]
json.dump(I,open(W+'index.json','w'),ensure_ascii=False)
