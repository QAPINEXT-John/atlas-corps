'use strict';
{
const $=i=>document.getElementById(i), T=THREE;
const G={cra:['Nerfs crâniens','#ff7a8a'],bra:['Cou et bras','#ffd23f'],tho:['Thorax','#7fe0a0'],lum:['Bassin et jambes','#5fb8ff'],aut:['Autonome','#cf9dff'],art:['Artères','#ff4a3a'],m1:['Muscles de surface','#93403a'],m2:['Muscles intermédiaires','#7d3538'],m3:['Muscles profonds','#692d38'],cns:['Tronc cérébral et moelle','#ffb27a'],hrt:['Cœur','#e0503f'],cq:['Intérieur du cœur','#e0503f'],ce:['Intérieur de l’œil','#bfe3f2'],cr:['Intérieur du rein','#c76a55'],co:['Intérieur de l’oreille','#4f8ff0'],cd:['Intérieur d’une dent','#f7f4ea'],cg:['Intérieur du genou','#7fd0e6'],cp:['Intérieur des poumons','#e79aa0'],cb:['Intérieur du cerveau','#d99a94'],cs:['Intérieur de l’estomac','#f0a08c'],o1:['Respiration','#e8b0a8'],o2:['Digestion','#e08c6c'],o3:['Reins et vessie','#e3bf6a'],o4:['Glandes','#f0a84a'],o5:['Reproduction','#e0708a'],o6:['Seins','#f0a0a8'],b1:['Cerveau, surface','#e9b496'],b2:['Cerveau profond','#58c4b0'],b3:['Ventricules du cerveau','#5ec8e8'],vei:['Veines','#4f7fe0'],s1:['Os : tête','#cdbb98'],s2:['Os : colonne et thorax','#cdbb98'],s3:['Os : bras','#cdbb98'],s4:['Os : jambes','#cdbb98'],j:['Articulations','#5fb3c0'],ly1:['Vaisseaux lymphatiques','#8fdc9c'],ly2:['Ganglions','#8fcf86'],ly3:['Organes de défense','#c98aa8'],p1:['Peau : épiderme','#e8b48f'],p2:['Peau : derme','#e8b3a6'],p3:['Peau : graisse et muscle','#f2cf6e'],p4:['Peau : poils et glandes','#c98a6a'],p5:['Peau : vaisseaux et nerfs','#f0a040'],skin:['Silhouette','#b88fa8']};
const on={},M=/^m\d/,gone=new Set();for(const k in G)on[k]=false;let half=false,mode='Corps',subm=null,cutB=false,names=true;
const store=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};
// n'afficher qu'un système
const NV=['cra','bra','tho','lum','aut'],SOLO={'Corps':null,'Génital':['o5','o3','skin'],'Nerfs':[...NV,'cns','skin'],'Muscles':['m1','m2','m3'],'Organes':['o1','o2','o3','o4','o5','o6','ly3','hrt','skin'],'Artères':['art','hrt','skin'],'Veines':['vei','hrt','skin'],'Lymphe':['ly1','ly2','ly3','skin'],'Squelette':['s1','s2','s3','s4'],'Articulations':['s1','s2','s3','s4','j'],'Cerveau':['b1','b2','b3','cns'],'Peau':['p1','p2','p3','p4','p5']};
// « Corps » : du dehors vers le dedans ; le curseur enlève les couches dans cet ordre
const LV=[['Peau'],['Muscles de surface','m1','o6'],['Muscles du milieu','m2'],['Muscles profonds','m3'],['Vaisseaux et nerfs',...NV,'art','vei'],['Organes','o1','o2','o3','o4','o5','ly3','hrt','b1','b2','b3','cns'],['Os','s1','s2','s3','s4']],LAY={};LV.forEach((l,i)=>l.slice(1).forEach(g=>LAY[g]=i));
let depth=0,slid=0;const body=()=>mode==='Corps',fade=p=>body()&&LAY[p.g]===(depth|0)?depth%1:0;
// os : pleins sous les muscles, voilés pour laisser voir les organes, pleins à la fin
const boneA=()=>depth<=3?1:depth<=4?1-(depth-3)*.75:depth<=5?.25:.25+(depth-5)*.75;
function layers(){for(const g in G){const l=LAY[g];on[g]=l!==undefined&&l>=(depth|0)&&(l<4||l===6||depth>2||g==='o5')&&(g!=='o6'||sex==='f')}on.skin=depth>3&&depth<5.5}
function setDepth(v){const a=depth|0,b=Math.round(depth),u=depth>2,k=on.skin,z=!depth;if(sel)pick(null);depth=v;slid=1;layers();
 if(a!==(depth|0)||u!==(depth>2)||k!==on.skin||z!==!depth)look();else{for(const p of parts)if(p.m.visible&&(LAY[p.g]===a||depth>3&&bone(p)))glow(p);skinA();if(b!==Math.round(depth))labels()}
 dep();if(depth>=1)for(const f of['organes','cerveau','coeur','nerfs','arteres','veines'])need(f);hint()}
function dep(){const l=LV[Math.round(depth)][0];$('dn').textContent=l;$('dr').value=depth;$('dr').setAttribute('aria-valuetext',l);$('dr').style.setProperty('--p',depth/6*100+'%')}
function skinA(){const o=ctx['sk'+sex];if(!o)return;const v=body()&&depth<1&&!sel&&!inn,t=depth>0;for(const x of o){x.visible=v&&(!x.z||t);if(x.z)continue;const m=x.material;m.opacity=1-depth;if(m.uniforms)m.uniforms.o.value=1-depth;m.transparent=t;m.depthWrite=!t}dirty=true}
// sous-couches affichées selon le mode ; familles de la rangée du bas
const SUB={'Génital':[['Reproduction','o5'],['Vessie et reins','o3']],'Nerfs':[['Tête','cra'],['Cou et bras','bra'],['Thorax','tho'],['Bassin et jambes','lum'],['Autonome','aut'],['Moelle','cns']],'Lymphe':[['Vaisseaux','ly1'],['Ganglions','ly2'],['Organes','ly3']],'Peau':[['Épiderme','p1'],['Derme','p2'],['Graisse','p3'],['Poils et glandes','p4'],['Vaisseaux et nerfs','p5']],'Squelette':[['Tête','s1'],['Tronc','s2'],['Bras','s3'],['Jambes','s4'],['Articulations','j']],'Muscles':[['Surface','m1'],['Milieu','m2'],['Profonds','m3']],'Cerveau':[['Surface','b1'],['Profond','b2'],['Ventricules','b3']],'Organes':[['Respiration','o1'],['Digestion','o2'],['Reins','o3'],['Glandes','o4'],['Défense','ly3'],['Reproduction','o5'],['Seins','o6'],['Cœur','hrt']]};
// panneau « Couches » : systèmes que l'on peut ajouter à celui affiché
const FAM=[['Nerfs','#ffd23f',...NV],['Moelle épinière','#ffb27a','cns'],['Muscles','#b0504a','m1','m2','m3'],['Os','#cdbb98','s1','s2','s3','s4'],['Articulations','#5fb3c0','j'],['Organes','#e08c6c','o1','o2','o3','o4','ly3'],['Reproduction','#e0708a','o5','o6'],['Cœur','#e0503f','hrt'],['Artères','#ff4a3a','art'],['Veines','#4f7fe0','vei'],['Lymphe','#8fdc9c','ly1','ly2'],['Cerveau','#e9b496','b1','b2','b3'],['Silhouette','#b88fa8','skin']].map(a=>({t:a[0],c:a[1],k:a.slice(2)}));
const ORDER=['Corps','Génital','Nerfs','Muscles','Squelette','Organes','Cerveau','Artères','Veines','Articulations','Lymphe','Peau'],NAME={Squelette:'Os'},SHORT={Articulations:'Articul.'};
const GEN='Appareil génital';let sex='h',before='Corps entier';
const solo=k=>{closeIn();if(sel)pick(null);$('toast').hidden=true;mode=k;const l=SOLO[k];if(l)for(const g in G)on[g]=l.includes(g)&&(g!=='o6'||sex==='f');else layers();subm=k==='Articulations'?'Squelette':SUB[k]?k:null;half=!/Muscles|Corps/.test(k);cutB=false;look();$('zone').hidden=k==='Peau';$('hint').textContent='';hint();{const b=$('solo').querySelector('[data-k='+k+']');b&&b.scrollIntoView({block:'nearest',inline:'center',behavior:ctl.enableDamping?'smooth':'auto'})} // la vue ne bouge pas, sauf si le système n'a rien à montrer à cet endroit
 const apart=/Cerveau|Peau|génital/;if(/Cerveau|Peau|Génital/.test(k)){if(!apart.test(view))before=view;setView(k==='Génital'?GEN:k)}
 else{const v=apart.test(view)?before:view;const vide=k==='Organes'&&/Main|Pied|Jambe|Genou|Bras|Épaule/.test(v);if(vide)setView('Corps entier');else if(v!==view)setView(v)}
 {const b=$('solo').querySelector('[data-k='+k+']');b&&b.scrollIntoView({block:'nearest',inline:'center',behavior:ctl.enableDamping?'smooth':'auto'})}};
