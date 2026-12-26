#!/usr/bin/env python3
"""Causes fréquentes par zone -> www/causes.json.
zone | nom | ressentis (f fourmis, b en bougeant, a en appuyant, r au repos) | où | ce qui la distingue | que faire
où : av avant, ar arrière, ex côté extérieur, in côté intérieur, dr droite, ga gauche, h homme, f femme, y>1.2, y<1.2, @repère,repère (voir malFine dans app.js)"""
import json, os
T = '''
main|Panaris|ra|@bout|Tour de l’ongle ou bout du doigt rouge, gonflé et chaud. Ça bat, souvent après une petite plaie.|Désinfecte et surveille. Vois un médecin si ça ne passe pas en 48 heures, et le jour même s’il y a du pus, de la fièvre ou si ça t’empêche de dormir. Ne perce pas.
main|Entorse ou fracture du doigt|ba|@doigt|Après un choc ou un ballon. Le doigt gonfle et se plie mal.|Fais une radio s’il est tordu ou très gonflé. Si le bout ne se redresse plus tout seul, vois un médecin vite.
main|Tendinite du pouce|ba|@cotepouce,basepouce|Mal au poignet du côté du pouce, surtout en attrapant ou en tordant quelque chose.|Repose le pouce. Vois un médecin si ça dure plus de deux semaines.
main|Arthrose de la base du pouce|ba|@basepouce|Mal en ouvrant un bocal ou en tournant une clé, plutôt après 50 ans.|À voir avec ton médecin, sans urgence.
main|Entorse ou fracture du poignet|ba|@poignet,basepouce|Après une chute sur la main. Un petit os du poignet, le scaphoïde, peut être cassé même si tu bouges encore.|Fais une radio rapidement si tu as mal à la base du pouce ou si ça gonfle. Elle peut sembler normale au début : retournes-y si la douleur reste.
main|Canal carpien|fr|@pouce,index,majeur,annulaire,poignet,paume|Fourmis dans le pouce, l’index et le majeur, souvent la nuit. Secouer la main soulage un peu.|Vois un médecin si ça revient, et vite si tu lâches les objets.
main|Nerf ulnaire pincé|f|@annulaire,petit,poignet,paume|Fourmis dans le petit doigt et la moitié de l’annulaire. Il est souvent pincé plus haut, au coude.|Évite de t’appuyer longtemps sur le coude. Vois un médecin si ça dure ou si la main faiblit.
main|Doigt à ressaut|ba|@doigt,paume|Le doigt accroche ou reste bloqué plié, puis se débloque d’un coup.|Repose la main. Vois un médecin si ça dure ou si le doigt reste bloqué.
main|Arthrose des doigts|b|@doigt|Doigts raides et petites bosses dures sur les articulations, plutôt après 50 ans.|À voir avec ton médecin, sans urgence.
main|Doigts blancs au froid (Raynaud)|fr|@doigt|Les doigts deviennent blancs, puis bleus ou rouges, avec des fourmis. Ça passe en les réchauffant.|Protège tes mains du froid. Parles-en à un médecin, surtout si ça commence tard ou si une plaie apparaît.
main|Tendon trop sollicité|ba|@paume,poignet|Après un geste répété, comme la souris, le téléphone ou le bricolage.|Fais des pauses et repose la main. Vois un médecin si ça dure.
tete|Poussière ou œil griffé|ra|@oeil|Sensation de sable, œil qui pleure et supporte mal la lumière.|Rince à l’eau sans frotter. Si ça reste ou si ça fait mal, vois un ophtalmo dans la journée.
tete|Orgelet|a|@oeil|Petite boule rouge et sensible au bord de la paupière.|Compresses tièdes. Vois un médecin si ça grossit ou si toute la paupière gonfle.
tete|Conjonctivite|r|@oeil|Œil rouge qui colle ou qui gratte, avec peu de douleur et une vue normale.|Lave-toi les mains souvent. Vois un médecin si ça dure, et vite si l’œil fait vraiment mal.
tete|Crise de glaucome|r|@oeil|Rare. Œil rouge, très douloureux et dur, vue floue, souvent des nausées.|Va aux urgences ophtalmologiques tout de suite.
tete|Otite du conduit|ab|@oreille|Mal quand tu tires sur l’oreille ou quand tu appuies devant, souvent après une baignade.|Garde l’oreille au sec, n’y mets rien. Vois un médecin.
tete|Otite derrière le tympan|r|@oreille|Douleur vive dans l’oreille, souvent pendant un rhume, avec parfois de la fièvre.|Vois un médecin. Le jour même si ça coule, ou si ça gonfle derrière l’oreille.
tete|Bouchon de cire|r|@oreille|Oreille bouchée, tu entends moins bien, sans fièvre.|Pas de coton-tige. Un pharmacien ou un médecin peut t’aider.
tete|Articulation de la mâchoire|ba|@machoire,oreille,joue|Mal devant l’oreille en mâchant ou en bâillant, avec parfois un claquement.|Mange mou quelques jours. Parles-en à un dentiste.
tete|Dent|ra|@machoire,joue|Douleur qui bat, au chaud, au froid ou en croquant.|Vois un dentiste vite. Joue gonflée avec de la fièvre : le jour même.
tete|Sinusite|ar|@front,joue,nez|Pression sur le front ou les joues avec le nez bouché, souvent après un rhume.|Vois un médecin si tu as de la fièvre ou si ça dure plus de 10 jours.
tete|Choc sur le nez|ab|@nez|Après un coup. Le nez gonfle, saigne ou change de forme.|Vois un médecin s’il est tordu ou bouché. S’il saigne plus de 20 minutes : va aux urgences.
tete|Mal de tête de tension|ra|@front,crane|Comme un bandeau qui serre des deux côtés, sans nausées. Bouger ne l’aggrave pas.|Repos, eau, sommeil. Vois un médecin si ça revient souvent.
tete|Migraine|r|@front,crane,oeil|Crise qui bat, souvent d’un seul côté, avec des nausées ou une gêne à la lumière. Bouger l’aggrave.|Repos dans le noir. Vois un médecin pour un traitement adapté.
tete|Muscles du cou tendus|ba|@crane|Mal à l’arrière du crâne qui part de la nuque, surtout après des heures devant un écran.|Bouge et change de position. Vois un médecin si ça dure.
tete|Nerf du visage|f|@joue,machoire,front,nez,oeil|Décharges électriques très courtes sur la joue ou la mâchoire, parfois juste en te brossant les dents.|Vois un médecin.
pied|Ongle incarné|ar|@bout|Bord de l’ongle rouge, gonflé, qui fait mal quand la chaussure appuie.|Mets des chaussures larges et coupe l’ongle droit. Vois un médecin s’il y a du pus, ou dès le début si tu as du diabète.
pied|Goutte|ra|@grosorteil|Gros orteil rouge, chaud et très douloureux d’un coup, souvent la nuit.|Vois un médecin dans la journée, surtout avec de la fièvre.
pied|Oignon (hallux valgus)|ab|@base|Bosse à la base du gros orteil, qui part vers les autres et frotte dans la chaussure.|Mets des chaussures larges. À voir avec un médecin ou un podologue.
pied|Orteil cogné ou cassé|ba|@orteil,grosorteil|Après un choc. L’orteil gonfle et devient bleu.|Vois un médecin s’il est tordu, si c’est le gros orteil ou si tu marches mal.
pied|Entorse de la cheville|ba|@cheville,dessus|Après t’être tordu le pied. Ça gonfle, souvent sur le côté extérieur.|Glace, repos, pied surélevé. Radio si tu ne peux pas faire quatre pas.
pied|Talon : aponévrose plantaire|ba|@talon,plante|Mal sous le talon aux premiers pas du matin, puis ça se calme en marchant.|Étire le mollet et la plante. Ça met souvent des mois à passer.
pied|Tendon d’Achille|ba|@achille,talon|Mal et raideur derrière la cheville, surtout au début de l’effort.|Réduis la course. Un claquement avec impossibilité de pousser : va aux urgences.
pied|Fracture de fatigue|ba|@avant,dessus,talon|Point précis qui fait mal en appui, après avoir marché ou couru plus que d’habitude.|Arrête le sport et vois un médecin.
pied|Névrome de Morton|fa|@avant,orteil|Fourmis ou impression d’un caillou sous l’avant du pied, surtout en chaussures serrées.|Mets des chaussures larges. Vois un médecin si ça dure.
pied|Nerf pincé|f||Fourmis sous le pied ou sur le dessus. Le nerf peut être pincé à la cheville ou dans le dos.|Vois un médecin si ça dure ou si le pied traîne.
bras|Tendons de l’épaule|bar|y>1.25|Mal en levant le bras sur le côté, parfois la nuit quand tu dors dessus. C’est la cause la plus fréquente.|Évite les gestes au-dessus de la tête. Vois un médecin ou un kiné si ça dure.
bras|Épaule gelée|br|y>1.25|L’épaule devient raide dans tous les sens, petit à petit, même quand quelqu’un d’autre bouge ton bras.|Vois un médecin : la rééducation aide.
bras|Nerf pincé dans le cou|fr||Décharge ou fourmis qui descendent du cou vers le bras, plus fortes en tournant la tête.|Vois un médecin, et vite si le bras perd de la force.
bras|Coude du tennisman|ba|@coude;ex|Mal sur le côté extérieur du coude en serrant la main ou en soulevant une bouteille.|Réduis le geste qui fait mal. Vois un médecin si ça dure.
bras|Nerf ulnaire pincé au coude|f|@coude,avantbras|Fourmis dans le petit doigt et l’annulaire, surtout coude plié longtemps ou posé sur une table.|Garde le coude tendu la nuit. Vois un médecin si ça dure.
bras|Muscle trop sollicité|ba||Après un effort inhabituel. Le muscle est sensible quand tu appuies et quand tu le contractes.|Ça passe en quelques jours. Un craquement suivi d’un bleu se montre à un médecin.
cou|Torticolis ou muscle contracté|ba||Tête difficile à tourner, souvent au réveil ou après une mauvaise position.|Chaleur et mouvements doux. Ça passe en quelques jours.
cou|Nerf pincé dans le cou|fr||La douleur ou les fourmis descendent dans l’épaule, le bras ou la main.|Vois un médecin, et vite si le bras perd de la force.
cou|Ganglion ou gorge infectée|a|av|Petite boule sensible sous la mâchoire, avec mal à la gorge.|Vois un médecin si elle dure plus de deux semaines, grossit ou reste dure.
thorax|Le cœur|rb||Serrement au milieu de la poitrine, qui peut aller vers le bras, le dos ou la mâchoire, parfois avec des sueurs.|Appelle le 15 ou le 112 tout de suite, même si tu hésites.
thorax|Paroi des côtes|ba||Point précis qui fait mal quand tu appuies, quand tu tousses ou quand tu respires fort.|Souvent sans gravité, mais fais vérifier une première douleur dans la poitrine.
thorax|Reflux|r|av|Brûlure qui monte derrière le sternum, après un repas ou allongé.|Évite de te coucher juste après manger. Dans le doute, pense d’abord au cœur.
thorax|Zona|f||Brûlure ou fourmis en bande, d’un seul côté, puis des boutons quelques jours après.|Vois un médecin dès que tu y penses : le traitement marche mieux dans les trois jours après les boutons.
dos|Lumbago|ba|y<1.2|Dos bloqué ou douloureux en bougeant, sans fourmis dans la jambe. Le mal de dos simple passe le plus souvent en 4 à 6 semaines.|Continue à bouger doucement, c’est ce qui aide le plus.
dos|Sciatique|fr|y<1.2|La douleur descend dans la fesse puis la jambe, d’un seul côté, avec parfois des fourmis.|Vois un médecin, et vite si la jambe perd de la force.
dos|Calcul dans le rein|r|y<1.2|Douleur très forte d’un seul côté, par vagues, qui descend vers l’aine. Aucune position ne soulage.|Appelle le 15 si elle ne passe pas ou si tu as de la fièvre.
dos|Infection du rein|ra|y<1.2|Mal d’un seul côté avec fièvre et frissons, souvent des brûlures en urinant.|Vois un médecin le jour même.
dos|Muscle contracté|ba|y>1.1|Mal entre les omoplates ou le long du dos, après une longue position assise ou un effort.|Change de position souvent, étire-toi. Vois un médecin si ça dure.
dos|Zona|f||Brûlure ou fourmis en bande, d’un seul côté, puis des boutons quelques jours après.|Vois un médecin dès que tu y penses : le traitement marche mieux dans les trois jours après les boutons.
ventre|Estomac ou reflux|r|y>1.07|Brûlure ou crampe en haut du ventre, liée aux repas.|Vois un médecin si ça dure ou si tu prends des anti-inflammatoires.
ventre|Vésicule biliaire|ra|y>1.05;dr|Forte douleur sous les côtes à droite, souvent après un repas, qui peut aller vers l’omoplate.|Vois un médecin. Avec fièvre ou peau jaune : va aux urgences.
ventre|Appendicite|rab|y<1.08;dr|Commence souvent autour du nombril, puis se fixe en bas à droite. Marcher ou tousser fait mal.|Va aux urgences sans attendre et ne mange pas avant d’avoir été vu.
ventre|Diverticulite|rab|y<1.08;ga|Douleur en bas à gauche, souvent avec de la fièvre et un transit déréglé. Surtout après 40 ans.|Vois un médecin le jour même. Forte douleur, vomissements ou ventre dur : va aux urgences.
ventre|Intestin irrité, gaz ou constipation|r||Crampes qui vont et viennent, ventre gonflé, soulagées après les toilettes.|Vois un médecin si ça dure, si tu maigris ou s’il y a du sang.
ventre|Muscle du ventre|ba||Mal en te relevant ou en toussant, souvent après un effort.|Repos quelques jours.
ventre|Zona|f||Brûlure ou fourmis en bande, d’un seul côté, puis des boutons quelques jours après.|Vois un médecin dès que tu y penses : le traitement marche mieux dans les trois jours après les boutons.
bassin|Infection urinaire|r||Brûlures en urinant et envies très fréquentes.|Vois un médecin ou un pharmacien. Avec fièvre, chez un homme ou enceinte : le jour même.
bassin|Hernie|ba||Petite boule à l’aine qui sort en toussant ou en portant.|Montre-la à un médecin. Dure, très douloureuse ou avec des vomissements : va aux urgences.
bassin|Règles ou ovaires|r|f|Crampes en bas du ventre, avant ou pendant les règles.|Vois un médecin si ça t’empêche de vivre normalement ou si c’est nouveau.
bassin|Tendon de l’aine|ba||Mal en serrant les cuisses, en tirant dans un ballon ou en courant.|Repos sportif, puis médecin ou kiné.
bassin|Nerf de l’aine|f||Fourmis ou brûlure à l’aine, parfois après une opération ou avec des vêtements serrés.|Vois un médecin si ça dure.
hanche|Arthrose de la hanche|b|av;y>.8|Mal dans l’aine en marchant, et de la peine à mettre tes chaussettes.|À voir avec ton médecin, sans urgence.
hanche|Tendons du fessier|abr|ex;y>.74|Mal sur le côté de la hanche, surtout en dormant dessus ou en montant les escaliers.|Évite de croiser les jambes. Un kiné peut aider.
hanche|Sciatique|fr|ar|La douleur part du bas du dos ou de la fesse et descend derrière la jambe.|Vois un médecin, et vite si la jambe perd de la force.
hanche|Nerf de la cuisse comprimé|f|av|Fourmis ou brûlure sur le devant et le côté de la cuisse, souvent avec une ceinture ou un jean serré.|Desserre tes vêtements. Vois un médecin si ça dure.
hanche|Claquage|ba||Douleur vive pendant un effort, comme un coup, puis parfois un bleu.|Glace et repos. Vois un médecin si tu boites.
genou|Rotule irritée|br|av|Mal devant le genou dans les escaliers, accroupi ou assis longtemps. Très fréquent chez les jeunes.|Un kiné peut renforcer la cuisse, ça aide beaucoup.
genou|Tendon de la rotule|ba|av;y<.47|Mal juste sous la rotule, surtout après des sauts.|Réduis les sauts. Vois un médecin si ça dure.
genou|Ménisque|ba||Douleur sur le côté après une torsion. Le genou peut se bloquer ou gonfler.|Vois un médecin, et vite s’il reste bloqué.
genou|Arthrose|b||Mal en marchant, mieux au repos, raideur courte le matin, plutôt après 50 ans.|Bouger régulièrement aide. À voir avec ton médecin.
genou|Kyste derrière le genou|ab|ar|Boule ou tension derrière le genou, plus nette jambe tendue.|Vois un médecin. Si le mollet gonfle d’un coup : le jour même.
genou|Nerf irrité|f||Fourmis autour du genou, parfois à cause du dos ou de jambes croisées longtemps.|Vois un médecin si ça dure.
jambe|Phlébite|ra|ar|Mollet gonflé, chaud ou tendu d’un seul côté, souvent après un voyage, un plâtre ou une opération.|Vois un médecin le jour même. Essoufflé : appelle le 15.
jambe|Crampe ou claquage du mollet|ba|ar|Douleur soudaine pendant un effort, comme un coup de pied derrière la jambe.|Glace et repos. Vois un médecin si tu ne peux plus te mettre sur la pointe.
jambe|Périostite|ba|av|Mal le long du tibia en courant ou en marchant beaucoup, qui se calme au repos.|Fais une pause. Si un point précis fait mal même au repos, vois un médecin.
jambe|Fracture de fatigue du tibia|bar|av|Un point précis de l’os fait mal, après avoir couru ou marché plus que d’habitude. Ça peut durer même au repos.|Arrête l’effort et vois un médecin.
jambe|Sciatique|fr||Fourmis ou douleur qui viennent du dos ou de la fesse et descendent dans la jambe.|Vois un médecin, et vite si le pied traîne.
jambe|Muscle fatigué|ba||Courbature après un effort, des deux côtés le plus souvent.|Ça passe en quelques jours.
tete|Bosse ou bleu|ab|@front,crane|Le coup fait saigner un peu sous la peau. Ça gonfle, puis ça change de couleur en quelques jours.|
tete|Commotion ou saignement dans le crâne|ra|@front,crane|Après un coup sur la tête : mal de tête, nausées, somnolence, trou de mémoire. Un saignement lent peut se révéler plusieurs heures ou jours plus tard.|
tete|Mâchoire déboîtée ou cassée|ba|@machoire,joue|Après un coup ou un très grand bâillement. Les dents ne se rejoignent plus comme avant.|
tete|Coup sur l’œil|ra|@oeil|Paupière gonflée et bleue. Si tu vois double ou flou, l’os autour de l’œil ou l’œil lui-même peut être touché.|
cou|Coup du lapin|ba||La tête part d’un coup en arrière puis en avant, souvent en voiture. La raideur arrive parfois le lendemain.|
cou|Vertèbre du cou cassée|baf||Après un choc violent ou une chute de haut. Douleur au milieu de la nuque, parfois des fourmis dans les bras.|
thorax|Côte fêlée ou cassée|ab||Un point précis fait mal en respirant à fond, en toussant ou en appuyant.|
thorax|Poumon touché|r||Après un choc fort. De l’air ou du sang passe entre le poumon et les côtes, et respirer devient difficile.|
dos|Bleu ou muscle froissé|ab||Zone sensible à l’endroit du coup, plus raide le lendemain.|
dos|Vertèbre tassée ou cassée|bar||Douleur au milieu du dos après une chute. Quand l’os est fragile, une petite chute peut suffire.|
dos|Rein touché|ra|y<1.25|Après un coup dans le bas du dos ou le flanc. Les urines peuvent devenir rouges.|
ventre|Bleu de la paroi|ab||Zone sensible à l’endroit du coup, surtout quand tu contractes le ventre.|
ventre|Rate touchée|ra|y>1.03;ga|La rate est sous les côtes à gauche. Elle peut saigner après un choc, parfois avec un retard de plusieurs jours.|
ventre|Foie touché|ra|y>1.03;dr|Le foie est sous les côtes à droite. Un choc fort peut le faire saigner.|
bassin|Bleu ou muscle froissé|ab||Zone sensible à l’endroit du coup ou de la chute.|
bassin|Bassin cassé|ba||Après une chute ou un choc fort. Se tenir debout ou marcher fait très mal.|
bras|Bleu ou muscle froissé|ab||Zone sensible à l’endroit du coup. Ça gonfle, puis ça change de couleur.|
bras|Épaule déboîtée|bar|y>1.25|La tête de l’os du bras sort de sa place. L’épaule change de forme et ne bouge presque plus.|
bras|Clavicule ou haut du bras cassé|ab|y>1.25|Souvent après une chute sur l’épaule ou sur la main. Un os fait mal au toucher et l’épaule tombe.|
bras|Coude ou avant-bras cassé|ab|@coude,avantbras|Après une chute sur la main ou le coude. Ça gonfle vite et le coude ne se tend plus.|
hanche|Muscle écrasé (béquille)|ab||Un coup sur la cuisse écrase le muscle contre l’os. Il devient dur et plier le genou fait mal.|
hanche|Col du fémur cassé|bar|y>.74|Après une chute, surtout quand l’os est fragile. La jambe ne porte plus et tourne souvent vers l’extérieur.|
genou|Ligament étiré ou déchiré|ba||Après une torsion ou un choc sur le côté. Le genou gonfle ou lâche.|
genou|Rotule ou os cassé|ab||Après une chute sur le genou. Ça gonfle vite et tendre la jambe devient difficile.|
jambe|Bleu ou muscle froissé|ab||Zone sensible à l’endroit du coup. Ça gonfle, puis ça change de couleur.|
jambe|Tibia ou péroné cassé|ab||Après un choc ou une torsion. L’os fait mal au toucher et s’appuyer dessus est très difficile.|
jambe|Muscle trop serré (syndrome des loges)|ra||Rare. Le muscle gonfle dans son enveloppe et étouffe. La douleur devient énorme et ne cède à rien.|
pied|Os du pied ou de la cheville cassé|ab||Après une torsion ou une chute. Un os fait mal au toucher et marcher est très difficile.|
'''
# Étendue de la douleur : P plutôt un point précis, D plutôt étalée. Absent = les deux, ou pas de source assez claire.
# Organes = étalé, mal situé (NBK412, AAPM&R) sauf vésicule, rein, appendice ; paroi du ventre = quelques cm (AAFP 2001 p431) ;
# paroi des côtes = localisé (AAFP 2013 p177) ; tendons = très localisé (PubMed 26390269) ; tibia : plus de 5 cm = périostite, un point = fracture (NHS GGC) ;
# épaule gelée = diffus (AAFP 2008 p453) ; arthrose du genou = diffus, ménisque = interligne (AAFP 2018 p576) ; tête : bandeau, muscles mal situés (AAFP 2002 p797).
# poignet et pouce = point osseux (AAFP 2004 p879) ; claquage = localisé (AAFP 1999 p1687) ; dent = autour de la dent, mâchoire et nerf du visage = rayonnent (PMC11228405) ;
# tendons de l'épaule = mal situé (MSD) ; calcul = du flanc à l'aine (NBK292) ; hanche = montrée à pleine main (AAFP 2014 p27) ; pied : HSS, Stanford Medicine 25.
# Restent « les deux » exprès : appendicite (étalée puis localisée), lumbago (une région, pas un point), vésicule, sinusite, muscles trop sollicités…
P = '''main:Tendinite du pouce,Doigt à ressaut,Panaris,Entorse ou fracture du doigt,Entorse ou fracture du poignet,Arthrose de la base du pouce|tete:Orgelet,Dent|pied:Goutte,Orteil cogné ou cassé,Entorse de la cheville,Névrome de Morton,Ongle incarné,Oignon (hallux valgus),Talon : aponévrose plantaire,Tendon d’Achille,Fracture de fatigue|bras:Coude du tennisman|cou:Ganglion ou gorge infectée
thorax:Paroi des côtes|ventre:Muscle du ventre|bassin:Hernie,Tendon de l’aine|hanche:Tendons du fessier,Claquage|genou:Tendon de la rotule,Ménisque|jambe:Fracture de fatigue du tibia,Crampe ou claquage du mollet'''
D = '''main:Canal carpien,Nerf ulnaire pincé,Arthrose des doigts,Doigts blancs au froid (Raynaud)|tete:Mal de tête de tension,Migraine,Nerf du visage,Articulation de la mâchoire,Muscles du cou tendus|pied:Nerf pincé|bras:Tendons de l’épaule,Épaule gelée,Nerf pincé dans le cou|cou:Nerf pincé dans le cou
thorax:Le cœur,Reflux,Zona|dos:Sciatique,Calcul dans le rein,Zona|ventre:Estomac ou reflux,Intestin irrité, gaz ou constipation,Zona|bassin:Infection urinaire,Règles ou ovaires,Nerf de l’aine|hanche:Arthrose de la hanche,Sciatique,Nerf de la cuisse comprimé
genou:Arthrose,Rotule irritée|jambe:Périostite,Sciatique,Muscle fatigué'''
# Graves : la taille de la zone ne les fait jamais sortir de la liste.
GR = 'thorax:Le cœur|tete:Crise de glaucome|jambe:Phlébite|ventre:Appendicite,Diverticulite,Vésicule biliaire|dos:Infection du rein,Calcul dans le rein|tete:Commotion ou saignement dans le crâne|cou:Vertèbre du cou cassée|thorax:Poumon touché|dos:Vertèbre tassée ou cassée,Rein touché|ventre:Rate touchée,Foie touché|bassin:Bassin cassé|hanche:Col du fémur cassé|jambe:Muscle trop serré (syndrome des loges)'
# Fréquence chez l'adulte en général, pour classer du plus probable au moins probable. F1 fréquent, F3 plus rare, le reste entre les deux.
# Poitrine : paroi 20 %, reflux 13 %, côtes 13 % en médecine de ville (AAFP 2013 p177) ; dos : muscles et ligaments 70 % ; ventre : appendicite 2 %, diverticulite 3 %.
F1 = '''tete:Bosse ou bleu|cou:Coup du lapin|thorax:Côte fêlée ou cassée|dos:Bleu ou muscle froissé|ventre:Bleu de la paroi|bassin:Bleu ou muscle froissé|bras:Bleu ou muscle froissé|hanche:Muscle écrasé (béquille)|genou:Ligament étiré ou déchiré|jambe:Bleu ou muscle froissé|main:Entorse ou fracture du doigt,Canal carpien,Tendon trop sollicité,Arthrose des doigts|tete:Mal de tête de tension,Migraine,Muscles du cou tendus,Dent,Poussière ou œil griffé,Conjonctivite,Bouchon de cire
pied:Ongle incarné,Oignon (hallux valgus),Orteil cogné ou cassé,Entorse de la cheville,Talon : aponévrose plantaire|bras:Tendons de l’épaule,Muscle trop sollicité,Coude du tennisman|cou:Torticolis ou muscle contracté,Ganglion ou gorge infectée
thorax:Paroi des côtes,Reflux|dos:Lumbago,Muscle contracté|ventre:Estomac ou reflux,Intestin irrité, gaz ou constipation|bassin:Infection urinaire,Règles ou ovaires,Tendon de l’aine|hanche:Arthrose de la hanche,Tendons du fessier,Sciatique,Claquage
genou:Rotule irritée,Ménisque,Arthrose|jambe:Crampe ou claquage du mollet,Muscle fatigué,Périostite'''
F3 = 'cou:Vertèbre du cou cassée|thorax:Poumon touché|dos:Rein touché|jambe:Muscle trop serré (syndrome des loges)|tete:Crise de glaucome,Nerf du visage|thorax:Zona|dos:Calcul dans le rein,Infection du rein,Zona|ventre:Zona|bassin:Nerf de l’aine|genou:Nerf irrité|jambe:Phlébite,Fracture de fatigue du tibia'
def lis(t):
    r = set()
    for b in t.replace('\n', '|').split('|'):
        z, l = b.split(':', 1); r |= {(z, x) for x in l.replace('irrité, gaz', 'irrité; gaz').split(',')}
    return {(z, x.replace(';', ',')) for z, x in r}
