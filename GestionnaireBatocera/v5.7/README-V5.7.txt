GESTIONNAIRE BATOCERA — BLONDIN EDITION
Version 5.7 STABLE pour Batocera 44

INSTALLATION LOCALE HORS CONNEXION

Copiez install-gestionnaire-v5.7-COMPLET-LOCAL.py dans
/userdata/saves/Installscripts/. Le fichier contient les scripts, les
modules et les visuels nécessaires à l’installation du Gestionnaire.
Vous pouvez l’utiliser sur une installation vierge de Batocera 44 ou
pour mettre à jour un Gestionnaire compatible.

Vérification facultative sur des fichiers temporaires

  python3 /userdata/saves/Installscripts/install-gestionnaire-v5.7-COMPLET-LOCAL.py --check

Installation en SSH root, par exemple depuis Termius

  python3 /userdata/saves/Installscripts/install-gestionnaire-v5.7-COMPLET-LOCAL.py

Attendez le message [OK] V5.7 STABLE installée. Une seconde exécution peut
indiquer que la v5.7 est déjà installée. L’installateur local reste dans
le dossier où vous l’avez copié.

INSTALLATION DEPUIS GITHUB

Le lanceur universel installe la base automatiquement si elle est absente.
Il télécharge les composants et les visuels pendant l’installation. Une
connexion Internet est nécessaire. Le fichier Python téléchargé par le lanceur est
temporaire.

  bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh | bash'

Pour conserver le fichier Python de l’installateur en ligne dans
Installscripts, utilisez ces commandes dans la même session SSH.

  d=/userdata/saves/Installscripts
  f=install-gestionnaire-v5.7-COMPLET-AUTONOME.py
  mkdir -p "$d" &&
  curl -fsSL "https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.7/$f" -o "$d/$f" &&
  python3 "$d/$f"

LANCEMENT

Ouvrez « Gestionnaire Batocera » dans Ports ou lancez-le en SSH.

  bash /userdata/system/gestionnaire-batocera.sh

Si EmulationStation était ouvert, sa liste Ports peut se mettre à jour
au prochain redémarrage normal. L’installation ne redémarre pas Batocera.

CONTENU DE LA V5.7 STABLE

- Menu des systèmes personnalisés avec création, réparation, sauvegarde,
  restauration et désinstallation.
- Gestion de Hacks et Windows Retro. Les commandes Windows utilisent le
  système source « windows ».
- Sélection des systèmes visibles et édition clavier avec Retour arrière
  et Supprimer.
- Intégration de Quiver DreamerCG et visuels Ports du Gestionnaire et de Quiver.
- Raccourci « Redémarrer sous Windows » avec jaquette, fanart et logo.

Une connexion peut être nécessaire ensuite pour installer ou mettre à jour
des logiciels tiers depuis les menus, notamment Quiver DreamerCG.

REDÉMARRER SOUS WINDOWS

Sur un PC en double démarrage UEFI, le raccourci Ports utilise l’entrée
Windows Boot Manager pour le prochain démarrage. Il est installé dans
/userdata/roms/ports/Redemarrer-Windows.sh.

Les sauvegardes de la mise à niveau 5.7 sont dans
/userdata/saves/Installscripts/Gestionnaire-V57/.

Dépôt officiel
https://github.com/blondin-svg/blondin.rep

CORRECTIF V5.7 STABLE — systèmes personnalisés

Lors de la création ou modification d’un système personnalisé, l’installeur remplace maintenant automatiquement %SYSTEM% et %SYSTEMNAME% par le système natif de référence (notamment windows). Les jeux Hacks et Windows Retro peuvent donc être lancés directement.

CORRECTIF RUNNERS WINE

Le Gestionnaire synchronise maintenant chaque ligne hacks["jeu"].wine-runner vers windows["jeu"].wine-runner, car les systèmes personnalisés sont lancés via le système Windows natif. Le runner choisi est ainsi conservé et le bottle est créé dans le bon runner.

VERSION FINALE 3 — TOUS LES SYSTÈMES PERSONNALISÉS

La synchronisation des runners Wine est générique : tout système personnalisé créé par le Gestionnaire recopie automatiquement son réglage wine-runner vers le système windows natif utilisé au lancement.
