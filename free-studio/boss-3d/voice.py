import numpy as np, json, soundfile as sf
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
# speaker: voice, speed, pitch
S=dict(N=('am_michael',1.1,1),F=('am_fenrir',.95,.95),G=('am_onyx',.98,.9),E=('am_liam',1.1,1.08),M=('af_heart',.95,1))
P={1:[('N','My father hid a secret from my family for ten years.',.2),('N','And last night, I found out.',.4),('N','He told us he was just a baker.',.25),('N','But every night, at midnight, he left the house.',.25),('N','So I followed him.',.35),('N','In his bakery, he pulled one loaf of bread.',.3),('N','And the wall opened.',.45),('N','Inside, a room full of men in black suits stood up.',.2),('N','And they all said:',.15),('G','Good evening, Boss.',.45),('N','My father. The baker. Was a mafia boss.',.4),('F','Someone followed me here.',1.35)],
2:[('N','Imagine your dad is a secret mafia boss. And he just caught you.',.3),('F','Son? You should not be here.',.4),('N','Then the biggest man walked up to me.',.3),('N','I closed my eyes. And he hugged me.',.25),('G','Little Boss! You have grown!',.35),('N','They all knew my name. My baby photos were on the wall.',.35),('N','I asked: Dad, why did you hide this?',.35),('F','Because ten years ago, I made one enemy.',.45),('N','Then, the red phone rang.',.45),('N','My father picked it up, and he started shaking.',.4),('F','He is inside our house.',1.35)],
3:[('N','Your father\'s worst enemy is in your house. With your mother.',.3),('N','So ten black cars raced through the night.',.3),('N','My father kicked the door open!',.4),('N','But my mother was drinking tea.',.3),('N','And the enemy was washing our dishes.',.3),('E','Please, help me!',.4),('F','Honey, I can explain. I am the boss.',.4),('N','My mother smiled, and put down her cup.',.35),('M','No, my love. You work for me.',.55),('N','And every man in the room bowed. To her.',.4),('M','Now, son. It is your turn.',1.7)]}
for p,L in P.items():
    out=[np.zeros(2400)];t=.1;T=[]
    for w,l,g in L:
        v,s,pt=S[w];a,sr=k.create(l,voice=v,speed=s/pt,lang='en-us')
        if pt!=1:a=resample(a,int(len(a)/pt))
        if w=='G' and l.startswith('Good'):
            for v2,g2,o2 in(('am_michael',.9,700),('am_eric',.95,1500),('am_fenrir',.88,1100)):
                b2,_=k.create(l,voice=v2,speed=s/g2*1.0,lang='en-us');b2=resample(b2,int(len(b2)/g2));b2=resample(b2,len(a));a=a+.6*np.concatenate([np.zeros(o2),b2])[:len(a)]
        i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.13
        T.append(dict(who=w,text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
    x=np.concatenate(out);sf.write(f'voice{p}.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open(f't{p}.json','w'));print(p,round(t,2),[(i,l['s'],l['e']) for i,l in enumerate(T)])
