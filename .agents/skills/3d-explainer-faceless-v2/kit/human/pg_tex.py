"""the old page (art + height) and the blurred restaurant lights; then the outline of the 1900 cover"""
import cv2, numpy as np, json
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
from pg_engrave import noise
F='/System/Library/Fonts/Supplemental/'; K=3; X0,Y0,W,H=-60,-60,1200*3,2040*3; rng=np.random.default_rng(5); P=lambda x,y:((x-X0)*K,(y-Y0)*K)
def page():
    I=Image.new('L',(W,H),0); d=ImageDraw.Draw(I); f=ImageFont.truetype(F+'BigCaslon.ttf',66*K); fs=ImageFont.truetype(F+'BigCaslon.ttf',30*K); BX={}
    def rule(x0,y0,x1,y1,w): a,b=P(x0,y0); c,e=P(x1,y1); d.rectangle((a,b,c,e),outline=255,width=int(w*K))
    rule(72,58,1008,1862,3.2); rule(81,67,999,1853,1.0)
    for x,y in ((90,76),(990,76),(90,1844),(990,1844)):
        a,b=P(x,y); q=5*K; d.polygon([(a,b-q),(a+q,b),(a,b+q),(a-q,b)],fill=255)
    for k,(n,t) in enumerate((('hotels','HOTELS'),('restaurants','RESTAURANTS'),('mechanics','MECHANICS'))):
        y0=122+398*k; a=np.load(f'out/pg_art/{n}.npy'); im=Image.fromarray((a*255).astype('uint8')); x,y=P(140,y0); I.paste(im,(int(x),int(y)))
        sp=9*K; w=sum(f.getlength(c)+sp for c in t)-sp; cx,cy=P(540,y0+343); q=cx-w/2; x0=q
        for c in t: d.text((q,cy),c,font=f,fill=255,anchor='ls' if False else 'lm'); d.text((q+1.2,cy),c,font=f,fill=255,anchor='lm'); q+=f.getlength(c)+sp
        for s in (-1,1):
            a_=cx+s*(w/2+22*K); b_=cx+s*388*K; d.rectangle((min(a_,b_),cy-.7*K,max(a_,b_),cy+.7*K),fill=255); z=4.5*K; d.polygon([(a_,cy-z),(a_+z,cy),(a_,cy+z),(a_-z,cy)],fill=255)
        BX[n]=[140,y0,940,y0+368]
    d.text(P(540,1806),'12',font=fs,fill=255,anchor='mm')
    for s in (-1,1): a,b=P(540+s*58,1806); d.rectangle((min(a,a+s*60*K),b-1.5,max(a,a+s*60*K),b+1.5),fill=255)
    ink=np.asarray(I,np.float32)/255; ink=G(ink,1.0); ink=np.clip((ink-.5+.055*noise(H,W,3.3,31))*2.2+.5,0,1); ink*=np.clip(.93+.05*noise(H,W,26,33)+.035*noise(H,W,240,34),.6,1)
    # old paper: fibres, clouds, a few brown spots, darker towards the edges
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); pap=np.ones((H,W,3),np.float32)*np.array([236,217,174],np.float32); pap+=(noise(H,W,520,1)*4.0+noise(H,W,130,2)*2.2+noise(H,W,9,3)*1.5+noise(H,W,2.5,4)*1.9)[...,None]*np.array([1,1.08,1.3],np.float32)
    fb=Image.new('L',(W,H),0); fd=ImageDraw.Draw(fb)
    for _ in range(5200): x,y=rng.uniform(0,W),rng.uniform(0,H); t=rng.uniform(0,6.28); pts=[(x,y)]; [(pts.append((pts[-1][0]+9*np.cos(t),pts[-1][1]+9*np.sin(t))),t:=t+rng.normal(0,.28)) for _ in range(int(rng.integers(3,13)))]; fd.line(pts,fill=int(rng.integers(60,200)),width=int(rng.integers(1,4)))
    fib=G(np.asarray(fb,np.float32)/255,.9); pap-=(fib*np.where(noise(H,W,60,7)>0,24,-12))[...,None]*np.array([.8,1,1.3],np.float32)
    sp=np.zeros((H//4,W//4),np.float32)
    for _ in range(34): x,y=rng.uniform(0,W/4),rng.uniform(0,H/4); cv2.circle(sp,(int(x),int(y)),int(rng.choice([2,3,4,6,9])),float(rng.uniform(.15,.55)),-1)
    sp=cv2.resize(G(sp,2.2),(W,H)); pap-=sp[...,None]*np.array([26,44,62],np.float32)
    ed=np.minimum(np.minimum((W-210-xx),yy-150),H-150-yy)/(210.); ed=np.exp(-np.clip(ed,0,9)*1.5); pap-=(ed*(1+.25*noise(H,W,90,9)))[...,None]*np.array([20,30,44],np.float32)
    # the other side of the sheet shines through a little
    gh=np.zeros((H,W),np.float32)
    for j in range(40): y=int(P(0,1365+j*0)[1]) if False else 0
    gh=G(ink[:,::-1],9)*.5; pap-=(gh*9)[...,None]
    INK=np.array([30,17,10],np.float32); out=pap+(INK-pap)*(ink*.97)[...,None]; cv2.imwrite('tex/pg_page.png',np.clip(out,0,255).astype(np.uint8)[...,::-1])
    h=.5+.05*noise(H,W,3.2,41)+.045*noise(H,W,8,42)+.05*noise(H,W,34,43)+.16*fib-.26*G(ink,2.2); cv2.imwrite('tex/pg_page_h.png',(np.clip(h,0,1)*65535).astype(np.uint16)); wh=json.load(open('out/pg_art/wheel.json')); k=800/json.load(open('out/pg_art/size.json'))['w'] if False else None
    w0=cv2.imread('out/pg_art/mechanics_lit.png',-1).shape[1]; s=800/w0; json.dump(dict(**BX,wheel=[140+wh['c'][0]*s,122+796+wh['c'][1]*s,wh['r']*s]),open('out/pg_layout.json','w')); cv2.imwrite('out/pg_page_s.jpg',cv2.resize(np.clip(out,0,255).astype(np.uint8)[...,::-1],(1200,2040),interpolation=cv2.INTER_AREA))
def bokeh():
    h=cv2.imread('hdri/warm_restaurant_night.hdr',-1); c=h[660:1240,560:1140]; c=np.minimum(c,24)*np.array([.34,.72,1.0],np.float32); n=1160; c=cv2.resize(c,(n,n),interpolation=cv2.INTER_CUBIC); c=np.maximum(c,0); g=c.max(2,keepdims=True); c=c*np.where(g>6,2.2,1)
    R=33; y,x=np.mgrid[-R-2:R+3,-R-2:R+3]; q=np.hypot(x,y); k=np.clip(R+.5-q,0,1)*(1+.35*(q/R)**4); k/=k.sum(); o=cv2.filter2D(c,-1,k.astype(np.float32),borderType=cv2.BORDER_REFLECT); cv2.imwrite('tex/pg_bokeh.hdr',o.astype(np.float32)); cv2.imwrite('out/pg_bokeh.jpg',(np.clip(o*.5/(1+o*.3),0,1)**(1/2.2)*255).astype(np.uint8))
def cover():
    im=cv2.imread('dl/michelin/guide1900.jpg'); h,w=im.shape[:2]; hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); bg=((hs[...,1]<95)&(hs[...,2]<125)).astype(np.uint8); bg=cv2.copyMakeBorder(bg,1,1,1,1,cv2.BORDER_CONSTANT,value=1); n,l=cv2.connectedComponents(bg); m=(l!=l[0,0]).astype(np.uint8)[1:-1,1:-1]*255; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); m=cv2.erode(cv2.copyMakeBorder(m,4,4,4,4,cv2.BORDER_CONSTANT,value=0),np.ones((5,5),np.uint8))[4:-4,4:-4]; c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea); c=cv2.approxPolyDP(c,1.3,True)[:,0]; json.dump(dict(w=w,h=h,p=c.tolist()),open('tex/pg_cover.json','w')); cv2.imwrite('tex/pg_cover.png',im); print('cover outline',len(c),c.min(0),c.max(0))
if __name__=='__main__':
    import sys
    for n in sys.argv[1:]: globals()[n]()
