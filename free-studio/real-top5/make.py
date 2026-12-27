import json,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as X
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('t1.json'));L=J['lines'];D=J['dur'];F=30;NF=int(D*F);C='../../real/clips/'
R,K,V,G,B=[C+x+'.mp4' for x in('a-dog-snifiing-and-scratching-its-back-on-the-grass-1326','a-kitten-yawning-6535','a-dog-fascinated-by-a-robot-vacuum-cleaner-in-the-living-room-179','dog-running-towards-the-camera-6026','cat-at-the-breakfast-table-7958')]
S=[l['s'] for l in L]
# out start, clip, source start, speed, crop centre from-to, zoom from-to
SEG=[(0,B,.6,.55,.64,.64,1,1.12),(S[1]-.15,R,12.2,1,.5,.48,1,1.05),(S[2]-.12,R,17.4,1,.55,.6,1.02,1.12),(S[3]-.12,K,.25,1,.55,.57,1,1.12),(S[5]-.05,V,15.05,1,.6,.6,1,1.04),(S[6],V,17.5,1.8,.6,.74,1.04,1.04),(S[8]-.1,G,5.9,1,.42,.23,1.15,1),(S[10]-.1,G,11.35,1,.5,.5,1,1),(S[11]-.08,B,1.0,.45,.64,.66,1.05,1.15),(S[12]-.2,B,2.0,1,.56,.56,1.05,1.05),(S[13]-.1,B,21.2,.62,.57,.55,1.02,1.14)]
W,VH,VY=1080,1350,340
def seg(i):
    a,c,s0,sp,x0,x1,z0,z1=SEG[i];i0=round(a*F);i1=round(SEG[i+1][0]*F) if i+1<len(SEG) else NF;n=i1-i0;d=n/F
    e=f"(n/{max(1,n-1)})";z=f"({z0}+({z1}-{z0})*{e})";x=f"({x0}+({x1}-{x0})*{e})"
    # moving crop, sharp video in front, the same picture blurred behind
    vf=(f"[0:v]setpts=(PTS-STARTPTS)/{sp},fps={F},scale=2400:1350:flags=lanczos:force_original_aspect_ratio=increase,crop=2400:1350,setsar=1,split[a][b];"
        f"[b]crop=760:1350:820:0,scale=270:480,gblur=16,eq=brightness=-.16:saturation=1.2,scale=1080:1920[bg];"
        f"[a]zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='min(max(({x0}+({x1}-{x0})*on/{n})*iw-1080/zoom/2,0),iw-1080/zoom)':y='(ih-1350/zoom)/2':d=1:s=2400x1350:fps={F}[q];[q]crop=1080:1350:0:0[v];[bg][v]overlay=0:{VY}[o]")
    # zoompan keeps the shape of the frame, so cut the 4:5 window with crop first
    cx=f"min(max(({x0}+({x1}-{x0})*n/{n})*iw-540,0),iw-1080)"
    vf=(f"[0:v]setpts=(PTS-STARTPTS)/{sp},fps={F},scale=2400:1350:flags=lanczos:force_original_aspect_ratio=increase,crop=2400:1350,setsar=1,split[a][b];"
        f"[b]crop=760:1350:820:0,scale=270:480,gblur=16,eq=brightness=-.16:saturation=1.2,scale=1080:1920[bg];"
        f"[a]crop=1080:1350:x='{cx}':y=0,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s=1080x1350:fps={F}[v];[bg][v]overlay=0:{VY}[o]")
    r=subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(s0),'-t',str(d*sp+.4),'-i',c,'-filter_complex',vf,'-map','[o]','-frames:v',str(n),'-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f's{i:02d}.mp4'],capture_output=True,text=True)
    k=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f's{i:02d}.mp4'],capture_output=True,text=True).stdout.strip()
    return i,n,k,r.stderr[:300]
