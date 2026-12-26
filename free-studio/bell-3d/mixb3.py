import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;J=json.load(open('t3.json'));D=J['dur'];L=J['lines'];N=int(D*sr);r=np.random.default_rng(3);m=np.zeros(N);t=np.arange(N)/sr
f=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def add(a,s,v):
    i=int(s*sr);a=a[:N-i];m[i:i+len(a)]+=a*v
def bell(d=4,b=196):
    q=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*b*k*q)*np.exp(-q*c) for k,a,c in[(.5,.5,.7),(1,.8,1),(1.19,.5,1.4),(1.5,.3,1.8),(2,.5,2.2),(2.74,.25,3.5),(4.1,.12,6)])
def knock():
    q=np.arange(int(.25*sr))/sr;return np.sin(2*np.pi*95*q)*np.exp(-q*30)+.6*f(r.normal(size=len(q)),300,1500)*np.exp(-q*55)
m+=f(r.normal(size=N),180,650)*(.05+.03*np.sin(t*.9))
m+=(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*73.4*t))*np.interp(t,[0,8,11,16,L[8]['s'],L[10]['s']-.8,L[10]['s']-.2,D],[.03,.045,.07,.04,.08,.09,.015,.08])
def sting(x,v=.08):
    q=np.arange(int(1.6*sr))/sr;add(sum(np.sin(2*np.pi*b*q*(1+.02*q)) for b in(622,659,698,932))*np.exp(-q*1.8)*np.minimum(1,q*8),x,v)
sting(.02,.12);sting(L[1]['s']+.1)
for i in range(3):add(bell(2.5),L[2]['s']+i*.85,.1+.09*i)
for x in(0,.27,.54):add(knock(),L[3]['e']-.05+x,.6)
q=np.arange(int(.9*sr))/sr;add(np.sin(2*np.pi*(210+60*np.sin(q*9))*q)*np.sin(np.pi*q/.9)*.5,L[4]['s'],.1)
sting(L[6]['e']-.45)
add(knock(),L[7]['e']-.25,1)
for x in np.arange(L[7]['e'],L[9]['s'],.72):
    q=np.arange(int(.3*sr))/sr;h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,x,.45);add(h,x+.2,.28)
c=np.arange(700)/sr
for i in range(9):add(np.sin(2*np.pi*1500*c)*np.exp(-c*500),L[10]['s']-.1+.12*i,.35)
sting(L[10]['e']-.3,.1);add(bell(4,123),L[10]['e']+.15,.45)
v,s0=sf.read('voice3.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.45*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
sf.write('raw3.wav',np.tanh(y*1.1)*.9,sr)
