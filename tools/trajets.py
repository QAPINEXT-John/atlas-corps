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
E('Le début de l’intestin','','La bile du foie arrive pour les graisses, le suc du pancréas pour le reste. Presque toute la digestion se joue ici et juste après.','Duodénum|Vésicule biliaire et voie biliaire|Pancréas|Intestin grêle',.28,.2,8,'#ffa53a'),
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
E('Les capillaires','','Des vaisseaux plus fins qu’un cheveu, trop petits pour être dessinés ici. Le sang y laisse son oxygène et reprend les déchets.','Artères plantaires|Veines du pied',.2,.9,8,'#c07ad0'),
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
DIG='Dents|Langue|Pharynx|Œsophage';INT='Estomac|Duodénum|Intestin grêle';FOI='Foie|Veine porte et veines digestives|Veines du foie';COP='Cœur|Artères pulmonaires|Veines pulmonaires';REI='Reins|Artères rénales|Uretères et bassinets|Uretères';VES='Vessie|Uretères et bassinets|Uretères'
U_='#ffd45c';S_='#8ef0c0';N_='#ffe45c';P1='#7fe3d0';P2='#ff9ecb';P3='#a8d8ff';P4='#ffc27a';P5='#c9b0ff'
TX+=[dict(k='urine',n='L’urine',s='Du rein à la sortie',r='Environ 1,7 litre par jour',i='Veines',e=[
E('L’arrivée au rein','','Le sang quitte l’aorte et entre dans les reins. Tout ton sang y passe environ 300 fois par jour.','Aorte abdominale|Artères rénales|Reins',.3,.3,7,B_),
E('Le filtre','','Le rein laisse passer l’eau et les petits déchets, puis reprend presque tout ce qui est utile. Ce qui reste, c’est l’urine.','Reins|Uretères et bassinets|Uretères',.17,.5,8,U_),
E('L’uretère','','Un tuyau fin comme une paille. Ses muscles poussent l’urine par petites vagues, même quand tu es allongé.','Uretères et bassinets|Uretères',.34,.35,8,U_),
E('La vessie','Envie dès 150 à 250 ml','Elle se gonfle comme un ballon. Des nerfs dans sa paroi préviennent le cerveau quand elle se remplit.','Vessie',.18,.5,8,U_),
E('La sortie','Quand tu y vas','La vessie se serre et les anneaux de muscle s’ouvrent. L’urètre est beaucoup plus court chez la femme.','Vessie|Urètre',.2,1.15,7,U_)]),
dict(k='son',n='Un son',s='De l’oreille au cerveau',r='1 à 2 centièmes de seconde',i='son',e=[
E('Le conduit de l’oreille','','Le son est une vibration de l’air. Il entre par l’oreille gauche et arrive sur le tympan, une peau fine et tendue.','Os temporaux',.2,.95,7,S_),
E('Les trois osselets','','Marteau, enclume, étrier : les plus petits os du corps. Ils transmettent la vibration et la renforcent.','Osselets de l’oreille',.05,.95,7,S_),
E('La cochlée','','Un petit escargot rempli de liquide, dans l’os. Des cellules à cils y changent la vibration en signal nerveux. Pour la voir, ouvre l’oreille dans « Ouvrir ».','Osselets de l’oreille|Nerf cochléaire',.06,.8,8,S_),
E('Le nerf de l’audition','','Il rejoint le tronc cérébral, qui compare les deux oreilles. C’est comme ça que tu sais d’où vient un bruit.','Nerf cochléaire|Nerf vestibulocochléaire (VIII)|Pont|Bulbe rachidien',.12,.5,8,N_),
E('Le relais','','Une grande partie du signal change de côté et monte vers le thalamus, qui trie ce qui arrive au cortex.','Colliculus|Mésencéphale|Thalamus',.16,.3,7,N_),
E('Le cortex auditif','Arrivée','Le cerveau reconnaît une voix, une musique, un klaxon. Chaque oreille prévient les deux côtés, mais surtout le côté opposé.','Gyrus temporaux transverses (cortex auditif)',.22,-.6,8,N_)]),
dict(k='brulure',n='Une brûlure',s='Du doigt au bras qui se retire',r='Environ 8 centièmes de seconde',i='feu',e=[
E('Le doigt touche','Départ','Des terminaisons nerveuses dans la peau sentent la chaleur dangereuse.','Nerfs digitaux palmaires propres (médian)|Phalanges de la main',.17,.2,6,'#ff7a45'),
E('L’alerte remonte','','Le signal file dans la main, puis dans le nerf médian, tout le long du bras.','Nerfs digitaux palmaires communs (médian)|Nerf médian',.55,.3,8,'#ff7a45'),
E('L’entrée dans la moelle','','Il entre par l’arrière de la moelle, au niveau du cou. Et là, pas besoin d’attendre le cerveau.','Division antérieure du tronc moyen|Tronc moyen du plexus brachial|Racines du plexus brachial|Racines postérieures des nerfs spinaux|Moelle épinière',.24,.45,8,'#ff7a45'),
E('L’ordre repart','','La moelle décide toute seule. L’ordre sort par l’avant et part vers le muscle qui plie le coude.','Moelle épinière|Racines antérieures des nerfs spinaux|Racines du plexus brachial|Tronc supérieur du plexus brachial|Division antérieure du tronc supérieur|Nerf musculocutané',.3,.4,8,N_),
E('Le bras se retire','7 à 9 centièmes de seconde','Le biceps se serre, le coude se plie, la main s’éloigne. C’est un réflexe.','Nerf musculocutané|Muscle biceps brachial|Muscle brachial',.38,.35,7,N_),
E('Et la douleur ?','Un peu après','Pendant ce temps, une copie du signal change de côté et monte au cerveau. Tu as mal alors que ta main a souvent déjà bougé.','Moelle épinière|Bulbe rachidien|Pont|Mésencéphale|Thalamus|Gyrus postcentral (cortex du toucher)',.32,-.35,9,'#ff7a45',j=1)]),
dict(k='para',g=1,n='Paracétamol',s='Pour la douleur et la fièvre',r='Pic dans le sang : 30 à 60 minutes',i='pil',e=[
E('Avaler','Quelques secondes','Le comprimé descend avec l’eau. Il ne fait encore rien.',DIG,.42,.75,7,P1),
E('L’estomac et l’intestin','','Il se dissout, puis traverse la paroi du début de l’intestin pour entrer dans le sang.',INT,.34,.25,8,P1),
E('Le foie','','Tout ce qui vient de l’intestin passe d’abord ici. Le foie en transforme déjà une partie. À dose trop forte, c’est lui que le paracétamol abîme.',FOI,.32,.1,8,P1),
E('Le cœur et les poumons','','Le sang fait un tour par les poumons, puis le cœur l’envoie partout.',COP,.3,0,8,P1),
E('Vers la tête','','Une partie monte par la carotide, dans le cou. Le reste va dans tout le corps.','Crosse de l’aorte|Artère carotide commune|Artère carotide interne|Artère cérébrale moyenne',.42,.45,7,P1),
E('Le cerveau','','C’est surtout ici qu’il agit : la douleur est moins ressentie et la fièvre baisse. Son action exacte n’est pas encore totalement comprise.','Thalamus|Hypothalamus|Insula|Gyrus cingulaire|Artère cérébrale moyenne',.2,.6,9,P1),
E('Le départ','','Le foie finit de le transformer et les reins le jettent dans l’urine. Il en reste moitié moins toutes les deux heures environ.',REI+'|Vessie',.36,.3,8,P1,j=1)]),
dict(k='ibu',g=1,n='Ibuprofène',s='Anti-inflammatoire, exemple d’un genou gonflé',r='Pic dans le sang : 1 à 2 heures',i='pil',e=[
E('Avaler','Quelques secondes','Même départ que tous les comprimés : la bouche, puis l’œsophage.',DIG,.42,.75,6,P2),
E('L’estomac et l’intestin','','Il passe dans le sang ici. Il peut aussi irriter l’estomac, car il bloque une substance qui le protège.',INT,.34,.25,8,P2),
E('Le foie','','Premier passage obligé. C’est aussi le foie qui le détruira petit à petit.',FOI,.32,.1,7,P2),
E('Le cœur et les poumons','','Le sang repasse par les poumons avant de partir dans tout le corps.',COP,.3,0,8,P2),
E('Vers la jambe','','Le médicament ne sait pas où tu as mal. Il va partout, et une partie arrive au genou.','Aorte thoracique|Aorte abdominale|Artère iliaque commune|Artère iliaque externe|Artère fémorale',.6,.35,9,P2),
E('Le genou gonflé','','Il bloque la fabrication des prostaglandines, les substances qui font gonfler, chauffer et faire mal.','Artère poplitée|Capsule du genou|Ménisque médial|Ménisque latéral',.24,.7,9,P2)]),
dict(k='spray',g=1,n='Spray pour l’asthme',s='Il va droit dans les bronches',r='Quelques minutes',i='air',e=[
E('Une bouffée','','Le produit est inspiré par la bouche en même temps que l’air. Une partie se dépose sur la langue et la gorge.','Langue|Voile du palais et luette|Pharynx',.24,1,7,P3),
E('La trachée','','Pas de foie, pas de grand détour : il suit simplement l’air.','Pharynx|Cartilages du larynx|Trachée|Trachée et bronches principales',.32,-.4,7,P3),
E('Les bronches','','Pendant une crise, les muscles autour des bronches se serrent et l’air passe mal.','Bronches|Poumon droit|Poumons',.34,-.25,8,P3),
E('Le passage s’ouvre','Quelques minutes','Le salbutamol fait lâcher ces petits muscles, les bronches s’élargissent. L’air repasse et la respiration siffle moins.','Bronches',.14,-.3,9,P3)]),
dict(k='langue',g=1,n='Sous la langue',s='La trinitrine, pour le cœur',r='1 à 3 minutes',i='pil',e=[
E('Sous la langue','','Ici la paroi est très fine et pleine de vaisseaux. Le produit passe dans le sang sans être avalé.','Langue|Glandes salivaires',.2,1.05,8,P4),
E('Le raccourci','','Il descend directement vers le cœur par les veines du cou. Avalé, il serait en grande partie détruit par le foie.','Veine jugulaire interne|Veines brachiocéphaliques|Veine cave supérieure',.3,.3,8,P4),
E('Le cœur et les poumons','','Un seul tour par les poumons, et il est prêt à agir.',COP,.3,0,8,P4),
E('Les artères du cœur','','Il détend les artères qui nourrissent le cœur : plus de sang arrive au muscle.','Cœur|Artère coronaire gauche|Artère coronaire droite',.2,.35,8,P4),
E('Les veines du corps','','Surtout, il élargit les veines. Moins de sang revient d’un coup, et le cœur force moins. La douleur de l’angine de poitrine s’en va.','Veine cave inférieure|Veine iliaque externe|Veine fémorale|Aorte abdominale',.6,.3,9,P4,j=1)]),
dict(k='antibio',g=1,n='Antibiotique',s='Exemple d’une infection urinaire',r='Agit dans la vessie environ 2 jours',i='pil',e=[
E('Avaler','Quelques secondes','L’exemple ici est la fosfomycine, une poudre à boire donnée pour certaines cystites.',DIG,.42,.75,7,P5),
E('L’estomac et l’intestin','','Une partie seulement passe dans le sang. Le reste continue dans l’intestin et sort avec les selles.',INT,.34,.25,8,P5),
E('Le foie','','Elle le traverse sans être transformée. D’autres antibiotiques, eux, y sont en partie détruits.',FOI,.32,.1,7,P5),
E('Le cœur et les poumons','','Comme tout ce qui entre dans le sang, elle fait le tour complet.',COP,.3,0,7,P5),
E('Le rein','','Le rein la sort du sang et la concentre dans l’urine. Exactement là où sont les bactéries.','Aorte thoracique|Aorte abdominale|'+REI,.36,.35,9,P5),
E('La vessie','','Elle empêche les bactéries de fabriquer leur paroi, et elles meurent. Un antibiotique ne fait rien contre un virus, comme le rhume.',VES,.24,.45,9,P5)])]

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
def lisse(S,step=.003,ray=.022):
    """un seul fil regulier, adouci seulement autour des raccords ; rend les points et le debut de chaque morceau"""
    c=np.cumsum([0]+[len(x) for x in S]); A=np.concatenate(S); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; m=max(4,int(L[-1]/step)+1); u=np.linspace(0,L[-1],m); P=np.stack([np.interp(u,L,A[:,j]) for j in range(3)],1); w=np.zeros(m)
    for q in c[1:-1]: w=np.maximum(w,np.exp(-((u-(L[q-1]+L[q])/2)/ray)**2))
    for _ in range(3): P=P+(smooth(P,2.6)-P)*w[:,None]
    return P,[int(np.searchsorted(u,L[q])) for q in c[:-1]]
