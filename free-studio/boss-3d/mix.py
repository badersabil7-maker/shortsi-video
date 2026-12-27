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
    dark={1:(L[10]['s'],D),2:(L[8]['s']-.1,D),3:(0,L[3]['s']-.1)}[p]
    # sneaky jazz: A minor walking bass, finger snaps, plucked melody
    B=60/118;bs=[110,131,147,165,175,165,147,131];ch=[(440,523,659),(349,440,523),(294,349,440),(330,415,494)];k=0;x=.05
    snap=f(r.normal(size=int(.07*sr)),1400,5200)*np.exp(-q_(.07)*70)
    while x<D-1:
        if not(dark[0]<=x<dark[1]):
            add(pluck(bs[k%8]/(1 if k%2 else 2)*1.0,.6),x,.2)
            if k%2:add(snap,x,.35)
            c=ch[(k//8)%4]
            if k%4 in(0,3):add(pluck(c[k%3],.35),x+B*.66,.07)
            if k%8==6:add(pluck(c[2],.4),x,.08);add(pluck(c[1],.4),x+B*.33,.07)
            add(hat,x+B*.66,.035)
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
    if p==1:
        add(boom(),.03,.7);add(whoosh(.7),.0,.2);add(gasp(),L[1]['s'],.2);add(ding(1568),L[2]['s']+.2,.1)
        for y in np.arange(L[3]['s'],L[3]['e'],.45):add(thunk(),y,.18)
        add(whoosh(.4),L[4]['s'],.2);add(thunk(),L[5]['e']-.35,.5);add(rumble(1.7),L[6]['s'],.75);add(boom(),L[6]['s']+.2,.5)
        for y in(0,.05,.1):add(thunk(),L[7]['s']+.95+y,.45)
        add(boom(),L[10]['s']+.85,.7);add(boom(),L[11]['e']+.2,.8);add(gasp(),L[11]['e']+.25,.3)
    if p==2:
        add(boom(),.1,.5);add(gasp(),L[0]['s']+2.2,.22)
        for y in np.arange(L[2]['s'],L[2]['e']+.1,.57):add(boom(),y,.4)
        add(ding(),L[3]['s']+1.15,.16);add(ding(2637),L[5]['s']+1.5,.12)
        add(ring(),L[8]['s']-.1,.2);add(ring(),L[8]['s']+.65,.2);add(thunk(),L[9]['s']+.2,.35);add(boom(),L[10]['e']+.12,.8)
    if p==3:
        add(boom(),.1,.6);add(engine(L[1]['e']-L[1]['s']+.4),L[1]['s']-.15,.4);add(squeal(),L[1]['e']-.3,.05)
        add(slam(),L[2]['s']+.1,1.3);add(boom(),L[2]['s']+.1,.6);add(ding(2093),L[3]['s']+.3,.12);add(bub(9),L[4]['s'],.13);add(bub(5),L[5]['s']-.2,.08)
        add(ding(2637),L[7]['e']-.35,.14);add(boom(),L[8]['e']-.75,.7);add(whoosh(.6),L[9]['s']+.45,.3)
        for y in(0,.06):add(thunk(),L[9]['s']+.8+y,.4)
        add(whoosh(.3),L[10]['e']+.42,.3);add(thunk(),L[10]['e']+.68,.7);add(boom(),L[10]['e']+.7,.7)
    exec(CU);cues('boss',p)
    v,_=sf.read(f'voice{p}.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
    e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.6*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
    sf.write(f'raw{p}.wav',np.tanh(y*1.1)*.9,sr)
