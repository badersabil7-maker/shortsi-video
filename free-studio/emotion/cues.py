# emotion layer over the music: heartbeat, silence before a scare, risers, sad and warm chords
S=lambda i:L[i]['s'];E_=lambda i:L[i]['e'];_r=np.random.default_rng(11)
def _q(d):return np.arange(int(d*sr))/sr
def _env(a,b,lo,fd=.25):
    return 1-(1-lo)*np.clip((t-a)/fd,0,1)*np.clip((b-t)/fd,0,1)
def heart(a,b,v=.5):
    x=a
    while x<b:
        q=_q(.3);h=np.sin(2*np.pi*58*q)*np.exp(-q*15)+.35*np.sin(2*np.pi*116*q)*np.exp(-q*22);add(h,x,v);add(h,x+.19,v*.65);x+=.86-.38*(x-a)/max(.1,b-a)
def hush(a,b):m[:]=m*_env(a,b,.04,.09)
def rise(b,d=1.5,v=.2):
    q=_q(d);w=(q/d)**2.2;add((f(_r.normal(size=len(q)),500,4500)*.6+np.sin(2*np.pi*(180*q+170*q*q/d))*.35+np.sin(2*np.pi*(190.5*q+180*q*q/d))*.35)*w,b-d,v)
def hit(x,v=.8):
    q=_q(1.5);add(np.sin(2*np.pi*(36+60*np.exp(-q*10))*q)*np.exp(-q*2.8)+.5*f(_r.normal(size=len(q)),200,1800)*np.exp(-q*9),x,v)
def scare(x,v=.1):
    q=_q(1.3);add(sum(np.sin(2*np.pi*b*q*(1+.015*np.sin(q*38))) for b in(587,622,880,932,1245))*np.exp(-q*2.4)*np.minimum(1,q*40),x,v)
def gasp(x,v=.24):
    q=_q(.5);add((f(_r.normal(size=len(q)),800,1500)+.7*f(_r.normal(size=len(q)),2200,3600))*np.sin(np.pi*(q/.5)**.7)**2,x,v)
def sob(x,v=.2):
    for j in range(3):
        q=_q(.16);add((f(_r.normal(size=len(q)),700,2600)+.25*np.sin(2*np.pi*(330-300*q)*q))*np.sin(np.pi*q/.16),x+j*.2,v*(1-.2*j))
def strings(a,b,ch,v,trem=0):
    q=_q(b-a);e=np.minimum(1,q*1.3)*np.minimum(1,(b-a-q)*2);y=0
    for n in ch:
        for d in(-.7,.6):y=y+sum(np.sin(2*np.pi*((n+d)*h*q)+h*.02*n*np.sin(2*np.pi*5.2*q)/ (n*.02+1))/h**1.7 for h in range(1,6))
    add(y*e*(1+trem*np.sin(2*np.pi*11*q)),a,v/len(ch))
def piano(a,b,notes,v=.17,st=.42):
    x=a;j=0
    while x<b-.2:
        q=_q(1.7);n=notes[j%len(notes)];add(sum(np.sin(2*np.pi*n*h*q)*np.exp(-q*(1.9+h*1.1))/h**1.5 for h in(1,2,3,4)),x,v);x+=st;j+=1
