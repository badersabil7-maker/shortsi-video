# finds small channels (under 40 Shorts) with high views, from public YouTube pages (US results)
import re,json,subprocess,urllib.parse,statistics as S,sys,time
from concurrent.futures import ThreadPoolExecutor as X
T0=time.time()
def get(u):return subprocess.run(['curl','-sL','-m','20','-H','Accept-Language: en-US','-H','Cookie: SOCS=CAI; PREF=gl=US&hl=en','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/130',u],capture_output=True,text=True,errors='ignore').stdout
Q={'3D story':['3d animation story shorts','3d animated school story shorts','what if animation story shorts'],'stick figure':['stickman story animation shorts','stick figure what if shorts'],'scary':['scary animated story shorts','horror animation part 1 shorts'],'reddit story':['reddit story shorts','storytime animation shorts'],'facts':['history facts animated shorts','science what if shorts 3d'],'money':['rich vs poor story shorts','business story animated shorts'],'AI animals':['ai cat story shorts','ai animal rescue story shorts'],'object talking':['talking food ai shorts','talking objects health shorts']}
def num(s):
    m=re.match(r'([\d.,]+)\s*([KMB]?)',s.replace(',',''));return float(m[1])*{'':1,'K':1e3,'M':1e6,'B':1e9}[m[2]] if m else 0
def walk(x,k):
    if isinstance(x,dict):
        if k in x:yield x[k]
        for z in x.values():yield from walk(z,k)
    elif isinstance(x,list):
        for z in x:yield from walk(z,k)
def data(u):
    m=re.search(r'var ytInitialData = (\{.*?\});</script>',get(u));return json.loads(m[1]) if m else {}
def shorts(d):
    for y in walk(d,'shortsLockupViewModel'):
        a=y.get('accessibilityText','');m=re.search(r'(.*?),? ([\d.,]+)\s*(thousand|million|billion)? views?',a);v=0;t=a[:90]
        if m:v=float(m[2].replace(',',''))*{None:1,'thousand':1e3,'million':1e6,'billion':1e9}[m[3]];t=m[1][:90]
        yield (y.get('entityId'),v,t)
def find(a):
    n,q=a;o=[];D=[data('https://www.youtube.com/results?gl=US&search_query='+urllib.parse.quote(q+' #shorts'*j)+'&sp='+p) for j in(0,1) for p in('EgIIBA%3D%3D','EgIIAw%3D%3D')]
    for y in (y for d in D for y in walk(d,'videoRenderer')):
        r=(y.get('ownerText') or {}).get('runs',[{}])[0];c=r.get('navigationEndpoint',{}).get('browseEndpoint',{}).get('browseId')
        if c and 'reelWatchEndpoint' in json.dumps(y.get('navigationEndpoint',{})):o.append((c,r['text'],num(y.get('viewCountText',{}).get('simpleText','0'))))
    return n,o
J=[(n,q) for n,l in Q.items() for q in l for _ in [0]];ch={};seen=0
with X(4) as x:
    for n,l in x.map(find,J):
        for c,nm,v in l:
            seen+=1
            if v>=3e4:ch.setdefault('https://www.youtube.com/channel/'+c,(nm,n))
print('Shorts this month:',seen,'channels with 30K+ on one of them:',len(ch))
def chan(u):
    if time.time()-T0>85:return u,None
    return u,list(shorts(data(u+'/shorts')))
out=[];sk=0
with X(5) as x:
    for u,l in x.map(chan,ch):
        if l is None:sk+=1;continue
        v=[a[1] for a in l]
        if 3<=len(l)<40 and S.median(v)>=5e4:out.append((S.median(v),sum(v)/len(v),len(l),ch[u],u,sorted(l,key=lambda s:-s[1])[:3]))
print('skipped for time:',sk)
for md,av,n,(nm,ni),u,top in sorted(out,reverse=True,key=lambda o:o[:3]):print(f'\n[{ni}] {nm} | {n} Shorts | median {int(md):,} | average {int(av):,} | {u}');[print('   ',int(b),c) for _,b,c in top]
