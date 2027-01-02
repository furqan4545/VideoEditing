"""voice on top, his song 15 LU under it (its drop on "Do it right"), a few soft real sounds at one very low level"""
import numpy as np, subprocess, os
SR=48000; D=25.1; A,C=map(os.path.expanduser,("~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/","~/Music/SFX/cloud/sounds/"))
def load(f,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lufs(x):
    p='/private/tmp/claude-501/s/797654625570/scratchpad/_l.wav'; save(p,x); o=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float([l for l in o.splitlines() if l.strip().startswith('I:')][-1].split()[1])
def save(p,x): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',p],input=x.astype(np.float32).tobytes(),check=True)
def loud(x,w=int(.08*SR)): m=(x**2).mean(1); c=np.cumsum(np.r_[0,m]); return np.sqrt((c[w:]-c[:-w]).max()/w) if len(m)>w else np.sqrt(m.mean()+1e-12)
N=int(D*SR); v=load('../film/audio/voice_v1.wav',0,D); v=np.pad(v,((0,max(0,N-len(v))),(0,0)))[:N]; f=int(.06*SR); v[-f:]*=np.linspace(1,0,f)[:,None]
m=load(A+'Eden Avery - Melting Glass (Royalty Free Music).mp3',93.37,D)[:N]; m[:2400]*=np.linspace(0,1,2400)[:,None]; g=int(.4*SR); m[-g:]*=np.linspace(1,0,g)[:,None]; m*=10**((lufs(v)-15-lufs(m))/20)
page=C+'sonniss-gdc-2024/Mechanical Wave - Cardboard and Paper/PAPRHndl_Large Book Squeak Page Turn_ 01_MWSFX_CDAP.wav'
CUES=[('air',A+'woosh_1.mp3',1.56),('tick',A+'click.mp3',1.99),('tick',A+'enter_sound.mp3',2.32),('tick',A+'click.mp3',2.64),('air',A+'woosh_2.mp3',2.86),('air',page,5.25),('tick',A+'enter_sound.mp3',5.82),('tick',A+'click.mp3',6.02),('air',A+'woosh_1.mp3',6.98),('air',A+'woosh_2.mp3',9.12),('air',A+'woosh_1.mp3',10.96),('tick',A+'click.mp3',11.44),('tick',A+'enter_sound.mp3',13.84),('air',A+'woosh_2.mp3',15.64),('tick',A+'enter_sound.mp3',16.07),('tick',A+'click.mp3',17.38),('tick',A+'enter_sound.mp3',18.26),('air',A+'woosh_1.mp3',18.92),('air',page,19.95),('tick',A+'click.mp3',20.66),('air',A+'woosh_2.mp3',22.10),('tick',A+'enter_sound.mp3',23.72)]
s=np.zeros((N,2),np.float32); ref=loud(v)*10**(-23/20)
for k,p,t in CUES:
    x=load(p); e=np.sqrt(np.convolve((x**2).mean(1),np.ones(960)/960,'same')); pk=int(e.argmax()); a=max(0,pk-int((.42 if k=='air' else .03)*SR)); b=min(len(x),pk+int((.5 if k=='air' else .25)*SR)); x=x[a:b]; pk-=a; r=min(len(x)//3,int(.12*SR) if k=='air' else 96); x[:r]*=np.linspace(0,1,r)[:,None]; q=min(len(x)//3,int(.2*SR)); x[-q:]*=np.linspace(1,0,q)[:,None]
    X=np.fft.rfft(x,axis=0); fr=np.fft.rfftfreq(len(x),1/SR); X*=(1/(1+(160/np.maximum(fr,1))**4))[:,None]; x=np.fft.irfft(X,len(x),axis=0); x*=ref/loud(x); i=int(t*SR)-pk; j=max(0,i); y=x[j-i:][:N-j]; s[j:j+len(y)]+=y
mix=v+m+s; mix*=10**((-14-lufs(mix))/20); save('pre25.wav',mix); subprocess.run(['ffmpeg','-v','error','-y','-i','pre25.wav','-af','alimiter=limit=0.84:level=false','-ar','48000','mix25.wav'],check=True); print('voice %.1f LUFS, song %.1f, sounds %.1f, mix %.1f'%(lufs(v),lufs(m),lufs(s),lufs(load('mix25.wav'))))
