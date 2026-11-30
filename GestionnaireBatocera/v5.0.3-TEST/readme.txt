GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.0.3 TEST — Batocera 44
Installateur complet autonome basé sur V5.0.2 TEST.

NOUVEAUTÉS
- Le tri constructeur/date seul conserve le bloc Arcade, son ordre,
  son ancre et les systèmes de chaque côté. Un constructeur peut être
  présent des deux côtés si nécessaire pour conserver la position.
- Tri natif ES actif : refus explicite avant application. Dans les
  réglages ES, choisir Trier les systèmes = NON.
- Ajouter un système : uniquement systèmes visibles avec jeux visibles,
  d'après l'API locale ES, non déjà présents dans le bloc.
  Si l'API est indisponible, message d'erreur plutôt qu'une liste complète.
- Ajouter / déplacer : choix direct du numéro de position.
  FinalBurn Neo reste verrouillé à la première place.
- Aperçu Arcade seul ou ordre complet des systèmes utilisés.
  Dans Ports, molette sur le rapport, gauche/droite pour tourner les pages.
  Les actions restent accessibles sous le rapport. En SSH : affichage texte.
- Quiver et associations de V5.0.2 conservés.
- Les préférences Arcade déjà enregistrées sont conservées.

BOUTON B
Le menu natif Aller au constructeur dépend du mode de tri dans le code
compilé d'EmulationStation. Aucun correctif binaire installé.
Le nouveau menu Navigation rapide donne cette information.
Le rétablissement de B avec tri NON reste non réalisé. Ne pas activer
le tri natif pour contourner ce problème, car il écraserait l'ordre choisi.

INSTALLATION (SSH ROOT, gestionnaire fermé)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.0.3-TEST/install-gestionnaire-v5.0.3-TEST-COMPLET.py -o /userdata/saves/Installscripts/install-gestionnaire-v5.0.3-TEST-COMPLET.py
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.3-TEST-COMPLET.py --check

Le contrôle construit les modules, vérifie leur syntaxe et exécute des
tests sur une configuration temporaire et une API locale simulée :
filtrage, ajout, déplacement, verrou FBNeo, refus tri natif actif,
aperçu Arcade et conservation du bloc au tri constructeur.
Si et seulement si le contrôle réussit :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.3-TEST-COMPLET.py

Installation hors ligne : copier le même fichier .py dans Installscripts.
Le kit ne nécessite pas V5.0.2 préinstallée.
Empreinte Git du fichier : c426646de2fe21e2dc31c6eff5113bd133a60356
La version permanente reste V5.0.1.
Ni les tests automatiques ni l'installation réelle n'ont été exécutés
sur Batocera par l'auteur avant publication : version candidate TEST.

TESTS RÉELS
1. Régler Trier les systèmes sur NON dans ES.
2. Personnaliser le bloc Arcade : ajouter Atomiswave, choisir sa position.
3. Prévisualiser, tester la molette et gauche/droite, puis appliquer.
4. Redémarrer EmulationStation et vérifier l'ordre.
5. Classer les autres systèmes, appliquer et redémarrer ES.
6. Vérifier que le bloc n'a pas changé.
7. Vérifier les associations Quiver existantes et les jeux natifs.
