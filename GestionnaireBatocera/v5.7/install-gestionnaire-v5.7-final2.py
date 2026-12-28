#!/usr/bin/env python3
"""Gestionnaire Batocera V5.7 STABLE — gestionnaire autonome Batocera 44.
   Systèmes personnalisés, raccourci Windows et visuels Ports intégrés.
"""
import base64, datetime, hashlib, io, os, re, runpy, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET

HELPER_B64 = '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'
HELPER_HASH = 'c230a3008491dea71ea57e9b9ee7741a24944d06e8d939b7b28c3829aac8ddb7'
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

