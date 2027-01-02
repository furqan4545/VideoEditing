"""pictures for the car scene: the red book cover (colour + gold mask) and the painted PNEUS sign"""
import math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1380,2100; rng=np.random.default_rng(4)
m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m); R=lambda a,w:d.rounded_rectangle((a*2,a*2,(W-a)*2,(H-a)*2),radius=26,outline=255,width=w*2)
R(88,16); R(122,5)
for x in (122,W-122):
    for y in (122,H-122): d.ellipse(((x-30)*2,(y-30)*2,(x+30)*2,(y+30)*2),fill=0); d.ellipse(((x-16)*2,(y-16)*2,(x+16)*2,(y+16)*2),fill=255)
cx,cy=W,H                                                                         # a small spoked wheel in the middle
def ring(r,w): d.ellipse((cx-r*2,cy-r*2,cx+r*2,cy+r*2),outline=255,width=w*2)
ring(190,26); ring(152,8)
for k in range(12):
    a=k*math.pi/6; n=(-math.sin(a),math.cos(a)); p=lambda r,w:(cx+2*(r*math.cos(a)+w*n[0]),cy+2*(r*math.sin(a)+w*n[1])); d.polygon([p(36,8),p(150,4.5),p(150,-4.5),p(36,-8)],fill=255)
d.ellipse((cx-92,cy-92,cx+92,cy+92),fill=255); d.ellipse((cx-48,cy-48,cx+48,cy+48),fill=0); d.ellipse((cx-22,cy-22,cx+22,cy+22),fill=255)
m=m.resize((W,H),Image.LANCZOS); M=np.asarray(m,float)/255; wear=np.asarray(Image.fromarray((rng.random((H//6,W//6))*255).astype('uint8')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)),float)/255; M=M*np.clip(1.25-np.clip(wear-.55,0,1)*2.2,.55,1)
y,x=np.mgrid[:H,:W]; weave=.5+.25*np.sin(x*2*math.pi/7)*(.7+.3*np.sin(y/90))+.25*np.sin(y*2*math.pi/7); edge=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/60.; worn=np.clip(1-edge,0,1)**2
red=np.array([114,14,20.])[None,None]*(.80+.22*weave+.10*(wear-.5))[...,None]+worn[...,None]*np.array([34,18,14.]); gold=np.array([222,172,84.])
Image.fromarray(np.clip(red*(1-M[...,None])+gold*M[...,None],0,255).astype('uint8')).save('tex/car_cover.png'); Image.fromarray((M*255).astype('uint8')).save('tex/car_gold.png')
# --- sign
import os,glob
W,H=2600,780; f='/System/Library/Fonts/Supplemental/SuperClarendon.ttc'; f=f if os.path.exists(f) else '/System/Library/Fonts/Supplemental/Rockwell.ttc'; best=None
for i in range(8):
    try: q=ImageFont.truetype(f,520,index=i); best=q if best is None or 'Black' in q.getname()[1] and 'Italic' not in q.getname()[1] else best
    except Exception: break
print(best.getname()); T=Image.new('L',(W,H),0); d=ImageDraw.Draw(T); b=d.textbbox((0,0),'PNEUS',font=best); k=min((W-420)/(b[2]-b[0]),1.25); best=best.font_variant(size=int(520*k)); w=sum(d.textlength(c,font=best)+26 for c in 'PNEUS')-26; b=d.textbbox((0,0),'PNEUS',font=best); x0=(W-w)/2; random.seed(3)
for c in 'PNEUS':
    g=Image.new('L',(W,H),0); ImageDraw.Draw(g).text((x0,(H-(b[3]-b[1]))/2-b[1]+random.uniform(-7,7)),c,font=best,fill=255); g=g.rotate(random.uniform(-.9,.9),center=(x0+150,H/2),resample=Image.BICUBIC); T=Image.fromarray(np.maximum(np.asarray(T),np.asarray(g))); x0+=d.textlength(c,font=best)+26
n=lambda s:np.asarray(Image.fromarray((rng.random((H//s,W//s))*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255
wob=n(40); yy,xx=np.mgrid[:H,:W]; ix=np.clip(xx+(wob-.5)*9,0,W-1).astype(int); A=np.asarray(T,float)[yy,ix]/255; SH=np.roll(np.roll(A,14,1),14,0); wood=np.asarray(Image.open(os.path.expanduser('~/Movies/film3d-assets/tex/brown_planks_08_diff.jpg')).convert('L').resize((W,W)).crop((0,300,W,300+H)),float)/255; wood=wood/wood.mean(); wood=np.clip(wood,.3,1.7)
chip=np.clip((n(5)*.5+n(22)*.5-.70)*7,0,1)*.7; board=np.array([38,66,54.]); cream=np.array([236,218,170.]); och=np.array([150,62,30.]); P=board[None,None]*np.ones((H,W,1)); P=P*(1-SH[...,None])+och*SH[...,None]; P=P*(1-A[...,None])+cream*A[...,None]
e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy)); ln=((e>34)&(e<46))[...,None]; P=np.where(ln,cream*.9,P); raw=np.array([122,96,70.])[None,None]; P=P*(1-chip[...,None])+raw*chip[...,None]; P=P*(.55+.45*wood[...,None]); Image.fromarray(np.clip(P,0,255).astype('uint8')).save('tex/car_sign.png')
