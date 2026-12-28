#!/usr/bin/env python3
"""Gestionnaire Batocera V5.8 STABLE — gestionnaire autonome Batocera 44.
   Systèmes personnalisés, raccourci Windows et visuels Ports intégrés.
"""
import base64, datetime, hashlib, io, os, re, runpy, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET

HELPER_B64 = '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'
HELPER_HASH = '2da6e5ae5a7518088169e26fa999ad4657e812626a05aab5013ddb51f5eabd59'
MENU = '# BLONDIN SYSTEMES PERSONNALISES V58.2 STABLE\npython3 /userdata/system/blondin-v4/helpers/systemes-perso-v57.py sync >/dev/null 2>&1 || true\nv57_sys(){ python3 /userdata/system/blondin-v4/helpers/systemes-perso-v57.py "$@"; }\nv57_catalog(){\n  local data id state label\n  data="$(v57_sys list)" || return 1\n  [[ -n "$data" ]] || return 0\n  while IFS=$\'\\t\' read -r id state label; do\n    [[ -n "$id" ]] && printf \'%s\\t%s — %s\\n\' "$id" "${id^^}" "$state"\n  done <<< "$data"\n}\nv57_invoke(){\n  printf \'\\033[?25h\' >/dev/tty 2>/dev/null || true\n  v57_sys "$@" || ui_print warning \'Opération non terminée.\'\n  pause\n}\nv41_custom(){\n  local c data i id state label offset=0 n\n  local -a rows=()\n  while :; do\n    refresh_screen; ui_section \'SYSTÈMES PERSONNALISÉS\'\n    rows=()\n    if data="$(v57_sys list 2>&1)"; then\n      [[ -z "$data" ]] || mapfile -t rows <<< "$data"\n      n=${#rows[@]}\n      ((offset<n)) || offset=0\n      ui_print info "  $n système(s) détecté(s)"\n      for ((i=offset;i<n && i<offset+4;i++)); do\n        IFS=$\'\\t\' read -r id state label <<< "${rows[i]}"\n        case "$state" in\n          Installé) ui_print success "  ✓ ${id^^} — $state";;\n          *) ui_print warning "  ! ${id^^} — $state";;\n        esac\n      done\n      if ((n>4)); then ui_print info "  Page $((offset/4+1))/$(((n+3)/4))"; fi\n    else\n      n=0;offset=0;ui_print warning "  Liste indisponible : $data"\n    fi\n    echo\n    ui_item \'1) Installer / créer un système\'\n    ui_item \'2) Vérifier / réparer un système\'\n    ui_item \'3) Sauvegarder les systèmes\'\n    ui_item \'4) Restaurer les systèmes\'\n    ui_item \'5) Désinstaller un système\'\n    ((offset>0)) && ui_item \'8) Page précédente\'\n    ((offset+4<n)) && ui_item \'9) Page suivante\'\n    ui_item \'0) Retour\'\n    c="$(read_key \'Votre choix : \')" || return 0\n    case "$c" in\n      1) v57_invoke create;;\n      2) if v502_pick \'SYSTÈME À VÉRIFIER\' v57_catalog; then v57_invoke diagnose "$V502_SELECTED"; fi;;\n      3) v57_invoke backup;;\n      4) v57_invoke restore;;\n      5) if v502_pick \'SYSTÈME À DÉSINSTALLER\' v57_catalog; then v57_invoke delete "$V502_SELECTED"; fi;;\n      8) ((offset>=4)) && offset=$((offset-4));;\n      9) ((offset+4<n)) && offset=$((offset+4));;\n      0|__ESC__) return 0;;\n      q|Q) exit 0;;\n    esac\n  done\n}\n'
WINDOWS_SCRIPT = '#!/bin/bash\n# BLONDIN EDITION — Redémarrer directement sous Windows\n# À placer dans /userdata/roms/ports/\n\nset -u\n\nclear 2>/dev/null || true\necho "=========================================="\necho "     REDÉMARRER DIRECTEMENT SOUS WINDOWS"\necho "=========================================="\necho\n\nif [[ "$(id -u)" != "0" ]]; then\n    echo "[ERREUR] Ce raccourci doit être exécuté en root."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nif ! command -v efibootmgr >/dev/null 2>&1; then\n    echo "[ERREUR] efibootmgr est introuvable."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nmapfile -t WINDOWS_ENTRIES < <(\n    efibootmgr 2>/dev/null | sed -nE \\\n        \'s/^Boot([0-9A-Fa-f]{4})\\*?[[:space:]]+Windows Boot Manager.*/\\1/p\'\n)\n\nif (( ${#WINDOWS_ENTRIES[@]} == 0 )); then\n    echo "[ERREUR] Aucune entrée Windows Boot Manager détectée."\n    echo\n    efibootmgr 2>/dev/null || true\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\nif (( ${#WINDOWS_ENTRIES[@]} > 1 )); then\n    echo "Plusieurs entrées Windows ont été détectées :"\n    for i in "${!WINDOWS_ENTRIES[@]}"; do\n        printf \'  %d) Boot%s\\n\' "$((i + 1))" "${WINDOWS_ENTRIES[$i]}"\n    done\n    echo\n    read -r -p "Choix [1-${#WINDOWS_ENTRIES[@]}] : " CHOICE\n    if ! [[ "$CHOICE" =~ ^[0-9]+$ ]] || (( CHOICE < 1 || CHOICE > ${#WINDOWS_ENTRIES[@]} )); then\n        echo "[INFO] Annulé."\n        exit 0\n    fi\n    WINDOWS_BOOT="${WINDOWS_ENTRIES[$((CHOICE - 1))]}"\nelse\n    WINDOWS_BOOT="${WINDOWS_ENTRIES[0]}"\nfi\n\necho\necho "Entrée sélectionnée : Windows Boot Manager (Boot$WINDOWS_BOOT)"\necho "Le prochain démarrage sera effectué sous Windows."\necho\n\nif ! efibootmgr -n "$WINDOWS_BOOT"; then\n    echo "[ERREUR] Impossible de définir le prochain démarrage."\n    read -r -n 1 -p "Appuyez sur une touche..." _\n    exit 1\nfi\n\necho "[OK] Windows sera lancé au prochain démarrage."\nsleep 1\nshutdown -r now\n'
WINDOWS_MEDIA_URL = 'https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/visuels_ports_batocera_logiciels.zip'
SOURCE = zlib.decompress(base64.b64decode(HELPER_B64))
if hashlib.sha256(SOURCE).hexdigest()!=HELPER_HASH:raise SystemExit('Intégrité du module V5.7 incorrecte.')
NS={'__name__':'blondin_v57_module'}
exec(compile(SOURCE,'systemes-perso-v57.py','exec'),NS)
Manager,Error,require,atomic,read,safe = (NS[k] for k in ('Manager','Error','require','atomic','read','safe'))
MARK='# BLONDIN SYSTEMES PERSONNALISES V58.2 STABLE'
AUTO='    # BLONDIN V57 : intégrer les nouvelles définitions créées au prochain backup général.\n    selected |= {custom_slug(p.name) for p in custom_defs() if b"<!-- BLONDIN SYSTEME PERSONNALISE V57 -->" in p.read_bytes()}\n'
ANCHOR='    selected=get_selected(dev)|set(already or ())\n'
OLD='v41_custom(){ backup_params_engine custom_menu; pause; }'
def patch(s):
    old_mark='# BLONDIN SYSTEMES PERSONNALISES V57 TEST'
    old_stable='# BLONDIN SYSTEMES PERSONNALISES V57 STABLE'
    old_v58='# BLONDIN SYSTEMES PERSONNALISES V58 STABLE'
    legacy_menu=False
    if MARK in s or old_mark in s or old_stable in s or old_v58 in s:
        if old_mark in s:s=s.replace(old_mark,MARK,1)
        if old_stable in s:s=s.replace(old_stable,MARK,1)
        if old_v58 in s:s=s.replace(old_v58,MARK,1)
        legacy_menu = MENU not in s
        if legacy_menu:
            s=s.replace(MARK,MARK+'\npython3 /userdata/system/blondin-v4/helpers/systemes-perso-v57.py sync >/dev/null 2>&1 || true',1)
        prior=r'v5\.(?:7|8)(?:\.2)?(?: R2)?(?: TEST| STABLE)?'
    else:
        require(s.count(OLD)==1 and 'v502_pick(){' in s and 'v41_system_order(){' in s and s.count(ANCHOR)==1,'Gestionnaire non reconnu : mise à niveau refusée')
        s=s.replace(OLD,MENU.rstrip('\n'),1).replace(ANCHOR,ANCHOR+AUTO,1)
        prior=r'v5\.6\.2(?: R2 TEST)?'
    # Ne changer que les bannières du gestionnaire, jamais la version Quiver.
    for prefix in ("ui_print gold '  ","v501_center menu '"):
        pattern=re.escape(prefix)+prior+r'(?=  •  BATOCERA 44)'
        s,n=re.subn(pattern,prefix+'v5.8.2 STABLE',s)
        require(n==1,'Bannière V5.6.2/V5.7 non reconnue')
    return re.sub(r'(?m)^(# Gestionnaire Batocera BLONDIN EDITION )'+prior,r'\g<1>v5.8.2 STABLE',s,count=1)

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
    require('v5.8.2 STABLE' in o and 'v57_invoke create' in o,'Menu absent')
    old=o.replace('v5.8.2 STABLE','v5.7 STABLE');require(patch(old)==o,'Mise à niveau ancienne version incorrecte')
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
        print('[OK] V5.8.2 STABLE déjà installée ; raccourci Windows, visuels et runners vérifiés.')
        print('[IMPORTANT] Après chaque changement de runner Wine dans un jeu personnalisé, fermez puis relancez le Gestionnaire pour synchroniser windows.')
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
    print('[OK] V5.8.2 STABLE installée. Sauvegarde :',b)
    print('[IMPORTANT] Après chaque changement de runner Wine dans un jeu personnalisé, fermez puis relancez le Gestionnaire pour synchroniser windows.')
    print('[INFO] Aucun redémarrage forcé de Batocera.')

if __name__=='__main__':
    try:
        args=sys.argv[1:]
        require(args in ([],['--check'],['--self-test']),'Syntaxe : script [--check | --self-test]')
        selftest()
        if args!=['--self-test']:install(args==['--check'])
    except Exception as e:print('[ERREUR]',e,file=sys.stderr);sys.exit(1)

