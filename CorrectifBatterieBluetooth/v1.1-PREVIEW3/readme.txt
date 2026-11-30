CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 PREVIEW 3 — Batocera 44 / labwc

Prototype autonome non persistant. V1.0 inchangée.
- Délai HID++ 1,5 s par requête, validé lors du diagnostic MX Keys S.
- Recherche automatique des slots Bolt, aucune adresse codée en dur.
- Priorité aux données Linux uevent, repli sur fichiers sysfs.
- G502 X PLUS et MX Keys S identifiés par modèle exact.
- Les autres périphériques restent classés par propriétés udev.
- Exclusion de la batterie interne, des périphériques signalés absents
  ou hors ligne, aucune valeur inventée.
- Tests simulés HID, Bolt et manettes conservés.

VÉRIFICATION (clavier réveillé, récepteur Bolt connecté)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1-PREVIEW3/correctif-batterie-bluetooth-v1.1-preview3.py -o /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview3.py
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview3.py --check

APERÇU GRAPHIQUE (uniquement si les deux batteries sont détectées)
EmulationStation doit être active : Alt+Tab si nécessaire.
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview3.py --preview-overlay --app-id emulationstation --monitor 0
Durée 20 secondes, fermeture si perte du focus. Ctrl+C en SSH pour arrêter.
Position provisoire bas gauche, réglable avec --left et --bottom.
L'aperçu ne modifie pas les manettes ni l'affichage natif.
Ne pas lancer de jeu durant ce test.

Aucun service ou fichier système modifié. Lecture HID++ sans changement
d'appairage. La V1.1 définitive et l'actualisation continue ne sont pas
encore disponibles. Tests simulés inclus, non exécutés avant publication ;
validation sur Batocera nécessaire.
