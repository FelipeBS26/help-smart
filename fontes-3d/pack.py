import OpenEXR,numpy as np,cv2,json,glob,os
from PIL import Image
O='../assets/'
def rd(p):
    c=OpenEXR.File(p).channels(); c=c.get('RGB') or c.get('RGBA'); return c.pixels[...,:3].astype(np.float32)
enc=lambda a:(np.clip(a,0,1)**(1/2.2)*255+np.random.rand(*a.shape)*.999).clip(0,255).astype(np.uint8)
def sv(a,p,size,q): Image.fromarray(a).resize(size,Image.LANCZOS).save(p,quality=q,method=6)
hero={}
for k,size in(('d',(2400,1500)),('m',(1200,2130))):
    if not os.path.exists(f'h_{k}_glow.exr'): continue
    P={n:rd(f'h_{k}_{n}.exr') for n in('l0','l1','l2','l3','glow')}; P={n:cv2.resize(a,size,interpolation=cv2.INTER_CUBIC) for n,a in P.items()}
    pad=lambda a:cv2.resize(cv2.copyMakeBorder(a,60,46,32,32,cv2.BORDER_REPLICATE),size,interpolation=cv2.INTER_CUBIC)
    if k=='m': P={n:pad(a) for n,a in P.items()}
    for n,a in P.items(): sv(enc(a),O+f'img/hero-{k}-{n}.webp',size,82)
    d=cv2.imread(f'h_{k}_depth.png',0); d=cv2.resize(d,size); d=pad(d) if k=='m' else d; d=cv2.resize(d,(size[0]//2,size[1]//2)); d=cv2.dilate(d,np.ones((9,9))); d=cv2.GaussianBlur(d,(0,0),3); Image.fromarray(d).save(O+f'img/hero-{k}-depth.webp',quality=88)
    # poster = quadro 0 do shader: x=.35 → pos 1.05
    w=[0,.95,.05,0]; a=sum(P[f'l{i}']*w[i] for i in range(4))*.3+P['glow']; sv(enc(a),O+f'img/hero-{k}-poster.webp',size,84)
    g=P['glow']; m=(g[...,0]>.6)&(g[...,1]<.45)&(g[...,1]>.1)&(g[...,2]<.12); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))
    n,l,st,ce=cv2.connectedComponentsWithStats(m); j=1+np.argmax(st[1:,4]); x,y,ww,hh,_=st[j]; hero[k]=[round((x+ww*.36)/m.shape[1],4),round((y+hh*.66)/m.shape[0],4)]; print(k,hero[k],ww/m.shape[1])
    if k=='d':
        a=(P['l1']*.75+P['glow']); og=Image.fromarray(enc(a)).resize((1200,750),Image.LANCZOS).crop((0,40,1200,670)); og.save(O+'img/og.jpg',quality=86)
for n in('celular','tablet','notebook','macro'):
    im=Image.open(f's_{n}.png').convert('RGB'); s={'macro':(2200,1300)}.get(n,(1500,1500)); im.resize(s,Image.LANCZOS).save(O+f"img/{ {'macro':'placa'}.get(n,n)}.webp",quality=82,method=6)
for p in sorted(glob.glob('seq/*.png')):
    f=os.path.basename(p)[:3]; im=Image.open(p); im.resize((1440,1080),Image.LANCZOS).save(O+f'seq/{f}.webp',quality=74,alpha_quality=80,method=5); im.resize((800,600),Image.LANCZOS).save(O+f'seq-m/{f}.webp',quality=70,alpha_quality=75,method=5)
    if f=='045': im.resize((1440,1080)).save(O+'img/desmontado.webp',quality=80)
os.makedirs('../js',exist_ok=True)
open('../js/pecas.js','w').write('window.PECAS='+json.dumps({'hero':hero,'track':json.load(open('seq.json'))},separators=(',',':'))+';\n')
