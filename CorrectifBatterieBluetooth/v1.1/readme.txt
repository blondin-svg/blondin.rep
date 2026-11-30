CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 — Batocera 44 / labwc — Fanartstar-custom

Installation autonome, indépendante du Gestionnaire Batocera.
Un seul service batterie_bluetooth_blondin, mise à niveau V1.0.
Conserve le correctif batocera-padsinfo, le thème agrandi PREVIEW 5,
la détection MX Keys S Bolt/Bluetooth et G502 X PLUS.
Aucun appairage modifié, aucun exécutable système modifié.

MODES
natif (par défaut) : icônes et animation natives des manettes conservées,
pourcentages des manettes natifs (blancs). Clavier et souris colorés.
Leur position s'adapte au nombre de contrôleurs SDL, selon une
estimation de la largeur du rendu natif.
couleurs : tous les pourcentages colorés, rangée unique reconstruite.
Les indicateurs natifs controllerActivity sont masqués par le thème :
pas d'animation native d'appui, pas d'icône lightgun/volant native.
Une manette SDL sans niveau valide reste représentée sans pourcentage.
Les autres indicateurs natifs éventuellement inclus dans ce bloc
sont aussi masqués. En cas d'échec de la surcouche, revenir en mode natif.

51–100 % vert ; 21–50 % orange ; 0–20 % rouge. Icônes blanches.
Détection SDL répétée environ toutes les 2 secondes hors lecture,
batteries relues environ toutes les 60 secondes ; délais variables.
La surcouche attend le focus ES, se ferme lorsqu'il est perdu.
Elle ne demande aucun focus ni grab. Pas de redémarrage forcé.
Écran de plus grande surface choisi si non ambigu.
La taille, l'alignement, la reconnexion et le masquage en jeu
restent à valider sur matériel réel.

1. TÉLÉCHARGEMENT ET CONTRÔLE (sans installation)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1/install-correctif-batterie-bluetooth-v1.1.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --check

2. INSTALLATION OU MISE À NIVEAU
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --install
batocera-es-swissknife --restart
Ne pas redémarrer ES si un jeu est en cours.

3. MODE TOUS LES POURCENTAGES COLORÉS
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --mode-couleurs
batocera-es-swissknife --restart

4. RETOUR AU MODE NATIF
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --mode-natif
batocera-es-swissknife --restart

5. ÉTAT
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --status
Journal : /userdata/system/blondin-batterie-bluetooth/overlay.log

6. DÉSINSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.1.py --uninstall
batocera-es-swissknife --restart
Le thème d'origine est restauré depuis la sauvegarde PREVIEW 5,
si aucun autre changement n'a été apporté au fichier depuis.
Le correctif natif et la surcouche sont supprimés.
Sauvegarde : /userdata/system/blondin-batterie-preview5/screen.xml.original

Tests simulés intégrés, non exécutés avant publication (accès réseau
au dépôt impossible depuis le conteneur de test).
La V1.1 permanente n'a pas encore été validée sur Batocera.
