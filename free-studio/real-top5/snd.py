import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
J=json.load(open('t1.json'));L=J['lines'];D=J['dur'];sr=48000;N=int(D*sr);m=np.zeros(N);r=np.random.default_rng(3);S=[l['s'] for l in L]
q_=lambda d:np.arange(int(d*sr))/sr;f=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def add(a,s,v):
    i=max(0,int(s*sr));a=a[:N-i];m[i:i+len(a)]+=a*v
def pl(fr,d=.5):q=q_(d);return sum(a*np.sin(2*np.pi*fr*k*q)*np.exp(-q*c) for k,a,c in((1,1,7),(2,.5,10),(3,.25,14)))
stop=[(S[4]-.05,S[4]+.75),(S[10],S[10]+1.0),(S[12]-.25,S[12]+.1)];cut=lambda x:any(a<x<b for a,b in stop)
ch=[(262,330,392),(220,262,330),(175,220,262),(196,247,294)];B=60/118/2;x=.05;k=0
while x<D-.6:
    if not cut(x):
        c=ch[(k//8)%4]
        if k%4==0:add(pl(c[0]/2),x,.15)
        if k%2:[add(pl(n*2,.25),x+j*.012,.04) for j,n in enumerate(c)]
        if k%8 in(0,3,6):add(pl(c[(k//3)%3]*4,.35),x,.05)
        if k%4==2:add(f(r.normal(size=int(.06*sr)),1500,7000)*np.exp(-q_(.06)*60),x,.1)
    x+=B;k+=1
ding=lambda b:(lambda q:(np.sin(2*np.pi*b*q)+.6*np.sin(2*np.pi*b*1.5*q))*np.exp(-q*7))(q_(.8))
whoosh=lambda d:(lambda q:f(r.normal(size=len(q)),400,2600)*np.sin(np.pi*q/d)**2)(q_(d))
thunk=lambda:(lambda q:np.sin(2*np.pi*75*q)*np.exp(-q*18)+.6*f(r.normal(size=len(q)),250,1800)*np.exp(-q*35))(q_(.35))
slide=lambda a,b,d:(lambda q:np.sin(2*np.pi*np.cumsum(a+(b-a)*q/d)/sr)*np.sin(np.pi*q/d)**.5)(q_(d))
for i,b in((1,1047),(3,1175),(5,1319),(8,1397),(11,1568)):add(whoosh(.35),S[i]-.2,.3);add(ding(b),S[i],.13)
add(thunk(),S[2]-.05,.6);add(slide(500,260,1.2),S[4],.05)
add(f(np.sign(np.sin(2*np.pi*110*q_(4.8))),200,900)*.5,S[5]+.2,.035)
for j in range(9):add(thunk(),S[9]-.5+j*.17,.08+.045*j)
add(thunk(),S[10]+.02,1.1);add(slide(900,200,.5),S[10]+.05,.07)
add(thunk(),S[12]-.2,.5);add(slide(700,320,.45),S[13]+1.35,.07);add(ding(784),D-.75,.1)
v,_=sf.read('voice1.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)));e=np.convolve(abs(v),np.ones(4800)/4800,'same')
y=v+m*(1-.55*np.clip(e*9,0,1));y*=np.minimum(1,(D-np.arange(N)/sr)*5);sf.write('raw1.wav',np.tanh(y*1.1)*.9,sr)
