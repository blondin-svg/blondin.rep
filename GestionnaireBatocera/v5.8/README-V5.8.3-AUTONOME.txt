GESTIONNAIRE BATOCERA — BLONDIN EDITION V5.8.3
VERSION AUTONOME XORG / WAYLAND

Cette version conserve la totalité du gestionnaire V5.8.x et ajoute une
installation automatique du module batterie Bluetooth adapté au serveur
graphique détecté. Elle est destinée à Batocera 44 x86_64 et doit être
exécutée en SSH root.

Installation :
  python3 install-gestionnaire-v5.8.3-AUTONOME.py

Politique graphique :
- Xorg : installation de la variante compatible Xorg, mode natif activé par
  défaut. Le mode couleurs reste disponible manuellement avec :
  python3 /userdata/system/blondin-v4/helpers/batterie-blondin-v1.5.4.py --mode-couleurs
- Wayland : installation de la variante native, mode natif uniquement par
  défaut. La surcouche Xorg et le mode couleurs ne sont pas activés
  automatiquement, car ils peuvent perturber le focus et les contrôles.
- Serveur inconnu : même politique native sûre que Wayland.

Le module choisi est copié dans :
  /userdata/system/blondin-v4/helpers/batterie-blondin-v1.5.4.py
Le serveur détecté est mémorisé dans :
  /userdata/system/blondin-v4/helpers/display-server

Important :
- Le gestionnaire ne modifie pas les positions, tailles ou couleurs du thème
  Fanartstar-custom. Les réglages visuels restent dans la sauvegarde du thème.
- Une sauvegarde de sécurité est créée avant les modifications du gestionnaire.
- Aucun redémarrage forcé n’est effectué. Redémarrer EmulationStation si
  nécessaire.
- L’installation fraîche peut télécharger la base historique du gestionnaire
  si elle n’existe pas encore ; la logique et les deux modules batterie sont
  intégrés dans ce fichier.

Désinstallation du module batterie :
  python3 /userdata/system/blondin-v4/helpers/batterie-blondin-v1.5.4.py --uninstall