// étiquettes des muscles et des artères : de face, de dos
const TAG={c2:[['Muscle temporal','Muscle petit pectoral','Muscle brachial','Muscle oblique interne','Muscles intercostaux externes','Muscle vaste intermédiaire','Muscle long adducteur','Muscle soléaire','Muscle fléchisseur superficiel des doigts','Muscle moyen fessier'],['Muscles splénius','Muscles rhomboïdes','Muscle infra-épineux','Muscle grand rond','Muscle longissimus','Muscle ilio-costal','Muscle moyen fessier','Muscle semi-membraneux','Muscle soléaire']],
c3:[['Diaphragme','Muscle transverse de l’abdomen','Muscle ilio-psoas','Muscle subscapulaire','Muscles scalènes','Muscle fléchisseur profond des doigts','Muscle grand adducteur','Muscle tibial postérieur','Muscles intercostaux internes et intimes'],['Muscles semi-épineux','Muscles multifides et petits muscles vertébraux','Muscle carré des lombes','Muscle piriforme','Muscle grand adducteur','Muscle poplité','Muscle tibial postérieur','Muscle long fléchisseur de l’hallux']],
c4:(a=>[a,a])(['Artère carotide commune','Nerf radial','Nerf médian','Artère brachiale','Aorte abdominale','Nerf ulnaire','Artère fémorale','Nerf fémoral','Grande veine saphène','Nerf saphène','Nerf tibial','Nerf sciatique']),'Lymphe':(a=>[a,a])(['Conduit thoracique','Ganglions lymphatiques','Vaisseaux lymphatiques des membres','Rate','Thymus','Citerne du chyle','Conduit lymphatique droit','Amygdales de la gorge','Vaisseaux entre les ganglions']),
'Peau':(a=>[a,a])(['Couche cornée','Épiderme vivant','Derme','Hypoderme (graisse)','Glandes sudoripares','Glandes sébacées','Follicules pileux','Corpuscules de Pacini','Corpuscules de Meissner','Muscles redresseurs du poil','Artérioles de la peau','Nerfs de la peau','Fascia et muscle']),'Squelette':[['Os frontal','Mandibule','Clavicules','Sternum','Humérus','Radius','Ulna (cubitus)','Os coxaux (bassin)','Fémurs','Rotules','Tibias','Fibulas (péronés)','Os zygomatiques','Maxillaires','Os pariétaux','Os temporaux','Dents','Vertèbres cervicales (C3 à C7)','Scapulas (omoplates)','Vraies côtes (1 à 7)','Fausses côtes (8 à 10)','Vertèbres lombaires (L1 à L5)','Sacrum','Os scaphoïde','Os lunatum','Trapèze et trapézoïde','Métacarpiens','Phalanges de la main','Talus','Calcanéus','Naviculaire, cuboïde et cunéiformes','Métatarsiens','Phalanges du pied'],['Os occipital','Os pariétaux','Vertèbres cervicales (C3 à C7)','Scapulas (omoplates)','Vertèbres thoraciques (T1 à T12)','Vertèbres lombaires (L1 à L5)','Sacrum','Côtes flottantes (11 et 12)','Humérus','Fémurs','Tibias','Fibulas (péronés)','Calcanéus']],'Articulations':(a=>[a,a])(['Ligament croisé antérieur','Ligament croisé postérieur','Ménisque médial','Ménisque latéral','Ligament collatéral médial du genou','Ligament collatéral latéral du genou','Coussinet graisseux du genou','Ligaments de l’épaule','Bourrelet de l’épaule (labrum)','Articulation acromio-claviculaire','Articulation sterno-claviculaire','Capsule de l’épaule','Ligaments du poignet','Articulations des doigts','Membrane entre radius et ulna','Ligaments externes de la cheville','Ligament interne de la cheville','Ligaments du pied','Articulations des orteils','Ligaments du bassin','Ligaments de la hanche','Symphyse pubienne','Disques intervertébraux','Ligaments du coude','Articulation de la mâchoire']),'Veines':(a=>[a,a])(['Veine jugulaire interne','Veine cave inférieure','Veine cave supérieure','Veine céphalique','Veines basilique et médiane de l’avant-bras','Veine fémorale','Grande veine saphène','Veines profondes de la jambe','Veines jugulaires externe et antérieure','Sinus veineux du cerveau','Veines du visage et de la gorge','Veine subclavière','Veine axillaire et ses branches','Veines pulmonaires','Veine porte et veines digestives','Veines rénales','Veine iliaque externe','Veine médiane du coude','Veines de la main','Veine poplitée','Petite veine saphène','Veines du pied']),'Cerveau':(a=>[a,a])(['Gyrus frontal moyen','Gyrus frontal inférieur (aire de Broca)','Gyrus précentral (cortex moteur)','Gyrus postcentral (cortex du toucher)','Gyrus temporal supérieur (aire de Wernicke)','Gyrus angulaire','Cervelet','Bulbe rachidien','Corps calleux','Thalamus','Hippocampe','Amygdale','Noyau caudé','Putamen','Hypothalamus','Ventricules latéraux','Quatrième ventricule','Plexus choroïdes']),
'Organes':(a=>[a,a])(['Cœur','Poumon gauche','Poumon droit','Foie','Estomac','Intestin grêle','Côlon','Vessie','Reins','Trachée','Rate','Pancréas','Thyroïde','Vésicule biliaire et voie biliaire','Langue','Glandes salivaires','Glandes surrénales','Prostate','Testicules']),
'Muscles':[['Muscle deltoïde','Muscle grand pectoral','Muscle biceps brachial','Muscle droit de l’abdomen','Muscle oblique externe','Muscle droit fémoral','Muscle sartorius','Muscle tibial antérieur','Muscle sterno-cléido-mastoïdien','Muscle masséter','Muscle orbiculaire de l’œil','Muscles zygomatiques','Muscle occipito-frontal','Muscle brachio-radial','Muscle fléchisseur radial du carpe','Muscles superficiels de la paume','Muscle long adducteur','Muscle tenseur du fascia lata','Muscle long fibulaire','Muscle long extenseur des orteils','Tendon d’Achille'],
['Muscle trapèze','Muscle grand dorsal','Muscle triceps brachial','Muscle deltoïde','Muscle grand fessier','Muscle biceps fémoral','Muscle semi-tendineux','Muscle gastrocnémien','Tendon d’Achille','Muscle soléaire']],
'Artères':[['Cœur','Artère carotide commune','Artère brachiale','Aorte abdominale','Artère radiale','Artère fémorale','Artère tibiale antérieure','Artère subclavière','Artère axillaire et ses branches','Artère ulnaire','Artère faciale','Artère temporale superficielle','Artère cérébrale moyenne','Artère vertébrale','Artères rénales','Artère iliaque externe','Artère iliaque interne','Artères des doigts','Artère dorsale du pied','Artère tibiale postérieure','Artères plantaires'],
['Aorte thoracique','Artères intercostales','Artères rénales','Artère vertébrale','Artère poplitée','Artère tibiale postérieure','Artère fibulaire','Artère fémorale']]};
// articulations vues de loin : une étiquette par grande articulation
// noms qui changent chez la femme, et ses organes propres
const FN={'Poumon gauche':'Poumons','Poumon droit':'Utérus','Côlon':'Côlon et rectum','Trachée':'Trachée et bronches principales','Os coxaux (bassin)':'Bassin osseux','Sacrum':'','Prostate':'Ovaires','Testicules':'Vagin'},FO=['Lobes de la glande mammaire','Trompes utérines','Col de l’utérus','Canaux galactophores'];
const REP={h:['Corps caverneux du pénis','Gland du pénis','Testicules','Prostate','Vésicules séminales','Conduits déférents','Corps spongieux du pénis','Épididymes','Vessie','Urètre'],f:['Utérus','Vagin','Clitoris','Ovaires','Trompes utérines','Col de l’utérus','Bulbes du vestibule','Petites lèvres','Vessie','Urètre']};
const JOINTS=(a=>[a,a])(['Articulation de la mâchoire','Ligaments de l’épaule','Ligaments du coude','Disques intervertébraux','Ligaments du poignet','Ligaments de la hanche','Ménisque latéral','Ligaments externes de la cheville']);
const CUT={h:[new THREE.Plane(new THREE.Vector3(-1,0,0),0)],f:[new THREE.Plane(new THREE.Vector3(-1,0,0),-.007)]};
// vue : cible, hauteur visible, angle, étiquettes
const V={
'Corps entier':[[0,.87,0],1.95,.0,['Nerf médian','Nerf sciatique','Nerf fémoral','Nerf tibial','Nerfs intercostaux','Nerf radial','Moelle épinière','Nerf saphène']],
'Tête':[[0,1.6,.0],.34,.75,['Nerf facial (VII)','Nerf ophtalmique (V1)','Nerf maxillaire (V2)','Nerf alvéolaire inférieur','Nerf hypoglosse (XII)','Nerf optique (II)','Nerf grand auriculaire'],1],
'Cerveau':[[0,1.62,.0],.31,1.25,[]],
'Peau':[[5,.945,-.08],.7,.42,[],0,.24],
'Cou':[[.02,1.45,0],.32,.45,['Nerf vague (X)','Nerf phrénique','Nerf accessoire (XI)','Tronc supérieur du plexus brachial','Nerfs supraclaviculaires','Nerf suprascapulaire']],
'Tronc':[[0,1.13,0],.82,.1,['Nerfs intercostaux','Nerf médian','Nerf fémoral','Nerf vague, partie thoraco-abdominale','Nerf radial','Moelle épinière']],
'Thorax':[[0,1.24,0],.55,.35,['Nerfs intercostaux','Nerf vague, partie thoraco-abdominale','Tronc sympathique','Nerf phrénique','Nerf grand splanchnique','Nerf thoracique long']],
'Bras':[[.2,1.1,0],.75,.25,['Nerf médian','Nerf ulnaire','Nerf radial','Nerf musculocutané','Nerf axillaire','Rameau superficiel du nerf radial']],
'Épaule':[[.14,1.36,0],.34,.45,['Nerf axillaire','Nerf suprascapulaire','Nerf musculocutané','Nerf radial','Nerf pectoral latéral']],
'Main':[[.275,.8,.05],.3,.1,['Nerfs digitaux palmaires propres (médian)','Nerfs digitaux palmaires propres (ulnaire)','Nerfs digitaux dorsaux (radial)','Rameau profond du nerf ulnaire','Rameau palmaire du nerf médian']],
'Dos':[[0,1.1,0],1.05,Math.PI,['Moelle épinière','Queue de cheval','Nerfs intercostaux','Nerf grand occipital','Nerf dorsal de la scapula','Nerf sciatique']],
'Appareil génital':[[0,.80,.02],.27,.75,[]],
'Bassin':[[0,.94,0],.42,.3,['Nerf fémoral','Nerf obturateur','Nerf sciatique','Nerf ilio-inguinal','Nerf pudendal','Nerf cutané latéral de la cuisse','Queue de cheval']],
'Jambe':[[.08,.45,0],.98,2.5,['Nerf sciatique','Nerf tibial','Nerf fibulaire commun','Nerf sural','Nerf saphène','Nerf fibulaire superficiel','Nerf cutané postérieur de la cuisse']],
'Genou':[[.075,.48,0],.24,.45,['Nerf fibulaire commun','Nerf tibial','Nerf saphène','Rameau infrapatellaire du nerf saphène']],
'Pied':[[.09,.06,.045],.4,.9,['Nerf fibulaire profond','Nerf plantaire médial','Nerf plantaire latéral','Nerf sural','Nerfs digitaux dorsaux (fibulaire superficiel)']]};
const r=new T.WebGLRenderer({canvas:$('v'),antialias:true});
r.localClippingEnabled=true;r.setPixelRatio(Math.min(devicePixelRatio,2));r.setClearColor('#1d1220');
const sc=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.02,30);
const key=new T.DirectionalLight('#fff4e6',.75);key.position.set(-.6,.9,1);cam.add(key);sc.add(cam,new T.HemisphereLight('#ffffff','#8c6c74',.64));
const ctl=new T.OrbitControls(cam,r.domElement);ctl.enableDamping=!matchMedia('(prefers-reduced-motion:reduce)').matches;ctl.dampingFactor=.12;ctl.minDistance=.12;ctl.maxDistance=9;ctl.rotateSpeed=.8;
const K={value:.0006},parts=[],ctx={};// forme de la femme : grille de deplacements appliquee au modele masculin (trilineaire)
let form=null,vt=V['Corps entier'][0];
function bend(p){const{o,h,n,d}=form,nx=n[0],ny=n[1],nz=n[2],N=nx*ny*nz;for(let i=0;i<p.length;i+=3){let a=(p[i]-o[0])/h,b=(p[i+1]-o[1])/h,c=(p[i+2]-o[2])/h;
  a=Math.min(Math.max(a,0),nx-1.001);b=Math.min(Math.max(b,0),ny-1.001);c=Math.min(Math.max(c,0),nz-1.001);const x=a|0,y=b|0,z=c|0,u=a-x,v=b-y,w=c-z,q=(x*nz+z)*ny+y,X=nz*ny,Z=ny;
  for(let k=0;k<3;k++){const m=k*N+q;p[i+k]+=((d[m]*(1-v)+d[m+1]*v)*(1-u)*(1-w)+(d[m+X]*(1-v)+d[m+X+1]*v)*u*(1-w)+(d[m+Z]*(1-v)+d[m+Z+1]*v)*(1-u)*w+(d[m+X+Z]*(1-v)+d[m+X+Z+1]*v)*u*w)*1e-4}}return p}
