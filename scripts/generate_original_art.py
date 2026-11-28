#!/usr/bin/env python3
"""Generate original lunar art; this runs only on a development computer."""
from pathlib import Path
from io import BytesIO
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
for folder in ('face','menu','icons','atex','preview'):
    (ROOT/folder).mkdir(exist_ok=True)

def save(im, path):
    im.save(ROOT/path, optimize=True)

S=1024
rng=np.random.default_rng(19690720)
y,x=np.mgrid[0:S,0:S].astype(np.float32)
x=(x-(S-1)/2)/441; y=(y-(S-1)/2)/441
r=np.hypot(x,y); z=np.sqrt(np.maximum(0,1-r*r))

def noise(n):
    a=rng.random((n,n),dtype=np.float32)
    return np.array(Image.fromarray(a).resize((S,S),Image.Resampling.BICUBIC),dtype=np.float32)-0.5

# Multiscale terrain, asymmetrical lunar maria and hundreds of lit impact craters.
n1,n2,n3,n4,n5=[noise(n) for n in (8,24,68,180,510)]
terrain=0.69+0.24*n1+0.26*n2+0.20*n3+0.15*n4+0.10*n5
maria=[(-.36,-.27,.39,.30,.23),(-.55,-.02,.31,.32,.20),(-.13,-.58,.31,.16,.19),(.27,-.36,.23,.19,.20),(.42,-.10,.24,.31,.16),(-.29,.32,.19,.16,.13),(.14,.12,.19,.18,.13)]
for cx,cy,rx,ry,depth in maria:
    q=((x-cx)/rx)**2+((y-cy)/ry)**2
    terrain-=depth*np.exp(-q*1.6)*(1+.36*n2+.35*n3)
    terrain-=depth*.26*np.exp(-q*.7)
# Uneven overlapping crater rims with directional shadows.
for i in range(390):
    cx,cy=rng.uniform(-.94,.94,2)
    if cx*cx+cy*cy>.91: continue
    radius=float(np.clip(rng.lognormal(-3.6,.74),.009,.155))
    if i<12: radius=float(rng.uniform(.045,.115))
    dx=x-cx;dy=y-cy
    # Short bounding boxes keep generation efficient.
    ix0=max(0,int((cx-radius*1.55)*441+512));ix1=min(S,int((cx+radius*1.55)*441+513))
    iy0=max(0,int((cy-radius*1.55)*441+512));iy1=min(S,int((cy+radius*1.55)*441+513))
    if ix1<=ix0 or iy1<=iy0:continue
    sl=np.s_[iy0:iy1,ix0:ix1];dx=dx[sl];dy=dy[sl]
    d=np.sqrt((dx/(radius*(.85+.15*math.sqrt(max(.03,1-cx*cx)))))**2+(dy/radius)**2)
    light=(-dx-.7*dy)/(np.hypot(dx,dy)+.0001)
    strength=float(rng.uniform(.055,.13))
    rim=np.exp(-((d-.93)/.10)**2);floor=np.exp(-((d-.37)/.47)**4)
    terrain[sl]+=strength*(rim*(.60+.93*light)-floor*.39+np.exp(-((d-1.14)/.19)**2)*.12)
# Fresh radial ejecta around two prominent bright craters, including a Tycho-like southern feature.
for cx,cy,rad in ((.05,.58,.065),(-.39,.04,.055)):
    dx=x-cx;dy=y-cy;d=np.hypot(dx,dy);a=np.arctan2(dy,dx)
    rays=(.5+.5*np.cos(a*17+np.sin(a*7)*1.3))**14
    terrain+=.08*rays*np.exp(-d/.34)*np.clip((d-rad)/.07,0,1)+.14*np.exp(-(d/rad)**2)
illum=(.86+.14*z+.095*(-x-.45*y))*(.82+.18*np.minimum(1,z*2.7))
terrain=np.clip(terrain*illum,0,1)
terrain=np.clip((terrain-.27)*1.31+.30,0,1)
# Slightly cool monochromatic regolith rather than a bright white blank disc.
alpha=np.clip((1.003-r)*441,0,1)
base=np.stack([terrain*.98,terrain*1.00,np.minimum(1,terrain*1.045)],axis=-1)*255
mask=Image.fromarray(np.uint8(alpha*255))

def moon(rgb):
    a=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert('RGBA');a.putalpha(mask);return a
idle=moon(base)
edge=np.exp(-((r-.965)/.039)**2)*alpha
listen=moon(base*.94+np.stack([edge*6,edge*55,edge*91],-1)+np.array([4,17,28]))
# Native eye mesh performs the blink deformation; do not pre-squash the texture.
closed=moon(base*.46+np.array([7,10,17]))
for name,im in (('eye',idle),('eyeListening',listen),('eyeClosed',closed)):save(im,f'face/{name}.png')

