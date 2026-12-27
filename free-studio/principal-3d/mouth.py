import soundfile as sf,numpy as np,json
for p in(1,2,3):
    x,sr=sf.read(f'voice{p}.wav');J=json.load(open(f't{p}.json'));N=round(J['dur']*30)+2;o=[];r=[]
    for i in range(N):
        a=int((i/30-.012)*sr);w=x[max(0,a):a+int(.045*sr)];
        if len(w)<200:o.append(0);r.append(0);continue
        o.append(np.sqrt((w**2).mean()));S=abs(np.fft.rfft(w*np.hanning(len(w)),2048));f=np.fft.rfftfreq(2048,1/sr);m=(f>250)&(f<3200);r.append((S[m]*f[m]).sum()/(S[m].sum()+1e-9))
    o=np.array(o);r=np.array(r);n=np.percentile(o[o>.01],88);e=np.clip((o/n-.12)/.88,0,1)**.7
    e=np.array([.2*e[max(0,i-1)]+.6*e[i]+.2*e[min(N-1,i+1)] for i in range(N)])
    v=e>.1;lo,hi=np.percentile(r[v],[15,85]);wd=np.clip((r-lo)/(hi-lo),0,1);wd=np.convolve(wd,[.25,.5,.25],'same')
    for l in J['lines']:
        if l['who']=='Q':e[int(l['s']*30):int(l['e']*30)]=0
    # pauses inside each line
    G=[]
    for l in J['lines']:
        a,b=int(l['s']*30)+3,int(l['e']*30)-3;q=[];s=None
        for i in range(a,b):
            if e[i]<.06:s=i if s is None else s
            else:
                if s is not None and i-s>=4:q.append([round(s/30,2),round(i/30,2)])
                s=None
        G.append(q)
    J['m']=[[round(float(a),3),round(float(b),3)] for a,b in zip(e,wd)];J['gaps']=G;json.dump(J,open(f't{p}.json','w'));print(p,G)
