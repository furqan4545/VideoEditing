"""Clarity step for his filmed lines whose mic was dull (velodive enhance.py, fitted line by line).
raw take -> -22.6 LUFS -> AI de-reverb (takes/<n>_dry.wav) -> per-line clarity EQ matched to the approved reel 59 voice -> chains/tight.txt -> -16 LUFS
Writes takes/<n>_plus.wav (same length and timing as the raw take). run: enhance_lines.py"""
import subprocess,os,re,glob,shutil,tempfile,numpy as np,soundfile as sf
from scipy.signal import firwin2,fftconvolve,resample_poly
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); SR=48000; FF=['ffmpeg','-nostdin','-hide_banner','-v','error','-y']; VC=os.path.expanduser('~/.local/share/voice-clean'); REPO=os.path.abspath('../../..'); CH=open(REPO+'/.agents/skills/voicestudio/scripts/chains/tight.txt').read().strip(); REF=REPO+'/downloads/reel59/hook/hook_voice.wav'
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def rd(p): x,s=sf.read(p); x=x if x.ndim==1 else x.mean(1); return x if s==SR else resample_poly(x,160,147)
B=np.array([125,250,500,1000,2000,3150,4000,5000,6300,8000,10000,12500]); N=2048; fr=np.fft.rfftfreq(N,1/SR)
def ltas(x):
    P=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,N)[::N//2]*np.hanning(N),axis=1))**2; e=10*np.log10(P.sum(1)+1e-12); P=P[e>e.max()-25].mean(0); return np.array([10*np.log10(P[(fr>=b/2**(1/3))&(fr<b*2**(1/3))].sum()/P.sum()) for b in B])
LINES={'6124':[(1.0,4.95)],'6125':[(.6,3.3)],'6126':[(.8,3.55),(10.5,13.2),(19.15,21.05)]}
ref=ltas(rd(REF)); std=ltas(rd(REPO+'/downloads/voices/ali-fish-drama3/STANDARD_take3_final_tight.wav')); goal=np.where(B>=2000,np.minimum(ref,-19.5),ref); goal[B>=8000]=np.maximum(ref,std-3)[B>=8000]
print('goal'.ljust(16),*[f'{z:6.1f}' for z in goal])
for n,segs in LINES.items():
    dry=f'takes/{n}_dry.wav'
    if not os.path.exists(dry):
        t=tempfile.mkdtemp(); subprocess.run(FF+['-i',f'takes/{n}.wav','-ac','1','-af',f'volume={-22.6-lufs(f"takes/{n}.wav"):.2f}dB','-c:a','pcm_f32le',t+'/in.wav'],check=True)
        subprocess.run([VC+'/.venv/bin/audio-separator',t+'/in.wav','-m','dereverb_mel_band_roformer_mono_anvuew.ckpt','--model_file_dir',VC+'/models','--output_dir',t,'--output_format','WAV'],check=True,capture_output=True); shutil.copy([f for f in glob.glob(t+'/*.wav') if '(noreverb)' in f][0],dry)
    d=rd(dry); out=np.zeros(len(d))
    for a,b in segs:
        seg=d[int(a*SR):int(b*SR)]; g=np.zeros(len(B))
        for it in range(5):
            k=np.concatenate([[0],B,[16000,SR/2]]); h=firwin2(2049,k/(SR/2),10**(np.concatenate([[0],g,[g[-1]*.5,0]])/20)); sf.write('takes/_eq.wav',np.concatenate([np.zeros(4800),fftconvolve(seg,h,'same'),np.zeros(4800)]),SR,subtype='FLOAT')
            subprocess.run(FF+['-i','takes/_eq.wav','-af',CH,'-ar',str(SR),'-ac','1','takes/_ch.wav'],check=True)
            subprocess.run(FF+['-i','takes/_ch.wav','-af',f'volume={-16-lufs("takes/_ch.wav"):.2f}dB,alimiter=limit=0.84:level=false','takes/_o.wav'],check=True)
            y=rd('takes/_o.wav')[4800:4800+len(seg)]; v=ltas(y); print(f'{n} {a:5.2f} pass {it}'.ljust(16),*[f'{z:6.1f}' for z in v])
            if it<4: g=np.clip(g+np.where(B>=2000,.8*(goal-v),0),0,11); g[B==2000]=min(g[B==2000][0],2)
        out[int(a*SR):int(a*SR)+len(y)]=y; print('   EQ dB'.ljust(16),*[f'{z:6.1f}' for z in g])
    sf.write(f'takes/{n}_plus.wav',out,SR,subtype='PCM_24')
for f in ('takes/_eq.wav','takes/_ch.wav','takes/_o.wav'): os.remove(f)
