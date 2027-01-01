// ================= new channel: the wall with 100 slots
const HK={1:['DAY 6','GUESS THE BRAND',3]};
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
const cd=(bg,L,dr)=>cnv(520,960,(g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';if(dr)dr(g);L.forEach(([t,y,z,c])=>{g.fillStyle=c;g.font=`800 ${z}px Poppins`;g.fillText(t,w/2,y)})});
const poly=(g,c,a)=>{g.fillStyle=c;g.beginPath();a.forEach(([x,y],k)=>k?g.lineTo(x,y):g.moveTo(x,y));g.fill()};
const vacD=(g,bad,ok)=>{g.save();g.translate(0,bad||ok?-20:0);g.lineCap='round';g.lineWidth=26;g.strokeStyle='#8a86a8';g.beginPath();g.moveTo(330,330);g.lineTo(250,640);g.stroke();g.lineWidth=34;g.strokeStyle='#1a1430';g.beginPath();g.moveTo(330,330);g.lineTo(375,300);g.stroke();g.fillStyle='#7c4dff';g.beginPath();g.roundRect(185,440,130,210,40);g.fill();g.fillStyle='#c9b8ff';g.beginPath();g.roundRect(208,470,84,120,24);g.fill();g.fillStyle='#ffb020';g.beginPath();g.roundRect(120,650,270,80,30);g.fill();g.fillStyle='#1a1430';[165,345].forEach(x=>{g.beginPath();g.arc(x,735,26,0,7);g.fill()});g.restore();
if(bad){g.lineCap='round';g.lineWidth=44;g.strokeStyle='#e8203c';g.beginPath();g.moveTo(110,330);g.lineTo(410,700);g.moveTo(410,330);g.lineTo(110,700);g.stroke()}
if(ok){g.fillStyle='#1f9e50';g.beginPath();g.arc(385,650,88,0,7);g.fill();g.lineCap='round';g.lineJoin='round';g.lineWidth=26;g.strokeStyle='#ffffff';g.beginPath();g.moveTo(345,652);g.lineTo(375,684);g.lineTo(428,618);g.stroke()}};
const nT=(n)=>cd('#ffffff',[['TRY',230,150,'#1a1430'],[n,500,n.length>4?150:n.length>2?215:300,'#e8203c']]);
const SCR={ask:cd('#ffffff',[['FAILED',130,128,'#1a1430'],['5,000',285,150,'#e8203c'],['TIMES',430,128,'#1a1430'],['?',720,360,'#e8203c']]),vac:cd('#e6ecff',[['A BETTER',100,92,'#1a1430'],['VACUUM',215,98,'#1a1430']],g=>vacD(g)),f1:cd('#ffe9ec',[['TRY 1',130,150,'#1a1430'],['FAILED',850,130,'#e8203c']],g=>vacD(g,1)),f2:cd('#ffe9ec',[['TRY 2',130,150,'#1a1430'],['FAILED',850,130,'#e8203c']],g=>vacD(g,1)),n0:nT('10'),n1:nT('100'),n2:nT('900'),n3:nT('2,000'),n4:nT('4,000'),n5:nT('5,000'),ok:cd('#eafff0',[['IT',110,130,'#1a1430'],['WORKED',235,98,'#1f9e50']],g=>vacD(g,0,1)),q:cd('#ffffff',[['?',500,640,'#e8203c']]),nike:cd('#ffffff',[['IT WAS',380,120,'#1a1430'],['DYSON',570,132,'#e8203c']])};
const pM=new T.MeshBasicMaterial({map:SCR.ask,toneMapped:false}),PH=G(mesh(B(.6,1.08,.07,.06),M('#ffd23a',.4),0,0,0),mesh(PL(.52,.96),pM,0,0,.045,{cast:false}));sc.add(PH);mine.push(PH);
const phoneC=(k,x,y,z,s=1,rz=0,rx=0)=>{pM.map=SCR[k];PH.visible=true;PH.position.set(x,y,z);PH.scale.setScalar(s);PH.rotation.set(rx,0,rz)};
const holdC=a=>HO.userData.arm.forEach((q,j)=>{const s=j?1:-1;q.rotation.set(-a,0,s*.06);q.userData.f.rotation.set(-.2,0,-s*.22)});
const up=(k,sc,rz=0,dx=0)=>{const a=HO.userData.arm[1];a.rotation.set(-.35,0,1.75);a.userData.f.rotation.set(-.1,0,.75);phoneC(k,.46+dx,2.06,1.82,sc,-.06+rz)};
const base=(t,o)=>{go(HO,PH);put(HO,-.42,0,1.3,.1);pose(HO,t,o)};
const open1=(t,vt)=>{base(t,{talk:1,vt,smile:.5,eye:1.16,brow:.7,lx:.25});const q=t<0?0:ease(t/.35);up('ask',mix(.95,1.12,q),.09*Math.sin(t*6)*q);view(.1-.04*t,1.95,6.9-.1*t,0,1.98,1.2,39);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')};
P[1]=(t,i,k,u,Z)=>{HO.scale.setScalar(1);PH.visible=false;
const pu=Math.exp(-u*3)*Math.sin(u*18);
if(i==0)open1(t,t);
else if(i==7){go(HO);put(HO,0,0,1.2,0);pose(HO,t,{talk:1,sad:.75,eye:1,brow:.3});HO.userData.arm.forEach((a,j)=>{const s=j?1:-1;a.rotation.set(-.3,0,s*mix(.3,1.05,ease(u*2)));a.userData.f.rotation.set(-.3,0,s*.2)});view(-.25+.35*k,2.1,mix(7.6,6.7,ease(k)),0,2.2,.2,40);count(0,1+.25*pop(u,.9)*Math.exp(-Math.max(0,u-.9)*1.5));lit(p1,1.6,3,4,6,'#d8dcff')}
else if(i==1){base(t,{talk:1,smile:.3,eye:1.1,brow:.6,lx:.4});up('vac',1.2,.06*pu);view(-.2+.2*k,1.85,6.5-k*.25,0,1.88,1.3,38);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')}
else if(i==2){const h=(Z[2].e-Z[2].s)*.45,b=u>h,x=b?u-h:u;base(t,{talk:1,sad:b?.6:.3,eye:b?.9:1.1,brow:b?.15:.4,hz:b?.08:0,lx:.3});up(b?'f2':'f1',1.2,.09*Math.exp(-x*3)*Math.sin(x*18));view(.1-.15*k,1.85,6.5-k*.25,0,1.88,1.3,38);lit(p1,1.3,2.5,4.4,5.5,'#d0d8ff')}
else if(i==3){const n=Math.min(5,Math.floor(u/((Z[3].e-Z[3].s)*.14)));base(t,{talk:1,eye:1.24,brow:.9,lx:.45});up('n'+n,1.2+.04*Math.sin(u*16)*(n<5),.04*Math.sin(u*22)*(n<5));view(-.1+.15*k,1.85,mix(6.5,6.2,k),0,1.88,1.3,38);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')}
else if(i==4){base(t,{talk:1,smile:.85,eye:1.16,brow:.8,lx:.4});up('ok',1.2,.06*pu);view(.1-.15*k,1.85,6.5-k*.25,0,1.88,1.3,38);lit(p1,1.4,2.6,4.4,7.5,'#ffe8a0')}
else if(i==5||i==6){const b=i==6,q=b?ease(u*3.2):0;go(HO,PH);put(HO,0,0,1.1,0);pose(HO,t,b?{talk:1,smile:.95,eye:1.2,brow:.9}:{talk:1,eye:1.12,brow:.7,ly:.45});HO.userData.arm.forEach((a,j)=>{const s=j?1:-1;a.rotation.set(-.1,0,s*(2.45+(b?.1*Math.sin(u*10+j):0)));a.userData.f.rotation.set(0,0,s*.35)});
const sp=b?1+.22*pop(u,.1)*Math.exp(-u*2):1+.04*Math.sin(u*9);phoneC(b&&q>.5?'nike':'q',0,3.36+(b?0:.03*Math.sin(u*5)),1.2,1.25*sp);PH.rotation.y=b?(q<.5?q*PI:(q-1)*PI):0;view(-.15+.2*k,2.2,b?7.4-k*.3:mix(8,7.4,ease(k)),0,2.35,1,39);lit(p1,1.4,3,4.4,b?8:5.5,b?'#ffe8a0':'#c8d4ff')}
else if(i==8){go(HO);const z=(Z[8].e-Z[8].s)*.52,q=ease((u-z)*4);put(HO,0,.1*Math.abs(Math.sin((u-z)*7))*q,1.4,0);pose(HO,t,{talk:1,smile:mix(.1,.9,q),eye:1.15,brow:mix(.4,.9,q)});HO.userData.arm.forEach((a,j)=>{const s=j?1:-1;a.rotation.set(-.3*(1-q),0,s*mix(.25,2.3,q));a.userData.f.rotation.set(0,0,s*.3*q)});view(.2-.25*k,2.1,mix(7.2,6.5,ease(k)),0,2.15,.4,40);count();lit(p1,1.5,2.8,4.2,7.5,'#ffe0b8')}
else open1(t-EN,t)};
