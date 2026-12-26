import numpy as np, json, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
L=["The bell stopped. And I was still outside.",
"Every door was locked. Every window was dark.",
"Then I saw why they hide.",
"Someone was walking down the street, knocking on every door.",
"Three knocks. Then it listened.",
"At my house, it knocked. And my mother's voice said: He's already inside.",
"But I was out here.",
"So I looked up at my bedroom window.",
"And I waved back at me.",
"The bell only rings twice when someone gets left out.",
"Would you knock?"]
G=[.25,.35,.45,.25,.9,.6,.5,.45,.8,.35,1.3]
out=[np.zeros(9600)];t=.4;T=[]
for l,g in zip(L,G):
    a,sr=k.create(l,voice='am_michael',speed=1.06,lang='en-us')
    i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500]
    T.append(dict(text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
x=np.concatenate(out);sf.write('voice.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open('t.json','w'));print(json.dumps(T,indent=0),t)
