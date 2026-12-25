# Gestionnaire Batocera — Blondin Edition v5.7 STABLE

Version définitive pour Batocera 44.

## Installation

```bash
bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire.sh | bash'
```

Ou depuis une copie locale :

```bash
python3 install-gestionnaire-v5.7-COMPLET.py
```

## Corrections intégrées

- gestion des systèmes personnalisés **Hacks** et **Windows Retro** ;
- catalogue limité aux systèmes réellement visibles dans Batocera ;
- touches **Retour arrière** et **Supprimer** corrigées ;
- lancement des jeux personnalisés avec le système source `windows`, ce qui
  évite `Invalid system: hacks` et `Invalid system: windowsretro` ;
- sauvegardes avant modification, restauration et réparation sécurisées.

## Port « Redémarrer sous Windows »

Le fichier est installé dans `/userdata/roms/ports/Redemarrer-Windows.sh`.
Les droits d’exécution sont appliqués directement par l’installeur avec
`chmod 755` : aucune commande `chmod +x` manuelle n’est nécessaire.

Le raccourci détecte l’entrée **Windows Boot Manager** avec `efibootmgr`,
configure le prochain démarrage et exécute `shutdown -r now`.

Les visuels sont récupérés depuis
`visuels_ports_batocera_logiciels.zip` sur le dépôt GitHub et installés ainsi :

| Élément Batocera | Fichier |
|---|---|
| thumbnail | `cover.png` |
| image | `fanart.png` |
| fanart | `fanart.png` |
| marquee | `logo.png` |

L’entrée Ports contient également la description, la date d’installation,
le développeur **ChatGPT** et l’éditeur **Blondin Edition**.

Les sauvegardes sont placées dans
`/userdata/saves/Installscripts/Gestionnaire-V57/`. Fermez puis relancez le
Gestionnaire après installation ; aucun redémarrage forcé de Batocera n’est
effectué par l’installeur.

