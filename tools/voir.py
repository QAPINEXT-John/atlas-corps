#!/usr/bin/env python3
"""« Voir en 3D » des causes de « J'ai mal » -> www/causes3d.json.
zone:cause | éléments montrés | autour | endroit | type | rayon mm | cadre cm | angle | ce qui se passe | comparaison
endroit : *  le point touché ; A@1.20  A à cette hauteur ; A&B  là où A et B se touchent ; A^f/b/u/d/l  bout avant, arrière, haut, bas, côté ; A  son milieu ; :x,y,z en plus, décalage en mm
élément ?m ?s ?n : muscle, os ou nerf trouvé sous le point touché, sinon celui après « / »
type : f enflammé, c cassé, p pincé, b bleu, s saigne, k bouché, u usé, t tendu ; angle : 0 devant, 90 côté, 180 derrière, -60 dedans"""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import load, dec, W
from scipy.spatial import cKDTree as KD
T = '''
main:Panaris|Phalanges de la main|Artères des doigts|*|f|7|13|0|Une bactérie est entrée par une petite plaie. Le pus s’accumule contre l’ongle et appuie sur les nerfs du doigt : c’est pour ça que ça bat.|
main:Entorse ou fracture du doigt|Articulations des doigts,Phalanges de la main|Métacarpiens|*|c|8|14|0|Le choc plie le doigt trop loin. Le ligament qui tient l’articulation s’étire, et l’os peut se fendre à côté.|
main:Tendinite du pouce|Muscles profonds du pouce et de l’index|Radius,Os scaphoïde,Trapèze et trapézoïde,Métacarpiens,Phalanges de la main|Radius&Os scaphoïde:9,6,0|f|11|18|60|Deux tendons du pouce passent dans une gaine étroite, au bord du poignet. La gaine gonfle et le tendon frotte à chaque geste.|tendon
main:Arthrose de la base du pouce|Trapèze et trapézoïde,Métacarpiens|Os scaphoïde,Phalanges de la main,Radius|Trapèze et trapézoïde^l|u|9|15|30|Le cartilage entre le trapèze et le premier os du pouce est usé. Les os frottent dès que tu pinces.|genou
main:Entorse ou fracture du poignet|Os scaphoïde,Radius|Ulna (cubitus),Os lunatum,Capitatum et hamatum,Trapèze et trapézoïde,Triquetrum et pisiforme,Métacarpiens|Os scaphoïde;Radius^d|c|8|15|10|En tombant, la main s’écrase contre le radius. Le scaphoïde, petit os coincé entre les deux, casse souvent en son milieu.|os
main:Canal carpien|Nerf médian,Nerfs digitaux palmaires communs (médian),Nerfs digitaux palmaires propres (médian)|Radius,Ulna (cubitus),Os scaphoïde,Os lunatum,Triquetrum et pisiforme,Trapèze et trapézoïde,Capitatum et hamatum,Métacarpiens,Phalanges de la main|Nerf médian&Capitatum et hamatum|p|9|22|0|Le nerf médian passe dans un tunnel étroit au poignet, avec neuf tendons. Quand ça gonfle, il est écrasé, et les doigts qu’il commande fourmillent.|
main:Nerf ulnaire pincé|Nerf ulnaire,Rameau superficiel du nerf ulnaire,Nerfs digitaux palmaires propres (ulnaire)|Radius,Ulna (cubitus),Humérus,Métacarpiens,Phalanges de la main,Capitatum et hamatum,Triquetrum et pisiforme|Rameau superficiel du nerf ulnaire^u|p|9|24|0|Le nerf ulnaire longe le petit os au bord du poignet. Serré là, ou plus haut derrière le coude, il engourdit le petit doigt.|
main:Doigt à ressaut|Muscle fléchisseur profond des doigts|Métacarpiens,Phalanges de la main|Muscle fléchisseur profond des doigts@.775|f|9|18|0|Le tendon qui plie le doigt coulisse dans des anneaux. S’il a une bosse, il reste coincé contre l’anneau, puis passe d’un coup.|tendon
main:Arthrose des doigts|Articulations des doigts,Phalanges de la main|Métacarpiens|*|u|8|14|0|Le cartilage des petites articulations s’use. L’os pousse sur les bords et forme des bosses dures.|genou
main:Doigts blancs au froid (Raynaud)|Artères des doigts,Arcades et artères de la main|Phalanges de la main,Métacarpiens|*|k|14|19|0|Au froid, les petites artères du doigt se ferment trop fort. Le sang ne passe plus, le doigt blanchit, puis tout revient.|
main:Tendon trop sollicité|?m/Muscle fléchisseur superficiel des doigts|Radius,Ulna (cubitus),Métacarpiens,Phalanges de la main|*|f|12|20|0|Le même geste répété mille fois irrite le tendon. Il gonfle un peu et tire sur son attache.|tendon
tete:Poussière ou œil griffé|Globe oculaire|Os frontal,Maxillaires,Os zygomatiques,Os nasaux|Globe oculaire^f|f|5|11|10|La cornée, la vitre de l’œil, est pleine de nerfs. Une simple griffure y fait très mal.|
tete:Orgelet|Muscle orbiculaire de l’œil,Globe oculaire|Os frontal,Maxillaires,Os zygomatiques|Globe oculaire^f:3,-7,2|f|4|11|10|Une petite glande au bord de la paupière est bouchée et infectée.|
tete:Conjonctivite|Globe oculaire|Os frontal,Maxillaires,Os zygomatiques,Os nasaux|Globe oculaire^f:4,0,-3|f|10|11|10|La fine peau qui couvre le blanc de l’œil est irritée. Ses vaisseaux gonflent et l’œil devient rouge.|
tete:Crise de glaucome|Globe oculaire,Nerf optique (II)|Os frontal,Maxillaires,Os zygomatiques|Globe oculaire^f|f|13|13|35|Le liquide de l’œil ne s’écoule plus. La pression monte d’un coup et écrase le nerf optique, à l’arrière.|oeil
tete:Otite du conduit|Os temporaux|Mandibule,Os pariétaux,Os occipital|*|f|9|15|90|La peau du tunnel qui mène au tympan est enflammée. Tirer sur l’oreille tire dessus.|
tete:Otite derrière le tympan|Osselets de l’oreille,Os temporaux|Mandibule,Os pariétaux,Os occipital|Osselets de l’oreille|f|10|14|90|Du liquide s’accumule derrière le tympan, autour des osselets, et le pousse vers l’extérieur.|
tete:Bouchon de cire|Os temporaux|Mandibule,Osselets de l’oreille,Os occipital|*|k|6|14|90|La cire bouche le tunnel de l’oreille. Le son passe moins bien jusqu’au tympan.|
tete:Articulation de la mâchoire|Articulation de la mâchoire,Mandibule|Os temporaux,Muscle masséter,Muscle temporal|Articulation de la mâchoire|f|9|16|80|Juste devant l’oreille, un petit disque glisse entre la mâchoire et le crâne. S’il se déplace, ça claque et ça fait mal.|
tete:Dent|Dents,Nerf alvéolaire inférieur|Mandibule,Maxillaires|*|f|6|12|25|Les bactéries ont creusé la dent jusqu’à la pulpe. Le nerf est enfermé dans du dur : quand ça gonfle, il est écrasé.|dent
tete:Sinusite|Maxillaires,Os frontal|Os nasaux,Os zygomatiques,Muqueuse du nez|*|f|15|18|10|Les sinus sont des creux dans les os du visage. Leur sortie est bouchée : le liquide reste et la pression monte.|
tete:Choc sur le nez|Os nasaux,Cartilages du nez|Maxillaires,Os frontal|Os nasaux|c|10|11|25|Le haut du nez est en os et le bas en cartilage. Le choc fend surtout les deux petits os du haut.|
tete:Mal de tête de tension|Muscle occipito-frontal,Muscle temporal|Os frontal,Os pariétaux,Os temporaux,Os occipital,Mandibule|*|t|45|24|25|Les muscles autour du crâne et de la nuque sont souvent plus raides et sensibles. Leur rôle exact n’est pas encore bien compris.|
tete:Migraine|Artère méningée moyenne,Nerf trijumeau (V),Nerf ophtalmique (V1)|Os temporaux,Os pariétaux,Os occipital,Mandibule|Artère méningée moyenne|f|32|22|70|Le nerf trijumeau et ses branches, dans l’enveloppe du cerveau, deviennent trop sensibles. Le cerveau lui-même ne fait pas mal.|
tete:Muscles du cou tendus|Muscles sous-occipitaux,Nerf grand occipital|Os occipital,Atlas (C1),Axis (C2),Vertèbres cervicales (C3 à C7)|Muscles sous-occipitaux|t|22|19|155|De petits muscles relient la nuque au crâne. Serrés trop longtemps, ils tirent dessus et irritent le nerf qui monte.|
tete:Nerf du visage|Nerf trijumeau (V),Nerf maxillaire (V2),Nerf mandibulaire (V3), tronc postérieur,Nerf ophtalmique (V1),Nerf alvéolaire inférieur|Mandibule,Maxillaires,Os temporaux,Artères cérébelleuses|Nerf trijumeau (V)|p|7|17|65|Souvent, une petite artère bat contre la racine du nerf. Il envoie alors de fausses décharges dans la joue ou la mâchoire.|
tete:Bosse ou bleu|?s/Os frontal|Muscle occipito-frontal|*|b|18|22|0|De petits vaisseaux cassent entre la peau et l’os. Le sang n’a pas de place, alors il pousse vers l’extérieur.|
tete:Commotion ou saignement dans le crâne|Artère méningée moyenne,Gyrus frontal moyen,Gyrus temporal moyen,Gyrus postcentral (cortex du toucher)|Os pariétaux,Os temporaux,Os frontal,Os occipital|Gyrus postcentral (cortex du toucher)^l|s|26|22|70|Le cerveau a été secoué contre le crâne. Si un vaisseau saigne entre les deux, le sang prend la place du cerveau.|
tete:Mâchoire déboîtée ou cassée|Mandibule|Os temporaux,Maxillaires,Dents|*|c|10|17|50|La mâchoire est un seul os en fer à cheval. Elle casse souvent à deux endroits, ou sort de son creux devant l’oreille.|
tete:Coup sur l’œil|Globe oculaire,Os zygomatiques,Maxillaires|Os frontal,Os nasaux|Globe oculaire^d:0,-3,6|b|13|13|15|Le plancher sous l’œil est mince comme du papier. Il peut céder et coincer un muscle : c’est là qu’on voit double.|
pied:Ongle incarné|Phalanges du pied|Artères des orteils|*|f|7|13|20|Le bord de l’ongle s’enfonce dans la chair, qui s’enflamme autour.|
pied:Goutte|Articulations des orteils,Phalanges du pied|Métatarsiens,Sésamoïdes du pied|*|f|11|15|10|De fins cristaux pointus se forment dans l’articulation. Le corps les attaque, et ça gonfle en quelques heures.|
pied:Oignon (hallux valgus)|Métatarsiens,Phalanges du pied|Sésamoïdes du pied,Naviculaire, cuboïde et cunéiformes|*|u|10|17|5|Le premier os du pied part vers l’intérieur et le gros orteil vers les autres. La bosse, c’est la tête de l’os.|
pied:Orteil cogné ou cassé|Phalanges du pied|Métatarsiens|*|c|7|13|10|Un choc dans l’axe, comme un coin de meuble, ou un objet qui tombe dessus : le petit os se fend.|os
pied:Entorse de la cheville|Ligaments externes de la cheville|Tibias,Fibulas (péronés),Talus,Calcanéus,Naviculaire, cuboïde et cunéiformes|Ligaments externes de la cheville|f|13|18|80|Le pied se tord vers l’intérieur. Les ligaments du côté extérieur s’étirent trop, et des fibres se déchirent.|
pied:Talon : aponévrose plantaire|Muscles superficiels de la plante,Calcanéus|Métatarsiens,Talus,Naviculaire, cuboïde et cunéiformes,Phalanges du pied|Muscles superficiels de la plante&Calcanéus|f|12|24|-80|Une bande solide va du talon aux orteils. Elle tire sur son attache et y fait de petites déchirures.|tendon
pied:Tendon d’Achille|Tendon d’Achille|Muscle gastrocnémien,Muscle soléaire,Calcanéus,Tibias,Fibulas (péronés),Talus|*h|f|15|28|140|Ce gros tendon porte tout ton poids à chaque pas. Trop chargé, ses fibres s’abîment et il s’épaissit.|tendon
pied:Fracture de fatigue|Métatarsiens|Phalanges du pied,Naviculaire, cuboïde et cunéiformes,Calcanéus,Talus|*|c|8|18|10|Ce n’est pas un choc. Les mêmes petites charges, répétées, fendent l’os plus vite qu’il ne se répare.|os
pied:Névrome de Morton|Nerfs digitaux plantaires communs (médial),Nerfs digitaux plantaires communs (latéral)|Métatarsiens,Phalanges du pied|Nerfs digitaux plantaires communs (latéral)|p|7|15|5|Un nerf passe entre deux os de l’avant du pied. Serré à chaque pas, il s’épaissit et brûle vers les orteils.|
pied:Nerf pincé|?n/Nerf tibial,Nerf tibial|Tibias,Talus,Calcanéus,Métatarsiens|*|p|9|22|20|Le nerf est serré à la cheville, plus haut dans la jambe, ou dès le bas du dos. Le pied reçoit de faux signaux.|
pied:Os du pied ou de la cheville cassé|?s/Talus|Tibias,Fibulas (péronés),Talus,Calcanéus,Métatarsiens|*|c|10|20|30|En se tordant, le pied peut casser l’os de son bord extérieur, le cinquième métatarsien, ou une cheville sur le côté.|os
bras:Tendons de l’épaule|Muscle supra-épineux|Scapulas (omoplates),Humérus,Clavicules|Muscle supra-épineux&Humérus|f|13|24|35|Ce tendon passe dans un couloir étroit sous l’os de l’épaule. Quand tu lèves le bras, il frotte et s’irrite.|tendon
bras:Épaule gelée|Capsule de l’épaule|Scapulas (omoplates),Humérus,Clavicules|Capsule de l’épaule|f|24|24|20|La poche qui entoure l’articulation s’enflamme, puis s’épaissit et se resserre. L’épaule n’a plus la place de bouger.|
bras:Nerf pincé dans le cou|Racines du plexus brachial,Tronc supérieur du plexus brachial,Tronc moyen du plexus brachial,Nerf radial,Nerf médian|Vertèbres cervicales (C3 à C7),Disques intervertébraux,Clavicules,Humérus,Scapulas (omoplates)|Racines du plexus brachial&Vertèbres cervicales (C3 à C7)|p|8|38|15|Le nerf du bras sort du cou entre deux vertèbres. Serré à la sortie, il fait mal tout le long du bras.|dos
bras:Coude du tennisman|Muscles extenseurs radiaux du carpe,Muscles extenseurs des doigts|Humérus,Radius,Ulna (cubitus)|Muscles extenseurs radiaux du carpe&Humérus|f|11|22|40|Les muscles qui redressent le poignet s’attachent tous au même petit point du coude. Ce point encaisse tout.|tendon
bras:Nerf ulnaire pincé au coude|Nerf ulnaire|Humérus,Ulna (cubitus),Radius|Nerf ulnaire@1.125|p|9|24|-150|Derrière le coude, le nerf passe dans une gouttière juste sous la peau. Coude plié ou appuyé, il est étiré et écrasé.|
bras:Muscle trop sollicité|?m/Muscle biceps brachial|Humérus,Radius,Ulna (cubitus)|*|t|28|28|0|De minuscules fibres du muscle se sont déchirées pendant l’effort. En se réparant, elles gonflent et font mal.|
bras:Bleu ou muscle froissé|?m/Muscle biceps brachial|Humérus,Radius,Ulna (cubitus),Scapulas (omoplates)|*|b|20|26|0|Le choc écrase le muscle contre l’os. De petits vaisseaux cassent et le sang colore la zone.|
bras:Épaule déboîtée|Humérus,Bourrelet de l’épaule (labrum)|Scapulas (omoplates),Clavicules|Humérus&Scapulas (omoplates)|f|18|26|0|La boule de l’humérus tient dans un creux très peu profond. Elle en sort, presque toujours vers l’avant.|
bras:Clavicule ou haut du bras cassé|Clavicules,Humérus|Scapulas (omoplates),Sternum,Vraies côtes (1 à 7)|*|c|12|28|0|La clavicule relie le bras au tronc et reçoit tout le choc. Elle casse le plus souvent en son milieu.|os
bras:Coude ou avant-bras cassé|Radius,Ulna (cubitus),Humérus||*|c|12|26|0|En tombant sur la main, la force remonte l’avant-bras. Le haut du radius cogne contre l’humérus et se fend.|os
cou:Torticolis ou muscle contracté|Muscle sterno-cléido-mastoïdien,Muscle élévateur de la scapula|Vertèbres cervicales (C3 à C7),Os occipital,Clavicules,Mandibule|*|t|24|26|40|Le muscle reste serré et refuse de se relâcher. Il tire la tête de son côté.|
cou:Nerf pincé dans le cou|Racines du plexus brachial,Tronc supérieur du plexus brachial,Tronc moyen du plexus brachial|Vertèbres cervicales (C3 à C7),Disques intervertébraux,Clavicules|Racines du plexus brachial&Vertèbres cervicales (C3 à C7);Racines du plexus brachial@1.445|p|8|22|30|Un disque qui dépasse ou un bec d’os rétrécit le trou par où sort le nerf.|dos
cou:Ganglion ou gorge infectée|Ganglions lymphatiques,Pharynx|Mandibule,Os hyoïde,Vertèbres cervicales (C3 à C7)|*|f|11|22|30|Le ganglion filtre les microbes venus de la gorge. Il gonfle parce qu’il travaille.|
cou:Coup du lapin|Muscle trapèze,Muscles splénius,Ligaments de la colonne|Vertèbres cervicales (C3 à C7),Atlas (C1),Axis (C2),Os occipital|*h|t|32|28|150|Le corps part avant la tête, plus vite que les muscles ne réagissent. Muscles et ligaments du cou sont étirés d’un coup.|
cou:Vertèbre du cou cassée|Vertèbres cervicales (C3 à C7),Moelle épinière|Atlas (C1),Axis (C2),Os occipital,Clavicules|*h|c|12|22|70|La moelle passe au milieu des vertèbres. Un morceau d’os qui bouge peut appuyer dessus.|os
thorax:Le cœur|Artère coronaire gauche,Artère coronaire droite|Cœur,Vraies côtes (1 à 7),Sternum|Artère coronaire gauche|k|11|22|15|Une artère du cœur est rétrécie ou bouchée. Le muscle derrière manque de sang et se met à souffrir.|coeur
thorax:Paroi des côtes|Muscles intercostaux externes,Cartilages des côtes,Articulations et membranes des côtes|Vraies côtes (1 à 7),Fausses côtes (8 à 10),Sternum|*|f|16|26|0|Les côtes bougent à chaque souffle. Un petit muscle ou un cartilage irrité tire donc sans arrêt.|
thorax:Reflux|Œsophage,Estomac|Diaphragme,Vraies côtes (1 à 7),Sternum|Œsophage^d|f|20|34|10|L’acide de l’estomac remonte dans l’œsophage, qui n’a pas de couche pour s’en protéger. Ça brûle derrière le sternum.|estomac
thorax:Zona|Nerfs intercostaux|Vertèbres thoraciques (T1 à T12),Vraies côtes (1 à 7),Fausses côtes (8 à 10)|*|f|34|34|30|Le virus de la varicelle dormait dans un nerf. Il se réveille et suit ce nerf, d’un seul côté.|
thorax:Côte fêlée ou cassée|Vraies côtes (1 à 7),Fausses côtes (8 à 10)|Cartilages des côtes,Sternum,Vertèbres thoraciques (T1 à T12)|*|c|13|26|0|La côte se fend, souvent sans bouger. Mais elle remue à chaque souffle, alors elle fait mal longtemps.|os
thorax:Poumon touché|Poumon gauche,Poumon droit|Vraies côtes (1 à 7),Fausses côtes (8 à 10),Sternum|*|s|28|36|0|Une côte cassée peut percer le poumon. L’air ou le sang s’installe à côté et l’empêche de se gonfler.|
dos:Lumbago|Muscle longissimus,Ligaments de la colonne|Vertèbres lombaires (L1 à L5),Sacrum,Os coxaux (bassin),Disques intervertébraux|*h|t|32|34|155|Un ligament, un disque ou un muscle est irrité. Tout autour, les muscles se serrent pour bloquer la zone.|dos
dos:Sciatique|Nerf sciatique,Disques intervertébraux,Noyaux des disques|Vertèbres lombaires (L1 à L5),Sacrum,Os coxaux (bassin),Fémurs,Queue de cheval|Disques intervertébraux@.985:10,0,-12;Disques intervertébraux@1.02:12,0,-12|p|10|46|155|Dans le bas du dos, un disque dépasse et appuie sur une racine du nerf sciatique. La douleur suit tout le nerf.|dos
dos:Calcul dans le rein|Uretères et bassinets|Reins,Vertèbres lombaires (L1 à L5),Os coxaux (bassin),Vessie,Fausses côtes (8 à 10)|*h|k|8|34|165|Un petit caillou est coincé dans le tuyau entre le rein et la vessie. Le tuyau se serre par vagues pour le pousser.|
dos:Infection du rein|Reins,Uretères et bassinets|Vertèbres lombaires (L1 à L5),Vessie,Os coxaux (bassin),Fausses côtes (8 à 10)|*h|f|38|34|165|Des bactéries sont remontées de la vessie jusqu’au rein. Il gonfle dans son enveloppe et fait mal dans le dos.|
dos:Muscle contracté|?m/Muscle trapèze|Vertèbres thoraciques (T1 à T12),Vraies côtes (1 à 7),Fausses côtes (8 à 10),Scapulas (omoplates)|*|t|30|36|170|Le muscle reste serré trop longtemps. Il manque de sang, devient dur et fait mal.|
dos:Zona|Nerfs intercostaux|Vertèbres thoraciques (T1 à T12),Vraies côtes (1 à 7),Fausses côtes (8 à 10)|*|f|34|36|150|Le virus de la varicelle dormait près de la moelle. Il se réveille et suit un nerf, d’un seul côté.|
dos:Bleu ou muscle froissé|?m/Muscle grand dorsal|Vertèbres thoraciques (T1 à T12),Vertèbres lombaires (L1 à L5),Fausses côtes (8 à 10)|*|b|24|32|170|Le choc écrase le muscle contre l’os. De petits vaisseaux cassent et le sang colore la zone.|
dos:Vertèbre tassée ou cassée|Vertèbres lombaires (L1 à L5),Vertèbres thoraciques (T1 à T12)|Sacrum,Disques intervertébraux,Fausses côtes (8 à 10)|*h|c|17|28|110|La vertèbre est une petite caisse d’os. Fragile ou trop chargée, elle s’écrase sur l’avant.|os
dos:Rein touché|Reins,Artères rénales|Fausses côtes (8 à 10),Côtes flottantes (11 et 12),Vertèbres lombaires (L1 à L5),Uretères et bassinets|*h|s|22|32|165|Le rein est juste sous les dernières côtes. Un coup peut le fendre, et le sang part dans les urines.|
ventre:Estomac ou reflux|Estomac,Œsophage|Fausses côtes (8 à 10),Foie,Duodénum|*|f|20|30|0|L’estomac fabrique un acide très fort. Si sa couche de protection s’amincit, l’acide irrite sa propre paroi.|estomac
ventre:Vésicule biliaire|Vésicule biliaire et voie biliaire|Foie,Duodénum,Pancréas,Fausses côtes (8 à 10)|Vésicule biliaire et voie biliaire|k|12|24|0|La vésicule se vide après un repas gras. Un caillou bloque la sortie, et elle se serre pour rien.|
ventre:Appendicite|Appendice|Côlon,Intestin grêle,Os coxaux (bassin)|Appendice|f|15|24|0|Le plus souvent, ce petit cul-de-sac est bouché. Les bactéries s’y multiplient, il gonfle et peut finir par percer.|
ventre:Diverticulite|Côlon|Intestin grêle,Os coxaux (bassin)|*|f|15|30|0|Avec l’âge, de petites poches se forment dans la paroi du côlon. L’une d’elles s’infecte.|
ventre:Intestin irrité, gaz ou constipation|Côlon,Intestin grêle|Os coxaux (bassin),Fausses côtes (8 à 10)|*|t|60|34|0|L’intestin se serre trop fort ou au mauvais moment. Les gaz l’étirent et ses nerfs réagissent trop.|
ventre:Muscle du ventre|?m/Muscle droit de l’abdomen|Os coxaux (bassin),Fausses côtes (8 à 10),Sternum|*|t|26|36|0|Des fibres du muscle ont été trop étirées. Il se contracte dès que tu tousses ou que tu te relèves.|
ventre:Zona|Nerfs intercostaux|Vertèbres thoraciques (T1 à T12),Fausses côtes (8 à 10),Vraies côtes (1 à 7)|*|f|34|38|30|Le virus de la varicelle dormait dans un nerf. Il se réveille et suit ce nerf jusqu’au ventre, d’un seul côté.|
ventre:Bleu de la paroi|?m/Muscle droit de l’abdomen|Fausses côtes (8 à 10),Os coxaux (bassin)|*|b|24|32|0|Le muscle du ventre a pris le coup à la place des organes. De petits vaisseaux cassent dedans.|
ventre:Rate touchée|Rate|Fausses côtes (8 à 10),Côtes flottantes (11 et 12),Estomac,Reins|*|s|20|26|60|La rate est une éponge pleine de sang, tenue par une fine enveloppe. Un choc peut la déchirer.|
ventre:Foie touché|Foie|Fausses côtes (8 à 10),Vraies côtes (1 à 7),Estomac|*|s|24|32|0|Le foie est gros, lourd et rempli de sang. Un choc fort peut le fendre et il saigne vite.|
bassin:Infection urinaire|Vessie,Urètre|Os coxaux (bassin),Sacrum,Uretères et bassinets|Vessie^f|f|34|24|0|Des bactéries sont entrées par l’urètre. La paroi de la vessie est irritée et demande sans cesse à se vider.|
bassin:Hernie|Muscle oblique interne,Muscle transverse de l’abdomen|Os coxaux (bassin),Intestin grêle,Fémurs|*|p|13|28|0|La paroi du ventre a un point faible à l’aine. Un bout d’intestin pousse dedans et fait une boule.|
bassin:Règles ou ovaires|Utérus,Ovaires,Trompes utérines|Os coxaux (bassin),Sacrum,Vessie|Utérus|t|32|22|0|L’utérus est un muscle. Pendant les règles, il se serre fort pour évacuer sa muqueuse.|
bassin:Tendon de l’aine|Muscle long adducteur,Muscle court adducteur|Os coxaux (bassin),Fémurs|Muscle long adducteur&Os coxaux (bassin)|f|13|30|0|Les muscles qui serrent les cuisses s’attachent au pubis. Leur tendon tire trop fort sur l’os.|tendon
bassin:Nerf de l’aine|Nerf ilio-inguinal,Nerf génitofémoral,Rameau génital du nerf génitofémoral|Os coxaux (bassin),Vertèbres lombaires (L1 à L5),Sacrum|*|p|11|30|0|Un nerf fin traverse les muscles du bas du ventre. Une cicatrice peut le coincer.|
bassin:Bleu ou muscle froissé|?m/Muscle droit de l’abdomen|Os coxaux (bassin),Fémurs,Sacrum|*|b|22|30|0|Le choc écrase le muscle contre l’os du bassin. De petits vaisseaux cassent.|
bassin:Bassin cassé|Os coxaux (bassin),Sacrum|Fémurs,Vertèbres lombaires (L1 à L5)|*|c|18|34|0|Le bassin est un anneau. Quand il casse à un endroit, il cède souvent aussi à un autre.|os
hanche:Arthrose de la hanche|Fémurs,Bourrelet et ligament rond de la hanche|Os coxaux (bassin),Sacrum|Fémurs&Os coxaux (bassin)|u|17|30|15|La boule du fémur roule dans le bassin sur un cartilage lisse. Usé, il laisse les os frotter à chaque pas.|genou
hanche:Tendons du fessier|Muscle moyen fessier,Muscle petit fessier|Os coxaux (bassin),Fémurs|Muscle moyen fessier&Fémurs|f|15|30|80|Ces tendons s’accrochent à la bosse sur le côté de la hanche. Ils frottent dessus et s’irritent.|tendon
hanche:Sciatique|Nerf sciatique,Muscle piriforme|Os coxaux (bassin),Sacrum,Fémurs,Vertèbres lombaires (L1 à L5)|Nerf sciatique&Muscle piriforme|p|11|44|160|Le nerf sciatique est serré, le plus souvent dans le bas du dos, parfois sous un muscle de la fesse.|dos
hanche:Nerf de la cuisse comprimé|Nerf cutané latéral de la cuisse|Os coxaux (bassin),Fémurs|Nerf cutané latéral de la cuisse&Os coxaux (bassin)|p|10|38|25|Ce nerf passe sous le pli de l’aine, contre l’os. Une ceinture serrée l’écrase, et la cuisse s’endort.|
hanche:Claquage|?m/Muscle droit fémoral|Os coxaux (bassin),Fémurs|*|s|20|40|0|Des fibres du muscle se déchirent d’un coup pendant l’effort. Le sang descend ensuite et fait un bleu plus bas.|
hanche:Muscle écrasé (béquille)|?m/Muscle vaste latéral|Fémurs,Os coxaux (bassin)|*|b|26|40|0|Le muscle est pris entre le coup et le fémur. Le sang reste enfermé dedans, d’où le bloc dur.|
hanche:Col du fémur cassé|Fémurs|Os coxaux (bassin),Sacrum|Fémurs@.862|c|24|30|10|Le col est la partie fine entre la boule et le reste de l’os. Il porte tout le poids et casse là.|os
genou:Rotule irritée|Rotules|Fémurs,Tibias|*|f|17|20|15|La rotule glisse dans une rainure du fémur. Si elle appuie mal, le cartilage dessous s’irrite.|genou
genou:Tendon de la rotule|Muscle droit fémoral,Rotules|Tibias,Fémurs|Rotules^d|f|10|20|20|Ce tendon relie la rotule au tibia. Il freine chaque saut, et ses fibres s’abîment près de la rotule.|tendon
genou:Ménisque|Ménisque médial,Ménisque latéral|Fémurs,Tibias,Fibulas (péronés)|*|s|10|15|15|Deux coussins en forme de C amortissent le genou. En tournant pied fixé, l’un se pince et se déchire.|
genou:Arthrose|Fémurs,Tibias|Rotules,Ménisque médial,Ménisque latéral|Ménisque médial^f;Ménisque latéral^f|u|22|20|15|Le cartilage entre le fémur et le tibia s’amincit. Les os se rapprochent et leurs bords s’épaississent.|genou
genou:Kyste derrière le genou|Capsule du genou|Fémurs,Tibias,Fibulas (péronés),Muscle semi-membraneux|Capsule du genou^b|f|15|22|160|Le genou irrité fabrique trop de liquide. Il s’échappe vers l’arrière et forme une poche.|
genou:Nerf irrité|?n/Nerf fibulaire commun,Nerf saphène|Fémurs,Tibias,Fibulas (péronés)|*|p|9|24|15|Les nerfs passent tout près de la peau autour du genou. Appuyés longtemps, ils s’endorment.|
genou:Ligament étiré ou déchiré|Ligament collatéral médial du genou,Ligament croisé antérieur,Ligament collatéral latéral du genou|Fémurs,Tibias,Fibulas (péronés)|*|s|11|17|10|Quatre ligaments tiennent le genou. Une torsion en étire un au-delà de sa limite, parfois jusqu’à la rupture.|
genou:Rotule ou os cassé|Rotules|Fémurs,Tibias,Fibulas (péronés)|*|c|15|18|10|La rotule est en première ligne quand on tombe à genoux. Elle se fend, et le muscle de la cuisse écarte les morceaux.|os
jambe:Phlébite|Veines profondes de la jambe,Veine poplitée|Tibias,Fibulas (péronés),Muscle gastrocnémien|*h|k|14|36|165|Le sang stagne dans une veine profonde et forme un caillot. S’il se détache, il peut partir jusqu’aux poumons.|
jambe:Crampe ou claquage du mollet|Muscle gastrocnémien,Muscle soléaire|Tibias,Fibulas (péronés),Calcanéus|*|t|28|36|165|Une crampe, c’est le muscle qui se serre sans s’arrêter. Un claquage, ce sont des fibres qui se déchirent.|
jambe:Périostite|Tibias|Muscle tibial postérieur,Muscle soléaire,Fibulas (péronés)|*|f|30|36|-25|L’enveloppe du tibia s’enflamme là où les muscles tirent dessus, à chaque foulée.|
jambe:Fracture de fatigue du tibia|Tibias|Fibulas (péronés)|*|c|12|32|0|Trop de foulées, pas assez de repos. L’os se fissure plus vite qu’il ne se répare.|os
jambe:Sciatique|Nerf sciatique,Nerf tibial,Nerf fibulaire commun|Fémurs,Tibias,Fibulas (péronés),Sacrum,Os coxaux (bassin),Vertèbres lombaires (L1 à L5)|Nerf sciatique^u|p|14|100|155|Le problème est en haut, dans le dos ou la fesse. Mais le nerf descend jusqu’au pied, et la jambe fait mal.|dos
jambe:Muscle fatigué|?m/Muscle gastrocnémien|Tibias,Fibulas (péronés)|*|t|32|36|0|De minuscules fibres se sont abîmées pendant l’effort. Elles gonflent en se réparant : c’est la courbature.|
jambe:Bleu ou muscle froissé|?m/Muscle tibial antérieur|Tibias,Fibulas (péronés)|*|b|20|32|0|Le choc écrase la chair contre l’os. De petits vaisseaux cassent et le sang colore la zone.|
jambe:Tibia ou péroné cassé|Tibias,Fibulas (péronés)||*|c|15|36|0|Le tibia porte presque tout le poids. S’il casse, la fibula à côté casse souvent aussi.|os
jambe:Muscle trop serré (syndrome des loges)|Muscle tibial antérieur,Muscle long extenseur des orteils|Tibias,Fibulas (péronés),Artère tibiale antérieure|Muscle tibial antérieur|f|50|38|20|Les muscles de la jambe sont rangés dans des sacs qui ne s’étirent pas. S’ils gonflent, le sang ne passe plus.|
'''
# sources : pages sur le même sujet, idée générale comparée à des extraits. Une cause absente de SV n'a pas encore de source, et l'appli le dit
SRC = '''scaph|Scaphoïde et chute sur la main|https://www.aafp.org/afp/2004/0901/p879
chute|Chute sur la main : poignet et coude|https://pressbooks.pub/frontlinehand/chapter/scaphoid-fractures
cubi|Nerf ulnaire au coude et au poignet|https://pmc.ncbi.nlm.nih.gov/articles/PMC10973834
main2|Affections courantes de la main|https://pubmed.ncbi.nlm.nih.gov/35762992/
paro|Infection autour de l’ongle|https://www.aafp.org/afp/2001/0315/p1113
inca|Ongle incarné|https://www.aafp.org/afp/2017/0701/p44
oeil|Coup sur l’œil, plancher de l’orbite|https://en.wikipedia.org/wiki/Eye_injury
corn|Œil griffé|https://www.statpearls.com/point-of-care/19989
otex|Otite du conduit|https://www.aafp.org/pubs/afp/issues/2001/0301/p941.html
otmo|Liquide derrière le tympan|https://www.msdmanuals.com/home/ear-nose-and-throat-disorders/symptoms-of-ear-disorders/earache
hema|Saignement entre crâne et cerveau|https://www.ncbi.nlm.nih.gov/books/NBK518982/
migr|Nerf trijumeau et migraine|https://pmc.ncbi.nlm.nih.gov/articles/7164539
tens|Muscles et mal de tête de tension|https://link.springer.com/article/10.1186/s10194-018-0913-8
chev|Entorse de la cheville|https://www.ncbi.nlm.nih.gov/books/NBK459212/
ortl|Fractures du pied et des orteils|https://aafp.org/pubs/afp/issues/2024/0200/common-foot-fractures.html
pied|Douleurs du pied|https://www.hss.edu/condition-list_heel-pain-heel-conditions.asp
fati|Fractures de fatigue|https://pubmed.ncbi.nlm.nih.gov/29939612/
hall|Oignon, talon et Morton|https://pmc.ncbi.nlm.nih.gov/articles/PMC1183444
gout|Cristaux de la goutte|https://pmc.ncbi.nlm.nih.gov/articles/PMC3117776
epau|Fractures de la clavicule|https://www.aafp.org/pubs/afp/issues/2004/1115/p1947.html
luxa|Épaule déboîtée|https://www.ncbi.nlm.nih.gov/books/NBK459125/
cote|Côtes cassées|https://www.betterhealth.vic.gov.au/health/conditionsandtreatments/rib-injuries
poum|Poumon et choc|https://www.merckmanuals.com/professional/injuries-poisoning/thoracic-trauma/overview-of-thoracic-trauma
zona|Virus du zona|https://www.ncbi.nlm.nih.gov/books/NBK441824/
lapi|Coup du lapin|https://www.bcmj.org/articles/biomechanics-whiplash-injury
coli|Calcul et uretère bouché|https://statpearls.com/point-of-care/17168
pyel|Infection du rein|https://www.aafp.org/afp/2005/0301/p933
appe|Appendicite|https://www.ncbi.nlm.nih.gov/books/NBK493193/
vesi|Calculs de la vésicule|https://www.ncbi.nlm.nih.gov/books/NBK459370/
rate|Rate touchée|https://www.ncbi.nlm.nih.gov/books/NBK525951/
abdo|Chocs au ventre|https://www.msdmanuals.com/professional/injuries-poisoning/abdominal-trauma/overview-of-abdominal-trauma
hern|Hernie de l’aine|https://ncbi.nlm.nih.gov/books/NBK537241
mera|Nerf de la cuisse comprimé|https://www.mayoclinic.org/diseases-conditions/meralgia-paresthetica/symptoms-causes/syc-20355635
loge|Syndrome des loges|https://www.orthoinfo.org/diseases--conditions/compartment-syndrome
phle|Caillot dans une veine|https://www.ncbi.nlm.nih.gov/books/NBK470215/
meni|Ménisque|https://pressbooks.pub/frontlinesportsmed/chapter/meniscus-tears/
liga|Ligaments du genou|https://www.msdmanuals.com/professional/injuries-poisoning/sprains-and-other-soft-tissue-injuries/knee-sprains-and-meniscal-injuries
musc|Muscle étiré, courbature, bleu|https://pmc.ncbi.nlm.nih.gov/articles/PMC3940509
bleu|Bleu dans le muscle|https://radiopaedia.org/articles/muscle-contusion
cram|Crampe et bleu|https://physio-pedia.com/Muscle_Injuries
hanc|Douleurs de la hanche et de l’aine|https://www.aafp.org/pubs/afp/issues/2021/0115/p81.html
dos|Disque et sciatique|https://www.ncbi.nlm.nih.gov/books/NBK448134/
cerv|Nerf pincé dans le cou|https://statpearls.com/point-of-care/19244
os|Os fragiles et chutes|https://pmc.ncbi.nlm.nih.gov/articles/PMC3570963
tend|Tendon trop chargé|https://pmc.ncbi.nlm.nih.gov/articles/PMC7886058
tenn|Coude du tennisman|https://ncbi.nlm.nih.gov/books/NBK431092
arth|Arthrose|https://msdmanuals.com/professional/musculoskeletal-and-connective-tissue-disorders/joint-disorders/osteoarthritis-oa
atm|Articulation de la mâchoire|https://www.aafp.org/afp/2015/0315/p378.html
glau|Crise de glaucome|https://www.ncbi.nlm.nih.gov/books/NBK430857/
trij|Nerf du visage|https://www.ncbi.nlm.nih.gov/books/NBK554486/
cari|Carie et nerf de la dent|https://nidcr.nih.gov/health-info/tooth-decay
coro|Artère du cœur bouchée|https://my.clevelandclinic.org/health/diseases/21542-atherosclerosis-hardening-of-the-arteries
ulce|Estomac et acide|https://www.ncbi.nlm.nih.gov/books/NBK537128/
rayn|Doigts blancs au froid|https://www.niams.nih.gov/health-topics/raynauds-phenomenon
carp|Canal carpien|https://www.niams.nih.gov/health-topics/carpal-tunnel-syndrome/basics/diagnosis-treatment-and-steps-to-take
urin|Infections urinaires|https://www.aafp.org/fpe/2024/543-renal-urinary-conditions/urinary-tract-infections
kyst|Kyste du genou|https://www.aafp.org/afp/2003/0901/p917
geno|Rotule irritée|https://www.aafp.org/afp/2026/0700/knee-pain-adults-adolescents
peri|Périostite|https://statpearls.com/point-of-care/42693
regl|Règles douloureuses|https://pmc.ncbi.nlm.nih.gov/articles/PMC3312222
intr|Intestin irrité|https://pmc.ncbi.nlm.nih.gov/articles/3921083/
orge|Orgelet|https://www.ncbi.nlm.nih.gov/books/NBK459349/
conj|Conjonctivite|https://www.ncbi.nlm.nih.gov/books/NBK470271/
cire|Bouchon de cire|https://www.aafp.org/pubs/afp/issues/2017/0815/p263.html
sinu|Sinusite|https://www.ncbi.nlm.nih.gov/books/NBK470383/
nezc|Nez cassé|https://www.ncbi.nlm.nih.gov/books/NBK538299/
mach|Mâchoire cassée|https://ncbi.nlm.nih.gov/books/NBK507705
mac2|Mâchoire : une ou deux cassures|https://pmc.ncbi.nlm.nih.gov/articles/PMC8128603
pine|Nerfs pincés du pied et de la cheville|https://pubmed.ncbi.nlm.nih.gov/26409596/
pin2|Pied et nerf du bas du dos|https://www.ncbi.nlm.nih.gov/books/NBK554393/
gele|Épaule gelée|https://ncbi.nlm.nih.gov/books/NBK532955
gang|Ganglions du cou|https://my.clevelandclinic.org/health/symptoms/25248-cervical-lymphadenopathy
vcou|Vertèbres du cou cassées|https://ncbi.nlm.nih.gov/books/NBK448129
refl|Reflux|https://www.msdmanuals.com/en-gb/home/digestive-disorders/esophageal-and-swallowing-disorders/gastroesophageal-reflux-disease-gerd
aine|Nerf de l’aine|https://statpearls.com/sp/al/13/23366/
bass|Bassin cassé|https://orthoinfo.aaos.org/en/diseases--conditions/pelvic-fractures
ngen|Nerfs autour du genou|https://now.aapmr.org/knee-neuropathies/
rotc|Rotule cassée|https://orthoinfo.aaos.org/en/diseases--conditions/patellar-kneecap-fractures
tibc|Tibia et fibula cassés|https://patient.info/doctor/orthopaedics/tibial-and-fibular-fractures-including-horse-riders-knee
lomb|Mal de dos simple|https://www.ncbi.nlm.nih.gov/books/NBK538173/
spas|Entorses, crampes et muscles serrés|https://www.ebsco.com/research-starters/consumer-health/muscle-sprains-spasms-and-disorders
nuqu|Nuque et mal de tête|https://pmc.ncbi.nlm.nih.gov/articles/PMC6443880
dive|Poches du côlon et âge|https://gpnotebook.com/pages/gastroenterology/diverticular-disease/epidemiology-of-diverticular-disease'''
# « Comment ça guérit » : seulement là où le modèle (os long, ligament) ressemble au vrai cas
def GU(k, t):
    if 'Entorse de la' in k or 'fracture du doigt' in k or 'Ligament étiré' in k: return 'g-entorse'
    if t == 'c' and not any(x in k for x in ('nez', 'Mâchoire', 'Vertèbre', 'Col du', 'Bassin', 'Achille', 'Rotule')): return 'g-os'
