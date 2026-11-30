#!/usr/bin/env python3
# Correctif Batterie Bluetooth - BLONDIN EDITION - V1.0
# Batocera 44. Standalone, no extra packages, reversible bind mount.
import os
import re
import sys
import time
import shutil
import stat
import tempfile
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
import fcntl

VERSION = "1.0"
BASE = Path("/userdata/system/blondin-batterie-bluetooth")
HELPER = BASE / "correctif.py"
WRAPPER = BASE / "batocera-padsinfo"
SERVICE = Path("/userdata/system/services/batterie_bluetooth_blondin")
RUN = Path("/run/blondin-batterie-bluetooth")
ORIGINAL = RUN / "batocera-padsinfo-original"
BACKUP = BASE / "batocera-padsinfo-original"
TARGET_FILE = BASE / "target"
MARKER = "# BLONDIN BATTERIE BLUETOOTH V1.0"
ANSI = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')

def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""

def run(args, timeout=3):
    try:
        p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=timeout, env=dict(os.environ, LC_ALL="C"))
        return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""

def identity(text):
    if re.fullmatch(r'(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}|[0-9a-fA-F]{12}',text or ''):
        return re.sub(r'[^0-9a-fA-F]', '', text).lower()
    return ""

def namekey(name):
    return " ".join(re.findall(r'\w+', name.casefold()))

def connected_batteries(call=run):
    deadline = time.monotonic() + 6
    def bt(*args):
        remain = deadline - time.monotonic()
        return ANSI.sub("",call(["bluetoothctl", *args], min(2.5, remain))) if remain > 0 else ""
    raw = bt("devices", "Connected")
    devices = []
    seen = set()
    # Accept both normal and concatenated Device lines.
    for m in re.finditer(r'Device\s+((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})\b',raw):
        address = m[1]
        ident = identity(address)
        if ident in seen:
            continue
        seen.add(ident)
        data = bt("info",address)
        if not re.search(r'(?m)^\s*Connected:\s*yes\s*$',data):
            continue
        pct = re.search(r'(?m)^\s*Battery Percentage:\s*(0[xX][0-9a-fA-F]+|[0-9]+)(?:\s*\(([0-9]+)\))?\s*%?\s*$',data)
        label = re.search(r'(?m)^\s*Name:\s*(.+)$',data) or re.search(r'(?m)^\s*Alias:\s*(.+)$',data)
        if not pct or not label:
            continue
        n = int(pct[1],16 if pct[1].lower().startswith("0x") else 10)
        if not 0 <= n <= 100 or (pct[2] is not None and n != int(pct[2])):
            continue
        devices.append((ident,label[1].strip(),n))
    return devices

def sdl_inputs(raw, root=Path("/sys/class/input")):
    pads = []
    seen = set()
    for line in raw.splitlines():
        m = re.fullmatch(r'(/dev/input/event[0-9]+)\s+([0-9]+)',line.strip())
        if not m or m[1] in seen:
            continue
        seen.add(m[1])
        inp = root / Path(m[1]).name / "device"
        name = read(inp / "name")
        bus = read(inp / "id/bustype").lower()
        ids = set()
        ident = identity(read(inp / "uniq"))
        if ident:
            ids.add(ident)
        # Input's HID ancestor may expose the MAC as HID_UNIQ.
        try:
            actual = inp.resolve()
            for parent in (actual, *list(actual.parents)[:5]):
                data = read(parent / "uevent")
                for value in re.findall(r'(?m)^HID_UNIQ=(.*)$',data):
                    ident = identity(value.strip())
                    if ident:
                        ids.add(ident)
                if not bus:
                    match = re.search(r'(?m)^HID_ID=([0-9A-Fa-f]{4}):',data)
                    if match:
                        bus = match[1].lower()
        except OSError:
            pass
        # Never assign Bluetooth data to a USB/wired SDL input.
        if bus in ("0005","5"):
            pads.append(dict(device=m[1],id=m[2],name=name,ids=ids))
    return pads

