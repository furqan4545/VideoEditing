#!/usr/bin/env python3
"""ai_studio_voice.py IN OUT [--ref AI_VOICE.wav ...]: the AI Studio finish for every REAL take of Ali's voice (his hard rule, repeated 30 Dec 2026).
AI de-reverb (MelBand-Roformer) -> one linear-phase EQ, 80 Hz to 16 kHz, fitted in 6 rounds so that the FINISHED voice has the tone of his own AI Studio voice
-> chains/tight.txt (expander, de-esser, compressor) -> every s held at the level of the AI voice -> -16 LUFS, mono 48 kHz, no delay.
--ref: more of his AI voice to match, e.g. the clips of the same reel. Run it with ~/.local/share/onetake/.venv/bin/python.
Why: studio_voice.sh --camera removes the room but keeps the tone of the microphone, and enhance.py only lifted 2 kHz and up. A clip-on mic stayed boxy at
500-1000 Hz and thin at the bottom, and next to his AI voice he heard no finish at all (business avatar reel, v1)."""
import subprocess,os,re,shutil,sys,numpy as np,soundfile as sf
from scipy.signal import firwin,firwin2,fftconvolve,resample_poly
import glob,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(HERE+'/../../../..'); A=sys.argv[1:]; REFS=[os.path.abspath(p) for p in A[A.index('--ref')+1:]] if '--ref' in A else []; IN,OUT=os.path.abspath(A[0]),os.path.abspath(A[1]); W=tempfile.mkdtemp(); SR=48000; FF=['ffmpeg','-nostdin','-hide_banner','-v','error','-y']
CH=open(HERE+'/chains/tight.txt').read().strip().replace(',loudnorm=I=-16:TP=-1.5:LRA=11','')
AI=REFS+[REPO+'/downloads/voices/ali-fish-drama3/STANDARD_take3_final_tight.wav']; AI=[p for p in AI if os.path.exists(p)]
B=np.array([80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500]); F=8192; fr=np.fft.rfftfreq(F,1/SR)
def rd(p): x,s=sf.read(p); x=x if x.ndim==1 else x.mean(1); return x if s==SR else resample_poly(x,SR//np.gcd(SR,s),s//np.gcd(SR,s))
def ltas(x):
    P=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,F)[::F//4]*np.hanning(F),axis=1))**2; e=10*np.log10(P.sum(1)+1e-12); P=P[e>e.max()-22].mean(0); return np.array([10*np.log10(P[(fr>=b/2**(1/6))&(fr<b*2**(1/6))].sum()/P.sum()) for b in B])
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
S=firwin(1025,[5000,10000],pass_zero=False,fs=SR); w=np.hanning(576); w/=w.sum(); lv=lambda y: np.sqrt(np.maximum(0,np.convolve(y*y,w,'same')))+1e-9
def vl(x): a=lv(x); return np.percentile(a[a>a.max()*.05],75)
def ess(x): return np.percentile(20*np.log10(lv(fftconvolve(x,S,'same'))/vl(x)),99.3)
def deess(z,top):                                                      # pulls down only the s and t sounds that stand above his AI voice's
    b=fftconvolve(z,S,'same'); g=np.minimum(1,vl(z)*10**(top/20)/lv(b)); q=np.hanning(288); g=np.convolve(np.pad(g,len(q),mode='edge'),q/q.sum(),'same')[len(q):-len(q)]; return z+b*(g-1)
ais=[rd(p) for p in AI]; goal=np.mean([ltas(x) for x in ais],0); ETOP=float(np.mean([ess(x) for x in ais])); VC=os.path.expanduser('~/.local/share/voice-clean'); subprocess.run(FF+['-i',IN,'-ac','1',W+'/m.wav'],check=True); subprocess.run(FF+['-i',W+'/m.wav','-af',f'volume={-22.6-lufs(W+"/m.wav"):.2f}dB','-c:a','pcm_f32le',W+'/in.wav'],check=True)
subprocess.run([VC+'/.venv/bin/audio-separator',W+'/in.wav','-m','dereverb_mel_band_roformer_mono_anvuew.ckpt','--model_file_dir',VC+'/models','--output_dir',W,'--output_format','WAV'],check=True,capture_output=True); d=rd([f for f in glob.glob(W+'/*.wav') if '(noreverb)' in f][0]); show=lambda n,v: print(n.ljust(14),*[f'{z:5.1f}' for z in v]); show('band',B); show('AI Studio goal',goal); RAW=ltas(rd(W+'/in.wav')); show('raw mic',RAW)
smooth=lambda v: np.convolve(np.pad(v,1,mode='edge'),[.25,.5,.25],'valid')
def finish(g,out):
    k=np.concatenate([[0,55],B,[16000,SR/2]]); a=np.concatenate([[-30,-6],g,[g[-1]*.6,-20]]); h=firwin2(8193,k/(SR/2),10**(a/20)); sf.write(W+'/eq.wav',fftconvolve(d,h,'same'),SR,subtype='FLOAT'); subprocess.run(FF+['-i',W+'/eq.wav','-af',f'volume={-22.6-lufs(W+"/eq.wav"):.2f}dB,'+CH,'-ar',str(SR),'-ac','1','-c:a','pcm_f32le',W+'/ch.wav'],check=True)
    y=deess(rd(W+'/ch.wav'),ETOP); sf.write(W+'/ds.wav',y,SR,subtype='FLOAT'); subprocess.run(FF+['-i',W+'/ds.wav','-af',f'volume={-16-lufs(W+"/ds.wav"):.2f}dB,alimiter=limit=0.84:level=false',out],check=True)
    y=rd(out); k=min(len(y),len(d)); from scipy.signal import correlate; i=int(np.argmax(lv(d[:k]))); lo=max(0,i-SR); c=correlate(y[lo:lo+2*SR],d[lo:lo+2*SR],'full',method='fft'); lag=int(np.abs(c).argmax())-len(d[lo:lo+2*SR])+1
    if 0<lag<960: sf.write(out,np.concatenate([y[lag:],np.zeros(lag)]),SR,subtype='PCM_24')                     # the chain is about 5 ms late: put back
    return ltas(rd(out))
g=np.zeros(len(B))
for it in range(6):
    v=finish(g,OUT)
    if it<5: g=np.clip(smooth(g+.8*(goal-v)),-9,11); g[:3]=np.minimum(g[:3],[4,5,4])          # no rumble under his voice
show('new voice',v); show('EQ, dB',g); off=lambda q: round(float(np.sqrt(((q-goal)[2:21]**2).mean())),2); print('distance to his AI Studio voice: raw mic',off(RAW),'dB -> finished',off(v),'dB (good: under 2)')
shutil.rmtree(W)
