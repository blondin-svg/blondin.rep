CORRECTIF BATTERIE BLUETOOTH ★ BLONDIN EDITION ★
V1.1 PREVIEW 2 — Batocera 44 / labwc

Prototype autonome non persistant. V1.0 inchangée.
Nouveau : lecture ponctuelle du MX Keys S via récepteur Logi Bolt
046d:c548, uniquement sur l'interface vendor HID++ identifiée.
Requêtes de consultation des fonctionnalités, du nom et de la batterie.
Aucun appairage, aucune configuration modifiée, aucun grab de clavier.
Le descripteur et le nom du clavier sont contrôlés avant la lecture.
Le périphérique peut ne pas répondre s'il dort. Aucun niveau inventé.
Référence protocole : https://github.com/svanlaere/mxkeys-cli
La G502 X PLUS est classée souris lorsqu'elle expose aussi un clavier
pour ses boutons programmables. Les autres cas ambigus restent ignorés.

Vérification SSH, clavier réveillé, récepteur Bolt branché :
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifBatterieBluetooth/v1.1-PREVIEW2/correctif-batterie-bluetooth-v1.1-preview2.py -o /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview2.py
python3 /userdata/saves/Installscripts/correctif-batterie-bluetooth-v1.1-preview2.py --check

Le mode --check envoie des requêtes HID++ de lecture et vérifie GTK.
Il ne change aucun fichier système, appairage ou service.
Le mode --preview-overlay --app-id emulationstation --monitor 0
affiche un aperçu de 20 secondes si EmulationStation est active.
Le placement reste provisoire ; actualisation non permanente.
L'installation V1.1 définitive n'est pas encore disponible.
Tests simulés intégrés, à exécuter sur Batocera. Matériel réel non testé
avant publication. Ne pas utiliser Solaar en parallèle du diagnostic.