def valid_battery(value):
    return bool(re.fullmatch(r'[0-9]{1,3}',value or '')) and 0 <= int(value) <= 100

def augment(native, pads, devices):
    try:
        root = ET.fromstring(native)
    except (ET.ParseError,ValueError):
        return native, []
    if root.tag != "pads":
        return native, []
    changes = []
    for pad in pads:
        existing = [e for e in root.findall("pad") if e.get("device") == pad["device"]]
        if any(valid_battery(e.get("battery")) for e in existing):
            continue
        candidates = [d for d in devices if d[0] in pad["ids"]]
        if not candidates and not pad["ids"] and pad["name"]:
            # Name fallback only for unique Bluetooth SDL input and device.
            key = namekey(pad["name"])
            if sum(namekey(p["name"]) == key for p in pads) == 1:
                candidates = [d for d in devices if namekey(d[1]) == key]
        if len(candidates) != 1:
            continue
        ident, name, pct = candidates[0]
        if sum(ident in p["ids"] for p in pads) > 1:
            continue
        e = existing[0] if existing else ET.SubElement(root,"pad")
        if not existing:
            e.set("device",pad["device"])
            e.set("name",pad["name"] or name)
            e.set("id",pad["id"])
        e.set("battery",str(pct))
        # BlueZ Battery1 provides percentage, not charge status.
        if not e.get("status"):
            e.set("status","Unknown")
        changes.append((pad["device"],pad["name"] or name,pct))
    if not changes:
        return native, []
    if hasattr(ET,"indent"):
        ET.indent(root,space="  ")
    return '<?xml version="1.0"?>\n'+ET.tostring(root,encoding="unicode")+"\n",changes

def proxy(original, args=()):
    if args:
        os.execv("/bin/sh",["/bin/sh",str(original),*args])
    # Keep native output if supplementary detection fails.
    p = subprocess.run(["/bin/sh",str(original)], stdout=subprocess.PIPE)
    native = p.stdout.decode("utf-8","replace")
    if p.returncode != 0:
        sys.stdout.buffer.write(p.stdout)
        return p.returncode
    try:
        pads = sdl_inputs(run(["sdl2-jstest","--infopath"]))
        tree = ET.fromstring(native)
        complete = {e.get("device") for e in tree.findall("pad") if valid_battery(e.get("battery"))}
        if any(pad["device"] not in complete for pad in pads):
            result,_ = augment(native,pads,connected_batteries())
            sys.stdout.write(result)
        else:
            sys.stdout.buffer.write(p.stdout)
    except Exception:
        sys.stdout.buffer.write(p.stdout)
    return 0

def self_test():
    native = '<?xml version="1.0"?>\n<pads><pad device="/dev/input/event14" id="1" name="Pro Controller" battery="50" status="Discharging"/></pads>\n'
    ident = "020000000001"
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"event12"/"device"
        (path/"id").mkdir(parents=True)
        (path/"id/bustype").write_text("0005\n")
        (path/"name").write_text("8BitDo Ultimate 2 Wireless\n")
        (path/"uniq").write_text("02:00:00:00:00:01\n")
        pads = sdl_inputs("/dev/input/event12 0\n",Path(d))
        assert len(pads) == 1 and pads[0]["ids"] == {ident}
        (path/"id/bustype").write_text("0003\n")
        assert not sdl_inputs("/dev/input/event12 0\n",Path(d))
    def fake(args, timeout):
        if args[1] == "devices":
            return "Device 02:00:00:00:00:02 ClavierDevice 02:00:00:00:00:01 8BitDo\n"
        if args[-1].endswith("01"):
            return "Name: 8BitDo Ultimate 2 Wireless\nConnected: yes\nBattery Percentage: 0x4e (78)\n"
        return "Name: Clavier\nConnected: no\nBattery Percentage: 0x37 (55)\n"
    bt = connected_batteries(fake)
    assert bt == [(ident,"8BitDo Ultimate 2 Wireless",78)]
    result, changes = augment(native,pads,bt)
    assert changes == [("/dev/input/event12","8BitDo Ultimate 2 Wireless",78)]
    root = ET.fromstring(result)
    assert root.find("pad").get("battery") == "50"
    assert root.findall("pad")[1].get("battery") == "78"
    assert root.findall("pad")[1].get("id") == "0"
    assert augment(result,pads,bt) == (result,[])
    assert augment(native,pads,[]) == (native,[])
    assert augment(native,pads,[(ident,"Pad",0)])[1][0][2] == 0
    assert augment(native,[dict(pads[0],ids={"020000000099"})],bt) == (native,[])
    assert augment("invalid",pads,bt) == ("invalid",[])
    assert augment(native,[dict(pads[0],ids=set())],bt)[1]
    assert not augment(native,[dict(pads[0],ids=set()),dict(pads[0],device="/dev/input/event15",ids=set())],bt)[1]
    print("[OK] Tests simulés : HID natif, Bluetooth 78 %, 0 %, SDL, doublons, USB et ambiguïtés.")

