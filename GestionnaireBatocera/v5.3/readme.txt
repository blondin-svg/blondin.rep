============================================================
                GESTIONNAIRE BATOCERA
                  ★ BLONDIN EDITION ★
                    VERSION 5.3 STABLE
============================================================

Batocera 44 uniquement. Kit complet autonome, sans dépendance
à une version précédente du Gestionnaire. Développement :
Blondin / ChatGPT.

NOUVEAUTÉS
- Extinction automatique : coche d'installation dans Système,
  état du minuteur conservé ; pas de coche redondante dans
  Installer / désinstaller.
- Volume : matériel compatible affiché sous Volume programmé,
  pas de 2 % uniquement en jeu. Deux modules indépendants.
- Jeux : LinuxLoader et son correctif Lindbergh réunis dans
  un sous-menu. Suppression des accès redondants dans
  Émulateurs et runners et Correctifs et patchs.
- CGS Multi-sources uniquement dans Jeux > CGS.
- Retrait complet de l'ancien patch Rambo du Gestionnaire :
  menus, diagnostics, téléchargement, hooks, cache, manifeste,
  sauvegardes et journal connus du correctif. Aucune
  réactivation lors de la désinstallation de Lindbergh.
- Fiche Ports : description permanente sans version du
  Gestionnaire. Médias, autres métadonnées et jeux conservés.
- Conservation du Volume Hotkey V5.2 et des batteries V1.5.2,
  Sinden, autres composants et fonctionnalités précédents.

INSTALLATION DEPUIS GITHUB (SSH ROOT)
Fermer tout jeu et le Gestionnaire. Télécharger le kit :
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.3/install-gestionnaire-v5.3-COMPLET.py -o install-gestionnaire-v5.3-COMPLET.py

Vérifier et installer uniquement si le contrôle réussit :
python3 install-gestionnaire-v5.3-COMPLET.py --check && (
  set -e
  /etc/init.d/S31emulationstation stop
  trap '/etc/init.d/S31emulationstation start' EXIT
  python3 install-gestionnaire-v5.3-COMPLET.py
)

L'arrêt d'EmulationStation est nécessaire pour éviter qu'il
réécrive le gamelist.xml à sa fermeture. La commande le
relance après installation, même en cas d'erreur. Aucun
redémarrage complet de Batocera n'est nécessaire.
Ne pas effectuer l'installation depuis Ports.

INSTALLATION LOCALE (HORS LIGNE)
Copier install-gestionnaire-v5.3-COMPLET.py dans
/userdata/saves/Installscripts et utiliser les commandes
ci-dessus à partir de la vérification, sans téléchargement.
Les services externes (CGS, LinuxLoader lui-même, etc.) peuvent
nécessiter Internet lors de leur installation ou utilisation.

PRÉCAUTIONS
Le jeu Rambo, ses ROM, médias, sauvegardes, controls.ini et
linuxloader.ini ne sont pas supprimés. Les sauvegardes et
journaux du correctif Lindbergh restent conservés. Le nettoyage
de fichiers obsolètes se limite aux chemins connus ; les fichiers
personnels non reconnus sont conservés et les liens symboliques
inattendus provoquent un refus de l'opération.
Les anciennes versions historiques du Gestionnaire et
l'historique Git sont conservés. L'ancien installateur
Lindbergh historique a été sécurisé ; son ancienne empreinte
n'est plus valable pour les versions antérieures du Gestionnaire.
Utiliser le menu de la V5.3 pour ce correctif.

VALIDATION
Tests de construction, intégrité, syntaxe et simulations :
voir https://github.com/blondin-svg/blondin.rep/actions/runs/47032798698
Les tests matériels Mini-PC / Steam Deck et le rendu réel
des menus restent à confirmer après installation.
