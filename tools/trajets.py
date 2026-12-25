"""Trajets -> www/trajets.json (lib3.py : lecture et ecriture des maillages)."""
from lib3 import *; import re,base64,json,sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import map_coordinates,gaussian_filter1d
DB={}
# textes : n titre, d duree, t texte, o elements allumes, h hauteur visible (m), a angle, e secondes a l'ecran, c couleur du point
B_='#ff5a4d';V_='#7f9bff'
def E(n,d,t,o,h,a,e,c,**k): return dict(**k,n=n,d=d,t=t,o=o.split('|'),h=h,a=a,e=e,c=c)
TX=[dict(k='bouchee',n='Une bouchée',s='De la bouche à la sortie',r='10 à 73 heures',i='bou',e=[
E('La bouche','Quelques secondes','Les dents écrasent, la langue mélange avec la salive. La salive commence déjà à découper l’amidon du pain ou des pâtes.','Dents|Langue|Glandes salivaires|Voile du palais et luette',.26,1.05,7,'#ffb347'),
E('La gorge et l’œsophage','4 à 6 secondes','L’épiglotte se rabat et protège la trachée. Puis des muscles poussent la bouchée vers le bas, comme une vague.','Pharynx|Épiglotte|Œsophage',.42,.75,8,'#ffb347'),
E('L’estomac','2 à 5 heures','Il brasse la bouchée avec un liquide très acide. Elle devient une bouillie qui sort petit à petit.','Estomac',.3,.35,8,'#ffa53a'),
E('Le début de l’intestin','Quelques minutes','La bile du foie arrive pour les graisses, le suc du pancréas pour le reste. Presque toute la digestion se joue ici et juste après.','Duodénum|Vésicule biliaire et voie biliaire|Pancréas|Intestin grêle',.28,.2,8,'#ffa53a'),
E('L’intestin grêle','2 à 6 heures','Plusieurs mètres de tuyau replié. Les sucres, les graisses, les protéines et les vitamines passent dans le sang et la lymphe.','Intestin grêle',.36,0,14,'#ffb050',m=.8),
E('Le côlon','10 à 59 heures','L’étape la plus longue. Il récupère l’eau et le sel, et ses bactéries s’occupent des fibres.','Côlon|Côlon et rectum|Appendice',.42,.1,11,'#e6a868',m=.7),
E('Le rectum et la sortie','Quand tu y vas','Le rectum se remplit et prévient le cerveau. Un premier anneau de muscle s’ouvre tout seul, le second, c’est toi qui le commandes.','Côlon|Côlon et rectum',.26,1.2,7,'#cf9358')]),
dict(k='air',n='Une bouffée d’air',s='Du nez jusqu’au sang',r='Quelques secondes',i='air',e=[
E('Le nez','','L’air est réchauffé, humidifié et filtré. Les poussières se collent sur la paroi.','Muqueuse du nez|Cartilages du nez',.22,-1.05,7,'#9fe8ff'),
E('La gorge et le larynx','','L’air croise ici la route de la nourriture, puis passe entre les cordes vocales.','Pharynx|Épiglotte|Cartilages du larynx',.26,-.85,7,'#9fe8ff'),
E('La trachée','','Un tuyau tenu ouvert par des anneaux de cartilage. De petits cils remontent les poussières vers la gorge.','Trachée|Trachée et bronches principales',.32,-.4,7,'#9fe8ff'),
E('Les bronches','','Elles se divisent une vingtaine de fois, de plus en plus fines, jusqu’au bout du poumon.','Bronches|Poumon droit|Poumons',.34,-.25,8,'#9fe8ff'),
E('Les alvéoles','Moins d’une seconde','De minuscules sacs entourés de sang, trop petits pour être dessinés ici. La paroi fait environ un millième de millimètre : l’oxygène passe, le gaz carbonique sort.','Poumon droit|Poumons',.16,-.3,8,'#d9f4ff'),
E('La veine pulmonaire','','L’oxygène est maintenant dans le sang, accroché aux globules rouges. Le sang devient rouge vif.','Veines pulmonaires',.24,-.25,7,B_),
E('Le cœur','','Le côté gauche du cœur reçoit ce sang et l’envoie dans tout le corps. La suite se voit dans « Le sang ».','Cœur',.24,.15,7,B_)]),
dict(k='sang',n='Le sang',s='Du cœur au pied, et retour',r='Environ 1 minute au repos',i='Artères',e=[
E('Le départ','','Le ventricule gauche se serre et pousse le sang dans l’aorte. Au repos, il fait ça plus d’une fois par seconde.','Cœur',.24,.2,6,B_),
E('L’aorte','','La plus grosse artère du corps. Elle fait une boucle au-dessus du cœur puis descend devant la colonne.','Crosse de l’aorte|Aorte thoracique|Aorte abdominale',.55,.35,8,B_),
E('L’artère de la cuisse','','Le sang passe à l’aine. C’est un des endroits où un médecin peut sentir le pouls.','Artère iliaque commune|Artère iliaque externe|Artère fémorale',.6,.35,8,B_),
E('L’artère de la jambe','','Elle passe derrière le genou, puis derrière la cheville, et arrive sous le pied.','Artère poplitée|Artère tibiale postérieure|Artères plantaires',.6,.8,8,B_),
E('Les capillaires','Quelques secondes','Des vaisseaux plus fins qu’un cheveu, trop petits pour être dessinés ici. Le sang y laisse son oxygène et reprend les déchets.','Artères plantaires|Veines du pied',.2,.9,8,'#c07ad0'),
E('Les veines de la jambe','','Il faut remonter. Le mollet serre les veines à chaque pas, et de petites valves empêchent le sang de redescendre.','Veines du pied|Veines profondes de la jambe|Veine poplitée|Veine fémorale|Veine iliaque externe',.75,.7,10,V_),
E('La veine cave','','La grande veine qui ramène au cœur le sang du ventre et des jambes.','Veine cave inférieure',.42,.2,7,V_),
E('Le cœur droit','','Le sang entre dans l’oreillette droite, passe dans le ventricule droit et repart aussitôt vers les poumons.','Cœur',.24,-.1,7,V_),
E('Vers le poumon','','Ici, c’est une artère qui porte le sang pauvre en oxygène. C’est l’inverse du reste du corps.','Artères pulmonaires|Poumon droit|Poumons',.3,-.25,7,V_),
E('Dans le poumon','Moins d’une seconde','Le sang frôle l’air des alvéoles, reprend de l’oxygène et rend le gaz carbonique.','Poumon droit|Poumons',.16,-.3,7,'#c07ad0'),
E('Le retour','Le tour est fini','Le sang rechargé revient dans le cœur gauche, et ça repart.','Veines pulmonaires|Cœur',.26,0,8,B_)]),
dict(k='signal',n='Un ordre au doigt',s='Du cerveau jusqu’à la main',r='Environ 2 centièmes de seconde',i='sig',e=[
E('Le cortex moteur','Départ','L’ordre de bouger la main gauche part du côté droit du cerveau, dans la zone réservée à la main.','Gyrus précentral (cortex moteur)',.24,-.7,7,'#ffe45c'),
E('À travers le cerveau','','Le signal descend dans un seul long câble : la même cellule nerveuse va du cortex jusqu’à la moelle.','Thalamus|Mésencéphale|Pont',.24,-.55,7,'#ffe45c'),
E('Le croisement','','En bas du tronc cérébral, la plupart des câbles changent de côté. C’est pour ça que le cerveau droit commande la main gauche.','Pont|Bulbe rachidien',.14,.15,7,'#ffe45c'),
E('La moelle épinière','Moins d’un centième de seconde','Le signal descend dans le cou, puis passe à une deuxième cellule nerveuse, qui ira jusqu’au muscle.','Bulbe rachidien|Moelle épinière',.24,.5,7,'#ffe45c'),
E('La sortie du cou','','Le nerf sort entre deux vertèbres, passe sous la clavicule et rejoint les autres nerfs du bras.','Racines antérieures des nerfs spinaux|Racines du plexus brachial|Tronc inférieur du plexus brachial|Division antérieure du tronc inférieur',.26,.35,7,'#ffe45c'),
E('Le nerf médian','50 à 70 mètres par seconde','Il descend le long du bras, passe au pli du coude, puis dans le canal carpien, au poignet.','Nerf médian',.55,.3,9,'#ffe45c'),
E('La main','Arrivée','Le nerf touche un petit muscle de la paume. Le muscle se serre et plie la base du doigt. Le nerf qui va jusqu’au bout, lui, remonte le toucher.','Nerfs digitaux palmaires communs (médian)|Muscles lombricaux de la main|Phalanges de la main',.2,.15,9,'#ffe45c')])]
def get(name,f,z=None):
    k=(f,z)
    if f not in DB: DB[f]=load(f)
    r=[x for x in DB[f] if x['n']==name and (z is None or x.get('z') in(None,z))]; assert r,(name,f,z); return dec(r[0])
