#!/bin/bash
# Gestionnaire Batocera ★ BLONDIN EDITION ★
# Lanceur V5.7 STABLE corrigé — systèmes personnalisés
set -Eeuo pipefail
VERSION='v5.7 STABLE corrigée'
INSTALL_URL='https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.7/install-gestionnaire-v5.7-corrige.py'
INSTALL_GIT_BLOB='inclus-dans-le-depot'
INSTALL_SIZE=0
if [[ "$(id -u)" -ne 0 ]] || ! grep -qi batocera /etc/os-release || ! grep -Eq '(^|[^0-9])44([^0-9]|$)' /etc/os-release; then
  echo '[ERREUR] Batocera 44 et SSH root requis.' >&2
  exit 1
fi
for cmd in curl python3 mktemp; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "[ERREUR] Outil absent : $cmd" >&2; exit 1; }
done
TMP="$(mktemp /tmp/gestionnaire-blondin.XXXXXXXX)"
chmod 600 "$TMP"
trap 'rm -f -- "$TMP"' EXIT
printf '[INFO] Téléchargement du Gestionnaire %s...\n' "$VERSION"
curl --fail --location --silent --show-error --retry 3 --connect-timeout 20 --max-time 240 --output "$TMP" "$INSTALL_URL"
python3 - "$TMP" <<'PY'
import pathlib, sys
data = pathlib.Path(sys.argv[1]).read_bytes()
compile(data, sys.argv[1], 'exec')
print('[OK] Syntaxe Python vérifiée.')
PY
python3 "$TMP" --check
python3 "$TMP"
