CORRECTIF BATTERIE BLUETOOTH - BLONDIN EDITION
V1.5.4 TEST - Batocera 44 uniquement

Base V1.5.3 TEST : géométrie Sinden et alignement horloge validés
sur le Mini-PC. Correctif indépendant du Gestionnaire V5.4.1.
Conserve les calculs de position, taille +10 %, couleurs,
activité et lecture des batteries, ordre des manettes.

V1.5.4 : surcouches persistantes. Déplacement des marges GTK
Layer Shell sans recréer les processus lors du changement de
bordure. État de bordure partagé, activation immédiate et
stabilisation pendant 2 secondes pour les autres changements.
Hors focus ES, masquage dès le contrôle négatif, processus et
dernières données conservés ; réaffichage au retour du focus.
Une perte momentanée de focus peut donc encore entraîner un
masquage bref : aucune exception autorisant l'affichage en jeu.
Les changements de thème, mode ou options de batterie/activité
peuvent toujours nécessiter un redémarrage des surcouches.
Les lectures continuent selon les intervalles existants ; les
niveaux peuvent correspondre à la dernière lecture disponible
jusqu'au prochain rafraîchissement. Aucun changement de Sinden.
Journal horodaté des démarrages, arrêts, relances, masquages,
réaffichages et déplacements.

INSTALLATION SSH (fermer les jeux et le Gestionnaire, ES actif)
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.5.4/install-correctif-batterie-bluetooth-v1.5.4-TEST.py -o install-correctif-batterie-bluetooth-v1.5.4-TEST.py
python3 install-correctif-batterie-bluetooth-v1.5.4-TEST.py --check && python3 install-correctif-batterie-bluetooth-v1.5.4-TEST.py --install

INSTALLATION LOCALE
Copier le Python dans /userdata/saves/Installscripts puis
utiliser les deux commandes Python. Pas de désinstallation
préalable. Mode actuel conservé. Si le thème est déjà en
couleurs, aucun redémarrage d'ES nécessaire pour le placement.
Le Gestionnaire conserve sa V1.5.2 embarquée : ne pas
réinstaller le correctif depuis ses menus durant le test.

VALIDATION
Comparer les PID avant et après branchement/débranchement :
python3 /userdata/system/blondin-batterie-bluetooth/correctif.py --overlay-status
Journal :
tail -n 100 /userdata/system/blondin-batterie-bluetooth/overlay.log
Les tests de syntaxe et simulations ont réussi :
https://github.com/blondin-svg/blondin.rep/actions/runs/47268787657
La stabilité GTK/Wayland sur matériel réel reste à vérifier.

RETOUR V1.5.3 TEST
cd /userdata/saves/Installscripts
python3 install-correctif-batterie-bluetooth-v1.5.3-TEST.py --check &&
python3 install-correctif-batterie-bluetooth-v1.5.3-TEST.py --install
Ne pas utiliser --uninstall pour revenir à une version précédente.
