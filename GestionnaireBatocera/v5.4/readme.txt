============================================================
                GESTIONNAIRE BATOCERA
                  ★ BLONDIN EDITION ★
                    VERSION 5.4
============================================================

Batocera 44 uniquement. Kit complet autonome, sans dépendance
à une version précédente du Gestionnaire. Développement :
Blondin / ChatGPT.

NOUVEAUTÉS V5.4
- Applications > 1fichier Premium : un seul menu Interface Web
  (8766). Gestion conserve la clé API Premium.
- Interface Web : six actions sélectionnables à la manette,
  au clavier et à la souris : Installer, Démarrer, Arrêter,
  Ouvrir, Jeton de connexion, Désinstaller.
- Une coche verte ou croix rouge seulement sur Installer le Web
  (module installé) et Démarrer le Web (processus actif).
  Les autres actions n'ont pas d'indicateur.
- Ouvrir le Web ne démarre plus le service ; en SSH, accès par
  lien, en local, ouverture du navigateur si disponible.
- Système > Manettes et batteries : indicateur de présence
  du correctif V1.5.2. Dans ce menu, une coche seulement sur
  le mode actif (couleurs ou natif), si le correctif est installé.
  Les fonctions et paramètres précédents restent disponibles.
- Lanceur Ports : demande plein écran xterm, géométrie adaptée
  à l'écran principal (plus grande surface détectée) conservée,
  recours à wmctrl si disponible. Aucun changement de la
  configuration globale de labwc, ni d'EmulationStation.
  Un lanceur Ports personnalisé non reconnu reste conservé.
- Conservation de toutes les corrections V5.3 et de la procédure
  sans arrêt d'EmulationStation. Volume Hotkey V5.2,
  correctif batterie V1.5.2 et moteur Web inchangés.

INSTALLATION DEPUIS GITHUB (SSH ROOT)
Fermer tout jeu et le Gestionnaire, laisser EmulationStation actif.
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.4/install-gestionnaire-v5.4-COMPLET.py -o install-gestionnaire-v5.4-COMPLET.py
python3 install-gestionnaire-v5.4-COMPLET.py --check && python3 install-gestionnaire-v5.4-COMPLET.py

INSTALLATION LOCALE (HORS LIGNE)
Copier install-gestionnaire-v5.4-COMPLET.py dans
/userdata/saves/Installscripts puis :
cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.4-COMPLET.py --check && python3 install-gestionnaire-v5.4-COMPLET.py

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

PRÉCAUTIONS
Ne pas supprimer les configurations ni les sauvegardes des
émulateurs. Les helpers maintenance-v53.py, ports-gamelist-v53.py
et linuxloader-lindbergh-v53.sh conservent leurs noms, car leurs
fonctions sont inchangées. Le lanceur sauvegarde les fichiers
antérieurs avant modification. Les anciens correctifs Rambo
restent retirés, sans toucher aux ROM ni aux configurations.
Le dossier blondin-batterie-preview5 doit être conservé.

VALIDATION
Tests automatiques de construction, intégrité, syntaxe,
navigation Web et états batterie simulés :
https://github.com/blondin-svg/blondin.rep/actions/runs/47254133132
Plein écran et navigation à confirmer sur matériel réel :
Mini-PC / Steam Deck OLED. Le lanceur permanent reste sur
V5.3 jusqu'à validation matérielle de la V5.4.
