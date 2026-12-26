src=open('snd2.py').read()
a=src.index("for i in range(int(2.7/.13))");b=src.index("# effects");c=src.index("for c in CUT[1:-1]");
head=src[:a].replace("CUT=[0,2.8,4.1,7.1,10.1,12.9,15.5,18.3,21.2,24.6,29.6]","CUT=[0,2.8,5.8,8.6,11,13.8,17,19.8,25]")
exec(head);exec(src[b:c])
Q=.4
def bell(m,d=.9):
    t=T(d);f=hz(m);return sum(g*np.sin(2*np.pi*f*r*t)*np.exp(-k*t) for r,g,k in((1,1,4),(2.76,.35,7),(5.4,.18,12),(2,.25,6)))*np.minimum(t/.003,1)
def jingle(): t=T(.16);return bp(rng.normal(size=len(t)),7000,16000)*np.exp(-26*t)
E,F,G_,C,D_=76,77,79,72,74
one=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G_,1),(C,1.5),(D_,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5)]
v1=one+[(E,1),(D_,1),(D_,1),(E,1),(D_,2),(G_,2)];v2=one+[(G_,1),(G_,1),(F,1),(D_,1),(C,4)]
at=0
for m,d in v1+v2:
    if at<D-.3: put(mus,bell(m),at,.3);put(mus,pluck(m-12,.4,6),at,.16)
    at+=d*Q
ch1=[48,48,48,48,53,48,50,55];ch2=[48,48,48,48,53,48,55,48]
for bar in range(16):
    r=(ch1+ch2)[bar];mn=(3 if r!=50 else 3)
    tri=(0,4,7) if r!=50 else (0,3,7)
    for q in range(4):
        x=(bar*4+q)*Q
        if x>D-1.2: break
        put(mus,bass(r-12+(7 if q==2 else 0),Q*.9),x,.3)
        put(mus,kick(),x,.75 if q%2==0 else .0)
        if q%2: put(mus,clap(),x,.3);[put(mus,pluck(r+12+k,.25,11),x,.09) for k in tri]
        for h in(0,.5): put(mus,jingle(),x+h*Q,.5 if h==0 else .32)
        put(mus,hat(),x+Q/2,.12)
for m in(60,64,67,72,76): put(mus,bell(m,2),D-1.15,.14)
for c in CUT[1:]:
    if c<D: put(fx,swoosh(),c-.12,.3)
def whistle(d=.7): t=T(d);return np.sin(2*np.pi*np.cumsum(1500-1100*t/d)/SR)*np.minimum(t/.05,1)*np.minimum((d-t)/.1,1)
def thud(): return boom()
for x in(.6,1.1,1.6): put(fx,thud(),x,.25)
put(fx,roar(1.4),1.15,.38)
for i in range(9):
    x=CUT[1]-1+i*.36+1.3
    if CUT[1]<x<CUT[2]: put(fx,thud(),x,.4);put(fx,pop(420),x+.05,.25)
for k in range(5): put(fx,step(),CUT[2]+.15+k*.11,.5)
put(fx,boom(),CUT[2]+.75,.9);put(fx,ding(),CUT[2]+.8,.4)
for k in range(8): put(fx,coin(),CUT[2]+.95+k*.2,.2)
put(fx,whistle(1.0),CUT[3]+.1,.16);put(fx,boom(),CUT[3]+1.12,1.2);put(fx,ding(.75),CUT[3]+1.15,.35)
q=T(1.4);drop=np.sin(2*np.pi*(70*q-14*q*q))*np.exp(-2.4*q);put(fx,drop,CUT[4],.9);put(fx,ding(1),CUT[4]+.05,.4);put(fx,boom(),CUT[4]+.7,.7)
x=CUT[5]
while x<CUT[5]+2.1: put(fx,step(),x,.35);x+=.105
put(fx,ding(1.5),CUT[5]+2.1,.45);put(fx,pop(600),CUT[5]+2.1,.6)
x=CUT[6]
while x<CUT[7]: put(fx,step(),x,.4);x+=.09
q=T(2.6);cr=bp(rng.normal(size=len(q)),500,2600)*np.minimum(q/.3,1)*np.minimum((2.6-q)/.6,1)*(1+.3*np.sin(2*np.pi*7*q));put(fx,cr,CUT[6]+.1,.12)
put(fx,roar(1.4),CUT[7]+.15,.4);put(fx,pop(500),CUT[7]+1.2,.5);put(fx,ding(),CUT[7]+1.25,.3)
x=mus*.7+fx;x=x[:N];x[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR));x=np.tanh(x*1.15);x*=.89/abs(x).max()
w=wave.open('snd3.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());print('ok',D,abs(x).max(),np.sqrt((x**2).mean()))