SV = '''main:Entorse ou fracture du doigt=spas;Panaris=paro;Entorse ou fracture du poignet=scaph,chute;Canal carpien=carp;Nerf ulnaire pincé=cubi;Doigt à ressaut=main2;Arthrose de la base du pouce=arth,main2;Arthrose des doigts=arth;Doigts blancs au froid (Raynaud)=rayn;Tendinite du pouce=main2;Tendon trop sollicité=tend
tete:Orgelet=orge;Conjonctivite=conj;Bouchon de cire=cire;Sinusite=sinu;Choc sur le nez=nezc;Mâchoire déboîtée ou cassée=mach,mac2;Muscles du cou tendus=nuqu;Poussière ou œil griffé=corn;Crise de glaucome=glau;Otite du conduit=otex;Otite derrière le tympan=otmo;Articulation de la mâchoire=atm;Dent=cari;Mal de tête de tension=tens;Migraine=migr;Nerf du visage=trij;Commotion ou saignement dans le crâne=hema;Coup sur l’œil=oeil;Bosse ou bleu=cram
pied:Nerf pincé=pine,pin2;Ongle incarné=inca;Goutte=gout;Oignon (hallux valgus)=hall;Orteil cogné ou cassé=ortl;Entorse de la cheville=chev;Talon : aponévrose plantaire=hall,pied;Tendon d’Achille=tend;Fracture de fatigue=fati;Névrome de Morton=hall;Os du pied ou de la cheville cassé=pied,ortl
bras:Épaule gelée=gele;Tendons de l’épaule=tend;Nerf pincé dans le cou=cerv;Coude du tennisman=tenn;Nerf ulnaire pincé au coude=cubi;Muscle trop sollicité=musc;Bleu ou muscle froissé=bleu,musc;Épaule déboîtée=luxa;Clavicule ou haut du bras cassé=epau;Coude ou avant-bras cassé=chute
cou:Ganglion ou gorge infectée=gang;Vertèbre du cou cassée=vcou;Torticolis ou muscle contracté=spas;Nerf pincé dans le cou=cerv;Coup du lapin=lapi
thorax:Reflux=refl;Paroi des côtes=cote;Le cœur=coro;Zona=zona;Côte fêlée ou cassée=cote;Poumon touché=poum
dos:Lumbago=lomb;Muscle contracté=spas;Sciatique=dos;Calcul dans le rein=coli;Infection du rein=pyel;Zona=zona;Bleu ou muscle froissé=bleu,musc;Vertèbre tassée ou cassée=os;Rein touché=abdo
ventre:Diverticulite=dive;Estomac ou reflux=ulce;Vésicule biliaire=vesi;Appendicite=appe;Intestin irrité, gaz ou constipation=intr;Muscle du ventre=musc;Zona=zona;Bleu de la paroi=bleu;Rate touchée=rate;Foie touché=abdo
bassin:Nerf de l’aine=aine;Bassin cassé=bass;Infection urinaire=urin;Hernie=hern;Règles ou ovaires=regl;Tendon de l’aine=hanc;Bleu ou muscle froissé=bleu
hanche:Arthrose de la hanche=arth,hanc;Tendons du fessier=hanc;Sciatique=dos,hanc;Nerf de la cuisse comprimé=mera;Claquage=musc;Muscle écrasé (béquille)=bleu,cram;Col du fémur cassé=os
genou:Nerf irrité=ngen;Rotule ou os cassé=rotc;Rotule irritée=geno;Tendon de la rotule=tend;Ménisque=meni;Arthrose=arth;Kyste derrière le genou=kyst;Ligament étiré ou déchiré=liga
jambe:Tibia ou péroné cassé=tibc;Phlébite=phle;Crampe ou claquage du mollet=cram,musc;Périostite=peri;Fracture de fatigue du tibia=fati;Sciatique=dos;Muscle fatigué=musc;Bleu ou muscle froissé=bleu,musc;Muscle trop serré (syndrome des loges)=loge'''
SRC = {k: [n, u] for k, n, u in (l.split('|') for l in SRC.split('\n'))}; SV = {z+':'+a.split('=')[0]: a.split('=')[1].split(',') for l in SV.split('\n') for z, r in [l.split(':', 1)] for a in r.split(';')}
IDX = json.load(open(W + 'index.json')); FN = {}; NOMS = {x['n'] for x in IDX}
for x in IDX: FN.setdefault(x['n'], []).append((x['f'], x.get('z')))
_f = {}; _m = {}
def lis(f):
    if f not in _f: _f[f] = load(f)
    return _f[f]
