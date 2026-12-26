import numpy as np, json, soundfile as sf
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
# speaker: voice, speed, pitch
S=dict(N=('am_michael',1.08,1),F=('am_puck',.98,1.07),V=('am_liam',1.02,1.1),D=('am_onyx',.9,.93),A=('af_bella',1.12,1))
P={1:[('N','Imagine your poorest friend gets into a ten million dollar car.',.2),('N','Mine did. He was my best friend.',.35),('N','Every day, I shared my lunch with him. It was all I had.',.3),('N','He never took off his mask. And he never said why.',.35),('N','Victor, the richest boy in class, threw a coin at us.',.15),('V','Go buy yourselves a life!',.4),('N','My friend just picked it up.',.4),('N','Then, a long black car stopped beside us.',.3),('N','The driver bowed. Not to Victor. To my friend.',.35),('D','Sir. The whole world is looking for you.',.5),('N','And my friend whispered:',.15),('F','Run!',.75)],
2:[('N','You and your best friend are running. From his own driver.',.25),('N','That was us. We hid in the town square.',.25),('N','I asked him: Who are you?',.3),('F','If I tell you, everything will change.',.35),('N','Then Victor found us.',.15),('V','Look! The two beggars!',.4),('N','And the giant screen turned on.',.25),('A','Breaking news! The biggest star in the world is missing!',.35),('N','And the star on that screen had my friend\'s eyes.',.4),('N','Victor dropped his phone.',.35),('N','My friend took off his mask, and said:',.25),('F','I came here to find you.',.9)],
3:[('N','What if a superstar got famous with songs you wrote?',.25),('N','He gave me an old notebook.',.3),('N','My notebook. I lost it three years ago.',.35),('F','Every song I sing, you wrote.',.4),('N','Every hit. Every number one. They were all mine.',.3),('V','That is impossible!',.35),('F','Half of everything I have is yours.',.35),('N','Suddenly, Victor wanted to share his lunch with me.',.35),('N','We got into the long black car, laughing.',.3),('N','Then the doors locked. And the driver turned around.',.4),('D','He was never supposed to find you.',.95)]}
for p,L in P.items():
    out=[np.zeros(2400)];t=.1;T=[]
    for w,l,g in L:
        v,s,pt=S[w];a,sr=k.create(l,voice=v,speed=s/pt,lang='en-us')
        if pt!=1:a=resample(a,int(len(a)/pt))
        i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.13
        T.append(dict(who=w,text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
    x=np.concatenate(out);sf.write(f'voice{p}.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open(f't{p}.json','w'));print(p,round(t,2),[(i,l['s'],l['e']) for i,l in enumerate(T)])