def grid():
    r=load('forme'); r=r[0] if isinstance(r,list) else r; u=np.frombuffer(base64.b64decode(r['d']),'<i2').astype(float); n=r['n']; d=np.cumsum(u.reshape(-1,n[1]),1).reshape(3,n[0],n[2],n[1])*1e-4
    def f(P): P=np.atleast_2d(np.asarray(P,float)); c=((P-np.array(r['o']))/r['h'])[:,[0,2,1]].T; return P+np.stack([map_coordinates(d[k],c,order=1,mode='nearest') for k in range(3)],1)
    return f
bend=grid()
def resamp(P,n=None,step=.004):
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=n or max(2,int(s[-1]/step)+1); u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,P[:,k]) for k in range(3)],1)
def smooth(P,s=2.): 
    P=np.asarray(P); return np.stack([gaussian_filter1d(P[:,k],s,mode='nearest') for k in range(3)],1) if len(P)>4 else P
def tube(meshes,A,B,side=0,gap=.006,rad=.03,sm=3,tol=.03,it=4,step=.004,own=False,pen=4):
    """plus court chemin sur les surfaces de A a B (saut possible entre pieces voisines), puis recentrage coupe par coupe"""
    from scipy.sparse.csgraph import connected_components
    V=[];E=[];W=[];n=0
    for m,(v,t) in enumerate(meshes):
        if side: t=t[(v[t][:,:,0].mean(1)*side)>-.006]
        if not len(t): continue
        us,t2=np.unique(t,return_inverse=True); v=v[us]; t=t2.reshape(-1,3); u,i=np.unique(np.round(v,5),axis=0,return_inverse=True); t=i.ravel()[t]; V.append(u); E.append(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]+n); W+=[m]*len(u); n+=len(u)
    V=np.concatenate(V);E=np.concatenate(E);W=np.array(W); w=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)+1e-7
    _,lab=connected_components(coo_matrix((w,(E[:,0],E[:,1])),(n,n)),directed=False)
    C=[np.where(lab==c)[0] for c in range(lab.max()+1)]; C=[c for c in C if len(c)>8]; bb=[(V[c].min(0)-gap,V[c].max(0)+gap) for c in C]; T=[cKDTree(V[c]) for c in C]; J=[]
    for i in range(len(C)):
        for j in range(i+1,len(C)):
            if (bb[i][0]>bb[j][1]).any() or (bb[j][0]>bb[i][1]).any(): continue
            d,k=T[j].query(V[C[i]],distance_upper_bound=gap); q=np.where(np.isfinite(d))[0]
            if len(q): q=q[d[q].argsort()[:40]]; J+=[(C[i][x],C[j][k[x]],d[x]*pen+.002) for x in q]
    J=np.array(J).reshape(-1,3); r=np.r_[E[:,0],J[:,0].astype(int)];c=np.r_[E[:,1],J[:,1].astype(int)];w=np.r_[w,J[:,2]]
    G=coo_matrix((np.r_[w,w],(np.r_[r,c],np.r_[c,r])),(n,n)).tocsr(); G.data=np.where(G.data>0,G.data,1e-7); kt=cKDTree(V)
    a=kt.query(A)[1];b=kt.query(B)[1]; dA,pre=dijkstra(G,directed=False,indices=a,return_predecessors=True)
    if not np.isfinite(dA[b]):
        q=np.where(np.isfinite(dA))[0]; b=q[np.linalg.norm(V[q]-B,axis=1).argmin()]; print('   COUPE a',np.linalg.norm(V[b]-B).round(3),V[b].round(3),'piece',W[b])
    p=[b]
    while p[-1]!=a: p.append(pre[p[-1]])
    p=np.array(p[::-1]); S=V[p]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; k=max(4,int(l[-1]/step)+1); u=np.linspace(0,l[-1],k)
    P=np.stack([np.interp(u,l,S[:,x]) for x in range(3)],1); D=np.interp(u,l,dA[p]); O_=W[p][np.abs(l[None]-u[:,None]).argmin(1)]; e=~np.isfinite(dA); dd=np.where(e,1e9,dA)
    P=smooth(P,sm)
    for z in range(it):
        tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-12; Q=P.copy()
        for i in range(k):
            q=np.array(kt.query_ball_point(P[i],rad),int)
            if not len(q): continue
            q=q[(abs(dd[q]-D[i])<tol)]; x=V[q]-P[i]; h=x@tg[i]; f=abs(h)<.006; 
            if f.sum()<5: continue
            x=x[f]-h[f][:,None]*tg[i]; o=x-x.mean(0); U,s_,R=np.linalg.svd(o,full_matrices=False); c=o@R.T; Q[i]=P[i]+x.mean(0)+((c.max(0)+c.min(0))/2)@R
        P=smooth(Q,sm)
    return (P,O_) if own else P