const shape=t=>sex==='f'&&form?[...bend(new Float32Array(t))]:t;
let sel=null,view='Corps entier',dirty=true,anim=null;
// épaissit les nerfs selon la distance, pour qu'ils restent visibles de loin
const fat=(m,f)=>{m.onBeforeCompile=s=>{s.uniforms.uK=K;s.uniforms.uF=f;s.vertexShader='uniform float uK,uF;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n transformed+=normalize(normal)*uK*uF*max(0.,-(modelViewMatrix*vec4(position,1.)).z);')};return m};
const b64=(s,C)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new C(u.buffer)};
const find=n=>parts.find(x=>x.n===n&&(!x.s||x.s===sex));
const geo=(d,w)=>{const q=b64(d.p,Uint16Array),p=new Float32Array(q.length),g=new T.BufferGeometry();for(let i=0;i<p.length;i++)p[i]=d.o[i%3]+q[i]/65535*d.s;if(w)bend(p);
 g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(b64(d.i,d.w===2?Uint16Array:Uint32Array),1));g.computeVertexNormals();g.computeBoundingSphere();return g};
async function get(u,size,pr){const a=await fetch(u);if(!a.ok)throw Error(a.status);const rd=a.body.getReader(),c=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;c.push(value);n+=value.length;pr&&pr(Math.min(1,n/size))}return JSON.parse(await new Blob(c).text())}
const tick=()=>new Promise(f=>setTimeout(f));
const bone=p=>p.g[0]==='s'&&p.g!=='skin',solid=()=>body()?depth<=3.3||depth>5.6:!Object.keys(G).some(g=>on[g]&&!/^(s\d|j|skin)$/.test(g)),pre=new T.MeshBasicMaterial({colorWrite:false,transparent:true});
function ghost(k,g){const s=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{c:{value:new T.Color('#e3a9c0')}},
   vertexShader:'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-p.xyz;gl_Position=projectionMatrix*p;}',
   fragmentShader:'varying vec3 n,v;uniform vec3 c;void main(){float f=1.-abs(dot(normalize(n),normalize(v)));gl_FragColor=vec4(c,.05+.5*pow(f,2.6));}'}));s.renderOrder=3;ctx[k]=[s];s.visible=false;sc.add(s);}
// corps habille de l'accueil : peau, yeux, cheveux, sous-vetements
const NOISE='float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}\n';
function human(s,d){const L=[],put=(g,m,od)=>{const o=new T.Mesh(g,m),z=new T.Mesh(g,pre2);z.z=1;o.renderOrder=5;z.renderOrder=4;o.visible=z.visible=false;L.push(o,z);sc.add(o,z)},A=(g,n,a,k,nz)=>g.setAttribute(n,new T.BufferAttribute(a,k,nz));
 const g=geo(d);A(g,'color',b64(d.c,Uint8Array),3,true);A(g,'ak',b64(d.k,Int8Array),1,true);A(g,'ag',b64(d.g,Uint8Array),1,true);A(g,'am',b64(d.m,Uint8Array),1,true);
 const m=new T.MeshPhongMaterial({vertexColors:true,shininess:26,specular:0x241d1c});m.onBeforeCompile=q=>{q.uniforms.cl={value:new T.Color(s==='f'?'#5b4a78':'#39465e')};
  q.vertexShader='attribute float ak,ag,am;varying vec3 vP;varying vec3 vK;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position;vK=vec3(ak*127./6.,ag,am);');
  q.fragmentShader='varying vec3 vP;varying vec3 vK;uniform vec3 cl;float cth;\n'+NOISE+q.fragmentShader.replace('#include <lights_phong_pars_fragment>',T.ShaderChunk.lights_phong_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;','vec3 wr=vec3(.48,.24,.18)*(1.-cth);float rw=dot(geometry.normal,directLight.direction);vec3 irradiance=clamp((vec3(rw)+wr)/(1.+wr),0.,1.)*directLight.color;'))
   .replace('#include <color_fragment>','#include <color_fragment>\nfloat e_=max(fwidth(vK.x),.05);cth=smoothstep(-e_,e_,vK.x);float a_=ns(vP*38.),b_=ns(vP*150.),c_=ns(vP*900.);diffuseColor.rgb*=mix(vec3(1.),vec3(.965+.07*a_,.93+.12*a_*.6+.07*b_,.92+.1*a_+.07*b_)*(.97+.06*c_),1.-cth);float wv=.93+.07*sin(vP.y*5200.)*sin((vP.x+vP.z)*5200.);vec3 cc=cl*wv*(1.+.25*vK.z)*(.55+.45*smoothstep(0.,.35,vK.x));float lum=clamp(dot(diffuseColor.rgb,vec3(.6))*1.15,.35,1.1);diffuseColor.rgb=mix(diffuseColor.rgb*(1.-.35*smoothstep(-1.,0.,vK.x)*(1.-cth)),cc*lum,cth);')
   .replace('#include <specularmap_fragment>','float specularStrength=mix(.35+.6*c_+1.1*vK.y,.12,cth);')};put(g,m);
 for(const[x,y,z,R]of d.e){const an=[0,.15,.17,.19,.24,.33,.40,.435,.46,.50,.62,.8,1.1,1.6,2.2],N=36,p=[],c=[],ix=[],I=s==='f'?[.36,.42,.26]:[.40,.25,.14];an.forEach((a,i)=>{for(let j=0;j<=N;j++){const t=j/N*6.28319,sa=Math.sin(a)*R;p.push(x+sa*Math.cos(t),y+sa*Math.sin(t),z+Math.cos(a)*R*(a<.42?1.02:1));
   const st=.8+.35*Math.abs(Math.sin(j*2.9)*Math.cos(j*1.7)),q=i<3?[.03,.02,.02]:i<7?I.map((v,k)=>v*st*(i<5?1.25:i===6?.75:1)):i===7?I.map(v=>v*.35):i===8?[.45,.42,.4]:[.84-.03*(i-9),.80-.05*(i-9),.78-.055*(i-9)],sh=i>2?1-.42*Math.max(0,Math.sin(t))*Math.min(1,a/.42):1;c.push(...q.map(v=>v*sh));
   if(i&&j){const b=i*(N+1)+j,w=b-N-1;ix.push(w-1,b-1,b,w-1,b,w)}}});const e=new T.BufferGeometry();e.setAttribute('position',new T.Float32BufferAttribute(p,3));e.setAttribute('color',new T.Float32BufferAttribute(c,3));e.setIndex(ix);e.computeVertexNormals();put(e,new T.MeshPhongMaterial({vertexColors:true,shininess:260,specular:0x777777}))}
 const h=d.h,q=b64(h.p,Uint16Array),W=b64(h.w,Uint8Array),S=b64(h.t,Uint8Array),n=h.n,k=h.k,P=new Float32Array(n*k*6),Nn=new Float32Array(n*k*6),Tn=new Float32Array(n*k*6),U=new Float32Array(n*k*8),ix=new Uint32Array(n*(k-1)*6),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),o=new T.Vector3(),w=new T.Vector3(),at=(i,j,v)=>{const x=(i*k+j)*3;return v.set(h.o[0]+q[x]/65535*h.s,h.o[1]+q[x+1]/65535*h.s,h.o[2]+q[x+2]/65535*h.s)};let f=0;
 for(let i=0;i<n;i++)for(let j=0;j<k;j++){at(i,j,a);at(i,Math.min(j+1,k-1),b);at(i,Math.max(j-1,0),c);b.sub(c).normalize();o.set(a.x-h.a[0],Math.max(0,a.y-h.a[1]),a.z-h.a[2]).normalize();if(i>=h.b)o.set(0,.2,1).normalize();w.crossVectors(b,o).normalize();const wd=W[i]/4e4*(j===k-1?.05:j===0?.25:j===k-2?.65:1);
  for(let z=0;z<2;z++){const v=(i*k+j)*2+z,g=z?1:-1;P.set([a.x+w.x*wd*g,a.y+w.y*wd*g,a.z+w.z*wd*g],v*3);Nn.set([o.x+w.x*g*.45,o.y+w.y*g*.45,o.z+w.z*g*.45],v*3);Tn.set([b.x,b.y,b.z],v*3);U.set([z,j/(k-1),S[i]/255,i%97],v*4)}
  if(j){const v=(i*k+j)*2;ix.set([v-2,v-1,v,v-1,v+1,v],f);f+=6}}
 const G2=new T.BufferGeometry();A(G2,'position',P,3);A(G2,'normal',Nn,3);A(G2,'tg',Tn,3);A(G2,'u4',U,4);G2.setIndex(new T.BufferAttribute(ix,1));
 put(G2,new T.ShaderMaterial({side:T.DoubleSide,uniforms:{c:{value:new T.Color(...h.c)},o:{value:1}},vertexShader:'attribute vec3 tg;attribute vec4 u4;varying vec3 n,t,v;varying vec4 u;void main(){vec4 p=modelViewMatrix*vec4(position,1.);v=-p.xyz;n=normalMatrix*normal;t=normalMatrix*tg;u=u4;gl_Position=projectionMatrix*p;}',
  fragmentShader:'varying vec3 n,t,v;varying vec4 u;uniform vec3 c;uniform float o;'+NOISE+'void main(){vec3 N=normalize(n),V=normalize(v),L=normalize(vec3(-.6,.9,1.));float s=ns(vec3(u.x*7.,u.y*1.5,u.w*3.1)),f=ns(vec3(u.x*19.,u.y*3.,u.w*5.7));vec3 T=normalize(t+N*(s-.5)*.35);float tl=dot(T,L),d=sqrt(max(0.,1.-tl*tl)),w=clamp(dot(N,L)*.6+.4,0.,1.);vec3 H=normalize(L+V);float th=dot(T,H),sp=sqrt(max(0.,1.-th*th));vec3 b=c*(.45+1.1*u.z)*(.66+.42*s+.22*f);vec3 q=b*(.38+.95*w*d)+(vec3(.13,.11,.09)*pow(sp,60.)+b*.9*pow(sp,14.))*w*smoothstep(.0,.25,dot(N,L));gl_FragColor=vec4(q*(.72+.28*smoothstep(0.,.25,u.y)),o);}'}));
 ctx['sk'+s]=L;skinA()}
