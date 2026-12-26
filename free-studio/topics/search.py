import re,json,subprocess,urllib.parse,statistics as S
from concurrent.futures import ThreadPoolExecutor as X
def get(u):return subprocess.run(['curl','-s','-m','30','-H','Accept-Language: en-US','-H','Cookie: SOCS=CAI','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/130',u],capture_output=True,text=True).stdout
Q=['rich vs poor animation story shorts','rich kid poor kid 3d animation shorts','my friend is secretly famous animation story','secret celebrity friend animated story shorts','3d animated story shorts part 1','funny 3d animation story shorts','horror story animation shorts','scary 3d animation story shorts']
def num(s):
    m=re.match(r'([\d.,]+)\s*([KMB]?)',s.replace(',',''));return float(m[1])*{'':1,'K':1e3,'M':1e6,'B':1e9}[m[2]] if m else 0
def f(a):
    q,n,sp=a;h=get('https://www.youtube.com/results?search_query='+urllib.parse.quote(q)+sp);m=re.search(r'var ytInitialData = (\{.*?\});</script>',h);o={}
    if not m:return a,o
    def w(x):
        if isinstance(x,dict):
            if 'shortsLockupViewModel' in x:
                y=x['shortsLockupViewModel'];t=y.get('overlayMetadata',{});v=t.get('secondaryText',{}).get('content','');o[y.get('entityId')]=(num(v),t.get('primaryText',{}).get('content','')[:75],'')
            if 'videoRenderer' in x:
                y=x['videoRenderer'];v=y.get('viewCountText',{}).get('simpleText','0');o[y['videoId']]=(num(v),y['title']['runs'][0]['text'][:75],y.get('publishedTimeText',{}).get('simpleText','')+' '+y.get('lengthText',{}).get('simpleText',''))
            for z in x.values():w(z)
        elif isinstance(x,list):
            for z in x:w(z)
    w(json.loads(m[1]));return a,o
J=[(q,'any','') for q in Q]+[(q,'month','&sp=EgIIBA%3D%3D') for q in Q]
with X(4) as x:
    for (q,n,_),o in x.map(f,J):
        v=sorted(o.values(),reverse=True);print(f'\n[{n}] {q}: n={len(v)} median={int(S.median([a for a,_,_ in v])) if v else 0}  >1M: {sum(a>1e6 for a,_,_ in v)}')
        for a in v[:4]:print('   ',int(a[0]),a[1],'|',a[2])