fil=lambda *S:lisse([np.atleast_2d(x) if len(np.atleast_2d(x))>1 else np.repeat(np.atleast_2d(x),2,0) for x in S])[0]
MEMO={}
def memo(k,f): 
    if k not in MEMO: MEMO[k]=f()
    return MEMO[k]
def brut(): return memo('sang',lambda:sang('h'))
def poumons(): lv,a,c1,c2,cap,v1,v2,rh,p,k,v=brut(); return fil(rh,p,k,v)
def avaler(s):
    """bouche, estomac et debut de l'intestin, veine porte et foie, coeur et poumons"""
    f=F(s); b=memo('b'+s,lambda:bouchee(s)); po=tube(VE('Veine porte et veines digestives'),[.03,1.09,.04],[-.02,1.198,.03],rad=.014,gap=.012); foie=soft([[-.022,1.192,.028],[-.045,1.204,.022],[-.052,1.216,.016],[-.030,1.230,.018],[-.010,1.243,.020]])
    return [fil(b[0],b[1]),fil(b[2],b[3][:max(8,int(len(b[3])*.8))],f(po[:3])),f(fil(po[2:],foie)),f(poumons())]
def rein(s):
    f=F(s); R=f(tube(AR('Aorte abdominale','Artères rénales'),[.008,1.205,-.01],[.055,1.115,-.02],side=1,rad=.012,gap=.012))
    if s=='h': m=[[.058,1.122,-.022],[.070,1.116,-.022],[.064,1.106,-.019]]; U=tube([O('Uretères et bassinets')],[.062,1.110,-.018],[.02,.873,-.03],side=1,rad=.012); V=[[.022,.872,-.024],[.008,.860,-.006],[0,.850,.004],[0,.838,-.006]]; X=np.r_[tube([O('Urètre')],[0,.831,-.012],[0,.755,.088],rad=.008,sm=2),[[0,.758,.0865],[0,.745,.0885],[0,.733,.089]]]
    else: m=[[.075,1.050,-.055],[.084,1.040,-.054],[.074,1.032,-.048]]; U=tube([get('Uretères','femme-organes','f')],[.075,1.045,-.05],[.01,.812,-.02],side=1,rad=.012,gap=.012); V=[[.014,.814,-.006],[.0,.810,.012],[-.012,.804,.022],[-.012,.793,.0]]; X=soft([[-.012,.784,-.003],[-.012,.766,.004],[-.012,.748,.012],[-.012,.736,.015]])
    return [R,soft(m),U,soft(V),X]