// passe de profondeur : une couche transparente se lit comme une seule surface
const pre2=pre.clone();pre2.side=T.DoubleSide;function prep(p){if(!p.y){p.y=new T.Mesh(p.m.geometry,p.mu?pre2:pre);p.y.renderOrder=1;p.m.renderOrder=2;sc.add(p.y)}return p.y}
async function add(D,pr,s,w){for(const d of D)if(d.n==='Cœur'||d.n==='Valves du cœur')d.g='hrt';
 for(let i=0;i<D.length;i++){const d=D[i];if(d.z&&s&&d.z!==s)continue;const mu=M.test(d.g),nv=/^(cra|bra|tho|lum|aut|art|vei|ly1)$/.test(d.g),k=parts.length+1,f={value:nv?1:0},c=new T.Color(d.k?d.k:d.t===1?'#e6d8bd':d.t===2?'#8d7bd8':G[d.g][1]);
  if(mu&&!d.t)c.offsetHSL((k%5-2)*.007,0,(k%3-1)*.035);
  const side=mu||d.g==='b1'||d.g==='j'?T.DoubleSide:T.FrontSide,m=new T.Mesh(geo(d,w),fat(new T.MeshPhongMaterial({color:c,side,shininess:nv?40:16,specular:nv?0x443333:/^[sj]/.test(d.g)?0x111111:0x221a1a}),f));
  const pk=fat(new T.MeshBasicMaterial({color:new T.Color((k&255)/255,(k>>8)/255,0),side:T.DoubleSide}),nv?{value:1.6}:f);
  if(INN[d.g]){const mt=m.material,o=mt.onBeforeCompile;mt.side=T.DoubleSide;mt.userData.cap={value:new T.Color(d.k).lerp(new T.Color('#ffe3d2'),INN[d.g].m||.5)};mt.onBeforeCompile=z=>{o(z);z.uniforms.uC=mt.userData.cap;z.fragmentShader='uniform vec3 uC;\n'+z.fragmentShader.replace('#include <dithering_fragment>','if(!gl_FrontFacing)gl_FragColor=vec4(uC,opacity);')}}
  const P={n:d.n,g:d.g,s,own:d.z===s&&!w,d:d.d,x:d.g[0]==='p'?2:d.x,a:d.a||1,m,f,nv,mu,c,mat:m.material,pk};parts.push(P);m.visible=false;sc.add(m);
  if(bone(P)){P.z=new T.Mesh(m.geometry,pre);P.z.renderOrder=1;P.z.visible=false;m.renderOrder=2;sc.add(P.z)}if(i%12===11){pr&&pr(i/D.length);await tick()}}}
const HINT='Touche un élément pour lire son rôle.',FILE={nerfs:/^(cra|bra|tho|lum|aut|cns)$/,corps:/^skin$/,muscles:/^m/,coeur:/^hrt$/,'coeur-ouvert':/^cq$/,'oeil-ouvert':/^ce$/,'rein-ouvert':/^cr$/,'oreille-ouverte':/^co$/,'dent-ouverte':/^cd$/,'genou-ouvert':/^cg$/,'poumon-ouvert':/^cp$/,'cerveau-ouvert':/^cb$/,'estomac-ouvert':/^cs$/,organes:/^(o\d|ly3)$/,lymphe:/^ly[12]$/,peau:/^p\d$/,os:/^s\d$/,arteres:/^art$/,veines:/^vei$/,cerveau:/^b\d$/,articulations:/^j$/},SAY={lymphe:'lymphe',arteres:'artères',coeur:'cœur','coeur-ouvert':'intérieur du cœur','oeil-ouvert':'intérieur de l’œil','rein-ouvert':'intérieur du rein','oreille-ouverte':'intérieur de l’oreille','dent-ouverte':'intérieur d’une dent','genou-ouvert':'intérieur du genou','poumon-ouvert':'intérieur des poumons','cerveau-ouvert':'intérieur du cerveau','estomac-ouvert':'intérieur de l’estomac',corps:'silhouette',humain:'corps'};
let IDX=[],queue=Promise.resolve(),want=null;const ld={},wait=[];
let used=store('atlas-touche');const hint=t=>{const x=t||(inn&&!wait.length?'Touche une partie, ou avance le curseur.':body()&&!slid?'Fais glisser le curseur pour enlever les couches.':wait.length?'Chargement : '+wait.map(f=>SAY[f]||f).join(', ')+'…':used?'':HINT);$('hint').textContent=x;$('hint').hidden=!x;dirty=true};
// fichiers propres a la femme ; ceux marques 1 partent du modele masculin et passent par la grille
const PLUS={organes:[['femme-organes',0]],os:[['femme-os',0]],arteres:[['femme-arteres',1]],veines:[['femme-veines',1]]};
const shapeUp=async()=>{if(form)return;const r=(await get('forme.json',1))[0],u=b64(r.d,Int16Array),d=new Float32Array(u.length),ny=r.n[1];for(let i=0,a=0;i<u.length;i++){if(i%ny===0)a=0;d[i]=a+=u[i]}form={o:r.o,h:r.h,n:r.n,d}};
function need(f){const s=/^peau$|ouvert/.test(f)?'':sex,id=f+s;return ld[id]||(wait.push(f),hint(),ld[id]=queue=queue.then(async()=>{
 try{const first=!parts.ready,w=s==='f';if(w)await shapeUp();
  if(f==='humain')human(s,(await get(w?'femme-humain.json':'humain.json',21e5,parts.ready?null:x=>$('bar').style.width=x*100+'%'))[0]);
  else if(f==='corps')ghost('skin'+s,geo((await get(w?'femme-corps.json':'corps.json',7e5,parts.ready?null:x=>$('bar').style.width=x*100+'%'))[0]));
  else{await add(await get(f+'.json',5473304,first&&(x=>$('bar').style.width=x*90+'%')),first&&(x=>$('bar').style.width=90+x*10+'%'),s,w);
   if(w)for(const[e,v]of PLUS[f]||[])await add(await get(e+'.json',1),null,s,!!v)}
  if(!parts.ready){parts.ready=1;ready()}wait.splice(wait.indexOf(f),1);look();hint();
  if(want&&want.f===f&&s!==(sex==='f'?'h':'f')){const p=find(want.n);if(p){want=null;pick(p,true)}}
 }catch(e){console.error(e);wait.splice(wait.indexOf(f),1);delete ld[id];
  if(!parts.ready)$('msg').textContent='Le modèle n’a pas pu se charger. Vérifie ta connexion puis recharge la page.';
  bad.add(id);hint('Impossible de charger : '+(SAY[f]||f)+'. Touche à nouveau le bouton pour réessayer.')}}))}
const bad=new Set();function ensure(){for(const f in FILE)if(!ld[f+(/^peau$|ouvert/.test(f)?'':sex)]&&!bad.has(f+(/^peau$|ouvert/.test(f)?'':sex))&&Object.keys(G).some(g=>on[g]&&FILE[f].test(g)))need(f)}
addEventListener('click',()=>bad.clear(),true);
function ready(){const go=()=>{$('load').hidden=true;store('atlas-guide','1')};if($('guide').hidden)go();else{$('pb').hidden=$('msg').hidden=true;$('go').hidden=false;$('go').onclick=go}setTimeout(look4,4000)}
fetch('index.json').then(r=>r.json()).then(d=>{IDX=d}).catch(e=>console.error(e));fetch('fiches.json').then(r=>r.json()).then(d=>{FI=d;if(sel)$('more').hidden=!FI[sel.n]}).catch(e=>console.error(e));fetch('liens.json').then(r=>r.json()).then(d=>{LI=d}).catch(e=>console.error(e));
// survol, sélection et couches : état affiché
function glow(p){if(INN[p.g]){const s=sel===p,l=s?.5:hv===p?.3:.1;p.mat.emissive.copy(p.c).multiplyScalar(l);p.mat.userData.cap.value.copy(p.c).lerp(new T.Color(s?'#fff6c8':'#ffe3d2'),s?.85:hv===p?.7:INN[p.g].m||.5);if(sel&&!s)p.mat.userData.cap.value.multiplyScalar(.6);p.mat.color.copy(p.c).multiplyScalar(sel&&!s?.6:1);p.f.value=0;const o=p.a<1?s?Math.max(p.a,.55):p.a:1;p.mat.opacity=o;p.mat.transparent=o<1;p.mat.depthWrite=o===1;p.m.renderOrder=o<1?3:0;return}const s=sel===p,h=hv===p,lk=!s&&LK.has(p),dim=sel&&!s&&!lk,b=bone(p),veil=b&&!s&&!lk&&!body()&&!solid(),lit=s?iso?.1:(p.mu||b?.25:.45):lk?(p.nv?.45:.2):h?(p.mu?.6:b?.35:.55):p.a<1?.4:.08;
 p.mat.emissive.copy(p.c).multiplyScalar(lit);if(h&&p.nv)p.mat.emissive.addScalar(.4);p.f.value=p.nv?(s||h?1.9:lk?1.6:1):0;
 let a=dim?(h?.7:.13):s?(p.mu&&LK.size?.72:1):lk?(p.nv?1:.5):veil?.3:h&&p.a<1?.6:p.a;if(!sel)a*=(1-fade(p))*(b&&body()?boneA():1);
 const t=a<.999;p.mat.opacity=a;p.mat.transparent=t;p.mat.depthWrite=!t;if(p.z)p.z.visible=p.m.visible&&t;else{const y=p.m.visible&&t&&!dim&&!p.nv&&p.a===1;if(y)prep(p).visible=true;else if(p.y)p.y.visible=false}}
// liens : ce que l'élément choisi commande ou alimente, et l'inverse
let FI={},LI={commande:{},alimente:{}},rel=[],LK=new Set();
function relate(p){rel=[];LK=new Set();if(!p)return;const ok=n=>IDX.find(q=>q.n===n&&(!q.z||q.z===sex)),put=(t,a)=>{a=a.filter(ok);if(a.length)rel.push([t,a])},inv=o=>Object.keys(o).filter(k=>o[k].includes(p.n));
 put('Commande',LI.commande[p.n]||[]);put('Alimente',LI.alimente[p.n]||[]);put('Commandé par',inv(LI.commande));put('Alimenté par',inv(LI.alimente));
 for(const[,a]of rel)for(const n of a)need(ok(n).f)}
