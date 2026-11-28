#!/usr/bin/env python3
"""Validate exact payload, native geometry, PNG safety, budget and ZIP determinism."""
import hashlib, json, stat, tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image, ImageChops
from build_release import ROOT,OUT,FILES,ICONS,ANIM,build,payload

def check(condition,message):
    if not condition: raise ValueError(message)

def validate(path):
    check(path.is_file(),'missing release archive')
    check(path.stat().st_size<=32*1024**2,'ZIP exceeds 32 MiB')
    expected=payload()
    with ZipFile(path) as z:
        items=z.infolist(); names=[i.filename for i in items]
        check(len(names)==len(set(n.casefold() for n in names))==len(FILES),'duplicate or missing entries')
        check(set(names)==set(FILES),'unexpected archive contents')
        check(z.testzip() is None,'invalid ZIP CRC')
        check(sum(i.file_size for i in items)<=64*1024**2,'expanded archive exceeds 64 MiB')
        for i in items:
            check(i.filename in FILES and not i.is_dir() and stat.S_ISREG(i.external_attr>>16),'unsafe ZIP path or file type')
            check(not (i.flag_bits&1) and i.compress_type==ZIP_DEFLATED,'unsupported ZIP compression')
        data={n:z.read(n) for n in names}
    check(data==expected,'release does not match checked-in assets')
    m=json.loads(data['manifest.json']); f=json.loads(data['face/face.json']); menu=json.loads(data['menu/menu.json'])
    check(m.get('version') in ('1.1.0','1.1.1','1.1.2','1.1.3') and m=={'name':'Lunar Odyssey','version':m['version'],'supported':'3.1.8','type':'theme'},'invalid manifest')
    check(f=={'backgroundColor':'#040711','eyeSize':125},'unexpected face config')
    check(menu=={'menuType':'native','buttonColors':False,'buttonSize':37.5,'iconSize':65,'iconPlacement':'x0 y10','textSize':12,'textPlacement':'x0 y-32','backgroundColor':'#040711'},'unexpected menu config')
    images={}; decoded=0
    for name,raw in data.items():
        if not name.endswith('.png'):continue
        with Image.open(BytesIO(raw)) as im:
            check(im.format=='PNG',f'{name}: incorrect file format');im.verify()
        with Image.open(BytesIO(raw)) as im:
            im.load();check(not im.info,f'{name}: metadata not allowed')
            check(im.mode in ('RGB','RGBA'),f'{name}: unsupported color mode')
            check(0<im.width<=4096 and 0<im.height<=4096 and im.width*im.height*4<=64*1024**2,f'{name}: image too large')
            if not name.startswith('atex/'):decoded+=im.width*im.height*4
            if name.startswith('icons/'):dim=(384,384)
            elif name.startswith('atex/'):dim=(720,720)
            elif name in ('banner.png','face/background.png'):dim=(1280,720)
            elif name=='menu/button.png':dim=(512,512)
            else:dim=(1024,1024)
            check(im.size==dim,f'{name}: unexpected dimensions')
            if name not in ('banner.png','face/background.png'):
                check(im.mode=='RGBA',f'{name}: missing alpha')
                a=im.getchannel('A');check(a.getbbox() is not None and a.getpixel((0,0))==0,f'{name}: blank or opaque corner')
            images[name]=im.copy()
    check(decoded<=256*1024**2,'preloaded image memory exceeds budget')
    check(len(data['banner.png'])<=2*1024**2,'banner exceeds store limit')
    eye=images['face/eye.png']; listen=images['face/eyeListening.png']; closed=images['face/eyeClosed.png']
    for other in (listen,closed):
        check(eye.getchannel('A').tobytes()==other.getchannel('A').tobytes(),'state alpha geometry differs')
        check(ImageChops.difference(eye.convert('RGB'),other.convert('RGB')).getbbox() is not None,'eye states are visually identical')
    check(eye.getchannel('A').getpixel((512,512))==255,'moon center is not opaque')
    check(len({hashlib.sha256(data[f'icons/{n}.png']).hexdigest() for n in ICONS})==len(ICONS),'duplicate icon artwork')
    check('Developer: [matt87c]' in data['README.md'].decode('utf-8'),'attribution missing')
    with tempfile.TemporaryDirectory() as tmp:
        first=build(Path(tmp)/'first.zip')
        second=build(Path(tmp)/'second.zip')
        check(first.read_bytes()==second.read_bytes(),'non-reproducible build in current environment')
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    check((OUT.parent/'SHA256SUMS.txt').read_text().split()[0]==sha,'checksum file mismatch')
    print(f'PASS: {len(FILES)} entries, {len(ICONS)} unique icons, {len(ANIM)} expression assets, three eye states, exact config, safe deterministic ZIP, {decoded/1024**2:.1f} MiB preloaded RGBA budget.\nSHA256 {sha}')

if __name__=='__main__':validate(OUT)
