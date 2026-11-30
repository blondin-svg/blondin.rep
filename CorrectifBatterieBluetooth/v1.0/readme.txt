CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★ V1.0
Batocera 44 - indépendant du Gestionnaire Batocera

Conserve le script natif et ses appels avec arguments.
Complète le XML sans arguments pour les manettes SDL Bluetooth dont
le niveau manque, via BlueZ. Priorité au niveau natif valide.
Association par adresse matérielle sysfs ; repli sur nom unique
strictement identique et bus Bluetooth lorsque l'adresse est absente.
Aucun pourcentage ou état de charge inventé.
Aucune modification de l'exécutable EmulationStation.

VÉRIFICATION AVANT INSTALLATION (manette allumée, SSH root)
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.0/install-correctif-batterie-bluetooth-v1.0.py -o /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.0.py
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.0.py --check
Vérifier que le XML proposé contient le pad 8BitDo et son pourcentage.
Si aucune correspondance sûre, ne pas installer et transmettre la sortie.

INSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.0.py
batocera-padsinfo
Si nécessaire, fermer tout jeu et relancer EmulationStation :
batocera-es-swissknife --restart

ÉTAT
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.0.py --status

DÉSINSTALLATION
python3 /userdata/saves/Installscripts/install-correctif-batterie-bluetooth-v1.0.py --uninstall
Le montage est démonté et le service désactivé. Aucun redémarrage forcé.

Persistance : service batterie_bluetooth_blondin, fichiers dans
/userdata/system/blondin-batterie-bluetooth, montage temporaire
sur batocera-padsinfo. Copie native sauvegardée ; nouvelle copie
du script système à chaque démarrage du service.
Aucun batocera-save-overlay ni modification de la partition système.
Aucune dépendance externe. Pas de connexion Bluetooth forcée.
Le résultat de --check ne garantit pas la consommation du XML par ES.
Les tests simulés sont inclus ; ils n'ont pas pu être exécutés avant
publication, ni le montage validé sur une machine Batocera.
