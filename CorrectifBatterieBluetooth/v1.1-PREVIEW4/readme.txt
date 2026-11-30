CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 PREVIEW 4 — Batocera 44 / labwc

Prototype autonome non persistant. V1.0 inchangée.
- Repli sur batocera-info pour les batteries nommées G502 X PLUS
  et MX Keys S lorsque la lecture sysfs directe ne suffit pas.
- Lecture Bolt 1,5 s conservée.
- Aperçu des manettes SDL, du clavier et de la souris en une seule ligne.
- Icônes de manettes redessinées plus grandes, fond transparent.
- Batterie inconnue : -- ; aucun pourcentage fictif.
- Lecture des blocs controllerActivity du thème Fanartstar-custom.

VÉRIFICATION (clavier réveillé, manettes connectées)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1-PREVIEW4/correctif-batterie-bluetooth-v1.1-preview4.py -o /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview4.py
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview4.py --check

APERÇU (EmulationStation active, Alt+Tab si nécessaire)
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview4.py --preview-overlay --app-id emulationstation --monitor 0
Durée 20 secondes. Rangée de comparaison à 50 px du bas de l'écran,
au-dessus des indicateurs natifs qui restent visibles. Ne pas lancer
de jeu durant le test. Ctrl+C pour arrêter.
--peripherals-only : aperçu clavier/souris uniquement.
--left et --bottom : marges en pixels.

Aucun changement des paramètres ni du thème. Les icônes natives ne
sont pas encore agrandies : le diagnostic controllerActivity permettra
de déterminer si leur taille peut être adaptée dans le thème, afin de
conserver leurs fonctions natives et éviter un doublon permanent.
L'intégration et l'actualisation permanentes restent à finaliser.
Tests simulés inclus, non exécutés avant publication.
