CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 PREVIEW 5 — Batocera 44 / labwc

V1.0 reste active et inchangée. Aucun nouveau service permanent.
Agrandissement réel des indicateurs de manettes dans Fanartstar-custom :
pos 0.004 0.975 -> 0.004 0.968
size 0.065 0.016 -> 0.090 0.023
itemSpacing inchangé. Animation native conservée.
Sauvegarde exacte de screen.xml :
/userdata/system/blondin-batterie-preview5/screen.xml.original
Modification refusée si les valeurs diffèrent des valeurs validées
ou si le thème a été modifié après la sauvegarde.

1. VÉRIFICATION (sans écriture système)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1-PREVIEW5/correctif-batterie-bluetooth-v1.1-preview5.py -o /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview5.py
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview5.py --check

2. AGRANDISSEMENT RÉEL (uniquement après vérification réussie)
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview5.py --apply-theme
batocera-es-swissknife --restart
Ne pas redémarrer ES si un jeu est en cours.

3. APERÇU COMPLÉMENTAIRE
EmulationStation active, Alt+Tab si nécessaire, manettes connectées.
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview5.py --preview-overlay --app-id emulationstation --monitor 0
Durée 20 secondes ; aucune seconde rangée de manettes.
Position estimée selon le nombre de manettes SDL et les batteries
exposées, pouvant différer du rendu réel du thème.
--left et --bottom permettent de régler les marges en pixels.
La position et les niveaux sont fixes pendant cet aperçu.
Ne pas lancer de jeu pendant ce test.
L'agrandissement du thème persiste après fermeture de l'aperçu.

4. RESTAURATION DU THÈME
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview5.py --restore-theme
batocera-es-swissknife --restart
Le fichier original est restauré à l'identique si aucun autre
changement n'a été apporté au thème depuis l'application.

Le programme ne modifie pas l'exécutable ES, les appairages ou V1.0.
Tests simulés inclus, non exécutés avant publication.
Positionnement et rendu à valider sur la machine. Actualisation
permanente et activation automatique de la surcouche non finalisées.
