GESTIONNAIRE BATOCERA ★ BLONDIN EDITION ★
V5.0.4 TEST — Batocera 44 uniquement

Installateur complet autonome basé sur V5.0.3 TEST.

NOUVEAUTÉS
- Ordre des systèmes > Ordre actuel : rapport paginé, molette de souris
  sur tout l'écran du rapport, gauche/droite, Page Up/Down, Home/End.
  Actions Première page, Dernière page et Retour toujours accessibles.
  En SSH, pager less si disponible.
- Personnaliser le bloc Arcade : libellé Ajouter un système.
  Le filtrage des systèmes visibles contenant des jeux reste inchangé.
- Conservation des préférences, associations Quiver et protections
  du bloc Arcade de la V5.0.3.
- Navigation rapide (bouton B) : diagnostic en lecture seule de
  l'exécutable ES et du réglage SortSystems. Aucun correctif B appliqué.

BOUTON B : LIMITATION
Le code ES utilise le même réglage interne SortSystems pour le tri
et le choix du menu latéral. Aucune méthode de configuration sûre
permettant de séparer ces comportements n'a été identifiée.
Conserver Trier les systèmes = NON. Aucun exécutable, métadonnée
constructeur/date ou service système n'est modifié pour ce bouton.

INSTALLATION
Fermer le Gestionnaire. En SSH root :
mkdir -p /userdata/saves/Installscripts
curl -fsSL https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.0.4-TEST/install-gestionnaire-v5.0.4-TEST-COMPLET.py -o /userdata/saves/Installscripts/install-gestionnaire-v5.0.4-TEST-COMPLET.py
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.4-TEST-COMPLET.py --check

Si le contrôle se termine sans erreur :
python3 /userdata/saves/Installscripts/install-gestionnaire-v5.0.4-TEST-COMPLET.py

Installation hors ligne : copier le même fichier autonome puis exécuter
les deux commandes Python. Aucune version précédente n'est nécessaire.
Empreinte Git : 1541253ee364d94473af618d8c88f8d0241639e7

Le contrôle vérifie la syntaxe, les points de raccordement et les tests
Arcade synthétiques hérités de V5.0.3. Le rendu interactif souris/manette
doit encore être essayé sur Batocera 44. Le contrôle n'a pas été exécuté
par l'auteur avant publication. Le lanceur permanent reste sur V5.0.1.

TESTS
1. Ordre actuel : atteindre la première et dernière page par souris
   et manette, utiliser les deux actions de saut et Retour.
2. Personnaliser le bloc Arcade : vérifier le libellé et le filtrage.
3. Vérifier que le tri natif reste sur NON et que l'ordre est conservé.
4. Navigation rapide : diagnostic uniquement ; bouton B non rétabli.