// organe ouvert : un plan coupe le modèle, le curseur le déplace.
// n : côté enlevé, a-b : course du plan, k : départ, c : centre, h et w : hauteur et largeur à montrer, d : angle de vue
const INN={cq:{f:'coeur-ouvert',t:'Cœur ouvert',o:'le cœur',re:/^(Cœur|Valves du cœur)$/,x:/aort|Tronc pul|Valve pul|caves/,v:{
q:{t:'Quatre cavités',n:[.01,.8505,.5259],a:1.172,b:1.078,k:1.098,c:[.02,1.292,.0246],h:.15,w:.16,L:['Oreillette droite','Ventricule droit','Oreillette gauche','Ventricule gauche','Cloison entre les ventricules','Valve tricuspide','Valve mitrale','Muscles papillaires','Valve aortique','Départ de l’aorte']},
f:{t:'De face',n:[0,.28,.96],a:.436,b:.352,k:.392,e:/^Départ de l’aorte$/,c:[.014,1.305,.0246],h:.185,w:.18,L:['Oreillette droite','Ventricule droit','Ventricule gauche','Départ de l’aorte','Valve aortique','Tronc pulmonaire','Valve pulmonaire','Oreillette gauche','Cloison entre les ventricules','Arrivée des veines caves']}}},
ce:{f:'oeil-ouvert',t:'Œil ouvert',o:'l’œil',re:/^Globe oculaire$/,v:{
q:{t:'Du dessus',n:[0,1,0],a:1.254,b:1.165,k:1.207,c:[-.004,1.2,-.012],h:.19,w:.122,d:[0,1.2],L:['Cornée','Iris','Cristallin','Rétine','Macula','Départ du nerf optique','Sclère','Choroïde','Corps ciliaire','Corps vitré']},
f:{t:'De côté',n:[1,0,0],a:.053,b:-.03,k:.002,c:[0,1.205,-.02],h:.125,w:.185,d:[1.25,.12],L:['Cornée','Iris','Cristallin','Rétine','Choroïde','Sclère','Corps ciliaire','Humeur aqueuse','Corps vitré']}}},
cr:{f:'rein-ouvert',t:'Rein ouvert',o:'le rein',re:/^Reins$/,w:/^(Arrivée|Départ)/,m:.2,v:{
q:{t:'De face',n:[.717,.405,.568],a:.526,b:.455,k:.489,c:[-.016,1.197,.010],h:.145,w:.138,d:[.75,.3],L:['Cortex du rein','Pyramides du rein','Colonnes du rein','Calices du rein','Bassinet','Sinus du rein','Départ de l’uretère','Arrivée de l’artère rénale','Capsule du rein']},
f:{t:'En travers',n:[-.231,.906,-.354],a:1.157,b:1.03,k:1.09,c:[-.018,1.19,.010],h:.12,w:.13,d:[.2,.95],L:['Cortex du rein','Pyramides du rein','Colonnes du rein','Calices du rein','Bassinet','Sinus du rein','Capsule du rein']}}},
co:{f:'oreille-ouverte',t:'Oreille ouverte',o:'l’oreille',re:/^(Osselets de l’oreille|Nerf cochléaire|Nerf vestibulaire|Nerf vestibulocochléaire \(VIII\))$/,z:/^(Marteau|Enclume|Étrier|Canaux|Cochlée|Nerf)/,w:/^(Marteau|Enclume|Étrier|Tympan|Trompe|Canaux|Cochlée|Nerf)/,m:.3,v:{
q:{t:'Entière',n:[.222,0,.975],a:.05,b:-.055,k:-.0037,c:[.014,1.2,0],h:.13,w:.165,s:.02,d:[.3,.12],L:['Pavillon de l’oreille','Conduit auditif','Tympan','Marteau','Cochlée','Canaux de l’équilibre','Trompe d’Eustache','Os du rocher']},
z:{t:'De près',n:[.222,0,.975],a:.05,b:-.055,k:-.0037,c:[-.026,1.208,0],h:.062,w:.078,s:.12,d:[.3,.12],L:['Tympan','Marteau','Enclume','Étrier','Cochlée','Canaux de l’équilibre','Trompe d’Eustache','Nerf de l’oreille interne']},
f:{t:'De côté',n:[1,0,0],a:.092,b:-.05,k:-.0215,c:[-.01,1.2,-.012],h:.135,w:.125,d:[1.25,.12],L:['Tympan','Marteau','Enclume','Étrier','Cochlée','Canaux de l’équilibre','Trompe d’Eustache','Os du rocher']}}},
cd:{f:'dent-ouverte',t:'Dent ouverte',o:'une dent',re:/^(Dents|Gencives)$/,m:.25,v:{
q:{t:'De côté',n:[0,0,1],a:.045,b:-.04,k:.0021,c:[0,1.2,0],h:.13,w:.1,d:[.22,.12],L:['Émail','Dentine','Pulpe','Gencive','Os de la mâchoire','Ligament de la dent','Nerf de la dent','Vaisseaux de la dent','Cément']},
f:{t:'De profil',n:[1,0,0],a:.05,b:-.05,k:.0075,c:[0,1.2,0],h:.13,w:.085,d:[1.25,.12],L:['Émail','Dentine','Pulpe','Gencive','Os de la mâchoire','Ligament de la dent','Nerf de la dent','Cément']}}},
cg:{f:'genou-ouvert',t:'Genou ouvert',o:'le genou',re:/genou$|^Ménisque (médial|latéral)$|^Ligament croisé/,w:/^Croisé/,m:.3,v:{
q:{t:'De côté',n:[1,0,0],a:.056,b:-.05,k:.003,c:[0,1.2,0],h:.17,w:.115,d:[1.25,.12],L:['Bas du fémur','Haut du tibia','Rotule du genou','Cartilage du genou','Croisé avant','Croisé arrière','Tendon de la rotule','Tendon du quadriceps','Graisse sous la rotule']},
f:{t:'De face',n:[0,0,1],a:.045,b:-.05,k:-.008,e:/^Ligament/,c:[0,1.2,0],h:.17,w:.115,d:[.15,.12],L:['Bas du fémur','Haut du tibia','Cartilage du genou','Ménisque interne','Ménisque externe','Croisé avant','Ligament interne du genou','Ligament externe du genou']}}},
cp:{f:'poumon-ouvert',t:'Poumons ouverts',o:'les poumons',re:/^(Poumon.*|Bronches|Trachée.*)$/,w:/^(Arbre|Bas de la|Artères|Veines)/,v:{
q:{t:'De face',n:[0,0,1],a:.056,b:-.05,k:-.011,c:[0,1.205,0],h:.19,w:.16,d:[.12,.1],L:['Lobe supérieur droit','Lobe moyen droit','Lobe inférieur droit','Lobe supérieur gauche','Lobe inférieur gauche','Arbre des bronches','Bas de la trachée','Artères dans les poumons','Veines dans les poumons']},
f:{t:'Du dessus',n:[0,1,0],a:1.278,b:1.13,k:1.203,c:[0,1.2,0],h:.16,w:.165,d:[0,1.25],L:['Lobe supérieur droit','Lobe moyen droit','Lobe inférieur droit','Lobe supérieur gauche','Lobe inférieur gauche','Arbre des bronches','Artères dans les poumons','Veines dans les poumons']}}},
cb:{f:'cerveau-ouvert',t:'Cerveau ouvert',o:'le cerveau',re:/^Cerveau$/,m:.25,v:{
q:{t:'Au milieu',n:[1,0,0],a:.054,b:-.05,k:.0004,c:[0,1.2,0],h:.15,w:.148,d:[1.35,.08],L:['Matière grise','Corps calleux du cerveau','Thalamus du cerveau','Tronc cérébral','Cervelet en coupe','Hypothalamus du cerveau','Hippocampe et fornix','Ventricules du cerveau','Hypophyse du cerveau']},
f:{t:'De face',n:[0,0,1],a:.066,b:-.06,k:.0065,c:[0,1.2,0],h:.15,w:.118,d:[.12,.1],L:['Matière grise','Matière blanche','Corps calleux du cerveau','Thalamus du cerveau','Noyaux gris profonds','Ventricules du cerveau','Tronc cérébral','Hippocampe et fornix','Amygdale du cerveau']},
h:{t:'Du dessus',n:[0,1,0],a:1.255,b:1.14,k:1.2015,c:[0,1.2,0],h:.17,w:.12,d:[0,1.4],L:['Matière grise','Matière blanche','Corps calleux du cerveau','Thalamus du cerveau','Noyaux gris profonds','Ventricules du cerveau','Hippocampe et fornix']}}},
cs:{f:'estomac-ouvert',t:'Estomac ouvert',o:'l’estomac',re:/^Estomac$/,w:/^Bas de/,m:.3,v:{
q:{t:'De face',n:[-.126,.596,.793],a:.762,b:.672,k:.7178,c:[.004,1.2,0],h:.14,w:.125,d:[0,.5],L:['Muscle de l’estomac','Muqueuse de l’estomac','Suc gastrique','Bas de l’œsophage','Début du duodénum']},
f:{t:'De côté',n:[1,0,0],a:.064,b:-.03,k:.018,c:[0,1.2,0],h:.14,w:.11,d:[1.2,.15],L:['Muscle de l’estomac','Muqueuse de l’estomac','Suc gastrique','Bas de l’œsophage']}}}},IP=new T.Plane();
let inn=null;const ent=n=>[INN[inn.g].w,cur().e].some(x=>x&&x.test(n)),cur=()=>INN[inn.g].v[inn.m],ouv=n=>Object.keys(INN).find(g=>INN[g].re.test(n))||(IDX.some(q=>q.n===n&&/^b[123]$/.test(q.g))?'cb':undefined);
function plane(k){const c=cur(),v=(c.a-k)/(c.a-c.b);IP.normal.set(...c.n).normalize().negate();IP.constant=k;$('cr').value=v;$('cr').style.setProperty('--p',v*100+'%');dirty=true}
function face(m){inn.m=m;const c=cur(),n=c.n;plane(c.k);for(const b of $('cm').children)b.setAttribute('aria-pressed',b.dataset.m===m);look();const asp=(innerWidth-(wideW()?188:0))/innerHeight,use=(innerHeight-free()-(wideW()?56:106))/innerHeight;const az=c.d?c.d[0]:Math.atan2(n[0],n[2]),dx=wideW()?c.w*(c.s||.25):0;fly([c.c[0]-Math.cos(az)*dx,c.c[1],c.c[2]+Math.sin(az)*dx],Math.max(c.h,c.w/asp*use),az,c.d?c.d[1]:Math.asin(n[1]))}
function openIn(g,n){sheet();if(sel)pick(null);const o=INN[g];inn=inn?{...inn,g}:{g,t:ctl.target.clone(),p:cam.position.clone()};$('ct').textContent=o.t;$('cm').textContent='';for(const m in o.v){const b=el('button','',o.v[m].t);b.dataset.m=m;b.onclick=()=>face(m);$('cm').append(b)}
 $('cut').hidden=false;document.body.classList.add('inn');hint();face(n&&o.z&&o.z.test(n)?'z':n&&(o.x?o.x.test(n):!o.v.q.L.includes(n)&&o.v.f.L.includes(n))?'f':'q');need(o.f).then(()=>{if(!inn||inn.g!==g)return;look();const p=n&&find(n);if(p)pick(p)})}
function closeIn(back){if(!inn)return;const o=inn;inn=null;$('cut').hidden=true;document.body.classList.remove('inn');hint();if(sel&&INN[sel.g])pick(null);else look();if(back)move(o.t,o.p)}
// vue isolée : l'élément seul, un seul côté quand il est pair
let iso=null;const HALF=new T.Plane(new T.Vector3(1,0,0),0);
function alone(){if(!sel)return;const p=sel,a=p.m.geometry.attributes.position,b=new T.Box3(),q=new T.Vector3(),mx=sex==='f'?-.007:0;let gap=1,R=0,Lf=0;for(let i=0;i<a.count;i++){const x=a.getX(i)-mx;gap=Math.min(gap,Math.abs(x));x>0?R++:Lf++}
 const pair=gap>.006&&R>a.count*.2&&Lf>a.count*.2;for(let i=0;i<a.count;i++){q.fromBufferAttribute(a,i);if(!pair||q.x>mx)b.expandByPoint(q)}HALF.constant=-mx;
 iso={pair,t:ctl.target.clone(),p:cam.position.clone()};look();$('card').classList.add('iso');$('one').lastChild.textContent='Revenir au corps';
 const c=b.getCenter(new T.Vector3()),z=b.getSize(new T.Vector3()),w=Math.hypot(z.x,z.z),asp=(innerWidth-(wideW()?188:0))/innerHeight,use=(innerHeight-free()-(wideW()?56:106))/innerHeight;
 fly(c.toArray(),Math.max(.03,z.y*1.12,w/asp*use*1.12),Math.atan2(cam.position.x-ctl.target.x,cam.position.z-ctl.target.z),.08)}
