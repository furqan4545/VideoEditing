"""the lit sign: nothing but AD on glowing yellow"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1770,1140; y,x=np.mgrid[:H,:W]; u,v=x/W-.5,y/H-.5; best=None
for i in range(16):
    try: f=ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',1000,index=i)
    except Exception: break
    if f.getname()[1]=='Condensed Black': best=f
best=best or ImageFont.truetype('/System/Library/Fonts/Supplemental/Impact.ttf',1000); print(best.getname())
T=Image.new('L',(2400,1500),0); ImageDraw.Draw(T).text((200,200),'AD',font=best,fill=255); T=T.crop(T.getbbox()); w,h=int(W*.80),int(H*.74); T=T.resize((w,h),Image.LANCZOS); A=Image.new('L',(W,H),0); A.paste(T,((W-w)//2,(H-h)//2)); a=np.asarray(A,float)[...,None]/255
tubes=.90+.10*np.cos((v*3.0)*2*np.pi)**2; fall=1-.55*np.clip(np.hypot(u*1.05,v*1.2)-.22,0,1); g=(tubes*fall)[...,None]; bg=np.array([255,208,0.])*g; ink=np.array([20,12,8.]); edge=np.asarray(A.filter(ImageFilter.GaussianBlur(7)),float)[...,None]/255
P=bg*(1-a)+(ink+np.array([70,36,0.])*(1-edge))*a; e=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y)); P=np.where(((e>34)&(e<46))[...,None],ink+18,P); Image.fromarray(np.clip(P,0,255).astype('uint8')).save('tex/ads_panel.png')