def sad(a,b):m[:]=m*_env(a,b,.3);piano(a,b,(220,330,440,523,494,440,330,262));strings(a,b,(220,262,330),.05)
def warm(a,b):m[:]=m*_env(a,b,.4);piano(a,b,(262,392,523,659,784,659,523,392),.15,.3);strings(a,b,(262,330,392,523),.06)
def tense(a,b):m[:]=m*_env(a,b,.55);strings(a,b,(147,156,220,233),.055,.6)
def cues(st,p):
    e=D
    if st=='bell' and p==1:
        scare(.0,.05);gasp(E_(0));tense(S(2),E_(4));sad(S(5),E_(6)+.3);sob(E_(5)+.1,.1);heart(S(8),E_(9));rise(S(9)+(E_(9)-S(9))*.95,1.6);hush(E_(9)+.05,S(10)+.05);tense(S(10),E_(10));hit(E_(10)+.05);scare(E_(10)+.05)
    if st=='bell' and p==2:
        gasp(.0);tense(S(2),E_(4));heart(S(3),S(5));hush(E_(4)+.75,S(5));hit(L[5]['seg'][1]['s'],.6);scare(L[5]['seg'][1]['e']-.1,.06);gasp(S(6)-.35);sob(E_(6)+.08,.16);tense(S(7),E_(7));rise(S(8)-.12,1.4);hush(S(8)-.12,S(8)+.35);hit(S(8)+.4,.9);scare(S(8)+.4,.11);heart(E_(8),D-.3,.6)
    if st=='bell' and p==3:
        scare(.0,.1);hit(.0,.6);gasp(E_(2)-.05);sob(E_(3)+.05,.18);heart(S(4)-.2,S(5)-.2,.7);tense(S(4),S(5));hush(S(5)-.35,S(5)+.1);strings(S(5),E_(5),(110,117),.05);sad(S(6),E_(6)+.3);sob(E_(6)+.05,.2);hush(E_(6)+.35,S(7)+.1);scare(S(7),.05);sad(S(8),E_(8)+.2);hit(S(9)+1.15,1.1);sob(E_(9)+.15,.2);hush(E_(9)+.7,S(10)+.1);heart(S(10),S(11),.7);gasp(E_(10)+.1,.3);strings(S(11),E_(11),(73,78,110),.09,.4);rise(S(12)+(E_(12)-S(12))*.7,2.0,.25);hit(S(12)+(E_(12)-S(12))*.74,1);scare(S(12)+(E_(12)-S(12))*.74,.12);heart(E_(12),D-.2,.6)
    if st=='rich' and p==1:
        warm(S(1),E_(1));sad(S(2),E_(3)+.2);hit(S(5)-.1,.4);sad(S(6),E_(6)+.3);rise(S(7)+1.1,1.1);tense(S(8),E_(8));hush(E_(8)+.05,S(9)+.05);heart(S(10)-.3,S(11),.6);gasp(E_(10)+.02,.2);hit(S(11),.9);scare(S(11)+.05,.08)
    if st=='rich' and p==2:
        gasp(.05);gasp(1.1,.18);sad(S(2),E_(3)+.3);sob(E_(3)+.02,.12);hit(S(4),.5);rise(S(6)+1.2,1.2);tense(S(8),E_(8)+.2);hush(E_(8)+.02,S(9)-.02);hit(E_(9)-.15,.6);sad(S(10),E_(10)+.2);warm(S(11)-.05,D);sob(E_(10)+.08,.13);sob(E_(11)+.1,.12)
    if st=='rich' and p==3:
        sad(S(1),E_(3)+.3);sob(E_(2)+.02,.13);rise(S(4),1);warm(S(6)-.05,E_(6)+.3);hush(E_(8)+.02,S(9)+.1);tense(S(9),E_(9)+.3);heart(S(9),D-.3,.7);rise(S(10)-.05,1.3,.22);hush(S(10)-.1,S(10)+.05);scare(E_(10)+.1,.1)
    if st=='boss' and p==1:
        hush(0,E_(0));strings(.0,E_(1),(110,117,165),.09,.4);heart(.2,E_(1),.5);gasp(E_(1)+.02);tense(S(4),S(6));heart(S(4),S(6)-.1,.6);rise(S(6),1.6);hush(S(6)-.12,S(6)+.12);tense(S(7),S(9));heart(S(7),S(9)-.3,.5);hush(E_(8)+.02,S(9)-.02);hit(S(9),.9);sad(S(10),E_(10)+.3);gasp(S(10)-.35);sob(E_(10)+.05,.17);hush(S(11)-.2,S(11)+.05);scare(E_(11)+.15,.12)
    if st=='boss' and p==2:
        hush(0,E_(1));tense(0,S(3));heart(0,S(3)+.6,.6);hit(S(1),.8);gasp(E_(2)+.02);hush(S(3)+.5,S(3)+1.2);warm(S(4)-.1,E_(5)+.2);sad(S(6),E_(7)+.4);sob(E_(6)+.05,.2);sob(E_(7)+.1,.1);hush(S(8)-.45,S(8)-.12);sad(S(9),E_(9)+.2);sob(E_(9)+.05,.17);rise(S(10),1.1,.22);hit(S(10),.8);scare(E_(10)+.1,.12)
    if st=='boss' and p==3:
        tense(0,S(2)+.4);scare(0,.06);heart(0,S(1),.6);gasp(E_(0)+.02);rise(S(2)+.75,1.4,.25);hush(E_(2)+.15,S(3)-.05);gasp(S(5)-.3,.2);sob(E_(5)+.05,.2);tense(S(7),S(8));heart(S(7),S(8)-.2,.65);hush(S(8)-.4,S(8)+.05);strings(S(8),E_(8)+.4,(82,87,123),.1,.3);tense(S(9),E_(9));hush(S(10)-.4,S(10)+.02);strings(S(10),D,(73,78,110,147),.09,.5);heart(S(10),D-.3,.7);rise(E_(10)+.6,1.3,.22);scare(E_(10)+.68,.12)

    if st=='gran' and p==1:
        tense(S(6),S(8)-.2);heart(S(7),S(8)-.2,.5);hush(E_(7)+.3,S(8)+.02);strings(S(8)-.05,D,(73,78,110),.07,.4);rise(S(9)-.03,.9,.2);hit(S(9),.7);strings(E_(9),D,(147,156,220),.05,.5)
    if st=='gran' and p==2:
        strings(.0,S(1)-.1,(73,78,110),.07,.4);hush(S(1)-.12,S(1)+.02);hit(S(1)+.05,.5);hit(S(4),.5);sad(S(5),E_(5)+.3);hush(S(7)-.2,S(7)+.15);hush(E_(9)-.75,E_(9)-.5);hit(E_(9)-.5,.4);strings(S(12),D,(73,110,147),.05)
    if st=='gran' and p==3:
        hush(E_(3)+.15,S(4)+.1);sad(S(6),E_(6)+.1);heart(E_(6)-.2,S(7)-.1,.5);hit(S(7),.7);warm(S(8)+.2,E_(9)+.3);hush(S(10)+.75,S(11)+.05);hit(S(10)+.8,.5);strings(S(10)+.9,D,(73,110,147),.05);piano(E_(12)+.45,D,(523,494,440),.2,.38)
    if st=='prin' and p==1:
        hush(E_(6)+.05,S(7)+.12);strings(S(8)-.1,S(12)-.2,(73,78,110),.05,.3);heart(S(10)+.2,S(12)-.5,.42);hush(S(12)-.4,S(12)+.05);strings(E_(12)-.1,D,(110,117,165),.06,.4);hit(E_(12)+.35,.55)
    if st=='prin' and p==2:
        strings(.0,S(1)-.1,(73,78,110),.05,.3);hit(1.98,.45);piano(S(3),S(4),(294,311),.12,.7);hush(S(4)+.1,S(4)+.6);hit(S(4)+1.25,.4);rise(S(10)+.1,2.0,.12);hush(S(10)-.05,S(10)+.25);strings(S(10)+.4,S(11),(147,185,220),.05);heart(S(11),S(12)-.5,.42);hush(S(12)-.55,S(12)+.0);hit(E_(12)+.15,.6);strings(E_(12)+.15,D,(73,110,147),.06)
    if st=='prin' and p==3:
        piano(S(3)+.1,E_(3),(523,494,440,415),.13,.5);hit(S(4)-.02,.35);hush(E_(4)+.05,S(5)+.05);strings(S(5),S(8)-.15,(73,78,110),.05,.3);heart(S(6)+.1,S(8)-.4,.42);hush(S(8)-.45,S(8)-.12);tense(S(8),S(9)+1.2);hush(E_(10)-.75,S(11)+.1);strings(S(11),D,(73,110,147),.05);heart(S(11)+.2,S(12)-.35,.42);hush(S(12)-.3,S(12)+.02);hit(S(12),.7);strings(E_(12)-.1,D,(110,117,165),.05,.4)
