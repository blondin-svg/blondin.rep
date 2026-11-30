GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.1 — version officielle — Batocera 44

Installateur complet autonome issu des versions V5.0.1 à V5.0.6.
Aucune version précédente nécessaire. Aucun logiciel supplémentaire.

NOUVEAUTÉS
Maintenance > Infos et diagnostics > Informations système.
BATTERIE / PÉRIPHÉRIQUES :
- Détection HID/Linux maintenue pour souris, clavier et manettes.
- Lecture Bluetooth complémentaire via bluetoothctl, en lecture seule.
- Recherche des appareils connectés, nom et pourcentage de batterie.
- Dédoublonnage par identifiant matériel lorsqu'il est disponible,
  sinon rapprochement prudent par nom identique unique.
- Mesure HID exacte prioritaire ; mesure Bluetooth préférée à une
  estimation HID. Appareils distincts de même modèle conservés.
- Les niveaux absents ne sont pas inventés.
- Jauges et couleurs inchangées ; batterie interne Steam Deck conservée.
- Actualisation à chaque ouverture et via Actualiser.
- Aucun réglage Bluetooth changé et aucun service supplémentaire.

LIMITES CONNUES
La vue constructeur native peut réorganiser le bloc Arcade.
Le bouton B natif d'EmulationStation avec tri NON reste non résolu.
Conserver le tri natif sur NON pour préserver l'ordre personnalisé.
Le niveau Bluetooth est celui communiqué par le périphérique ; une
valeur erronée du firmware ne peut pas être corrigée par le Gestionnaire.

INSTALLATION PERMANENTE (SSH root)
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh -o /tmp/install-gestionnaire.sh && bash /tmp/install-gestionnaire.sh

INSTALLATION VERSION LOCALE / HORS LIGNE
Fermer le Gestionnaire.
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.1/install-gestionnaire-v5.1-COMPLET.py -o /userdata/saves/Installscripts/install-gestionnaire-v5.1-COMPLET.py
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.1-COMPLET.py --check
Si le contrôle réussit :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.1-COMPLET.py

Le contrôle exécute les vérifications héritées (Arcade, manette, HID),
ainsi que des tests Bluetooth simulés : liste concaténée, appareils
déconnectés, doublons, estimation, manettes distinctes et absence de
Bluetooth. Il ne modifie aucun fichier persistant.
Version officielle nommée V5.1 à la demande de l'utilisateur ; la
vérification réelle sur Batocera reste à effectuer après publication.
Empreinte Git : e3f90dd5b3d673b64558a50a39dc6de11a72c8ba
Taille : 989264 octets.
