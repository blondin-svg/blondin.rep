CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.2 — Batocera 44 / labwc — Fanartstar-custom

Version complète autonome. Mise à niveau V1.0 / V1.1.
Un seul service batterie_bluetooth_blondin.
Conserve le mode d'affichage déjà choisi (natif ou couleurs).
Les batteries manettes, clavier MX Keys S et souris G502 X PLUS,
les couleurs, la mise à jour et le thème agrandi sont conservés.

NOUVEAUTÉ : FOCUS EMULATIONSTATION
Le service attend que les fenêtres de démarrage soient stables
pendant 8 secondes. Seulement EmulationStation et backglass sont
autorisées. Si une autre fenêtre apparaît, aucune intervention.
Si ES n'a pas le focus, une seule requête wlrctl par démarrage,
dans les 180 premières secondes de fonctionnement de la machine.
Pas de Alt+Tab simulé, pas de redémarrage forcé.
Pas de nouvelle tentative après un lancement de Firefox ou de jeu,
ni après une réactivation du service sur le même démarrage.
Une installation manuelle ne déclenche pas la correction : tester
au prochain redémarrage complet.
Si la correction échoue, Alt+Tab reste la solution de secours.
La protection repose sur les fenêtres visibles via wlrctl et ne
garantit pas la détection d'une application en cours d'ouverture.

1. CONTRÔLE (aucune écriture système)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.2/install-correctif-batterie-bluetooth-v1.2.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py --check

2. INSTALLATION / MISE À NIVEAU
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py --install
Puis redémarrer complètement Batocera, sans jeu en cours : reboot

3. ÉTAT
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py --status
grep -F '[FOCUS]' /userdata/system/blondin-batterie-bluetooth/overlay.log

4. DÉSACTIVER UNIQUEMENT LE FOCUS AUTOMATIQUE
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py --focus-off
Pour le réactiver au prochain démarrage : --focus-on
Les batteries restent gérées par le service.

5. MODES D'AFFICHAGE
--mode-natif : conserve animations natives, couleurs clavier/souris
--mode-couleurs : tous les pourcentages colorés, sans animations natives
Redémarrer ES après modification du mode.

6. DÉSINSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.2.py --uninstall
batocera-es-swissknife --restart
Restaure le thème original si aucun changement extérieur ne l'a modifié.

Les tests simulés intégrés vérifient également la politique des fenêtres.
Ils restent à exécuter sur Batocera ; le focus réel au démarrage
n'a pas encore été validé. Aucun changement de l'exécutable ES.
