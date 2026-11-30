# how far each effect sticks out of the mix: 'lifts the mix' must stay near 1 dB, peaks within a few dB of each other
import numpy as np,soundfile as sf,json
from scipy.signal import butter,sosfilt
for v,lg in (('stems','v2'),):
    V,sr=sf.read(f'sound/{v}/voice.wav');M,_=sf.read(f'sound/{v}/music.wav');F,_=sf.read(f'sound/{v}/sfx.wav')
    b=V+M;ev=json.load(open('sound/sfx_log.json')) if lg=='v2' else [(e['t'],e['kind']) for e in json.load(open('sound/events.json'))['events']]
    hb=butter(4,[2500,9000],'bp',fs=sr,output='sos');R=[];H=[];PK=[]
    for t,k in ev:
        i=int((t-.12)*sr);j=int((t+.30)*sr);i=max(0,i)
        f=lambda x:10*np.log10((x**2).mean()+1e-12)
        R.append(f(b[i:j]+F[i:j])-f(b[i:j]))
        hop=int(.03*sr);hbm,hbf=sosfilt(hb,b[i:j].mean(1)),sosfilt(hb,F[i:j].mean(1));H.append(max(f(hbf[q:q+hop])-f(hbm[q:q+hop]) for q in range(0,len(hbm)-hop,hop//2)))
        PK.append(20*np.log10(np.abs(F[i:j]).max()+1e-9))
    R,H,PK=map(np.array,(R,H,PK));print(lg,len(ev),'cues | how much each lifts the mix: max %.1f dB mean %.2f | peaks %.1f..%.1f dBFS (spread %.1f) | in its own band vs the mix: median %.1f dB'%(R.max(),R.mean(),PK.min(),PK.max(),PK.max()-PK.min(),np.median(H)))
    if lg=='v2':
        print(' '.join(f'{k}@{t}:{h:.0f}' for (t,k),h in zip(ev,H)))
