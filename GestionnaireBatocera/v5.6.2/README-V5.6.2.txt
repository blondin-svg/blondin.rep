━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GESTIONNAIRE BATOCERA
★ BLONDIN EDITION ★
V5.6.2 STABLE — BATOCERA 44
23/12/2026
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. COMPATIBILITÉ

- Batocera 44
- Mini-PC x86_64 et Steam Deck
- Installation via SSH / Termius (root)
- Interface en français

2. INSTALLATION DEPUIS GITHUB

bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh | bash'

Cette commande permanente pointe vers la version officielle du gestionnaire.

3. INSTALLATION LOCALE

Copier install-gestionnaire-v5.6.2-COMPLET.py dans :
/userdata/saves/Installscripts/

Puis exécuter :

cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.6.2-COMPLET.py --check && python3 install-gestionnaire-v5.6.2-COMPLET.py

Une connexion Internet est nécessaire pour récupérer les dépendances et les visuels.

4. LANCEMENT DU GESTIONNAIRE

Depuis le système Ports ou via SSH :

bash /userdata/system/gestionnaire-batocera.sh

5. NOUVEAUTÉS V5.6.2

- Intégration de Quiver DreamerCG.
- Installation et mise à jour de Quiver.
- Gestion des raccourcis et associations.
- Maintenance et réparation.
- Sauvegarde et restauration.
- Correctif Hotkey + Start depuis Ports.
- Installation automatique des visuels Quiver.
- Ajout de la description française de Quiver.
- Correction du gamelist du gestionnaire.
- Prise en charge des visuels PNG, JPG et JPEG.
- Conservation des cinq dernières sauvegardes techniques par catégorie.

6. COMPATIBILITÉ DES JEUX QUIVER

Shadow of the Colossus : Windows — validé.
Ridge Racer 6 : Linux — validé.
Uncharted 1, 2 et 3 : Windows — selon les profils DreamerCG, à tester.

7. CORRESPONDANCE DES VISUELS

Balise       Quiver       Gestionnaire
image        fanart.jpg   fanart.png
thumbnail    cover.jpg    cover.png
fanart       fanart.jpg   fanart.png
marquee      logo.png     logo.png

8. PROTECTION DES DONNÉES

Conservation prévue des jeux, sauvegardes et associations existantes.
Aucun redémarrage automatique prévu.
Un redémarrage normal de Batocera peut être nécessaire pour actualiser les fiches du système Ports.

9. VALIDATION

La V5.6.2 R2 TEST a été validée sur le Mini-PC. L'installation de la version finale depuis le lanceur permanent et l'installation vierge restent à valider sur Batocera 44.

10. DÉPÔT OFFICIEL

https://github.com/blondin-svg/blondin.rep

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
★ BLONDIN EDITION ★
Développement : Blondin / ChatGPT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
