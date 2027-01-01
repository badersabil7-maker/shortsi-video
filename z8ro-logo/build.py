"""Builds the Z8RO logo set: flat SVG/PNG + chrome PNG. Needs numpy, scipy, pillow, and node playwright."""
import subprocess, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D=os.path.dirname(os.path.abspath(__file__))
O_OUT="M170,0 C285,0 340,75 340,200 C340,325 285,400 170,400 C55,400 0,325 0,200 C0,75 55,0 170,0Z"
O_IN="M170,72 C226,72 248,120 248,200 C248,280 226,328 170,328 C114,328 92,280 92,200 C92,120 114,72 170,72Z"
# same outline as the O; its hole is split by an S-curve into the two holes of an 8
C8=("M92,190 C92,116 114,72 170,72 C222,72 244,108 247,148 C248,176 200,168 160,180 C128,190 93,212 92,190Z "
    "M248,210 C248,284 226,328 170,328 C118,328 96,292 93,252 C92,224 140,232 180,220 C212,210 247,188 248,210Z")
EIGHT=O_OUT+" "+C8
Z="M-170,0 H318 V72 L142,312 H326 V400 H0 V328 L176,88 H40 C-30,88 -80,32 -170,0Z"
R=("M0,400 V0 H200 C290,0 335,45 335,125 C335,190 305,228 258,242 C285,340 350,428 560,428 C670,428 760,420 860,388 "
   "C760,470 650,496 520,496 C300,496 190,410 150,256 H95 V400Z M95,85 H195 C226,85 240,100 240,127 C240,156 226,171 195,171 H95Z")
# emblem: top and bottom strokes sweep out into blades
BL="M170,0 C260,0 370,-10 450,-50 C412,2 372,44 298,62Z M170,400 C80,400 -30,410 -110,450 C-72,398 -32,356 42,338Z"
g=lambda x,d:f'<path transform="translate({x},0)" fill-rule="evenodd" d="{d}"/>'
SK='transform="skewX(-10)"'
WORD=f'<g {SK}>'+g(0,Z)+g(352,EIGHT)+g(722,R)+g(1086,O_OUT+" "+O_IN)+'</g>'
MARK=f'<g {SK}>'+g(0,EIGHT)+g(0,BL)+'</g>'
def svg(body,vb,col): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" fill="{col}">{body}</svg>'
LOCK=f'<g transform="translate(565,0) scale(1.5)">{MARK}</g><g transform="translate(60,720)">{WORD}</g>'
SETS={"wordmark":(WORD,(-230,-60,1830,620)),"emblem":(MARK,(-240,-60,760,520)),"lockup":(LOCK,(-170,-130,1830,1410))}
def raster(s,w,h,out):
    js="const{chromium}=require('playwright');(async()=>{const a=JSON.parse(process.argv[1]);const b=await chromium.launch();const p=await b.newPage({viewport:{width:a.w,height:a.h}});await p.setContent('<style>*{margin:0}svg{display:block;width:100vw;height:100vh}</style>'+a.s);await p.screenshot({path:a.out,omitBackground:true});await b.close()})()"
    subprocess.run(["node","-e",js,json.dumps(dict(s=s,w=w,h=h,out=out))],check=True)
def chrome(mask,bevel):
    a=mask; ins=a>.5
    d=nd.distance_transform_edt(ins)
    t=np.clip(d/bevel,0,1); hgt=np.sqrt(1-(1-t)**2)*bevel
    hgt=nd.gaussian_filter(hgt,bevel*.10)
    gy,gx=np.gradient(hgt); n=1/np.sqrt(gx**2+gy**2+1); nx,ny=-gx*n,-gy*n
    H,W=a.shape; yy,xx=np.mgrid[0:H,0:W]
    # reflection lookup: sky above, hard horizon, dark ground, with liquid wobble
    v=ny*1.0+.16*nx+.10*np.sin(xx/W*9+yy/H*5)+.22*(yy/H-.5)
    xs=[-1.3,-.85,-.6,-.42,-.2,-.03,.02,.14,.34,.55,.72,.9,1.3]
    cs=np.array([[30,34,48],[120,132,160],[250,252,255],[168,184,214],[226,234,248],[255,255,255],[22,24,36],[70,78,104],[150,162,190],[240,244,252],[96,104,130],[24,26,38],[190,200,225]],float)
    rgb=np.stack([np.interp(v,xs,cs[:,i]) for i in range(3)],-1)
    L=np.array([-.45,-.65,.62]);L/=np.linalg.norm(L)
    sp=np.clip(nx*L[0]+ny*L[1]+n*L[2],0,1)**60
    rgb+=sp[...,None]*200
    return np.dstack([np.clip(rgb,0,255),a*255]).astype('uint8')
for name,(b,vb) in SETS.items():
    v=" ".join(map(str,vb))
    for c,col in(("black","#000"),("white","#fff")):
        s=svg(b,v,col);open(f"{D}/{name}-{c}.svg","w").write(s)
        w=3000;h=round(w*vb[3]/vb[2]);raster(s,w,h,f"{D}/{name}-{c}.png")
    m=np.asarray(Image.open(f"{D}/{name}-black.png"))[...,3]/255.
    im=Image.fromarray(chrome(m,48*3000/vb[2]*(1.5 if name=="lockup" else 1)*.9),"RGBA");im.save(f"{D}/{name}-chrome.png")
def paste(bg,f,cx,cy,w):
    i=Image.open(f"{D}/{f}.png");i=i.resize((w,round(w*i.height/i.width)),Image.LANCZOS);bg.paste(i,(cx-i.width//2,cy-i.height//2),i)
P=Image.new("RGB",(2400,2400),(8,8,11))
P.paste((236,237,240),(0,1500,1200,2400));P.paste((200,255,0),(1200,1500,2400,2400))
paste(P,"lockup-chrome",1200,750,1750);paste(P,"wordmark-black",600,1950,1000);paste(P,"emblem-black",1800,1950,900)
P.save(f"{D}/preview.png")