def urine(s): return rein(s)
def son(s):
    f=F(s); N=tube(NE('Nerf cochléaire','Nerf vestibulocochléaire (VIII)'),[.038,1.581,.001],[.007,1.58,-.015],side=1,rad=.006,gap=.008,step=.002,sm=2)
    return [f(soft(x,1.2,.002)) for x in([[.100,1.588,-.004],[.085,1.584,-.008],[.068,1.583,-.007],[.053,1.582,-.006]],[[.050,1.582,-.006],[.047,1.583,-.006],[.044,1.582,-.006],[.041,1.581,-.004]],[[.040,1.580,-.002],[.038,1.5825,.001],[.036,1.581,.003],[.0355,1.579,.001],[.037,1.580,-.001]])]+[f(np.r_[N,[[.008,1.580,-.017]]]),f(soft([[.005,1.583,-.018],[-.002,1.590,-.018],[-.008,1.602,-.017],[-.012,1.612,-.018],[-.017,1.617,-.018]],1.2,.002)),f(soft([[-.022,1.620,-.016],[-.032,1.627,-.012],[-.040,1.632,-.010],[-.047,1.634,-.009]],1.2,.002))]
def brulure(s):
    f=F(s); P,o=tube(NE('Nerfs digitaux palmaires propres (médian)','Nerfs digitaux palmaires communs (médian)','Nerf médian','Division antérieure du tronc moyen','Tronc moyen du plexus brachial','Racines du plexus brachial','Racines postérieures des nerfs spinaux','Moelle épinière'),[.31,.71,.08],[.001,1.48,-.03],side=1,rad=.01,gap=.02,sm=2,own=True); a,b,c=cut(P,o,[1,3])
    M=tube(NE('Moelle épinière','Racines antérieures des nerfs spinaux','Racines du plexus brachial','Tronc supérieur du plexus brachial','Division antérieure du tronc supérieur'),[.001,1.49,-.025],[.11,1.4,-.02],side=1,rad=.01,gap=.02,sm=2); Q=tube(NE('Nerf musculocutané'),[.176,1.311,-.01],[.21,1.2,-.02],rad=.008); br=soft([M[-1],[.125,1.385,-.020],[.150,1.350,-.014],[.172,1.318,-.011],Q[0]]); bi=soft([Q[-1],[.207,1.205,-.016],[.204,1.190,-.010]],1,.002)
    up=np.r_[soft([[.001,1.478,-.024],[-.003,1.488,-.024],[-.004,1.505,-.024],[-.004,1.530,-.022],[-.006,1.558,-.018],[-.008,1.585,-.014],[-.011,1.605,-.012],[-.016,1.620,-.012]]),soft([[-.022,1.635,-.014],[-.032,1.660,-.020],[-.040,1.680,-.026]])]
    return [f(a),f(b),f(c),f(fil(M,br,Q[:5])),f(fil(Q[4:],bi)),f(up)]
