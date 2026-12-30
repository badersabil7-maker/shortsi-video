// ================= new channel: the wall with 100 slots
const HK={1:['DAY 4','WHO ANSWERED?',2.8]};
const HO=add(person());
// the wall: 10 x 10 slots
const CW=.44,RH=.5,GW=CW*10,GH=RH*10,WY=3.0,WZ=-2.4,sx=n=>-GW/2+CW*(((n-1)%10)+.5),sy=n=>WY+GH/2-RH*(Math.floor((n-1)/10)+.5);
const slots=paid=>cnv(2200,2500,(g,w,h)=>{g.fillStyle='#0d1030';g.fillRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';for(let n=1;n<=100;n++){const x=((n-1)%10)*220,y=Math.floor((n-1)/10)*250,q=g.createLinearGradient(0,y,0,y+250);q.addColorStop(0,'#0a0d28');q.addColorStop(1,'#2a3270');g.fillStyle=q;g.fillRect(x+8,y+8,204,234);if(n==1&&paid)continue;g.fillStyle=paid?'#ffd23a':'#7f8be0';g.font=`800 ${paid?120:92}px Poppins`;g.fillText(paid?'$':String(n),x+110,y+132)}});
const wA=new T.MeshStandardMaterial({map:slots(0),roughness:.6,emissive:'#fff',emissiveIntensity:.35}),wB=new T.MeshStandardMaterial({map:slots(1),roughness:.6,emissive:'#fff',emissiveIntensity:.5});wA.emissiveMap=wA.map;wB.emissiveMap=wB.map;
const WL=new T.Group();const fA=mesh(PL(GW,GH),wA,0,WY,WZ,{cast:false}),fB=mesh(PL(GW,GH),wB,0,WY,WZ+.002,{cast:false});WL.add(fA,fB);
{const fr=M('#e8ecff',.35,{metalness:.35}),gd=m.gold;for(let i=0;i<=10;i++)WL.add(mesh(B(.045,GH+.04,.16,.012),fr,-GW/2+i*CW,WY,WZ+.07),mesh(B(GW+.04,.045,.16,.012),fr,0,WY-GH/2+i*RH,WZ+.07));
for(const s of[-1,1])WL.add(mesh(B(.2,GH+.4,.34,.05),gd,s*(GW/2+.12),WY,WZ+.08),mesh(B(GW+.44,.2,.34,.05),gd,0,WY+s*(GH/2+.12),WZ+.08));
WL.add(wal(20,14,M('#2b2f78',.95),0,7,WZ-.3),flat(20,16,M('#3a2f86',.35,{metalness:.2}),0,0,2));for(const s of[-1,1]){WL.add(wal(14,14,M('#23266a',.95),s*5,7,2,-s*PI/2));for(let i=0;i<3;i++){const b=mesh(cap(.05,2.6),bas({color:['#ff4fa0','#37d8ff','#ffd23a'][i]}),s*(2.95+i*.42),WY-.4+i*.5,WZ+.02,{cast:false}),k=glow(['#ff4fa0','#37d8ff','#ffd23a'][i],3.4,.28);k.position.copy(b.position);k.position.z+=.2;WL.add(b,k)}}}
sc.add(WL);mine.push(HO,WL);
// counter over his head
const ctT=cnv(1000,400,(g,w,h)=>{g.fillStyle='#ffffff';g.beginPath();g.roundRect(0,0,w,h,90);g.fill();g.fillStyle='#14102e';g.beginPath();g.roundRect(24,24,w-48,h-48,72);g.fill();g.font='800 250px Poppins';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#ff4a5e';g.fillText('0',210,216);g.fillStyle='#ffe03a';g.fillText('/100',600,216)});
const CT=mesh(PL(1.25,.5),new T.MeshBasicMaterial({map:ctT,transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(CT);mine.push(CT);
// slot 1 signs and the comment bubble
const sign=(s,bg,fg,w=440,h=500,z=150)=>mesh(PL(CW-.05,RH-.05),bas({map:txt(s,w,h,bg,fg,z),transparent:true}),0,0,0,{cast:false});
const s_you=sign('YOUR\nBRAND\nHERE','#ffe03a','#1a0a24',440,500,112),s_q=sign('?','#ffe03a','#1a0a24',440,500,380),tag=G(mesh(B(.62,.36,.05,.03),M('#e8203c',.5)),mesh(PL(.56,.3),new T.MeshBasicMaterial({map:txt('FREE',560,300,'','#ffffff',200),transparent:true,toneMapped:false}),0,0,.03,{cast:false}));
const sg1=glow('#ffe03a',1.5,.5);[s_you,s_q,tag,sg1].forEach(o=>{sc.add(o);mine.push(o)});
const mkb=(n,A,B)=>cnv(1100,560,(g,w,h)=>{g.fillStyle='#ffffff';g.beginPath();g.roundRect(10,10,w-20,400,80);g.fill();g.beginPath();g.moveTo(480,390);g.lineTo(620,390);g.lineTo(550,545);g.fill();g.fillStyle='#e8203c';g.beginPath();g.arc(170,210,95,0,7);g.fill();g.fillStyle='#fff';g.font='800 120px Poppins';g.textAlign='center';g.textBaseline='middle';g.fillText(n,170,218);g.textAlign='left';g.fillStyle='#1a1430';g.font='800 92px Poppins';g.fillText(A,310,158);g.fillStyle='#e8203c';g.fillText(B,310,268)});
const bubT=mkb('1','COMMENT','YOUR BRAND'),bubT2=mkb('@','TAG A BRAND','YOU LOVE');
const BUB=mesh(PL(1.9,.967),new T.MeshBasicMaterial({map:bubT,transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(BUB);mine.push(BUB);const BU2=mesh(PL(1.9,.967),new T.MeshBasicMaterial({map:bubT2,transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(BU2);mine.push(BU2);
LG.s=['#c8d0ff','#4a3a8a',.95,'#fff0dc',1.9,'#8fb0ff',2.2,'#2b2f78',0,.26,1.1];
const S1=[sx(1),sy(1),WZ+.03],go=(...act)=>{on(WL,'s',...act);sky.visible=false;fB.visible=false;fA.visible=true;[CT,s_you,s_q,tag,sg1,BUB,BU2].forEach(o=>o.visible=false);VG=.36};
const lastT=()=>PT>Z[Z.length-1].s-.12?PT-EN:PT;
const count=(z=0,s=1)=>{const PT=lastT();CT.visible=true;HO.updateMatrixWorld(true);HO.userData.head.getWorldPosition(v3);CT.position.set(v3.x,v3.y+1.42+.02*Math.sin(PT*2.4),v3.z+z);CT.scale.setScalar(s);CT.quaternion.copy(cam.quaternion)};
const slot1=(o,k=1)=>{o.visible=true;o.position.set(...S1);o.scale.setScalar(k);sg1.visible=true;sg1.position.set(S1[0],S1[1],WZ+.25);sg1.material.opacity=.35+.25*Math.sin(PT*7)};
const pop=(u,d=0)=>{const x=cl((u-d)*4);return x<=0?.001:x+Math.sin(x*PI)*.28};
const P={};
// his phone, with a screen for every beat
const scr=(bg,L)=>cnv(520,960,(g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';L.forEach(([t,y,z,c])=>{g.fillStyle=c;g.font=`800 ${z}px Poppins`;g.fillText(t,w/2,y)})});
const box=(g,x,y,w,h,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,40);g.fill()};
const SCR={ask:scr('#1b2a6b',[['SENT',250,120,'#ffffff'],['REPLIES',470,92,'#ffe03a'],['?',710,330,'#ffe03a']]),h1:scr('#1b2a6b',[['1 HOUR',250,110,'#ffffff'],['0',520,330,'#ff4a5e'],['REPLIES',780,92,'#ffe03a']]),h5:scr('#141a40',[['5 HOURS',250,100,'#ffffff'],['0',520,330,'#ff4a5e'],['REPLIES',780,92,'#ffe03a']]),
buzz:cnv(520,960,(g,w,h)=>{g.fillStyle='#1b2a6b';g.fillRect(0,0,w,h);box(g,40,300,440,360,'#ffffff');g.textAlign='center';g.textBaseline='middle';g.fillStyle='#e8203c';g.font='800 118px Poppins';g.fillText('1 NEW',w/2,415);g.fillStyle='#1a1430';g.font='800 86px Poppins';g.fillText('MESSAGE',w/2,560)}),
mom:cnv(520,960,(g,w,h)=>{g.fillStyle='#1b2a6b';g.fillRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';g.fillStyle='#ffffff';g.font='800 150px Poppins';g.fillText('MOM',w/2,190);box(g,30,320,460,430,'#ffffff');g.fillStyle='#1a1430';g.font='800 100px Poppins';['DINNER','IS','READY'].forEach((t,j)=>g.fillText(t,w/2,420+j*118))})};
const pM=new T.MeshBasicMaterial({map:SCR.ask,toneMapped:false}),PH=G(mesh(B(.6,1.08,.07,.06),M('#15151f',.35),0,0,0),mesh(PL(.52,.96),pM,0,0,.045,{cast:false}));sc.add(PH);mine.push(PH);
const phoneC=(k,x,y,z,s=1,rz=0,rx=0)=>{pM.map=SCR[k];PH.visible=true;PH.position.set(x,y,z);PH.scale.setScalar(s);PH.rotation.set(rx,0,rz)};
const holdC=a=>HO.userData.arm.forEach((q,j)=>{const s=j?1:-1;q.rotation.set(-a,0,s*.06);q.userData.f.rotation.set(-.2,0,-s*.22)});
const up=(k,sc,rz=0,dx=0)=>{const a=HO.userData.arm[1];a.rotation.set(-.35,0,1.75);a.userData.f.rotation.set(-.1,0,.75);phoneC(k,.46+dx,2.06,1.82,sc,-.06+rz)};
const base=(t,o)=>{go(HO,PH);put(HO,-.42,0,1.3,.1);pose(HO,t,o)};
const open1=(t,vt)=>{base(t,{talk:1,vt,smile:.5,eye:1.16,brow:.7,lx:.25});const q=t<0?0:ease(t/.35);up('ask',mix(.95,1.12,q),.09*Math.sin(t*6)*q);view(.1-.04*t,1.95,6.9-.1*t,0,1.98,1.2,39);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')};
P[1]=(t,i,k,u,Z)=>{HO.scale.setScalar(1);PH.visible=false;
if(i==0)open1(t,t);
else if(i==1){const d=.5+.5*Math.sin(u*4.2-1.2);base(t,{talk:1,eye:1.08,brow:.4,lx:.9*d,hy:.22*d});up('ask',1.12);view(-.25+.25*k,1.9,6.6-k*.4,0,1.9,1.3,38);lit(p1,-1.4,2.6,4.4,7,'#ffe0b8')}
else if(i==2||i==3){const b=i==3;base(t,{talk:1,sad:b?.75:.15,eye:b?.8:1.1,brow:b?.1:.5,hz:b?.09:0,lx:.3});up(b?'h5':'h1',1.2,.05*Math.exp(-u*3)*Math.sin(u*20));view(.1-.15*k,1.8,6.4-k*.35,0,1.85,1.4,38);lit(p1,1.3,2.5,4.4,b?4.5:7,b?'#b8c8ff':'#ffe0b8')}
else if(i==4){const z=u>.75?Math.sin(u*70)*Math.max(0,1-(u-.75)*.55):0;base(t,{talk:1,smile:.8,eye:1.24,brow:.9,lx:.5});up(u>.75?'buzz':'h5',1.2,.05*z,.02*z);view(.15-.1*k,1.9,mix(6.7,6.15,ease(k)),-.03,1.92,1.3,38);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')}
else if(i==5){const q=ease((u-.9)*4);base(t,{talk:1,eye:mix(1.1,.72,q),brow:mix(.5,-.1,q),sad:.3*q,lx:.4*(1-q)});up('mom',1.2);view(-.1+.1*k,1.8,6.3-k*.2,-.02,1.88,1.4,38);lit(p1,1.3,2.5,4.4,7,'#ffe0b8')}
else if(i==6){go(HO);const z=(Z[6].e-Z[6].s)*.72,q=ease((u-z)*5);put(HO,0,0,1.2,0);pose(HO,t,{talk:1,sad:.75*q,eye:1.1,brow:.6});HO.userData.arm.forEach((a,j)=>{const s=j?1:-1;a.rotation.set(-.3,0,s*mix(.35,1.1,q));a.userData.f.rotation.set(-.3,0,s*.2)});view(-.3+.4*k,2.1,mix(8.2,6.6,ease(k)),0,2.2,.2,40);count(0,1+.3*pop(u,z+.05)*Math.exp(-Math.max(0,u-z)*1.5));lit(p1,1.6,3,4,7,'#ffe0b8')}
else if(i==7){go();slot1(s_you,1);const d=pop(u,(Z[7].e-Z[7].s)*.82);tag.visible=true;tag.position.set(S1[0]+.02,S1[1]-.02,WZ+.34);tag.scale.setScalar(.6*d);tag.rotation.set(0,0,-.16);view(S1[0]+.12-.06*k,S1[1]-.05,mix(1.4,-.2,ease(k*1.6)),S1[0]+.04,S1[1]-.03,WZ,38);lit(p1,S1[0]+.4,S1[1]+.3,-.9,5,'#ffe8a0')}
else open1(t-EN,t)};
