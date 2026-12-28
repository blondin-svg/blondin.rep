#!/usr/bin/env python3
"""Gestionnaire Batocera 5.7 STABLE : installation complète depuis GitHub."""

import argparse
import fcntl
import hashlib
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import xml.etree.ElementTree as ET
import zipfile


REPOSITORY = "https://raw.githubusercontent.com/blondin-svg/blondin.rep/"
# Garder les scripts de référence sur une révision vérifiée.
SOURCE_REF = "ee74d9cf7ca42ad86b9c459784c9f9b64502198a"
SCRIPTS = {
    "v562": (
        "v5.6.2/install-gestionnaire-v5.6.2-COMPLET.py",
        "03cb1f8da98aa869186d3fd631d1f43e83dc0cab",
    ),
    "v57": (
        "v5.7/install-gestionnaire-v5.7-COMPLET.py",
        "43afa219e7f1f90f16bfb96ac8ee9fc0c548016c",
    ),
}
ARTWORK = "visuels_ports_batocera_logiciels.zip"
ROOT = Path("/userdata")


def download(url, target, max_bytes):
    subprocess.run(
        [
            "curl", "--fail", "--location", "--silent", "--show-error",
            "--retry", "2", "--connect-timeout", "20", "--max-time", "240",
            "--max-filesize", str(max_bytes), "--output", str(target), url,
        ],
        check=True,
    )


def load_script(directory, name):
    relative, expected = SCRIPTS[name]
    target = directory / f"{name}.py"
    download(f"{REPOSITORY}{SOURCE_REF}/GestionnaireBatocera/{relative}", target, 256 * 1024)
    data = target.read_bytes()
    blob = b"blob " + str(len(data)).encode() + b"\0" + data
    if hashlib.sha1(blob).hexdigest() != expected:
        raise RuntimeError(f"Empreinte du composant {name} incorrecte.")
    spec = importlib.util.spec_from_file_location(name, target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def attach_artwork(path, quiver, stable):
    # La v5.6.2 et la v5.7 utilisent le même ZIP, téléchargé une seule fois.
    images = quiver.archive_images(path)
    with zipfile.ZipFile(path) as artwork:
        for role in ("cover", "fanart", "logo"):
            stable._media_bytes(artwork, role)
    quiver.fetch_images = lambda: images

    def open_windows_art(request, *, timeout):
        if request.full_url != stable.WINDOWS_MEDIA_URL:
            raise RuntimeError(f"Archive inattendue : {request.full_url}")
        return path.open("rb")

    stable.urllib = SimpleNamespace(request=SimpleNamespace(
        Request=stable.urllib.request.Request,
        urlopen=open_windows_art,
    ))
    stable.ET = SimpleNamespace(**vars(ET))
    stable.ET.fromstring = stable.NS["doc"]


def install(quiver, stable, check):
    manager = stable.safe(ROOT / "system" / "gestionnaire-batocera.sh")
    helpers = manager.parent / "blondin-v4" / "helpers"
    ports = ROOT / "roms" / "ports"
    gamelist = stable.safe(ports / "gamelist.xml")
    if gamelist.exists() and stable.NS["doc"](stable.read(gamelist)).tag != "gameList":
        raise RuntimeError("Le gamelist Ports doit avoir une racine gameList.")
    stable.safe(ports / "Redemarrer-Windows.sh")
    for role in ("cover", "fanart", "logo"):
        stable.safe(ports / "images" / "Redemarrer-Windows" / f"{role}.png")

    needs_base = True
    if manager.exists():
        source = stable.read(manager).decode("utf-8")
        stable.read(helpers / "interface-v501.py")
        needs_base = stable.MARK not in source and "# BLONDIN SYSTEMES PERSONNALISES V57 TEST" not in source
        candidate = quiver.patch(source) if needs_base else source
        subprocess.run(["bash", "-n"], input=stable.patch(candidate).encode(), check=True)
    else:
        print("[INFO] Première installation du Gestionnaire.", flush=True)

    if check:
        stable.selftest()
    if needs_base:
        quiver.manager(check)
    if not check or not needs_base:
        stable.install(check)
    else:
        print("[OK] Composants et visuels vérifiés ; aucune installation effectuée.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Vérifier sans installer.")
    args = parser.parse_args()
    version = Path("/etc/os-release").read_text()
    if os.geteuid() != 0 or "batocera" not in version.lower() or not re.search(r"\b44\b", version):
        raise RuntimeError("Lancer en SSH root sur Batocera 44.")

    lock_dir = Path("/run/lock")
    lock_dir.mkdir(parents=True, exist_ok=True)
    with (lock_dir / "blondin-gestionnaire-v57.lock").open("a") as entry:
        fcntl.flock(entry, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with tempfile.TemporaryDirectory(prefix="blondin-v57-github-") as temp:
            directory = Path(temp)
            print("[INFO] Récupération du Gestionnaire v5.7 STABLE et de ses visuels…", flush=True)
            quiver = load_script(directory, "v562")
            stable = load_script(directory, "v57")
            artwork = directory / ARTWORK
            download(f"{REPOSITORY}main/{ARTWORK}", artwork, 40 * 1024 * 1024)
            attach_artwork(artwork, quiver, stable)
            install(quiver, stable, args.check)


if __name__ == "__main__":
    try:
        main()
    except BlockingIOError:
        sys.exit("[ERREUR] Une installation du Gestionnaire est déjà en cours.")
    except Exception as error:
        sys.exit(f"[ERREUR] {error}")
