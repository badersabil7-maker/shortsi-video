import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;D=json.load(open('t.json'))['dur'];N=int(D*sr);r=np.random.default_rng(3);m=np.zeros(N);t=np.arange(N)/sr
f=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def add(a,s,v):
    i=int(s*sr);a=a[:N-i];m[i:i+len(a)]+=a*v
def bell(d=4,b=196):
    q=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*b*k*q)*np.exp(-q*c) for k,a,c in[(.5,.5,.7),(1,.8,1),(1.19,.5,1.4),(1.5,.3,1.8),(2,.5,2.2),(2.74,.25,3.5),(4.1,.12,6)])
def knock():
    q=np.arange(int(.25*sr))/sr;return np.sin(2*np.pi*95*q)*np.exp(-q*30)+.6*f(r.normal(size=len(q)),300,1500)*np.exp(-q*55)
m+=f(r.normal(size=N),180,650)*(.05+.03*np.sin(t*.9))
m+=(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*73.4*t))*np.interp(t,[0,6,14,22,24,26,D],[.02,.045,.06,.09,.02,.05,.07])
add(bell(3),0,.3)
for i in range(8):add(knock()[:4000],3.35+i*.22,.18)
for i in range(6):add(knock()[:6000]*.6,8.3+i*.55,.3)
for x in(13.62,13.88,14.14,15.1,15.36,15.62):add(knock(),x,.6)
for x in np.arange(19.2,23.3,.72):
    q=np.arange(int(.3*sr))/sr;h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,x,.4);add(h,x+.2,.25)
q=np.arange(int(1.6*sr))/sr;add(sum(np.sin(2*np.pi*b*q*(1+.02*q)) for b in(622,659,698,932))*np.exp(-q*1.8)*np.minimum(1,q*8),24.35,.08)
add(bell(5),26,.32);add(bell(5),27.5,.32)
v,s0=sf.read('voice.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.45*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
sf.write('mix.wav',np.tanh(y*1.1)*.9,sr)
