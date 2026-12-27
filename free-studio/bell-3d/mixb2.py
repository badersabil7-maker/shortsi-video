import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;J=json.load(open('t2.json'));D=J['dur'];L=J['lines'];N=int(D*sr);r=np.random.default_rng(3);m=np.zeros(N);t=np.arange(N)/sr
f=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def add(a,s,v):
    i=int(s*sr);a=a[:N-i];m[i:i+len(a)]+=a*v
def bell(d=4,b=196):
    q=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*b*k*q)*np.exp(-q*c) for k,a,c in[(.5,.5,.7),(1,.8,1),(1.19,.5,1.4),(1.5,.3,1.8),(2,.5,2.2),(2.74,.25,3.5),(4.1,.12,6)])
def knock():
    q=np.arange(int(.25*sr))/sr;return np.sin(2*np.pi*95*q)*np.exp(-q*30)+.6*f(r.normal(size=len(q)),300,1500)*np.exp(-q*55)
m+=f(r.normal(size=N),180,650)*(.05+.03*np.sin(t*.9))
m+=(np.sin(2*np.pi*49*t)+.7*np.sin(2*np.pi*51.9*t)+.4*np.sin(2*np.pi*73.4*t))*np.interp(t,[0,6,14,L[7]['s'],L[8]['s'],L[8]['e'],D],[.02,.045,.06,.09,.02,.05,.07])
add(bell(3),0,.3)
for i in range(8):add(knock()[:4000],L[1]['s']+.3+i*.22,.18)
for i in range(6):add(knock()[:6000]*.6,L[3]['s']+.05+i*.55,.3)
for x in[L[4]['e']+.1+d for d in(0,.26,.52)]+[L[5]['seg'][0]['e']+.15+d for d in(0,.26,.52)]:add(knock(),x,.6)
for x in np.arange(L[6]['s']-.26,L[7]['e']+.24,.72):
    q=np.arange(int(.3*sr))/sr;h=np.sin(2*np.pi*55*q)*np.exp(-q*16);add(h,x,.4);add(h,x+.2,.25)
q=np.arange(int(1.6*sr))/sr;add(sum(np.sin(2*np.pi*b*q*(1+.02*q)) for b in(622,659,698,932))*np.exp(-q*1.8)*np.minimum(1,q*8),L[8]['s']+.6,.1)
add(bell(4,123),L[8]['e']+.15,.5);add(knock(),.9,.4);add(knock(),1.5,.4)
exec(open('../cues.py').read());cues('bell',2)
v,s0=sf.read('voice2.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
e=np.convolve(abs(v),np.ones(4800)/4800,'same');y=v+m*(1-.58*np.clip(e*9,0,1));y*=np.minimum(1,(D-t)*4)
sf.write('raw2.wav',np.tanh(y*1.1)*.9,sr)
