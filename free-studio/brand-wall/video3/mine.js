// ================= new channel: the wall with 100 slots
const HK={1:['DAY 3','I NEED YOUR HELP',2.2]};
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
const bubT=mkb('1','COMMENT','YOUR BRAND'),bubT2=mkb('@','TAG A BRAND','NOT A CHANNEL');
const BUB=mesh(PL(1.9,.967),new T.MeshBasicMaterial({map:bubT,transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(BUB);mine.push(BUB);const BU2=mesh(PL(1.9,.967),new T.MeshBasicMaterial({map:bubT2,transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(BU2);mine.push(BU2);
LG.s=['#c8d0ff','#4a3a8a',.95,'#fff0dc',1.9,'#8fb0ff',2.2,'#2b2f78',0,.26,1.1];
const S1=[sx(1),sy(1),WZ+.03],go=(...act)=>{on(WL,'s',...act);sky.visible=false;fB.visible=false;fA.visible=true;[CT,s_you,s_q,tag,sg1,BUB,BU2].forEach(o=>o.visible=false);VG=.36};
const lastT=()=>PT>Z[Z.length-1].s-.12?PT-EN:PT;
const count=(z=0,s=1)=>{const PT=lastT();CT.visible=true;HO.updateMatrixWorld(true);HO.userData.head.getWorldPosition(v3);CT.position.set(v3.x,v3.y+1.42+.02*Math.sin(PT*2.4),v3.z+z);CT.scale.setScalar(s);CT.quaternion.copy(cam.quaternion)};
const slot1=(o,k=1)=>{o.visible=true;o.position.set(...S1);o.scale.setScalar(k);sg1.visible=true;sg1.position.set(S1[0],S1[1],WZ+.25);sg1.material.opacity=.35+.25*Math.sin(PT*7)};
const pop=(u,d=0)=>{const x=cl((u-d)*4);return x<=0?.001:x+Math.sin(x*PI)*.28};
const P={};
const chT=cnv(840,960,(g,w,h)=>{g.fillStyle='#ffffff';g.fillRect(0,0,w,h);g.fillStyle='#8a90b8';g.beginPath();g.arc(420,440,110,0,7);g.fill();g.beginPath();g.ellipse(420,760,210,170,0,PI,0);g.fill();g.fillStyle='#1a1430';g.font='800 150px Poppins';g.textAlign='center';g.textBaseline='middle';g.fillText('CHANNEL',420,160);g.strokeStyle='#e8203c';g.lineWidth=74;g.lineCap='round';g.beginPath();g.moveTo(170,340);g.lineTo(670,850);g.moveTo(670,340);g.lineTo(170,850);g.stroke()});
const ICO=['👟','🍬','🎮'].map((e,j)=>{const o=mesh(PL(.92,.92),new T.MeshBasicMaterial({map:cnv(600,600,(g,w,h)=>{g.fillStyle='#ffffff';g.beginPath();g.roundRect(10,10,w-20,h-20,110);g.fill();g.fillStyle=['#ffe03a','#ffb3d6','#a9e4ff'][j];g.beginPath();g.roundRect(34,34,w-68,h-68,92);g.fill();g.font='360px "Noto Color Emoji"';g.textAlign='center';g.textBaseline='middle';g.fillText(e,w/2,h/2+24)}),transparent:true,toneMapped:false}),0,0,0,{cast:false});sc.add(o);mine.push(o);return o});
// the covered logo he carries
const CD=G(mesh(B(.92,1.04,.05,.05),M('#e8203c',.5)),mesh(PL(.84,.96),bas({map:chT}),0,0,.03,{cast:false}));sc.add(CD);mine.push(CD);
const CD2=G(mesh(B(.92,1.04,.05,.05),M('#e8203c',.5)),mesh(PL(.84,.96),bas({map:txt('I NEED\nA\nBRAND',840,960,'#ffe03a','#1a0a24',212)}),0,0,.03,{cast:false}));sc.add(CD2);mine.push(CD2);
const card=(x,y,z,s=1,r=0,ry=0)=>{CD.visible=true;CD.position.set(x,y,z);CD.scale.setScalar(s);CD.rotation.set(0,ry,r)};
const holdC=a=>HO.userData.arm.forEach((q,j)=>{const s=j?1:-1;q.rotation.set(-a,0,s*.2);q.userData.f.rotation.set(-.25,0,-s*.1)});
const open1=(t,vt)=>{go(HO,CD2);put(HO,0,0,1.5,0);pose(HO,t,{talk:1,vt,sad:.25,eye:1.16,brow:.6});holdC(1.0);card(0,.84+.015*Math.sin(t*3),2.2,.62,.03*Math.sin(t*2.2));view(.12-.05*t,2.0,6.5-.12*t,0,2.12,1.2,39);CD2.visible=true;CD2.position.copy(CD.position);CD2.scale.copy(CD.scale);CD2.rotation.copy(CD.rotation);CD.visible=false;count(0,.8);lit(p1,1.4,2.6,4.4,7,'#ffe0b8')};
P[1]=(t,i,k,u,Z)=>{HO.scale.setScalar(1);CD.visible=CD2.visible=false;ICO.forEach(o=>o.visible=false);
if(i==0)open1(t,t);
else if(i==1){go(HO,CD);put(HO,0,0,1.5,0);pose(HO,t,{talk:1,sad:.35,eye:1.12,brow:.5,hx:.03});holdC(1.0);card(0,.86,2.2,.66,.05*Math.sin(u*9)*Math.exp(-u*1.5));view(.35-.3*k,1.75,6.9-k*.5,0,1.62,1.3,38);lit(p1,1.4,2.4,4.4,7,'#ffe0b8')}
else if(i==2){go(HO);const q=ease((u-.1)*4);put(HO,0,0,1.0,0);pose(HO,t,{talk:1,smile:.2,eye:1.1,brow:mix(.3,.7,q)});HO.userData.arm.forEach((a,j)=>{const s=j?1:-1;a.rotation.set(-.3,0,s*mix(.35,1.15,q));a.userData.f.rotation.set(-.3,0,s*.2)});view(mix(-.7,.5,k),2.35,mix(7.4,8.6,ease(k)),0,2.45,-.3,41);count();lit(p1,1.6,3,4,7,'#ffe0b8')}
else if(i==3){go(HO);put(HO,0,0,1.5,0);pose(HO,t,{talk:1,smile:.5,eye:1.1,brow:.5,ly:u>1.6?.5:0});view(-.1+.2*k,1.95,7.0,0,2.12,1.2,37);const L=Z[3].e-Z[3].s;[.52,.68,.88].forEach((x,j)=>{const b=pop(u,L*x);if(b>.01){ICO[j].visible=true;ICO[j].position.set(.02+(j-1)*.6,2.98+.04*Math.sin(t*3+j),1.5);ICO[j].scale.setScalar(b*.6);ICO[j].rotation.z=(j-1)*-.07}});lit(p1,1.5,2.7,4.4,7,'#ffe0b8')}
else if(i==4){go(HO);put(HO,0,0,1.5,0);pose(HO,t,{talk:1,smile:.7,eye:1.12,brow:.6,hz:.05});arm(HO,1,-.75,.16,-.35,0);const b=pop(u,.35);BU2.visible=true;BU2.position.set(0,3.02+.03*Math.sin(t*3),1.5);BU2.scale.setScalar(b*.8);view(-.25+.2*k,1.95,6.9-k*.4,0,2.1,1.2,37);lit(p1,-1.5,2.7,4.4,7,'#ffe0b8')}
else if(i==5){go();slot1(s_you,1);const d=pop(u,(Z[5].e-Z[5].s)*.8);tag.visible=true;tag.position.set(S1[0]+.02,S1[1]-.02,WZ+.34);tag.scale.setScalar(.6*d);tag.rotation.set(0,0,-.16);view(S1[0]+.12-.06*k,S1[1]-.05,mix(1.4,-.2,ease(k*1.6)),S1[0]+.04,S1[1]-.03,WZ,38);lit(p1,S1[0]+.4,S1[1]+.3,-.9,5,'#ffe8a0')}
else open1(t-EN,t)};