def mesh(n):
    if n not in _m:
        r = [d for f in ([a for a, z in FN[n] if z != 'f'] or ['femme-organes']) for d in lis(f) if d['n'] == n and d.get('z') != 'f'] or [d for d in lis('femme-organes') if d['n'] == n]
        assert r, n; _m[n] = dec(r[0])[0]
    return _m[n]
def cote(v): g = v[v[:, 0] > .004]; return g if (abs(v[:, 0]) < .004).mean() < .04 and len(g) > .3*len(v) and (v[:, 0] < -.004).sum() > .3*len(v) else v     # côté gauche si l'élément existe des deux côtés
def noms(t):
    """les noms contiennent parfois une virgule"""
    o = []; b = [x for x in t.split(',') if x]
    while b:
        for k in range(min(4, len(b)), 0, -1):
            s = ','.join(b[:k]); c = s.split('/')[-1] if s[0] == '?' else s
            if c in NOMS: o.append(s); b = b[k:]; break
        else: raise SystemExit('inconnu : ' + b[0])
    return o
def pair(a):
    v = mesh(a.partition(':')[0].split('&')[0].split('@')[0].split('^')[0]); return len(cote(v)) < len(v)
def point(a):
    a, _, dc = a.partition(':'); dc = np.array([float(x) for x in dc.split(',')])/1e3 if dc else np.zeros(3)
    if '&' in a:
        A, B = map(cote, map(mesh, a.split('&'))); d, i = KD(B).query(A); k = np.argsort(d)[:40]; m = A[k[0]]; q = A[k]; p = q[np.linalg.norm(q - m, axis=1) < .02].mean(0); v = A
    elif '@' in a:
        n, y = a.split('@'); v = cote(mesh(n)); y = float(y); q = v[abs(v[:, 1] - y) < .007]; assert len(q) > 2, (a, v[:, 1].min(), v[:, 1].max()); p = q.mean(0)
    elif '^' in a:
        n, c = a.split('^'); v = cote(mesh(n)); s = v @ np.array(dict(f=[0, 0, 1], b=[0, 0, -1], u=[0, 1, 0], d=[0, -1, 0], l=[1, 0, 0])[c]); p = v[s > np.quantile(s, .99)].mean(0)
    else: v = cote(mesh(a)); p = v.mean(0); p = v[np.argmin(np.linalg.norm(v - p, axis=1))]
    p = p + dc; w = v[np.linalg.norm(v - p, axis=1) < .03]; w = w - w.mean(0) if len(w) > 6 else np.eye(3); ax = np.linalg.svd(w, full_matrices=False)[2][0]
    return [round(float(x), 4) for x in p], [round(float(x), 2) for x in ax]
