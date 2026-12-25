#!/usr/bin/env python3
"""Gestionnaire Batocera V5.7 STABLE — gestionnaire autonome Batocera 44.
   Systèmes personnalisés, raccourci Windows et visuels Ports intégrés.
"""
import base64, datetime, hashlib, io, os, re, runpy, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET

HELPER_B64 = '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'
HELPER_HASH = '2d228eeda69d395209857613a8c8234d653382ba61a3dad26f497ffe147e62cf'
MENU = '# BLONDIN SYSTEMES PERSONNALISES V57 STABLE\nv57_sys(){ python3 /userdata/system/blondin-v4/helpers/systemes-perso-v57.py "$@"; }\nv57_catalog(){\n  local data id state label\n  data="$(v57_sys list)" || return 1\n  [[ -n "$data" ]] || return 0\n  while IFS=$\'\\t\' read -r id state label; do\n    [[ -n "$id" ]] && printf \'%s\\t%s — %s\\n\' "$id" "${id^^}" "$state"\n  done <<< "$data"\n}\nv57_invoke(){\n  printf \'\\033[?25h\' >/dev/tty 2>/dev/null || true\n  v57_sys "$@" || ui_print warning \'Opération non terminée.\'\n  pause\n}\nv41_custom(){\n  local c data i id state label offset=0 n\n  local -a rows=()\n  while :; do\n    refresh_screen; ui_section \'SYSTÈMES PERSONNALISÉS\'\n    rows=()\n    if data="$(v57_sys list 2>&1)"; then\n      [[ -z "$data" ]] || mapfile -t rows <<< "$data"\n      n=${#rows[@]}\n      ((offset<n)) || offset=0\n      ui_print info "  $n système(s) détecté(s)"\n      for ((i=offset;i<n && i<offset+4;i++)); do\n        IFS=$\'\\t\' read -r id state label <<< "${rows[i]}"\n        case "$state" in\n          Installé) ui_print success "  ✓ ${id^^} — $state";;\n          *) ui_print warning "  ! ${id^^} — $state";;\n        esac\n      done\n      if ((n>4)); then ui_print info "  Page $((offset/4+1))/$(((n+3)/4))"; fi\n    else\n      n=0;offset=0;ui_print warning "  Liste indisponible : $data"\n    fi\n    echo\n    ui_item \'1) Installer / créer un système\'\n    ui_item \'2) Vérifier / réparer un système\'\n    ui_item \'3) Sauvegarder les systèmes\'\n    ui_item \'4) Restaurer les systèmes\'\n    ui_item \'5) Désinstaller un système\'\n    ((offset>0)) && ui_item \'8) Page précédente\'\n    ((offset+4<n)) && ui_item \'9) Page suivante\'\n    ui_item \'0) Retour\'\n    c="$(read_key \'Votre choix : \')" || return 0\n    case "$c" in\n      1) v57_invoke create;;\n      2) if v502_pick \'SYSTÈME À VÉRIFIER\' v57_catalog; then v57_invoke diagnose "$V502_SELECTED"; fi;;\n      3) v57_invoke backup;;\n      4) v57_invoke restore;;\n      5) if v502_pick \'SYSTÈME À DÉSINSTALLER\' v57_catalog; then v57_invoke delete "$V502_SELECTED"; fi;;\n      8) ((offset>=4)) && offset=$((offset-4));;\n      9) ((offset+4<n)) && offset=$((offset+4));;\n      0|__ESC__) return 0;;\n      q|Q) exit 0;;\n    esac\n  done\n}\n'
WINDOWS_SCRIPT = '#!/bin/bash\n# BLONDIN EDITION — Redémarrer directement sous Windows\n# À placer dans /userdata/roms/ports/\n\nset -u\n\nclear 2>/dev/null || true\necho "=========================================="\necho "     REDÉMARRER DIRECTEMENT SOUS WINDOWS"\necho "=========================================="\necho\n\nif [[ "$(id -u)" != "0" ]]; then\n    echo "[ERREUR] Ce raccourci doit être exécuté en root."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nif ! command -v efibootmgr >/dev/null 2>&1; then\n    echo "[ERREUR] efibootmgr est introuvable."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nmapfile -t WINDOWS_ENTRIES < <(\n    efibootmgr 2>/dev/null | sed -nE \\\n        \'s/^Boot([0-9A-Fa-f]{4})\\*?[[:space:]]+Windows Boot Manager.*/\\1/p\'\n)\n\nif (( ${#WINDOWS_ENTRIES[@]} == 0 )); then\n    echo "[ERREUR] Aucune entrée Windows Boot Manager détectée."\n    echo\n    efibootmgr 2>/dev/null || true\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nif (( ${#WINDOWS_ENTRIES[@]} > 1 )); then\n    echo "Plusieurs entrées Windows ont été détectées :"\n    for i in "${!WINDOWS_ENTRIES[@]}"; do\n        printf \'  %d) Boot%s\\n\' "$((i + 1))" "${WINDOWS_ENTRIES[$i]}"\n    done\n    echo\n    read -r -p "Choix [1-${#WINDOWS_ENTRIES[@]}] : " CHOICE\n    if ! [[ "$CHOICE" =~ ^[0-9]+$ ]] || (( CHOICE < 1 || CHOICE > ${#WINDOWS_ENTRIES[@]} )); then\n        echo "[INFO] Annulé."\n        exit 0\n    fi\n    WINDOWS_BOOT="${WINDOWS_ENTRIES[$((CHOICE - 1))]}"\nelse\n    WINDOWS_BOOT="${WINDOWS_ENTRIES[0]}"\nfi\n\necho\necho "Entrée sélectionnée : Windows Boot Manager (Boot$WINDOWS_BOOT)"\necho "Le prochain démarrage sera effectué sous Windows."\necho\n\nif ! efibootmgr -n "$WINDOWS_BOOT"; then\n    echo "[ERREUR] Impossible de définir le prochain démarrage."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\necho "[OK] Windows sera lancé au prochain démarrage."\nsleep 1\nshutdown -r now\n'
WINDOWS_MEDIA_URL = 'https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/visuels_ports_batocera_logiciels.zip'
SOURCE = zlib.decompress(base64.b64decode(HELPER_B64))
if hashlib.sha256(SOURCE).hexdigest()!=HELPER_HASH:raise SystemExit('Intégrité du module V5.7 incorrecte.')
NS={'__name__':'blondin_v57_module'}
exec(compile(SOURCE,'systemes-perso-v57.py','exec'),NS)
Manager,Error,require,atomic,read,safe = (NS[k] for k in ('Manager','Error','require','atomic','read','safe'))
MARK='# BLONDIN SYSTEMES PERSONNALISES V57 STABLE'
AUTO='    # BLONDIN V57 : intégrer les nouvelles définitions créées au prochain backup général.\n    selected |= {custom_slug(p.name) for p in custom_defs() if b"<!-- BLONDIN SYSTEME PERSONNALISE V57 -->" in p.read_bytes()}\n'
ANCHOR='    selected=get_selected(dev)|set(already or ())\n'
OLD='v41_custom(){ backup_params_engine custom_menu; pause; }'
def patch(s):
    old_mark='# BLONDIN SYSTEMES PERSONNALISES V57 TEST'
    if MARK in s or old_mark in s:
        if old_mark in s:s=s.replace(old_mark,MARK,1)
        require(MENU in s and AUTO in s,'Module V5.7 modifié ; aucune réécriture automatique')
        prior=r'v5\.7(?: R2)?(?: TEST| STABLE)?'
    else:
        require(s.count(OLD)==1 and 'v502_pick(){' in s and 'v41_system_order(){' in s and s.count(ANCHOR)==1,'Gestionnaire non reconnu : mise à niveau refusée')
        s=s.replace(OLD,MENU.rstrip('\n'),1).replace(ANCHOR,ANCHOR+AUTO,1)
        prior=r'v5\.6\.2(?: R2 TEST)?'
    # Ne changer que les bannières du gestionnaire, jamais la version Quiver.
    for prefix in ("ui_print gold '  ","v501_center menu '"):
        pattern=re.escape(prefix)+prior+r'(?=  •  BATOCERA 44)'
        s,n=re.subn(pattern,prefix+'v5.7 STABLE',s)
        require(n==1,'Bannière V5.6.2/V5.7 non reconnue')
    return re.sub(r'(?m)^(# Gestionnaire Batocera BLONDIN EDITION )'+prior,r'\g<1>v5.7 STABLE',s,count=1)

