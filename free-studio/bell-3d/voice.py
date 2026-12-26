import numpy as np, json, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('models/k.onnx','models/v.bin')
P={1:[('When you hear this bell, you have ten seconds to hide.',.25),('Lock the doors. Cover the windows.',.25),('And nobody will tell you why.',.35),('One boy looked outside. Just once.',.35),('His house is still empty.',.5),("I asked my mother what's out there.",.25),('She just turned off the light.',.6),("So tonight, when the bell rang, I didn't hide.",.35),('I climbed out of my window, and stood in the street.',.4),('The bell rang. And rang. And then, it stopped.',.7),('And at the end of the street, something rang back.',1.25)],
2:[('Never be outside when the bell stops. I was.',.25),('Every door was locked. Every window was dark.',.3),('Then I saw why they hide.',.35),('Someone was walking down the street, knocking on every door.',.25),('Three knocks. Then it listened.',.9),("At my house, it knocked. And my mother's voice said: He's already inside.",.5),('But I was out here.',.45),('So I looked up at my bedroom window.',.45),('And I waved back at me.',1.5)],
3:[('What if you looked at your window, and saw yourself?',.2),('Mine smiled. And it closed the curtains.',.3),('Behind me, the bell was getting closer.',.2),('So I knocked on my own front door.',.5),('My mother opened it. She looked at me. Then she looked upstairs.',.3),('She said: Which one of you is my son?',.45),('And from upstairs, my voice said: I am.',.55),('She closed the door.',.5),('Then a cold hand touched my shoulder.',.35),("But it wasn't hunting me. It was warning us.",.45),('Because in every window, someone was waving.',1.2)]}
for p,L in P.items():
    out=[np.zeros(2400)];t=.1;T=[]
    for l,g in L:
        a,sr=k.create(l,voice='am_michael',speed=1.06,lang='en-us')
        i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500]
        T.append(dict(text=l,s=round(t,3),e=round(t+len(a)/sr,3)));out+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
    x=np.concatenate(out);sf.write(f'voice{p}.wav',x/abs(x).max()*.85,sr);json.dump(dict(lines=T,dur=round(t,3)),open(f't{p}.json','w'));print(p,round(t,2),[(l['s'],l['e']) for l in T])
