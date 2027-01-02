"""voice on top, one steady song 15 LU under it, a few soft real sounds 23 dB under it, master -14 LUFS.   python sound/mix.py   (voice-clean's Python: numpy)
film.json "sound": {"voice","song","from","gap","fx","cues":[["air"|"tick"|"page",time],...]}. Without cues they are made from the zooms and the parts"""
import json,pathlib,subprocess,tempfile,os,numpy as np
R=pathlib.Path(__file__).resolve().parent.parent; F=json.load(open(R/'film.json')); Q=F.get('sound',{}); SR=48000; D=F['dur']; N=int(D*SR); A=R/'sound'/'lib'; OUT=R/'sound'/'mix.wav'
def load(f,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',str(f),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def save(p,x): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',str(p)],input=x.astype(np.float32).tobytes(),check=True)
def lufs(x):
    p=tempfile.mktemp('.wav'); save(p,x); o=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; os.remove(p); return float([l for l in o.splitlines() if l.strip().startswith('I:')][-1].split()[1])
def loud(x,w=int(.08*SR)): m=(x**2).mean(1); c=np.cumsum(np.r_[0,m]); return np.sqrt((c[w:]-c[:-w]).max()/w) if len(m)>w else np.sqrt(m.mean()+1e-12)
fit=lambda x: np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
v=fit(load(R/Q.get('voice','audio/voice.wav'),0,D)); f=int(.06*SR); v[-f:]*=np.linspace(1,0,f)[:,None]
song=Q.get('song') or next(str(p) for p in A.glob('song*')); song=song if os.path.isabs(song) else str(R/song); m=fit(load(song,Q.get('from',93.37),D)); m[:2400]*=np.linspace(0,1,2400)[:,None]; g=int(.4*SR); m[-g:]*=np.linspace(1,0,g)[:,None]
H=np.arange(0,N,4800); e=np.interp(np.arange(N),H+2400,np.array([np.sqrt((m[max(0,i-72000):i+72000]**2).mean()) for i in H])); m*=np.clip(np.median(e)/np.maximum(e,1e-5),.5,2.2)[:,None]; m*=10**((lufs(v)-Q.get('gap',15)-lufs(m))/20)     # one level all the way through
cues=Q.get('cues')
if not cues:
    cues=[['air',sum(s['leave']['at'])/2] for s in F['scenes'] if s.get('leave')]+[['tick',p['t']+.03] for p in F.get('parts',[])]+([['tick',.05]] if F.get('title') else [])
    if F.get('end'): a=F['end']['at']; cues+=[['air',a+.5],['tick',a+.62],['tick',a+.80],['tick',a+1.52]]
LIB={'air':['woosh_1.mp3','woosh_2.mp3'],'tick':['click.mp3','enter_sound.mp3'],'page':['page.wav']}; cnt={}; s=np.zeros((N,2),np.float32); ref=loud(v)*10**(-Q.get('fx',23)/20)
for k,t in sorted(cues,key=lambda c:c[1]):
    p=LIB[k][cnt.get(k,0)%len(LIB[k])]; cnt[k]=cnt.get(k,0)+1; soft=k!='tick'; x=load(A/p); e=np.sqrt(np.convolve((x**2).mean(1),np.ones(960)/960,'same')); pk=int(e.argmax()); a=max(0,pk-int((.42 if soft else .03)*SR)); b=min(len(x),pk+int((.5 if soft else .25)*SR)); x=x[a:b]; pk-=a; r=min(len(x)//3,int(.12*SR)) if soft else 96; x[:r]*=np.linspace(0,1,r)[:,None]; r=min(len(x)//3,int(.2*SR)); x[-r:]*=np.linspace(1,0,r)[:,None]
    X=np.fft.rfft(x,axis=0); fr=np.fft.rfftfreq(len(x),1/SR); X*=(1/(1+(160/np.maximum(fr,1))**4))[:,None]; x=np.fft.irfft(X,len(x),axis=0); x*=ref/loud(x); i=int(t*SR)-pk; j=max(0,i); y=x[j-i:][:max(0,N-j)]; s[j:j+len(y)]+=y        # low rumble out, its loudest point on the cue
mix=v+m+s; mix*=10**((-14-lufs(mix))/20); save(OUT.with_name('pre.wav'),mix); subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT.with_name('pre.wav')),'-af','alimiter=limit=0.84:level=false','-ar','48000',str(OUT)],check=True); print('voice %.1f LUFS, song %.1f, sounds %.1f (%d), mix %.1f'%(lufs(v),lufs(m),lufs(s),len(cues),lufs(load(OUT))))
