#!/usr/bin/env python3
"""Replace only the lunar textures, preserving Jibo geometry and native menu assets."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NASA_PAGE = 'https://science.nasa.gov/resource/lunar-near-side/'

def save(im, rel):
    im.info.clear()
    im.save(ROOT / rel, optimize=True)

def load_disk(path, target_size, gamma):
    with Image.open(path) as raw:
        im = ImageOps.exif_transpose(raw).convert('RGB')
    if min(im.size) < 800:
        raise ValueError('Use a high-resolution, full lunar disk image at least 800 px across.')
    gray = np.asarray(im.convert('L'))
    # Dark, empty space around the disk is required. Ignore sparse noise or stars.
    fg = gray > 30
    ys = np.flatnonzero(fg.sum(axis=1) > im.width * 0.045)
    xs = np.flatnonzero(fg.sum(axis=0) > im.height * 0.045)
    if not len(xs) or not len(ys):
        raise ValueError('No bright lunar disk detected.')
    x0,x1,y0,y1 = int(xs[0]), int(xs[-1])+1,int(ys[0]),int(ys[-1])+1
    if not 0.92 < (x1-x0)/(y1-y0) < 1.08:
        raise ValueError('Expected a nearly circular full lunar disk on dark space.')
    # Extend to the faint limb, while preserving the source orientation.
    span=max(x1-x0,y1-y0)
    cx,cy=(x0+x1)/2,(y0+y1)/2
    pad=max(1,round(span*0.004))
    half=span/2+pad
    crop=im.crop((round(cx-half),round(cy-half),round(cx+half),round(cy+half)))
    crop=crop.resize(target_size,Image.Resampling.LANCZOS)
    if gamma != 1:
        # A monotone tone curve lifts dark maria without relocating any surface features.
        lut=[round(255*(i/255)**gamma) for i in range(256)]
        crop=crop.point(lut*3)
    return crop.filter(ImageFilter.UnsharpMask(radius=0.7,percent=35,threshold=3))

def update(path, source, gamma):
    old=Image.open(ROOT/'face/eye.png').convert('RGBA')
    mask=old.getchannel('A'); box=mask.getbbox()
    if old.size != (1024,1024) or box is None:
        raise ValueError('Unexpected original eye geometry.')
    # Fit to the original eye alpha, not the full rectangular canvas.
    crop=load_disk(path,(box[2]-box[0],box[3]-box[1]),gamma)
    rgb=Image.new('RGB',old.size);rgb.paste(crop,(box[0],box[1]))
    idle=rgb.convert('RGBA');idle.putalpha(mask)
    # Existing eye state geometry is retained. Only their pixel art changes.
    arr=np.asarray(rgb,dtype=np.float32)
    yy,xx=np.mgrid[0:1024,0:1024].astype(np.float32)
    r=np.hypot((xx-511.5)/441,(yy-511.5)/441)
    edge=np.exp(-((r-.965)/.039)**2)*np.asarray(mask,dtype=np.float32)/255
    def state(a):
        out=Image.fromarray(np.uint8(np.clip(a,0,255))).convert('RGBA');out.putalpha(mask);return out
    listen=state(arr*.94+np.stack([edge*6,edge*55,edge*91],-1)+np.array([4,17,28]))
    closed=state(arr*.46+np.array([7,10,17]))
    for name,im in [('eye',idle),('eyeListening',listen),('eyeClosed',closed)]:
        save(im,f'face/{name}.png')
    # Preserve every native expression's original alpha, replacing only lunar pixels.
    lunar=idle.resize((720,720),Image.Resampling.LANCZOS)
    for name in ['03','04','05','06','08']:
        rel=f'atex/eye_shape_{name}.png';alpha=Image.open(ROOT/rel).getchannel('A')
        out=lunar.copy();out.putalpha(alpha);save(out,rel)
    bg=Image.open(ROOT/'face/background.png').convert('RGB')
    def paste(dst, pos, size):
        im=idle.resize(size,Image.Resampling.LANCZOS);dst.paste(im,pos,im)
    preview=bg.copy();paste(preview,(360,80),(560,560));save(preview,'preview/face.png')
    banner=bg.copy();paste(banner,(35,30),(650,650));d=ImageDraw.Draw(banner)
    def label(xy,txt,size,color):d.text(xy,txt,font=ImageFont.load_default(size=size),fill=color)
    label((680,165),'LUNAR',91,'#EFF5FF');label((686,269),'ODYSSEY',62,'#8DDBFF')
    d.line((688,354,1175,354),fill='#426789',width=2)
    label((690,388),'FULL MOON  /  SPACE CONSOLE',25,'#B7C9E4')
    label((690,452),'A JIBO THEME BY MATT87C',23,'#869DBA');save(banner,'banner.png')
    manifest=json.loads((ROOT/'manifest.json').read_text())
    # Artwork regeneration does not change the selected release version.
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if source=='nasa-lro':
        # Caller must supply the original NASA image, not an AI illustration.
        credit=f'NASA/Goddard Space Flight Center/Arizona State University. Source: {NASA_PAGE}. The user supplied the source file; exposure, crop and sharpening are adjusted for the eye display.'
        status='NASA-source candidate (requires physical Jibo acceptance).'
    else:
        credit='AI-generated bright full-Moon illustration, not NASA photography. Its lunar geography is not scientifically verified.'
        status='User-approved bright Moon artwork; physical Jibo acceptance pending.'
    readme=ROOT/'README.md';text=readme.read_text()
    begin='<!-- MOON_SOURCE_START -->';end='<!-- MOON_SOURCE_END -->'
    before,rest=text.split(begin,1);_,after=rest.split(end,1)
    text=before+begin+'\n**Moon source:** '+credit+'\n\n**Release status:** v'+manifest['version']+' '+status+'\n'+end+after
    readme.write_text(text)
    print(f"Updated lunar textures, previews and attribution for v{manifest['version']} ({source}).")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,required=True)
    p.add_argument('--source',choices=['preview','nasa-lro'],required=True,help='Use nasa-lro only with the genuine NASA Lunar Near Side source image.')
    p.add_argument('--gamma',type=float,default=None,help='1 = original exposure; lower values brighten dark regions.')
    a=p.parse_args();g=a.gamma if a.gamma is not None else (0.70 if a.source=='nasa-lro' else 1.0)
    if not 0.4<=g<=1.3:p.error('gamma must be between 0.4 and 1.3')
    update(a.image,a.source,g)
