GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.0.2 TEST — Batocera 44 uniquement

Cette version candidate autonome embarque les composants officiels V5.0.1
et ajoute deux modules de personnalisation. L'installation réelle n'a
pas encore été validée sur Mini-PC ou Steam Deck.
Le lanceur permanent reste volontairement en V5.0.1.

NOUVEAUTÉS
- Quiver > Gérer les raccourcis : choisir un jeu puis un système,
  y compris un système personnalisé lorsque sa configuration est compatible.
- Jeux non associés, associations manuelles persistantes.
- Aucun renommage du profil .quiver original.
- Pour changer une destination déjà utilisée, retirer d'abord le raccourci
  depuis son ancien système. Oublier l'association ne supprime pas le jeu.
- TeknoParrot : branche de lancement dédiée aux .quiver, commande
  d'origine conservée pour les autres jeux. Test réel indispensable.
- Organisation des systèmes > Ordre des systèmes > Personnaliser le bloc Arcade :
  ajout, retrait, déplacement haut/bas, aperçu, application, remise à zéro.
- FinalBurn Neo reste premier et ancre du bloc.
- Le tri par constructeur/date exclut entièrement le bloc Arcade.
  Si la composition a changé, appliquer d'abord le regroupement Arcade.
- Pas de personnalisation manuelle des autres catégories.

PRÉCAUTION : MENU B « ALLER AU CONSTRUCTEUR »
Non intégré à cette version. Le menu dépend du code compilé d'EmulationStation.
Aucun binaire système n'est remplacé. Le correctif doit être construit et
validé pour le binaire exact Batocera 44 avant intégration.

INSTALLATION
Fermer le Gestionnaire. SSH root.
mkdir -p /userdata/saves/Installscripts
curl -fL 'https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.0.2-TEST/install-gestionnaire-v5.0.2-TEST-COMPLET.py' -o /userdata/saves/Installscripts/install-gestionnaire-v5.0.2-TEST-COMPLET.py

Vérification sans installation (obligatoire pour cette version TEST) :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.2-TEST-COMPLET.py --check

Si la vérification se termine par [OK] et sans erreur :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.2-TEST-COMPLET.py

Installation locale hors ligne : copier le même fichier autonome dans
/userdata/saves/Installscripts/ puis exécuter les deux commandes Python.
Empreinte Git du kit au moment de la rédaction : a9a19f39adbdbcca20dcea8cac0812fc93a95da0

TESTS RECOMMANDÉS
1. Dans Quiver, sélectionner Virtua Striker > TeknoParrot. Vérifier le
   raccourci et le lancement du jeu Quiver ET d'un jeu TeknoParrot natif.
2. Appliquer les fiches Quiver en attente depuis SSH hors ES si demandé :
   /etc/init.d/S31emulationstation stop
   python3 /userdata/system/blondin-v4/helpers/quiver-v416.py pending
   /etc/init.d/S31emulationstation start
   Ne pas lancer ces commandes depuis le Gestionnaire dans Ports.
3. Ajouter Atomiswave au bloc Arcade, le remonter à la position voulue,
   prévisualiser et appliquer. Redémarrer EmulationStation.
4. Appliquer le tri par constructeur/date : vérifier que l'ordre Arcade
   et sa position restent identiques.

Les préférences sont conservées dans :
/userdata/system/blondin-v4/quiver-associations.json
/userdata/system/configs/emulationstation/blondin-arcade-order.json

Les configurations ES modifiées sont sauvegardées avant écriture.
Les jeux originaux ne sont pas supprimés.
En cas d'erreur lors de --check, ne pas installer ; communiquer le message.