P, D, GR, F1, F3 = map(lis, (P, D, GR, F1, F3))
Z = 'tete cou thorax dos ventre bassin bras main hanche genou jambe pied'.split(); O = []; vu = set()
for l in T.strip().split('\n'):
    z, n, s, w, t, a = l.split('|'); assert z in Z and set(s) <= set('fbar') and (z, n) not in vu, l; vu.add((z, n))
    O.append(dict(z=z, n=n, s=s, w=[x for x in w.split(';') if x], t=t, a=a))
    if (z, n) in P: O[-1]['e'] = 'p'
    if (z, n) in D: O[-1]['e'] = 'd'
    O[-1]['q'] = 1 if (z, n) in F1 else 3 if (z, n) in F3 else 2
    if (z, n) in GR: O[-1]['g'] = 1
assert not (P & D) and not (F1 & F3) and (P | D | GR | F1 | F3) <= vu, (P | D | GR | F1 | F3) - vu
# zone:cause | âge (moins de 30, 30 à 49, 50 à 64, 65 et plus) | durée (aujourd'hui, quelques jours, des semaines ou plus) | sexe plus touché | début | terrain | sources
# + plus courant, - moins, x très rare, 0 ou vide sans effet. Âge « / » : homme / femme.
# début : c après un choc, e après un effort ou un geste répété, x montrée seulement après un choc.
# terrain : d diabète, c tension, cholestérol ou tabac, p phlébite, opération, plâtre ou long trajet, g enceinte, o os fragiles.
# Règle : pas d'effet de l'âge, du sexe ni du terrain sans source. La durée et le début suivent la nature de la cause.
AG = '''main:Panaris||0+x||||
main:Entorse ou fracture du doigt||++-||c||
main:Tendinite du pouce||-00|f|e|g|main,gros
main:Arthrose de la base du pouce|x-++|-0+|f|||doigts,main2
main:Entorse ou fracture du poignet||++-||c|o|os
main:Canal carpien|-++0|-0+|f|e|dg|main,main2,gros,carp
main:Nerf ulnaire pincé||-0+||e||
main:Doigt à ressaut||-0+|f|e|d|main,main2
main:Arthrose des doigts|x-++|--+|f|||doigts
main:Doigts blancs au froid (Raynaud)|+000|00+|f|||rayn
main:Tendon trop sollicité||0+0||e||
tete:Poussière ou œil griffé||++x||c||
tete:Orgelet||0+-||||
tete:Conjonctivite||0+-||||
tete:Crise de glaucome|x-++|+-x|f|||glau
tete:Otite du conduit||0+-||||
tete:Otite derrière le tympan||++-||||
tete:Bouchon de cire||00+||||
tete:Articulation de la mâchoire|+0--|-0+|f|c||mach
tete:Dent||0+0||c||
tete:Sinusite||0+-||||
tete:Choc sur le nez||++-||c||
tete:Mal de tête de tension||+00||||
tete:Migraine|++0-|++0|f|||migr
tete:Muscles du cou tendus||0+0||ce||
tete:Nerf du visage|x-++|00+|f|||trij
pied:Ongle incarné||0+0||||
pied:Goutte|x0++/xx-+|++x||||gout
pied:Oignon (hallux valgus)|-0++|--+|f|||oign
pied:Orteil cogné ou cassé||++-||c||
pied:Entorse de la cheville||++-||c||
pied:Talon : aponévrose plantaire|-++0|-0+||e||talo
pied:Tendon d’Achille|-++0|-0+||e||achi
pied:Fracture de fatigue||-+0||e||fati
pied:Névrome de Morton|-++0|-0+|f|e||mort
pied:Nerf pincé||00+||||
bras:Tendons de l’épaule|-+++|-0+||ce||epau
bras:Épaule gelée|x0+0|x-+|f||d|gele
bras:Nerf pincé dans le cou|-0++|000||||cerv
bras:Coude du tennisman|-++-|-0+||e||tenn
bras:Nerf ulnaire pincé au coude||-0+||e||
bras:Muscle trop sollicité||++-||e||
cou:Torticolis ou muscle contracté||++0||ce||
cou:Nerf pincé dans le cou|-0++|00+||||cerv
cou:Ganglion ou gorge infectée||0+-||||
thorax:Le cœur|x-++/x--+|000||e|dc|coeu,risq
thorax:Paroi des côtes||000||ce||
thorax:Reflux||00+||||
thorax:Zona|--++|-+-|f|||zona
dos:Lumbago||++0||ce||dos
dos:Sciatique|-++0|0+0||e||dos
dos:Calcul dans le rein|-+++|+0x|h|||calc
dos:Infection du rein||0+x|f||g|rein
dos:Muscle contracté||++0||ce||
dos:Zona|--++|-+-|f|||zona
ventre:Estomac ou reflux||000||||
ventre:Vésicule biliaire|-0++|+00|f|||vesi
ventre:Appendicite|+0--|++x||||appe
ventre:Diverticulite|x-++|0+x||||dive
ventre:Intestin irrité, gaz ou constipation|++00|00+|f|||inte
ventre:Muscle du ventre||++-||e||
ventre:Zona|--++|-+-|f|||zona
bassin:Infection urinaire||0+-||||urin
bassin:Hernie|--0+|-0+|h|e||hern
bassin:Règles ou ovaires|++-x|+00||||regl
bassin:Tendon de l’aine||0+0||e||
bassin:Nerf de l’aine||00+||||
hanche:Arthrose de la hanche|x-++|x-+||||hanc
hanche:Tendons du fessier||-0+||e||
hanche:Sciatique|-++0|0+0||e||dos
hanche:Nerf de la cuisse comprimé||-0+||||
hanche:Claquage||++-||e||
genou:Rotule irritée|++--|-0+||e||geno
genou:Tendon de la rotule||-0+||e||
genou:Ménisque||++0||ce||
genou:Arthrose|x-++|--+||||geno
genou:Kyste derrière le genou|--0+|-0+||||kyst
genou:Nerf irrité||000||||
jambe:Phlébite|x-0+|0+x||c|pg|phle
jambe:Crampe ou claquage du mollet||++-||e||
jambe:Périostite||-0+||e||peri
jambe:Fracture de fatigue du tibia||-0+||e||fati
jambe:Sciatique|-++0|0+0||e||dos
jambe:Muscle fatigué||++-||e||
tete:Bosse ou bleu||++-||cx||
tete:Commotion ou saignement dans le crâne||++-||cx||
tete:Mâchoire déboîtée ou cassée||++-||cx||
tete:Coup sur l’œil||++-||cx||
cou:Coup du lapin||++0||cx||
cou:Vertèbre du cou cassée||++-||cx|o|os
thorax:Côte fêlée ou cassée||++0||cx||
thorax:Poumon touché||++x||cx||
dos:Bleu ou muscle froissé||++-||cx||
dos:Vertèbre tassée ou cassée|--0+|++0||cx|o|os,vert
dos:Rein touché||++x||cx||
ventre:Bleu de la paroi||++-||cx||
ventre:Rate touchée||++-||cx||
ventre:Foie touché||++-||cx||
bassin:Bleu ou muscle froissé||++-||cx||
bassin:Bassin cassé||++-||cx||
bras:Bleu ou muscle froissé||++-||cx||
bras:Épaule déboîtée||++x||cx||
bras:Clavicule ou haut du bras cassé||++-||cx|o|os
bras:Coude ou avant-bras cassé||++-||cx|o|os
hanche:Muscle écrasé (béquille)||++-||cx||
hanche:Col du fémur cassé|x-0+|++-|f|cx|o|os,femu
genou:Ligament étiré ou déchiré||++0||cx||
genou:Rotule ou os cassé||++-||cx||
jambe:Bleu ou muscle froissé||++-||cx||
jambe:Tibia ou péroné cassé||++-||cx||
jambe:Muscle trop serré (syndrome des loges)||+-x||cx||
pied:Os du pied ou de la cheville cassé||++-||cx||'''
SR = '''coeu|score de Marburg|https://pmc.ncbi.nlm.nih.gov/articles/PMC4617269
risq|facteurs de risque du cœur|https://pmc.ncbi.nlm.nih.gov/articles/PMC1071353
main|main, diabète|https://pmc.ncbi.nlm.nih.gov/articles/PMC6344158
main2|mains, revue|https://pubmed.ncbi.nlm.nih.gov/35762992/
gros|mains et grossesse|https://pubmed.ncbi.nlm.nih.gov/40746749/
carp|canal carpien|https://pubmed.ncbi.nlm.nih.gov/15234492/
doigts|arthrose des doigts|https://pubmed.ncbi.nlm.nih.gov/19482338/
rayn|Raynaud|https://www.ncbi.nlm.nih.gov/books/NBK499833/
glau|glaucome|https://www.ncbi.nlm.nih.gov/books/NBK430857/
mach|mâchoire|https://www.aafp.org/afp/2015/0315/p378.html
migr|migraine|https://pubmed.ncbi.nlm.nih.gov/20713557/
trij|nerf du visage|https://www.ncbi.nlm.nih.gov/books/NBK554486/
gout|goutte|https://link.springer.com/doi/10.1186/ar1907
oign|oignon|https://pubmed.ncbi.nlm.nih.gov/20868524/
talo|talon|https://aafp.org/pubs/afp/issues/2019/0615/p744.pdf
achi|tendon d’Achille|https://www.aafp.org/fpe/2025/557-foot-conditions-adults/foot-pain-and-overuse-disorders
fati|fractures de fatigue|https://pubmed.ncbi.nlm.nih.gov/29939612/
mort|Morton|https://litfl.com/morton-neuroma/
epau|épaule|https://www.aafp.org/afp/2008/0215/p453
gele|épaule gelée|https://www.aafp.org/afp/2011/0115/p137
cerv|nerf du cou|https://statpearls.com/point-of-care/19244
tenn|coude du tennisman|https://blogs.bmj.com/bjsm/2024/12/23/the-msk-playbook-tennis-elbow/
zona|zona|https://pmc.ncbi.nlm.nih.gov/articles/PMC1490195
dos|dos|https://www.ncbi.nlm.nih.gov/books/NBK538173/
calc|calculs|https://pmc.ncbi.nlm.nih.gov/articles/5577325
rein|infection du rein|https://www.aafp.org/afp/2005/0301/p933.html
vesi|vésicule|https://www.ncbi.nlm.nih.gov/books/NBK459370/
appe|appendicite|https://gpnotebook.com/pages/general-practice/appendicitis/epidemiology
dive|diverticules|https://gpnotebook.com/pages/gastroenterology/diverticular-disease/epidemiology-of-diverticular-disease
inte|intestin irrité|https://pmc.ncbi.nlm.nih.gov/articles/3921083/
urin|infections urinaires|https://www.aafp.org/fpe/2024/543-renal-urinary-conditions/urinary-tract-infections
hern|hernie|https://pmc.ncbi.nlm.nih.gov/articles/PMC3761354
regl|règles|https://pmc.ncbi.nlm.nih.gov/articles/PMC3312222
hanc|hanche|https://www.aafp.org/pubs/afp/issues/2021/0115/p81.html
geno|genou|https://www.aafp.org/afp/2026/0700/knee-pain-adults-adolescents.html
kyst|kyste du genou|https://www.aafp.org/afp/2003/0901/p917
phle|phlébite|https://pmc.ncbi.nlm.nih.gov/articles/PMC2020806
peri|périostite|https://statpearls.com/point-of-care/42693
os|os fragiles|https://pmc.ncbi.nlm.nih.gov/articles/PMC3570963
vert|vertèbres|https://pmc.ncbi.nlm.nih.gov/articles/PMC3929546
femu|col du fémur|https://www.nature.com/articles/nrrheum.2009.260'''
SR = {k: [n, u] for k, n, u in (l.split('|') for l in SR.split('\n'))}
_a = {}
for l in AG.split('\n'):
    z, r = l.split(':', 1); n, g, d, s, o, k, f = r.rsplit('|', 6); f = [x for x in f.split(',') if x]
    assert all(len(x) == 4 and not set(x) - set('+-0x') for x in g.split('/') if g) and len(d) == 3 and not set(d) - set('+-0x') and s in ('', 'h', 'f') and not set(o) - set('cex') and not set(k) - set('dcpgo'), l
    assert set(f) <= set(SR) and (f or not (g or s or k)), 'sans source : ' + l
    _a[z, n] = (g, d, s, o, k, f)
assert set(_a) == vu, set(_a) ^ vu
assert {x for v in _a.values() for x in v[5]} == set(SR)
for o in O:
    o.pop('a')
    g, d, s, b, k, f = _a[o['z'], o['n']]
    if g: o['ag'] = g
    if set(d) != {'0'}: o['du'] = d
    if s: o['sx'] = s
    if b: o['o'] = b
    if k: o['tr'] = k
    if f: o['r'] = [SR[x] for x in f]
_h = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'www', 'index.html'); _t = open(_h, encoding='utf-8').read(); _i = _t.index('<!--sj-->'); _j = _t.index('<!--/sj-->')
open(_h, 'w', encoding='utf-8').write(_t[:_i] + '<!--sj-->' + ', '.join('<a href="%s">%s</a>' % (u, n) for n, u in SR.values()) + _t[_j:])
json.dump(O, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www/causes.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(O), 'causes', {z: sum(o['z'] == z for o in O) for z in Z})
