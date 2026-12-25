import numpy as np,wave
SR=44100;CUT=[0,2.8,4.1,7.1,10.1,12.9,15.5,18.3,21.2,24.6,28.2];D=CUT[-1];N=int(D*SR);mus=np.zeros(N+SR*3);fx=np.zeros(N+SR*3);rng=np.random.default_rng(4)
T=lambda d:np.arange(int(d*SR))/SR
def put(b,x,at,g=1):
    i=int(at*SR);b[i:i+len(x)]+=x[:max(0,len(b)-i)]*g
def lp(x,f):  # smooth low pass
    X=np.fft.rfft(x);F=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(F/f)**4),len(x))
def bp(x,a,b): X=np.fft.rfft(x);F=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*(1/(1+(F/b)**4))*(1-1/(1+(F/a)**4)),len(x))
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d,k=7):
    t=T(d);f=hz(m);return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-k*t)*np.minimum(t/.004,1)
def bass(m,d): t=T(d);f=hz(m);return np.tanh(2.2*np.sin(2*np.pi*f*t))*np.exp(-3*t)*np.minimum(t/.005,1)*np.minimum((d-t)/.02,1)
def kick(): t=T(.28);return np.sin(2*np.pi*(48*t+18*(1-np.exp(-28*t))/2.8))*np.exp(-11*t)
def clap(): t=T(.2);return bp(rng.normal(size=len(t)),900,5000)*np.exp(-22*t)*1.6
def hat(): t=T(.05);return bp(rng.normal(size=len(t)),6000,15000)*np.exp(-70*t)
B=60/150;ch=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)];lead=[81,None,81,84,83,None,81,76,77,None,76,74,76,None,80,83]
def beat(t0,t1,lo=1):
    n=0
    while t0+n*B/2<t1-.05:
        at=t0+n*B/2;c=ch[(n//8)%4]
        if n%2==0: put(mus,kick(),at,.8)
        if n%4==2: put(mus,clap(),at,.34)
        put(mus,hat(),at,.16 if n%2 else .08);put(mus,bass(c[0]-24+(12 if n%2 else 0),B/2),at,.26);put(mus,pluck(c[n%3]+12,.25,10),at,.13)
        m=lead[n%16]
        if m and lo: put(mus,pluck(m,.35,7),at,.17)
        n+=1
for i in range(int(2.7/.13)): put(mus,pluck([57,60,64,69][i%4]+(i//8)*2,.2,12),i*.13,.18+i*.006)
beat(CUT[2],CUT[5]);beat(CUT[6],CUT[7]);beat(CUT[7]+1.62,D-.9)
sn=[57,60,64,60,56,59,64,59]
for i in range(10): put(mus,pluck(sn[i%8],.3,11),CUT[5]+i*.26,.32)
for i in range(12): put(mus,clap(),CUT[7]+i*.13,.05+i*.025)
for m in(57,64,69,72,76,81): put(mus,pluck(m,1.8,2),D-.85,.16)
# effects
def swoosh(d=.28): t=T(d);return bp(rng.normal(size=len(t)),500,3500)*np.sin(np.pi*t/d)**2
def pop(f=500): t=T(.12);return np.sin(2*np.pi*(f*t+1800*t*t))*np.exp(-25*t)
def ding(a=1): 
    t=T(.8);return sum(np.sin(2*np.pi*f*a*t)*np.exp(-6*t)/k for k,f in((1,1318),(2,2637),(3,3951)))
def coin(): return np.concatenate([pluck(83,.07,3),pluck(88,.4,8)])
def roar(d=1.7):
    t=T(d);f=78+30*np.sin(np.pi*np.minimum(t/d*1.2,1))+5*np.sin(2*np.pi*23*t);s=2*((np.cumsum(f)/SR)%1)-1;n_=bp(rng.normal(size=len(t)),120,1600)
    return np.tanh(2.4*(lp(s,900)*.8+n_*.9)*(1+.4*np.sin(2*np.pi*31*t)))*np.minimum(t/.12,1)*np.minimum((d-t)/.6,1)
def bonk(): t=T(.35);return np.sin(2*np.pi*(190*t-120*t*t))*np.exp(-13*t)+.6*np.sin(2*np.pi*820*t)*np.exp(-45*t)
def boom(): t=T(.4);return np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-9*t)+bp(rng.normal(size=len(t)),200,2500)*np.exp(-20*t)*.8
def step(): t=T(.06);return bp(rng.normal(size=len(t)),200,1400)*np.exp(-50*t)
def flame(d): t=T(d);return bp(rng.normal(size=len(t)),150,1800)*np.minimum(t/.1,1)*np.minimum((d-t)/.25,1)
for c in CUT[1:-1]: put(fx,swoosh(),c-.12,.3)
i=0;x=0.1
while x<2.7: put(fx,pop(500),x,.22);x+=max(.05,.3-x*.1)
def heart(at): put(fx,kick(),at,.9);put(fx,kick(),at+.2,.6)
heart(CUT[1]+.1);heart(CUT[1]+.65)
q=T(1.2);ri=bp(rng.normal(size=len(q)),400,6000)*(q/1.2)**3;put(fx,ri,CUT[1]+.1,.5)
q=T(1.6);drop=np.sin(2*np.pi*(70*q-14*q*q))*np.exp(-2.4*q);put(fx,drop,CUT[2],1.0);put(fx,boom(),CUT[2],.8);put(fx,ding(.75),CUT[2]+.05,.35);put(fx,boom(),CUT[2]+.7,.8);put(fx,ding(1.5),CUT[2]+.72,.35)
for h in(.55,1.75): put(fx,boom(),CUT[3]+h,1.0);put(fx,pop(250),CUT[3]+h+.1,.4)
for k in range(12): put(fx,coin(),CUT[4]+.15+k*.2,.2)
q=T(1.15);sno=(2*((52*q)%1)-1)*np.sin(np.pi*q/1.15)**2;sno=lp(sno,420)*(1+.6*np.sin(2*np.pi*24*q));put(fx,sno,CUT[5]+.1,.36);put(fx,sno,CUT[5]+1.45,.36);put(fx,ding(),CUT[5]+1.2,.25)
put(fx,roar(1.6),CUT[6]+.05,.55);put(fx,flame(1.8),CUT[6]+.4,.28)
x=CUT[6]
while x<CUT[7]: put(fx,step(),x,.3);x+=.209
q=T(.75);put(fx,np.sin(2*np.pi*(250*q+600*q*q))*q/.75,CUT[7]+.88,.25);put(fx,boom(),CUT[7]+1.62,1.0);put(fx,drop,CUT[7]+1.62,.8);put(fx,ding(),CUT[7]+1.66,.45)
q=T(3.2);cr=bp(rng.normal(size=len(q)),500,2600)*np.minimum(q/.3,1)*np.minimum((3.2-q)/.8,1)*(1+.3*np.sin(2*np.pi*7*q));put(fx,cr,CUT[8]+.1,.16)
for k,m in enumerate((72,76,79,84,88)): put(fx,pluck(m,.6,5),CUT[8]+.35+k*.09,.32)
put(fx,roar(1.5),CUT[9]+.15,.45);put(fx,pop(600),CUT[9]+.9,.5)
x=mus*.62+fx;x=x[:N];x[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR));x=np.tanh(x*1.15);x*=.89/abs(x).max()
w=wave.open('snd2.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());print('ok',D)
