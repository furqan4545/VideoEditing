"""a made-up 45 dollar bill: one thought"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np, math
W,H=3000,1275; F='/System/Library/Fonts/Supplemental/'; INK=(44,62,48); G=(52,92,64); rng=np.random.default_rng(7)
base=np.ones((H,W,3))*np.array([224,226,204.]); yy,xx=np.mgrid[0:H,0:W]; base+=(np.sin(xx/170+np.sin(yy/120)*1.3)*3.5)[...,None]; base+=rng.normal(0,3.2,(H,W,1)); im=Image.fromarray(np.clip(base,0,255).astype('uint8'))
L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
def curve(cx,cy,R,r,k,amp,n=5000,w=2,col=150,sx=1,sy=1,ph=0):
    t=np.linspace(0,2*np.pi,n); q=R+r*np.cos(k*t+ph)+amp*np.cos(2*k*t); d.line([tuple(p) for p in np.stack([cx+q*np.cos(t)*sx,cy+q*np.sin(t)*sy],1)],fill=col,width=w)
for i in range(16): curve(W/2,H/2,430+i*9,48,18,14,w=2,col=75,sx=2.55,sy=.88,ph=i*.33)
for cx in (430,W-430):
    for i in range(12): curve(cx,H/2+20,150+i*15,26,14,8,w=2,col=105,ph=i*.45)
for i in range(7): d.rectangle((44+i*9,44+i*9,W-44-i*9,H-44-i*9),outline=(230,120,200,100,180,90,235)[i],width=(7,2,3,2,4,2,5)[i])
for x in range(130,W-120,26): d.ellipse((x-9,100-9,x+9,100+9),outline=150,width=2); d.ellipse((x-9,H-100-9,x+9,H-100+9),outline=150,width=2)
for y in range(150,H-140,26): d.ellipse((100-9,y-9,100+9,y+9),outline=150,width=2); d.ellipse((W-100-9,y-9,W-100+9,y+9),outline=150,width=2)
M=Image.new('L',(W,H),0); ImageDraw.Draw(M).rectangle((112,112,W-112,H-112),fill=255); B_=L.copy(); _d=ImageDraw.Draw(B_); _d.rectangle((112,112,W-112,H-112),fill=0); L=ImageChops.lighter(ImageChops.multiply(L,M),B_) if False else ImageChops.multiply(L,M); d=ImageDraw.Draw(L)
for i in range(7): d.rectangle((44+i*9,44+i*9,W-44-i*9,H-44-i*9),outline=(230,120,200,100,180,90,235)[i],width=(7,2,3,2,4,2,5)[i])
im=Image.composite(Image.new('RGB',(W,H),INK),im,L.point(lambda v:int(v*.72))); d=ImageDraw.Draw(im)
f=lambda n,s,i=0: ImageFont.truetype(F+n,s,index=i)
def T(x,y,s,fo,col,anchor='mm',sp=0):
    if not sp: d.text((x,y),s,font=fo,fill=col,anchor=anchor); return
    w=sum(fo.getlength(c)+sp for c in s)-sp; x-=w/2
    for c in s: d.text((x,y),c,font=fo,fill=col,anchor='lm'); x+=fo.getlength(c)+sp
CX,CY,RX,RY=W/2,H/2-8,300,385
for k,(w,c) in enumerate(((58,INK),(44,(214,218,196)),(34,INK),(24,(226,229,210)),(10,INK))): d.ellipse((CX-RX-w,CY-RY-w,CX+RX+w,CY+RY+w),fill=c)
d.ellipse((CX-RX,CY-RY,CX+RX,CY+RY),fill=(206,212,190))
big=f('Didot.ttc',330,2)
for x in (430,W-430):
    for a,b in ((9,9),(6,6),(3,3)): T(x+a,H/2+20+b,'45',big,(150,168,148))
    T(x,H/2+20,'45',big,INK)
for x,y in ((250,215),(W-250,215),(250,H-215),(W-250,H-215)): d.ellipse((x-98,y-82,x+98,y+82),fill=INK); d.ellipse((x-88,y-72,x+88,y+72),outline=(215,220,198),width=4); T(x,y+3,'45',f('Didot.ttc',118,2),(224,228,208))
T(W/2-760,205,'BANK OF',f('Copperplate.ttc',74,1),INK,sp=10); T(W/2+760,205,'GOOD GIFTS',f('Copperplate.ttc',74,1),INK,sp=8)
d.rounded_rectangle((W/2-470,H-236,W/2+470,H-108),24,fill=INK); d.rounded_rectangle((W/2-458,H-224,W/2+458,H-120),18,outline=(215,220,198),width=4); T(W/2,H-172,'ONE THOUGHT',f('Copperplate.ttc',88,1),(226,230,210),sp=12)
T(W/2-830,H-205,'FORTY-FIVE',f('Copperplate.ttc',78,1),INK,sp=6); T(W/2+830,H-205,'DOLLARS',f('Copperplate.ttc',78,1),INK,sp=10)
for x,y in ((720,330),(W-720,H-335)): T(x,y,'TH 90000002 U',f('Courier New Bold.ttf',62),(38,120,70))
im=im.filter(ImageFilter.GaussianBlur(.7)); im.save('tex/bill.png'); print(im.size,CX/W,CY/H,RX/W,RY/H)