def tete(): return tube(AR('Crosse de l’aorte','Artère carotide commune','Artère carotide interne','Artère cérébrale moyenne'),[-.010,1.335,.028],[.055,1.65,.0],rad=.014,gap=.012)
def para(s): f=F(s); r=rein(s); return avaler(s)+[f(fil(brut()[0],tete())),f(soft([[.058,1.636,.003],[.046,1.644,.002],[.032,1.640,-.002],[.018,1.626,-.006],[.012,1.618,-.006]])),fil(*r[:4])]
def ibu(s): f=F(s); lv,a,c1,c2=brut()[:4]; k=c2[c2[:,1]>.485]; return avaler(s)+[f(fil(lv,a,c1)),f(fil(k,soft([k[-1],[.078,.478,-.018],[.074,.474,.0],[.070,.474,.012]])))]
def spray(s):
    f=F(s); r=memo('air'+s,lambda:air(s)); m=f(soft([[0,1.532,.128],[0,1.534,.100],[0,1.540,.070],[0,1.542,.040],[0,1.532,.016]])); b=r[3]; k=int(len(b)*.72); return [m,fil(r[1][len(r[1])//3:],r[2]),b[:k],b[k:]]
def langue(s):
    f=F(s); lv,a,c1,c2,cap,v1,v2,rh,p,k,v=brut(); j=tube(VE('Veine jugulaire interne','Veines brachiocéphaliques','Veine cave supérieure'),[.034,1.50,.01],[-.016,1.342,.02],rad=.012,gap=.015,sm=2); q=int(np.linalg.norm(rh-[-.022,1.286,.030],axis=1).argmin()); co=tube(AR('Artère coronaire gauche'),[.022,1.318,.03],[.070,1.25,.05],rad=.008,gap=.01)
    return [f(soft([[0,1.531,.126],[0,1.530,.100],[0,1.522,.076],[0,1.511,.062]])),f(fil(soft([[.006,1.508,.052],[.018,1.503,.034],[.028,1.494,.018]]),j,soft([[-.016,1.335,.022],[-.022,1.310,.026],[-.023,1.294,.029]]))),f(fil(rh[q:],p,k,v)),f(fil(lv,co)),f(fil(v1[len(v1)//2:],v2))]
def antibio(s): f=F(s); r=rein(s); lv,a=brut()[:2]; a=a[:int(np.argmax((a[:,1]<1.19)&(a[:,2]<0.02)&(np.arange(len(a))>30)))]; return avaler(s)+[fil(f(fil(lv,a)),r[0][3:],r[1],r[2][:len(r[2])//2]),fil(r[2][len(r[2])//2:],r[3])]
SRC = {  # sources affichées par le bouton « Sources » : (sujet, éditeur, lien)
'bouchee': [('La digestion, étape par étape', 'NIDDK', 'https://www.niddk.nih.gov/health-information/digestive-diseases/digestive-system-how-it-works'), ('Durées de l’estomac et de l’intestin', 'Lee et al., 2014', 'https://pubmed.ncbi.nlm.nih.gov/24840380/'), ('Durée de l’œsophage', 'Helsana', 'https://www.helsana.ch/fr/blog/corps/connaissance-du-corps/digestion.html')],
'air': [('Alvéoles, oxygène et gaz carbonique', 'Manuel MSD', 'https://www.msdmanuals.com/home/lung-and-airway-disorders/biology-of-the-lungs-and-airways/exchanging-oxygen-and-carbon-dioxide')],
'sang': [('Le tour du sang et sa durée', 'Oxford Companion to the Body', 'https://www.encyclopedia.com/medicine/encyclopedias-almanacs-transcripts-and-maps/blood-circulation-0'), ('Passage dans les alvéoles', 'Manuel MSD', 'https://www.msdmanuals.com/home/lung-and-airway-disorders/biology-of-the-lungs-and-airways/exchanging-oxygen-and-carbon-dioxide')],
'signal': [('Du cerveau au muscle, et le croisement', 'StatPearls', 'https://www.pubmed.gov/30571044/'), ('Vitesse du nerf', 'PMC8015621', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8015621/table/T2'), ('Délai jusqu’à la main', 'PMC4858813', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4858813')],
'urine': [('Reins et vessie', 'InformedHealth', 'https://www.ncbi.nlm.nih.gov/books/NBK279384/')],
'son': [('Comment on entend', 'NIDCD', 'https://www.nidcd.nih.gov/health/how-do-we-hear'), ('Durées jusqu’au cerveau', 'Étude de 2022', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8776799/')],
'brulure': [('Le réflexe de retrait', 'NCBI Bookshelf, Neuroscience', 'https://ncbi.nlm.nih.gov/books/NBK11091'), ('Durée du réflexe du biceps', 'PubMed 18063387', 'https://pubmed.ncbi.nlm.nih.gov/18063387/')],
'para': [('Paracétamol', 'GPnotebook', 'https://gpnotebook.com/fr/pages/chirurgie/paracetamol')],
'ibu': [('Ibuprofène', 'StatPearls', 'https://www.ncbi.nlm.nih.gov/books/NBK547742/'), ('Délai d’action', 'GoodRx', 'https://goodrx.com/ibuprofen/how-long-does-ibuprofen-take-to-work')],
'spray': [('Délai du salbutamol', 'GoodRx', 'https://www.goodrx.com/albuterol/how-fast-albuterol-works')],
'langue': [('Trinitrine et vaisseaux du cœur', 'Pharmacology2000', 'https://pharmacology2000.com/Pharmacology2000_Content_File/ANG-02-content.html')],
'antibio': [('Fosfomycine, notice officielle', 'ANSM', 'https://agence-prd.ansm.sante.fr/php/ecodex/rcp/R0229814.htm'), ('Fosfomycine', 'Manuel MSD', 'https://www.msdmanuals.com/fr/professional/maladies-infectieuses/bactéries-et-médicaments-antibactériens/fosfomycine')]}
for t in TX: t['src'] = SRC[t['k']]
if __name__=='__main__':
    ALL=dict(bouchee=cotes,air=air,sang=sang,signal=signal,urine=urine,son=son,brulure=brulure,para=para,ibu=ibu,spray=spray,langue=langue,antibio=antibio); D={}
    for s in 'hf':
        for t in TX:
            k=t['k']; S=ALL[k](s); assert len(S)==len(t['e']),(k,len(S)); print(s,k,[round(float(np.linalg.norm(np.diff(x,axis=0),axis=1).sum()),3) for x in S],'raccords',[round(float(np.linalg.norm(b[0]-a[-1])),3) for a,b in zip(S,S[1:])])
            G=[[]]
            for x,e in zip(S,t['e']):
                if e.get('j'): G.append([])
                G[-1].append(x)
            P=[];I=[]
            for g in G: p,i=lisse(g,.0008,.003) if k=='son' else lisse(g); I+=[sum(map(len,P))+j for j in i]; P.append(p)
            D.setdefault(k,{})[s]=dict(i=I,p=np.round(np.concatenate(P)*1e4).astype(int).ravel().tolist())
    json.dump(dict(t=TX,p=D),open(W+'trajets.json','w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False); import os; print(os.path.getsize(W+'trajets.json')//1024,'Ko'); print('Relancer tools/meridiens.py')
