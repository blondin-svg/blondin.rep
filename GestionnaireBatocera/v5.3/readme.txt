============================================================
                GESTIONNAIRE BATOCERA
                  ★ BLONDIN EDITION ★
                    VERSION 5.3 STABLE
============================================================

Batocera 44 uniquement. Kit complet autonome, sans dépendance
à une version précédente du Gestionnaire. Développement :
Blondin / ChatGPT.

RÉVISION INSTALLATION (03/12/2026)
Installation avec ES actif, fiche Ports différée si nécessaire.
Même version du Gestionnaire ; pas de réinstallation nécessaire
sur une V5.3 qui fonctionne déjà.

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
Fermer tout jeu et le Gestionnaire, mais laisser EmulationStation
actif. Télécharger le kit, contrôler puis installer :
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.3/install-gestionnaire-v5.3-COMPLET.py -o install-gestionnaire-v5.3-COMPLET.py
python3 install-gestionnaire-v5.3-COMPLET.py --check && python3 install-gestionnaire-v5.3-COMPLET.py

L'installateur n'arrête ni ne relance EmulationStation, et ne
redémarre pas Batocera. Si la fiche Ports est déjà correcte,
rien ne change. Sinon, ES actif, la modification du gamelist
est programmée pour le prochain démarrage normal de Batocera,
avant le chargement d'ES, via /boot/postshare.sh (point de
démarrage natif). Le bloc est ajouté sans remplacer le contenu
du script existant, sauvegardé au préalable ; il reste inactif
après consommation du marqueur. Si ES est déjà arrêté, la
fiche est actualisée immédiatement. Sur une première installation,
redémarrer normalement après le message de succès pour obtenir
la fiche Ports complète. Aucun arrêt manuel d'ES n'est requis.
Si le point de démarrage ne peut pas être configuré, le
Gestionnaire reste installé et un avertissement est affiché.
Le journal de la mise à jour différée se trouve dans
/userdata/system/logs/blondin-ports-gamelist-v53.log.
Ne pas effectuer l'installation depuis le Gestionnaire ouvert
dans Ports.

LANCEUR PERMANENT (ALTERNATIVE SSH)
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh -o /tmp/install-gestionnaire.sh && bash /tmp/install-gestionnaire.sh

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
voir https://github.com/blondin-svg/blondin.rep/actions/runs/47035360909
Le Gestionnaire V5.3 initial fonctionne sur le Mini-PC après
redémarrage ; la nouvelle procédure d'installation sans arrêt
ES reste à valider sur matériel réel (Mini-PC et Steam Deck).
