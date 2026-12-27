import numpy as np, soundfile as sf, json,sys
from scipy.signal import butter,sosfilt,resample_poly
CU=open('../cues.py').read()
sr=48000;r=np.random.default_rng(5)
f=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def q_(d):return np.arange(int(d*sr))/sr
for p in(1,2,3):
    J=json.load(open(f't{p}.json'));D=J['dur'];L=J['lines'];N=int(D*sr);t=np.arange(N)/sr;m=np.zeros(N)
    def add(a,s,v):
        i=max(0,int(s*sr));a=a[:N-i];m[i:i+len(a)]+=a*v
    def pluck(fr,d=.7):q=q_(d);return sum(a*np.sin(2*np.pi*fr*k*q)*np.exp(-q*c) for k,a,c in((1,1,5),(2,.5,8),(3,.25,12),(4,.1,16)))
    kick=np.sin(2*np.pi*(50+70*np.exp(-q_(.25)*30))*q_(.25))*np.exp(-q_(.25)*14);hat=f(r.normal(size=int(.05*sr)),6000,12000)*np.exp(-q_(.05)*80)
    dark=(L[{1:7,2:10,3:11}[p]]['s']+(.6 if p==1 else 0),D)
    # retro game tune: square-wave melody, bouncing bass and drums
    sq=lambda fr,d,c=6:(lambda q:f(np.sign(np.sin(2*np.pi*fr*q)),120,5200)*np.exp(-q*c))(q_(d))
    B=60/126/2;bs=[131,131,196,131,175,175,196,196];ch=[(523,659,784,1047),(523,659,784,988),(440,523,698,880),(494,587,784,988)];pat=[0,2,1,3,2,1,0,2];k=0;x=.05
    while x<D-1:
        if not(dark[0]<=x<dark[1]):
            c=ch[(k//16)%4];add(pluck(bs[(k//8)%8]/(1 if k%2 else 2),.4),x,.16)
            if k%16 not in(7,13,15):add(pluck(c[pat[k%8]],.5),x,.06)
            if k%4==0:add(kick,x,.42)
            if k%4==2:add(f(r.normal(size=int(.1*sr)),1200,6500)*np.exp(-q_(.1)*42),x,.16)
            add(hat,x,.04)
        x+=B;k+=1
    if dark[1]>dark[0]:
        w=((t>dark[0])*(t<dark[1])*np.clip((t-dark[0])*1.5,0,1));m+=w*(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*98*t))*.09
        for y in np.arange(dark[0]+.3,min(dark[1],D-.3),.75):q=q_(.3);h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,y,.4);add(h,y+.2,.25)
    def ding(b=2093):q=q_(1);return (np.sin(2*np.pi*b*q)+.6*np.sin(2*np.pi*b*1.5*q))*np.exp(-q*7)
    def whoosh(d=.5):q=q_(d);return f(r.normal(size=len(q)),400,2500)*np.sin(np.pi*q/d)**2
    def thunk():q=q_(.25);return np.sin(2*np.pi*80*q)*np.exp(-q*24)+.7*f(r.normal(size=len(q)),300,2000)*np.exp(-q*45)
    def boom():q=q_(1.6);return np.sin(2*np.pi*(38+50*np.exp(-q*9))*q)*np.exp(-q*2.6)
    def engine(d):q=q_(d);return f(np.sign(np.sin(2*np.pi*(58-14*q/d)*q))+r.normal(size=len(q))*.5,50,420)*np.sin(np.pi*np.clip(q/d,0,1))**.7
    def squeal():q=q_(.45);return f(np.sin(2*np.pi*(1500-300*q)*q+3*np.sin(2*np.pi*70*q)),800,3000)*np.sin(np.pi*q/.45)
    def gasp():q=q_(.6);return f(r.normal(size=len(q)),900,3200)*np.sin(np.pi*q/.6)**2
    def steps(a,b,g=.17):
        for y in np.arange(a,b,g):add(thunk(),y,.16)
    def slam():return np.concatenate([thunk()*1.3,np.zeros(int(.02*sr))])
    def ring():q=q_(.62);return (np.sin(2*np.pi*1320*q)+np.sin(2*np.pi*1660*q)+.5*np.sin(2*np.pi*2640*q))*(np.sin(2*np.pi*21*q)>0)*np.minimum(1,(.62-q)*12)
    def rumble(d):q=q_(d);return f(r.normal(size=len(q)),40,260)*np.sin(np.pi*q/d)**.6
    def bub(n=5):
        o=np.zeros(int(1.6*sr))
        for j in range(n):q=q_(.09);a_=np.sin(2*np.pi*(500+300*r.random()+2600*q)*q)*np.sin(np.pi*q/.09);i=int(r.random()*1.4*sr);o[i:i+len(a_)]+=a_
        return o
    def clicks(a,b,v=.2):
        x=a
        while x<b:add(f(r.normal(size=int(.018*sr)),1800,7000)*np.exp(-q_(.018)*190),x,v*(.6+.6*r.random()));x+=.05+.07*r.random()
    def arp(ns,x,v=.09,st=.075):
        for j,n in enumerate(ns):add(pluck(n,.5),x+j*st,v)
    lose=(440,392,330,262,196);win=(523,659,784,1047,784,1047,1319);pow_=lambda x,v=.3:(add(thunk(),x,v),add(sq(180,.12,16),x,v*.3))
    def crowd(a,b,v=.1):
        q=q_(b-a);add(f(r.normal(size=len(q)),500,2400)*np.minimum(1,q*3)*np.minimum(1,(b-a-q)*2)*(1+.25*np.sin(2*np.pi*3.1*q)),a,v)
    S=lambda i:L[i]['s'];E_=lambda i:L[i]['e']
    def cheer(a,b,v=.14):crowd(a,b,v);[add(f(r.normal(size=int(.03*sr)),900,3800)*np.exp(-q_(.03)*150),a+r.random()*(b-a),v*1.6) for _ in range(int((b-a)*26))]
    if p==1:
        add(boom(),.05,.4);add(whoosh(.4),S(2)-.1,.18);add(ding(),S(2)+1.7,.08);pow_(S(3),.3);steps(S(4)+.1,E_(4)+.1,.33)
        arp(win,S(5)-.05,.12);cheer(S(5)+.4,E_(6)+.2,.13)
        for y in(E_(6)+.45,E_(6)+.45+.0):pass
        add(ring(),S(7)+.75,.16);add(ring(),S(7)+1.85,.16);add(thunk(),S(8)-.25,.5)
        add(rumble(.7),S(9)+.5,.7);add(thunk(),S(9)+1.15,.8);add(whoosh(.5),S(10)+.25,.15);add(ding(1568),S(10)+1.2,.08)
    if p==2:
        add(boom(),.05,.5);add(whoosh(.5),1.45,.18);pow_(S(2),.3);add(whoosh(.35),S(3)-.1,.18)
        add(thunk(),S(4)+.6,.9);add(rumble(1.0),S(4)+1.2,1.1);add(ding(2093),S(6)-.1,.12);add(thunk(),S(7)+1.45,.9);add(ding(1568),S(7)+1.5,.12)
        add(rumble(max(.5,S(10)-S(8))),S(8),1.0)
        for j in range(14):add(sq(520-18*j,.05,20),S(8)+.2+j*.2,.05)
        add(ding(2093),S(10)+.1,.16);add(rumble(.8),S(10)+.3,.7)
        cheer(S(12),E_(12)+.25,.14)
    if p==3:
        cheer(.0,S(1)-.1,.07);arp(win[:4],S(1),.09);add(ding(),S(2)+.1,.07);arp(win,S(3)+.5,.1);cheer(S(3)+.5,E_(3)+.2,.12)
        add(whoosh(.4),S(5)+.4,.14);add(ding(1568),S(6)-.02,.12);pow_(S(7),.3)
        for y in(S(9)-.1,S(9)+.6,S(9)+1.2):add(ring(),y,.07)
        steps(S(10),S(10)+1.2,.14);add(rumble(.6),S(10)+.75,.9);add(thunk(),S(10)+1.32,1.2);arp(win[:4],S(10)+1.45,.1)
        add(whoosh(.5),S(12)+.9,.15)
    exec(CU);cues('prin',p)
    v,_=sf.read(f'voice{p}.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
    e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.6*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
    sf.write(f'raw{p}.wav',np.tanh(y*1.1)*.9,sr)
