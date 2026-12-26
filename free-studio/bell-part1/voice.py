import numpy as np, json, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
L=['In this town, when the bell rings, everyone hides.', 'They lock the doors. They cover the windows.', 'And nobody will tell you why.', 'One boy looked outside. Just once.', 'His house is still empty.', "I asked my mother what's out there.", 'She just turned off the light.', "So tonight, when the bell rang, I didn't hide.", 'I climbed out of my window, and stood in the street.', 'The bell rang. And rang. And then, it stopped.', 'And at the end of the street, something rang back.']
G=[.3,.25,.4,.35,.6,.25,.7,.35,.4,.7,1.9]
out=[np.zeros(9600)];t=.4;T=[]
for l,g in zip(L,G):
    a,sr=k.create(l,voice='am_michael',speed=1.06,lang='en-us')
    i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500]
    T.append(dict(text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
x=np.concatenate(out);sf.write('voice.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open('t.json','w'));print(json.dumps(T,indent=0),t)