function unalone(back){if(!iso)return;const o=iso;iso=null;$('card').classList.remove('iso');$('one').lastChild.textContent='Voir seul';if(back){look();move(o.t,o.p)}}
function look(){LK=new Set(iso?[]:rel.flatMap(x=>x[1]).map(find).filter(Boolean));for(const p of parts){const s=sel===p||LK.has(p),dim=sel&&!s;p.m.visible=inn?p.g===inn.g:(!p.s||p.s===sex)&&(s||on[p.g]&&!(body()&&!depth&&!sel)&&!gone.has(p)&&!(dim&&p.mu))&&(!iso||sel===p);p.mat.clippingPlanes=p.pk.clippingPlanes=inn?ent(p.n)?null:[IP]:iso?iso.pair&&s?[HALF]:null:!s&&(p.mu?half:p.g==='b1'&&cutB)?CUT[sex]:null;p.mat.needsUpdate=true;glow(p)}
 const amb=sel&&!iso&&!inn&&(sel.mu||LK.size||body());if(amb)need('corps');if(body()&&!sel&&!inn&&depth<1)need('humain');for(const k in ctx)ctx[k].forEach(o=>o.visible=k==='skin'+sex&&(on.skin&&!iso&&!inn||!!amb));skinA();$('depth').hidden=!body()||!!inn;
 if($('mus').dataset.m!==String(subm))sub();
 for(const b of $('mus').querySelectorAll('[data-l]'))b.setAttribute('aria-pressed',on[b.dataset.l]);if($('half'))$('half').setAttribute('aria-pressed',subm==='Cerveau'?cutB:half);
 $('back').hidden=!gone.size;$('back').textContent='Remettre '+gone.size;for(const b of $('solo').children)b.dataset.k&&b.setAttribute('aria-pressed',b.dataset.k===mode);$('mus').hidden=!subm||!!inn;ensure();
 labels();dirty=true}
function pick(p,go){if(inn&&p&&!INN[p.g])closeIn();if(iso)unalone(!p);sel=p;$('ins').hidden=!p||!!INN[p.g]||!ouv(p.n);$('more').hidden=!p||!FI[p.n];hover(null);relate(p);if(p){chips();$('toast').hidden=true;gone.delete(p);$('cn').textContent=p.n;$('cd').textContent=p.d;$('cs').textContent=G[p.g][0]+(p.x===2?' · schéma agrandi, pas à l’échelle':p.x?' · tracé approximatif, ajouté au modèle':'')+(p.s!=='f'||p.x?'':p.own?' · modèle d’une vraie femme':' · adapté au corps de la femme');if(!used){used=1;store('atlas-touche','1');hint()}}
 $('card').hidden=!p;document.querySelector('footer').classList.toggle('has',!!p);look();if(p&&go)zoomTo(p)}
function chips(){const o=$('cl');o.textContent='';o.hidden=!rel.length;for(const[t,a]of rel){const w=el('div'),l=el('div','ch');w.append(el('b','',t),l);for(const n of a){const b=el('button','',n);b.style.setProperty('--c',G[IDX.find(q=>q.n===n&&(!q.z||q.z===sex)).g][1]);b.onclick=()=>{const q=find(n);if(q)pick(q)};l.append(b)}o.append(w)}}
const wideW=()=>innerWidth>=900,free=()=>wideW()?56:document.querySelector('footer').offsetHeight;
function fly(t,h,az,el=.06){const H=innerHeight,f=free(),top=wideW()?56:106,use=Math.max(.35,(H-f-top)/H);
 const asp=innerWidth/innerHeight,need=Math.max(h/use,h*.42/asp),d=need/2/Math.tan(cam.fov*Math.PI/360);
 // décale la cible pour centrer dans la zone libre
 const tg=new T.Vector3(...t);tg.y-=(f-top)/H/2*need;if(innerWidth>=900){const x=94/H*need;tg.x-=Math.cos(az)*x;tg.z+=Math.sin(az)*x}
 const e=tg.clone().add(new T.Vector3(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(d));
 move(tg,e)}
function move(tg,e){if(!ctl.enableDamping){ctl.target.copy(tg);cam.position.copy(e);dirty=true;return}
 const s0=new T.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)),s1=new T.Spherical().setFromVector3(e.clone().sub(tg));
 let dt=s1.theta-s0.theta;dt=Math.atan2(Math.sin(dt),Math.cos(dt));anim={t0:performance.now(),a:ctl.target.clone(),b:tg,s0,s1,dt}}
function setView(k){closeIn();view=k;$('zn').textContent=k;const v=V[k];vt=k==='Peau'?v[0]:shape(v[0]);if(sel)pick(null);
 fly(vt,v[1],v[2],v[5]);look()}
function zoomTo(p){const a=p.m.geometry.attributes.position,b=new T.Box3(),q=new T.Vector3();let s=0;for(let i=0;i<a.count;i++)s+=Math.abs(a.getX(i));const half=s/a.count>.03;
 for(let i=0;i<a.count;i++){q.fromBufferAttribute(a,i);if(!half||q.x>0)b.expandByPoint(q)}
 const c=b.getCenter(new T.Vector3()),z=b.getSize(new T.Vector3());const az=Math.atan2(cam.position.x-ctl.target.x,cam.position.z-ctl.target.z);fly(c.toArray(),Math.max(.15,z.y*1.2,z.x*2.4,z.z*1.5),az,.08)}
// étiquettes
let L=[];const tag=(p,q,t)=>{const b=document.createElement('button'),d=document.createElement('i'),u=document.createElement('u');b.textContent=t;b.onclick=()=>{hover(null);pick(p)};b.onpointerenter=e=>e.pointerType==='mouse'&&hover(p,e.clientX,e.clientY);b.onpointerleave=()=>hover(null);d.style.background=INN[p.g]?'#'+p.c.getHexString():G[p.g][1];$('lab').append(u,d,b);L.push({q,b,d,u,w:b.offsetWidth,h:b.offsetHeight})};
function labels(){$('lab').textContent='';L=[];const v=V[view];if(!parts.length)return;
 if(inn){if(sel||!names)return;for(const n of cur().L){if(L.length>(innerWidth<900?7:9))break;const p=find(n);if(!p)continue;const a=p.m.geometry.attributes.position,q=new T.Vector3(),m=new T.Vector3(),c=[];for(let i=0;i<a.count;i++){const e=IP.distanceToPoint(q.fromBufferAttribute(a,i));if(e>0&&e<.004||ent(n)){c.push(i);m.add(q)}}if(c.length<8)continue;m.divideScalar(c.length);
   let bi=0,bd=9;for(const i of c){const e=q.fromBufferAttribute(a,i).distanceTo(m);if(e<bd){bd=e;bi=i}}q.fromBufferAttribute(a,bi);tag(p,q,n.replace(' entre les ventricules','').replace('Arrivée des v','V').replace('Départ de l’a','A').replace('Départ du n','N').replace('Départ de l’u','U').replace('Arrivée de l’a','A').replace(/ (du rein|du genou|du cerveau|en coupe|de l’estomac)$/,''))}return}
 const lv=body()?Math.round(depth):-1,md=lv<0?mode:['','Muscles','c2','c3','c4','Organes','Squelette'][lv];const back=Math.cos(v[2])<0,tg=mode==='Articulations'&&/entier|Tronc|Dos|Jambe|Bras/.test(view)?JOINTS:view===GEN&&/Organes|Génital/.test(md)?[REP[sex],REP[sex]]:TAG[md]||null;let N=sel||!names||!md?[]:tg?tg[+back]:v[3];if(sex==='f'&&view!==GEN){N=N.map(n=>FN[n]===undefined?n:FN[n]);if(md==='Organes'&&N.length)N=[...N.slice(0,3),FO[0],...N.slice(3),...FO.slice(1)]}
 for(const n of N){if(tg&&L.length>(mode==='Peau'?11:innerWidth<900?7:9))break;const p=find(n);if(!p||!on[p.g]||lv>=0&&LAY[p.g]!==lv||mode==='Cerveau'&&(p.g==='b1'?cutB:p.g[0]==='b'&&on.b1&&!cutB))continue;
  const a=p.m.geometry.attributes.position,c=[];for(let i=0;i<a.count;i++)if((a.getX(i)>-.002||md==='Organes')&&(mode!=='Peau'||a.getZ(i)>-.003)&&(!tg||Math.abs(a.getX(i)-vt[0])<v[1]*.3)&&Math.abs(a.getY(i)-vt[1])<v[1]*.42)c.push(i);if(!c.length)continue;
  c.sort((i,j)=>a.getY(i)-a.getY(j));const q=new T.Vector3().fromBufferAttribute(a,c[c.length>>1]);
  tag(p,q,(p.g==='b1'?n.replace(/.*\((.)(.*)\)/,(_,a,z)=>a.toUpperCase()+z):n).replace('digitaux palmaires propres','digitaux').replace(', partie thoraco-abdominale',''))}}
function place(){const W=innerWidth,H=innerHeight,wide=W>=900,x0=wide?188:0,Y0=wide?74:112,B=H-document.querySelector('footer').offsetHeight-4,q=new T.Vector3();
 let P=L.map(l=>{q.copy(l.q).project(cam);return{l,x:(q.x+1)/2*W,y:(1-q.y)/2*H,z:q.z}});
 const ok=P.filter(p=>p.z<1&&p.x>x0+4&&p.x<W-4&&p.y>Y0-10&&p.y<B);for(const{l}of P)l.b.style.visibility=l.d.style.visibility=l.u.style.visibility=ok.some(p=>p.l===l)?'':'hidden';
 ok.sort((a,b)=>a.x-b.x);const m=ok.length>>1,pad=wide?inn?20:Math.max(10,(W-x0)/2-330):8;
 if(inn&&!wide){const N=ok.length,sl=ok.map((_,i)=>{const R=i>=m,n=R?N-m:m,j=R?i-m:i,t=n+1>>1;return{x:R?W-70:70,y:j<t?Y0+14+j*29:B-48-(n-1-j)*29}}),D=(p,i)=>Math.hypot(p.x-sl[i].x,p.y-sl[i].y);for(let g=1,z=0;g&&z<20;z++){g=0;for(let i=0;i<N;i++)for(let j=i+1;j<N;j++)if(D(ok[i],j)+D(ok[j],i)<D(ok[i],i)+D(ok[j],j)-.5){[ok[i],ok[j]]=[ok[j],ok[i]];g=1}}}
 [ok.slice(0,m),ok.slice(m)].forEach((c,right)=>{if(!inn||wide)c.sort((a,b)=>a.y-b.y);let y=Y0;for(const p of c){p.Y=Math.max(y,p.y-p.l.h/2);y=p.Y+p.l.h+6}
  if(inn&&!wide){const t=c.length+1>>1;let a=Y0,b=B-34;c.forEach((p,i)=>{if(i<t){p.Y=a;a+=p.l.h+4}});for(let i=c.length;i-->t;){b-=c[i].l.h;c[i].Y=b;b-=4}}
  let e=B;for(let i=c.length;i--;){const p=c[i];p.Y=Math.min(p.Y,e-p.l.h);e=p.Y-6;const l=p.l,X=right?W-pad-l.w:x0+pad,ax=right?X:X+l.w,ay=p.Y+l.h/2,dx=ax-p.x,dy=ay-p.y;
   l.b.style.transform=`translate(${X}px,${p.Y}px)`;l.d.style.transform=`translate(${p.x}px,${p.y}px)`;l.u.style.width=Math.hypot(dx,dy)+'px';l.u.style.transform=`translate(${p.x}px,${p.y}px) rotate(${Math.atan2(dy,dx)}rad)`}})}
