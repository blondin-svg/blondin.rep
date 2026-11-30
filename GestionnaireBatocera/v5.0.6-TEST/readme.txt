GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.0.6 TEST — Batocera 44

Installateur complet autonome basé sur V5.0.5 TEST.

NOUVEAUTÉS
Maintenance > Infos et diagnostics > Informations système.
Rubrique BATTERIE / PÉRIPHÉRIQUES, dans le rapport existant.
- Détection dynamique des batteries HID (clavier, souris, manettes).
- Lecture locale de /sys/class/power_supply, même source que batocera-info.
- Nom, pourcentage et jauge de dix segments.
- Vert 51–100 %, jaune/orange 21–50 %, rouge 0–20 %.
- Si seul le niveau qualitatif du pilote est disponible, estimation
  signalée par ≈ (critical 5, low 25, normal 50, high 75, full 100).
- Périphériques signalés absents ou sans donnée exploitable ignorés.
- Batterie interne du Steam Deck conservée, distincte des périphériques.
- Actualisation à chaque ouverture et à chaque action Actualiser.
- Présentation paginée existante, deux colonnes lorsque la largeur suffit.
- Aucun logiciel supplémentaire ni service en arrière-plan.
- Les autres fonctionnalités et réglages de V5.0.5 sont conservés.
  Vue constructeur native et bouton B d'EmulationStation non résolus.

INSTALLATION
Fermer le Gestionnaire. En SSH root :
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.0.6-TEST/install-gestionnaire-v5.0.6-TEST-COMPLET.py -o /userdata/saves/Installscripts/install-gestionnaire-v5.0.6-TEST-COMPLET.py
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.6-TEST-COMPLET.py --check

Si le contrôle réussit :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.6-TEST-COMPLET.py

Installation hors ligne : copier le même fichier Python autonome.
Aucune version précédente requise.
Le contrôle inclut les tests Arcade et manette précédents ainsi que
des données de batteries HID simulées, seuils et largeur du rapport.
Les tests ne sont pas exécutés par l'auteur avant publication :
la vérification SSH et l'essai réel restent indispensables.
Le lanceur permanent reste inchangé.
Empreinte Git : 87b16c0d330159bcae1660bf6bc6118138f6bdea
