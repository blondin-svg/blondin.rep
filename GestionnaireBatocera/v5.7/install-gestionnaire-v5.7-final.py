#!/usr/bin/env python3
"""Gestionnaire Batocera V5.7 STABLE — gestionnaire autonome Batocera 44.
   Systèmes personnalisés, raccourci Windows et visuels Ports intégrés.
"""
import base64, datetime, hashlib, io, os, re, runpy, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET

HELPER_B64 = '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'
HELPER_HASH = '63b83852a4a56c4af0228a5532dd06da26314b1175ca26fa93b6e2e7f7efd3ba'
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
    require(data.startswith(b'\x89PNG\r\n\x1a\n') if suffix=='.png' else data.startswith(b'\xff\xd8\xff'),'Visuel Windows '+role+' invalide')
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

def migrate_custom_commands(root):
    es=root/'system/configs/emulationstation'
    for name in ('hacks','windowsretro'):
        cfg=es/('es_systems_'+name+'.cfg')
        if not cfg.is_file():
            continue
        data=read(cfg).decode('utf-8')
        fixed=data.replace('-systemname %SYSTEMNAME%','-systemname windows').replace('-system %SYSTEM%','-system windows')
        if fixed!=data:
            atomic(cfg,fixed.encode('utf-8'))
            print('[OK] Commande personnalisée corrigée :',name)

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
    for custom_name in ('hacks','windowsretro'):
        custom_cfg=root/'system/configs/emulationstation'/('es_systems_'+custom_name+'.cfg')
        if custom_cfg.exists():atomic(b/custom_cfg.name,read(custom_cfg))
    try:
        atomic(helper,SOURCE);os.chmod(helper,0o755)
        atomic(manager,o.encode());os.chmod(manager,0o755)
        migrate_custom_commands(root)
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

