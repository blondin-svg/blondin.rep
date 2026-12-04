============================================================
                GESTIONNAIRE BATOCERA
                  ★ BLONDIN EDITION ★
                    VERSION 5.5
============================================================

Batocera 44 uniquement. Kit Python autonome, utilisable hors ligne.
Base : Gestionnaire V5.4.1. Intégration du correctif batterie V1.5.4
validé pour intégration par l'utilisateur.

NOUVEAUTÉS
- Module batterie V1.5.4 embarqué (batterie-blondin-v1.5.4.py).
- Alignement des manettes et des périphériques avec l'horloge.
- Marges Sinden automatiques selon la bordure et la résolution.
- Déplacement des surcouches persistantes sans recréer les
  processus lors du changement de bordure.
- Stabilisation de la bordure, conservation des dernières données
  en mémoire, masquage hors EmulationStation et retour rapide.
  Un masquage bref reste possible si le focus ES n'est pas confirmé.
- Journal détaillé des déplacements, masquages et relances.
- Menu Manettes et batteries > État et diagnostic : affichage de
  la version, des surcouches et des coordonnées liées à la bordure.
- Mode couleurs/natif, taille +10 %, lecture HID/Bolt, ordre
  des manettes, protections et autres fonctions conservés.

Le correctif déjà installé est migré automatiquement, avec
conservation de son mode. Si absent, il reste facultatif et
installable depuis Système > Manettes et batteries.
Le fichier helper V1.5.2 précédent peut rester présent en local,
mais n'est plus utilisé par V5.5 ; aucune suppression manuelle
n'est nécessaire. Conserver les sauvegardes du thème.

Toutes les autres fonctionnalités V5.4.1 sont conservées :
Syncthing et ses menus, 1fichier, plein écran, bloc Arcade,
volume Hotkey V5.2, Quiver, correctifs Sinden, LinuxLoader,
sauvegardes et protections d'installation.

INSTALLATION DEPUIS GITHUB (SSH ROOT)
Fermer les jeux et le Gestionnaire, laisser EmulationStation actif.
mkdir -p /userdata/saves/Installscripts
cd /userdata/saves/Installscripts
curl -fLsS https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.5/install-gestionnaire-v5.5-COMPLET.py -o install-gestionnaire-v5.5-COMPLET.py
python3 install-gestionnaire-v5.5-COMPLET.py --check && python3 install-gestionnaire-v5.5-COMPLET.py

INSTALLATION LOCALE
Copier install-gestionnaire-v5.5-COMPLET.py dans /userdata/saves/Installscripts puis :
cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.5-COMPLET.py --check && python3 install-gestionnaire-v5.5-COMPLET.py

Aucun arrêt ou redémarrage forcé d'EmulationStation/Batocera.
Les surcouches batterie sont relancées lors de la migration.
Si nécessaire, la fiche Ports est actualisée au prochain démarrage
normal d'ES/Batocera selon le mécanisme V5.3 conservé.
Ne pas effectuer l'installation depuis le Gestionnaire ouvert.
Le lanceur permanent reste V5.4.1 jusqu'à validation de V5.5.

VALIDATION
Tests syntaxiques, simulations des menus V5.4.1, contrôles des
appels du module batterie V1.5.4, simulations batterie V1.5.4,
13 composants et empreintes SHA-256 avant/après installation :
https://github.com/blondin-svg/blondin.rep/actions/runs/47301242950
La validation du Gestionnaire complet sur le matériel réel
reste à effectuer.
