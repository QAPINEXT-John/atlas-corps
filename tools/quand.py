#!/usr/bin/env python3
"""Que se passe-t-il quand… -> www/quand.json. L : organe affiché -> éléments de l'atlas ; Q : situations.
Étape : titre, durée, texte, organes [nom, état, mot] (+ accélère, - ralentit, ! souffre), vue [hauteur visée, hauteur visible, angle], secondes, battements par minute."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'www')
IX = json.load(open(os.path.join(W, 'index.json'), encoding='utf-8')); N = {p['n'] for p in IX}
JA = ['Muscle droit fémoral','Muscle vaste latéral','Muscle vaste médial','Muscle grand fessier','Muscle biceps fémoral','Muscle gastrocnémien']
L = {'Cerveau': [p['n'] for p in IX if p['g'] == 'b1'] + ['Thalamus'], 'Avant du cerveau': ['Gyrus frontal supérieur','Gyrus frontal moyen','Gyrus frontal inférieur (aire de Broca)','Cortex orbitofrontal et pôle frontal'],
'Zone du mouvement': ['Gyrus précentral (cortex moteur)'], 'Cervelet': ['Cervelet'], 'Amygdale': ['Amygdale'], 'Hypothalamus': ['Hypothalamus'], 'Hypophyse': ['Hypophyse'], 'Glande pinéale': ['Glande pinéale'], 'Hippocampe': ['Hippocampe'], 'Tronc cérébral': ['Pont','Bulbe rachidien','Mésencéphale'],
'Yeux': ['Globe oculaire'], 'Cœur': ['Cœur'], 'Poumons': ['Poumon droit','Poumon gauche','Poumons'], 'Bronches': ['Bronches','Trachée','Trachée et bronches principales'], 'Diaphragme': ['Diaphragme'], 'Foie': ['Foie'], 'Estomac': ['Estomac'], 'Intestin': ['Duodénum','Intestin grêle'],
'Reins': ['Reins'], 'Vessie': ['Vessie'], 'Muscles des jambes': JA, 'Muscles': JA + ['Muscle biceps brachial','Muscle triceps brachial','Muscle deltoïde','Muscle grand pectoral','Muscle droit de l’abdomen','Muscle trapèze'], 'Glandes surrénales': ['Glandes surrénales'],
'Nerfs de l’alerte': ['Nerfs sympathiques','Tronc sympathique','Moelle épinière'], 'Nerf vague': ['Nerf vague (X)','Nerf vague, partie thoraco-abdominale'], 'Artères': ['Crosse de l’aorte','Aorte thoracique','Aorte abdominale','Artère carotide commune','Artère iliaque commune','Artère iliaque externe','Artère fémorale','Artère coronaire gauche','Artère coronaire droite'],
'Ganglions': ['Ganglions lymphatiques'], 'Rate': ['Rate'], 'Peau': []}
C = [1.0, 1.72, .2]; T = [1.27, 1.02, .25]; H = [1.61, .33, .75]; HT = [1.38, .8, .5]; M = [1.14, 1.2, .2]
def E(n, d, t, o, v, e=8, b=65): return dict(n=n, d=d, t=t, x=[x.split('|') for x in o], v=v, e=e, b=b)
Q = [dict(k='courir', n='Tu cours', s='Du premier pas à la récupération', i='cour', e=[
E('Le départ', 'Les premières secondes', 'Le cerveau donne l’ordre. Les muscles puisent dans leurs réserves sans attendre l’oxygène, et le cœur accélère tout de suite.', ['Zone du mouvement|+|commande','Muscles des jambes|+|se contractent','Cœur|+|accélère'], C, 8, 95),
E('Le souffle', 'La première minute', 'Tu respires plus vite et plus fort. Le diaphragme travaille davantage, et l’adrénaline ouvre les bronches.', ['Poumons|+|respirent plus','Diaphragme|+|descend plus','Glandes surrénales|+|adrénaline'], T, 8, 120),
E('Le sang change de route', '', 'Au repos, les muscles reçoivent environ 20 % du sang. Dans un effort maximal, ils en prennent jusqu’à 80 %. Le ventre et les reins en reçoivent bien moins.', ['Muscles des jambes|+|se gorgent de sang','Cœur|+|pompe à fond','Intestin|-|en pause','Reins|-|au ralenti'], C, 9, 150),
E('Le carburant', '', 'Les muscles brûlent leur propre sucre, et le foie en envoie dans le sang. Quand l’effort dure, les graisses prennent une part plus grande.', ['Foie|+|envoie du sucre','Muscles des jambes|+|brûlent','Cœur|+|bat vite'], C, 8, 150),
E('La chaleur', '', 'Les muscles chauffent beaucoup. Le cerveau envoie du sang vers la peau et te fait transpirer. Pense à boire, surtout s’il fait chaud.', ['Peau|+|transpire','Hypothalamus|+|surveille','Cœur|+|bat vite'], C, 8, 150),
E('Après', 'Quelques minutes, puis des heures', 'Le cœur se calme et les muscles se réparent. Douleur dans la poitrine ou malaise pendant l’effort : arrête tout et appelle le 15.', ['Nerf vague|+|calme le jeu','Cœur|-|ralentit','Muscles des jambes|+|se réparent'], C, 9, 80)]),
dict(k='peur', n='Tu as peur', s='De l’alarme au retour au calme', i='peur', e=[
E('L’alarme', 'Moins d’une seconde', 'Un bruit, une ombre. L’amygdale, au fond du cerveau, sonne l’alarme avant même que tu aies compris ce que c’est.', ['Amygdale|+|donne l’alerte','Yeux|+|pupilles ouvertes'], H, 8, 80),
E('Le signal part', 'Quelques secondes', 'L’hypothalamus prévient tout le corps par les nerfs. Les glandes surrénales, posées sur les reins, lâchent l’adrénaline.', ['Hypothalamus|+|relaie','Nerfs de l’alerte|+|transmettent','Glandes surrénales|+|adrénaline'], HT, 8, 105),
E('Prêt à fuir', '', 'Ton cœur cogne, tu respires vite et tes muscles se tendent. C’est pour ça que tu peux trembler.', ['Cœur|+|cogne','Poumons|+|respirent vite','Muscles|+|se tendent'], C, 8, 130),
E('Le ventre se ferme', '', 'La digestion attend, d’où la boule au ventre. La peau reçoit moins de sang : tu pâlis et tes mains sont froides.', ['Estomac|-|en pause','Intestin|-|en pause','Peau|-|pâle et froide'], C, 8, 125),
E('La deuxième vague', 'Quelques minutes', 'Si le danger dure, l’hypophyse réclame du cortisol. Le foie libère du sucre pour tenir plus longtemps.', ['Hypophyse|+|relance','Glandes surrénales|+|cortisol','Foie|+|envoie du sucre'], HT, 8, 110),
E('Le calme revient', '', 'Le nerf vague sert de frein. Souffler lentement et longtemps l’aide. Si l’alarme sonne souvent sans raison, parles-en à un médecin.', ['Nerf vague|+|freine','Cœur|-|se calme','Poumons|-|se calment'], T, 9, 70)]),
dict(k='alcool', n='Tu bois de l’alcool', s='Du premier verre au lendemain', i='verre', e=[
E('Le verre descend', 'Quelques minutes', 'Une petite partie passe dans le sang par l’estomac, le reste par l’intestin. À jeun, ça va plus vite.', ['Estomac|!|irrité','Intestin|+|laisse passer'], T, 8, 72),
E('Le cerveau se relâche', 'Pic vers 30 à 45 min à jeun, 1 h en mangeant', 'L’avant du cerveau freine moins. On se sent à l’aise, on parle plus, et on prend des risques qu’on ne prendrait pas.', ['Avant du cerveau|-|freine moins'], H, 8, 78),
E('L’équilibre', '', 'Les gestes sont moins précis et les réflexes plus lents. Ne conduis pas, même si tu te sens bien.', ['Cervelet|-|perd l’équilibre','Yeux|-|voient moins bien','Zone du mouvement|-|réagit moins vite'], H, 8, 80),
E('La vessie', '', 'Le cerveau libère moins d’une hormone qui dit aux reins de garder l’eau. Tu urines plus et tu te déshydrates.', ['Hypophyse|-|laisse filer l’eau','Reins|+|font plus d’urine','Vessie|+|se remplit'], M, 8, 80),
E('Le foie au travail', '0,10 à 0,15 g par litre et par heure', 'Il élimine presque tout, à son rythme. Ni le café, ni la douche froide, ni le sport ne l’accélèrent.', ['Foie|!|surchargé'], T, 8, 76),
E('Quand c’est trop', 'Urgence', 'Une personne qu’on n’arrive pas à réveiller peut s’étouffer ou arrêter de respirer. Mets-la sur le côté, reste avec elle, appelle le 15 ou le 112.', ['Tronc cérébral|!|respiration en danger','Cerveau|-|s’éteint','Poumons|!|risque d’étouffement'], HT, 10, 60),
E('Avec les années', '', 'Boire souvent abîme le foie, le cœur et le cerveau, et augmente le risque de plusieurs cancers. Pour en parler : 0 980 980 930.', ['Foie|!|s’abîme','Cœur|!|fatigue','Cerveau|!|mémoire'], M, 9, 75)]),
dict(k='fumer', n='Tu fumes', s='De la première bouffée à l’arrêt', i='clope', e=[
E('La fumée entre', 'Tout de suite', 'Elle irrite les bronches et abîme les petits cils qui les nettoient. Tu tousses pour faire le travail à leur place.', ['Bronches|!|irritées','Poumons|!|encrassés'], T, 8, 72),
E('La nicotine', 'Quelques secondes', 'Par les poumons, elle arrive très vite au cerveau et donne un petit plaisir. Il retombe vite, et le manque commence.', ['Cerveau|+|plaisir, puis manque'], H, 8, 80),
E('Le cœur force', '', 'La nicotine fait battre le cœur plus vite et serre les artères. La tension monte à chaque cigarette.', ['Cœur|!|bat plus vite','Artères|!|se serrent','Glandes surrénales|+|adrénaline'], C, 8, 95),
E('Moins d’oxygène', '', 'Le monoxyde de carbone de la fumée prend la place de l’oxygène dans le sang. On s’essouffle plus vite.', ['Poumons|!|prennent moins d’air','Muscles|-|manquent d’oxygène','Cœur|!|compense'], C, 8, 92),
E('Avec les années', '', 'Cancer du poumon, infarctus, bronches bouchées. Même la vessie est touchée, car des produits toxiques sortent dans l’urine.', ['Poumons|!|s’abîment','Artères|!|se bouchent','Cœur|!|en danger','Vessie|!|risque de cancer'], C, 9, 85),
E('Si tu arrêtes', '20 minutes, 8 heures, 1 an', 'Le cœur se calme en 20 minutes. Le monoxyde de carbone baisse de moitié en 8 heures. En un an, le risque d’infarctus aussi. Aide gratuite : 39 89.', ['Cœur|-|se calme','Bronches|+|se nettoient','Poumons|+|respirent mieux'], T, 10, 68)]),
dict(k='dormir', n='Tu dors', s='De l’endormissement au réveil', i='lune', e=[
E('L’endormissement', 'Souvent moins de 20 minutes', 'La glande pinéale libère la mélatonine, qui annonce la nuit. La chaleur du corps part par les mains et les pieds.', ['Glande pinéale|+|mélatonine','Hypothalamus|+|horloge','Peau|+|laisse sortir la chaleur'], HT, 8, 62),
E('Le sommeil léger', '', 'Le cœur et la respiration ralentissent, les muscles se relâchent. Un bruit suffit encore à te réveiller.', ['Cœur|-|ralentit','Poumons|-|ralentissent','Muscles|-|se relâchent'], C, 8, 55),
E('Le sommeil profond', 'Surtout en début de nuit', 'Le cerveau passe en ondes lentes. L’hypophyse libère l’hormone de croissance, qui sert aussi à réparer le corps.', ['Cerveau|-|ondes lentes','Hypophyse|+|hormone de croissance','Muscles|+|se réparent'], C, 8, 50),
E('Les rêves', 'Surtout en fin de nuit', 'En sommeil paradoxal, le cerveau est presque aussi actif que réveillé. Les yeux bougent, mais les muscles sont bloqués pour que tu ne vives pas ton rêve.', ['Cerveau|+|rêve','Yeux|+|bougent','Muscles|-|bloqués'], C, 9, 65),
E('La mémoire', 'Un cycle : environ 1 h 30', 'Les cycles se répètent 4 à 6 fois. Pendant ce temps, l’hippocampe et le cortex trient et rangent les souvenirs du jour.', ['Hippocampe|+|trie','Cerveau|+|range'], H, 8, 55),
E('Le réveil', '', 'Le cortisol monte avant même le réveil, avec la température. Le cœur repart, et la vessie est pleine.', ['Glandes surrénales|+|cortisol','Cœur|+|repart','Vessie|+|pleine'], M, 8, 72)]),
dict(k='fievre', n='Tu as de la fièvre', s='Pourquoi tu as froid en étant chaud', i='therm', e=[
E('L’intrus', '', 'Un virus ou une bactérie entre. Les globules blancs le repèrent et donnent l’alerte. Des ganglions peuvent gonfler.', ['Ganglions|+|se battent','Rate|+|trie le sang'], C, 8, 70),
E('Le thermostat monte', '', 'L’alerte arrive à l’hypothalamus. Il règle la température plus haut, par exemple sur 39 au lieu de 37.', ['Hypothalamus|+|règle plus haut'], H, 8, 76),
E('Les frissons', 'La fièvre monte', 'Le corps se croit trop froid. Les muscles tremblent pour chauffer, la peau garde la chaleur. Tu grelottes alors que tu es brûlant.', ['Muscles|+|tremblent','Peau|-|se ferme'], C, 8, 90),
E('Le plateau', '', 'La chaleur aide les défenses et gêne les microbes. Le cœur bat plus vite, tu respires plus, et tu te sens à plat.', ['Cœur|+|bat plus vite','Poumons|+|respirent plus','Cerveau|-|fatigué','Ganglions|+|se battent'], C, 8, 98),
E('La sueur', 'La fièvre baisse', 'Le thermostat redescend. La peau s’ouvre et tu transpires pour perdre la chaleur en trop. Bois régulièrement.', ['Peau|+|transpire','Hypothalamus|-|redescend','Cœur|-|se calme'], C, 8, 80),
E('Quand s’inquiéter', 'Urgence', 'Nuque raide, confusion, taches rouges ou violettes, gêne pour respirer : appelle le 15 ou le 112. Bébé de moins de 3 mois : consulte tout de suite. Plus de 3 jours : vois un médecin.', ['Cerveau|!|confusion','Poumons|!|gêne','Peau|!|taches'], C, 11, 95)])]
for l in L.values():
    for n in l: assert n in N, n
for q in Q:
    for e in q['e']:
        for x in e['x']: assert x[0] in L and x[1] in '+-!', x
json.dump(dict(l=L, q=Q), open(os.path.join(W, 'quand.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('quand.json', sum(len(q['e']) for q in Q), 'étapes')
