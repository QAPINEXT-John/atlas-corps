#!/usr/bin/env bash
# Compile l'APK sans Android Studio. Ubuntu/Debian : sudo apt install aapt dalvik-exchange zipalign apksigner libandroid-23-java default-jdk python3-pil
set -euo pipefail
# Sans option : prépare les données et version.json, sans toucher à l'APK (les applis installées se mettent à jour par le site).
# Avec --apk : fabrique aussi l'APK. À faire seulement si le dossier android change, car chaque APK enregistré alourdit le dépôt de 35 Mo.
cd "$(dirname "$0")"; python3 ../tools/fiches.py; python3 ../tools/release.py; [ "${1:-}" = "--apk" ] || { echo "Données prêtes, APK inchangé."; exit 0; }
python3 icones.py
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}; O=build; rm -rf $O; mkdir -p $O/classes $O/gen $O/dex $O/assets $O/stub
cp -r ../www $O/assets/www; rm -f $O/assets/www/Atlas.apk
aapt package -f -m -J $O/gen -M AndroidManifest.xml -S res -I "$JAR"
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath "$JAR" -d $O/stub $(find stub -name '*.java')
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath "$JAR" -cp $O/stub -d $O/classes $(find src $O/gen -name '*.java')
dalvik-exchange --dex --output=$O/dex/classes.dex $O/classes
aapt package -f -M AndroidManifest.xml -S res -A $O/assets -I "$JAR" -0 arsc -0 woff2 -F $O/brut.apk
(cd $O/dex && aapt add -k ../brut.apk classes.dex >/dev/null)
zipalign -f -p 4 $O/brut.apk $O/aligne.apk
apksigner sign --ks signature/atlas.jks --ks-key-alias atlas --ks-pass file:signature/mot-de-passe.txt --out Atlas.apk $O/aligne.apk
apksigner verify --verbose Atlas.apk | head -5; ls -lh Atlas.apk
