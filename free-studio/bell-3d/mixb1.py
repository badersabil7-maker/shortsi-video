import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;J=json.load(open('t1.json'));D=J['dur'];L=J['lines'];N=int(D*sr);r=np.random.default_rng(3);m=np.zeros(N);t=np.arange(N)/sr
f=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def add(a,s,v):
    i=int(s*sr);a=a[:N-i];m[i:i+len(a)]+=a*v
def bell(d=4,b=196):
    q=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*b*k*q)*np.exp(-q*c) for k,a,c in[(.5,.5,.7),(1,.8,1),(1.19,.5,1.4),(1.5,.3,1.8),(2,.5,2.2),(2.74,.25,3.5),(4.1,.12,6)])
def knock():
    q=np.arange(int(.25*sr))/sr;return np.sin(2*np.pi*95*q)*np.exp(-q*30)+.6*f(r.normal(size=len(q)),300,1500)*np.exp(-q*55)
m+=f(r.normal(size=N),180,650)*(.05+.03*np.sin(t*.9))
m+=(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*73.4*t))*np.interp(t,[0,8,11,16,L[8]['s'],L[10]['s']-.8,L[10]['s']-.2,D],[.03,.045,.07,.04,.08,.09,.015,.08])
for x in(.02,1.15,2.25):add(bell(3.5),x,.3)
for i in range(14):add(knock()[:4000]*.6,0.03+i*.13,.22)
for i,x in enumerate((L[1]['s']+.45,L[1]['s']+.6)):add(knock(),x,.6)
add(knock(),L[1]['s']+1.75,.7)
q=np.arange(int(1.6*sr))/sr;add(sum(np.sin(2*np.pi*b*q*(1+.02*q)) for b in(622,659,698,932))*np.exp(-q*1.8)*np.minimum(1,q*8),L[3]['e']-.35,.08)
q=np.arange(int(1.3*sr))/sr;add(f(r.normal(size=len(q)),250,700)*np.sin(np.pi*q/1.3),L[4]['s'],.3)
c=np.arange(700)/sr;add(np.sin(2*np.pi*1800*c)*np.exp(-c*500),L[6]['s']+.63,.5)
for x in(L[7]['s']+.5,L[7]['s']+1.5):add(bell(2.5),x,.1)
for x in np.arange(L[8]['s'],L[10]['s'],.75):
    q=np.arange(int(.3*sr))/sr;h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,x,.35);add(h,x+.2,.22)
for x in(L[9]['s']+.1,L[9]['s']+1.15):add(bell(3),x,.28)
add(bell(4,123),L[10]['e']+.05,.5)
exec(open('../cues.py').read());cues('bell',1)
v,s0=sf.read('voice1.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.58*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
sf.write('raw1.wav',np.tanh(y*1.1)*.9,sr)