def require_batocera():
    if os.geteuid() != 0 or "batocera" not in read("/etc/os-release").lower() or not re.search(r'\b44\b',read("/etc/os-release")):
        raise RuntimeError("Batocera 44 et SSH root requis.")
    for cmd in ("batocera-padsinfo","batocera-services","sdl2-jstest","bluetoothctl","mount","umount"):
        if not shutil.which(cmd):
            raise RuntimeError("Commande absente : "+cmd)

def target():
    found = shutil.which("batocera-padsinfo")
    if not found:
        raise RuntimeError("batocera-padsinfo introuvable.")
    return Path(found).resolve()

def mounted(path):
    # /usr/bin/... has no spaces on Batocera, but decode mountinfo anyway.
    for line in read("/proc/self/mountinfo").splitlines():
        fields = line.split()
        if len(fields) > 4 and re.sub(r'\\([0-7]{3})',lambda m:chr(int(m[1],8)),fields[4]) == str(path):
            return True
    return False

def ours(path):
    try:
        return mounted(path) and os.path.samefile(path,WRAPPER)
    except OSError:
        return False

def execute(*args):
    subprocess.run([str(a) for a in args],check=True)

def native_file(path):
    if ours(path):
        if not ORIGINAL.is_file():
            raise RuntimeError("Copie native introuvable.")
        return ORIGINAL
    if mounted(path):
        raise RuntimeError("Montage tiers déjà présent ; aucun changement.")
    return path

def service_start():
    path = Path(read(TARGET_FILE))
    if path != target():
        raise RuntimeError("Chemin système modifié ; réinstaller le correctif.")
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if ours(path):
            print("[OK] Correctif déjà actif.")
            return
        original = native_file(path)
        # Each boot captures the currently supplied native script, not an old copy.
        if MARKER in read(original):
            raise RuntimeError("Script natif inattendu.")
        shutil.copy2(original,ORIGINAL)
        try:
            execute("mount","--bind",WRAPPER,path)
            if not ours(path):
                raise RuntimeError("Montage non vérifié.")
        except Exception:
            if ours(path):
                execute("umount",path)
            raise
    print("[OK] Correctif actif (montage temporaire, système intact).")

def service_stop():
    if not TARGET_FILE.exists():
        return
    path = Path(read(TARGET_FILE))
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if ours(path):
            execute("umount",path)
        elif mounted(path):
            raise RuntimeError("Montage tiers détecté : laissé intact.")
    # Retain native runtime copy for any proxy already executing.
    print("[OK] Script natif rétabli.")

def status():
    path = target()
    print("Correctif :", "ACTIF" if ours(path) else "INACTIF")
    print("Cible :", path)
    if SERVICE.exists():
        print("Service :", SERVICE.name)

