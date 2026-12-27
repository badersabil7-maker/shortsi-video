# acted voices: free Kokoro speech, then WORLD to change pitch, melody, trembling and whisper
import numpy as np, json, sys, soundfile as sf, pyworld as pw
from scipy.signal import fftconvolve
from kokoro_onnx import Kokoro
VOICE=dict(N=('am_michael',1),K=('am_puck',1.2),C=('am_puck',1.2),M=('af_bella',1),MB=('af_heart',.97),B=('am_onyx',.84),F=('am_puck',1.08),V=('am_liam',1.12),D=('am_onyx',.9),A=('af_bella',1),P=('am_fenrir',.95),G=('am_onyx',.88),E=('am_liam',1.1),R=('bf_emma',.9),X=('am_eric',.93),W=('am_fenrir',1.02),S=('am_fenrir',.84),Y=('af_bella',1.2),Z=('am_puck',1.05))
# mood: speed, pitch, melody range, tremble, whisper, loudness, drive
MOOD=dict(
 tell=(1.06,1,1.3,0,0,1,0),   low=(.93,.94,1.15,.004,.25,.82,0),  whisper=(.92,1,1,.004,.85,.72,0),
 fear=(1.14,1.07,1.5,.018,.1,1.02,0), panic=(1.24,1.14,1.6,.02,0,1.3,.5), scream=(1.14,1.26,1.6,.02,0,1.45,1),
 cry=(1.0,1.1,1.55,.04,.12,1.05,.15), sad=(.92,.96,1.3,.016,.15,.88,0), angry=(1.1,1.05,1.65,.006,0,1.3,.7),
 awe=(.97,1.05,1.65,.006,.12,1,0), joy=(1.1,1.1,1.75,0,0,1.12,.1), cold=(.84,.95,.75,0,.1,.95,0), dark=(.86,.9,.9,.004,.15,1,.2),
 mon=(.88,1,1.1,0,0,1.25,.2),
 hero=(1.1,1.04,1.6,0,0,1.15,.2))