def selftest():
    from xml.etree import ElementTree as E
    def must_fail(fn):
        try:fn()
        except (Error,ValueError,OSError,E.ParseError):return
        raise AssertionError('Refus de sécurité attendu')
    rows=[{'name':'snes','visible':True},{'name':'hidden','visible':False},{'name':'windows','visible':'true'},
          {'name':'empty','visible':'false'},{'name':'collection','visible':True},{'name':'snes','visible':True}]
    assert NS['visible_names'](rows)==['snes','windows','collection']
    must_fail(lambda:NS['visible_names']([{'name':'snes'}]))
    must_fail(lambda:NS['visible_names']([{'name':'snes','visible':'unknown'}]))
    n=E.fromstring('<system><fullname>Test</fullname></system>')
    assert [k for k,_ in NS['reference_items']({'snes':n,'hidden':n,'windows':n},NS['visible_names'](rows))]==['snes','windows']
    chars=list('abcd');pos=4
    pos=NS['edit_key'](chars,pos,'backspace');assert ''.join(chars)=='abc' and pos==3
    pos=NS['edit_key'](chars,pos,'left');pos=NS['edit_key'](chars,pos,'delete');assert ''.join(chars)=='ab' and pos==2
    pos=NS['edit_key'](chars,pos,'home');pos=NS['edit_key'](chars,pos,'delete');assert ''.join(chars)=='b' and pos==0
    print('[OK] Sélection réelle ES : ordre, systèmes cachés exclus, catalogue protégé ; édition clavier.')
    sample='<systemList><system><name>windows</name><fullname>Windows</fullname><path>/userdata/roms/windows</path><extension>.pc .squashfs</extension><command>emulatorlauncher -system %SYSTEM% -rom %ROM%</command><platform>windows</platform><theme>windows</theme><emulators><emulator name="wine"><cores><core default="true">wine</core></cores></emulator></emulators></system></systemList>'
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'userdata';base=Path(t)/'base';base.mkdir();(base/'es_systems.cfg').write_text(sample)
        m=Manager(root,base);m.es.mkdir(parents=True);m.rom.mkdir(parents=True)
        m.conf.write_text('global.video=auto\nwindows.emulator=wine\n')
        native_bytes=(base/'es_systems.cfg').read_bytes()
        (m.es/'es_systems_windows.cfg').write_text('<systemList><system><name>windows</name><extension>.exe</extension></system></systemList>')
        (m.es/'es_systems_lindbergh.cfg').write_text('<systemList><system><name>lindbergh</name></system></systemList>')
        m.create('windowsretro','windows','Windows Retro','.pc .squashfs','windowsretro',('wine','wine'))
        assert list(m.scan()[0])==['windowsretro']
        n=m.single('windowsretro');assert n.findtext('name')=='windowsretro' and ' -system windows ' in n.findtext('command') and '%SYSTEM%' not in n.findtext('command')
        assert b'windowsretro.emulator=wine' in m.conf.read_bytes() and b'windows.emulator=wine' in m.conf.read_bytes()
        assert NS['MARK'] in m.cfg('windowsretro').read_bytes()
        rom=m.rom/'windowsretro';game=rom/'test.pc';game.mkdir()
        (game/'save.dat').write_bytes(b'SAVE');g=rom/'gamelist.xml';g.write_text('<gameList><!-- keep --><game><path>./test.pc</path><favorite>true</favorite></game></gameList>')
        gdata=g.read_bytes()
        assert m.check('windowsretro')[0][0]=='ok'
        must_fail(lambda:m.create('windowsretro','windows','Duplicate','.pc','retro',('wine','wine')))
        must_fail(lambda:m.create('windows','windows','Native','.pc','retro',('wine','wine')))
        must_fail(lambda:m.create('lindbergh','windows','Loader','.pc','retro',('wine','wine')))
        must_fail(lambda:m.create('../escape','windows','Escape','.pc','retro',('wine','wine')))
        # Simuler le fichier d'ordre créé par le gestionnaire.
        ag=E.fromstring(sample);ag.append(n);m.aggregate().write_bytes(E.tostring(ag))
        oldcfg=m.cfg('windowsretro').read_bytes()
        b=m.snapshot('windowsretro','manuel')
        n=NS['copy'].deepcopy(n);NS['setval'](n,'fullname','Windows Retro MOD')
        m.commit('windowsretro',n,None,'modifier',marked=True)
        assert m.single('windowsretro').findtext('fullname')=='Windows Retro MOD'
        assert E.fromstring(m.aggregate().read_bytes()).findall('system')[1].findtext('fullname')=='Windows Retro MOD'
        # Une sauvegarde de config invalide ne doit pas écraser la config courante.
        bad=m.snapshot('windowsretro','manuel');(bad/'system.cfg').write_bytes(b'bad')
        must_fail(lambda:m.restore(bad,'windowsretro'))
        # Réparation sûre : gamelist manquant, dans un autre système.
        m.create('hacks','windowsretro','Hacks','.pc','hacks',('wine','wine'))
        (m.rom/'hacks'/'gamelist.xml').unlink();assert any(k=='repair' for k,v in m.check('hacks'))
        m.repair('hacks');assert (m.rom/'hacks'/'gamelist.xml').exists()
        invalid=m.rom/'hacks'/'gamelist.xml';invalid.write_bytes(b'<gameList><game>')
        must_fail(lambda:m.repair('hacks'));assert invalid.read_bytes()==b'<gameList><game>'
        # Définitions en conflit, fichier partagé et lien symbolique sont protégés.
        (m.es/'es_systems_shared.cfg').write_text('<systemList><system><name>other</name></system></systemList>')
        assert m.scan()[0]['other'][0] is None
        must_fail(lambda:m.create('other','windows','Other','.pc','other',('wine','wine')))
        (m.rom/'unsafe').symlink_to(base,target_is_directory=True)
        must_fail(lambda:m.create('unsafe','windows','Unsafe','.pc','unsafe',('wine','wine')))
        # Désinstallation : seul le cfg et son éventuelle copie dans le tri disparaissent.
        m.commit('windowsretro',None,None,'desinstaller',remove=True)
        assert not m.cfg('windowsretro').exists() and game.is_dir() and (game/'save.dat').read_bytes()==b'SAVE' and g.read_bytes()==gdata
        assert [x.findtext('name') for x in E.fromstring(m.aggregate().read_bytes()).findall('system')]==['windows']
        m.restore(b,'windowsretro')
        assert m.single('windowsretro').findtext('fullname')=='Windows Retro' and g.read_bytes()==gdata
        # Restauration même si le XML individuel est corrompu.
        m.cfg('windowsretro').write_text('<systemList>');assert m.check('windowsretro')[0][0]=='error'
        m.restore(b,'windowsretro');assert m.single('windowsretro').findtext('fullname')=='Windows Retro'
        assert (base/'es_systems.cfg').read_bytes()==native_bytes
        assert (m.es/'es_systems_windows.cfg').exists() and (m.es/'es_systems_lindbergh.cfg').exists()
    fixture="# Gestionnaire Batocera BLONDIN EDITION v5.6.2\nui_print gold '  v5.6.2  •  BATOCERA 44'\nv501_center menu 'v5.6.2  •  BATOCERA 44'\nv502_pick(){ :; }\nv41_system_order(){ :; }\n"+OLD+"\n: <<'PY'\n"+ANCHOR+"PY\n"
    o=patch(fixture);require(patch(o)==o,'Patch non idempotent');subprocess.run(['bash','-n'],input=o.encode(),check=True)
    require('v5.7 STABLE' in o and 'v57_invoke create' in o,'Menu absent')
    old=o.replace('v5.7 STABLE','v5.7 R2 TEST');require(patch(old)==o,'Mise à niveau R2 → stable incorrecte')
    print('[OK] Tests : création, copie natif/tri, défauts émulateur, sauvegarde, réparation, restauration, désinstallation, protection des données, conflits, liens, syntaxe et idempotence.')

