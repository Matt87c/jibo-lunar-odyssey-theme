#!/usr/bin/env python3
"""Build the exact visual-only install payload. Never package source scripts."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'/'jibo-lunar-odyssey-theme.zip'
ICONS='introduction things-to-do fun-stuff clock personal-report radio pizza gallery photobooth exercise tips settings circuit-saver word-of-the-day joke dance surprise full-report weather calendar commute news bad-apple back'.split()
ANIM='happy-glow-01 eye_shape_03 eye_shape_04 eye_shape_05 eye_shape_06 eye_shape_08'.split()
FILES=tuple(sorted(['manifest.json','README.md','banner.png','face/face.json','face/eye.png','face/eyeListening.png','face/eyeClosed.png','face/background.png','menu/menu.json','menu/button.png']+[f'icons/{n}.png' for n in ICONS]+[f'atex/{n}.png' for n in ANIM]))

def payload():
    return {f:(ROOT/f).read_bytes() for f in FILES}

def build(path=OUT):
    path.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(path,'w',allowZip64=False) as z:
        for name,content in payload().items():
            info=ZipInfo(name,date_time=(2026,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=ZIP_DEFLATED
            z.writestr(info,content,compress_type=ZIP_DEFLATED,compresslevel=9)
    return path

if __name__=='__main__':
    p=build();sha=hashlib.sha256(p.read_bytes()).hexdigest()
    (p.parent/'SHA256SUMS.txt').write_text(f'{sha}  {p.name}\n',encoding='ascii')
    print(f'{p.name}: {p.stat().st_size:,} bytes, {len(FILES)} entries\nSHA256 {sha}')
