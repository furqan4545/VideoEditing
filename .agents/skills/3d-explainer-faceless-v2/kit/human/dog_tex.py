"""the sunny park behind the dog (out of focus) and the engraved tag"""
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
h=cv2.imread('hdri/sunny_vondelpark.hdr',-1); cv2.imwrite('out/park.jpg',cv2.resize(np.clip(h/(1+h*.5),0,1)**(1/2.2)*255,(2048,1024),interpolation=cv2.INTER_AREA).astype(np.uint8)); x=int(sys.argv[1]) if len(sys.argv)>1 else 1000
c=h[1060-700:1060+340,x:x+585]; c=np.minimum(c,14); c=cv2.resize(c,(1080,1920),interpolation=cv2.INTER_CUBIC).clip(0); R=30; y,q=np.mgrid[-R-2:R+3,-R-2:R+3]; r=np.hypot(q,y); k=np.clip(R+.5-r,0,1)*(1+.3*(r/R)**4); k/=k.sum(); o=cv2.filter2D(c,-1,k.astype(np.float32),borderType=cv2.BORDER_REFLECT); cv2.imwrite('tex/dog_park.hdr',o.astype(np.float32)); cv2.imwrite('out/dog_park.jpg',cv2.resize(np.clip(o/(1+o*.5),0,1)**(1/2.2)*255,(540,960)).astype(np.uint8))
N=1400; I=Image.new('L',(N,N),0); d=ImageDraw.Draw(I); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Bodoni 72.ttc',365,index=2); t='BELLA'; sp=14; w=sum(f.getlength(a)+sp for a in t)-sp; u=N/2-w/2
for a in t: d.text((u,N/2+6),a,font=f,fill=255,anchor='lm'); u+=f.getlength(a)+sp
m=N/2; d.ellipse((m-610,m-610,m+610,m+610),outline=255,width=12)
for s in (-1,1): [d.ellipse((m+x_-w_,m+s*345-w_,m+x_+w_,m+s*345+w_),fill=255) for x_,w_ in ((0,20),(-75,11),(75,11),(-135,7),(135,7))]
a=np.asarray(I,np.float32)/255; a=G(a,2.0); cv2.imwrite('tex/dog_tag.png',(a*65535).astype(np.uint16))