// sélection : petite image d'identifiants autour du doigt
const S=31,rt=new T.WebGLRenderTarget(S,S);
function hit(x,y){const w=innerWidth,h=innerHeight,hid=[];cam.setViewOffset(w,h,x-S/2,y-S/2,S,S);
 for(const k in ctx)for(const o of ctx[k])if(o.visible){o.visible=false;hid.push(o)}
 const sol=solid();for(const p of parts){p.m.material=p.pk;if(p.z){if(p.z.visible){p.z.visible=false;hid.push(p.z)}if(!sol&&p.m.visible&&sel!==p){p.m.visible=false;hid.push(p.m)}}else if((p.a<(INN[p.g]?.3:1)||fade(p)>.5)&&p.m.visible){p.m.visible=false;hid.push(p.m)}}for(const p of parts)if(p.y&&p.y.visible){p.y.visible=false;hid.push(p.y)}r.setRenderTarget(rt);r.setClearColor(0);r.clear();r.render(sc,cam);const b=new Uint8Array(S*S*4);r.readRenderTargetPixels(rt,0,0,S,S,b);
 r.setRenderTarget(null);r.setClearColor('#1d1220');cam.clearViewOffset();for(const p of parts)p.m.material=p.mat;hid.forEach(o=>o.visible=true);
 let best=null,bd=1e9;for(let i=0;i<S*S;i++){const id=b[i*4]+b[i*4+1]*256;if(!id)continue;const p=parts[id-1];if(!p)continue;const d=Math.hypot(i%S-S/2,(i/S|0)-S/2)+(p.nv?0:3);if(d<bd){bd=d;best=p}}return best}
// survol à la souris : surbrillance et nom
let hv=null,mv=null,last=0;
function hover(p,x,y){if(p!==hv){const o=hv;hv=p;if(o)glow(o);if(p)glow(p);$('tip').textContent=p?p.n:'';$('tip').hidden=!p;r.domElement.style.cursor=p?'pointer':'grab';dirty=true}
 if(p){const t=$('tip'),X=x+16+t.offsetWidth>innerWidth-8?x-12-t.offsetWidth:x+16,Y=Math.min(y+18,innerHeight-t.offsetHeight-8);t.style.transform=`translate(${Math.max(8,X)}px,${Y}px)`}}
let dn=null;const cv=r.domElement;
cv.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!e.buttons)mv=[e.clientX,e.clientY];else{mv=null;hover(null)}});
cv.addEventListener('pointerleave',()=>{mv=null;hover(null)});
cv.addEventListener('pointerdown',e=>{dn=dn||!e.isPrimary?{bad:1}:{x:e.clientX,y:e.clientY,t:performance.now()};anim=null});
cv.addEventListener('pointerup',e=>{if(!e.isPrimary)return;const d=dn;dn=null;if(d&&!d.bad&&parts.length&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<8&&performance.now()-d.t<500){if(iso)return;if(body()&&depth<.5&&!sel&&!inn)toast('C’est la peau. Fais glisser le curseur pour voir dessous.','OK',null,3500);else pick(hit(e.clientX,e.clientY))}});
cv.addEventListener('pointercancel',()=>dn=null);
ctl.addEventListener('change',()=>dirty=true);
// liste
const norm=s=>norm0(s).replace(/œ/g,'oe').replace(/æ/g,'ae').replace(/[’']/g,' '),norm0=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’']/g,' ').toLowerCase();
function open(p){sheet();if(INN[p.g])return openIn(p.g,p.n);if(p.z&&p.z!==sex)gender(p.z);if(!on[p.g])solo(p.g==='o5'?'Génital':ORDER.find(k=>k!=='Génital'&&SOLO[k]&&SOLO[k].includes(p.g)));if(p.g==='o5'){on.o5=true;look()}const q=find(p.n);if(q)pick(q,true);else{pick(null);want=p;need(p.f)}}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
let shown='';
// un seul panneau : recherche, zones, couches, aide
function sheet(k){const o=$('sb');shown=k||'';$('sheet').hidden=!k;$('f').hidden=k!=='find';$('sheet').className=k==='find'||k==='help'||k==='fiche'||k==='ouvrir'?'full':'';if(!k)return;hover(null);o.textContent='';o.scrollTop=0;
 $('sh').textContent={find:'Chercher',zone:'Quelle zone ?',lays:'Couches',ouvrir:'Voir l’intérieur',help:'Aide et sources',fiche:sel&&sel.n}[k];
 if(k==='fiche')fiche(o);
 if(k==='ouvrir'){o.append(el('p','','Touche une partie du corps pour la couper et regarder dedans.'));const g=el('div');g.id='og';ORG.forEach((x,i)=>{const b=el('button'),v=el('i');v.style.backgroundPosition=i%3*50+'% '+(i/3|0)*50+'%';b.append(v,el('span','',x[1]));if(inn&&inn.g===x[0])b.setAttribute('aria-current','true');b.onclick=()=>openIn(x[0]);g.append(b)});o.append(g)}
 if(k==='find'){$('q').value='';list();$('q').focus()}
 if(k==='zone'){const Z=[['Tête',50,16],['Cou',50,33],['Épaule',70,43],['Thorax',50,55],['Bras',78,72],['Tronc',50,78],['Bassin',50,100],['Main',84,113],['Genou',60,157],['Jambe',60,132],['Pied',61,204]];
  o.innerHTML='<div id="zg"><svg viewBox="0 0 100 215" aria-hidden="true"><g fill="none" stroke="#6b5173" stroke-linecap="round" stroke-linejoin="round"><circle cx="50" cy="16" r="12" fill="#6b5173"/><path stroke-width="9" d="M50 26v10"/><path stroke-width="11" d="M32 45 22 78 17 110M68 45l10 33 5 32"/><path stroke-width="15" d="M42 104 40 155 39 198M58 104l2 51 1 43"/><path stroke-width="8" d="M39 202l-5 3M61 202l5 3"/></g><path fill="#6b5173" d="M32 40q18-7 36 0 3 25-3 38l3 28q-18 9-36 0l3-28q-6-13-3-38z"/>'+Z.map(z=>`<circle data-z="${z[0]}" cx="${z[1]}" cy="${z[2]}" r="4.5"${z[0]===view?' class="on"':''}/>`).join('')+'</svg><div></div></div>';
  const go=z=>{sheet();if(z===GEN)return solo('Génital');if(mode==='Génital')solo('Organes');setView(z)};for(const c of o.querySelectorAll('[data-z]'))c.onclick=()=>go(c.dataset.z);
  for(const z of ['Corps entier','Dos','Tête','Cou','Épaule','Bras','Main','Thorax','Tronc','Bassin',GEN,'Jambe','Genou','Pied']){const b=el('button','',z==='Dos'?'De dos':z);b.setAttribute('aria-pressed',z===view);b.onclick=()=>go(z);o.querySelector('#zg div').append(b)}}
 if(k==='lays'){const sw=(t,c,v,f)=>{const b=el('button','sw');b.setAttribute('role','switch');b.append(el('span','',t));b.style.setProperty('--c',c);b.setAttribute('aria-checked',v());b.onclick=()=>{f();b.setAttribute('aria-checked',v())};o.append(b)};
  sw('Noms sur le dessin','#fbeee6',()=>names,()=>{names=!names;look()});
  if(mode==='Peau')o.append(el('p','','La coupe de peau est un modèle à part. Retire ses couches avec les boutons au-dessus de la barre du bas.'));
  else if(body())o.append(el('p','','Ici, c’est le curseur du bas qui enlève les couches. Choisis un autre système dans la barre du bas pour en combiner plusieurs.'));
  else{o.append(el('h3','','Ajouter ou retirer un système'));for(const f of FAM)sw(f.t,f.c,()=>f.k.some(k=>on[k]),()=>{const v=!f.k.some(k=>on[k]);for(const k of f.k)on[k]=v;look()})}}
 if(k==='help'){o.append($('about').content.cloneNode(true));
  if(self.AndroidUpdate){const i=JSON.parse(AndroidUpdate.info()||'{}');o.append(el('h3','','Application'),el('p','','Version '+(i.version||'?')+'. Les mises à jour s’installent toutes seules, sans rien toucher.'));const b=el('button','','Chercher une mise à jour');b.style.background='var(--pan2)';b.onclick=()=>{asked=1;b.textContent='Recherche…';AndroidUpdate.check();upBtn=b};o.append(b)}}}
// fiche complète
const TITRES={X:{L:'Où ça se trouve',V:'Ce qu’il touche',C:'De quoi c’est fait',A:'À quoi ça sert',D:'La taille',R:'Pour le sentir',K:'Bon à savoir',P:'Quand il y a un problème'},N:{O:'D’où il part',T:'Son trajet',S:'Ce qu’il fait sentir',M:'Ce qu’il commande',R:'Bon à savoir',P:'Quand il y a un problème'},M:{O:'S’attache ici',I:'Et tire sur',M:'Son mouvement',R:'Pour le sentir',K:'Bon à savoir',P:'Quand il y a un problème'}},FEM=/^(Racine|Corde|Division|Moelle|Queue)/,PLU=/^(Nerfs|Rameaux|Racines|Ganglions|Muscles|Releveurs|Abaisseurs|Rotateurs)/;
function fiche(o){const p=sel,f=FI[p.n],k=f.L?'X':M.test(p.g)?'M':'N',fe=FEM.test(p.n),pl=PLU.test(p.n);o.append(el('p','lead',p.d));
 const fix=t=>pl?t.replace('D’où il part',FEM.test(p.n)||/^Racines/.test(p.n)?'D’où elles partent':'D’où ils partent').replace('Son trajet','Leur trajet').replace(/qu’il /,/^Racines/.test(p.n)?'qu’elles ':'qu’ils ').replace('fait sentir','font sentir').replace('commande','commandent').replace('S’attache ici','S’attachent ici').replace('Et tire sur','Et tirent sur').replace('Son mouvement','Leur mouvement').replace('Pour le sentir','Pour les sentir'):fe?t.replace('D’où il part','D’où elle part').replace('qu’il ','qu’elle '):t;
 const non=k==='M'&&/^(Aponévrose|Ligne|Tractus|Tendon)/.test(p.n),centre=/^(Chiasma|Mésencéphale|Pont$|Bulbe r|Moelle|Queue|Ganglions spinaux|Globe)/.test(p.n);
 for(const c of/art|vei/.test(p.g)?'VLACDRKP':'OITSMLVCADRKP')if(f[c]){let t=TITRES[k][c];if(non)t={O:'Part de',I:'Rejoint',M:'À quoi ça sert'}[c]||(c==='R'?'Pour le repérer':t);else if(k==='X'){if(c==='V')t={art:'D’où vient le sang',vei:'D’où vient le sang',j:'Ce que ça relie'}[p.g]||'Autour';if(c==='A')t={art:'Ce que ça alimente',vei:'Où va le sang'}[p.g]||t;if(c==='L'&&/art|vei/.test(p.g))t='Où ça passe';if(c==='R')t='Pour le repérer sur toi'}else if(centre)t={O:'Ce que c’est',T:'Où ça se trouve',S:'Ce qui y passe',M:'À quoi ça sert'}[c]||t;else t=fix(t);
  const s=el('section',c==='P'?'pb':'');s.append(el('h3','',t),el('p','',f[c]));o.append(s)}
 for(const[t,a]of rel){const s=el('section'),l=el('div','ch wrap');s.append(el('h3','',t),l);for(const n of a){const b=el('button','',n);b.style.setProperty('--c',G[IDX.find(q=>q.n===n&&(!q.z||q.z===sex)).g][1]);b.onclick=()=>{const q=find(n);if(q){sheet();pick(q)}};l.append(b)}o.append(s)}
 const og=!INN[p.g]&&ouv(p.n);if(og){const b=el('button','big','Ouvrir '+INN[og].o+' en 3D');b.onclick=()=>openIn(og);o.append(b)}
 const b=el('button',og?'big alt':'big',inn?'Revenir à la vue ouverte':'Voir seul en 3D');b.onclick=()=>{sheet();if(!iso&&!inn)alone()};o.append(b,el('p','note','Pour comprendre, pas pour faire un diagnostic. Une douleur qui dure, une perte de force ou un engourdissement se montrent à un médecin.'))}
