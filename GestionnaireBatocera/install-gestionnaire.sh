#!/bin/bash
# Gestionnaire Batocera ★ BLONDIN EDITION ★
# Lanceur permanent — v5.7 STABLE, installation complète ou mise à niveau.
# Le script est vérifié par taille, empreinte Git et syntaxe avant exécution.
set -Eeuo pipefail
VERSION='v5.7 STABLE'
INSTALL_URL='https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/GestionnaireBatocera/v5.7/install-gestionnaire-v5.7-COMPLET-AUTONOME.py'
INSTALL_GIT_BLOB='1d2b51b99a6ec6ac4372f3db348f0de128e02dcb'
INSTALL_SIZE=5354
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
printf '[INFO] Téléchargement du Gestionnaire %s...
' "$VERSION"
curl --fail --location --silent --show-error --retry 3 --connect-timeout 20 --max-time 240 --output "$TMP" "$INSTALL_URL"
python3 - "$TMP" "$INSTALL_GIT_BLOB" "$INSTALL_SIZE" <<'PY'
import hashlib, pathlib, sys
data = pathlib.Path(sys.argv[1]).read_bytes()
h = hashlib.sha1()
h.update(b'blob ')
h.update(str(len(data)).encode())
h.update(bytearray([0]))
h.update(data)
actual = h.hexdigest()
expected = sys.argv[2]
if actual != expected or len(data) != int(sys.argv[3]):
    raise SystemExit('[ERREUR] Empreinte ou taille incorrecte pour l’installateur téléchargé.')
compile(data, sys.argv[1], 'exec')
print('[OK] Syntaxe Python vérifiée.')
PY
python3 "$TMP" "$@"
