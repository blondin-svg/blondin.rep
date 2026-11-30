CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 PREVIEW — BATOCERA 44 / LABWC

Prototype temporaire. Ne remplace pas V1.0, ne crée aucun service,
ne modifie aucun fichier système, thème ou exécutable.
V1.0 reste active. L'installation permanente de V1.1 n'est pas disponible.

--check : tests simulés V1.0, détection HID clavier/souris via udev,
liste des fenêtres Wayland, vérification des bibliothèques et écrans.
--preview-overlay --app-id IDENTIFIANT [--monitor INDEX] [--left 240] [--bottom 12]
Aperçu de 20 secondes, uniquement si EmulationStation est active.
Ferme l'aperçu si le focus quitte ES. Aucun focus clavier et région
d'entrée vide / passage souris. Le placement est provisoire.
L'écran de plus grande surface est choisi par défaut si non ambigu.
La lecture HID est ponctuelle pendant l'aperçu, pas encore une
actualisation permanente. Aucun périphérique fictif.

Télécharger et lancer --check :
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1-PREVIEW/correctif-batterie-bluetooth-v1.1-preview.py -o /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview.py
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview.py --check

Communiquer la sortie avant de lancer l'aperçu.
Tests locaux non exécutés : accès raw.githubusercontent.com indisponible
dans l'environnement de création. Compatibilité graphique réelle à vérifier.
