#!/usr/bin/env python3
# Correctif Batterie Bluetooth - BLONDIN EDITION - V1.1 PREVIEW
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

VERSION = "1.1-PREVIEW"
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


# V1.1 PREVIEW : prototype non persistant, sans toucher à la V1.0.
def graphical_env():
    for comm in ("emulationstation","labwc"):
        for p in Path("/proc").glob("[0-9]*"):
            if read(p/"comm") != comm:
                continue
            try:
                env = dict(x.split("=",1) for x in (p/"environ").read_bytes().decode(errors="replace").split("\0") if "=" in x)
                for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR"):
                    if env.get(k):
                        os.environ[k]=env[k]
                if all(os.environ.get(k) for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR")):
                    break
            except OSError:
                pass
        if all(os.environ.get(k) for k in ("WAYLAND_DISPLAY","XDG_RUNTIME_DIR")):
            break
    os.environ.setdefault("WAYLAND_DISPLAY","wayland-0")
    os.environ.setdefault("XDG_RUNTIME_DIR","/var/run")
    os.environ["GDK_BACKEND"]="wayland"

def hid_peripherals(root=Path("/sys/class/power_supply"), inputs=Path("/sys/class/input")):
    rows=[]
    for p in sorted(root.glob("*")):
        if read(p/"type")!="Battery" or read(p/"scope")!="Device":
            continue
        if read(p/"online")=="0" or read(p/"present")=="0":
            continue
        capacity=read(p/"capacity")
        if not valid_battery(capacity):
            continue
        dev=(p/"device").resolve()
        name=read(p/"model_name")
        props=dict(line.split("=",1) for line in read(dev/"uevent").splitlines() if "=" in line)
        name=props.get("HID_NAME",name)
        roles=set()
        for event in inputs.glob("event*"):
            try:
                node=event.resolve()
                if dev not in node.parents:
                    continue
                out=run(["udevadm","info","--query=property","--path",str(node)],0.8)
                if "ID_INPUT_KEYBOARD=1" in out.splitlines():
                    roles.add("keyboard")
                if "ID_INPUT_MOUSE=1" in out.splitlines():
                    roles.add("mouse")
            except OSError:
                continue
        if len(roles)==1:
            rows.append((next(iter(roles)),name,int(capacity)))
        elif roles:
            print("[INFO] Rôle ambigu :",name)
        else:
            print("[INFO] Batterie HID sans rôle clavier/souris confirmé :",name)
    return rows

def es_active(appid):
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
    layer=c.CDLL("libgtk-layer-shell.so.0"); cairo=c.CDLL("libcairo.so.2")
    glib=c.CDLL("libglib-2.0.so.0"); gobject=c.CDLL("libgobject-2.0.so.0")
    def sig(lib,name,restype,*args):
        f=getattr(lib,name);f.restype=restype;f.argtypes=list(args);return f
    class Rect(c.Structure):
        _fields_=[("x",I),("y",I),("width",I),("height",I)]
    init=sig(gtk,"gtk_init_check",I,P,P)
    if not init(None,None):
        raise RuntimeError("GTK ne peut pas ouvrir la session Wayland.")
    if not sig(layer,"gtk_layer_is_supported",I)():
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
    sig(layer,"gtk_layer_set_keyboard_mode",None,P,I)
    sig(gtk,"gtk_widget_input_shape_combine_region",None,P,P)
    sig(gdk,"gdk_window_set_pass_through",None,P,I)
    sig(cairo,"cairo_region_create",P)
    return c,gtk,gdk,layer,cairo,glib,gobject,sig,monitors

def overlay_check():
    require_batocera()
    self_test()
    graphical_env()
    print("\n--- Périphériques HID ---")
    rows=hid_peripherals()
    for role,name,pct in rows:
        print("[OK]",role,name,str(pct)+" %")
    print("\n--- Fenêtres Wayland ---")
    print(run(["wlrctl","toplevel","list"],2) or "[ATTENTION] Liste indisponible.")
    print("--- Écrans ---")
    layer_setup()
    print("[OK] GTK Layer Shell et primitives sans focus disponibles.")
    print("[OK] Aucun service ni fichier système modifié.")

def overlay_preview(argv):
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--app-id",required=True)
    parser.add_argument("--monitor",type=int)
    parser.add_argument("--left",type=int,default=240)
    parser.add_argument("--bottom",type=int,default=12)
    args=parser.parse_args(argv)
    if not 0<=args.left<=2000 or not 0<=args.bottom<=1000:
        raise RuntimeError("Marges hors limites.")
    require_batocera()
    graphical_env()
    if "emulationstation" not in re.sub(r'[^a-z]','',args.app_id.lower()):
        raise RuntimeError("App ID EmulationStation requis.")
    if not es_active(args.app_id):
        raise RuntimeError("EmulationStation doit être la fenêtre active. Alt+Tab si nécessaire.")
    rows=hid_peripherals()
    if not rows:
        raise RuntimeError("Aucune batterie de clavier/souris identifiable.")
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
    P=c.c_void_p;I=c.c_int;D=c.c_double;S=c.c_char_p
    window=sig(gtk,"gtk_window_new",P,I)(0)
    sig(gtk,"gtk_window_set_decorated",None,P,I)(window,0)
    sig(gtk,"gtk_window_set_accept_focus",None,P,I)(window,0)
    sig(gtk,"gtk_window_set_focus_on_map",None,P,I)(window,0)
    sig(gtk,"gtk_widget_set_app_paintable",None,P,I)(window,1)
    screen=sig(gtk,"gtk_widget_get_screen",P,P)(window)
    visual=sig(gdk,"gdk_screen_get_rgba_visual",P,P)(screen)
    if not visual:raise RuntimeError("Visuel transparent indisponible.")
    sig(gtk,"gtk_widget_set_visual",None,P,P)(window,visual)
    sig(layer,"gtk_layer_init_for_window",None,P)(window)
    sig(layer,"gtk_layer_set_layer",None,P,I)(window,3)
    sig(layer,"gtk_layer_set_monitor",None,P,P)(window,selected[1])
    sig(layer,"gtk_layer_set_keyboard_mode",None,P,I)(window,0)
    sig(layer,"gtk_layer_set_exclusive_zone",None,P,I)(window,0)
    for edge,margin in ((0,args.left),(3,args.bottom)):
        sig(layer,"gtk_layer_set_anchor",None,P,I,I)(window,edge,1)
        sig(layer,"gtk_layer_set_margin",None,P,I,I)(window,edge,margin)
    width=100*len(rows);height=32
    if args.left+width>selected[2].width or args.bottom+height>selected[2].height:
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
        "fill":()
    }.items(): f[name]=sig(cairo,"cairo_"+name,None,P,*types)
    DRAW=c.CFUNCTYPE(I,P,P,P)
    @DRAW
    def draw(widget,cr,data):
        def a(name,*v):f[name](cr,*v)
        a("set_operator",0);a("paint");a("set_operator",2)
        for i,(role,name,pct) in enumerate(rows):
            x=100*i+3
            a("set_source_rgba",0,0,0,0.65);a("rectangle",x,2,94,28);a("fill")
            a("set_source_rgba",1,1,1,0.92);a("set_line_width",1.5)
            if role=="keyboard":
                a("rectangle",x+5,9,25,14);a("stroke")
                for yy in (12,16,20):
                    a("move_to",x+8,yy);a("line_to",x+27,yy);a("stroke")
            else:
                a("arc",x+17,12,8,3.14159,6.28318)
                a("line_to",x+25,20);a("arc",x+17,20,8,0,3.14159)
                a("line_to",x+9,12);a("stroke")
                a("move_to",x+17,5);a("line_to",x+17,14);a("stroke")
            if pct<=20:a("set_source_rgba",1,0.35,0.35,1)
            elif pct<=50:a("set_source_rgba",1,0.76,0.25,1)
            a("select_font_face",b"Sans",0,1);a("set_font_size",17)
            a("move_to",x+36,22);a("show_text",(str(pct)+" %").encode())
        return 1
    sig(gobject,"g_signal_connect_data",c.c_ulong,P,S,P,P,P,I)(area,b"draw",c.cast(draw,P),None,None,0)
    sig(gtk,"gtk_widget_realize",None,P)(window)
    gwindow=sig(gtk,"gtk_widget_get_window",P,P)(window)
    if not gwindow:raise RuntimeError("Surface graphique introuvable.")
    region=sig(cairo,"cairo_region_create",P)()
    sig(gtk,"gtk_widget_input_shape_combine_region",None,P,P)(window,region)
    sig(gdk,"gdk_window_set_pass_through",None,P,I)(gwindow,1)
    sig(cairo,"cairo_region_destroy",None,P)(region)
    if not es_active(args.app_id):
        raise RuntimeError("EmulationStation a perdu le focus, aperçu annulé.")
    quit_main=sig(gtk,"gtk_main_quit",None)
    hide=sig(gtk,"gtk_widget_hide",None,P)
    end=time.monotonic()+20
    TIMER=c.CFUNCTYPE(I,P)
    @TIMER
    def tick(data):
        if time.monotonic()>=end or not es_active(args.app_id):
            hide(window);quit_main();return 0
        return 1
    sig(glib,"g_timeout_add",c.c_uint,c.c_uint,TIMER,P)(350,tick,None)
    print("[INFO] Aperçu 20 secondes, arrêt si EmulationStation perd le focus.",flush=True)
    sig(gtk,"gtk_widget_show_all",None,P)(window)
    sig(gtk,"gtk_main",None)()
    sig(gtk,"gtk_widget_destroy",None,P)(window)
    print("[OK] Aperçu fermé. Aucun changement persistant.")


def main():
    args = sys.argv[1:]
    if args == ["--check"] or args == ["--check-overlay"]:
        overlay_check()
    elif args and args[0] == "--preview-overlay":
        overlay_preview(args[1:])
    elif args == ["--self-test"]:
        self_test()
    else:
        print("V1.1 PREVIEW : --check ou --preview-overlay --app-id IDENTIFIANT. Aucune installation autorisée.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("[ERREUR]",e,file=sys.stderr)
        sys.exit(1)
