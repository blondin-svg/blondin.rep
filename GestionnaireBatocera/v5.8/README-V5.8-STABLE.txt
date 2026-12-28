GESTIONNAIRE BATOCERA — BLONDIN EDITION V5.8 STABLE

Version autonome corrigée pour Batocera 44.

Installation locale :
  python3 install-gestionnaire-v5.8-STABLE.py --check
  python3 install-gestionnaire-v5.8-STABLE.py

Cette version synchronise automatiquement les runners Wine de tous les
systèmes personnalisés possédant une définition EmulationStation locale.
Elle prend en charge les jeux .wtgz, .wsquashfs, .wine et .pc.

Pour chaque jeu, le runner est recopié vers le système Windows natif utilisé
par la commande de lancement :
  systeme-personnalise["jeu"].wine-runner=...
  windows["jeu"].wine-runner=...

La synchronisation fonctionne même pour les anciennes définitions qui ne
possèdent pas le marqueur du Gestionnaire. Elle est exécutée à l’installation
et au lancement du Gestionnaire. Une sauvegarde de batocera.conf est créée
avant toute modification.

La version conserve également :
- les corrections Hacks et Windows Retro ;
- la correction des touches Retour arrière et Supprimer ;
- le port Redémarrer sous Windows avec chmod automatique ;
- le téléchargement et l’installation des visuels Ports ;
- la mise à jour du gamelist.xml Ports ;
- les sauvegardes et tests de sécurité du Gestionnaire.

Après modification d’un runner dans les options avancées d’un jeu, quitter
puis relancer le Gestionnaire pour appliquer la synchronisation.

