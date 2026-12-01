CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.3 — Batocera 44 / Wayland labwc

Version autonome complète, un seul service batterie_bluetooth_blondin.
Mise à niveau V1.2 sans désinstallation. Conservation du mode et
du réglage de focus. Aucun changement de l'exécutable EmulationStation.

AFFICHAGE
Clavier + souris : zone indépendante près de l'horloge.
Manettes : bas gauche en mode couleurs Fanartstar-custom, ou
indicateurs natifs du thème en mode natif.
Les processus de dessin restent sous le même service.
Détection dynamique SDL et actualisation batteries conservées.
Seuils : vert 51–100 %, orange 21–50 %, rouge 0–20 %.
Le focus automatique V1.2 est conservé sans changement.

POSITION DE L'HORLOGE
Lecture de ThemeSet (es_settings.cfg, puis theme.set en secours).
Recherche d'un bloc clock simple dans une vue screen de screen.xml
ou theme.xml : pos, size et origin numériques.
Le rendu réel peut dépendre de variantes, includes, conteneurs,
alignements de texte ou options d'horloge. Pas de résolution
exhaustive de ces cas. Si ambigu, marge droite max(3,5 % largeur,
10 % hauteur) et marge haute 0,9 % hauteur.
Les dimensions sont relatives à la résolution de l'écran choisi.
Aucune modification de l'horloge du thème.
Réglage manuel persistant : --clock-position DROITE HAUT
Les deux valeurs sont des pourcentages de l'écran, de 0 à 90.
Exemple 5 1 = marge droite 5 %, marge haute 1 %.
Plus la marge droite augmente, plus le bloc se déplace à gauche.
--clock-auto : retour au calcul automatique.
Le réglage redémarre la surcouche, pas EmulationStation.

AUTRES THÈMES
Pas de modification XML des thèmes inconnus. Le mode effectif
devient natif pour les manettes afin d'éviter les doublons.
Les pourcentages clavier/souris restent colorés.
Le thème Fanartstar-custom conserve les modifications réversibles
existantes de V1.2. Si le thème actif ne peut être identifié sur
une installation déjà personnalisée, la mise à niveau est refusée.
En changeant de thème, le superviseur réévalue le mode effectif.
Sur un autre thème, les couleurs des manettes ne sont pas garanties.
Au retour sur Fanartstar-custom le mode effectif suit le XML existant ;
utiliser --mode-couleurs ou --mode-natif si nécessaire.

1. CONTRÔLE (sans installation)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.3/install-correctif-batterie-bluetooth-v1.3.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py --check

2. INSTALLATION / MISE À NIVEAU
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py --install
Puis redémarrer complètement Batocera, sans jeu en cours : reboot

3. ÉTAT ET JOURNAL
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py --status
tail -n 60 /userdata/system/blondin-batterie-bluetooth/overlay.log

4. RÉGLAGE DE LA POSITION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py --clock-position 5 1
Retour automatique : --clock-auto

5. MODES ET FOCUS
--mode-natif / --mode-couleurs (redémarrer ES après modification)
--focus-off / --focus-on (autorisation au prochain démarrage)

6. DÉSINSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.3.py --uninstall
batocera-es-swissknife --restart
Restaure le thème Fanartstar-custom original si la sauvegarde existe
et si le fichier n'a pas été modifié extérieurement.

Tests simulés intégrés. Non exécutés avant publication.
Position réelle, détection du thème et double surcouche à valider
sur le Mini-PC, puis Steam Deck et autres thèmes.
