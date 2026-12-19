#!/usr/bin/env python3
"""V5.5.1 STABLE : V5.5 officielle + installation autonome des visuels Ports."""
import hashlib, os, pathlib, shutil, subprocess, sys, tempfile, zipfile, xml.etree.ElementTree as ET
P=pathlib.Path
ROOT=P('/userdata')
BASE=ROOT/'system/blondin-v4'
HELPER=BASE/'helpers/ports-gamelist-v53.py'
CACHE=BASE/'visuels_ports_batocera_principaux.zip'
URL='https://raw.githubusercontent.com/blondin-svg/blondin.rep/main/'
KIT='GestionnaireBatocera/v5.5/install-gestionnaire-v5.5-COMPLET.py'
PREFIX='visuels_ports_batocera_covers_definitifs/gestionnaire-batocera/'
SIZES={'cover.png':2757541,'fanart.png':2360500,'logo.png':2304934}
MARK='# BLONDIN VISUELS PORTS V551 TEST'
OLD="    if games and all(g.findtext('desc')==DESC for g in games): return old,None"
NEW="""    # BLONDIN VISUELS PORTS V551 TEST
    artwork={'image':'cover.png','marquee':'logo.png','fanart':'fanart.png'}
    metadata={'developer':'Blondin / ChatGPT','publisher':'Blondin Edition','releasedate':'20261123T000000','genre':'Utilitaire / Gestion système','players':'1','lang':'fr','region':'fr'}
    def expected(g):
        values=dict(metadata)
        if (g.findtext('name') or '').strip() in ('','Gestionnaire Batocera',NAME):
            values['name']=NAME
        return values
    def needs(g,tag,filename):
        value=(g.findtext(tag) or '').strip()
        if value:
            candidate=Path(value)
            if not candidate.is_absolute():candidate=path.parent/candidate
            if candidate.is_file():return False
        return (path.parent/'images/gestionnaire-batocera'/filename).is_file()
    if games and all(g.findtext('desc')==DESC and all(g.findtext(t)==v for t,v in expected(g).items()) and not any(needs(g,t,f) for t,f in artwork.items()) for g in games): return old,None"""
# Existing correct paths must not trigger an endless rewrite.
NEW=NEW.replace("if candidate.is_file():return False","if candidate.is_file():return False")
ANCHOR="        n.text=DESC"
INSERT="""        n.text=DESC
        for tag,value in expected(g).items():
            node=g.find(tag)
            if node is None:node=ET.SubElement(g,tag)
            node.text=value
        for tag,filename in artwork.items():
            if needs(g,tag,filename):
                node=g.find(tag)
                if node is None:node=ET.SubElement(g,tag)
                node.text='./images/gestionnaire-batocera/'+filename"""
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def download(url,dest):
    subprocess.run(['curl','-fLsS','--retry','3','--connect-timeout','20','--max-time','240','-o',str(dest),url],check=True)
def read_images(file):
    with zipfile.ZipFile(file) as z:
        result={}
        for name,size in SIZES.items():
            info=z.getinfo(PREFIX+name)
            require(info.file_size==size,'Taille visuel inattendue : '+name)
            data=z.read(info)
            require(data.startswith(b'\x89PNG\r\n\x1a\n'),'PNG invalide : '+name)
            result[name]=data
        return result
