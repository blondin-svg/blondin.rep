============================================================
                GESTIONNAIRE BATOCERA
                  ★ BLONDIN EDITION ★
                    VERSION 5.4.1
============================================================

Batocera 44 uniquement. Kit complet autonome, sans dépendance
à une version précédente du Gestionnaire. Développement :
Blondin / ChatGPT.

CORRECTIONS V5.4.1
- Syncthing : menus centrés dans Ports et navigation par le
  moteur d'interface commun (manette, souris et clavier).
- Sous-menus Syncthing : service, dossiers et exclusions,
  appareils, maintenance, conflits, versionnage, sauvegardes
  et choix dynamiques intégrés. Les saisies de texte et les
  confirmations écrites RESTAURER, SUPPRIMER, NETTOYER restent
  au clavier pour la sécurité.
- Syncthing : aucune modification des opérations de service,
  des fichiers de configuration ou des règles de restauration.
  En SSH, le mode de présentation et de saisie habituel demeure.
- 1fichier : choix Page suivante / précédente sélectionnables
  dans les listes concernées ; dialogues de suppression
  réinitialisés avant sélection.
- Ordre des systèmes : suppression de l'entrée 07
  Navigation rapide (bouton B) et de son diagnostic non abouti.
  Aucun changement au classement, au bloc Arcade, aux
  raccourcis natifs d'EmulationStation ou au bouton Retour
  du Gestionnaire.
- Plein écran et toutes les corrections V5.4 conservés :
  Interface Web unique, six options, indicateurs installés
  et actifs, mode batterie couleurs/natif.
- Installation sans arrêt d'EmulationStation héritée de V5.3.
  Volume Hotkey V5.2, correctif batterie V1.5.2, LinuxLoader
  et moteur 1fichier inchangés.

INSTALLATION DEPUIS GITHUB (SSH ROOT)
Fermer tout jeu et le Gestionnaire, laisser EmulationStation actif.
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.4.1/install-gestionnaire-v5.4.1-COMPLET.py -o install-gestionnaire-v5.4.1-COMPLET.py
python3 install-gestionnaire-v5.4.1-COMPLET.py --check && python3 install-gestionnaire-v5.4.1-COMPLET.py

LANCEUR PERMANENT GITHUB (ALTERNATIVE SSH)
bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh | bash'

INSTALLATION LOCALE (HORS LIGNE)
Copier install-gestionnaire-v5.4.1-COMPLET.py dans
/userdata/saves/Installscripts puis :
cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.4.1-COMPLET.py --check && python3 install-gestionnaire-v5.4.1-COMPLET.py

Aucun arrêt ou redémarrage forcé d'ES ou de Batocera.
Si la fiche Ports est déjà correcte, rien ne change. Sinon,
avec ES actif, sa modification est différée au prochain
démarrage normal de Batocera, via /boot/postshare.sh.
Si ES est arrêté, la fiche est actualisée immédiatement.
Sur une première installation, redémarrer normalement après
le message de succès si nécessaire. Si le point de démarrage
ne peut être configuré, le Gestionnaire reste installé et un
avertissement est affiché.
Le journal de la mise à jour différée est dans
/userdata/system/logs/blondin-ports-gamelist-v53.log.
Ne pas effectuer l'installation depuis le Gestionnaire ouvert
dans Ports. Des services externes peuvent nécessiter Internet.
Les helpers existants gardent leurs noms, notamment interface-v501.py.
Le lanceur permanent pointe désormais vers V5.4.1.

VALIDATION
Tests automatiques de construction, intégrité, syntaxe,
menus Web et batterie, fonctions de navigation Syncthing,
numéros à plusieurs chiffres, touches et clics souris simulés :
https://github.com/blondin-svg/blondin.rep/actions/runs/47257068511
Les tests ne remplacent pas la validation réelle des menus sur
Mini-PC / Steam Deck. Les confirmations nécessitant une saisie
de texte restent au clavier. Le plein écran réel dépend aussi
du compositeur graphique.
