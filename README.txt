━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
★ BLONDIN EDITION ★
BATOCERA 44 — MINI-PC — STEAM DECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PRÉSENTATION

Dépôt de scripts, utilitaires, correctifs et ressources graphiques pour personnaliser et maintenir Batocera. Les outils sont principalement destinés à Batocera 44 sur Mini-PC x86_64 et Steam Deck. Vérifier la compatibilité propre à chaque module avant installation.

GESTIONNAIRE BATOCERA — V5.7 STABLE

Installation permanente depuis GitHub (SSH / Termius) :

bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire-v5.7.sh | bash'

Installation locale : télécharger le script depuis
https://github.com/blondin-svg/blondin.rep/tree/main/GestionnaireBatocera/v5.7
et le copier dans /userdata/saves/Installscripts/.

cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.7-COMPLET.py --check && python3 install-gestionnaire-v5.6.2-COMPLET.py

Lancement depuis Ports ou SSH :
bash /userdata/system/gestionnaire-batocera.sh

Documentation :
https://github.com/blondin-svg/blondin.rep/blob/main/GestionnaireBatocera/v5.6.2/README-V5.6.2.txt

La V5.7 STABLE est la version définitive publiée. Elle installe automatiquement le port Redémarrer sous Windows, applique les droits d’exécution, télécharge les visuels et met à jour le gamelist Ports.

CONTENU DU DÉPÔT

GestionnaireBatocera
  Gestionnaire central : configuration, maintenance, logiciels, services, sauvegardes et intégration Quiver.

Sauvegarde1fichier
  Outils de sauvegarde cloud 1fichier.

CorrectifBatterieBluetooth
  Correctifs de remontée du niveau de batterie des périphériques.

CorrectifsLinuxLoader
  Correctifs ciblés pour LinuxLoader.

CGS
  Outils et ressources CGS.

Kodi
  Ressources et scripts Kodi.

NettoyageDernieresParties
  Utilitaire de nettoyage de la liste des dernières parties.

ShutdownScreensaver
  Extinction automatique liée à l’écran de veille.

install-patch-linuxloader-lindbergh-v1-TEST.sh
  Correctif Lindbergh expérimental.

visuels_ports_batocera_principaux.zip
  Pack de visuels des utilitaires principaux.

visuels_ports_batocera_logiciels.zip
  Pack de visuels des logiciels, dont Quiver.

QUIVER DREAMERCG

Shadow of the Colossus : Windows — validé.
Ridge Racer 6 : Linux — validé.
Uncharted 1 à 3 : Windows — à tester.
Projet amont : https://github.com/DreamerCG/Quiver-Batocera

VISUELS PORTS

Pour Quiver et le gestionnaire :
image = fanart
thumbnail = cover
fanart = fanart
marquee = logo

PRÉCAUTIONS

Exécuter les commandes SSH en root uniquement sur une machine Batocera compatible. Lire la documentation du module et sauvegarder ses réglages et données avant toute modification. Les anciennes versions TEST sont conservées uniquement pour référence. Une connexion Internet est nécessaire pour les installations qui récupèrent des composants distants.

DÉPÔT OFFICIEL
https://github.com/blondin-svg/blondin.rep

Signalement des problèmes :
https://github.com/blondin-svg/blondin.rep/issues

Développement : Blondin / ChatGPT.
Les logiciels et projets tiers restent associés à leurs auteurs respectifs.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
★ BLONDIN EDITION ★
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
