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
    dark={1:(L[9]['s']-.1,D),2:(L[6]['s'],L[6]['s']),3:(L[9]['s']-.05,D)}[p]
    # music: C G Am F, 112 bpm
    B=60/112;C=[(262,330,392),(196,247,294),(220,262,330),(175,220,262)];k=0;x=.05
    while x<D-1:
        if not(dark[0]<=x<dark[1]):
            c=C[(k//8)%4];n=c[[0,1,2,1,0,2,1,2][k%8]]*(2 if k%4==3 else 1);add(pluck(n),x,.075)
            if k%8==0:add(pluck(c[0]/2,1.4),x,.13)
            if k%4==0:add(kick,x,.22)
            if k%2:add(hat,x,.05)
        x+=B/2;k+=1
    if dark[1]>dark[0]:
        w=((t>dark[0])*np.clip((t-dark[0])*1.5,0,1));m+=w*(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*98*t))*.09
        for y in np.arange(dark[0]+.3,D-.3,.75):q=q_(.3);h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,y,.4);add(h,y+.2,.25)
    def ding(b=2093):q=q_(1);return (np.sin(2*np.pi*b*q)+.6*np.sin(2*np.pi*b*1.5*q))*np.exp(-q*7)
    def whoosh(d=.5):q=q_(d);return f(r.normal(size=len(q)),400,2500)*np.sin(np.pi*q/d)**2
    def thunk():q=q_(.25);return np.sin(2*np.pi*80*q)*np.exp(-q*24)+.7*f(r.normal(size=len(q)),300,2000)*np.exp(-q*45)
    def boom():q=q_(1.6);return np.sin(2*np.pi*(38+50*np.exp(-q*9))*q)*np.exp(-q*2.6)
    def engine(d):q=q_(d);return f(np.sign(np.sin(2*np.pi*(58-14*q/d)*q))+r.normal(size=len(q))*.5,50,420)*np.sin(np.pi*np.clip(q/d,0,1))**.7
    def squeal():q=q_(.45);return f(np.sin(2*np.pi*(1500-300*q)*q+3*np.sin(2*np.pi*70*q)),800,3000)*np.sin(np.pi*q/.45)
    def gasp():q=q_(.6);return f(r.normal(size=len(q)),900,3200)*np.sin(np.pi*q/.6)**2
    def steps(a,b,g=.17):
        for y in np.arange(a,b,g):add(thunk(),y,.16)
    if p==1:
        add(boom(),.1,.5);add(gasp(),.35,.22);add(whoosh(.35),L[4]['e']-.55,.3);add(ding(),L[4]['e']-.1,.18);add(ding(2637),L[6]['e']+.05,.16)
        add(engine(1.9),L[7]['s']-.2,.3);add(squeal(),L[7]['s']+1.15,.07);add(thunk(),L[8]['s']-.1,.5);add(gasp(),L[8]['e']-.6,.2);add(boom(),L[11]['s']-.02,.7)
    if p==2:
        steps(.0,L[0]['e']+.2);add(boom(),.03,.5);add(whoosh(),L[1]['s'],.2);add(boom(),L[6]['e']-.35,.6);add(f(r.normal(size=int(.35*sr)),1500,8000)*np.exp(-q_(.35)*9),L[6]['e']-.35,.25)
        for i,n in enumerate((784,784,1047)):add(pluck(n,.5),L[7]['s']-.28+i*.12,.2)
        add(gasp(),L[8]['e']-.3,.25);add(thunk(),L[9]['e']-.15,.8);add(whoosh(.6),L[10]['s']+.5,.25);add(boom(),L[11]['s']-.05,.6);add(ding(1568),L[11]['e']+.2,.12)
    if p==3:
        add(boom(),.03,.5);add(gasp(),.1,.2);add(ding(1568),L[1]['e']-.2,.12)
        q=q_(L[4]['e']-L[4]['s']+.4);add(f(r.normal(size=len(q)),500,3500)*np.sin(np.pi*q/q[-1])**.5,L[4]['s']-.1,.12)
        add(gasp(),L[6]['e']-.1,.2);add(ding(2637),L[7]['s']+.6,.1);add(thunk(),L[8]['s'],.5);add(engine(L[8]['e']-L[8]['s']+.3),L[8]['s'],.16)
        for y in(0,.09):add(thunk(),L[9]['s']+.75+y,.9)
        add(boom(),L[10]['e']+.1,.8)
    exec(CU);cues('rich',p)
    v,_=sf.read(f'voice{p}.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
    e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.6*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
    sf.write(f'raw{p}.wav',np.tanh(y*1.1)*.9,sr)