def diagnostic():
    self_test()
    require_batocera()
    path = target()
    original = native_file(path)
    native = run(["/bin/sh",str(original)])
    if not native:
        raise RuntimeError("Impossible de lire la sortie native.")
    if ET.fromstring(native).tag != "pads":
        raise RuntimeError("XML natif inattendu.")
    pads = sdl_inputs(run(["sdl2-jstest","--infopath"]))
    devices = connected_batteries()
    result, changes = augment(native,pads,devices)
    print("\n--- XML natif ---\n"+native)
    print("--- XML proposé ---\n"+result)
    for dev,name,pct in changes:
        print("[OK] Complément Bluetooth :",name,dev,str(pct)+" %")
    if not changes:
        print("[INFO] Aucun complément : niveau déjà natif, manette absente ou correspondance non sûre.")
        for p in pads:
            print("  SDL Bluetooth :",p["device"],p["id"],p["name"])
        for _,name,pct in devices:
            print("  BlueZ :",name,str(pct)+" %")
    print("[OK] Vérification seule : aucun fichier système modifié.")

def install():
    require_batocera()
    self_test()
    path = target()
    if BASE.exists() or SERVICE.exists():
        if read(TARGET_FILE) == str(path) and MARKER in read(WRAPPER) and MARKER in read(SERVICE) and HELPER.is_file():
            service_start()
            execute("batocera-services","enable",SERVICE.name)
            print("[OK] Correctif déjà installé.")
            return
        raise RuntimeError("Installation ou fichiers préexistants inattendus ; aucun écrasement.")
    original = native_file(path)
    if not run(["/bin/sh",str(original)]):
        raise RuntimeError("Script natif non exploitable.")
    BASE.mkdir(mode=0o700,parents=True)
    try:
        shutil.copy2(original,BACKUP)
        shutil.copy2(Path(__file__).resolve(),HELPER)
        TARGET_FILE.write_text(str(path)+"\n")
        WRAPPER.write_text("#!/bin/sh\n"+MARKER+"\nexec python3 '"+str(HELPER)+"' --proxy \"$@\"\n")
        WRAPPER.chmod(0o755)
        SERVICE.parent.mkdir(parents=True,exist_ok=True)
        SERVICE.write_text("#!/bin/sh\n"+MARKER+"\ncase \"$1\" in\n start|stop|status) exec python3 '"+str(HELPER)+"' --service-\"$1\";;\n *) exit 1;;\nesac\n")
        SERVICE.chmod(0o755)
        service_start()
        execute("batocera-services","enable",SERVICE.name)
    except Exception:
        if ours(path):
            service_stop()
        if SERVICE.exists() and MARKER in read(SERVICE):
            execute("batocera-services","disable",SERVICE.name)
            SERVICE.unlink()
        shutil.rmtree(BASE)
        raise
    print("[OK] Correctif Batterie Bluetooth V1.0 installé et activé.")
    print("Sauvegarde native :",BACKUP)
    print("Aucun redémarrage automatique. Vérifier batocera-padsinfo puis EmulationStation.")

def uninstall():
    require_batocera()
    if not BASE.exists() and not SERVICE.exists():
        print("[OK] Correctif absent.")
        return
    if MARKER not in read(WRAPPER) or MARKER not in read(SERVICE):
        raise RuntimeError("Fichiers non reconnus ; désinstallation annulée.")
    service_stop()
    execute("batocera-services","disable",SERVICE.name)
    SERVICE.unlink()
    shutil.rmtree(BASE)
    print("[OK] Correctif désinstallé. Script système original rétabli.")

def main():
    args = sys.argv[1:]
    if args and args[0] == "--proxy":
        return proxy(ORIGINAL,args[1:])
    if args == ["--self-test"]:
        self_test()
    elif args == ["--check"]:
        diagnostic()
    elif args == ["--status"] or args == ["--service-status"]:
        status()
    elif args == ["--service-start"]:
        service_start()
    elif args == ["--service-stop"]:
        service_stop()
    elif args == ["--uninstall"]:
        uninstall()
    elif not args or args == ["--install"]:
        install()
    else:
        raise RuntimeError("Options : --check, --install, --status, --uninstall, --self-test")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("[ERREUR]",e,file=sys.stderr)
        sys.exit(1)
