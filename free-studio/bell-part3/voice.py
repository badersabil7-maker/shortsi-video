import numpy as np, json, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
L=['The thing in my window had my face.', 'It smiled. And it closed the curtains.', 'Behind me, the bell was getting closer.', 'So I knocked on my own front door.', 'My mother opened it. She looked at me. Then she looked upstairs.', 'She said: Which one of you is my son?', 'And from upstairs, my voice said: I am.', 'She closed the door.', 'Then a cold hand touched my shoulder.', "But it wasn't hunting me. It was warning us.", 'Because in every window, someone was waving.']
G=[.2,.3,.2,.5,.3,.45,.55,.5,.35,.45,2.2]
out=[np.zeros(9600)];t=.4;T=[]
for l,g in zip(L,G):
    a,sr=k.create(l,voice='am_michael',speed=1.06,lang='en-us')
    i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500]
    T.append(dict(text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
x=np.concatenate(out);sf.write('voice.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open('t.json','w'));print(json.dumps(T,indent=0),t)
