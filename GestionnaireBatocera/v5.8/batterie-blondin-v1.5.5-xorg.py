#!/usr/bin/env python3
# Correctif Batterie Bluetooth - BLONDIN EDITION - V1.5.4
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

VERSION = "1.5.5"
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


# V1.5.1 : distinguish numeric reports from capacity-level estimates.
# Preserve native XML for normal callers; metadata is restricted to our overlay.
CAPACITY_LEVELS={"full":100,"high":75,"normal":50,"low":25,"critical":5}

def power_reports(paths,inputs=Path("/sys/class/input"),supplies=Path("/sys/class/power_supply")):
    nodes={}
    for path in paths:
        if not re.fullmatch(r"/dev/input/event[0-9]+",path):continue
        try:nodes[path]=(inputs/Path(path).name/"device").resolve(strict=True)
        except OSError:pass
    matches={}
    for supply in supplies.glob("*"):
        props=dict(line.split("=",1) for line in read(supply/"uevent").splitlines() if "=" in line)
        def value(key,file):return props.get("POWER_SUPPLY_"+key,"").strip() or read(supply/file)
        if value("TYPE","type").lower()!="battery" or value("SCOPE","scope").lower()=="system":continue
        if value("ONLINE","online")=="0" or value("PRESENT","present")=="0":continue
        # A power supply must belong to the exact input device or a HID ancestor,
        # not merely to a common USB controller or an identically named pad.
        owners=set()
        try:
            dev=(supply/"device").resolve(strict=True)
            if dev.name and (dev/"uevent").exists():owners.add(dev)
        except OSError:pass
        try:
            actual=supply.resolve(strict=True)
            if actual.parent.name=="power_supply":owners.add(actual.parent.parent)
        except OSError:pass
        matched=[p for p,node in nodes.items() if any(owner==node or owner in node.parents for owner in owners)]
        if len(matched)!=1:continue
        p=matched[0]
        capacity=value("CAPACITY","capacity")
        level=value("CAPACITY_LEVEL","capacity_level").lower()
        status=value("STATUS","status")
        if valid_battery(capacity):report=(int(capacity),False,"Linux numérique",status)
        elif level in CAPACITY_LEVELS:report=(CAPACITY_LEVELS[level],True,"Linux "+level,status)
        else:continue
        matches.setdefault(p,[]).append(report)
    # Conflicting supplies are not guessed.
    return {p:rs[0] for p,rs in matches.items() if len(set(rs))==1}

def exact_bt_reports(pads,devices):
    reports={}
    for pad in pads:
        candidates=[d for d in devices if d[0] in pad["ids"]]
        if len(candidates)!=1:continue
        ident,_,pct=candidates[0]
        if sum(ident in p["ids"] for p in pads)!=1:continue
        reports[pad["device"]]=(pct,False,"BlueZ","")
    return reports

def select_battery(native,power,bluez):
    if power is not None and not power[1]:return power
    if bluez is not None:return bluez
    if power is not None:return power
    if valid_battery(native):return int(native),False,"Batocera (précision non vérifiée)",""
    return None

def battery_xml(native,sdl,pads,devices,power,metadata=False):
    # Existing name fallback remains available only when native data is missing.
    merged,_=augment(native,pads,devices)
    root=ET.fromstring(merged)
    if root.tag!="pads":return native
    bt=exact_bt_reports(pads,devices)
    pad_info={p["device"]:p for p in pads}
    paths={}
    for line in sdl.splitlines():
        m=re.fullmatch(r"(/dev/input/event[0-9]+)\s+([0-9]+)",line.strip())
        if m:paths[m[1]]=m[2]
    for path,index in paths.items():
        existing=[e for e in root.findall("pad") if e.get("device")==path]
        if len(existing)>1:continue
        e=existing[0] if existing else None
        report=select_battery(e.get("battery") if e is not None else None,power.get(path),bt.get(path))
        if report is None:continue
        pct,approx,source,status=report
        if e is None:
            e=ET.SubElement(root,"pad",device=path,id=index,name=pad_info.get(path,{}).get("name") or read(Path("/sys/class/input")/Path(path).name/"device/name") or "Manette")
        e.set("battery",str(pct))
        if status:e.set("status",status)
        elif not e.get("status"):e.set("status","Unknown")
        if metadata:
            e.set("blondin_approx","1" if approx else "0")
            e.set("blondin_source",source)
    if hasattr(ET,"indent"):ET.indent(root,space="  ")
    return '<?xml version="1.0"?>\n'+ET.tostring(root,encoding="unicode")+"\n"

class ApproximatePercent(int):
    def __str__(self):return "~"+str(int(self))

def percent_label(pct):
    return str(pct)+"%"

def test151():
    assert select_battery("50",(50,True,"Linux normal",""),None)[1]
    assert select_battery("50",(50,True,"Linux normal",""),(91,False,"BlueZ",""))[:2]==(91,False)
    assert select_battery("93",None,(91,False,"BlueZ",""))[0]==91
    assert select_battery("93",(89,False,"Linux numérique",""),(91,False,"BlueZ",""))[0]==89
    assert select_battery("0",None,None)[0]==0
    assert select_battery(None,None,None) is None
    a="/dev/input/event18";b="/dev/input/event21";c="/dev/input/event19"
    sdl=a+" 0\n"+c+" 1\n"+b+" 2\n"
    native='<pads><pad device="'+a+'" battery="50"/><pad device="'+b+'" battery="50"/><pad device="'+c+'" battery="93"/></pads>'
    pads=[dict(device=a,id="0",name="Pro Controller",ids={"010000000001"}),
          dict(device=b,id="2",name="Pro Controller",ids={"010000000002"}),
          dict(device=c,id="1",name="8BitDo Ultimate 2 Wireless",ids={"010000000003"})]
    bt=[("010000000003","8BitDo Ultimate 2 Wireless",91)]
    power={a:(50,True,"Linux normal","Discharging"),b:(50,True,"Linux normal","Discharging")}
    out=battery_xml(native,sdl,pads,bt,power,True)
    rows=controller_preview_rows(out,sdl,True)
    assert [percent_label(r[2]) for r in rows]==["~50%","91%","~50%"]
    assert isinstance(rows[0][2],ApproximatePercent) and rows[0][2]==50
    assert "blondin_approx" not in battery_xml(native,sdl,pads,bt,power,False)
    assert not exact_bt_reports([pads[0],dict(pads[1],ids=pads[0]["ids"])],[("010000000001","Pad",99)])
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);inputs=root/"inputs";supplies=root/"supplies"
        inputs.mkdir();supplies.mkdir()
        for event,idx in (("event18",1),("event21",2)):
            hid=root/("hid%d"%idx);node=hid/"input";node.mkdir(parents=True)
            (hid/"uevent").write_text("HID_ID=0005:057E:2009\n")
            ep=inputs/event;ep.mkdir();(ep/"device").symlink_to(node)
            supply=supplies/("battery%d"%idx);supply.mkdir();(supply/"device").symlink_to(hid)
            (supply/"uevent").write_text("POWER_SUPPLY_TYPE=Battery\nPOWER_SUPPLY_SCOPE=Device\nPOWER_SUPPLY_CAPACITY_LEVEL="+("Normal" if idx==1 else "High")+"\n")
        reports=power_reports([a,b],inputs,supplies)
        assert reports[a][:2]==(50,True) and reports[b][:2]==(75,True)
        (supplies/"battery2"/"capacity").write_text("82\n")
        assert power_reports([a,b],inputs,supplies)[b][:2]==(82,False)
    print("[OK] Tests V1.5.1 : sources numériques, paliers, deux Pro Controller distincts et indicateur approximatif.")


def proxy(original, args=()):
    metadata=tuple(args)==("--blondin-overlay-battery",)
    if args and not metadata:
        os.execv("/bin/sh",["/bin/sh",str(original),*args])
    # Keep native output if supplementary detection fails.
    p = subprocess.run(["/bin/sh",str(original)], stdout=subprocess.PIPE)
    native = p.stdout.decode("utf-8","replace")
    if p.returncode != 0:
        sys.stdout.buffer.write(p.stdout)
        return p.returncode
    try:
        sdl=run(["sdl2-jstest","--infopath"])
        pads=sdl_inputs(sdl)
        paths=[m[1] for line in sdl.splitlines() if (m:=re.fullmatch(r"(/dev/input/event[0-9]+)\s+([0-9]+)",line.strip()))]
        power=power_reports(paths)
        devices=connected_batteries() if pads else []
        sys.stdout.write(battery_xml(native,sdl,pads,devices,power,metadata))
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

def native_service_start():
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

def native_service_stop():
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

def service_start():
    native_service_start()
    launch_start()
    if read(MODE_FILE)=="couleurs":overlay_start()

def service_stop():
    overlay_stop()
    launch_stop()
    native_service_stop()

def status():
    path = target()
    print("Version :",VERSION)
    print("Correctif :", "ACTIF" if ours(path) else "INACTIF")
    print("Bordure estimée :",gun_border_state())
    print("Cible :", path)
    print("Mode demandé :",display_mode())
    print("Mode effectif :",effective_mode())
    print("Thème actif :",active_theme())
    print("Position horloge :",read(CLOCK_CONFIG) or "automatique / secours")
    players_status()
    print("Surcouche :", "ACTIVE" if overlay_pid() else "INACTIVE")
    overlay_status()
    print("Focus automatique :", "DÉSACTIVÉ" if FOCUS_DISABLED.exists() else (focus_result() or "en attente"))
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

def install_native():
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
    print("[OK] Composant natif du correctif installé et activé.")
    print("Sauvegarde native :",BACKUP)
    print("Aucun redémarrage automatique. Vérifier batocera-padsinfo puis EmulationStation.")

def uninstall_native():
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