# Dark sparse starfield; preserve high contrast and avoid competing with face movements.
bg=Image.new('RGB',(1280,720),'#040711');bd=ImageDraw.Draw(bg)
for i in range(156):
    px=int(rng.integers(3,1277));py=int(rng.integers(3,717));v=int(rng.integers(13,42));
    bd.point((px,py),fill=(v,v+4,v+12))
    if i%32==0:bd.point((px+1,py),fill=(v//2,v//2+2,v//2+5))
save(bg,'face/background.png')

# Native special-eye textures use precisely the six proven filename targets from HAL.
A=720;center=360
m=idle.resize((A,A),Image.Resampling.LANCZOS)
def expression(name,shape):
    msk=Image.new('L',(A,A));d=ImageDraw.Draw(msk)
    if shape=='smile': d.line([(i,int(294+148*(1-((i-360)/270)**2))) for i in range(98,623,2)],fill=255,width=139,joint='curve')
    elif shape=='squint':d.ellipse((68,248,652,468),fill=255)
    elif shape=='arched':d.line([(i,int(432-145*(1-((i-360)/280)**2))) for i in range(92,629,2)],fill=255,width=122,joint='curve')
    elif shape=='slit':d.ellipse((78,324,642,412),fill=255)
    else:d.ellipse((48,48,672,672),fill=255)
    out=m.copy();out.putalpha(ImageChops.multiply(m.getchannel('A'),msk.filter(ImageFilter.GaussianBlur(3))))
    save(out,f'atex/{name}.png')
for number,shape in [('03','smile'),('04','squint'),('05','arched'),('06','slit'),('08','intense')]:expression('eye_shape_'+number,shape)
overlay=Image.new('RGBA',(A,A));od=ImageDraw.Draw(overlay)
od.arc((76,92,644,638),194,347,fill=(99,185,255,158),width=35)
overlay=overlay.filter(ImageFilter.GaussianBlur(17));od=ImageDraw.Draw(overlay)
od.arc((104,116,616,616),202,339,fill=(160,220,255,145),width=5)
save(overlay,'atex/happy-glow-01.png')

# Common icon visual language: ice blue, white, lavender and muted gold, rounded lines.
# These source shapes are original. They are rendered to PNG off-device.
C='#86DCFF'; P='#B7A3FF'; W='#F3F6FF'; G='#F8D492'; D='#1B3255'
def path(d,c=C,w=8,fill='none'):return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round"/>'
def circle(cx,cy,r,c=C,w=8,fill='none'):return f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{c}" stroke-width="{w}" fill="{fill}"/>'
def ellipse(cx,cy,rx,ry,c=C,w=8,fill='none',extra=''):return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke="{c}" stroke-width="{w}" fill="{fill}" {extra}/>'
def rect(x,y,w,h,r=9,c=C,sw=8,fill='none'):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{c}" stroke-width="{sw}" fill="{fill}"/>'
def star(x,y,s,c=G):return path(f'M{x} {y-s} Q{x+2} {y-2} {x+s} {y} Q{x+2} {y+2} {x} {y+s} Q{x-2} {y+2} {x-s} {y} Q{x-2} {y-2} {x} {y-s}',c,2,c)
def orbit():return circle(128,128,52,P,7,D)+ellipse(128,128,100,32,C,8,'none','transform="rotate(-25 128 128)"')+star(205,48,9)
def rocket():return path('M128 32 Q170 56 166 119 L145 164 H111 L90 119 Q86 56 128 32Z',W,8,D)+circle(128,91,18,C,8)+path('M92 112 L64 148 L107 145 M164 112 L192 148 L149 145',P,8)+path('M113 176 L128 211 L143 176 M128 178 V193',G,8)
def satellite():return rect(99,97,58,58,10,W,7,D)+rect(31,97,47,58,5,C,6,D)+rect(178,97,47,58,5,C,6,D)+path('M78 126 H99 M157 126 H178 M54 99 V154 M201 99 V154 M31 126 H78 M178 126 H225 M128 97 V60 M108 60 Q128 34 148 60',C,6)+star(198,47,8)
def helmet():return circle(128,113,64,W,8,D)+path('M70 106 Q128 78 186 106 L175 141 Q128 164 81 141Z',C,7,'#29537B')+path('M92 177 L68 210 H188 L164 177',P,8)+path('M94 114 Q115 102 140 105',W,5)+circle(128,113,2,W,0,W)
def constellation(points):
    return path('M'+' L'.join(f'{x} {y}' for x,y in points),P,6)+''.join(circle(x,y,8,C,3,W) for x,y in points)
def dish():return path('M54 70 Q47 168 151 174 L183 94 Z',C,8,D)+path('M108 143 L163 87 M124 174 L93 216 H176 M163 87 L176 74',W,8)+path('M175 42 Q211 48 216 86 M175 62 Q193 64 195 83',P,7)+star(62,40,8)
def clock():return circle(128,128,83,P,7,D)+circle(128,128,67,C,4)+path('M128 72 V128 L164 149',W,9)+''.join(circle(x,y,4,G,0,G) for x,y in [(128,51),(205,128),(128,205),(51,128)])
def document():return rect(67,46,119,164,13,W,8,D)+path('M90 83 H161 M90 115 H161 M90 147 H141 M90 177 H153',C,7)+star(192,55,14,P)
def camera():return rect(47,83,162,111,18,W,8,D)+path('M88 83 L102 61 H153 L168 83',W,8)+circle(128,139,34,C,8)+circle(128,139,14,P,5)+star(205,55,10)
def planet_weather():return circle(108,116,48,C,7,D)+path('M65 116 H151 M108 68 Q76 116 108 164 Q140 116 108 68',C,5)+path('M87 173 Q93 145 122 153 Q145 124 170 150 Q202 151 205 177 Q205 199 178 199 H103 Q84 199 87 173Z',W,7,D)+star(180,59,14,G)
def camera_gallery():return rect(53,53,150,150,12,P,8,D)+circle(160,92,14,G,5,G)+path('M60 182 L111 124 L141 156 L170 128 L196 160 V194 H60Z',C,7,'#244966')+star(89,86,9,W)
icons={
'introduction':helmet(), 'things-to-do':document()+star(54,58,10), 'fun-stuff':orbit(), 'clock':clock(),
'personal-report':rect(60,55,136,151,12,W,7,D)+path('M83 179 V148 M112 179 V113 M141 179 V133 M170 179 V88',C,9)+path('M82 103 L113 78 L142 95 L172 64',P,5)+star(193,43,8),
'radio':dish(), 'pizza':path('M50 82 Q128 28 206 82 L128 214 Z',G,8,D)+path('M54 84 Q128 48 202 84',G,12)+circle(106,111,12,P,5)+circle(151,106,11,C,5)+circle(126,158,11,G,5)+star(199,48,9),
'gallery':camera_gallery(), 'photobooth':camera(),
'exercise':circle(128,68,20,W,7,D)+path('M128 91 V138 M128 106 L77 132 L55 110 M128 106 L179 132 L201 110 M128 138 L88 183 L66 183 M128 138 L169 183 H190',C,9)+ellipse(128,195,84,15,P,5)+star(198,48,10),
 'tips':path('M128 39 Q75 39 75 94 Q75 121 100 140 V169 H156 V140 Q181 121 181 94 Q181 39 128 39Z',W,8,D)+path('M103 184 H153 M114 199 H142 M128 68 V113 M105 91 H151',G,8)+star(201,58,10,P),
 'settings':path('M110 39 H146 L153 60 L174 69 L195 59 L217 81 L207 103 L216 124 L237 131 V155 L216 162 L207 183 L217 205 L195 227 L174 217 L153 226 L146 247 H110 L103 226 L82 217 L61 227 L39 205 L49 183 L40 162 L19 155 V131 L40 124 L49 103 L39 81 L61 59 L82 69 L103 60 Z',C,6,D)+circle(128,143,43,W,8)+circle(128,143,12,P,5),
 'circuit-saver':rect(61,68,134,127,20,C,8,D)+path('M82 68 V44 M111 68 V44 M145 68 V44 M174 68 V44 M82 195 V219 M111 195 V219 M145 195 V219 M174 195 V219 M61 97 H36 M61 131 H36 M61 164 H36 M195 97 H220 M195 131 H220 M195 164 H220',P,6)+path('M131 83 L105 130 H133 L117 175 L157 119 H129Z',G,6,G),
 'word-of-the-day':path('M42 72 Q85 52 128 82 Q171 52 214 72 V190 Q171 172 128 202 Q85 172 42 190Z',W,8,D)+path('M128 82 V202 M62 107 L106 115 M62 134 L106 142 M150 115 L194 107 M150 142 L194 134',C,6)+star(180,49,13,G),
 'joke':circle(128,126,79,C,8,D)+circle(99,108,8,W,0,W)+circle(157,108,8,W,0,W)+path('M90 142 Q128 193 166 142',P,9)+star(200,50,11,G),
 'dance':circle(128,128,58,P,7,D)+path('M74 104 H182 M72 139 H184 M101 76 Q85 128 101 180 M155 76 Q171 128 155 180 M128 70 V186',C,5)+path('M128 34 V68',W,6)+star(45,87,16,G)+star(204,169,15,W),
 'surprise':rocket()+star(58,53,10,P)+star(202,109,13),
 'full-report':document()+circle(160,158,23,P,5,D)+path('M149 158 L158 167 L175 148',G,6),
 'weather':planet_weather(),
 'calendar':rect(56,65,144,142,12,W,8,D)+path('M56 100 H200 M90 49 V82 M166 49 V82',C,8)+circle(126,152,30,P,6)+path('M126 122 Q102 152 126 182 Q147 152 126 122Z',G,3,G),
 'commute':rocket()+path('M45 182 Q24 212 61 221 M183 210 Q226 197 212 173',P,6),
 'news':satellite(),
 'bad-apple':path('M129 88 Q87 56 63 94 Q32 134 73 194 Q100 221 128 201 Q156 221 184 194 Q216 145 196 105 Q177 66 129 88Z',P,8,D)+path('M129 88 Q128 54 151 37 M129 67 Q105 35 79 48 Q83 78 129 67Z',C,6)+star(179,57,12),
 'back':path('M125 61 L56 128 L125 195 M62 128 H202',C,12)+star(190,73,12,P),
}
for name,art in icons.items():
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><g transform="translate(12 12) scale(.90625)">{art}</g></svg>'
    rendered=cairosvg.svg2png(bytestring=svg.encode(),output_width=384,output_height=384)
    with Image.open(BytesIO(rendered)) as im:save(im.convert('RGBA'),f'icons/{name}.png')

# Original circular spacecraft-console tile. Text remains native and separate.
b=Image.new('RGBA',(512,512));d=ImageDraw.Draw(b)
d.rounded_rectangle((11,11,501,501),radius=104,fill='#101C33',outline='#29476B',width=4)
d.rounded_rectangle((19,19,493,493),radius=97,outline='#3D6382',width=2)
d.arc((28,28,484,484),208,329,fill='#80CFF3',width=5)
d.line((204,477,308,477),fill='#7A73B8',width=3)
for x0,y0 in [(42,111),(469,111),(42,400),(469,400)]:d.ellipse((x0-3,y0-3,x0+3,y0+3),fill='#6C9AB9')
save(b,'menu/button.png')

# Store banner + representative face and menu mockups (not device screenshots).
def font(size):return ImageFont.load_default(size=size)
def label(d,xy,txt,size,color):d.text(xy,txt,font=font(size),fill=color)
def paste(dst,src,pos,size):
    im=src.resize(size,Image.Resampling.LANCZOS);dst.paste(im,pos,im)
face=bg.copy();paste(face,idle,(360,80),(560,560));save(face,'preview/face.png')
banner=bg.copy();paste(banner,idle,(35,30),(650,650));d=ImageDraw.Draw(banner)
label(d,(680,165),'LUNAR',91,'#EFF5FF');label(d,(686,269),'ODYSSEY',62,'#8DDBFF');d.line((688,354,1175,354),fill='#426789',width=2);label(d,(690,388),'FULL MOON  /  SPACE CONSOLE',25,'#B7C9E4');label(d,(690,452),'A JIBO THEME BY MATT87C',23,'#869DBA');save(banner,'banner.png')
menu=Image.new('RGB',(1280,720),'#040711');draw=ImageDraw.Draw(menu)
for i,(name,text) in enumerate([('introduction','Introductions'),('clock','Clock'),('radio','Radio'),('settings','Settings')]):
    tx=55+i*300;ty=225;paste(menu,b,(tx,ty),(270,270));ic=Image.open(ROOT/f'icons/{name}.png');paste(menu,ic,(tx+47,ty+20),(176,176));draw.text((tx+135,ty+221),text,anchor='mm',font=font(32),fill='white')
save(menu,'preview/menu.png')
contact=Image.new('RGB',(1200,6*200),'#040711');cd=ImageDraw.Draw(contact)
for i,name in enumerate(icons):
    px=(i%4)*300;py=(i//4)*200;paste(contact,Image.open(ROOT/f'icons/{name}.png'),(px+80,py+8),(140,140));cd.text((px+150,py+169),name,anchor='mm',font=font(21),fill='#D4E7FB')
save(contact,'preview/icons.png')
print(f'Generated 3 face states, 6 expression overrides, {len(icons)} icons, menu art and previews.')