WINDOWS_DESC = ('Raccourci Ports permettant de redémarrer automatiquement le Mini-PC sous Windows. '
                'Le prochain démarrage EFI est configuré avec efibootmgr, puis Batocera redémarre '
                'sans modifier les jeux ni les sauvegardes. Installation Blondin Edition.')

def _media_bytes(z, role):
    candidates=[]
    for info in z.infolist():
        if info.is_dir(): continue
        name=info.filename.replace('\\','/'); low=name.lower(); stem=Path(name).stem.lower()
        if Path(name).suffix.lower() not in ('.png','.jpg','.jpeg'): continue
        if not any(k in low for k in ('windows','redemarrer','reboot')): continue
        if role not in stem and not re.search(r'(?:^|[-_ .])'+role+r'(?:$|[-_ .])',stem): continue
        candidates.append(info)
    require(len(candidates)==1, 'Visuel Windows '+role+' introuvable ou ambigu dans visuels_ports_batocera_logiciels.zip')
    data=z.read(candidates[0]); suffix=Path(candidates[0].filename).suffix.lower()
    require(data.startswith(b'\\x89PNG\\r\\n\\x1a\\n') if suffix=='.png' else data.startswith(b'\\xff\\xd8\\xff'),'Visuel Windows '+role+' invalide')
    return data