def atomic(path,data,mode=0o644):
    require(not path.is_symlink() and all(not x.is_symlink() for x in path.parents),'Lien symbolique refusé : '+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.'+path.name)
    try:
        with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.chmod(tmp,mode);os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def patch(src):
    if MARK in src:
        require('Blondin / ChatGPT' in src,'Ancien helper TEST inattendu')
        return src
    require(src.count(OLD)==1 and src.count(ANCHOR)==1,'Helper V5.5 inattendu')
    out=src.replace(OLD,NEW,1).replace(ANCHOR,INSERT,1)
    import re
    desc=("Gestionnaire multifonction spécialement conçu pour Batocera 44. "
          "Centralise l'installation, la configuration, la maintenance et la mise à jour du système. "
          "Gestion des services et correctifs, installation de logiciels, organisation des systèmes arcade, "
          "sauvegarde et restauration des paramètres, Syncthing, sauvegarde cloud 1fichier, "
          "gestion des batteries des périphériques et diagnostics système. "
          "Compatible Mini-PC et Steam Deck. Interface en français, utilisable au clavier et à la manette.")
    out,n=re.subn(r'^DESC=.*$',lambda m:'DESC='+repr(desc),out,count=1,flags=re.M)
    require(n==1,'Description introuvable')
    compile(out,'ports-gamelist-v53.py','exec')
    return out
def test_helper(src):
    ns={'__name__':'blondin_test'}
    exec(compile(src,'helper-test','exec'),ns)
    ns['self_test']()
    with tempfile.TemporaryDirectory() as d:
        root=P(d);ports=root/'roms/ports';ports.mkdir(parents=True)
        (ports/'Gestionnaire Batocera.sh').touch()
        images=ports/'images/gestionnaire-batocera';images.mkdir(parents=True)
        for name in SIZES:(images/name).touch()
        xml=ports/'gamelist.xml'
        xml.write_text('<gameList><game><path>./Gestionnaire Batocera.sh</path><playcount>7</playcount></game><game><path>./other.sh</path></game></gameList>')
        old,data=ns['render'](root);tree=ET.fromstring(data);g=tree.find('game')
        for tag,name in {'image':'cover.png','marquee':'logo.png','fanart':'fanart.png'}.items():
            require(g.findtext(tag)=='./images/gestionnaire-batocera/'+name,'Balise absente : '+tag)
        for tag,value in {'developer':'Blondin / ChatGPT','publisher':'Blondin Edition','releasedate':'20261123T000000','genre':'Utilitaire / Gestion système','players':'1','lang':'fr','region':'fr','name':'Gestionnaire Batocera ★ BLONDIN EDITION ★'}.items():
            require(g.findtext(tag)==value,'Métadonnée incorrecte : '+tag)
        require(g.findtext('playcount')=='7' and len(tree.findall('game'))==2,'Métadonnées perdues')
        xml.write_bytes(data);require(ns['render'](root)[1] is None,'Non idempotent')
        xml.unlink();require(ET.fromstring(ns['render'](root)[1]).find('game').findtext('fanart') is not None,'Première installation')
    print('[OK] Tests helper : installation vierge, métadonnées, idempotence et protection ES.')
def main():
    require(os.geteuid()==0 and 'batocera' in P('/etc/os-release').read_text().lower(),'SSH root Batocera requis')
    import re
    require(re.search(r'(^|[^0-9])44([^0-9]|$)',P('/etc/os-release').read_text()),'Batocera 44 requis')
    require(sys.argv[1:] in ([],['--check']),'Usage : installateur [--check]')
    with tempfile.TemporaryDirectory(prefix='blondin-v551-') as d:
        tmp=P(d);kit=tmp/'v55.py';archive=tmp/'visuels.zip'
        download(URL+KIT,kit)
        data=kit.read_bytes()
        require(len(data)==1340955 and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='ff5eeff1669da56c87767cd2c423910c45f7b739','Intégrité V5.5 incorrecte')
        compile(data,str(kit),'exec')
        # Validate archive before making persistent changes.
        try:
            download(URL+'visuels_ports_batocera_principaux.zip',archive)
            images=read_images(archive)
        except (OSError,RuntimeError,zipfile.BadZipFile,KeyError,subprocess.CalledProcessError) as e:
            print('[INFO] GitHub visuels indisponible : cache local.',e)
            images=read_images(CACHE);shutil.copyfile(CACHE,archive)
        subprocess.run([sys.executable,str(kit),'--check'],check=True)
        # Extract the original helper source without executing the installer.
        import ast
        module=ast.parse(data)
        raw=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='V53_PORTS_HELPER' for t in n.targets))
        test_helper(patch(raw.lstrip().replace('__DESC__',repr('Description test'),1)))
        if sys.argv[1:]==['--check']:return
        subprocess.run([sys.executable,str(kit)],check=True)
        src=HELPER.read_text(encoding='utf-8');patched=patch(src)
        test_helper(patched)
        atomic(CACHE,archive.read_bytes())
        for name,content in images.items():
            target=ROOT/'roms/ports/images/gestionnaire-batocera'/name
            if not target.exists():atomic(target,content)
            else:require(target.is_file() and not target.is_symlink(),'Visuel existant non ordinaire')
        atomic(HELPER,patched.encode(),0o755)
        subprocess.run([sys.executable,str(HELPER),'schedule'],check=True)
        print('[OK] V5.5.1 STABLE : visuels installés. Redémarrage normal si ES actif.')
if __name__=='__main__':
    try:main()
    except Exception as e:print('[ERREUR]',e,file=sys.stderr);sys.exit(1)