def cat(*L): return np.concatenate([np.atleast_2d(x) for x in L])
def soft(P,s=1.6,step=.004): return resamp(smooth(resamp(P,step=step),s),step=step)
O=lambda n,z='h':get(n,'organes',z)
def comp(name,f,z,test):
    from scipy.sparse.csgraph import connected_components
    v,t=get(name,f,z); u,i=np.unique(np.round(v,5),axis=0,return_inverse=True); q=i.ravel()[t]; k,l=connected_components(coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(u),)*2),directed=False)
    return [(u,q[l[q[:,0]]==j]) for j in range(k) if test(u[l==j])]
def join(*S):
    """met bout a bout des morceaux en adoucissant les raccords ; rend les points et l'indice de debut de chaque morceau"""
    P=[];I=[]
    for s in S: I.append(sum(map(len,P))); P.append(np.asarray(s))
    return np.concatenate(P),I
F=lambda s:(bend if s=='f' else np.asarray)
def bouchee(s):
    m=cat([0,1.531,.128],[0,1.531,.100],[0,1.532,.080],[0,1.543,.060],[0,1.543,.036],[0,1.530,.014]); ph=cat([0,1.505,.006],[0,1.488,.0],[0,1.474,-.006])
    oe=tube([O('Œsophage')],[0,1.474,-.006],[.014,1.196,.0],rad=.02); d0=np.array([-.012,1.140,.042])
    es=soft(cat(oe[-1],[.030,1.190,.012],[.055,1.170,.030],[.052,1.140,.050],[.025,1.127,.056],d0),2)
    if s=='h':
        du=tube([O('Duodénum')],d0,[.030,1.10,.02],rad=.024,tol=.03); G=tube([O('Intestin grêle')],du[-1],[-.075,.965,.03],rad=.017,tol=.025,sm=2)
        co=tube([O('Côlon')],[-.095,.945,.0],[0,.800,-.055],rad=.045,tol=.06,sm=4)
    else:
        nf=lambda *k:comp('Intestin grêle','femme-organes','f',lambda w:len(w) in k); p0=bend(d0)[0]
        q=np.concatenate([x[0][np.unique(x[1])] for x in nf(410)]); z=lambda x,y:q[np.linalg.norm(q[:,:2]-[x,y],axis=1)<.011][:,2]; W=[[-.026,1.070],[-.031,1.084],[-.043,1.086],[-.055,1.075],[-.056,1.058],[-.047,1.042],[-.040,1.032]]
        du=soft(cat(p0,*[[x,y,(z(x,y).min()+z(x,y).max())/2] for x,y in W]),2); G=tube(nf(410,1457,148),du[-1],[-.079,.955,.012],rad=.017,tol=.025,sm=2,gap=.012)
        co=tube([get('Côlon et rectum','femme-organes','f')],[-.10,.925,.0],[-.01,.782,-.07],rad=.045,tol=.06,sm=4)
    f=F(s); return [f(soft(m)),f(soft(cat(ph,oe),2)),f(es),du,G,co]