def install_windows_port(root):
    ports=root/'roms/ports'; images=ports/'images/Redemarrer-Windows'; script=ports/'Redemarrer-Windows.sh'
    safe(ports);safe(images);safe(script)
    ports.mkdir(parents=True,exist_ok=True);images.mkdir(parents=True,exist_ok=True)
    atomic(script,WINDOWS_SCRIPT.encode());os.chmod(script,0o755)
    try:
        request=urllib.request.Request(WINDOWS_MEDIA_URL,headers={'User-Agent':'BlondinBatocera/5.7'})
        with urllib.request.urlopen(request,timeout=180) as response:data=response.read(40*1024*1024+1)
        require(len(data)<=40*1024*1024,'Archive visuels Ports trop volumineuse')
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for role,target in (('cover','cover.png'),('fanart','fanart.png'),('logo','logo.png')):
                atomic(images/target,_media_bytes(z,role))
    except Exception as exc:
        raise Error('Installation des visuels Windows impossible : '+str(exc)) from exc
    gl=ports/'gamelist.xml';safe(gl)
    if gl.exists():
        try:tree=ET.ElementTree(ET.fromstring(read(gl)))
        except ET.ParseError as exc:raise Error('gamelist Ports invalide : '+str(exc)) from exc
    else:tree=ET.ElementTree(ET.Element('gameList'))
    rootnode=tree.getroot();games=[g for g in rootnode.findall('game') if (g.findtext('path') or '').strip() in ('Redemarrer-Windows.sh','./Redemarrer-Windows.sh')]
    game=games[0] if games else ET.SubElement(rootnode,'game')
    if len(games)>1:
        for extra in games[1:]:rootnode.remove(extra)
    fields={'path':'./Redemarrer-Windows.sh','name':'Redémarrer sous Windows','desc':WINDOWS_DESC,
            'releasedate':datetime.datetime.now().strftime('%Y%m%dT000000'),'developer':'ChatGPT',
            'publisher':'Blondin Edition','genre':'Utilitaire / Système','image':'./images/Redemarrer-Windows/fanart.png',
            'thumbnail':'./images/Redemarrer-Windows/cover.png','fanart':'./images/Redemarrer-Windows/fanart.png',
            'marquee':'./images/Redemarrer-Windows/logo.png'}
    for key,val in fields.items():
        node=game.find(key)
        if node is None:node=ET.SubElement(game,key)
        node.text=val
    ET.indent(tree,space='  ');atomic(gl,ET.tostring(rootnode,encoding='utf-8',xml_declaration=True)+b'\n')
    print('[OK] Raccourci Windows installé avec chmod +x, visuels et gamelist Ports.')

