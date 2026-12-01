CORRECTIF BATTERIE BLUETOOTH - BLONDIN EDITION - V1.5.2
Batocera 44 - version autonome

NOUVEAUTÉ
Correction du double affichage observé lors d'une mise à jour V1.5.1.
Recherche ciblée des processus Python du helper installé.
Arrêt du gestionnaire puis des surcouches résiduelles, avec contrôle
de leur identité et arrêt forcé uniquement si nécessaire.
Le PID du gestionnaire n'est plus l'unique moyen de retrouver les
surcouches. Les proxies batterie/lancement et autres scripts ne
sont pas ciblés par ce nettoyage.
Verrous exclusifs conservés pendant la vie du gestionnaire et de
chaque zone (manettes, périphériques).
Protection Linux contre la mort du parent pour les nouvelles zones.
Si un processus ne peut pas être arrêté, le redémarrage est annulé
plutôt que de superposer de nouvelles fenêtres.
Aucun changement des batteries, couleurs, taille, ancrages,
animations ou de l'ordre des joueurs.

INSTALLATION (jeu arrêté)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.5.2/install-correctif-batterie-bluetooth-v1.5.2.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --check
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --install

DIAGNOSTIC
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --overlay-status
Résultat attendu : Unicité surcouches : OK.
En mode couleurs sur ES actif : un worker et au plus une zone
peripheriques et une zone manettes. Les zones peuvent être absentes
hors ES, en mode natif ou lorsque leur affichage est désactivé.
--status contient également ce diagnostic.

Tests intégrés : identification exacte, exclusion des autres scripts,
simulation d'orphelin et verrou exclusif.
La validation matérielle et des mises à jour successives reste requise.

FONCTIONNALITÉS HÉRITÉES
CORRECTIF BATTERIE BLUETOOTH - BLONDIN EDITION - V1.5.1
Batocera 44 - version autonome

NOUVEAUTÉ
Les valeurs numériques du pilote Linux sont prioritaires, puis les
pourcentages BlueZ associés par identité Bluetooth unique.
Si seul CAPACITY_LEVEL est disponible, affiche une estimation :
Full ~100%, High ~75%, Normal ~50%, Low ~25%, Critical ~5%.
Ces valeurs ne sont pas des mesures exactes.
Deux Pro Controller identiques sont associés à leurs chemins matériels.
À défaut, conserve la valeur Batocera (précision non vérifiée).
Le symbole ~ n'apparaît que pour les paliers explicitement identifiés.
Le XML natif conserve des pourcentages numériques ; les métadonnées
sont réservées à l'option interne de lecture de la surcouche.
Rafraîchissement toutes les 60 secondes et lors d'une connexion.
Taille, ancrages, activité et gestion des joueurs conservés.
Espacement horizontal adapté aux valeurs longues afin d'éviter
que le symbole ~ ou 100% soit coupé.
Tests intégrés ; validation matérielle requise.

DIAGNOSTIC
batocera-padsinfo --blondin-overlay-battery
Affiche les attributs blondin_approx et blondin_source si disponibles.

DOCUMENTATION V1.5 (commandes actualisées)
CORRECTIF BATTERIE BLUETOOTH - BLONDIN EDITION - V1.5
Batocera 44 - Mini-PC / Steam Deck (validation matérielle à effectuer)

NOUVEAUTÉ
En mode automatique, mémorise l'ordre de connexion observé des
manettes SDL et réattribue les groupes complets -pN... avant le lancement.
Suivi toutes les secondes environ, y compris hors d'EmulationStation.
Les connexions déjà présentes au démarrage ou détectées ensemble
sont ordonnées selon les indices SDL, pas selon une chronologie garantie.
Le contrôleur intégré du Steam Deck peut être présent dès le démarrage.
Déconnexion/reconnexion : nouvel ordre au prochain lancement, pas en jeu.
Si une attribution manuelle INPUT PnPATH/GUID/NAME est présente, ou si
les paramètres sont ambigus, les arguments du lanceur restent inchangés.
En mode couleurs, les icônes suivent l'ordre automatique observé.
En mode manuel, l'ordre réel n'est affiché que si le dernier lancement
correspond aux réglages et aux mêmes contrôleurs ; sinon ordre SDL.
En mode natif, les icônes restent gérées par EmulationStation.
Montage bind temporaire de /usr/bin/batocera-launch ; original copié
dans /run, aucun batocera-save-overlay, aucun changement de es_settings.
Aucun service supplémentaire.

INSTALLATION (jeu arrêté)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.5.2/install-correctif-batterie-bluetooth-v1.5.2.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --check
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --install

COMMANDES (jeu arrêté)
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --players-status
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --players-off
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --players-on
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --status
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --uninstall
tail -n 40 /userdata/system/blondin-batterie-bluetooth/players.log

