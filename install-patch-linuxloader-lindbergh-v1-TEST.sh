#!/bin/bash
# Gestionnaire Batocera ★ BLONDIN EDITION ★
# Compatibilité historique : installer / vérifier / désinstaller le correctif LinuxLoader - Lindbergh, Batocera 44.
# Le Gestionnaire V5.3 utilise le composant embarqué et ne dépend plus de cet installateur.
set -euo pipefail

MODE="${1:-install}"
TARGET='/userdata/system/scripts/blondin-linuxloader-lindbergh.sh'
STATE_DIR='/userdata/system/blondin-linuxloader-patch'
LOG='/userdata/system/logs/correctif-linuxloader-lindbergh.log'
SOURCE_URL='https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/CorrectifsLinuxLoader/patch-linuxloader-lindbergh-v1-TEST.sh'
EXPECTED_SHA256='b3246b1543d86ec210ece41301364a263c5e7b8df1a49043713d6cbcc54ef7f4'

say(){ printf '%s\n' "$*"; }
valid_patch(){
  [[ -f "$TARGET" && ! -L "$TARGET" && -x "$TARGET" ]] || return 1
  printf '%s  %s\n' "$EXPECTED_SHA256" "$TARGET" | sha256sum -c - >/dev/null 2>&1
}
status(){
  if valid_patch; then
    say '[OK] Correctif LinuxLoader/Lindbergh actif et intègre.'
  elif [[ -e "$TARGET" || -L "$TARGET" ]]; then
    say '[ATTENTION] Hook present mais non conforme.'
  else
    say '[INFO] Correctif non installe.'
  fi
  [[ -f "$LOG" ]] && { say '[INFO] Dernieres operations :'; tail -n 8 "$LOG"; }
  return 0
}
case "$MODE" in
  status|verify|verifier) status; exit 0 ;;
  logs|journal) if [[ -f "$LOG" ]]; then tail -n 25 "$LOG"; else say '[INFO] Aucun journal.'; fi; exit 0 ;;
  install|uninstall) ;;
  *) say 'Usage : bash install-patch-linuxloader-lindbergh-v1-TEST.sh [install|status|logs|uninstall]' >&2; exit 2 ;;
esac

[[ "$(id -u)" -eq 0 ]] || { say '[ERREUR] Executer en root.' >&2; exit 1; }
for path in "$STATE_DIR" '/userdata/system/scripts' '/userdata/system/configs/emulationstation/scripts'; do
  [[ ! -L "$path" ]] || { say "[SECURITE] Lien symbolique interdit : $path" >&2; exit 1; }
done
[[ ! -L "$TARGET" ]] || { say '[SECURITE] Cible symbolique.' >&2; exit 1; }
mkdir -p -- "$STATE_DIR" '/userdata/system/scripts'

if [[ "$MODE" == uninstall ]]; then
  if [[ -e "$TARGET" ]]; then
    valid_patch || { say '[ATTENTION] Hook modifie : desinstallation refusee pour eviter de supprimer un fichier inconnu.'; exit 1; }
    rm -f -- "$TARGET"
    say '[OK] Hook LinuxLoader/Lindbergh desinstalle.'
  else
    say '[INFO] Hook deja absent.'
  fi
  say '[INFO] Journaux et sauvegardes des fichiers INI conserves.'
  exit 0
fi

if [[ ! -r /etc/os-release ]] || ! grep -qi 'batocera' /etc/os-release || ! grep -Eq '(^|[^0-9])44([^0-9]|$)' /etc/os-release; then
  say '[ERREUR] Ce correctif est reserve a Batocera 44.' >&2
  exit 1
fi
command -v curl >/dev/null || { say '[ERREUR] curl absent.' >&2; exit 1; }
command -v sha256sum >/dev/null || { say '[ERREUR] sha256sum absent.' >&2; exit 1; }
if valid_patch; then
  say '[OK] Correctif deja installe.'
else
  [[ ! -e "$TARGET" || -f "$TARGET" ]] || { say '[SECURITE] Cible inattendue.' >&2; exit 1; }
  tmp="$(mktemp '/userdata/system/scripts/.blondin-linuxloader.XXXXXX')"
  trap 'rm -f -- "${tmp:-}"' EXIT
  curl --fail --location --silent --show-error --retry 2 --connect-timeout 10 --max-time 60 "$SOURCE_URL" -o "$tmp"
  printf '%s  %s\n' "$EXPECTED_SHA256" "$tmp" | sha256sum -c - >/dev/null || { say '[ERREUR] Empreinte GitHub invalide.' >&2; exit 1; }
  bash -n "$tmp"
  if [[ -e "$TARGET" ]]; then
    previous="$STATE_DIR/hook-precedent-$(date '+%Y%m%d-%H%M%S')-$$.sh"
    cp -p -- "$TARGET" "$previous"
    cmp -s -- "$TARGET" "$previous" || { say '[ERREUR] Sauvegarde du hook impossible.' >&2; exit 1; }
    say "[INFO] Ancien hook sauvegarde : $previous"
  fi
  chmod 755 "$tmp"
  mv -f -- "$tmp" "$TARGET"
  trap - EXIT
  say "[OK] Hook installe : $TARGET"
fi

status
say '[INFO] Le correctif agira au prochain lancement Lindbergh, pas pendant cette installation.'
