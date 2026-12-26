# Atlas du corps

Atlas 3D du corps humain, en français : appli Android et site web, à partir du même dossier `www`.

## Publier une mise à jour

1. Modifie les fichiers dans `www`.
2. Augmente `version` dans `release.json` (par exemple `1.0.1`).
3. `git push` : GitHub Pages met en ligne la nouvelle version.

Les applis installées la téléchargent toutes seules à l'ouverture (seulement les fichiers changés, vérifiés par empreinte). Elle s'installe sans clic : quand l'appli passe en arrière-plan, ou après 20 s sans toucher l'écran, puis l'atlas revient là où il était.

## Quand faut-il un nouvel APK ?

Seulement si le dossier `android` change. Augmente alors `versionCode` dans `android/AndroidManifest.xml`, `apkMin` et `version` dans `release.json`, puis lance `./android/build.sh --apk`. Sinon, `./android/build.sh` tout court suffit : il ne refait pas l'APK, pour ne pas alourdir le dépôt. L'appli propose « Installer » et le nouvel APK s'installe par-dessus l'ancien, sans désinstaller.

La clé de signature (`android/signature/`) n'est pas dans le dépôt. Sans elle, impossible de publier un APK qui remplace l'ancien : garde-la en lieu sûr.

## Sources et licences

- Corps principal : [Z-Anatomy](https://github.com/LluisV/Z-Anatomy) (Gauthier Kervyn, Lluís Vinent), dérivé de BodyParts3D (DBCLS), CC BY-SA 4.0.
- Femme, nerfs, muscles, os (sauf le bassin) et vaisseaux : modèle d'homme adapté par calcul (`www/forme.json`, grille de déplacements ajustée sur la peau, le bassin, la colonne et les organes du corps féminin).
- Femme, silhouette, bassin, seins, reproduction et grands organes : [bibliothèque 3D HuBMAP](https://hubmapconsortium.github.io/ccf/pages/ccf-3d-reference-library.html) (Browne et al.), CC BY 4.0.
- Personnes de l'accueil : visages d'après [ICT FaceKit](https://github.com/ICT-VGL/ICT-FaceKit) (MIT, © 2020 USC Institute for Creative Technologies), corps et teintes de peau MakeHuman (CC0), grain de peau (`www/grain.json`) d'après « Infinite, 3D Head Scan » de Lee Perry-Smith (CC BY 3.0, modifié).
- Modèles adaptés (fichiers `www/*.json`) : CC BY-SA 4.0. three.js : MIT. Polices Alegreya et Alegreya Sans : OFL.

Outil pour apprendre, pas un document médical.
