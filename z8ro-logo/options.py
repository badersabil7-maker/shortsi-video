"""Concept sheet: three ways of putting the 8 in the 0's place."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"build.py")).read().split("SETS=")
exec(src[0]); exec(src[1][src[1].index("def raster"):].split("for name,(b,vb)")[0])
from PIL import ImageDraw,ImageFont
E8=("M170,0 C270,0 334,50 334,118 C334,158 312,176 312,198 C312,222 340,240 340,284 C340,352 280,400 170,400 "
    "C60,400 0,352 0,284 C0,240 28,222 28,198 C28,176 6,158 6,118 C6,50 70,0 170,0Z "
    "M170,70 C122,70 96,88 96,120 C96,152 122,168 170,168 C218,168 244,152 244,120 C244,88 218,70 170,70Z "
    "M170,232 C118,232 90,248 90,281 C90,314 118,330 170,330 C222,330 250,314 250,281 C250,248 222,232 170,232Z")
RING=O_OUT+" M170,42 C258,42 298,96 298,200 C298,304 258,358 170,358 C82,358 42,304 42,200 C42,96 82,42 170,42Z"
NEST=g(0,RING)+f'<g transform="translate(78,36) scale(.541,.82)">{g(0,E8)}</g>'
EE="M0,0 H290 V78 H95 V160 H265 V236 H95 V322 H290 V400 H0Z"
W=lambda b:f'<g {SK}>{b}</g>'
OPT=[("A   Z8RO - clear 8 standing in the 0 spot",W(g(0,Z)+g(352,E8)+g(722,R)+g(1086,O_OUT+" "+O_IN))),
     ("B   ZER8 - 8 replaces the last O",W(g(0,Z)+g(360,EE)+g(690,R)+g(1054,E8))),
     ("C   Z8RO - 8 sits inside the 0, merged",W(g(0,Z)+f'<g transform="translate(352,0)">{NEST}</g>'+g(722,R)+g(1086,O_OUT+" "+O_IN)))]
P=Image.new("RGB",(1900,2340),(8,8,11));dr=ImageDraw.Draw(P);f=ImageFont.load_default(size=46)
for i,(t,b) in enumerate(OPT):
    raster(svg(b,"-230 -60 1830 620","#000"),1830,620,"/tmp/o.png")
    im=Image.fromarray(chrome(np.asarray(Image.open("/tmp/o.png"))[...,3]/255.,38),"RGBA")
    P.paste(im,(35,130+i*770),im);dr.text((90,60+i*770),t,fill=(200,255,0),font=f)
P.save(f"{D}/options.png")
