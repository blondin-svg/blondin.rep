#!/bin/bash
# Gestionnaire Batocera ★ BLONDIN EDITION ★
# Lanceur universel : récupère le dernier installateur stable publié.
set -Eeuo pipefail

BASE_URL='https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera'
VERSION_FILE="$BASE_URL/latest.txt"

if [[ "$(id -u)" -ne 0 ]] || ! grep -qi batocera /etc/os-release; then
  echo '[ERREUR] Batocera et SSH root requis.' >&2
  exit 1
fi

for cmd in curl python3 mktemp; do
  command -v "$cmd" >/dev/null 2>&1 || {
    echo "[ERREUR] Outil absent : $cmd" >&2
    exit 1
  }
done

TMP="$(mktemp /tmp/gestionnaire-blondin.XXXXXXXX.py)"
trap 'rm -f -- "$TMP"' EXIT

RELATIVE_PATH="$(curl --fail --location --silent --show-error --retry 3 --connect-timeout 20 --max-time 60 "$VERSION_FILE" | tr -d '
')"
if [[ ! "$RELATIVE_PATH" =~ ^v[0-9]+\.[0-9]+/install-gestionnaire-v[0-9]+\.[0-9]+\.[0-9]+-AUTONOME\.py$ ]]; then
  echo '[ERREUR] Pointeur de version GitHub invalide.' >&2
  exit 1
fi

INSTALL_URL="$BASE_URL/$RELATIVE_PATH"
echo "[INFO] Téléchargement du Gestionnaire depuis : $RELATIVE_PATH"
curl --fail --location --silent --show-error --retry 3 --connect-timeout 20 --max-time 300 --output "$TMP" "$INSTALL_URL"
python3 - "$TMP" <<'PY'
import pathlib, sys
data = pathlib.Path(sys.argv[1]).read_bytes()
compile(data, sys.argv[1], 'exec')
print('[OK] Syntaxe Python vérifiée.')
PY
exec python3 "$TMP" "$@"
