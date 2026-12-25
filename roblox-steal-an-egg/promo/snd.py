import numpy as np,wave
SR=44100;CUT=[0,2.6,4.6,7,9.4,11.4,14.1,16.4,18.4,21.4,24.3,27.9,31.2,33.9,37.3];D=CUT[-1];N=int(D*SR);mus=np.zeros(N+SR*3);fx=np.zeros(N+SR*3);rng=np.random.default_rng(4)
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
# sneaky pizzicato while the dragon sleeps, then a fast beat
sn=[57,60,64,60,56,59,64,59]
for i in range(int(6.2/.26)): 
    if i*.26<5.4: put(mus,pluck(sn[i%8],.3,11),i*.26,.30)
B=60/146;t0=CUT[2]+.95;ch=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)];lead=[76,None,79,76,81,None,79,76,74,None,76,72,74,76,79,None]
n=0
while t0+n*B/2<D-.9:
    at=t0+n*B/2;c=ch[(n//8)%4]
    if n%2==0: put(mus,kick(),at,.75);
    if n%4==2: put(mus,clap(),at,.32)
    put(mus,hat(),at,.16 if n%2 else .08);put(mus,bass(c[0]-24+(12 if n%2 else 0),B/2),at,.24)
    put(mus,pluck(c[n%3]+12,.25,10),at,.13)
    m=lead[n%16]
    if m and at>CUT[5]: put(mus,pluck(m,.35,7),at,.17)
    n+=1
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
t=T(1.15);sno=(2*((52*t)%1)-1)*np.sin(np.pi*t/1.15)**2;sno=lp(sno,420)*(1+.6*np.sin(2*np.pi*24*t))
put(fx,sno,.2,.34);put(fx,sno,1.7,.34);put(fx,sno,3.2,.2)
for k in range(5): put(fx,step(),.3+k*.5,.25)
for c in CUT[1:-1]: put(fx,swoosh(),c-.12,.30)
put(fx,pop(),CUT[1]+.35,.6);put(fx,ding(),CUT[1]+.6,.3)
for k,m in enumerate((64,63)): put(fx,pluck(m,.4,6),CUT[2]+.1+k*.28,.35)
put(fx,roar(),CUT[2]+.95,.62);put(fx,flame(1.0),CUT[2]+1.3,.3);put(fx,flame(1.6),CUT[3]+.5,.3)
for a,b in((CUT[3],CUT[4]),(CUT[4],CUT[5]),(CUT[6],CUT[7]+.5),(CUT[11],CUT[12])):
    x=a
    while x<b: put(fx,step(),x,.3);x+=.209
put(fx,pop(700),CUT[5]+.33,.5)
for k in range(5): put(fx,coin(),CUT[5]+1.15+k*.28,.2)
for k in range(3): put(fx,pluck(88,.12,9),CUT[6]+.1+k*.16,.3)
put(fx,bonk(),CUT[7]+.57,1.0);put(fx,pop(300),CUT[7]+1.0,.4)
for k in range(10): put(fx,pluck(67+k*2,.18,12),CUT[8]+.15+k*.18,.22)
put(fx,ding(1.0),CUT[8]+1.95,.4);put(fx,ding(1.5),CUT[8]+2.15,.3)
tt=T(.6);put(fx,np.sin(2*np.pi*(300*tt+700*tt*tt))*tt/.6,CUT[9]+.55,.22);put(fx,boom(),CUT[9]+1.17,.5);put(fx,ding(),CUT[9]+1.2,.45)
for h in(.9,1.45,2.0): put(fx,boom(),CUT[10]+h,.8)
for k,m in enumerate((72,76,79,84)): put(fx,pluck(m,.5,5),CUT[10]+2.3+k*.1,.3)
for k in range(6): put(fx,pop(450+60*k),CUT[11]+.5+k*.3,.35)
for k in range(3): put(fx,pop(500+90*k),CUT[12]+.5+k*.35,.4)
put(fx,roar(1.5),CUT[13]+.15,.45);put(fx,pop(600),CUT[13]+.9,.5)
x=mus*.62+fx;x=x[:N];x[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR));x=np.tanh(x*1.15);x*=.89/abs(x).max()
w=wave.open('snd.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());print('ok',D)
