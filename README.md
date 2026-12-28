# ★ BLONDIN EDITION ★

**Batocera 44 • Mini-PC • Steam Deck • Utilitaires en français**

Dépôt de scripts, utilitaires, correctifs et ressources graphiques pour personnaliser et maintenir Batocera. Les outils sont principalement destinés à Batocera 44 sur Mini-PC x86_64 et Steam Deck. Vérifier la compatibilité propre à chaque module avant installation.

## Gestionnaire Batocera — V5.7 STABLE

Le gestionnaire centralise la configuration du système, la maintenance, les logiciels, les services, les sauvegardes, l’intégration de Quiver DreamerCG et les systèmes personnalisés.

### Installation permanente depuis GitHub

Depuis SSH (par exemple Termius) :

```bash
bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/install-gestionnaire-v5.7-corrige.sh | bash'
```

Le lanceur permanent pointe vers la version officielle et effectue un contrôle d’intégrité ainsi qu’une vérification préalable.

### Installation locale

Télécharger le [script V5.7](GestionnaireBatocera/v5.7/install-gestionnaire-v5.7-COMPLET.py), le copier dans `/userdata/saves/Installscripts/`, puis :

```bash
cd /userdata/saves/Installscripts
python3 install-gestionnaire-v5.7-COMPLET.py --check && python3 install-gestionnaire-v5.7-COMPLET.py
```

### Lancement

Depuis Ports ou via SSH :

```bash
bash /userdata/system/gestionnaire-batocera.sh
```

[Documentation V5.7](GestionnaireBatocera/v5.7/README-V5.7.md) · [Toutes les versions](GestionnaireBatocera/)

La V5.7 STABLE est la version définitive publiée. Elle installe automatiquement le port « Redémarrer sous Windows », applique ses droits d’exécution, télécharge ses visuels et met à jour le gamelist Ports.

## Contenu du dépôt

| Module ou ressource | Description |
| --- | --- |
| [GestionnaireBatocera](GestionnaireBatocera) | Gestionnaire central : configuration, maintenance, logiciels, services, sauvegardes et intégration Quiver. |
| [Sauvegarde1fichier](Sauvegarde1fichier) | Outils de sauvegarde cloud 1fichier. |
| [CorrectifBatterieBluetooth](CorrectifBatterieBluetooth) | Correctifs de remontée du niveau de batterie des périphériques. |
| [CorrectifsLinuxLoader](CorrectifsLinuxLoader) | Correctifs ciblés pour LinuxLoader. |
| [CGS](CGS) | Outils et ressources CGS. |
| [Kodi](Kodi) | Ressources et scripts Kodi. |
| [NettoyageDernieresParties](NettoyageDernieresParties) | Utilitaire de nettoyage de la liste des dernières parties. |
| [ShutdownScreensaver](ShutdownScreensaver) | Extinction automatique liée à l’écran de veille. |
| [install-patch-linuxloader-lindbergh-v1-TEST.sh](install-patch-linuxloader-lindbergh-v1-TEST.sh) | Correctif Lindbergh expérimental. |
| [visuels_ports_batocera_principaux.zip](visuels_ports_batocera_principaux.zip) | Pack de visuels des utilitaires principaux. |
| [visuels_ports_batocera_logiciels.zip](visuels_ports_batocera_logiciels.zip) | Pack de visuels des logiciels, dont Quiver. |

## Quiver DreamerCG

L’intégration permet de gérer les raccourcis et profils compatibles. Choisir la version du jeu correspondant au profil : Shadow of the Colossus (Windows), Ridge Racer 6 (Linux), Uncharted 1 à 3 (Windows, à tester). Le projet amont est [DreamerCG/Quiver-Batocera](https://github.com/DreamerCG/Quiver-Batocera).

## Visuels Ports

Les packs contiennent des ressources graphiques pour les fiches EmulationStation. Pour Quiver et le gestionnaire, la correspondance est : image et fanart = fanart, thumbnail = cover, marquee = logo.

## Précautions

Exécuter les commandes SSH en root uniquement sur une machine Batocera compatible. Lire la documentation du module et sauvegarder ses réglages et données avant toute modification. Les anciennes versions TEST sont conservées uniquement pour référence. Une connexion Internet est nécessaire pour les installations qui récupèrent des composants distants.

## Documentation et crédits

- [README.txt](README.txt) — version texte de cette présentation.
- [Issues GitHub](https://github.com/blondin-svg/blondin.rep/issues) — signalement des problèmes.
- Développement : Blondin / ChatGPT. Les logiciels et projets tiers restent associés à leurs auteurs respectifs.

---

**★ BLONDIN EDITION ★**