const ORG=[['cq','Cœur','coeur coeurs'],['ce','Œil','oeil oeils yeux'],['cr','Rein','rein reins'],['co','Oreille','oreille oreilles'],['cd','Dent','dent dents'],['cg','Genou','genou genoux'],['cp','Poumons','poumon poumons'],['cb','Cerveau','cerveau cerveaux'],['cs','Estomac','estomac ventre']],DEDANS='interieur interne ouvert ouverte dedans coupe'.split(' ');
function list(){const w=norm($('q').value).split(/\s+/).filter(Boolean),o=$('sb');o.textContent='';let n=0;
 const put=(t,c,m)=>{if(!m.length)return;n+=m.length;const h=el('h3','dot',t);h.style.setProperty('--c',c);o.append(h);for(const p of m){const b=el('button','it',p.n);b.onclick=()=>open(p);o.append(b)}},ok=p=>w.every(x=>norm(p.n+' '+p.d+' '+G[p.g][0]).includes(x));
 const og=ORG.filter(x=>{const y=x[2].split(' ');return!w.length||w.some(a=>a.length>1&&y.some(b=>b.startsWith(a)))&&w.every(a=>y.concat(DEDANS).some(b=>b.startsWith(a)))});if(og.length){const h=el('h3','dot','Ouvrir en 3D');h.style.setProperty('--c','#ffd23f');o.append(h);n+=og.length;for(const x of og){const b=el('button','it org',x[1]+' : voir l’intérieur');b.onclick=()=>openIn(x[0]);o.append(b)}}
 const q=' '+norm($('q').value).trim(),top=w.length?IDX.filter(p=>(!p.z||p.z===sex)&&(' '+norm(p.n)).includes(q)).sort((a,b)=>(' '+norm(b.n)+' ').includes(q+' ')-(' '+norm(a.n)+' ').includes(q+' ')||a.n.length-b.n.length).slice(0,4):[];put('Le plus proche','#ffd23f',top);
 for(const g in G)put(G[g][0],G[g][1],IDX.filter(p=>p.g===g&&(!p.z||p.z===sex)&&!top.includes(p)&&ok(p)));
 if(w.length)put(sex==='f'?'Seulement sur le modèle d’homme':'Seulement sur le modèle de femme','#ffd23f',IDX.filter(p=>p.z&&p.z!==sex&&ok(p)&&!IDX.some(q=>q.z===sex&&q.n===p.n)))
 if(!n)o.append(el('p','',IDX.length?'Rien trouvé. Essaie une partie du corps, comme « pied » ou « joue ».':'Chargement de la liste…'))}
let tm=0;function toast(t,b,f,ms){$('tt').textContent=t;$('tb').textContent=b||'OK';$('toast').hidden=false;$('tb').onclick=()=>{$('toast').hidden=true;dirty=true;f&&f()};clearTimeout(tm);if(ms)tm=setTimeout(()=>{$('toast').hidden=true;dirty=true},ms);dirty=true}
$('q').oninput=list;$('f').onsubmit=e=>{e.preventDefault();const b=$('sb').querySelector('.it');b&&b.click()};
$('open').onclick=()=>sheet('find');$('zone').onclick=()=>sheet(shown==='zone'?'':'zone');$('lays').onclick=()=>sheet(shown==='lays'?'':'lays');$('help').onclick=()=>sheet('help');$('close').onclick=()=>sheet();
$('home').onclick=()=>inn?face(inn.m):setView(view);cv.addEventListener('pointerdown',()=>shown&&sheet());
const backKey=()=>{if(shown){sheet();return true}if(iso){unalone(true);return true}if(sel){pick(null);return true}if(inn){closeIn(true);return true}return false};addEventListener('keydown',e=>{if(e.key==='Escape')backKey()});
$('ins').onclick=()=>openIn(ouv(sel.n));$('cx').onclick=()=>closeIn(true);$('ca').onclick=()=>sheet('ouvrir');$('cr').oninput=()=>{const c=cur();plane(c.a-(c.a-c.b)*$('cr').value);labels()};
$('zoom').onclick=()=>zoomTo(sel);$('more').onclick=()=>sheet('fiche');$('one').onclick=()=>iso?unalone(true):alone();$('clr').onclick=()=>pick(null);
$('off').onclick=()=>{const p=sel;pick(null);gone.add(p);look();toast('Caché : '+p.n,'Annuler',()=>{gone.delete(p);look()},5000)};
$('back').onclick=()=>{gone.clear();look()};
function sub(){const m=$('mus');m.dataset.m=subm;if(!subm)return;m.setAttribute('aria-label','Couches : '+subm);m.scrollLeft=0;
 m.innerHTML=(/Muscles|Cerveau/.test(subm)?'<button id="half">Une moitié</button>':'')+SUB[subm].filter(x=>x[1]!=='o6'||sex==='f').map(([t,l])=>`<button data-l="${l}" style="--c:${G[l][1]}">${t}</button>`).join('');
 for(const b of m.querySelectorAll('[data-l]'))b.onclick=()=>{on[b.dataset.l]=!on[b.dataset.l];look()};
 if($('half'))$('half').onclick=()=>{if(subm==='Cerveau')cutB=!cutB;else half=!half;look()}}
for(const k of ORDER){const b=el('button');b.dataset.k=k;b.innerHTML='<svg><use href="#i-'+k+'"/></svg><span></span>';b.lastChild.textContent=(!wideW()&&SHORT[k])||NAME[k]||k;b.onclick=()=>{sheet();solo(k)};$('solo').append(b);if(k==='Corps'){const u=el('button','ouv');u.innerHTML='<svg><use href="#i-ins"/></svg><span>Ouvrir</span>';u.setAttribute('aria-haspopup','dialog');u.onclick=()=>sheet('ouvrir');$('solo').append(u)}}
// homme / femme : meme systeme, meme zone, memes couches ; seul le corps change
function gender(s){if(s===sex)return;closeIn();if(sel)pick(null);gone.clear();sex=s;$('man').setAttribute('aria-pressed',s==='h');$('woman').setAttribute('aria-pressed',s==='f');if(body())layers();else on.o6=s==='f'&&SOLO[mode].includes('o6')&&on.o5;$('mus').dataset.m='';
 const go=()=>{if(sex!==s)return;look();const v=V[view];vt=view==='Peau'?v[0]:shape(v[0]);labels();fly(vt,v[1],v[2],v[5])};if(s==='f'&&!form)shapeUp().then(go,e=>{console.error(e);hint('Impossible de charger le corps de la femme. Vérifie ta connexion.')});go()}
$('dr').oninput=()=>setDepth(+$('dr').value);
$('man').onclick=()=>{sheet();gender('h')};$('woman').onclick=()=>{sheet();gender('f')};
// appli Android : bouton retour et mises à jour silencieuses
let asked=0,upBtn=null,pending='',touched=0,checked=0;
// Mise a jour sans clic : installee des que l'atlas passe en arriere-plan, ou apres 20 s sans toucher l'ecran
// (jamais pendant la lecture d'une fiche). On revient ensuite au meme corps, au meme systeme et a la meme zone.
function install(){if(!pending||store('atlas-maj')===pending&&!asked)return;store('atlas-maj',pending);store('atlas-etat',JSON.stringify({sex,mode,depth,view:/Cerveau|Peau|génital/.test(view)?before:view}));pending='';AndroidUpdate.restart()}
const look4=()=>{if(self.AndroidUpdate&&!pending&&Date.now()-checked>6e5){checked=Date.now();AndroidUpdate.check()}};
for(const e of['pointerdown','pointermove','wheel','keydown'])addEventListener(e,()=>touched=Date.now(),{capture:true,passive:true});
document.addEventListener('visibilitychange',()=>document.hidden?install():look4());addEventListener('online',look4);
setInterval(()=>{if(pending&&!sel&&!shown&&Date.now()-touched>2e4)install()},3000);
function resume(){const e=store('atlas-etat');if(!e)return;store('atlas-etat','');try{const o=JSON.parse(e);if(o.mode==='Tout')o.mode='Corps';if(o.depth>0&&o.depth<=6)depth=o.depth;if(ORDER.includes(o.mode)&&V[o.view]){if(o.sex==='f')gender('f');setView(o.view);solo(o.mode);toast('Atlas mis à jour','OK',null,4000)}}catch(x){console.error(x)}}
self.Atlas={back:()=>backKey(),onUpdate(m){const say=t=>{if(upBtn)upBtn.textContent=t};
 if(m.t==='avail'){if(m.needApk)toast('Une nouvelle version de l’appli est prête','Installer',()=>AndroidUpdate.openApk());else{say('Téléchargement…');AndroidUpdate.apply()}}
 if(m.t==='progress')say('Téléchargement '+m.done+' / '+m.total);
 if(m.t==='ready'){say('Installation…');pending=m.v;if(document.hidden||asked)install()}
 if(m.t==='none')say('L’appli est à jour');if(m.t==='error'){say('Réessayer');if(asked)toast(m.msg,'OK',null,5000)}if(m.t!=='progress')asked=0}};
if(!store('atlas-guide')){$('guide').hidden=false}else $('load').className='lite';
function size(){r.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();K.value=2*Math.tan(cam.fov*Math.PI/360)/innerHeight*.62;dirty=true}
size();cam.position.set(0,1,5);layers();dep();setView(view);$('solo').firstChild.setAttribute('aria-pressed',true);hint();resume();dep();if(anim){ctl.target.copy(anim.b);cam.position.setFromSpherical(anim.s1).add(anim.b);anim=null}
let lw=innerWidth;addEventListener('resize',()=>{size();if(innerWidth!==lw){lw=innerWidth;if(!sel)setView(view)}});
function frame(now){if(anim){const a=anim,t=Math.min(1,(now-a.t0)/800),e=t<0?0:1-Math.pow(1-t,3),L=(x,y)=>x+(y-x)*e;ctl.target.lerpVectors(a.a,a.b,e);
  cam.position.setFromSphericalCoords(Math.exp(L(Math.log(a.s0.radius),Math.log(a.s1.radius))),L(a.s0.phi,a.s1.phi),a.s0.theta+a.dt*e).add(ctl.target);cam.lookAt(ctl.target);dirty=true;if(t>=1)anim=null}
 else ctl.update();
 if(mv&&!anim&&!dn&&parts.length&&!(body()&&depth<.5&&!sel&&!inn)&&now-last>50){const[x,y]=mv;mv=null;last=now;hover(hit(x,y),x,y)}
 if(dirty){dirty=false;r.render(sc,cam);place()}if(!self.STOP)requestAnimationFrame(frame)}
requestAnimationFrame(frame);
}