k=Kokoro('models/k.onnx','models/v.bin');r=np.random.default_rng(2)
CLEAN=False
# clean voices: the free voice as it is. A child is a light voice played a little faster, nothing else is changed.
NAT=dict(N=('am_michael',1,1.04),K=('am_puck',1.13,.97),V=('am_liam',1.1,.98),Y=('af_heart',1.09,.97),S=('am_onyx',1,.9),Z=('am_puck',1.1,1.0),Y2=('af_bella',1.08,1.0),V2=('am_fenrir',1.1,1.0),M2=('af_nicole',1.06,1.1),M=('af_bella',1,.95),C=('am_puck',1.13,.9),B=('am_onyx',1,.95))
FEELS=dict(tell=(1,1),low=(.95,.93),whisper=(.92,.8),fear=(1.04,1.03),panic=(1.1,1.18),angry=(1.03,1.12),awe=(.96,1),joy=(1.05,1.1),cold=(.92,1),sad=(.93,.92),hero=(1.02,1.14),cry=(.97,1),scream=(1.1,1.22),mon=(.88,1.25),dark=(.92,1))
def clean(w,l,md):
    v,pt,sp0=NAT[w];sp,gn=FEELS[md]
    a,sr=k.create(l,voice=v,speed=sp0*sp/pt**.6,lang='en-us');i=np.where(abs(a)>.008)[0];a=a[max(0,i[0]-700):i[-1]+2400].astype(np.float64)
    if pt!=1:
        from scipy.signal import resample_poly
        a=resample_poly(a,100,round(100*pt))
    y=a/np.sqrt((a[abs(a)>.02*abs(a).max()]**2).mean())*.13*gn
    if w=='S':
        from scipy.signal import butter,sosfilt
        y=sosfilt(butter(3,[320,3300],'band',fs=sr,output='sos'),y)*1.5
    e=min(240,len(y)//4);y[:e]*=np.linspace(0,1,e);y[-900:]*=np.linspace(1,0,900)
    return y,sr
def say(w,l,md):
    if w=='Q':return np.zeros(int(md*24000)),24000
    if CLEAN:return clean(w,l,md)
    v,pt=VOICE[w];sp,ph,rg,tm,wh,gn,dr=MOOD[md]
    a,sr=k.create(l,voice=v,speed=sp,lang='en-us');i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500].astype(np.float64)
    f0,t=pw.harvest(a,sr,f0_floor=60,f0_ceil=500);S=pw.cheaptrick(a,f0,t,sr);ap=pw.d4c(a,f0,t,sr)
    on=f0>0;m=np.exp(np.log(f0[on]).mean());g=np.zeros_like(f0);x=np.log(f0[on]/m)*rg
    # voices rise and break as the feeling grows inside a line
    n=len(f0);wob=np.sin(2*np.pi*6.3*t+r.random()*6)*tm+np.convolve(r.normal(size=n),np.ones(7)/7,'same')*tm*.8
    g[on]=np.clip(m*pt*ph*np.exp(x+wob[on]),60,620)
    fm=1+(pt-1)*.45+(ph-1)*.25
    if abs(fm-1)>.01:
        b=np.arange(S.shape[1]);S=np.array([np.interp(b/fm,b,q) for q in S]).copy(order='C');ap=np.array([np.interp(b/fm,b,q) for q in ap]).copy(order='C')
    y=pw.synthesize(g,S,ap,sr)
    if wh:
        z=pw.synthesize(np.zeros_like(g),S,np.ones_like(ap),sr);q=min(len(y),len(z));z=z[:q];y=y[:q];z*=np.sqrt((y**2).mean()/((z**2).mean()+1e-12));y=y*(1-wh)+z*wh
    y=y/np.sqrt((y[abs(y)>.02*abs(y).max()]**2).mean())*.13
    if dr:y=np.tanh(y*(1+3*dr))/(1+1.6*dr)
    y*=gn
    if tm>.03:y=y*(1+.12*np.sin(2*np.pi*6.3*np.arange(len(y))/sr))
    e=min(300,len(y)//4);y[:e]*=np.linspace(0,1,e);y[-e:]*=np.linspace(1,0,e)
    return y,sr
def run(P,crowd=None,clean=False):
    global CLEAN;CLEAN=clean
    for p,L in P.items():
        out=[np.zeros(2400)];t=.1;T=[]
        for segs,gap in L:
            seg=[];who=segs[0][0];s0=t
            for j,(w,l,md,*pz) in enumerate(segs):
                y,sr=say(w,l,md)
                if w=='G' and l.startswith('Good'):
                    for v2,o in(('F',500),('E',1100),('D',800)):
                        z,_=say(v2,l,'dark');z=np.interp(np.linspace(0,len(z)-1,len(y)),np.arange(len(z)),z);y=y+.5*np.concatenate([np.zeros(o),z])[:len(y)]
                if w=='Z':
                    for v2,o in((('Y',250),('V2',500),('Y2',650)) if CLEAN else (('Y',400),('F',900),('V',650),('K',1300))):
                        z,_=say(v2,l,md);z=np.interp(np.linspace(0,len(z)-1,len(y)),np.arange(len(z)),z);y=y+.55*np.concatenate([np.zeros(o),z])[:len(y)]
                if w in('B','C'):
                    q=np.arange(int(.7*sr))/sr;ir=r.normal(size=len(q))*np.exp(-q*8);y=np.concatenate([y,np.zeros(int(.25*sr))]);wt=fftconvolve(y,ir)[:len(y)];y=y+wt/abs(wt).max()*abs(y).max()*.3
                seg.append(dict(who=w,text=l,s=round(t,3),e=round(t+len(y)/sr,3)));pa=pz[0] if pz else 0
                out+=[y,np.zeros(int(pa*sr))];t+=len(y)/sr+int(pa*sr)/sr
            e=seg[-1]['e'];T.append(dict(who=who,text=' '.join(q['text'] for q in seg),s=round(s0,3),e=e,seg=seg));out.append(np.zeros(int(gap*sr)));t+=int(gap*sr)/sr
        x=np.concatenate(out);sf.write(f'voice{p}.wav',x/abs(x).max()*.95,sr);json.dump(dict(lines=T,dur=round(t,3)),open(f't{p}.json','w'));print(p,round(t,2),[(i,l['who'],l['s'],l['e']) for i,l in enumerate(T)],flush=True)