AR=lambda *n:[get(x,'arteres') for x in n]
VE=lambda *n:[get(x,'veines',None if x!='Veine iliaque interne' else 'h') for x in n]
NE=lambda *n:[get(x,'nerfs') for x in n]
def cut(P,o,k): 
    """coupe un trajet au premier point ou l'on entre dans chaque piece demandee"""
    i=[0]+[int(np.where(o>=x)[0][0]) for x in k]+[len(P)]; return [P[a:b] for a,b in zip(i,i[1:])]
def cotes(s):
    """le rectum commence a la fin de la derniere boucle, 9 cm avant la sortie"""
    b=bouchee(s); c=b[5]; l=np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1)[::-1])[::-1]; k=int((l>.09).sum()); return b[:5]+[c[:k],c[k:]]
def air(s):
    f=F(s); n=soft([[-.006,1.548,.118],[-.007,1.556,.106],[-.008,1.563,.085],[-.007,1.566,.060],[-.004,1.564,.038],[0,1.556,.022]]); g=soft([[0,1.545,.014],[0,1.525,.008],[0,1.505,.010],[0,1.490,.014]]); l=soft([[0,1.480,.013],[0,1.470,.010],[0,1.460,.006]])
    end=np.array([-.085,1.215,-.035]); P,o=tube([O('Trachée'),get('Bronches','organes')],[0,1.455,.004],end,rad=.016,tol=.03,sm=2,gap=.012,own=True); a,b=cut(P,o,[1]); v=tube(VE('Veines pulmonaires'),b[-1],[-.012,1.305,-.015],rad=.010,gap=.012,sm=2)
    G=np.r_[g,l]; fa=fb=None
    if s=='f':
        t=tube([get('Trachée et bronches principales','femme-organes','f')],[0,1.424,-.01],[-.045,1.285,-.04],rad=.016,tol=.03,sm=2,gap=.012); bb=bend(b); d=np.linalg.norm(bb[:,None]-t[None],axis=2); j=int(d[len(bb)//5:].min(1).argmin())+len(bb)//5; k=int(d[j].argmin()); q=np.argmax(t[:,1]<t[:,1].min()*.45+t[:,1].max()*.55); print('  jonction',d[j,k].round(3),t[[0,q,k]].round(3).tolist(),bend(l)[-1].round(3)); fa=t[:q]; fb=soft(np.r_[t[q:k],bb[j+2:]],1.5)
    r=[n,G,a,b,b[-1]+np.array([[.0,.0,.0],[.004,.003,0],[.002,.006,.003],[-.002,.003,.002]]),v,soft(cat(v[-1],[-.001,1.317,.003],[.014,1.290,.012],[.047,1.282,.017]))]; r=[f(x) for x in r]
    if s=='f': r[2]=fa;r[3]=fb
    return r
def sang(s):
    f=F(s); lv=soft([[.055,1.268,.030],[.040,1.285,.020],[.014,1.300,.026],[.003,1.312,.029]]); L=['Crosse de l’aorte','Aorte thoracique','Aorte abdominale']; J=['Artère iliaque commune','Artère iliaque externe','Artère fémorale','Artère poplitée','Artère tibiale postérieure','Artères plantaires']
    a=tube(AR(*L),[-.010,1.335,.028],[.004,1.032,.030],rad=.02,gap=.012); P,o=tube(AR(*J),[.004,1.032,.030],[.075,.030,.030],side=1,rad=.014,gap=.012,own=True); c1,c2=cut(P,o,[3])
    V=['Veines du pied','Veines profondes de la jambe','Veine poplitée','Veine fémorale','Veine iliaque externe','Veine iliaque interne','Veine cave inférieure']; P,o=tube(VE(*V),[.080,.020,.040],[.0,1.255,.018],side=1,rad=.013,gap=.02,own=True); v1,v2=cut(P,o,[6])
    cap=soft(cat(c2[-1],[.090,.026,.040],[.094,.022,.052],[.086,.020,.050],v1[0]),1)
    rh=soft(cat(v2[-1],[-.020,1.270,.020],[-.022,1.286,.030],[-.002,1.270,.038],[.028,1.268,.050],[.018,1.300,.054],[.008,1.328,.051],[.004,1.345,.035]),1.2)
    end=np.array([-.085,1.215,-.035]); p=tube(AR('Artères pulmonaires'),[-.02,1.345,.005],end,rad=.012,gap=.012,sm=2); v=tube(VE('Veines pulmonaires'),p[-1],[-.012,1.305,-.015],rad=.010,gap=.012,sm=2); k=soft(cat(p[-1],p[-1]+[-.004,-.004,.004],v[0]+[-.004,-.002,.004],v[0]),1,.002)
    return [f(x) for x in(lv,a,c1,c2,cap,v1,v2,rh,p,k,np.r_[v,soft(cat(v[-1],[-.001,1.317,.003],[.014,1.290,.012],[.047,1.275,.024]))])]
def signal(s):
    f=F(s); c=soft([[-.040,1.686,-.012],[-.037,1.676,-.012],[-.033,1.662,-.011]]); d=soft([[-.030,1.650,-.010],[-.024,1.632,-.008],[-.017,1.617,-.003],[-.012,1.607,.0],[-.008,1.590,-.002],[-.005,1.572,-.008],[-.004,1.560,-.014]]); x=soft([[-.003,1.554,-.016],[.000,1.547,-.019],[.003,1.538,-.023]],1,.002)
    P,o=tube(NE('Moelle épinière','Racines antérieures des nerfs spinaux','Racines du plexus brachial','Tronc inférieur du plexus brachial','Division antérieure du tronc inférieur','Nerf médian','Nerfs digitaux palmaires communs (médian)'),[0,1.535,-.02],[.288,.790,.04],side=1,rad=.012,gap=.02,sm=2,own=True)
    r=int(np.where((o==1)&(P[:,1]<1.47))[0][0]); m=int(np.where(o==5)[0][0]); h=int(np.where(o==6)[0][0]); q=get('Muscles lombricaux de la main','muscles')[0]; q=q[q[:,0]>0]; w=q[np.linalg.norm(q-P[-1],axis=1)<.016]; return [f(y) for y in(c,d,x,P[2:r],P[r:m],P[m:h],np.r_[P[h:],soft(cat(P[-1],w.mean(0) if len(w) else P[-1]+[.003,-.004,0]),1,.002)])]
if __name__=='__main__':
    ALL=dict(bouchee=cotes,air=air,sang=sang,signal=signal); D={}
    for s in 'hf':
        for k,fn in ALL.items():
            S=fn(s); print(s,k,[round(float(np.linalg.norm(np.diff(x,axis=0),axis=1).sum()),3) for x in S],'raccords',[round(float(np.linalg.norm(b[0]-a[-1])),3) for a,b in zip(S,S[1:])])
            # un seul fil regulier, adouci seulement autour des raccords
            c=np.cumsum([0]+[len(x) for x in S]); A=np.concatenate(S); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; m=int(L[-1]/.003)+1; u=np.linspace(0,L[-1],m); P=np.stack([np.interp(u,L,A[:,j]) for j in range(3)],1); w=np.zeros(m)
            for q in c[1:-1]: w=np.maximum(w,np.exp(-((u-(L[q-1]+L[q])/2)/.022)**2))
            for _ in range(3): P=P+(smooth(P,2.6)-P)*w[:,None]
            I=[int(np.searchsorted(u,L[q])) for q in c[:-1]]; D.setdefault(k,{})[s]=dict(i=I,p=np.round(P*1e4).astype(int).ravel().tolist())
    json.dump(dict(t=TX,p=D),open(W+'trajets.json','w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False); import os; print(os.path.getsize(W+'trajets.json')//1024,'Ko')
