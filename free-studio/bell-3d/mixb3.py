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
m+=(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*73.4*t))*.06
for i in range(3):add(bell(2.5),L[2]['s']-.1+i*.6,.14+.07*i)
for i in range(9):add(knock(),L[2]['s']+i*.17,.16)
for i in range(11):add(knock(),L[3]['s']-.05+i*.21,.55)
for x in(.55,1.2):
    q=np.arange(int(.5*sr))/sr;add(f(r.normal(size=len(q)),900,3800)*(np.sin(2*np.pi*22*q)>0)*np.sin(np.pi*q/.5),L[4]['s']+x*(L[4]['e']-L[4]['s']),.22)
add(knock(),L[4]['e']+.1,.9)
q=np.arange(int(1.1*sr))/sr;add(np.sin(2*np.pi*(210+60*np.sin(q*7))*q)*np.sin(np.pi*q/1.1)*.5,L[4]['e']+.2,.12)
add(knock(),L[9]['s']+1.15,1.4)
exec(open('../cues.py').read());cues('bell',3)
v,s0=sf.read('voice3.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.58*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
sf.write('raw3.wav',np.tanh(y*1.1)*.9,sr)