def batocera():
    require(os.geteuid()==0,'Lancer en SSH root.')
    osr=Path('/etc/os-release').read_text()
    require('batocera' in osr.lower() and re.search(r'\b44\b',osr),'Batocera 44 requis.')

def install(check):
    batocera()
    root=Path('/userdata');manager=root/'system/gestionnaire-batocera.sh';helper=root/'system/blondin-v4/helpers/systemes-perso-v57.py'
    ui=helper.parent/'interface-v501.py'
    require(ui.is_file(),'Interface V5.6.2 absente ; installer la V5.6.2 officielle avant ce test.')
    raw=read(manager);s=raw.decode('utf-8');o=patch(s)
    subprocess.run(['bash','-n'],input=o.encode(),check=True)
    m=Manager(root);entries,native=m.scan()
    print('[OK]',len(native),'systèmes natifs ;',len(entries),'systèmes personnalisés détectés.')
    if check:print('[OK] Vérification terminée ; rien modifié.');return
    if o==s and helper.is_file() and read(helper)==SOURCE and (root/'roms/ports/Redemarrer-Windows.sh').is_file():
        install_windows_port(root)
        print('[OK] V5.7 STABLE déjà installée ; raccourci Windows et visuels vérifiés.')
        return
    safe(helper)
    b=root/'saves/Installscripts/Gestionnaire-V57'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    safe(b);b.mkdir(parents=True,exist_ok=False)
    atomic(b/'gestionnaire-batocera.sh',raw)
    old=read(helper) if helper.exists() else None
    if old is not None:atomic(b/'systemes-perso-v57.py',old)
    old_port=root/'roms/ports/Redemarrer-Windows.sh'
    if old_port.exists():atomic(b/'Redemarrer-Windows.sh',read(old_port))
    try:
        atomic(helper,SOURCE);os.chmod(helper,0o755)
        atomic(manager,o.encode());os.chmod(manager,0o755)
        install_windows_port(root)
    except Exception:
        atomic(manager,raw)
        if old is not None:atomic(helper,old)
        elif helper.exists():helper.unlink()
        raise
    print('[OK] V5.7 STABLE installée. Sauvegarde :',b)
    print('[INFO] Fermer puis relancer le Gestionnaire. Aucun redémarrage forcé.')

if __name__=='__main__':
    try:
        args=sys.argv[1:]
        require(args in ([],['--check'],['--self-test']),'Syntaxe : script [--check | --self-test]')
        selftest()
        if args!=['--self-test']:install(args==['--check'])
    except Exception as e:print('[ERREUR]',e,file=sys.stderr);sys.exit(1)

