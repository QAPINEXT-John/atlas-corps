#!/usr/bin/env python3
"""Causes fréquentes par zone -> www/causes.json.
zone | nom | ressentis (f fourmis, b en bougeant, a en appuyant, r au repos) | où | ce qui la distingue | que faire
où : av avant, ar arrière, ex côté extérieur, in côté intérieur, ta talon, dr droite, ga gauche, so dessous, h homme, f femme, y>1.2, y<1.2, ~mot (présent sous le point)"""
import json, os
T = '''
main|Canal carpien|fr|av|Fourmis dans le pouce, l’index et le majeur, souvent la nuit. Secouer la main soulage un peu.|Vois un médecin si ça revient, et vite si tu lâches les objets.
main|Nerf ulnaire pincé|f||Fourmis dans le petit doigt et la moitié de l’annulaire. Il est souvent pincé plus haut, au coude.|Évite de t’appuyer longtemps sur le coude. Vois un médecin si ça dure ou si la main faiblit.
main|Tendinite du pouce|ba|~pouce|Mal au poignet du côté du pouce, surtout en attrapant ou en tordant quelque chose.|Repose le pouce. Vois un médecin si ça dure plus de deux semaines.
main|Entorse ou fracture|ba||Après une chute sur la main. Un petit os du poignet, le scaphoïde, peut être cassé même si tu bouges encore.|Fais une radio rapidement si tu as mal à la base du pouce ou si ça gonfle. Elle peut sembler normale au début : retournes-y si la douleur reste.
main|Arthrose|b||Douleur et raideur qui reviennent, surtout à la base du pouce ou au bout des doigts, plutôt après 50 ans.|À voir avec ton médecin, sans urgence.
bras|Tendons de l’épaule|bar|y>1.25|Mal en levant le bras sur le côté, parfois la nuit quand tu dors dessus. C’est la cause la plus fréquente.|Évite les gestes au-dessus de la tête. Vois un médecin ou un kiné si ça dure.
bras|Épaule gelée|br|y>1.25|L’épaule devient raide dans tous les sens, petit à petit, même quand quelqu’un d’autre bouge ton bras.|Vois un médecin : la rééducation aide.
bras|Nerf pincé dans le cou|fr||Décharge ou fourmis qui descendent du cou vers le bras, plus fortes en tournant la tête.|Vois un médecin, et vite si le bras perd de la force.
bras|Coude du tennisman|ba|y<1.22;y>.98;ex|Mal sur le côté extérieur du coude en serrant la main ou en soulevant une bouteille.|Réduis le geste qui fait mal. Vois un médecin si ça dure.
bras|Nerf ulnaire pincé au coude|f|y<1.22;y>.98|Fourmis dans le petit doigt et l’annulaire, surtout coude plié longtemps ou posé sur une table.|Garde le coude tendu la nuit. Vois un médecin si ça dure.
bras|Muscle trop sollicité|ba||Après un effort inhabituel. Le muscle est sensible quand tu appuies et quand tu le contractes.|Ça passe en quelques jours. Un craquement suivi d’un bleu se montre à un médecin.
tete|Mal de tête de tension|ra||Comme un bandeau qui serre des deux côtés, sans nausées. Bouger ne l’aggrave pas.|Repos, eau, sommeil. Vois un médecin si ça revient souvent.
tete|Migraine|r||Crise qui bat, souvent d’un seul côté, avec des nausées ou une gêne à la lumière. Bouger l’aggrave.|Repos dans le noir. Vois un médecin pour un traitement adapté.
tete|Sinusite|ar|av;y>1.53|Pression sur le front ou les joues avec le nez bouché, souvent après un rhume.|Vois un médecin si tu as de la fièvre ou si ça dure plus de 10 jours.
tete|Articulation de la mâchoire|ba|y<1.6|Mal devant l’oreille en mâchant ou en bâillant, avec parfois un claquement.|Mange mou quelques jours. Parles-en à un dentiste.
tete|Dent|ra|y<1.57|Douleur qui bat, au chaud, au froid ou en croquant.|Vois un dentiste vite. Joue gonflée avec de la fièvre : le jour même.
tete|Nerf du visage|f|y<1.62|Décharges électriques très courtes sur la joue ou la mâchoire, parfois juste en te brossant les dents.|Vois un médecin.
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
jambe|Sciatique|fr||Fourmis ou douleur qui viennent du dos ou de la fesse et descendent dans la jambe.|Vois un médecin, et vite si le pied traîne.
jambe|Muscle fatigué|ba||Courbature après un effort, des deux côtés le plus souvent.|Ça passe en quelques jours.
pied|Entorse de la cheville|ba||Après t’être tordu le pied. Ça gonfle, souvent sur le côté extérieur.|Glace, repos, pied surélevé. Radio si tu ne peux pas faire quatre pas.
pied|Talon : aponévrose plantaire|ba|ta|Mal sous le talon aux premiers pas du matin, puis ça se calme en marchant.|Étire le mollet et la plante. Ça met souvent des mois à passer.
pied|Tendon d’Achille|ba|ar|Mal et raideur derrière la cheville, surtout au début de l’effort.|Réduis la course. Un claquement avec impossibilité de pousser : va aux urgences.
pied|Goutte|ra|av;y<.07|Gros orteil rouge, chaud et très douloureux d’un coup, souvent la nuit.|Vois un médecin dans la journée, surtout avec de la fièvre.
pied|Névrome de Morton|fa|y<.06|Fourmis ou impression d’un caillou sous l’avant du pied, surtout en chaussures serrées.|Mets des chaussures larges. Vois un médecin si ça dure.
pied|Nerf pincé|f||Fourmis sous le pied ou sur le dessus. Le nerf peut être pincé à la cheville ou dans le dos.|Vois un médecin si ça dure ou si le pied traîne.
'''
Z = 'tete cou thorax dos ventre bassin bras main hanche genou jambe pied'.split(); O = []; vu = set()
for l in T.strip().split('\n'):
    z, n, s, w, t, a = l.split('|'); assert z in Z and set(s) <= set('fbar') and (z, n) not in vu, l; vu.add((z, n))
    O.append(dict(z=z, n=n, s=s, w=[x for x in w.split(';') if x], t=t, a=a))
json.dump(O, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www/causes.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(O), 'causes', {z: sum(o['z'] == z for o in O) for z in Z})
