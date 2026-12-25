#!/bin/bash
# BLONDIN EDITION — Redémarrer directement sous Windows
# À placer dans /userdata/roms/ports/

set -u

clear 2>/dev/null || true
echo "=========================================="
echo "     REDÉMARRER DIRECTEMENT SOUS WINDOWS"
echo "=========================================="
echo

if [[ "$(id -u)" != "0" ]]; then
    echo "[ERREUR] Ce raccourci doit être exécuté en root."
    read -r -n 1 -p "Appuyez sur une touche..." _
    exit 1
fi

if ! command -v efibootmgr >/dev/null 2>&1; then
    echo "[ERREUR] efibootmgr est introuvable."
    read -r -n 1 -p "Appuyez sur une touche..." _
    exit 1
fi

mapfile -t WINDOWS_ENTRIES < <(
    efibootmgr 2>/dev/null | sed -nE \
        's/^Boot([0-9A-Fa-f]{4})\*?[[:space:]]+Windows Boot Manager.*/\1/p'
)

if (( ${#WINDOWS_ENTRIES[@]} == 0 )); then
    echo "[ERREUR] Aucune entrée Windows Boot Manager détectée."
    echo
    efibootmgr 2>/dev/null || true
    read -r -n 1 -p "Appuyez sur une touche..." _
    exit 1
fi

if (( ${#WINDOWS_ENTRIES[@]} > 1 )); then
    echo "Plusieurs entrées Windows ont été détectées :"
    for i in "${!WINDOWS_ENTRIES[@]}"; do
        printf '  %d) Boot%s\n' "$((i + 1))" "${WINDOWS_ENTRIES[$i]}"
    done
    echo
    read -r -p "Choix [1-${#WINDOWS_ENTRIES[@]}] : " CHOICE
    if ! [[ "$CHOICE" =~ ^[0-9]+$ ]] || (( CHOICE < 1 || CHOICE > ${#WINDOWS_ENTRIES[@]} )); then
        echo "[INFO] Annulé."
        exit 0
    fi
    WINDOWS_BOOT="${WINDOWS_ENTRIES[$((CHOICE - 1))]}"
else
    WINDOWS_BOOT="${WINDOWS_ENTRIES[0]}"
fi

echo
echo "Entrée sélectionnée : Windows Boot Manager (Boot$WINDOWS_BOOT)"
echo "Le prochain démarrage sera effectué sous Windows."
echo

if ! efibootmgr -n "$WINDOWS_BOOT"; then
    echo "[ERREUR] Impossible de définir le prochain démarrage."
    read -r -n 1 -p "Appuyez sur une touche..." _
    exit 1
fi

echo "[OK] Windows sera lancé au prochain démarrage."
sleep 1
shutdown -r now