if 'cut' in sys.argv:
    with X(4) as x:
        for r in x.map(seg,range(len(SEG))):print(*r)
    open('l.txt','w').write(''.join(f"file s{i:02d}.mp4\n" for i in range(len(SEG))));subprocess.run('ffmpeg -y -loglevel error -f concat -i l.txt -c copy base.mp4',shell=True)
ft=lambda s:ImageFont.truetype('f.woff2',s)
NUM=[(S[1],5,'BATH DAY'),(S[3],4,'BORING STORY'),(S[5],3,'NEW FRIEND?'),(S[8],2,'SAY CHEESE'),(S[11],1,'THE THIEF')]
def text(d,xy,s,f,fill,anchor='mm',st=10):d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=st,stroke_fill='#120a26')
CAP=[]
for l in L:
    if l['who']=='Q':continue
    w=l['text'].split(' ');a=[];c=[]
    for q in w:
        c.append(q)
        if len(' '.join(c))>15 or q[-1] in '.,?!':a.append(' '.join(c));c=[]
    if c:a.append(' '.join(c))
    n=sum(len(q)+2 for q in a);t=l['s']
    for q in a:e=t+(l['e']-l['s'])*(len(q)+2)/n;CAP.append((t,e+.06,q,{'K':'#ffb0a0','V':'#ffe03a'}.get(l['who'],'#ffffff')));t=e
def layer(st):
    act,big,cap=st;im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    for y,s,bg,fg in((120,'5 PETS WITH','#e8203c','#fff'),(248,'ZERO SHAME','#ffe03a','#1a0a24')):
        f=ft(94);w=d.textlength(s,font=f);d.rounded_rectangle((540-w/2-36,y-60,540+w/2+36,y+60),24,fill=bg);d.text((540,y+2),s,font=f,fill=fg,anchor='mm')
    done={n:t for s,n,t in NUM[:act]}
    for n in range(1,6):
        y=470+(n-1)*150;on=act and NUM[act-1][1]==n;r=(58+(14 if big else 0)) if on else 48
        d.ellipse((84-r,y-r,84+r,y+r),fill='#ffe03a' if on else('#e8203c' if n in done else (18,10,38,190)),outline='#fff',width=6);d.text((84,y+2),str(n),font=ft(int(r*1.25)),fill='#1a0a24' if on else '#fff',anchor='mm')
        if on:text(d,(166,y),done[n],ft(54),'#ffe03a','lm',9)
        elif n==1 and not act:text(d,(148,y),'WAIT FOR THIS',ft(50),'#ffe03a','lm',9)
    if cap:
        f=ft(80);w=d.textlength(cap[0],font=f);f=ft(int(80*min(1,960/w)));text(d,(540,1560),cap[0],f,cap[1],st=13)
    return im
if 'mix' in sys.argv or len(sys.argv)<2 or 'all' in sys.argv:
    dec=subprocess.Popen('ffmpeg -loglevel error -i base.mp4 -f rawvideo -pix_fmt rgb24 -',shell=True,stdout=subprocess.PIPE,bufsize=10**8)
    enc=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {F} -i - -i mix1.wav -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart pets.mp4',shell=True,stdin=subprocess.PIPE)
    old=None;i=0
    while True:
        b=dec.stdout.read(1080*1920*3)
        if len(b)<1080*1920*3:break
        t=i/F;act=sum(t>=s-.05 for s,_,_ in NUM);big=bool(act) and t<NUM[act-1][0]+.25;cap=next(((q,c) for a,e,q,c in reversed(CAP) if a<=t<e),None);st=(act,big,cap)
        if st!=old:
            o=np.asarray(layer(st)).astype(np.uint16);ys,xs=np.nonzero(o[...,3]);al=o[ys,xs,3:4];pre=o[ys,xs,:3]*al;old=st
        f=np.frombuffer(b,np.uint8).reshape(1920,1080,3).copy();f[ys,xs]=((pre+f[ys,xs]*(255-al))//255).astype(np.uint8);enc.stdin.write(f.tobytes());i+=1
    enc.stdin.close();enc.wait();print('frames',i,'of',NF)
