GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.0.5 TEST — Batocera 44

Installateur complet autonome, basé sur V5.0.4 TEST.
Aucun nouveau bouton dans les menus.

- Correction des associations gauche/droite du D-pad et du stick gauche
  du joueur 1 pour le Port Gestionnaire Batocera uniquement.
- Sauvegarde du fichier Gestionnaire Batocera.sh.keys dans le dossier
  de sauvegarde de l'installation avant modification.
- Autres boutons, joueurs et combinaisons préservés.
- Décodage des séquences ANSI/SS3 de flèches élargi pour les rapports.
- Menu Ordre actuel : Première page, Dernière page, Retour inchangés.
- La correction s'applique également aux autres rapports paginés.
- Préférences Arcade et Quiver conservées.
- Vue constructeur et bouton B natif ES : non résolus. Aucun changement
  de l'exécutable ES, des métadonnées ni du tri natif. Garder le tri NON.

INSTALLATION
Fermer le Gestionnaire. En SSH root :
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.0.5-TEST/install-gestionnaire-v5.0.5-TEST-COMPLET.py -o /userdata/saves/Installscripts/install-gestionnaire-v5.0.5-TEST-COMPLET.py
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.5-TEST-COMPLET.py --check
Si aucun message d'erreur :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.5-TEST-COMPLET.py

Installation locale hors ligne : même fichier Python autonome.
Le contrôle teste la syntaxe, les tests Arcade hérités, le décodage
des flèches et la migration horizontale sur un exemple fictif.
L'auteur n'a pas exécuté les tests sur Batocera ni vérifié le fichier
.keys réellement présent sur le Mini-PC. Réouvrir le Port après
installation pour que Batocera recharge les commandes.
Vérifier le D-pad et le stick gauche dans Ordre actuel et les aperçus.
Le lanceur permanent reste inchangé.
Empreinte Git : c6eb8c670c5b5b075b99ce9997dbcc62a9883fbb
