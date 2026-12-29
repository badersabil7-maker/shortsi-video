B=open('../../v3/boss/shots.js').read().split('\n')
i0=next(i for i,l in enumerate(B) if l.startswith('const cross='))
i1=next(i for i,l in enumerate(B) if l.startswith('// ---- feelings'))
top='\n'.join(B[:i0+1]);tail='\n'.join(B[i1:])
a=tail.index('const FEEL=');b=tail.index('// ---- post');tail=tail[:a]+open('feel.js').read()+tail[b:]
import re
tail=re.sub(r"const HOT=/[^\n]*?/i,","const HOT=/your help|day three|channels|only for|shoes|candy|a game|tag a brand|your own|first real|for free/i,",tail)
tail=re.sub(r"COL=\{[^}]*\}","COL={}",tail)
tail=tail.replace('PT=t;meH.visible=false;','PT=t;')
tail=tail.replace('PEOPLE=[ME,BIG,','PEOPLE=[ME,')
tail=tail.replace("const w=l.text.split(' ')","const w=l.text.replace(/one hundred/gi,'100').split(' ')")
assert "'100').split" in tail
c='const c=C2.filter('
hook='''if(t<HK[PN][2]){const h=HK[PN],o=cl((h[2]-t)*5),z=1+.10*Math.exp(-t*9);g.save();g.globalAlpha=o;h.slice(0,2).forEach((s,j)=>{const y=300+j*128;g.save();g.translate(W/2,y);g.rotate(j?-.012:.012);g.scale(z,z);g.font='800 98px Poppins';let w=g.measureText(s).width,f=Math.min(1,900/w);g.scale(f,f);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=26;g.fillStyle=j?'#ffe03a':'#e8203c';g.beginPath();g.roundRect(-w/2-38,-66,w+76,132,24);g.fill();g.shadowColor='transparent';g.fillStyle=j?'#1a0a24':'#fff';g.textAlign='center';g.textBaseline='middle';g.fillText(s,0,8);g.restore()});g.restore()}
'''
assert tail.count(c)==1;tail=tail.replace(c,hook+c)
open('shots.js','w').write(top+'\n'+open('mine.js').read()+'\n'+tail)

# small DAY 2 badge for the whole video, after the big hook
s=open('shots.js').read();c='const c=C2.filter(';assert s.count(c)==1
s=s.replace(c,'''if(t>=HK[PN][2]-.2){const o=cl((t-HK[PN][2]+.2)*5);g.save();g.globalAlpha=o;g.translate(170,165);g.rotate(-.04);g.fillStyle='#e8203c';g.beginPath();g.roundRect(-120,-48,240,96,22);g.fill();g.fillStyle='#fff';g.font='800 62px Poppins';g.textAlign='center';g.textBaseline='middle';g.fillText('DAY 3',0,5);g.restore()}
'''+c);open('shots.js','w').write(s)
