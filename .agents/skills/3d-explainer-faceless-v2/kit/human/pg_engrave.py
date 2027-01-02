"""turns the passes of pg_art.py into wood-engraving pictures (black ink, white paper)"""
import cv2, numpy as np, sys, json
from scipy.ndimage import gaussian_filter as G, map_coordinates
D='out/pg_art/'
def noise(h,w,s,seed):
    r=np.random.default_rng(seed); n=cv2.resize(r.normal(0,1,(int(h/s)+3,int(w/s)+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); return n/n.std()
def engrave(name,out_w,sp=3.5,wheel=None,gamma=1.0,lo=.10,bg=.0,low=1.5):
    rd=lambda k: cv2.imread(f'{D}{name}_{k}.png',-1)[...,:3][...,::-1].astype(np.float32)/65535
    al=cv2.imread(f'{D}{name}_lit.png',-1)[...,3].astype(np.float32)/65535; L=rd('lit').mean(2); ID=rd('id'); N=rd('nor')*2-1; Z=rd('dep')[...,0]
    h0,w0=L.shape; K=out_w/w0*2; W,H=int(w0*K),int(h0*K); U=W/800                # worked at twice the size; U = one pixel of the finished film
    lin=lambda a: cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); nea=lambda a: cv2.resize(a,(W,H),interpolation=cv2.INTER_NEAREST)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cov=nea((al>.5).astype(np.float32)); L=lin(L/np.maximum(al,1e-3)); L=np.clip(L,0,1); loc=G(L,7*U); L=np.clip(L+.55*(L-loc),0,1); ids=nea(ID[...,0]); ang=nea(ID[...,1]); rnd=nea(ID[...,2]); Nz=lin(N); nf=np.clip(-Nz[...,1],0,1)
    dark=np.clip(1-L**gamma,0,1)
    v1,v2,v3=noise(H,W,60*U,1),noise(H,W,16*U,2),noise(H,W,5*U,3)
    sky=cov<.5; cl=np.clip(.34-.16*noise(H,W,95*U,5)-.10*noise(H,W,38*U,8)-.30*(yy/H),0,.34) if bg else np.zeros_like(L); dark=np.where(sky,cl*bg,dark)
    # vignette: the picture fades into the paper with a soft uneven edge
    e=np.minimum(np.minimum(xx,W-xx)/(70*U),np.minimum(yy*1.25,(H-yy)*low)/(44*U)); vg=np.clip(e+.22*v1*.6-.12,0,1); vg=vg*vg*(3-2*vg)
    a=ang*np.pi; c,s=np.cos(a),np.sin(a); bend=(1-nf)*rnd*26*U; P1=(-xx*s+yy*c+bend)/(sp*U)+.10*v2+.16*v1
    if wheel: cx,cy,r=[q*W/w0 for q in (*wheel['c'],wheel['r'])]; t=np.arctan2(yy-cy,xx-cx); q=np.hypot(xx-cx,yy-cy); n=int(2*np.pi*r*.93/(sp*U)); ty=rnd>.97; P1=np.where(ty,t*n/(2*np.pi)+.25*np.sin(q/r*22)*0+.05*v3,P1)
    a2=a+np.radians(58); P2=(-xx*np.sin(a2)+yy*np.cos(a2)+bend*.6)/(sp*1.06*U)+.1*v2
    if wheel: P2=np.where(ty,q/(sp*1.15*U),P2)
    dk=np.clip(dark+.035*v3+.03*v2,0,1)*vg; tri=lambda p: np.abs((p%1)-.5)*2; aa=1.0/(sp*U)*1.6
    w1=np.clip((dk-lo)/(.86-lo),0,1)**.85*.93; w2=np.clip((dk-.56)/.44,0,1)*.72; st=lambda w,p: np.clip((w-tri(p))/aa+.5,0,1)*(w>.03)
    ink=np.maximum(st(w1,P1),st(w2,P2)); ink=np.maximum(ink,np.clip((dk-.93)/.04,0,1))
    # outlines: strong where one thing ends, fine where a surface turns
    def dif(f,d): return np.maximum(np.abs(f-np.roll(f,d,1)).reshape(H,W,-1).max(2),np.abs(f-np.roll(f,d,0)).reshape(H,W,-1).max(2))
    nz=nea(Z)*cov+(1-cov); eid=(dif(ids*cov,1)>3e-4).astype(np.float32); edz=(dif(nz,1)>.012).astype(np.float32); en=(dif(nea(N),1)>.55).astype(np.float32)
    jx,jy=.55*U*v2,.55*U*noise(H,W,14*U,11); wob=lambda m: cv2.remap(m,xx+jx,yy+jy,cv2.INTER_LINEAR)
    thick=lambda m,px: np.clip(G(wob(m),px*U*.42)*px*U*1.05*1.55-.18,0,1)
    line=np.maximum(np.maximum(thick(eid,.62)*.9,thick(edz,1.15)),thick(en,.5)*.8); line*=np.clip(vg*1.25,0,1)*np.clip(1.05+.25*v1*.5,0,1)
    ink=np.maximum(ink*(cov if not bg else 1),line*np.clip(1.15-.0*dk,0,1))
    ink=G(ink,.22*U); ink=np.clip((ink-.5+.07*noise(H,W,1.1*U,21))*2.6+.5,0,1)*np.clip(.94+.05*noise(H,W,7*U,22),0,1)
    return cv2.resize(ink,(W//2,H//2),interpolation=cv2.INTER_AREA)
WH=json.load(open(D+'wheel.json'))
JOBS=dict(hotels=dict(bg=1.0,gamma=.95),restaurants=dict(gamma=.85),mechanics=dict(wheel=WH,gamma=.85,low=4.0))
if __name__=='__main__':
    for n,k in JOBS.items():
        i=engrave(n,2400,**k); np.save(f'{D}{n}.npy',i.astype(np.float32)); cv2.imwrite(f'{D}{n}_eng.png',(255*(1-i*.9)).astype(np.uint8)); print(n,i.shape,round(float(i.mean()),3))
    P=[]
    for n in JOBS: a=cv2.imread(f'{D}{n}_lit.png',-1); al=a[...,3:]/65535; a=(a[...,:3]/65535*al+.9*(1-al))*255; P.append(np.hstack([cv2.resize(a,(1200,468),interpolation=cv2.INTER_AREA),cv2.cvtColor(cv2.resize(cv2.imread(f'{D}{n}_eng.png',0),(1200,468),interpolation=cv2.INTER_AREA),cv2.COLOR_GRAY2BGR)]))
    cv2.imwrite('out/pg_art.jpg',np.vstack(P))
