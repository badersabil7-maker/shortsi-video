import sherpa_onnx as so,soundfile as sf,json,sys,numpy as np
from scipy.signal import resample_poly
d='../asr/sherpa-onnx-whisper-base.en/base.en-'
R=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
n=lambda s:''.join(c for c in s.lower() if c.isalnum() or c==' ').split()
for s in sys.argv[1:]:
    for p in(1,2,3):
        x,sr=sf.read(f'{s}/voice{p}.wav')
        for l in json.load(open(f'{s}/t{p}.json'))['lines']:
            for q in l['seg']:
                a=x[max(0,int((q['s']-.1)*sr)):int((q['e']+.1)*sr)];a=resample_poly(a,2,3);st=R.create_stream();st.accept_waveform(16000,np.concatenate([np.zeros(3000),a,np.zeros(6000)]).astype(np.float32));R.decode_stream(st)
                if n(st.result.text)!=n(q['text']):print(s,p,q['who'],'|',q['text'],'=>',st.result.text)
