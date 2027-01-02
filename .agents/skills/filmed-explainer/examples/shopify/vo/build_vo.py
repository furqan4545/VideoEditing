# Voice: Ali's five filmed lines (studio finish --camera, 1.10x) + his Drama 3 voice for the middle (1.15x), every pause <= 0.17 s.
# Writes vo_final.wav and face.json (where each filmed line sits, so the picture stays in sync). run: python build_vo.py p1=3 p2=4 p3=2 p4=N
import json,subprocess,sys,numpy as np,soundfile as sf
SR=48000; PK=dict(a.split('=') for a in sys.argv[1:]); GAP=.15; AI=1.15; HIS=1.10
def run(c): subprocess.run(['ffmpeg','-v','error','-y',*c],check=True)
def rms(x,h=480): n=len(x)//h; return 20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
def edges(x,th=-40,lead=.03,tail=.05):
    d=rms(x); on=np.where(d>th)[0]; return max(0,on[0]*480-int(lead*SR)),min(len(x),(on[-1]+1)*480+int(tail*SR))
def tight(x,mx=.17,th=-32):
    d=rms(x); s=d<th; out=[]; i=0; cur=0; n=len(d); cuts=0
    while i<n:
        if s[i]:
            j=i
            while j<n and s[j]: j+=1
            if i>0 and j<n and (j-i)*.01>mx: h=int(mx*SR/2); out.append((cur,i*480+h)); cur=j*480-h; cuts+=1
            i=j
        else: i+=1
    out.append((cur,len(x))); xf=int(.008*SR); seg=[]
    for k,(a,b) in enumerate(out):
        y=x[a:b].copy()
        if k: y[:xf]*=np.linspace(0,1,xf)
        if k<len(out)-1: y[-xf:]*=np.linspace(1,0,xf)
        seg.append(y)
    return np.concatenate(seg),cuts
def fade(x): x=x.copy(); n=int(.006*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
# filmed lines: name, take, source start, source end, source time of face frame 1
FACE=[('h1','6124',1.03,4.90,1.03),('h2','6125',.62,3.25,.15),('c1','6126',.82,3.50,.10),('c2','6126',10.50,13.15,9.95),('c3','6126',19.20,20.98,18.70)]
fp={}
for n,t,a,b,f0 in FACE:
    run(['-ss',f'{a+.005:.4f}','-t',f'{b-a:.4f}','-i',f'../takes/{t}_plus.wav','-af',f'atempo={HIS}','-ar',str(SR),'-ac','1',f'f_{n}.wav'])
    x,_=sf.read(f'f_{n}.wav'); e0,e1=edges(x); fp[n]=(fade(x[e0:e1]),(a-f0)/HIS+e0/SR)     # second value: time inside the face frames where this sound starts
ai=[]
for p in ('p1','p2','p3','p4'):
    x,_=sf.read(f'{p}/final/take{PK[p]}_studio.wav'); x=x if x.ndim==1 else x.mean(1); sf.write('_t.wav',x,SR if _==SR else _)
    run(['-i','_t.wav','-af',f'atempo={AI}','-ar',str(SR),'-ac','1','_u.wav']); y,_=sf.read('_u.wav'); e0,e1=edges(y); y,c=tight(y[e0:e1]); ai.append(fade(y)); print(p,'%.2f s'%(len(y)/SR),c,'pauses capped')
G=np.zeros(int((GAP-.08)*SR)); out=[]; pos=0; T={}
def put(name,x):
    global pos
    if out: out.append(G); pos+=len(G)/SR
    T[name]=round(pos,4); out.append(x); pos+=len(x)/SR
for n in ('h1','h2'): put(n,fp[n][0])
for k,x in enumerate(ai): put(f'p{k+1}',x)
for n in ('c1','c2','c3'): put(n,fp[n][0])
y=np.concatenate(out); sf.write('vo_final.wav',y,SR,subtype='PCM_24')
json.dump({'at':T,'face':{n:{'t':T[n],'inFrames':round(fp[n][1],4),'len':round(len(fp[n][0])/SR,4)} for n in fp},'dur':len(y)/SR},open('face.json','w'),indent=1)
print(open('face.json').read())
