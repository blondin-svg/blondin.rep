GESTIONNAIRE BATOCERA — BLONDIN EDITION V5.8.2 STABLE
VERSION BOOTSTRAP AUTONOME

Cette version peut être lancée sur une installation fraîche de Batocera 44.
Elle détecte l’absence du Gestionnaire de base, télécharge et installe
l’infrastructure initiale, puis installe automatiquement la V5.8.2 corrigée.

Installation :
  python3 install-gestionnaire-v5.8.2-AUTONOME.py

Conditions :
- Batocera 44 x86_64 ;
- connexion Internet lors de la première installation ;
- session SSH root.

Le fichier est autonome pour la logique V5.8.2. Sur une Batocera fraîche,
il récupère uniquement la base officielle V5.6.2 depuis GitHub, puis applique
la version corrigée. Les visuels Ports sont téléchargés automatiquement par
la V5.8.2.

Fonctions installées :
- gestion des systèmes personnalisés ;
- synchronisation universelle des runners Wine vers windows ;
- prise en charge .wtgz, .wsquashfs, .wine et .pc ;
- raccourci Redémarrer sous Windows et droits d’exécution ;
- visuels et gamelist Ports ;
- sauvegardes avant modification ;
- message final rappelant de relancer le Gestionnaire après un changement
  de runner Wine.

