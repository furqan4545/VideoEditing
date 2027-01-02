"""Cut every line out of the picked takes, take out long pauses, level the lines, join them per film, 1.20x with the pitch kept.
Writes audio/voice_{v1,trial}.wav and film/timing_{v1,trial}.js"""
import json,subprocess,sys,re,difflib,os,numpy as np,soundfile as sf
sys.path.insert(0,'cut'); from lines import *
SR=48000; SPEED=1.20; GAP=0.160; VO='../vo'; PICK=json.load(open('cut/pick.json')); T={k:(p,t) for k,p,t in L}
NUM={'90':'ninety','45':'fortyfive','1900':'nineteenhundred','9':'nine','3':'three','5':'five','going':'gon','gonna':'gonna','ruhlin':'rulan','roolin':'rulan','1000':'athousand','1,000':'athousand'}
def norm(w):
    d=w.strip().startswith('$'); n=re.sub(r"[^a-z0-9]","",w.lower().replace('’',"'")); n=NUM.get(n,n); return n+('dollars' if d else '')
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def env(a,h=240): n=len(a)//h; return 20*np.log10(np.sqrt(np.mean(a[:n*h].reshape(-1,h)**2,1))+1e-7)
CL={}
for part in dict.fromkeys(p for _,p,_ in L):
    keys=[k for k,p,_ in L if p==part]; i=PICK[part]; f=f'{VO}/{part}/final/take{i}_studio.wav'; a=load(f); c=f'{VO}/{part}/words_{i}.json'
    if not os.path.exists(c): open(c,'w').write(subprocess.run(['curl','-s','localhost:3900/v1/audio/transcriptions','-F','file=@'+f,'-F','model=whisper-1','-F','response_format=verbose_json','-F','timestamp_granularities[]=word'],capture_output=True,text=True).stdout)
    W=[]
    for w in json.load(open(c))['words']:
        t=w['word'].strip()
        if W and t.startswith(',') and t[1:2].isdigit(): W[-1]=(W[-1][0]+t,W[-1][1],w['end'])
        else: W.append((t,w['start'],w['end']))
    S=[(w,k) for k in keys for w in T[k][1].split()]; A=''.join(norm(w) for w,_,_ in W); ta=[]
    for w,s,e in W: n=norm(w); ta+=[(s+(e-s)*j/max(1,len(n)),s+(e-s)*(j+1)/max(1,len(n))) for j in range(len(n))]
    B=''.join(norm(w) for w,_ in S); m=[None]*len(B)
    for x,y,n in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        for k in range(n): m[y+k]=ta[x+k]
    w2=[]; pos=0
    for w,k in S:
        n=len(norm(w)); ms=[x for x in m[pos:pos+n] if x]; pos+=n; w2.append([w,ms[0][0] if ms else None,ms[-1][1] if ms else None,k])
    miss=[x[0] for x in w2 if x[1] is None]
    if miss: print(part,'missing',miss)
    for q,x in enumerate(w2):
        if x[1] is None: x[1]=w2[q-1][2]; x[2]=next((y[1] for y in w2[q+1:] if y[1]),x[1]+.2)
    E=env(a); cutpt=[0.0]
    for k1,k2 in zip(keys,keys[1:]):
        e0=[x for x in w2 if x[3]==k1][-1][2]; s1=[x for x in w2 if x[3]==k2][0][1]; lo,hi=int((e0-.06)/.005),int((s1+.06)/.005); hi=max(hi,lo+6); g=min(range(lo,hi),key=lambda z:E[max(0,z-4):z+5].mean()); cutpt.append(g*.005)
    cutpt.append(len(a)/SR)
    for n,k in enumerate(keys):
        s0,s1=cutpt[n],cutpt[n+1]; x=a[int(s0*SR):int(s1*SR)].copy(); e=env(x); q=e<-31.5; cuts=[]; j=0; N=len(e); mx=GAP*SPEED
        while j<N:
            if q[j]:
                b=j
                while b<N and q[b]: b+=1
                s,z=j*.005,b*.005
                if j==0: cuts.append((0,max(0,z-.02)))
                elif b>=N: cuts.append((s+.05,len(x)/SR+1))
                elif z-s>mx: cuts.append((s+mx*.5,z-mx*.5))
                j=b
            else: j+=1
        segs=[]; pr=0.0; LL=len(x)/SR
        for s,z in cuts: segs.append((pr,s)); pr=z
        segs.append((pr,LL)); segs=[(max(0,s),min(LL,z)) for s,z in segs if min(LL,z)-max(0,s)>.005]; XF=int(.005*SR); buf=[]; mp=[]; o=0.0
        for s,z in segs:
            y=x[int(s*SR):int(z*SR)].copy(); r=np.linspace(0,1,XF); y[:XF]*=r; y[-XF:]*=r[::-1]; mp.append((s,z,o)); buf.append(y); o+=len(y)/SR
        y=np.concatenate(buf); r=env(y); lv=10*np.log10(np.mean(10**(r[r>-32]/10))); g=float(np.clip(10**((-17.5-lv)/20),.6,1.7)); y*=g
        def mt(t):
            t-=s0
            for s,z,o in mp:
                if t<s: return o
                if t<=z: return o+t-s
            return len(y)/SR
        CL[k]=(y,[[w,mt(s),mt(e)] for w,s,e,kk in w2 if kk==k])
for name,keys in (('v1',V1),('trial',TRIAL)):
    out=[]; R=[]; t=0.0; pad=np.zeros(int((GAP*SPEED-.07)*SR),np.float32)
    for k in keys:
        y,ws=CL[k]; R+=[[w,(t+s)/SPEED,(t+e)/SPEED,NAMES.get(k,k)] for w,s,e in ws]; out+=[y,pad]; t+=(len(y)+len(pad))/SR
    out[-1]=np.zeros(int(.04*SR),np.float32); y=np.concatenate(out); sf.write(f'cut/raw_{name}.wav',y,SR); D=len(y)/SR/SPEED
    subprocess.run(['rubberband','-3','-F','-D',f'{D:.5f}',f'cut/raw_{name}.wav',f'audio/voice_{name}.wav'],check=True,capture_output=True)
    for i in range(1,len(R)):
        R[i][1]=max(R[i][1],R[i-1][1]+.04); R[i][2]=max(R[i][2],R[i][1]+.05); R[i-1][2]=min(R[i-1][2],R[i][1])
    R=[[w,round(s,3),round(e,3),k] for w,s,e,k in R]; LL={}
    for w,s,e,k in R: LL.setdefault(k,[s,e])[1]=e
    N=int(np.ceil((D+.02)*30)); open(f'film/timing_{name}.js','w').write('window.TIMING='+json.dumps({'fps':30,'dur':round(N/30,4),'words':R,'lines':LL})+';\n')
    open(f'look/words_{name}.txt','w').write('\n'.join(f'{k}: '+' '.join(f'{w}@{s:.2f}' for w,s,e,kk in R if kk==k)+f'  (ends {LL[k][1]:.2f})' for k in LL)+f'\nfilm ends {N/30:.2f}\n')
    print(name,'%.2f s'%D,{k:round(v[0],2) for k,v in LL.items()})
