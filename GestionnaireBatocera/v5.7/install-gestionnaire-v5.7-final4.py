#!/usr/bin/env python3
"""Gestionnaire Batocera V5.7 STABLE — gestionnaire autonome Batocera 44.
   Systèmes personnalisés, raccourci Windows et visuels Ports intégrés.
"""
import base64, datetime, hashlib, io, os, re, runpy, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET

HELPER_B64 = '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'
HELPER_HASH = 'e0d0693a2c8345d7fd401544e3d0b2cb295095209bacc415945888ec31901ea5'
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
        if NS['sync_custom_wine_runners'](root):
            print('[OK] Runners Wine personnalisés synchronisés avec windows.')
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
        if NS['sync_custom_wine_runners'](root):
            print('[OK] Runners Wine personnalisés synchronisés avec windows.')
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

