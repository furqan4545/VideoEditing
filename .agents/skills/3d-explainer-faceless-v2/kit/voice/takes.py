"""Numbers per take: words a second, pitch height, how much it moves, longest pause. python voice/takes.py   (voicestudio's or voice-clean's Python with librosa)"""
import glob,re,sys,numpy as np,librosa
from concurrent.futures import ProcessPoolExecutor
def feat(f):
    y,sr=librosa.load(f,sr=16000); f0,v,_=librosa.pyin(y,fmin=65,fmax=320,sr=sr,frame_length=1024,hop_length=256); q=f0[v&~np.isnan(f0)]; st=12*np.log2(q/np.median(q)); e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; d=20*np.log10(e/e.max()+1e-6)<-34; p=b=0
    for x in d[8:-8]: b=b+1 if x else 0; p=max(p,b)
    return f,len(y)/sr,np.median(q),st.std(),np.percentile(st,95)-np.percentile(st,5),p*256/sr
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(feat,sorted(glob.glob('voice/parts/*/final/*.wav'))): print('%-3s take%s len %5.2f f0 %3.0f move %.2f range %4.1f pause %.2f'%(r[0].split('/')[2],re.search(r'take(\d)',r[0])[1],*r[1:]))
