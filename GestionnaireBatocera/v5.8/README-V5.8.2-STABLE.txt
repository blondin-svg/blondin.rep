GESTIONNAIRE BATOCERA — BLONDIN EDITION V5.8.2 STABLE

Version locale autonome complète pour Batocera 44.

Installation :
  python3 install-gestionnaire-v5.8.2-STABLE-LOCAL.py --check
  python3 install-gestionnaire-v5.8.2-STABLE-LOCAL.py

Cette version accepte les installations V5.7 déjà présentes, crée une
sauvegarde avant migration et affiche la version V5.8.2 STABLE au démarrage.

La synchronisation des runners Wine est exécutée dès le lancement du
Gestionnaire, avant l’affichage du menu principal. Il n’est plus nécessaire
d’ouvrir le menu « Systèmes personnalisés ».

Tous les systèmes personnalisés et formats sont pris en charge : .wtgz,
.wsquashfs, .wine et .pc. Pour chaque runner trouvé, le réglage est recopié
vers le système Windows natif utilisé par le lancement.

Le raccourci Redémarrer sous Windows, les visuels Ports, le gamelist, les
sauvegardes et les corrections clavier restent intégrés.

