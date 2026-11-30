import json,numpy as np,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+"/..")
out={};T=json.load(open('cut/timing.json'))
def med(v,w=2): v=np.array(v);return np.array([np.median(v[max(0,i-w):i+w+1]) for i in range(len(v))])
def smooth(v,s=1.6):
    r=int(4*s);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();return np.convolve(np.pad(v,r,mode='edge'),k,'valid')
for p in T['pieces']:
    E=json.load(open(f"cut/eyes/{p['id']}.json"));idx=[];X=[];Y=[];D=[]
    for k in range(p['frames']):
        f=E.get(f'{k:04d}.jpg') or []
        if f:
            a,b=max(f,key=lambda q:abs(q[1][0]-q[0][0]));d=abs(b[0]-a[0])*1920
            if d<90: continue
            idx.append(k);X.append((a[0]+b[0])/2*1920);Y.append((a[1]+b[1])/2*1080);D.append(d)
    n=p['frames'];kk=np.arange(n)
    x=smooth(np.interp(kk,idx,med(X)));y=smooth(np.interp(kk,idx,med(Y)));d=smooth(np.interp(kk,idx,med(D,4)),4)
    out[p['id']]=[[round(float(a),1),round(float(b),1),round(float(c),1)] for a,b,c in zip(x,y,d)]
    print(p['id'],n,n-len(idx),f"x {x.mean():.0f} [{x.min():.0f},{x.max():.0f}] y {y.mean():.0f} [{y.min():.0f},{y.max():.0f}] d {d.mean():.0f} [{d.min():.0f},{d.max():.0f}]")
json.dump(out,open('cut/eyetrack.json','w'))