# V1.1 : complément graphique Wayland.
def graphical_env():
    # Batocera Xorg: do not inherit stale Wayland variables from the shell.
    if os.environ.get("XDG_SESSION_TYPE", "").casefold() == "x11" or (
        os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY")
    ):
        os.environ.pop("WAYLAND_DISPLAY", None)
        os.environ.pop("XDG_RUNTIME_DIR", None)
        os.environ.setdefault("DISPLAY", ":0")
        os.environ["GDK_BACKEND"] = "x11"
        return
    for comm in ("emulationstation","labwc"):
        for p in Path("/proc").glob("[0-9]*"):
            if read(p/"comm") != comm:
                continue
            try:
                env = dict(x.split("=",1) for x in (p/"environ").read_bytes().decode(errors="replace").split("\0") if "=" in x)
                for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR","DISPLAY","XDG_SESSION_TYPE"):
                    if env.get(k):
                        os.environ[k]=env[k]
                if all(os.environ.get(k) for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR")):
                    break
            except OSError:
                pass
        if all(os.environ.get(k) for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR")):
            break
    if os.environ.get("XDG_SESSION_TYPE", "").casefold() == "x11" or (
        os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY")
    ):
        os.environ.pop("WAYLAND_DISPLAY", None)
        os.environ.pop("XDG_RUNTIME_DIR", None)
        os.environ.setdefault("DISPLAY", ":0")
        os.environ["GDK_BACKEND"] = "x11"
        return
    os.environ.setdefault("WAYLAND_DISPLAY","wayland-0")
    os.environ.setdefault("XDG_RUNTIME_DIR","/var/run")
    os.environ["GDK_BACKEND"]="wayland"

def hid_peripherals(root=Path("/sys/class/power_supply"), inputs=Path("/sys/class/input")):
    rows=[]
    def properties(path):
        return dict(line.split("=",1) for line in read(path).splitlines() if "=" in line)
    known={"logitech g502 x plus":"mouse","g502 x plus":"mouse",
           "logitech mx keys s":"keyboard","mx keys s":"keyboard"}
    for p in sorted(root.glob("*")):
        info=properties(p/"uevent")
        def value(key,filename):
            return info.get("POWER_SUPPLY_"+key,"").strip() or read(p/filename)
        if value("TYPE","type").casefold()!="battery":
            continue
        if value("ONLINE","online")=="0" or value("PRESENT","present")=="0":
            continue
        scope=value("SCOPE","scope").casefold()
        if scope=="system" or re.fullmatch(r"BAT[0-9]+",p.name,re.I):
            continue
        capacity=value("CAPACITY","capacity")
        if not valid_battery(capacity):
            continue
        dev=(p/"device").resolve()
        name=properties(dev/"uevent").get("HID_NAME","").strip() or value("MODEL_NAME","model_name")
        if not name:continue
        role=known.get(namekey(name))
        # Explicit model identity takes priority over composite HID interfaces.
        if role:
            if not namekey(name).startswith("logitech "):name="Logitech "+name
            rows.append((role,name,int(capacity)))
            continue
        roles=set()
        for event in inputs.glob("event*"):
            try:
                node=event.resolve()
                if dev not in node.parents:continue
                out=run(["udevadm","info","--query=property","--path",str(node)],0.8)
                if "ID_INPUT_KEYBOARD=1" in out.splitlines():roles.add("keyboard")
                if "ID_INPUT_MOUSE=1" in out.splitlines():roles.add("mouse")
            except OSError:continue
        if len(roles)==1:
            rows.append((next(iter(roles)),name,int(capacity)))
        elif roles:print("[INFO] Rôle ambigu :",name)
        else:print("[INFO] Batterie HID sans rôle clavier/souris confirmé :",name)
    return rows

def hid_test():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        p=root/"hidpp_battery_0";p.mkdir()
        (p/"uevent").write_text("POWER_SUPPLY_TYPE=Battery\nPOWER_SUPPLY_SCOPE=Device\nPOWER_SUPPLY_ONLINE=1\nPOWER_SUPPLY_CAPACITY=85\nPOWER_SUPPLY_MODEL_NAME=G502 X PLUS\n")
        k=root/"hidpp_battery_1";k.mkdir()
        (k/"uevent").write_text("POWER_SUPPLY_TYPE=Battery\nPOWER_SUPPLY_SCOPE=Device\nPOWER_SUPPLY_CAPACITY=50\nPOWER_SUPPLY_MODEL_NAME=MX Keys S\n")
        b=root/"BAT0";b.mkdir()
        (b/"uevent").write_text("POWER_SUPPLY_TYPE=Battery\nPOWER_SUPPLY_SCOPE=System\nPOWER_SUPPLY_CAPACITY=99\nPOWER_SUPPLY_MODEL_NAME=MX Keys S\n")
        assert hid_peripherals(root,root/"inputs")==[("mouse","Logitech G502 X PLUS",85),("keyboard","Logitech MX Keys S",50)]
        (p/"uevent").write_text("POWER_SUPPLY_TYPE=Battery\nPOWER_SUPPLY_ONLINE=0\nPOWER_SUPPLY_CAPACITY=85\nPOWER_SUPPLY_MODEL_NAME=G502 X PLUS\n")
        assert hid_peripherals(root,root/"inputs")==[("keyboard","Logitech MX Keys S",50)]
    print("[OK] Tests simulés HID : uevent seul, G502, MX Keys S, batterie interne et périphérique hors ligne.")


# Read-only HID++ feature requests: ROOT/GetFeature, DeviceName/GetLength,
# DeviceName/GetName and UnifiedBattery/GetStatus. No pairing or settings.
# Protocol reference: https://github.com/svanlaere/mxkeys-cli
def bolt_interfaces(root=Path("/sys/class/hidraw")):
    found=[]
    for p in sorted(root.glob("hidraw*")):
        if not re.fullmatch(r"hidraw[0-9]+",p.name):continue
        if "HID_ID=0003:0000046D:0000C548" not in read(p/"device/uevent").upper().splitlines():continue
        try:d=(p/"device/report_descriptor").read_bytes()
        except OSError:continue
        if all(x in d for x in (b"\x06\x00\xff",b"\x85\x10",b"\x85\x11")):
            found.append(Path("/dev")/p.name)
    return found

def bolt_query(fd,slot,feature,function,params=b"",timeout=1.5):
    import select
    # Application software ID 0x0B, distinct from kernel's ID.
    header=bytes((0x11,slot,feature,(function<<4)|0x0b))
    packet=(header+params).ljust(20,b"\0")
    if len(packet)!=20:return None
    end=time.monotonic()+timeout
    try:
        if os.write(fd,packet)!=20:return None
        while time.monotonic()<end:
            if not select.select([fd],[],[],max(0,end-time.monotonic()))[0]:return None
            try:r=os.read(fd,64)
            except BlockingIOError:continue
            if len(r)<7 or r[0]!=0x11 or r[1]!=slot:continue
            if r[2]==0xff and r[3]==feature and r[4]==header[3]:return None
            if len(r)>=20 and r[:4]==header:return r[4:20]
    except OSError:return None
    return None

def bolt_keyboard(exchange):
    for slot in range(1,7):
        name_index=exchange(slot,0,0,b"\x00\x05\x00")
        if not name_index or not name_index[0]:continue
        idx=name_index[0]
        length=exchange(slot,idx,0)
        if not length or not 1<=length[0]<=64:continue
        size=length[0];buf=b""
        while len(buf)<size:
            chunk=exchange(slot,idx,1,bytes([len(buf)]))
            if not chunk:break
            buf+=chunk[:min(16,size-len(buf))]
        if len(buf)!=size:continue
        name=buf.decode("utf-8","replace").strip("\0 ")
        if name.casefold()!="mx keys s":continue
        feature=exchange(slot,0,0,b"\x10\x04\x00")
        if not feature or not feature[0]:continue
        status=exchange(slot,feature[0],1)
        if not status or len(status)<3:continue
        pct,level,state=status[:3]
        # Zero is ambiguous if the device reports only a qualitative level.
        if pct>100 or (pct==0 and level!=0) or state==4:continue
        return name,pct
    return None

def bolt_peripherals():
    rows=[]
    for path in bolt_interfaces():
        print("[INFO] Interface Bolt HID++ :",path)
        try:
            fd=os.open(path,os.O_RDWR|os.O_NONBLOCK|os.O_CLOEXEC)
        except OSError as e:
            print("[INFO] Bolt indisponible :",e);continue
        try:
            result=bolt_keyboard(lambda slot,feature,fn,params=b"":bolt_query(fd,slot,feature,fn,params))
            if result:
                rows.append(("keyboard","Logitech "+result[0],result[1]))
                print("[OK] Lecture Bolt :",result[0],str(result[1])+" %")
            else:print("[INFO] MX Keys S : aucune mesure HID++ valide ; réveiller le clavier puis réessayer.")
        finally:os.close(fd)
    return rows


def native_info_peripherals(raw):
    # Only explicitly identified peripherals, never the generic Battery line.
    names={"logitech g502 x plus":("mouse","Logitech G502 X PLUS"),
           "logitech mx keys s":("keyboard","Logitech MX Keys S")}
    rows=[]
    for line in ANSI.sub("",raw).splitlines():
        m=re.fullmatch(r"\s*(.+?):\s*([0-9]{1,3})\s*%\s*",line)
        if not m or not valid_battery(m[2]):continue
        model=names.get(namekey(m[1]))
        if model:rows.append((*model,int(m[2])))
    return rows

def supplement_native(rows,raw,verbose=True):
    result=list(rows)
    for row in native_info_peripherals(raw):
        if not any(r[0]==row[0] and namekey(r[1])==namekey(row[1]) for r in result):
            result.append(row)
            if verbose:print("[OK] Repli batocera-info :",row[1],str(row[2])+" %")
    return result

def controller_preview_rows(raw,sdl,with_paths=False):
    # Include connected SDL controllers even when their battery is unknown.
    pads={}
    try:
        tree=ET.fromstring(raw)
        if tree.tag=="pads":
            for e in tree.findall("pad"):
                if valid_battery(e.get("battery")):
                    pct=int(e.get("battery"))
                    pads[e.get("device")]=ApproximatePercent(pct) if e.get("blondin_approx")=="1" else pct
    except ET.ParseError:pass
    rows=[];seen=set()
    for line in sdl.splitlines():
        m=re.fullmatch(r"(/dev/input/event[0-9]+)\s+([0-9]+)",line.strip())
        if not m or m[1] in seen:continue
        seen.add(m[1])
        name=read(Path("/sys/class/input")/Path(m[1]).name/"device/name")
        row=("gamepad",name or "Manette",pads.get(m[1]))
        rows.append(row+(m[1],) if with_paths else row)
    return rows

def theme_report():
    base=Path("/userdata/themes/Fanartstar-custom")
    print("\n--- Indicateurs natifs du thème Fanartstar-custom ---")
    if not base.is_dir():
        print("[INFO] Thème non trouvé :",base);return
    matches=0
    for p in sorted(base.rglob("*.xml")):
        try:
            if p.stat().st_size>2_000_000:continue
            data=p.read_text(encoding="utf-8",errors="replace")
        except OSError:continue
        for match in re.finditer(r"<controllerActivity\b[^>]*>[\s\S]*?</controllerActivity\s*>",data):
            matches+=1
            if matches<=25:
                print(str(p.relative_to(base))+":")
                print(match[0][:1800])
    if not matches:print("[INFO] Aucun bloc controllerActivity explicite : valeurs par défaut ou thème inclus à examiner.")
    print("[INFO] Lecture seule ; aucun XML du thème modifié.")

def preview4_test():
    sample="Battery: 85%\nLogitech G502 X PLUS: 85%\nLogitech MX Keys S: 50%\nOther: 90%\n"
    assert native_info_peripherals(sample)==[("mouse","Logitech G502 X PLUS",85),("keyboard","Logitech MX Keys S",50)]
    assert supplement_native([("mouse","Logitech G502 X PLUS",83)],sample,False)==[("mouse","Logitech G502 X PLUS",83),("keyboard","Logitech MX Keys S",50)]
    xml='<pads><pad device="/dev/input/event900" battery="67"/></pads>'
    assert [r[2] for r in controller_preview_rows(xml,"/dev/input/event900 0\n/dev/input/event901 1\n")]==[67,None]
    print("[OK] Tests PREVIEW 4 : repli batterie nommée, priorité native, contrôleurs et niveau inconnu.")



def peripheral_rows():
    rows=hid_peripherals()
    if not any(role=='mouse' and namekey(name)=='logitech g502 x plus' for role,name,pct in rows):
        rows=supplement_native(rows,run(['batocera-info'],15))
    # Do not query Bolt if a native battery for the MX Keys S exists.
    if not any(role=="keyboard" and namekey(name) in ("mx keys s","logitech mx keys s") for role,name,pct in rows):
        rows.extend(bolt_peripherals())
    return sorted(rows,key=lambda row:(row[0]!='keyboard',row[1].casefold()))

def bolt_test():
    def fake(slot,feature,fn,params=b""):
        if slot!=2:return None
        if feature==0 and fn==0 and params==b"\x00\x05\x00":return bytes([7])
        if feature==7 and fn==0:return bytes([9])
        if feature==7 and fn==1:return b"MX Keys S".ljust(16,b"\0")
        if feature==0 and fn==0 and params==b"\x10\x04\x00":return bytes([12])
        if feature==12 and fn==1:return bytes([55,4,0,0])
        return None
    assert bolt_keyboard(fake)==("MX Keys S",55)
    assert bolt_keyboard(lambda *args:None) is None
    assert bolt_keyboard(lambda slot,feature,fn,params=b"": b"Other Pad".ljust(16,b"\0") if feature==7 and fn==1 else fake(slot,feature,fn,params)) is None
    print("[OK] Tests simulés Bolt : identification exacte du clavier, batterie et absence de réponse.")


def es_active(appid):
    # Xorg has no wlrctl. For the click-through overlay, the presence of the
    # EmulationStation process is the safe equivalent of an active frontend.
    if appid == "emulationstation" and (
        os.environ.get("GDK_BACKEND", "").casefold() == "x11" or
        (os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"))
    ):
        for proc in Path("/proc").glob("[0-9]*"):
            name=read(proc/"comm").casefold()
            if name.startswith("emulationstat"):
                return True
        return False
    try:
        p=subprocess.run(["wlrctl","toplevel","find","app_id:"+appid,"state:active"],
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=0.8)
        return p.returncode==0
    except (OSError,subprocess.TimeoutExpired):
        return False

def layer_setup():
    import ctypes as c
    graphical_env()
    # Use native GTK3/Layer Shell, no dependency on PyGObject or apt.
    P=c.c_void_p; I=c.c_int; D=c.c_double; S=c.c_char_p
    gtk=c.CDLL("libgtk-3.so.0"); gdk=c.CDLL("libgdk-3.so.0")
    x11 = os.environ.get("GDK_BACKEND", "").casefold() == "x11"
    layer=None if x11 else c.CDLL("libgtk-layer-shell.so.0")
    cairo=c.CDLL("libcairo.so.2")
    glib=c.CDLL("libglib-2.0.so.0"); gobject=c.CDLL("libgobject-2.0.so.0")
    def sig(lib,name,restype,*args):
        f=getattr(lib,name);f.restype=restype;f.argtypes=list(args);return f
    class Rect(c.Structure):
        _fields_=[("x",I),("y",I),("width",I),("height",I)]
    init=sig(gtk,"gtk_init_check",I,P,P)
    if not init(None,None):
        raise RuntimeError("GTK ne peut pas ouvrir la session graphique.")
    if layer is not None and not sig(layer,"gtk_layer_is_supported",I)():
        raise RuntimeError("Layer Shell non pris en charge par le compositeur.")
    display=sig(gdk,"gdk_display_get_default",P)()
    count=sig(gdk,"gdk_display_get_n_monitors",I,P)(display)
    get_monitor=sig(gdk,"gdk_display_get_monitor",P,P,I)
    geometry=sig(gdk,"gdk_monitor_get_geometry",None,P,c.POINTER(Rect))
    monitors=[]
    for i in range(count):
        monitor=get_monitor(display,i);rect=Rect();geometry(monitor,c.byref(rect))
        monitors.append((i,monitor,rect))
        print("  Écran",i,":",str(rect.width)+"x"+str(rect.height),"position",rect.x,rect.y)
    # Require all safety primitives before mapping any surface.
    if layer is not None:
        sig(layer,"gtk_layer_set_keyboard_mode",None,P,I)
    sig(gtk,"gtk_widget_input_shape_combine_region",None,P,P)
    sig(gdk,"gdk_window_set_pass_through",None,P,I)
    sig(cairo,"cairo_region_create",P)
    return c,gtk,gdk,layer,cairo,glib,gobject,sig,monitors


THEME_FILE=Path("/userdata/themes/Fanartstar-custom/screen.xml")
THEME_BACKUP=Path("/userdata/system/blondin-batterie-preview5/screen.xml.original")
OLD_THEME={"pos":"0.004 0.975","size":"0.065 0.016","itemSpacing":"0.003"}
NEW_THEME={"pos":"0.004 0.968","size":"0.090 0.023","itemSpacing":"0.003"}

def theme_block(data):
    ET.fromstring(data)
    blocks=list(re.finditer(rb'<controllerActivity\b[^>]*>[\s\S]*?</controllerActivity\s*>',data))
    if len(blocks)!=1:
        raise RuntimeError("Un seul bloc controllerActivity est attendu dans screen.xml.")
    match=blocks[0]
    elem=ET.fromstring(match[0])
    if elem.get("name")!="controllerActivity":
        raise RuntimeError("Nom du bloc inattendu.")
    values={}
    for key in OLD_THEME:
        fields=elem.findall(key)
        if len(fields)!=1:raise RuntimeError("Champ absent ou dupliqué : "+key)
        values[key]=" ".join((fields[0].text or "").split())
    return match,values

def resized_theme(data):
    match,values=theme_block(data)
    if values!=OLD_THEME:
        raise RuntimeError("Paramètres du thème différents des valeurs validées : "+repr(values))
    block=match[0]
    for key in ("pos","size"):
        pattern=rb"(<"+key.encode()+rb">\s*)[^<]*?(\s*</"+key.encode()+rb">)"
        block,n=re.subn(pattern,lambda m:m[1]+NEW_THEME[key].encode()+m[2],block)
        if n!=1:raise RuntimeError("Modification ambiguë : "+key)
    result=data[:match.start()]+block+data[match.end():]
    if theme_block(result)[1]!=NEW_THEME:raise RuntimeError("Validation XML impossible.")
    return result

def atomic_theme_write(path,data):
    if path.is_symlink() or not path.is_file():raise RuntimeError("Fichier du thème non standard.")
    fd,tmp=tempfile.mkstemp(prefix=".blondin-preview5-",dir=str(path.parent))
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
        shutil.copystat(path,tmp)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def apply_theme():
    require_batocera()
    if THEME_FILE.is_symlink():raise RuntimeError("Lien symbolique refusé.")
    data=THEME_FILE.read_bytes()
    if THEME_BACKUP.exists():
        original=THEME_BACKUP.read_bytes()
        patched=resized_theme(original)
        if data==patched:
            print("[OK] Agrandissement déjà appliqué.");return
        if data!=original:raise RuntimeError("Le thème a changé depuis la sauvegarde ; aucune modification.")
    else:
        original=data;patched=resized_theme(original)
        THEME_BACKUP.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with THEME_BACKUP.open("xb") as backup:
            backup.write(original);backup.flush();os.fsync(backup.fileno())
    atomic_theme_write(THEME_FILE,patched)
    print("[OK] Indicateurs natifs agrandis. Sauvegarde :",THEME_BACKUP)
    print("[INFO] Redémarrer EmulationStation manuellement, sans jeu en cours.")

def restore_theme():
    require_batocera()
    if not THEME_BACKUP.is_file():raise RuntimeError("Sauvegarde introuvable.")
    original=THEME_BACKUP.read_bytes()
    data=THEME_FILE.read_bytes()
    if data==original:
        print("[OK] Thème déjà d'origine.");return
    if data!=resized_theme(original):
        raise RuntimeError("Le thème a changé depuis le correctif ; restauration automatique refusée. Sauvegarde : "+str(THEME_BACKUP))
    atomic_theme_write(THEME_FILE,original)
    print("[OK] Thème restauré à l'identique. Redémarrer EmulationStation manuellement.")

def theme5_check():
    data=THEME_FILE.read_bytes()
    _,values=theme_block(data)
    if values==OLD_THEME:
        resized_theme(data)
        print("[OK] screen.xml compatible avec l'agrandissement prévu.")
    elif values==NEW_THEME and THEME_BACKUP.is_file() and data==resized_theme(THEME_BACKUP.read_bytes()):
        print("[OK] Agrandissement déjà appliqué, sauvegarde vérifiée.")
    else:raise RuntimeError("Configuration du thème inattendue : "+repr(values))

def native_end(width,height,pads):
    # Approximation of the native width: square icon, spacing, text and spacing.
    # SDL devices may differ from ES player assignments; manual --left overrides.
    size=height*0.023
    gap=width*0.003
    total=width*0.004
    for role,name,pct in pads:
        total+=size+gap
        if pct is not None:
            total+=len(str(pct)+"% ")*size*0.70*0.58+gap
        else:
            # Reserve room if SDL reports a level not exposed by padsinfo.
            total+=4*size*0.70*0.58+gap
    return round(total+4)

def preview5_test():
    sample=b'<theme><view name="screen"><controllerActivity name="controllerActivity"><pos>0.004 0.975</pos><size>0.065 0.016</size><itemSpacing>0.003</itemSpacing><color>FFFFFF90</color></controllerActivity></view></theme>'
    new=resized_theme(sample)
    assert theme_block(new)[1]==NEW_THEME
    assert new.replace(b"0.004 0.968",b"0.004 0.975").replace(b"0.090 0.023",b"0.065 0.016")==sample
    try:resized_theme(new)
    except RuntimeError:pass
    else:raise AssertionError("Double modification non refusée")
    assert native_end(3440,1440,[("gamepad","A",50),("gamepad","B",57)])>native_end(3440,1440,[])
    print("[OK] Tests PREVIEW 5 : modification XML ciblée, refus double modification et placement.")



# V1.1: one service, optional fully colored row, native mode by default.
MODE_FILE=BASE/"display-mode"
PID_FILE=RUN/"overlay.pid"
OVERLAY_LOG=BASE/"overlay.log"
def display_mode():
    return "couleurs" if read(MODE_FILE)=="couleurs" else "natif"

def theme_variant(original,mode):
    result=resized_theme(original)
    if mode=="natif":return result
    match,_=theme_block(result)
    block=match[0]
    if re.search(rb"<visible\b",block):
        raise RuntimeError("Visibilité du thème déjà personnalisée.")
    block=block.replace(b"</controllerActivity>",b"<visible>false</visible>\n</controllerActivity>")
    output=result[:match.start()]+block+result[match.end():]
    ET.fromstring(output)
    return output

def theme_original():
    data=THEME_FILE.read_bytes()
    if THEME_BACKUP.is_file():
        original=THEME_BACKUP.read_bytes()
        if data not in (original,theme_variant(original,"natif"),theme_variant(original,"couleurs")):
            raise RuntimeError("Le thème a changé depuis sa sauvegarde ; modification refusée.")
        return original
    resized_theme(data)
    return data

def set_theme_mode(mode):
    # The manager owns the service only; visual layout remains in the user theme.
    if mode == "natif":
        return
    if not managed_active():
        print("[INFO] Autre thème : aucune modification XML ; mode natif effectif.")
        return
    original=theme_original()
    if not THEME_BACKUP.exists():
        THEME_BACKUP.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with THEME_BACKUP.open("xb") as backup:
            backup.write(original);backup.flush();os.fsync(backup.fileno())
    desired=theme_variant(original,mode)
    if THEME_FILE.read_bytes()!=desired:atomic_theme_write(THEME_FILE,desired)

def restore_theme11():
    return
    if THEME_BACKUP.is_file():
        original=theme_original()
        if THEME_FILE.read_bytes()!=original:atomic_theme_write(THEME_FILE,original)
        print("[OK] Thème original restauré.")

# V1.5.2 : exact process identity, singleton locks, orphan cleanup.
import signal

def overlay_role(parts):
    if len(parts)<3 or parts[1]!=str(HELPER).encode():return None
    if not re.fullmatch(rb"python(?:[0-9]+(?:\.[0-9]+)*)?",os.path.basename(parts[0])):return None
    if parts[2:]==[b"--overlay-worker"]:return "worker"
    if parts[2]!=b"--preview-overlay":return None
    # Previous versions use the same installed helper and explicit zone.
    try:
        index=parts.index(b"--zone",3)
        zone=parts[index+1].decode("ascii")
    except (ValueError,IndexError,UnicodeError):zone="peripheriques"
    return zone if zone in ("manettes","peripheriques") else None

def overlay_process(pid,proc=Path("/proc")):
    try:
        p=proc/str(pid)
        first=(p/"stat").read_text().rsplit(")",1)[1].split()
        parts=(p/"cmdline").read_bytes().rstrip(b"\0").split(b"\0")
        second=(p/"stat").read_text().rsplit(")",1)[1].split()
        if first[19]!=second[19] or second[0]=="Z":return None
        role=overlay_role(parts)
        if role:return (int(pid),second[19],int(second[1]),role)
    except (OSError,ValueError,IndexError):pass
    return None

def overlay_processes():
    result=[]
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            item=overlay_process(int(p.name))
            if item is not None:result.append(item)
    return sorted(result)

def same_overlay(item):
    current=overlay_process(item[0])
    return current is not None and current[:2]==item[:2] and current[3]==item[3]

def signal_overlay(item,sig):
    # PID fd, if available, protects against PID reuse between check and signal.
    fd=None
    try:
        if hasattr(os,"pidfd_open") and hasattr(signal,"pidfd_send_signal"):
            try:fd=os.pidfd_open(item[0])
            except OSError:pass
        if not same_overlay(item):return
        if fd is not None:signal.pidfd_send_signal(fd,sig)
        else:os.kill(item[0],sig)
    except ProcessLookupError:pass
    finally:
        if fd is not None:os.close(fd)

def stop_matching(items,grace=2.0):
    for item in items:signal_overlay(item,signal.SIGTERM)
    deadline=time.monotonic()+grace
    while time.monotonic()<deadline and any(same_overlay(i) for i in items):
        time.sleep(.05)
    for item in items:
        if same_overlay(item):
            print("[INFO] Arrêt forcé surcouche",item[3],"PID",item[0],flush=True)
            signal_overlay(item,signal.SIGKILL)
    deadline=time.monotonic()+2
    while time.monotonic()<deadline and any(same_overlay(i) for i in items):
        time.sleep(.05)

def clean_overlays():
    # Stop supervisors first so no new zones can be spawned during cleanup.
    for _ in range(3):
        items=overlay_processes()
        workers=[i for i in items if i[3]=="worker"]
        if workers:stop_matching(workers)
        children=[i for i in overlay_processes() if i[3]!="worker"]
        if children:
            print("[INFO] Nettoyage des surcouches restantes :",len(children),flush=True)
            stop_matching(children)
        if not overlay_processes():return
    raise RuntimeError("Surcouche résiduelle : arrêt non confirmé, redémarrage annulé.")

def overlay_pid():
    try:
        pid=int(read(PID_FILE))
        item=overlay_process(pid)
        if item and item[3]=="worker":return pid
    except (OSError,ValueError):pass
    return None

def singleton_lock(path):
    stream=path.open("a")
    try:
        fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return stream
    except BlockingIOError:
        stream.close()
        return None
    except Exception:
        stream.close()
        raise

def overlay_start():
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"overlay.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        items=overlay_processes()
        pid=overlay_pid()
        workers=[i for i in items if i[3]=="worker"]
        children=[i for i in items if i[3]!="worker"]
        if (pid and len(workers)==1 and workers[0][0]==pid
                and all(i[2]==pid for i in children)
                and len({i[3] for i in children})==len(children)):
            return
        clean_overlays()
        PID_FILE.unlink(missing_ok=True)
        with OVERLAY_LOG.open("w") as log:
            p=subprocess.Popen([sys.executable,str(HELPER),"--overlay-worker"],
                stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
        PID_FILE.write_text(str(p.pid))
    print("[OK] Surcouche lancée, attente d'EmulationStation.")

def overlay_stop():
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"overlay.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        clean_overlays()
        PID_FILE.unlink(missing_ok=True)
    print("[OK] Toutes les surcouches du correctif sont arrêtées.")

def overlay_status():
    items=overlay_processes()
    workers=[i for i in items if i[3]=="worker"]
    owner=workers[0][0] if len(workers)==1 else None
    for pid,_,ppid,role in items:
        print("  PID",pid,role,"(orpheline)" if role!="worker" and ppid!=owner else "")
    unique=len(workers)<=1 and len({i[3] for i in items})==len(items)
    healthy=unique and all(i[3]=="worker" or i[2]==owner for i in items)
    print("Unicité surcouches :","OK" if healthy else "ANOMALIE")

def test152():
    helper=str(HELPER).encode()
    assert overlay_role([b"/usr/bin/python3",helper,b"--overlay-worker"])=="worker"
    assert overlay_role([b"/usr/bin/python3",helper,b"--preview-overlay",b"--continuous",b"--zone",b"manettes"])=="manettes"
    assert overlay_role([b"/usr/bin/python3",helper,b"--preview-overlay",b"--zone",b"peripheriques"])=="peripheriques"
    assert overlay_role([b"/usr/bin/python3",helper,b"--proxy"]) is None
    assert overlay_role([b"/usr/bin/python3",helper,b"--launch-proxy"]) is None
    assert overlay_role([b"/usr/bin/python3",b"/tmp/correctif.py",b"--overlay-worker"]) is None
    assert overlay_role([b"/bin/sh",b"-c",helper,b"--overlay-worker"]) is None
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"zone.lock"
        a=singleton_lock(path);assert a is not None
        try:assert singleton_lock(path) is None
        finally:a.close()
        b=singleton_lock(path);assert b is not None;b.close()
        proc=Path(d)/"proc";p=proc/"123";p.mkdir(parents=True)
        # /proc stat: state, ppid, then fields 5 through 21, then starttime.
        (p/"stat").write_text("123 (python3) S 1 "+"0 "*17+"9876 0")
        (p/"cmdline").write_bytes(b"\0".join([b"/usr/bin/python3",helper,b"--preview-overlay",b"--zone",b"manettes",b""]))
        assert overlay_process(123,proc)==(123,"9876",1,"manettes")
    print("[OK] Tests V1.5.2 : identité des processus, exclusion des autres scripts, orphelins et verrous exclusifs.")


# V1.2 : correction du focus une seule fois par démarrage.
FOCUS_STAMP=RUN/"focus-boot"
FOCUS_DISABLED=BASE/"focus-disabled"
BOOT_LIMIT=180
FOCUS_SETTLE=8
def boot_id():
    return read("/proc/sys/kernel/random/boot_id")

def uptime():
    try:return float(read("/proc/uptime").split()[0])
    except (ValueError,IndexError):return float("inf")

def focus_result():
    bid=boot_id()
    data=read(FOCUS_STAMP).split(" ",1)
    return data[1] if bid and len(data)==2 and data[0]==bid else ""

def record_focus(reason):
    # Serialized with other calls, no repeat for the same boot ID.
    bid=boot_id()
    if not bid:return False
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"focus.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if focus_result():return False
        FOCUS_STAMP.write_text(bid+" "+reason+"\n")
    return True

def focus_window_policy(raw):
    # Fail closed: only the known ES and backglass windows may exist.
    # An unrecognized window, even inactive, means no focus request.
    ids=[]
    for line in raw.splitlines():
        if not line.strip():continue
        m=re.fullmatch(r"([^:\s]+):\s*(.*)",line.strip())
        if not m:return "foreign"
        app,title=m[1],m[2].strip()
        if app=="emulationstation" and title=="EmulationStation":
            ids.append(app)
        elif app=="batocera-backglass-window" and title=="backglass":
            ids.append(app)
        else:return "foreign"
    if ids.count("emulationstation")>1:return "foreign"
    return "ready" if ids.count("emulationstation")==1 else "wait"

def boot_focus():
    if FOCUS_DISABLED.exists() or focus_result():return
    stable_since=None;previous=None
    while uptime()<BOOT_LIMIT and not FOCUS_DISABLED.exists() and not focus_result():
        graphical_env()
        raw=run(["wlrctl","toplevel","list"],2)
        policy=focus_window_policy(raw)
        if policy=="foreign":
            if record_focus("ignoré : autre fenêtre détectée"):
                print("[FOCUS] Autre fenêtre ouverte ; aucune intervention.",flush=True)
            return
        if policy!="ready":
            stable_since=None;previous=None
        elif raw!=previous or stable_since is None:
            previous=raw;stable_since=time.monotonic()
        elif time.monotonic()-stable_since>=FOCUS_SETTLE:
            # Final recheck before issuing the only permitted focus request.
            if es_active("emulationstation"):
                if record_focus("déjà actif"):
                    print("[FOCUS] EmulationStation possède déjà le focus.",flush=True)
                return
            raw2=run(["wlrctl","toplevel","list"],2)
            if raw2!=raw or focus_window_policy(raw2)!="ready":
                stable_since=None;previous=None;continue
            if FOCUS_DISABLED.exists() or uptime()>=BOOT_LIMIT:return
            if not record_focus("tentative unique"):return
            try:
                p=subprocess.run(["wlrctl","toplevel","focus","app_id:emulationstation","title:EmulationStation"],
                    stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=2)
                time.sleep(.5)
                ok=p.returncode==0 and es_active("emulationstation")
                print("[FOCUS] "+("EmulationStation activée." if ok else "Focus non confirmé ; aucune nouvelle tentative."),flush=True)
            except (OSError,subprocess.TimeoutExpired):
                print("[FOCUS] Commande indisponible ; aucune nouvelle tentative.",flush=True)
            return
        time.sleep(2)
    if not FOCUS_DISABLED.exists() and record_focus("ignoré : délai de démarrage dépassé"):
        print("[FOCUS] Fenêtre de démarrage dépassée ; aucune intervention.",flush=True)

def test12():
    assert focus_window_policy("batocera-backglass-window: backglass\nemulationstation: EmulationStation\n")=="ready"
    assert focus_window_policy("emulationstation: EmulationStation\n")=="ready"
    assert focus_window_policy("batocera-backglass-window: backglass\n")=="wait"
    assert focus_window_policy("")=="wait"
    assert focus_window_policy("emulationstation: EmulationStation\nfirefox: Firefox\n")=="foreign"
    assert focus_window_policy("emulationstation: EmulationStation\nretroarch: RetroArch\n")=="foreign"
    assert focus_window_policy("unexpected output")=="foreign"
    assert focus_window_policy("emulationstation: EmulationStation\nemulationstation: EmulationStation\n")=="foreign"
    print("[OK] Tests V1.2 : fenêtres autorisées, refus Firefox/émulateur et ambiguïtés.")



# V1.3: separate controller and desktop-peripheral zones.
CLOCK_CONFIG=BASE/"clock-position"
ES_SETTINGS=Path("/userdata/system/configs/emulationstation/es_settings.cfg")

def active_theme():
    raw=read(ES_SETTINGS)
    try:root=ET.fromstring(raw)
    except ET.ParseError:
        try:root=ET.fromstring("<settings>"+re.sub(r"<\?xml[^?]*\?>","",raw)+"</settings>")
        except ET.ParseError:root=None
    name=""
    if root is not None:
        for e in root.iter("string"):
            if e.get("name")=="ThemeSet":name=e.get("value","")
    if not name:name=run(["batocera-settings-get","theme.set"],2).strip()
    if not name or Path(name).name!=name or name in (".",".."):return None
    for base in (Path("/userdata/themes"),Path("/usr/share/emulationstation/themes")):
        path=base/name
        if path.is_dir():return path
    return None

def managed_active(theme=None):
    if theme is None:theme=active_theme()
    return theme is not None and theme.resolve()==THEME_FILE.parent.resolve()

def effective_mode(theme=None):
    if not managed_active(theme):return "natif"
    try:
        if THEME_FILE.read_bytes()==theme_variant(theme_original(),"couleurs"):return "couleurs"
    except (OSError,ValueError,RuntimeError,ET.ParseError):pass
    return "natif"

def pair(value):
    try:
        result=tuple(float(x) for x in value.split())
        if len(result)==2 and all(0<=x<=1 for x in result):return result
    except (ValueError,AttributeError):pass
    return None


def es_options(raw=None):
    raw=read(ES_SETTINGS) if raw is None else raw
    try:root=ET.fromstring(raw)
    except ET.ParseError:
        try:root=ET.fromstring("<settings>"+re.sub(r"<\?xml[^?]*\?>","",raw)+"</settings>")
        except ET.ParseError:return {}
    return {e.get("name"):e.get("value","") for e in root.iter() if e.get("name") and e.get("value") is not None}

def opt_bool(options,key,default):
    return str(options.get(key,str(default))).lower() in ("true","1","yes")

def clock_font_fraction(root,node,options):
    value=(node.findtext("fontSize") or "").strip()
    variable=re.fullmatch(r"\$\{([A-Za-z0-9_.-]+)\}",value)
    if variable:
        key=variable[1];selection=options.get("subset."+key,"")
        candidates=[]
        for section in root.findall("variables"):
            for e in section.findall(key):
                condition=e.get("ifSubset","")
                if not condition or condition==key+":"+selection:
                    candidates.append((e.text or "").strip())
        # Fanartstar exposes the four documented clock sizes.
        if key=="horlogetaille" and not candidates:
            value={"petite":"0.012","grande":"0.019","tresgrande":"0.024","normale":"0.015"}.get(selection,"0.015")
        elif len(set(candidates))==1:value=candidates[0]
        else:value=""
    try:
        fraction=float(value)
        if .005<=fraction<=.1:return fraction
    except ValueError:pass
    return .015

def clock_box(root,options=None):
    # Return normalized position, optional size, alignment and font fraction.
    options=es_options() if options is None else options
    boxes=[]
    for view in root.findall("view"):
        if view.get("name","").split()!=["screen"]:continue
        for e in view:
            if e.tag!="clock" and not(e.tag=="text" and e.get("name")=="clock"):continue
            if (e.findtext("visible") or "true").strip().lower() in ("false","0"):continue
            help_cond=e.get("ifHelpPrompts")
            if help_cond is not None and (help_cond.lower()=="true")!=opt_bool(options,"ShowHelpPrompts",True):continue
            # Unresolved extra conditions must not be interpreted as unconditional.
            if any(k in e.attrib for k in ("ifSubset","if","lang","region","verticalScreen","tinyScreen","ifCheevos")):continue
            if any(e.find(k) is not None for k in ("x","y","w","h","scale","rotation","offset","offsetX","offsetY")):continue
            pos=pair(e.findtext("pos"))
            size=pair(e.findtext("size")) if e.find("size") is not None else (.05,0)
            origin=pair(e.findtext("origin","0 0"))
            if not(pos and size and origin and size[0]>0):continue
            x=pos[0]-size[0]*origin[0];y=pos[1]-size[1]*origin[1]
            alignment=(e.findtext("alignment") or "right").strip().lower()
            if alignment not in ("right","left","center"):continue
            if x>=0.15 and y>=0 and x+size[0]<=1.001 and y+size[1]<=1.001:
                boxes.append((x,y,size[0],size[1],alignment,clock_font_fraction(root,e,options)))
    return boxes

# V1.3.2: lower both automatic overlay zones by 5px at 1440p.
def vertical_shift(h):
    return round(h*5/1440)

def lower_top(top,h,row_h):
    return max(0,min(h-row_h,top+vertical_shift(h)))

def controller_bottom(h):
    return max(0,round(h*.009)-vertical_shift(h))

def test132():
    for h,delta in ((1440,5),(1080,4),(800,3),(720,2)):
        assert vertical_shift(h)==delta
        assert lower_top(100,h,round(h*.023))==100+delta
        assert controller_bottom(h)==max(0,round(h*.009)-delta)
        assert lower_top(h-33,h,33)==h-33
    print("[OK] Tests V1.3.2 : décalage vertical proportionnel, deux zones et limites écran.")

# V1.3.3 : enlarge the drawn glyphs, retaining their previous row center.
def overlay_dimensions(h):
    base=max(12,round(h*.023))
    scale=base*1.10/32
    return base, int(base*1.10+.999999), scale

def centered_margin(margin,base,height,screen_h):
    return max(0,min(screen_h-height,margin-(height-base)//2))

def clock_display_location(theme,w,h,options=None):
    base,height,_=overlay_dimensions(h)
    right,top,source=clock_location(theme,w,h,base,options)
    return right,centered_margin(top,base,height,h),source

def test133():
    for h in (1440,1080,800,720):
        base,height,scale=overlay_dimensions(h)
        assert abs(scale/(base/32)-1.10)<1e-9
        assert height>=base*1.10-1e-9
        assert height-base<base*.10+1.000001
        bottom=controller_bottom(h)
        adjusted=centered_margin(bottom,base,height,h)
        assert abs((adjusted+height/2)-(bottom+base/2))<=1
        assert centered_margin(0,base,height,h)==0
        assert centered_margin(h,base,height,h)==h-height
    print("[OK] Tests V1.3.3 : échelle +10 %, centrage et limites écran.")

def clock_geometry(box,w,h,row_h,options):
    x,y,bw,bh,align,font=box
    # ES Window initializes clock size to 5% of screen width, auto height,
    # then applies the theme. Text is right aligned inside that box.
    # Width and line height are estimates (not the actual rendered glyphs).
    font_px=max(1,int(h*font))
    chars=8 if opt_bool(options,"ClockMode12",False) else 5
    text_w=font_px*chars*.68
    box_w=bw*w
    if align=="right":left=(x+bw)*w-text_w
    elif align=="center":left=x*w+(box_w-text_w)/2
    else:left=x*w
    center=y*h+(bh*h if bh>0 else font_px*1.15)/2
    top=lower_top(round(center-row_h/2),h,row_h)
    right=max(0,round(w-left+.006*h))
    return right,top

def clock_location(theme,w,h,row_h,options=None):
    options=es_options() if options is None else options
    custom=read(CLOCK_CONFIG).split()
    if len(custom)==2:
        try:
            right,top=map(float,custom)
            if 0<=right<=90 and 0<=top<=99 and top*h/100+row_h<=h:
                return round(w*right/100),round(h*top/100),"manuel"
        except ValueError:pass
    boxes=[]
    if theme:
        for path in (theme/"screen.xml",theme/"theme.xml"):
            try:
                if path.stat().st_size>2_000_000:continue
                boxes.extend(clock_box(ET.fromstring(path.read_bytes()),options))
            except (OSError,ET.ParseError):pass
    unique=set(boxes)
    if len(unique)==1:
        right,top=clock_geometry(unique.pop(),w,h,row_h,options)
        return right,top,"XML screen (largeur estimée)"
    # Keep a safe position near ES's normal lower-right clock, not upper-right.
    return round(max(.035*w,.10*h)),lower_top(h-row_h-round(.009*h),h,row_h),"secours bas droite"

def test13():
    root=ET.fromstring('<theme><view name="screen"><clock name="clock"><pos>0.98 0.01</pos><size>0.08 0.03</size><origin>1 0</origin></clock></view></theme>')
    box=clock_box(root,{})
    assert len(box)==1 and abs(box[0][0]-.90)<.00001
    assert clock_box(ET.fromstring('<theme><view name="screen"><clock name="clock"><visible>false</visible><pos>0.9 0.01</pos><size>0.09 0.03</size></clock></view></theme>'),{})==[]
    assert pair("0.5 0.2")==(.5,.2) and pair("var 0.2") is None
    assert clock_box(ET.fromstring('<theme><view name="system"><clock name="clock"><pos>0.9 0.01</pos><size>0.09 0.03</size></clock></view></theme>'),{})==[]
    print("[OK] Tests V1.3 : horloge screen, origine et valeurs non numériques.")

def test131():
    # Reproduces the user's actual two clock definitions (without unrelated nodes).
    root=ET.fromstring('<theme><variables><horlogetaille ifSubset="horlogetaille:petite">0.012</horlogetaille><horlogetaille ifSubset="horlogetaille:grande">0.019</horlogetaille><horlogetaille ifSubset="horlogetaille:tresgrande">0.024</horlogetaille><horlogetaille ifSubset="horlogetaille:normale">0.015</horlogetaille></variables><view name="screen"><text name="clock" ifHelpPrompts="false"><fontSize>${horlogetaille}</fontSize><pos>0.94\n0.975</pos><alignment>right</alignment><verticalAlignment>center</verticalAlignment></text><text name="clock" ifHelpPrompts="true"><fontSize>${horlogetaille}</fontSize><pos>0.94\n0.973</pos><alignment>right</alignment><verticalAlignment>center</verticalAlignment></text></view></theme>'.replace("\\$","$"))
    for help_,y in (("true",.973),("false",.975)):
        for name,fs in (("petite",.012),("normale",.015),("grande",.019),("tresgrande",.024)):
            opts={"ShowHelpPrompts":help_,"subset.horlogetaille":name}
            boxes=clock_box(root,opts)
            assert len(boxes)==1 and boxes[0][1]==y and boxes[0][2]==.05 and boxes[0][5]==fs
            for w,h in ((3440,1440),(1920,1080),(1280,800)):
                row=round(h*.023)
                right,top=clock_geometry(boxes[0],w,h,row,opts)
                assert 0<right<w*.2 and h*.9<top<=h-row
    opts=es_options('<bool name="ShowHelpPrompts" value="false"/>\n<string name="subset.horlogetaille" value="grande"/>')
    assert not opt_bool(opts,"ShowHelpPrompts",True) and opts["subset.horlogetaille"]=="grande"
    print("[OK] Tests V1.3.1 : Fanartstar, variantes aide, quatre tailles, 16/9, 21/9 et Steam Deck.")

def configure_clock(args):
    require_batocera()
    if not HELPER.is_file() or 'VERSION = "1.5.2"' not in read(HELPER):
        raise RuntimeError("Installer V1.5.4 avant de régler la position.")
    if args==["--clock-auto"]:
        CLOCK_CONFIG.unlink(missing_ok=True)
        print("[OK] Position automatique / secours.")
    else:
        if len(args)!=3:raise RuntimeError("Syntaxe : --clock-position DROITE HAUT (pourcentages de l'écran)")
        right,top=map(float,args[1:])
        if not(0<=right<=90 and 0<=top<=99):raise RuntimeError("Marges droite 0–90 %, haute 0–99 %.")
        CLOCK_CONFIG.write_text(str(right)+" "+str(top)+"\n")
        print("[OK] Position personnalisée :",right,top)
    if ours(target()):
        overlay_stop();overlay_start()



# V1.4: individual controller activity. SDL indices match explicit ES mappings;
# fallback evdev reads only known joystick event paths, never grabs an input.
INPUT_CONFIG=ES_SETTINGS.parent/"es_input.cfg"
ACTIVITY_DURATION=.150

def hotkey_mapping(xml,guid,name):
    try:root=ET.fromstring(xml)
    except ET.ParseError:return None
    if not guid or not name:return None
    configs=[e for e in root.iter("inputConfig") if e.get("type")=="joystick"
             and e.get("deviceGUID","").lower()==guid.lower() and e.get("deviceName")==name]
    if len(configs)!=1:return None
    nodes=[e for e in configs[0].findall("input") if e.get("name")=="hotkey"]
    if len(nodes)!=1:return None
    e=nodes[0]
    try:
        index=int(e.get("id",""));value=int(e.get("value","1"))
    except ValueError:return None
    kind=e.get("type")
    if 0<=index<256 and ((kind=="button" and value==1) or (kind=="hat" and value in (1,2,4,8))):
        return kind,index,value
    return None

def activity_change(old,new,hotkey):
    if old is None:return 0
    buttons,hats=new;old_buttons,old_hats=old
    if old==new:return 0
    if hotkey:
        kind,i,value=hotkey
        if kind=="button" and i<len(buttons) and i<len(old_buttons) and buttons[i]!=old_buttons[i]:
            return 2
        if kind=="hat" and i<len(hats) and i<len(old_hats) and bool(hats[i]&value)!=bool(old_hats[i]&value):
            return 2
    return 1

def activity_color(level):
    if level==2:return (1.,.627,.627,.94)
    if level==1:return (.627,.627,1.,.94)
    return (1.,1.,1.,.72)

class PadActivity:
    def __init__(self):
        import ctypes as c
        import ctypes.util
        import struct
        self.c=c;self.event=struct.Struct("@llHHi")
        self.lib=None;self.opened={};self.raw={};self.pulses={};self.paths=()
        self.hotkeys={};self.last_scan=0;self.config="";self.disabled=False
        for candidate in (ctypes.util.find_library("SDL2-2.0"),"libSDL2-2.0.so.0","libSDL2.so"):
            if not candidate:continue
            try:
                lib=c.CDLL(candidate)
                # Path support is essential; never associate by index alone.
                if not hasattr(lib,"SDL_JoystickPathForIndex"):continue
                self.lib=lib;break
            except OSError:pass
        if self.lib is not None:
            try:
                self.initialize()
            except Exception as e:
                print("[ACTIVITÉ] SDL2 indisponible :",e,flush=True)
                self.lib=None
        print("[ACTIVITÉ] Lecture non exclusive :", "SDL2 + secours evdev" if self.lib else "evdev (Hotkey non identifié)",flush=True)

    def bind(self,name,result,*args):
        f=getattr(self.lib,name);f.restype=result;f.argtypes=list(args);return f

    def initialize(self):
        c=self.c;P=c.c_void_p;I=c.c_int;S=c.c_char_p
        class GUID(c.Structure):
            _fields_=[("data",c.c_uint8*16)]
        self.hint=self.bind("SDL_SetHint",I,S,S)
        self.hint(b"SDL_JOYSTICK_HIDAPI",b"0")
        self.hint(b"SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS",b"1")
        self.init=self.bind("SDL_InitSubSystem",I,c.c_uint32)
        self.quit=self.bind("SDL_QuitSubSystem",None,c.c_uint32)
        self.num=self.bind("SDL_NumJoysticks",I)
        self.path=self.bind("SDL_JoystickPathForIndex",S,I)
        self.open=self.bind("SDL_JoystickOpen",P,I)
        self.close=self.bind("SDL_JoystickClose",None,P)
        self.attached=self.bind("SDL_JoystickGetAttached",I,P)
        self.name=self.bind("SDL_JoystickName",S,P)
        self.guid=self.bind("SDL_JoystickGetGUID",GUID,P)
        self.guidstr=self.bind("SDL_JoystickGetGUIDString",None,GUID,P,I)
        self.nbuttons=self.bind("SDL_JoystickNumButtons",I,P)
        self.nhats=self.bind("SDL_JoystickNumHats",I,P)
        self.button=self.bind("SDL_JoystickGetButton",c.c_uint8,P,I)
        self.hat=self.bind("SDL_JoystickGetHat",c.c_uint8,P,I)
        self.update=self.bind("SDL_JoystickUpdate",None)
        self.pump=self.bind("SDL_PumpEvents",None)
        self.flush=self.bind("SDL_FlushEvents",None,c.c_uint32,c.c_uint32)
        if self.init(0x200)!=0:raise RuntimeError("Initialisation joystick SDL2 refusée")
        # No video, rumble, output reports, event grabs or key injection.
        self.config=read(INPUT_CONFIG)

    def snapshot(self,p):
        n=max(0,min(256,self.nbuttons(p)));h=max(0,min(16,self.nhats(p)))
        return tuple(self.button(p,i) for i in range(n)),tuple(self.hat(p,i) for i in range(h))

    def drop_raw(self,path):
        fd=self.raw.pop(path,None)
        if fd is not None:
            try:os.close(fd)
            except OSError:pass

    def drop_sdl(self,path):
        item=self.opened.pop(path,None)
        if item:self.close(item[0])
        self.hotkeys.pop(path,None)

    def sync(self,paths,now):
        paths=tuple(dict.fromkeys(p for p in paths if re.fullmatch(r"/dev/input/event[0-9]+",p)))
        if paths==self.paths and now-self.last_scan<1:return
        self.paths=paths;self.last_scan=now
        for p in list(self.opened):
            if p not in paths or not self.attached(self.opened[p][0]):self.drop_sdl(p)
        for p in list(self.raw):
            if p not in paths:self.drop_raw(p)
        for p in list(self.pulses):
            if p not in paths:self.pulses.pop(p,None)
        if self.lib is not None:
            xml=read(INPUT_CONFIG)
            if xml!=self.config:
                self.config=xml
                for p in list(self.opened):self.drop_sdl(p)
            for i in range(max(0,min(self.num(),128))):
                raw=self.path(i)
                if not raw:continue
                path=os.fsdecode(raw)
                if path not in paths or path in self.opened:continue
                joy=self.open(i)
                if not joy:continue
                self.drop_raw(path)
                buf=self.c.create_string_buffer(33)
                self.guidstr(self.guid(joy),buf,33)
                name=(self.name(joy) or b"").decode("utf-8","replace")
                self.hotkeys[path]=hotkey_mapping(self.config,buf.value.decode("ascii","ignore"),name)
                self.opened[path]=(joy,self.snapshot(joy))
        for path in paths:
            if path not in self.opened and path not in self.raw:
                try:self.raw[path]=os.open(path,os.O_RDONLY|os.O_NONBLOCK|os.O_CLOEXEC)
                except OSError:pass

    def poll(self,paths):
        now=time.monotonic()
        if self.lib is not None:
            self.pump();self.update()
            # Prevent growth of the SDL event queue; state is polled directly.
            self.flush(0,0xffff)
        self.sync(paths,now)
        for path,(joy,old) in list(self.opened.items()):
            if not self.attached(joy):self.drop_sdl(path);continue
            new=self.snapshot(joy);level=activity_change(old,new,self.hotkeys.get(path))
            self.opened[path]=(joy,new)
            if level:self.pulses[path]=(level,now+ACTIVITY_DURATION)
        for path,fd in list(self.raw.items()):
            level=0
            try:
                # Read only gamepad button and hat events, not keyboard keys.
                for _ in range(4):
                    try:data=os.read(fd,self.event.size*64)
                    except BlockingIOError:break
                    if not data:self.drop_raw(path);break
                    for _,_,typ,code,value in self.event.iter_unpack(data):
                        if (typ==1 and (0x120<=code<=0x13f or 0x220<=code<=0x223 or 0x2c0<=code<=0x2ff) and value in (0,1)) or (typ==3 and 0x10<=code<=0x17):
                            level=1
            except (OSError,ValueError):self.drop_raw(path)
            if level:self.pulses[path]=(level,now+ACTIVITY_DURATION)
        for path,(_,until) in list(self.pulses.items()):
            if until<=now:self.pulses.pop(path,None)
        return {p:level for p,(level,_) in self.pulses.items()}

    def shutdown(self):
        for p in list(self.raw):self.drop_raw(p)
        for p in list(self.opened):self.drop_sdl(p)
        self.pulses.clear()
        if self.lib is not None:self.quit(0x200)

def test14():
    xml='<inputList><inputConfig type="joystick" deviceName="Test" deviceGUID="0123"><input name="hotkey" type="button" id="1" value="1"/></inputConfig></inputList>'
    assert hotkey_mapping(xml,"0123","Test")==("button",1,1)
    assert hotkey_mapping(xml,"0124","Test") is None
    assert hotkey_mapping(xml,"0123","Other") is None
    assert hotkey_mapping(xml.replace('type="button"','type="axis"'),"0123","Test") is None
    a=((0,0),(0,));b=((1,0),(0,));c=((0,1),(0,));d=((0,0),(1,))
    assert activity_change(a,a,("button",1,1))==0
    assert activity_change(a,b,("button",1,1))==1
    assert activity_change(a,c,("button",1,1))==2
    assert activity_change(c,a,("button",1,1))==2
    assert activity_change(a,d,("hat",0,1))==2
    assert activity_change(a,d,None)==1
    assert activity_color(2)!=activity_color(1)!=activity_color(0)
    assert opt_bool({},"ShowControllerActivity",True)
    assert not opt_bool({"ShowControllerActivity":"false"},"ShowControllerActivity",True)
    assert len(controller_preview_rows('<pads/>','/dev/input/event900 0\n',True)[0])==4
    print("[OK] Tests V1.4 : identité des manettes, Hotkey, activité, couleurs et options natives.")



# V1.5: runtime-only launch proxy and connection order tracker.
import json
LAUNCH_TARGET=Path("/usr/bin/batocera-launch")
LAUNCH_WRAPPER=BASE/"batocera-launch"
LAUNCH_ORIGINAL=RUN/"batocera-launch-original"
LAUNCH_MARKER="# BLONDIN ORDRE JOUEURS V1.5"
ORDER_FILE=RUN/"players-order.json"
LAST_LAUNCH=RUN/"players-last-launch.json"
PLAYERS_OFF=BASE/"players-native"
PLAYERS_LOG=BASE/"players.log"

def json_read(path,default):
    try:return json.loads(read(path))
    except (ValueError,TypeError):return default

def runtime_json(path,value):
    fd,tmp=tempfile.mkstemp(prefix=".players-",dir=str(RUN))
    try:
        with os.fdopen(fd,"w") as stream:json.dump(value,stream)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def launch_ours():
    try:return mounted(LAUNCH_TARGET) and os.path.samefile(LAUNCH_TARGET,LAUNCH_WRAPPER)
    except OSError:return False

def launch_check():
    if LAUNCH_TARGET.is_symlink() or not LAUNCH_TARGET.is_file():
        raise RuntimeError("Lanceur Batocera non standard.")
    if mounted(LAUNCH_TARGET) and not launch_ours():
        raise RuntimeError("Montage tiers sur batocera-launch : laissé intact.")
    native=LAUNCH_ORIGINAL if launch_ours() else LAUNCH_TARGET
    raw=read(native)
    if "from batocera_launch.cli.main import main" not in raw or "sys.exit(main())" not in raw or LAUNCH_MARKER in raw:
        raise RuntimeError("Lanceur Batocera 44 non reconnu.")
    if not Path("/usr/bin/python").is_file():raise RuntimeError("Interpréteur natif absent.")
    if LAUNCH_WRAPPER.exists() and (LAUNCH_WRAPPER.is_symlink() or LAUNCH_MARKER not in read(LAUNCH_WRAPPER)):
        raise RuntimeError("Lanceur intermédiaire non reconnu.")

def launch_start():
    if PLAYERS_OFF.exists():return
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"launch.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        launch_check()
        if launch_ours():return
        shutil.copy2(LAUNCH_TARGET,LAUNCH_ORIGINAL)
        # Native fallback if the installed helper is missing.
        LAUNCH_WRAPPER.write_text("#!/bin/sh\n"+LAUNCH_MARKER+"\nif [ -f '"+str(HELPER)+"' ]; then\n exec python3 '"+str(HELPER)+"' --launch-proxy \"$@\"\nfi\nexec /usr/bin/python '"+str(LAUNCH_ORIGINAL)+"' \"$@\"\n")
        LAUNCH_WRAPPER.chmod(0o755)
        try:
            execute("mount","--bind",LAUNCH_WRAPPER,LAUNCH_TARGET)
            if not launch_ours():raise RuntimeError("Montage lanceur non vérifié.")
        except Exception:
            if launch_ours():execute("umount",LAUNCH_TARGET)
            raise
    print("[OK] Ordre automatique : lanceur intermédiaire actif.")

def launch_stop():
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"launch.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if launch_ours():execute("umount",LAUNCH_TARGET)
        elif mounted(LAUNCH_TARGET):print("[INFO] Montage tiers du lanceur laissé intact.")
    # Keep runtime native copy for already running games.

def player_log(message):
    try:
        if PLAYERS_LOG.exists() and PLAYERS_LOG.stat().st_size>256000:
            PLAYERS_LOG.replace(BASE/"players.log.old")
        with PLAYERS_LOG.open("a") as stream:
            stream.write(time.strftime("%Y-%m-%d %H:%M:%S")+" "+message+"\n")
    except OSError:pass

def player_settings(raw):
    # Refuse to infer automatic mode from missing or malformed settings.
    if not raw:return None
    try:root=ET.fromstring(raw)
    except ET.ParseError:
        try:root=ET.fromstring("<settings>"+re.sub(r"<\?xml[^?]*\?>","",raw)+"</settings>")
        except ET.ParseError:return None
    if not any(e.get("name") for e in root.iter()):return None
    return {e.get("name"):e.get("value","").strip() for e in root.iter()
            if re.fullmatch(r"INPUT P[0-9]+(?:PATH|GUID|NAME)",e.get("name","")) and e.get("value","").strip()}

def event_identity(path):
    if not re.fullmatch(r"/dev/input/event[0-9]+",path or ""):return None
    try:
        node=Path("/sys/class/input")/Path(path).name/"device"
        actual=node.resolve(strict=True)
        if not Path(path).exists():return None
        return [path,str(actual),read(node/"uniq"),actual.stat().st_ino]
    except OSError:return None

def sdl_snapshot():
    try:
        p=subprocess.run(["sdl2-jstest","--infopath"],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                         timeout=2,env=dict(os.environ,LC_ALL="C"))
    except (OSError,subprocess.TimeoutExpired):return None
    if p.returncode!=0:return None
    result=[]
    for line in p.stdout.decode("utf-8","replace").splitlines():
        if not line.strip():continue
        m=re.fullmatch(r"(/dev/input/event[0-9]+)\s+([0-9]+)",line.strip())
        if not m:return None
        key=event_identity(m[1])
        if key is None:return None
        result.append((int(m[2]),key))
    if len({idx for idx,_ in result})!=len(result) or len({tuple(k) for _,k in result})!=len(result):return None
    return [k for _,k in sorted(result,key=lambda x:x[0])]

def merge_order(old,current):
    # Existing connections retain their order; newly seen devices append in SDL order.
    result=[k for k in old if k in current]
    for k in current:
        if k not in result:result.append(k)
    return result

def refresh_order():
    # Serialize scan and update so a stale scan cannot overwrite a newer one.
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (RUN/"players.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        current=sdl_snapshot()
        if current is None:return
        old=json_read(ORDER_FILE,[])
        if not isinstance(old,list):old=[]
        new=merge_order(old,current)
        if new!=old or not ORDER_FILE.exists():runtime_json(ORDER_FILE,new)

def order_tracker():
    while True:
        try:refresh_order()
        except Exception as e:player_log("Suivi connexion : "+str(e))
        time.sleep(1)

def rank_keys(keys,old):
    return sorted(range(len(keys)),key=lambda i:(old.index(keys[i]) if keys[i] in old else len(old)+i))

def player_arguments(args):
    groups={};positions={}
    i=0
    while i<len(args):
        arg=args[i]
        m=re.fullmatch(r"-p([1-9][0-9]*)([a-z][a-z0-9]*)",arg)
        if not m:
            if re.match(r"-p[0-9]",arg):return None
            i+=1;continue
        player=int(m[1]);field=m[2]
        if i+1>=len(args) or args[i+1].startswith("-") or player>16:return None
        group=groups.setdefault(player,{})
        if field in group:return None
        group[field]=args[i+1];positions[(player,field)]=i+1
        i+=2
    if not groups:return None
    if sorted(groups)!=list(range(1,len(groups)+1)):return None
    required={"index","guid","name","nbbuttons","nbhats","nbaxes","devicepath"}
    if any(not required.issubset(g) or set(g)!=set(groups[1]) for g in groups.values()):return None
    if any(not re.fullmatch(r"[0-9]+",g["index"]) or not re.fullmatch(r"/dev/input/event[0-9]+",g["devicepath"]) for g in groups.values()):return None
    if len({g["index"] for g in groups.values()})!=len(groups) or len({g["devicepath"] for g in groups.values()})!=len(groups):return None
    return groups,positions

def reorder_launch(args,old,resolve=event_identity):
    parsed=player_arguments(args)
    if parsed is None:return args,None
    groups,positions=parsed
    # Fallback for simultaneous/new connections: SDL indices passed by ES.
    slots=sorted(groups,key=lambda p:int(groups[p]["index"]))
    keys=[resolve(groups[p]["devicepath"]) for p in slots]
    if any(k is None for k in keys) or len({tuple(k) for k in keys})!=len(keys):return args,None
    desired=[slots[i] for i in rank_keys(keys,old)]
    out=list(args)
    for player,source in enumerate(desired,1):
        for field,value in groups[source].items():out[positions[(player,field)]]=value
    return out,[groups[p]["name"] for p in desired]

def remember_launch(args,settings):
    parsed=player_arguments(args)
    if parsed is None:return
    groups,_=parsed
    keys=[event_identity(groups[p]["devicepath"]) for p in sorted(groups)]
    if all(k is not None for k in keys):
        runtime_json(LAST_LAUNCH,{"keys":keys,"settings":settings})

def launch_proxy(args):
    out=list(args)
    try:
        settings=player_settings(read(ES_SETTINGS))
        if settings is None:player_log("Natif : paramètres ES non lisibles.")
        elif settings:player_log("Natif : attribution manuelle conservée.")
        elif PLAYERS_OFF.exists():player_log("Natif : correction désactivée.")
        else:
            old=json_read(ORDER_FILE,[])
            if not isinstance(old,list):old=[]
            out,names=reorder_launch(out,old)
            if names is None:player_log("Natif : paramètres joueurs absents ou non reconnus.")
            else:player_log("Automatique : "+" | ".join("J%d %s"%(i+1,n) for i,n in enumerate(names)))
        remember_launch(out,settings)
    except Exception as e:
        out=list(args)
        player_log("Natif : "+str(e))
    # No shell interpolation, no changes to the game or other launch parameters.
    os.execv("/usr/bin/python",["/usr/bin/python",str(LAUNCH_ORIGINAL),*out])

def ordered_rows(rows):
    if not launch_ours() or PLAYERS_OFF.exists():return rows
    settings=player_settings(read(ES_SETTINGS))
    if settings is None:return rows
    keys=[event_identity(r[3]) for r in rows]
    if any(k is None for k in keys):return rows
    if settings:
        last=json_read(LAST_LAUNCH,{})
        old=last.get("keys",[]) if isinstance(last,dict) and last.get("settings")==settings else []
        # Manual order is only known from a matching previous actual launch.
        if len(old)!=len(keys) or any(k not in old for k in keys):return rows
    else:old=json_read(ORDER_FILE,[])
    if not isinstance(old,list):return rows
    return [rows[i] for i in rank_keys(keys,old)]

def players_status():
    print("Ordre joueurs :", "ACTIF" if launch_ours() and not PLAYERS_OFF.exists() else "NATIF")
    settings=player_settings(read(ES_SETTINGS))
    print("Attributions ES :", "non lisibles" if settings is None else ("manuelles, préservées" if settings else "automatiques"))
    old=json_read(ORDER_FILE,[])
    for i,k in enumerate(old if isinstance(old,list) else [],1):
        if isinstance(k,list) and len(k)==4 and event_identity(k[0])==k:
            print("  Connexion %d : %s (%s)"%(i,read(Path("/sys/class/input")/Path(k[0]).name/"device/name"),k[0]))
    print("Journal :",PLAYERS_LOG)

def test15():
    assert player_settings("") is None
    assert player_settings("<bad") is None
    assert player_settings('<bool name="ShowControllerActivity" value="true"/>')=={}
    assert player_settings('<string name="INPUT P1NAME" value="Pro Controller"/>')=={"INPUT P1NAME":"Pro Controller"}
    a=["/dev/input/event17","/sys/a","a",1];b=["/dev/input/event19","/sys/b","b",2]
    c=["/dev/input/event17","/sys/c","a",3]
    assert merge_order([a,b],[b,a])==[a,b]
    assert merge_order([a,b],[b,c])==[b,c]
    assert merge_order([a,b],[b])==[b]
    assert merge_order([],[b,a])==[b,a]
    def group(p,index,name,path):
        fields={"index":str(index),"guid":"abc","name":name,"nbbuttons":"14","nbhats":"1","nbaxes":"4","devicepath":path}
        return [v for k,val in fields.items() for v in ("-p%d%s"%(p,k),val)]
    args=group(1,1,"Pro Controller",b[0])+group(2,0,"8BitDo Ultimate 2 Wireless",a[0])+["-system","fbneo","-rom","/userdata/roms/fbneo/1941.zip"]
    resolve=lambda p:{a[0]:a,b[0]:b}.get(p)
    out,names=reorder_launch(args,[a,b],resolve)
    assert names==["8BitDo Ultimate 2 Wireless","Pro Controller"]
    assert out[-4:]==args[-4:] and args[1]=="1"
    assert player_arguments(out)[0][1]["devicepath"]==a[0]
    assert player_arguments(out)[0][1]["index"]=="0"
    assert reorder_launch(args,[b,a],resolve)[0]==args
    assert reorder_launch(args,[],resolve)[0]==out
    assert reorder_launch(args[:-5],[],resolve)==(args[:-5],None)
    assert reorder_launch(args,[],lambda p:None)==(args,None)
    print("[OK] Tests V1.5 : ordre, reconnexion, paramètres joueurs, retour natif et attributions manuelles.")


def overlay_worker():
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    lock=singleton_lock(RUN/"worker.singleton")
    if lock is None:
        print("[INFO] Gestionnaire déjà actif.",flush=True);return
    with lock:overlay_worker_locked()


# V1.5.4: keep live zones and use one stabilized border snapshot.
BORDER_LIVE=RUN/"border-live-v154"
class BorderDebounce:
    def __init__(self):
        self.current=None
        self.pending=None
        self.since=0
    def update(self,raw,now):
        if self.current is None or raw==self.current or (raw[0] and not self.current[0]):
            self.current=raw;self.pending=None
        elif raw!=self.pending:
            self.pending=raw;self.since=now
        elif now-self.since>=2:
            self.current=raw;self.pending=None
        return self.current

def publish_border(path,pid,border):
    import json
    fd,tmp=tempfile.mkstemp(prefix=".border-v154-",dir=str(path.parent))
    try:
        with os.fdopen(fd,"w") as stream:json.dump([pid,*border],stream)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def live_border(path,pid,fallback):
    import json
    try:
        data=json.loads(read(path))
        if (isinstance(data,list) and len(data)==4 and data[0]==pid
                and type(data[1]) is bool and isinstance(data[2],str) and isinstance(data[3],str)):
            return tuple(data[1:])
    except (ValueError,TypeError):pass
    return fallback()

def overlay_event(*parts):
    print(time.strftime("[%Y-%m-%d %H:%M:%S]"),*parts,flush=True)

def visibility_decision(active,rows,fits):
    return bool(active and rows and fits)

def test154():
    off=(False,"","");on=(True,"thin","");big=(True,"big","4:3")
    b=BorderDebounce()
    assert b.update(off,0)==off
    assert b.update(on,1)==on
    assert b.update(off,2)==on and b.update(on,3)==on
    assert b.update(off,4)==on and b.update(off,5.99)==on and b.update(off,6)==off
    assert b.update(on,7)==on
    assert b.update(big,8)==on and b.update(big,10)==big
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"border"
        assert live_border(path,123,lambda:off)==off
        publish_border(path,123,on)
        assert live_border(path,123,lambda:off)==on
        assert live_border(path,124,lambda:off)==off
        publish_border(path,123,off)
        assert live_border(path,123,lambda:on)==off
        path.write_text("invalid")
        assert live_border(path,123,lambda:on)==on
    rows=[("keyboard","MX Keys S",80)]
    assert visibility_decision(True,rows,True)
    assert not visibility_decision(False,rows,True)
    assert visibility_decision(True,rows,True) # cached rows reused
    assert not visibility_decision(True,[],True)
    assert not visibility_decision(True,rows,False)
    print("[OK] Tests V1.5.4 : stabilisation bordure, publication atomique, retour focus avec données conservées et masquage hors ES.")

def overlay_worker_locked():
    import threading
    def stopping(signum,frame):raise SystemExit(0)
    signal.signal(signal.SIGTERM,stopping)
    threading.Thread(target=order_tracker,daemon=True).start()
    boot_focus()
    children={};key=None;last_focus=None
    debounce=BorderDebounce();published=None
    def close_zone(zone,reason):
        p=children.pop(zone)
        overlay_event("[ARRÊT]",zone,"PID",p.pid,":",reason)
        if p.poll() is None:p.terminate()
        try:p.wait(timeout=2)
        except subprocess.TimeoutExpired:p.kill();p.wait()
    def close_children(reason):
        for zone in list(children):close_zone(zone,reason)
    try:
        while True:
            graphical_env()
            raw=gun_border_state()
            border=debounce.update(raw,time.monotonic())
            if border!=published:
                publish_border(BORDER_LIVE,os.getpid(),border)
                published=border
                overlay_event("[BORDURE] État stabilisé :",border)
            theme=active_theme();mode=effective_mode(theme)
            opts=es_options()
            next_key=(str(theme),mode,opts.get("ShowControllerActivity"),opts.get("ShowControllerBattery"))
            active=es_active("emulationstation")
            if active!=last_focus:
                overlay_event("[FOCUS]", "EmulationStation active" if active else "ES non confirmée ; surcouches masquées, processus conservés")
                last_focus=active
            # Border, clock position and focus are NOT restart conditions.
            # Only actual theme/mode/activity/battery option changes restart zones.
            if active:
                if key!=next_key:
                    if children:close_children("configuration thème/mode/options modifiée")
                    key=next_key
                    overlay_event("[CONFIGURATION]",key)
                zones=("peripheriques","manettes") if mode=="couleurs" and opt_bool(opts,"ShowControllerActivity",True) else ("peripheriques",)
                for zone in list(children):
                    if zone not in zones:close_zone(zone,"zone désactivée")
                for zone in zones:
                    if zone in children and children[zone].poll() is not None:
                        p=children.pop(zone)
                        overlay_event("[RELANCE]",zone,"ancien PID",p.pid,"code",p.returncode)
                    if zone not in children:
                        p=subprocess.Popen([sys.executable,str(HELPER),"--preview-overlay",
                            "--app-id","emulationstation","--continuous","--mode",mode,"--zone",zone,"--parent-pid",str(os.getpid())])
                        children[zone]=p
                        overlay_event("[DÉMARRAGE]",zone,"PID",p.pid)
            time.sleep(1)
    finally:
        close_children("arrêt du gestionnaire de surcouches")
        BORDER_LIVE.unlink(missing_ok=True)


def check11():
    require_batocera()
    launch_check()
    self_test();bolt_test();hid_test();preview4_test();preview5_test();test11();test12();test13();test131();test132();test133();test14();test15();test151();test152();test153();test154()
    theme=active_theme()
    print("[INFO] Thème actif :",theme or "non identifié")
    if managed_active(theme):theme_original()
    else:print("[INFO] Autre thème ou thème inconnu : indicateurs natifs conservés, aucune modification XML.")
    graphical_env()
    *_,monitors=layer_setup()
    if monitors:
        m=max(monitors,key=lambda m:m[2].width*m[2].height)[2]
        print("[INFO] Horloge :",clock_display_location(active_theme(),m.width,m.height))
        print("[INFO] Taille surcouches : +10 % ; hauteur",overlay_dimensions(m.height)[1],"px.")
    print("[OK] Bibliothèques graphiques disponibles.")
    for role,name,pct in peripheral_rows():
        print("[OK]",role,name,str(pct)+" %")
    print("[INFO] Activité des manettes :",opt_bool(es_options(),"ShowControllerActivity",True))
    print("[INFO] Aucun changement persistant.")

def test11():
    sample=b'<theme><view name="screen"><controllerActivity name="controllerActivity"><pos>0.004 0.975</pos><size>0.065 0.016</size><itemSpacing>0.003</itemSpacing></controllerActivity></view></theme>'
    assert ET.fromstring(theme_variant(sample,"couleurs")).find(".//visible").text=="false"
    assert ET.fromstring(theme_variant(sample,"natif")).find(".//visible") is None
    assert battery_rgb(20)==(1.,.28,.28) and battery_rgb(21)==(1.,.65,.18)
    assert battery_rgb(50)==(1.,.65,.18) and battery_rgb(51)==(.35,.9,.42)
    print("[OK] Tests V1.1 : modes du thème et seuils des couleurs.")

def battery_rgb(pct):
    if pct is None:return (1.,1.,1.)
    return (1.,.28,.28) if pct<=20 else (1.,.65,.18) if pct<=50 else (.35,.9,.42)

def install11(mode=None):
    check11()
    if mode is None:mode=display_mode()
    if active_theme() is None and THEME_BACKUP.is_file():
        raise RuntimeError("Thème actif non identifié sur une installation déjà personnalisée. Vérifier ThemeSet avant la mise à niveau.")
    # Never request focus during an installation or service upgrade.
    record_focus("ignoré : installation manuelle")
    # Existing V1.0 wrapper/service have exactly the same paths and marker.
    if BASE.exists() or SERVICE.exists():
        if not (MARKER in read(WRAPPER) and MARKER in read(SERVICE) and HELPER.is_file()
                and read(TARGET_FILE)==str(target())):
            raise RuntimeError("Installation existante non reconnue.")
        old=HELPER.read_bytes()
        previous=read(MODE_FILE)
        launch_before=launch_ours()
        theme_before=THEME_FILE.read_bytes() if managed_active() else None
        overlay_stop()
        try:
            # Atomic replacement; native bind mount stays in place.
            atomic_theme_write(HELPER,Path(__file__).read_bytes())
            MODE_FILE.write_text(mode+"\n")
            set_theme_mode(mode)
            service_start()
            execute("batocera-services","enable",SERVICE.name)
        except Exception:
            overlay_stop()
            if not launch_before:launch_stop()
            atomic_theme_write(HELPER,old)
            if theme_before is not None:atomic_theme_write(THEME_FILE,theme_before)
            if previous:
                MODE_FILE.write_text(previous+"\n")
                if ours(target()):overlay_start()
            else:MODE_FILE.unlink(missing_ok=True)
            raise
    else:
        theme_before=THEME_FILE.read_bytes() if managed_active() else None
        install_native()
        try:
            MODE_FILE.write_text(mode+"\n")
            set_theme_mode(mode)
            if mode == "couleurs":overlay_start()
        except Exception:
            overlay_stop()
            if theme_before is not None and THEME_FILE.read_bytes()!=theme_before:atomic_theme_write(THEME_FILE,theme_before)
            uninstall_native()
            raise
    print("[OK] V1.5.4 installée, mode demandé",mode)
    print("[INFO] Redémarrer EmulationStation manuellement pour charger le thème.")

def switch_mode(mode):
    require_batocera()
    if not HELPER.is_file() or "VERSION = \"1.5.5\"" not in read(HELPER):
        raise RuntimeError("Installer V1.5.2 avant de changer de mode.")
    if managed_active():theme_original()
    previous=display_mode()
    theme_before=THEME_FILE.read_bytes() if managed_active() else None
    overlay_stop()
    try:
        set_theme_mode(mode)
        MODE_FILE.write_text(mode+"\n")
        if ours(target()) and mode == "couleurs":overlay_start()
    except Exception:
        if theme_before is not None:atomic_theme_write(THEME_FILE,theme_before)
        MODE_FILE.write_text(previous+"\n")
        if ours(target()):overlay_start()
        raise
    print("[OK] Mode",mode,"; redémarrer EmulationStation pour appliquer le thème.")

def uninstall11():
    require_batocera()
    # Check before touching service; never overwrite a user-edited theme.
    if THEME_BACKUP.is_file():theme_original()
    overlay_stop()
    restore_theme11()
    uninstall_native()
    print("[INFO] Redémarrer EmulationStation pour recharger le thème original.")



def overlay_check():
    require_batocera()
    self_test()
    bolt_test()
    hid_test()
    preview4_test()
    preview5_test()
    graphical_env()
    print("\n--- Périphériques HID / Bolt ---")
    rows=peripheral_rows()
    for role,name,pct in rows:
        print("[OK]",role,name,str(pct)+" %")
    print("\n--- Fenêtres Wayland ---")
    print(run(["wlrctl","toplevel","list"],2) or "[ATTENTION] Liste indisponible.")
    print("--- Écrans ---")
    layer_setup()
    print("[OK] GTK Layer Shell et primitives sans focus disponibles.")
    print("[INFO] EmulationStation active :", "oui" if es_active("emulationstation") else "non")
    theme5_check()
    print("[OK] Aucun service ni fichier système modifié.")


# V1.5.3: reproduce the ES viewport from Batocera 44 (04b2a9e6).
# Read-only detection: ES uses ID_INPUT_GUN and ID_INPUT_GUN_NEED_BORDERS.
# No USB-name heuristics, no Sinden settings writes, no new services.
GUN_CONF=Path("/userdata/system/batocera.conf")
def gun_border_settings(raw):
    keys=("controllers.guns.bordersmode","controllers.guns.borderssize","controllers.guns.bordersratio")
    out={}
    for line in raw.splitlines():
        if line.startswith(("#",";")):continue
        k,sep,v=line.partition("=")
        if sep and k in keys and v:out[k]=v
    return tuple(out.get(k,"") for k in keys)

def gun_border_device(inputs=Path("/sys/class/input"),db=Path("/run/udev/data")):
    # The sysfs event must still exist. Ignore stale udev database entries.
    for event in inputs.glob("event*"):
        if not re.fullmatch(r"event[0-9]+",event.name):continue
        dev=read(event/"dev")
        if not re.fullmatch(r"[0-9]+:[0-9]+",dev):continue
        props=set(read(db/("c"+dev)).splitlines())
        if {"E:ID_INPUT_GUN=1","E:ID_INPUT_GUN_NEED_BORDERS=1"}.issubset(props) and event.exists():
            return True
    return False

def gun_border_state(conf=GUN_CONF,inputs=Path("/sys/class/input"),db=Path("/run/udev/data")):
    mode,size,ratio=gun_border_settings(read(conf))
    enabled=mode=="force" or (mode not in ("hidden","gameonly") and gun_border_device(inputs,db))
    return (enabled,size,ratio) if enabled else (False,"","")

def gun_viewport(w,h,state):
    import math,struct
    enabled,size,ratio=state
    if not enabled:return 0,0
    # Match the float constants used by ES, including its rounding.
    f32=lambda x:struct.unpack("f",struct.pack("f",x))[0]
    px=lambda fraction:math.ceil(f32(f32(w)*f32(fraction)))
    edge=px(.01) if size=="thin" else px(.02)
    if size=="big":edge+=px(.01)
    offset=int((w-(h//3)*4)/2) if ratio=="4:3" else 0
    mx=max(0,offset+edge);my=edge
    if 2*mx>=w or 2*my>=h:return 0,0
    return mx,my

def battery_viewport_layout(w,h,right,top,row_height,border):
    mx,my=gun_viewport(w,h,border)
    uw=w-2*mx;uh=h-2*my
    # ES scales and offsets the logical screen, including its clock.
    # Both external overlays keep their physical glyph size (+10%).
    center=my+(top+row_height/2)*uh/h
    # Keep every glyph inside the border even at extreme clock positions.
    y=max(my,min(h-my-row_height,round(center-row_height/2)))
    left=mx+round(.004*uw)
    r=mx+round(right*uw/w)
    return left,r,y,mx,my

def test153():
    for w,h in ((3440,1440),(1920,1080),(1280,800)):
        _,height,_=overlay_dimensions(h)
        right=round(.04*w);top=h-height-3
        off=battery_viewport_layout(w,h,right,top,height,(False,"",""))
        assert off==(round(.004*w),right,top,0,0)
        for size in ("","thin","medium","big"):
            for ratio in ("","4:3"):
                state=(True,size,ratio)
                l,r,y,mx,my=battery_viewport_layout(w,h,right,top,height,state)
                assert mx>0 and my>0 and l>=mx and r>=mx
                assert my<=y and y+height<=h-my
                center=my+(top+height/2)*(h-2*my)/h
                expected=max(my,min(h-my-height,round(center-height/2)))
                assert y==expected
                assert l==mx+round(.004*(w-2*mx))
                assert r==mx+round(right*(w-2*mx)/w)
        assert battery_viewport_layout(w,h,right,top,height,(False,"",""))==off
    assert gun_viewport(3440,1440,(True,"thin",""))==(35,35)
    assert gun_viewport(3440,1440,(True,"medium",""))==(69,69)
    assert gun_viewport(3440,1440,(True,"big",""))==(104,104)
    assert gun_viewport(3440,1440,(True,"medium","4:3"))==(829,69)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);conf=p/"conf";inputs=p/"input";db=p/"db";inputs.mkdir();db.mkdir()
        conf.write_text("#controllers.guns.bordersmode=hidden\ncontrollers.guns.borderssize=thin\n")
        assert gun_border_state(conf,inputs,db)==(False,"","")
        event=inputs/"event9";event.mkdir();(event/"dev").write_text("13:73")
        u=db/"c13:73"
        u.write_text("E:ID_INPUT_GUN=1\nE:ID_INPUT_GUN_NEED_BORDERS=0\n")
        assert not gun_border_state(conf,inputs,db)[0]
        u.write_text("E:ID_INPUT_GUN=1\nE:ID_INPUT_GUN_NEED_BORDERS=1\n")
        assert gun_border_state(conf,inputs,db)==(True,"thin","")
        for mode in ("hidden","gameonly"):
            conf.write_text("controllers.guns.bordersmode="+mode+"\n")
            assert not gun_border_state(conf,inputs,db)[0]
        conf.write_text("controllers.guns.bordersmode=normal\ncontrollers.guns.bordersratio=4:3\n")
        assert gun_border_state(conf,inputs,db)==(True,"","4:3")
        (event/"dev").unlink();event.rmdir()
        assert not gun_border_state(conf,inputs,db)[0] # stale db
        conf.write_text("controllers.guns.bordersmode=force\ncontrollers.guns.borderssize=big\n")
        assert gun_border_state(conf,inputs,db)==(True,"big","")
    print("[OK] Tests V1.5.3 : branchement/débranchement, modes de bordure, épaisseurs, 4:3 et alignement commun 21:9/16:9/16:10.")

def border_diagnostic():
    require_batocera()
    graphical_env()
    *_,monitors=layer_setup()
    if not monitors:raise RuntimeError("Aucun écran.")
    m=max(monitors,key=lambda m:m[2].width*m[2].height)[2]
    w,h=m.width,m.height
    state=gun_border_state()
    _,height,_=overlay_dimensions(h)
    right,top,source=clock_display_location(active_theme(),w,h)
    left,right,top,mx,my=battery_viewport_layout(w,h,right,top,height,state)
    print("Version :",VERSION)
    print("Bordure ES estimée :", "ACTIVE" if state[0] else "INACTIVE",state[1:] if state[0] else "")
    print("Écran :",w,"x",h)
    print("Marges ES :",mx,"px horizontaux,",my,"px verticaux")
    print("Manettes : gauche",left,"px ; périphériques : droite",right,"px")
    print("Alignement commun : haut",top,"px ; hauteur",height,"px ;",source)
    print("[INFO] Détection udev/configuration, pas de capture d'écran.")


def overlay_preview(argv):
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--app-id",required=True)
    parser.add_argument("--monitor",type=int)
    parser.add_argument("--left",type=int)
    parser.add_argument("--bottom",type=int)
    parser.add_argument("--continuous",action="store_true")
    parser.add_argument("--parent-pid",type=int)
    parser.add_argument("--zone",choices=("peripheriques","manettes"),default="peripheriques")
    parser.add_argument("--mode",choices=("natif","couleurs"),default="natif")
    args=parser.parse_args(argv)
    RUN.mkdir(mode=0o700,parents=True,exist_ok=True)
    if args.parent_pid is not None:
        # Linux parent-death signal prevents orphans even after abrupt worker death.
        import ctypes as c
        libc=c.CDLL(None,use_errno=True)
        prctl=libc.prctl
        prctl.argtypes=[c.c_int,c.c_ulong,c.c_ulong,c.c_ulong,c.c_ulong]
        prctl.restype=c.c_int
        if os.getppid()!=args.parent_pid or prctl(1,signal.SIGTERM,0,0,0)!=0 or os.getppid()!=args.parent_pid:
            print("[INFO] Parent surcouche absent ou non protégé.",flush=True);return
    lock=singleton_lock(RUN/("zone-"+args.zone+".singleton"))
    if lock is None:
        print("[INFO] Surcouche déjà active :",args.zone,flush=True);return
    with lock:overlay_preview_locked(args)

def overlay_preview_locked(args):
    if (args.left is not None and not 0<=args.left<=2000) or (args.bottom is not None and not 0<=args.bottom<=1000):
        raise RuntimeError("Marges hors limites.")
    require_batocera()
    graphical_env()
    if "emulationstation" not in re.sub(r'[^a-z]','',args.app_id.lower()):
        raise RuntimeError("App ID EmulationStation requis.")
    initial_active=es_active(args.app_id)
    if not initial_active and not args.continuous:
        raise RuntimeError("EmulationStation doit être la fenêtre active. Alt+Tab si nécessaire.")
    if args.zone=="manettes" and effective_mode()!="couleurs":
        raise RuntimeError("Contrôleurs natifs conservés sur ce thème.")
    top_zone=args.zone=="peripheriques"
    options=es_options()
    show_battery=opt_bool(options,"ShowControllerBattery",True)
    if not top_zone and not opt_bool(options,"ShowControllerActivity",True):return
    import threading
    state={"rows":[],"pads":[],"sequence":0,"stop":False,"active":initial_active}
    def collect():
        last_sdl=None;last_pad=0;last_peripheral=0;peripherals=[];pads=[]
        while not state["stop"]:
            now=time.monotonic()
            if not state["active"]:
                if not args.continuous:return
                time.sleep(1);continue
            if not top_zone:
                sdl=run(["sdl2-jstest","--infopath"],3)
                if sdl!=last_sdl or now-last_pad>=60:
                    raw=run(["batocera-padsinfo","--blondin-overlay-battery"],18)
                    if raw:
                        pads=controller_preview_rows(raw,sdl,True)
                    else:
                        # Do not keep a stale percentage if the current read failed.
                        pads=controller_preview_rows("<pads/>",sdl,True)
                    if not show_battery:pads=[(role,name,None,path) for role,name,pct,path in pads]
                    last_sdl=sdl;last_pad=now
            elif now-last_peripheral>=60 or not last_peripheral:
                peripherals=peripheral_rows();last_peripheral=now
            state.update(rows=(peripherals if top_zone else ordered_rows(pads)),pads=pads,sequence=state["sequence"]+1)
            if not args.continuous:return
            time.sleep(2)
    if not args.continuous:collect()
    else:threading.Thread(target=collect,daemon=True).start()
    rows=state["rows"];pads=state["pads"]
    c,gtk,gdk,layer,cairo,glib,gobject,sig,monitors=layer_setup()
    if not monitors:
        raise RuntimeError("Aucun écran.")
    if args.monitor is None:
        areas=[m[2].width*m[2].height for m in monitors]
        if areas.count(max(areas))!=1:
            raise RuntimeError("Écrans ambigus : préciser --monitor.")
        selected=monitors[areas.index(max(areas))]
    else:
        selected=next((m for m in monitors if m[0]==args.monitor),None)
        if selected is None:raise RuntimeError("Écran inconnu.")
    base_height,height,scale=overlay_dimensions(selected[2].height)
    screen_w,screen_h=selected[2].width,selected[2].height
    def geometry():
        border=live_border(BORDER_LIVE,args.parent_pid,gun_border_state) if args.parent_pid is not None else gun_border_state()
        clock_right,clock_top,source=clock_display_location(active_theme(),screen_w,screen_h,es_options())
        left,right,y,mx,my=battery_viewport_layout(screen_w,screen_h,clock_right,clock_top,height,border)
        horizontal=right if top_zone else left
        if args.left is not None:horizontal=max(mx,args.left)
        if args.bottom is not None:
            y=args.bottom if top_zone else screen_h-height-args.bottom
            y=max(my,min(screen_h-my-height,y))
        return horizontal,y,mx,my,source
    horizontal,vertical,mx,my,source=geometry()
    anchors=((1 if top_zone else 0,horizontal),(2,vertical))
    overlay_event("[POSITION]",args.zone,": marge",horizontal,"px, haut",vertical,"px ; bordure",mx,my,"px ;",source)
    P=c.c_void_p;I=c.c_int;D=c.c_double;S=c.c_char_p
    x11 = layer is None
    window=sig(gtk,"gtk_window_new",P,I)(0)
    sig(gtk,"gtk_window_set_decorated",None,P,I)(window,0)
    sig(gtk,"gtk_window_set_accept_focus",None,P,I)(window,0)
    sig(gtk,"gtk_window_set_focus_on_map",None,P,I)(window,0)
    sig(gtk,"gtk_widget_set_app_paintable",None,P,I)(window,1)
    screen=sig(gtk,"gtk_widget_get_screen",P,P)(window)
    visual=sig(gdk,"gdk_screen_get_rgba_visual",P,P)(screen)
    if not visual:raise RuntimeError("Visuel transparent indisponible.")
    sig(gtk,"gtk_widget_set_visual",None,P,P)(window,visual)
    if not x11:
        sig(layer,"gtk_layer_init_for_window",None,P)(window)
        sig(layer,"gtk_layer_set_layer",None,P,I)(window,3)
        sig(layer,"gtk_layer_set_monitor",None,P,P)(window,selected[1])
        sig(layer,"gtk_layer_set_keyboard_mode",None,P,I)(window,0)
        sig(layer,"gtk_layer_set_exclusive_zone",None,P,I)(window,0)
        for edge,margin in anchors:
            sig(layer,"gtk_layer_set_anchor",None,P,I,I)(window,edge,1)
            sig(layer,"gtk_layer_set_margin",None,P,I,I)(window,edge,margin)
    else:
        # Xorg replacement for layer-shell: borderless, transparent, above ES,
        # and click-through. Positioning is applied after the final size exists.
        sig(gtk,"gtk_window_set_keep_above",None,P,I)(window,1)
        sig(gtk,"gtk_window_set_skip_taskbar_hint",None,P,I)(window,1)
        sig(gtk,"gtk_window_set_skip_pager_hint",None,P,I)(window,1)
    def row_stride(row):
        # Keep the original spacing for ordinary values; reserve room for ~100%.
        pct=row[2]
        if isinstance(pct,ApproximatePercent):return 112 if pct==100 else 100
        return 96 if pct==100 else 88
    def rows_width(items):
        return max(1,round(sum(row_stride(row) for row in items)*scale))
    width=rows_width(rows)
    if horizontal+width>screen_w-mx or vertical+height>screen_h-my:
        raise RuntimeError("Aperçu hors de l'écran choisi.")
    sig(gtk,"gtk_window_set_default_size",None,P,I,I)(window,width,height)
    area=sig(gtk,"gtk_drawing_area_new",P)()
    sig(gtk,"gtk_widget_set_size_request",None,P,I,I)(area,width,height)
    sig(gtk,"gtk_container_add",None,P,P)(window,area)
    f={}
    for name,types in {
        "set_operator":(I,), "paint":(), "set_source_rgba":(D,D,D,D),
        "set_line_width":(D,), "rectangle":(D,D,D,D), "stroke":(),
        "move_to":(D,D),"line_to":(D,D),"arc":(D,D,D,D,D),
        "select_font_face":(S,I,I),"set_font_size":(D,),"show_text":(S,),
        "fill":(),"close_path":(),"scale":(D,D),"new_sub_path":(),"new_path":()
    }.items(): f[name]=sig(cairo,"cairo_"+name,None,P,*types)
    activity=None if top_zone else PadActivity()
    active_icons={}
    DRAW=c.CFUNCTYPE(I,P,P,P)
    @DRAW
    def draw(widget,cr,data):
        def a(name,*v):f[name](cr,*v)
        if x11:
            # Openbox/Xorg may run without an alpha compositor. Keep the X11
            # overlay visible with a subtle opaque backdrop.
            a("set_operator",1)
            a("set_source_rgba",0.035,0.035,0.045,0.94)
            a("paint")
        else:
            a("set_operator",0);a("paint")
        a("set_operator",2);a("scale",scale,scale)
        offset=0
        for row in rows:
            role,name,pct=row[:3]
            path=row[3] if len(row)>3 else ""
            x=offset+3
            offset+=row_stride(row)
            a("set_source_rgba",*activity_color(active_icons.get(path,0)));a("set_line_width",1.8)
            if role=="gamepad":
                # Outline 28 x 20 px, matching keyboard height.
                a("move_to",x+5,9);a("line_to",x+28,9)
                a("line_to",x+33,24);a("line_to",x+27,26)
                a("line_to",x+21,20);a("line_to",x+12,20)
                a("line_to",x+6,26);a("line_to",x+1,24)
                a("close_path");a("stroke")
                a("move_to",x+7,15);a("line_to",x+15,15);a("stroke")
                a("move_to",x+11,11);a("line_to",x+11,19);a("stroke")
                for xx,yy in ((23,13),(27,17)):
                    a("arc",x+xx,yy,1.3,0,6.28318);a("fill")
            elif role=="keyboard":
                a("rectangle",x+5,9,25,14);a("stroke")
                for yy in (12,16,20):
                    a("move_to",x+8,yy);a("line_to",x+27,yy);a("stroke")
            else:
                a("new_path");a("arc",x+17,12,8,3.14159,6.28318)
                a("line_to",x+25,20);a("arc",x+17,20,8,0,3.14159)
                a("close_path");a("stroke")
                a("new_path");a("move_to",x+17,5);a("line_to",x+17,14);a("stroke")
            a("set_source_rgba",*battery_rgb(pct),0.94)
            a("select_font_face",b"Sans",0,0);a("set_font_size",19)
            if pct is not None:
                a("move_to",x+36,23);a("show_text",percent_label(pct).encode())
            a("new_path")
        return 1
    sig(gobject,"g_signal_connect_data",c.c_ulong,P,S,P,P,P,I)(area,b"draw",c.cast(draw,P),None,None,0)
    sig(gtk,"gtk_widget_realize",None,P)(window)
    gwindow=sig(gtk,"gtk_widget_get_window",P,P)(window)
    if not gwindow:raise RuntimeError("Surface graphique introuvable.")
    region=sig(cairo,"cairo_region_create",P)()
    sig(gtk,"gtk_widget_input_shape_combine_region",None,P,P)(window,region)
    sig(gdk,"gdk_window_set_pass_through",None,P,I)(gwindow,1)
    sig(cairo,"cairo_region_destroy",None,P)(region)
    state["active"]=es_active(args.app_id)
    if not state["active"] and not args.continuous:
        raise RuntimeError("EmulationStation a perdu le focus, aperçu annulé.")
    quit_main=sig(gtk,"gtk_main_quit",None)
    hide=sig(gtk,"gtk_widget_hide",None,P)
    end=time.monotonic()+20
    last_sequence=-1
    resize=sig(gtk,"gtk_window_resize",None,P,I,I)
    set_size=sig(gtk,"gtk_widget_set_size_request",None,P,I,I)
    queue_draw=sig(gtk,"gtk_widget_queue_draw",None,P)
    show=sig(gtk,"gtk_widget_show_all",None,P)
    present=sig(gtk,"gtk_window_present",None,P)
    keep_above=sig(gtk,"gtk_window_set_keep_above",None,P,I)
    TIMER=c.CFUNCTYPE(I,P)
    visible=False;last_geometry_check=0;last_draw_rows=None;last_width=width
    move_window=sig(gtk,"gtk_window_move",None,P,I,I)
    def place_x11():
        if not x11:return
        x=selected[2].x + (screen_w-horizontal-last_width if top_zone else horizontal)
        y=selected[2].y + vertical
        move_window(window,int(x),int(y))
    if x11:place_x11()
    @TIMER
    def tick(data):
        nonlocal rows,last_sequence,horizontal,vertical,mx,my,source,visible,last_geometry_check,last_draw_rows,last_width
        try:
            if args.parent_pid is not None and os.getppid()!=args.parent_pid:
                overlay_event("[FERMETURE]",args.zone,"parent disparu")
                state["stop"]=True;hide(window);quit_main();return 0
            if not args.continuous and time.monotonic()>=end:
                overlay_event("[FERMETURE]",args.zone,"fin aperçu")
                state["stop"]=True;hide(window);quit_main();return 0
            state["active"]=es_active(args.app_id)
            if not state["active"]:
                if visible:
                    hide(window);visible=False
                    overlay_event("[MASQUAGE]",args.zone,"focus ES non confirmé ; données conservées")
                if not args.continuous:state["stop"]=True;quit_main();return 0
                return 1
            now=time.monotonic()
            if now-last_geometry_check>=1 or not visible:
                last_geometry_check=now
                new=geometry()
                if new!=(horizontal,vertical,mx,my,source):
                    horizontal,vertical,mx,my,source=new
                    if x11:place_x11()
                    else:
                        margin=sig(layer,"gtk_layer_set_margin",None,P,I,I)
                        margin(window,1 if top_zone else 0,horizontal)
                        margin(window,2,vertical)
                    overlay_event("[DÉPLACEMENT]",args.zone,"PID",os.getpid(),": marge",horizontal,"haut",vertical,"bordure",mx,my)
            if last_sequence!=state["sequence"]:
                last_sequence=state["sequence"];rows=state["rows"]
            w=rows_width(rows)
            fits=horizontal+w<=screen_w-mx and vertical+height<=screen_h-my
            desired=visibility_decision(state["active"],rows,fits)
            if desired:
                if last_width!=w:
                    set_size(area,w,height);resize(window,w,height);last_width=w
                    if x11:place_x11()
                if not visible:
                    show(window);visible=True
                    if x11:
                        keep_above(window,1)
                        present(window)
                    overlay_event("[AFFICHAGE]",args.zone,"PID",os.getpid())
                if last_draw_rows!=rows:
                    queue_draw(area);last_draw_rows=list(rows)
            elif visible:
                hide(window);visible=False
                overlay_event("[MASQUAGE]",args.zone,"aucune donnée" if not rows else "zone hors limites")
            return 1
        except Exception as e:
            overlay_event("[ERREUR SURCOUCHE]",args.zone,repr(e))
            state["stop"]=True;hide(window);quit_main();return 0
    @TIMER
    def activity_tick(data):
        nonlocal active_icons
        if state["stop"]:return 0
        try:
            new=activity.poll([row[3] for row in rows if len(row)>3])
            if new!=active_icons:
                active_icons=new;queue_draw(area)
        except Exception as e:
            print("[ACTIVITÉ] Lecture interrompue :",e,flush=True)
            active_icons={};queue_draw(area);return 0
        return 1
    sig(glib,"g_timeout_add",c.c_uint,c.c_uint,TIMER,P)(350,tick,None)
    if activity is not None:sig(glib,"g_timeout_add",c.c_uint,c.c_uint,TIMER,P)(25,activity_tick,None)
    print("[INFO] Surcouche continue." if args.continuous else "[INFO] Aperçu 20 secondes.",flush=True)
    # Only tick may map a surface, after a fresh positive focus check.
    sig(gtk,"gtk_main",None)()
    state["stop"]=True
    if activity is not None:activity.shutdown()
    sig(gtk,"gtk_widget_destroy",None,P)(window)
    overlay_event("[FERMETURE]",args.zone,"PID",os.getpid())


def main():
    args=sys.argv[1:]
    if args and args[0]=="--proxy":return proxy(ORIGINAL,args[1:])
    if args and args[0]=="--launch-proxy":return launch_proxy(args[1:])
    if args==["--players-status"]:players_status();return 0
    if args==["--overlay-status"]:overlay_status();return 0
    if args==["--players-off"]:
        require_batocera()
        if not HELPER.is_file():raise RuntimeError("Installer le correctif avant de régler les joueurs.")
        PLAYERS_OFF.touch();launch_stop();print("[OK] Ordre natif rétabli.");return 0
    if args==["--players-on"]:
        require_batocera()
        if not HELPER.is_file():raise RuntimeError("Installer le correctif avant de régler les joueurs.")
        launch_check();PLAYERS_OFF.unlink(missing_ok=True);launch_start();return 0
    if args==["--check"]:check11()
    elif args==["--self-test"]:self_test();bolt_test();hid_test();preview4_test();preview5_test();test11();test12();test13();test131();test132();test133();test14();test15();test151();test152();test153();test154()
    elif args==["--border-status"]:border_diagnostic()
    elif args==["--service-start"]:service_start()
    elif args==["--service-stop"]:service_stop()
    elif args in (["--status"],["--service-status"]):status()
    elif args==["--overlay-worker"]:overlay_worker()
    elif args and args[0]=="--preview-overlay":overlay_preview(args[1:])
    elif args and args[0] in ("--clock-position","--clock-auto"):configure_clock(args)
    elif args==["--focus-off"]:
        require_batocera()
        if not HELPER.is_file():raise RuntimeError("Installer le correctif avant de modifier le focus.")
        FOCUS_DISABLED.touch()
        print("[OK] Focus automatique désactivé.")
    elif args==["--focus-on"]:
        require_batocera()
        if not HELPER.is_file():raise RuntimeError("Installer le correctif avant de modifier le focus.")
        FOCUS_DISABLED.unlink(missing_ok=True)
        print("[OK] Focus automatique autorisé au prochain démarrage.")
    elif args==["--mode-natif"]:switch_mode("natif")
    elif args==["--mode-couleurs"]:switch_mode("couleurs")
    elif args==["--uninstall"]:uninstall11()
    elif args in ([],["--install"]):install11()
    elif args==["--install-couleurs"]:install11("couleurs")
    else:raise RuntimeError("Options : --check, --install, --install-couleurs, --mode-natif, --mode-couleurs, --focus-on, --focus-off, --clock-position DROITE HAUT, --clock-auto, --border-status, --overlay-status, --players-status, --players-on, --players-off, --status, --uninstall")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("[ERREUR]",e,file=sys.stderr)
        sys.exit(1)

