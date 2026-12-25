GESTIONNAIRE BATOCERA — BLONDIN EDITION V5.7 STABLE

Version définitive pour Batocera 44.

Installation distante :
  bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh | bash'

Installation autonome :
  python3 install-gestionnaire-v5.7-COMPLET.py

Cette version intègre :
- la gestion des systèmes personnalisés Hacks et Windows Retro ;
- la sélection limitée aux systèmes réellement visibles dans Batocera ;
- la correction des touches Retour arrière et Supprimer dans les saisies ;
- la commande Windows forcée sur le système source « windows », afin d’éviter
  l’erreur « Invalid system: hacks/windowsretro » ;
- le port « Redémarrer sous Windows ».

Le raccourci Windows est installé automatiquement dans :
  /userdata/roms/ports/Redemarrer-Windows.sh

L’installeur applique directement les droits d’exécution (équivalent à
chmod +x) et n’attend aucune commande supplémentaire. Le script détecte
Windows Boot Manager avec efibootmgr, programme le prochain démarrage puis
utilise shutdown -r now.

Les visuels sont téléchargés depuis :
  visuels_ports_batocera_logiciels.zip

Correspondance des fichiers Ports :
  cover.png  -> thumbnail
  fanart.png -> image et fanart
  logo.png   -> marquee

Le gamelist Ports est créé ou mis à jour avec le nom, la description, la date
du jour, le développeur ChatGPT et l’éditeur Blondin Edition.

Une sauvegarde est créée dans :
  /userdata/saves/Installscripts/Gestionnaire-V57/

Après l’installation, fermez puis relancez le Gestionnaire Batocera pour
recharger le menu. L’installation ne redémarre pas automatiquement Batocera.

Tests intégrés validés : syntaxe shell, idempotence, sauvegarde/restauration,
réparation, désinstallation protégée, systèmes visibles et édition clavier.

