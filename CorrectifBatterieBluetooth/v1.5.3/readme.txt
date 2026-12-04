CORRECTIF BATTERIE BLUETOOTH - BLONDIN EDITION
V1.5.3 TEST - Batocera 44 uniquement

Base : V1.5.2 validée. Correctif indépendant du Gestionnaire V5.4.1.
Les deux surcouches personnalisées (manettes en mode couleurs,
clavier/souris) utilisent la même référence verticale : l'horloge
du thème. Position horizontale recalculée dans la zone utile.
Taille physique +10 %, couleurs, lecture des batteries, ordre
des manettes et protections de focus inchangés.

Bordure : détection des propriétés udev ID_INPUT_GUN et
ID_INPUT_GUN_NEED_BORDERS, lecture seule de batocera.conf.
Calcul basé sur Window::renderSindenBorders et Renderer::setScreenMargin
d'EmulationStation référencé par Batocera 44 (04b2a9e6cee66e1b89434b8a2cfa23d952875e53).
Modes normal/auto/hidden/gameonly/force, tailles thin/medium/big,
ratio automatique ou 4:3. Recalcul au cycle du worker (~3 s hors
délais de détection et d'affichage). Aucune modification du Sinden.
L'état est déduit de la configuration et des périphériques, non
mesuré sur l'image : l'économiseur d'écran et les situations
transitoires peuvent différer. Le placement de l'horloge reste
estimé à partir du XML du thème. Les indicateurs natifs d'ES
ne sont pas modifiés par ce changement de géométrie.

INSTALLATION SSH (laisser EmulationStation actif, fermer tout jeu
et le Gestionnaire) :
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.5.3/install-correctif-batterie-bluetooth-v1.5.3-TEST.py -o install-correctif-batterie-bluetooth-v1.5.3-TEST.py
python3 install-correctif-batterie-bluetooth-v1.5.3-TEST.py --check && python3 install-correctif-batterie-bluetooth-v1.5.3-TEST.py --install

INSTALLATION LOCALE : copier le fichier Python dans
/userdata/saves/Installscripts et utiliser les deux commandes Python.
Le mode actuel est conservé. Pour une V1.5.2 déjà en couleurs,
pas d'arrêt d'EmulationStation requis pour le nouveau placement.
Seules les surcouches du correctif sont relancées. En cas de
changement de mode, le rechargement du thème peut nécessiter un
redémarrage manuel d'EmulationStation.

DIAGNOSTIC (avec et sans bordure) :
python3 /userdata/system/blondin-batterie-bluetooth/correctif.py --border-status
python3 /userdata/system/blondin-batterie-bluetooth/correctif.py --overlay-status

RETOUR V1.5.2
cd /userdata/saves/Installscripts
python3 install-correctif-batterie-bluetooth-v1.5.2.py --check && python3 install-correctif-batterie-bluetooth-v1.5.2.py --install
Ne pas utiliser --uninstall pour revenir à la version précédente.
Pendant le test, ne pas réinstaller le Gestionnaire ni changer
le correctif depuis ses menus : son module embarqué reste V1.5.2.
Le dossier blondin-batterie-preview5 doit être conservé.

Tests de syntaxe et simulations :
https://github.com/blondin-svg/blondin.rep/actions/runs/47266731722
Les essais physiques avec le Sinden restent à effectuer.
