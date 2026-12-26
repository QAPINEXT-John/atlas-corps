#!/usr/bin/env python3
"""Sain ou abîmé -> www/sain.json. m : modèle dessiné dans app.js (cmMake), h/az/el : vue. Étape : s = dégâts de 0 à 1 du côté droit."""
import json, os
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www')
def E(s, l, n, d, t, e=9): return dict(s=s, l=l, n=n, d=d, t=t, e=e, o=[])
Q = [
dict(k='poumon', n='Le poumon', s='Non-fumeur ou fumeur', i='poum', h=.27, az=.12, el=.06, e=[
E(1, 'Fumeur', 'D’un coup d’œil', 'Glisse la ligne pour comparer', 'À gauche, un poumon sain : rose et souple comme une éponge. À droite, le même après des années de tabac : le goudron l’a noirci.'),
E(.3, 'Au début', 'Les premiers dépôts', 'Les premières années', 'La fumée paralyse puis tue les petits cils qui nettoient les bronches. Le goudron et la poussière restent sur place, par petites taches.'),
E(.65, 'Plus tard', 'L’irritation s’installe', 'Avec les années', 'Le poumon reste enflammé. Par endroits, le tissu souple est remplacé par des cicatrices, plus épaisses et plus raides. Il se gonfle moins bien.'),
E(1, 'Emphysème', 'L’air reste coincé', 'Souvent après 15 à 20 ans', 'Les parois entre les alvéoles se détruisent et laissent des bulles d’air. On part avec des centaines de millions d’alvéoles : c’est pour ça qu’on ne sent rien pendant longtemps.', 10),
E(.55, 'Après l’arrêt', 'Et si on arrête ?', 'Des mois, puis des années', 'Les cils repoussent et le poumon s’éclaircit peu à peu. Les alvéoles détruites, elles, ne reviennent pas.')],
r=[['Couleur, goudron, souffle','American Lung Association','https://www.lung.org/stop-smoking/smoking-facts/how-smoking-impacts-your-lung-health.html'],['Cils, cicatrices, alvéoles','WebMD','https://www.webmd.com/lung/picture-of-the-lungs'],['Alvéoles perdues, délai de 15 à 20 ans','MD Anderson Cancer Center','https://www.mdanderson.org/cancerwise/what-happens-to-your-lungs-from-smoking--3-things-to-know.h00-159540534.html']]),
dict(k='alveole', n='Les alvéoles', s='La même chose, vue de tout près', i='alv', h=.25, az=.3, el=.1, e=[
E(1, 'Emphysème', 'D’un coup d’œil', 'Agrandi des centaines de fois', 'À gauche, une grappe d’alvéoles saines, entourée de vaisseaux rouges. À droite, les parois ont disparu : il ne reste que quelques grandes poches.'),
E(0, 'Sain', 'Des millions de petits sacs', 'Environ 0,2 mm chacun', 'L’oxygène traverse leur paroi très fine pour entrer dans le sang. Beaucoup de petits sacs font beaucoup plus de surface que quelques grands.'),
E(.5, 'Les parois cèdent', 'Les sacs fusionnent', '', 'L’inflammation ronge les cloisons. Deux sacs voisins n’en font plus qu’un, puis trois, puis dix. Les vaisseaux disparaissent avec les cloisons.'),
E(1, 'Emphysème', 'Moins de surface, moins d’air', '', 'Il y a moins d’endroits où l’oxygène peut passer, et les poches molles se vident mal. On s’essouffle, d’abord à l’effort, puis au repos.')],
r=[['Destruction des alvéoles','MD Anderson Cancer Center','https://www.mdanderson.org/cancerwise/what-happens-to-your-lungs-from-smoking--3-things-to-know.h00-159540534.html'],['Alvéoles qui ne repoussent pas','WebMD','https://webmd.com/lung/healthy-lungs-smokers-lungs'],['Surface d’échange réduite','Respiratory Therapy Zone','https://www.respiratorytherapyzone.com/?p=305820']]),
dict(k='artere', n='L’artère', s='Propre ou bouchée', i='art', h=.235, az=.18, el=.22, e=[
E(.8, 'Rétrécie', 'D’un coup d’œil', 'L’artère est ouverte en long', 'À gauche, la paroi est lisse et le sang passe bien. À droite, une plaque jaune, faite surtout de graisse, prend la place du sang.'),
E(.25, 'Au début', 'Une trace de graisse', 'Souvent dès la jeunesse', 'La paroi s’abîme un peu et du cholestérol s’y glisse. Des globules blancs viennent le manger et restent coincés. On ne sent rien.'),
E(.6, 'La plaque grossit', 'Le passage se resserre', 'Des dizaines d’années', 'Une croûte dure recouvre la graisse. La paroi devient raide. Le sang passe encore assez, donc on ne sent toujours rien.'),
E(.85, 'Rétrécie', 'Plus de 70 % bouché', '', 'En général, c’est là que ça se sent. Dans le cœur, l’effort demande plus de sang que l’artère ne peut en donner : la poitrine serre, c’est l’angine de poitrine.'),
E(1, 'Bouchée', 'Le caillot', 'En quelques minutes', 'La croûte se fend. Le sang la prend pour une blessure et forme un caillot, qui bouche tout. Dans le cœur, c’est l’infarctus. Dans le cerveau, c’est l’AVC.', 10)],
r=[['Stades, seuil de 70 %','Cleveland Clinic','https://my.clevelandclinic.org/health/diseases/21542-atherosclerosis-hardening-of-the-arteries'],['Signes','NHLBI','https://www.nhlbi.nih.gov/node/3810'],['Plaque qui se fend, caillot','British Heart Foundation','https://www.bhf.org.uk/informationsupport/heart-matters-magazine/medical/blocked-arteries']]),
dict(k='foie', n='Le foie', s='Lisse ou couvert de cicatrices', i='foie', h=.25, az=.1, el=.1, e=[
E(1, 'Cirrhose', 'D’un coup d’œil', 'Glisse la ligne pour comparer', 'À gauche, un foie sain : lisse, souple, rouge sombre. À droite, une cirrhose : des bosses séparées par des cicatrices.'),
E(.33, 'Foie gras', 'Il se remplit de graisse', '', 'L’alcool ou un excès de sucre et de graisse laissent des gouttes de gras dans ses cellules. Il gonfle un peu et jaunit. À ce stade, il peut encore revenir à la normale.'),
E(.66, 'Fibrose', 'Les cicatrices', 'Des années', 'À force d’être abîmé, il se répare avec du tissu dur. Les bandes de cicatrice s’étendent et finissent par se rejoindre. Souvent, on ne sent rien.'),
E(1, 'Cirrhose', 'La cirrhose', '', 'Les cellules qui restent repoussent en petites boules, coincées entre les cicatrices. Le sang traverse mal, et le foie n’arrive plus à faire tout son travail.', 10)],
r=[['Cicatrices et sang qui passe mal','NIDDK','https://www.niddk.nih.gov/health-information/liver-disease/cirrhosis'],['Bosses et bandes de cicatrice','MyPathologyReport','https://www.mypathologyreport.ca/diagnosis-library/cirrhosis/'],['Du foie gras à la cirrhose','WebMD','https://webmd.com/digestive-disorders/understanding-cirrhosis-symptoms']])]
json.dump(dict(q=Q), open(os.path.join(W, 'sain.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('sain.json', len(Q), 'comparaisons')