--players-off conserve batteries, animations et positionnement,
mais restaure le lanceur natif. --players-on réactive l'ordre.
Tests intégrés via --self-test et --check ; tests sur Batocera requis.

FONCTIONNALITÉS HÉRITÉES
CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.4 — Batocera 44 / Wayland labwc

Version complète autonome. Mise à niveau V1.2 / V1.3 / V1.3.1 / V1.3.2 / V1.3.3.
Un seul service batterie_bluetooth_blondin, focus V1.2 conservé.
Manettes en bas à gauche (mode couleurs sur Fanartstar-custom).
Clavier et souris à gauche de l'horloge réelle, en bas à droite
sur Fanartstar-custom. Aucune modification du bloc horloge.

NOUVEAUTÉ V1.4
Activité individuelle des manettes en mode couleurs : blanc au repos,
bleu/violet sur appui ou relâchement, rose sur Hotkey identifié.
La couleur de batterie ne change pas pendant l'activité.
Impulsion de 150 ms. Lecture SDL2 non exclusive, secours evdev
sur les chemins des manettes reconnues (sans distinction Hotkey).
Hotkey distingué uniquement si le nom et GUID SDL correspondent
sans ambiguïté au mappage bouton/chapeau de es_input.cfg.
Les appuis très brefs peuvent échapper à la lecture SDL toutes
les 25 ms. Aucun blocage volontaire ni injection de commandes.
Respect des options ES ShowControllerActivity et ShowControllerBattery.
Désactiver l'activité masque les manettes ; désactiver la batterie
masque leurs pourcentages. Clavier/souris indépendants.
En mode natif l'activité reste gérée par EmulationStation.
Les tests matériels de détection et d'animation restent à effectuer.

AJUSTEMENT V1.3.3 CONSERVÉ
Icônes et pourcentages des deux surcouches agrandis de 10 %.
Ancrages horizontaux conservés ; la largeur de chaque rangée
augmente avec son contenu. Compensation verticale pour conserver
le centre de la rangée à un pixel près, dans les limites écran.
Les icônes natives et l'horloge ne sont pas agrandies.

AJUSTEMENT V1.3.2 CONSERVÉ
Décalage vertical automatique vers le bas : 5 px à 1440p,
4 px à 1080p, 3 px à 800p, 2 px à 720p. Limité au bord
inférieur de l'écran. Les deux zones dessinées par le correctif
sont concernées, sans modifier la taille ni l'espacement horizontal.
Les manettes natives et les réglages manuels restent inchangés.

CORRECTION HORLOGE (héritée de V1.3.1)
Lecture des deux blocs text name="clock" de la vue screen :
ifHelpPrompts=false : pos 0.94 0.975
ifHelpPrompts=true : pos 0.94 0.973
Lecture de ShowHelpPrompts et subset.horlogetaille.
Prise en charge des quatre tailles de police (0.012, 0.015,
0.019, 0.024) et du mode 12h/24h.
Sans size explicite, le calcul reprend la zone par défaut de
l'horloge ES (5 % de la largeur, hauteur automatique).
Largeur du texte et hauteur de ligne estimées, pas mesurées
sur l'écran. Ajustement visuel possible.
Ancrage Wayland bas droite si l'horloge est dans la moitié basse.
Les autres thèmes simples restent pris en charge ; en cas
d'ambiguïté, position de secours en bas à droite.
Le mode manuel antérieur est conservé. Utiliser --clock-auto
pour retrouver le nouveau calcul.

1. CONTRÔLE (lecture seule)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.5.2/install-correctif-batterie-bluetooth-v1.5.2.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --check
Le diagnostic indique la marge droite, la coordonnée haute en
pixels et la source XML ou secours. Tests simulés Fanartstar inclus.

2. MISE À NIVEAU
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --install
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --clock-auto
Pas de redémarrage obligatoire pour le déplacement. Tester
ensuite un redémarrage complet pour confirmer le focus.

3. RÉGLAGE FACULTATIF
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --clock-position 3.5 97
Les valeurs sont des marges depuis la droite et le haut en %.
Augmenter la marge droite déplace les icônes à gauche.
Augmenter la marge haute déplace les icônes vers le bas.
Si la zone ne tient plus sur l'écran, calcul automatique de secours.
--clock-auto revient au calcul automatique.
Ce réglage redémarre la surcouche uniquement.

4. ÉTAT
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --status
tail -n 60 /userdata/system/blondin-batterie-bluetooth/overlay.log

5. MODES ET FOCUS
--mode-natif / --mode-couleurs (redémarrer ES si thème modifié)
--focus-off / --focus-on
Autres thèmes : manettes natives, clavier et souris colorés.
La lecture des variantes complexes n'est pas exhaustive.

6. DÉSINSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.5.2.py --uninstall
batocera-es-swissknife --restart

Tests simulés intégrés mais non exécutés avant publication
(accès au dépôt impossible depuis le conteneur Python).
Rendu graphique et alignement exact à valider sur Batocera.