C = {c['z'] + ':' + c['n'] for c in json.load(open(W + 'causes.json'))}; O = {}; S = {q['k'] for q in json.load(open(W + 'sain.json'))['q']}
for l in T.strip().split('\n'):
    r = l.split('|'); assert len(r) == 10, (len(r), l); k, a, b, p, t, ra, h, az, x, cm = r; assert k in C and k not in O and t in 'fcpbskut' and len(x) < 190, l
    o = dict(a=noms(a), b=noms(b), t=t, r=int(ra)/1e3, h=int(h)/100, z=int(az), x=x)
    if p == '*h': o['l'] = 1
    elif p != '*':
        if ';' in p: o['P'] = [point(x)[0] for x in p.split(';')]; p = p.split(';')[0]
        o['p'], o['q'] = point(p); o['m'] = int(pair(p))
    if 'Vertèbre' in k: o['q'] = [0, 1, .12]
    if k in SV: o['s'] = [SRC[x] for x in SV[k]]
    w = GU(k, t)
    if w: o['w'] = w
    if cm: o['c'] = cm; cm in S or print('comparaison absente :', cm)
    O[k] = o
assert set(O) == C, C ^ set(O)
assert set(SV) <= C, set(SV) - C
assert {x for v in SV.values() for x in v} == set(SRC), set(SRC) - {x for v in SV.values() for x in v}
print(len(SV), 'causes avec source,', len(C) - len(SV), 'sans :', ', '.join(sorted(C - set(SV))))
json.dump(O, open(W + 'causes3d.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(O), 'vues', os.path.getsize(W + 'causes3d.json')//1024, 'Ko')
if __name__ == '__main__' and '-v' in sys.argv:
    for k, o in O.items(): print(k, o.get('p'), o.get('q'))
