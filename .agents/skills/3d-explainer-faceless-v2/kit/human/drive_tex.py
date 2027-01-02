"""the phone screen (own map design, scrolls under a fixed layer) and the engraved plate for drive.py"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import random,math
def F(s,w='Semibold'): f=ImageFont.truetype('/System/Library/Fonts/SFNS.ttf',s); f.set_variation_by_name(w); return f
W,H,MH=1170,2532,4200; rng=random.Random(7); m=Image.new('RGB',(W,MH),(236,232,222)); d=ImageDraw.Draw(m)
VX=[(-60,70),(210,46),(585,120),(930,46),(1190,70)]; HY=[(150,46),(560,60),(1010,120),(1480,46),(1900,60),(2330,46),(2790,92),(3230,46),(3640,60),(4060,46)]
for i in range(len(VX)-1):
    for j in range(len(HY)-1):
        x0,x1,y0,y1=VX[i][0]+VX[i][1]//2+14,VX[i+1][0]-VX[i+1][1]//2-14,HY[j][0]+HY[j][1]//2+14,HY[j+1][0]-HY[j+1][1]//2-14; k=rng.random(); c=(190,221,172) if (i,j) in((3,3),(0,5),(1,1),(3,7)) else (168,209,236) if (i,j) in((0,2),) else (226,221,209); d.rounded_rectangle((x0,y0,x1,y1),26,fill=c)
        if c==(226,221,209):
            for _ in range(5): a=rng.randint(x0+10,max(x0+11,x1-110)); b=rng.randint(y0+10,max(y0+11,y1-120)); d.rounded_rectangle((a,b,min(x1-10,a+rng.randint(60,130)),min(y1-10,b+rng.randint(60,120))),8,fill=(214,208,195))
for x,w in VX: d.rectangle((x-w//2-5,0,x+w//2+5,MH),fill=(205,199,187))
for y,w in HY: d.rectangle((0,y-w//2-5,W,y+w//2+5),fill=(205,199,187))
for x,w in VX: d.rectangle((x-w//2,0,x+w//2,MH),fill=(255,255,255))
for y,w in HY: d.rectangle((0,y-w//2,W,y+w//2),fill=(255,255,255))
R=[(585,MH),(585,1090)]+[(585+80*(1-math.cos(a)),1090-80*math.sin(a)) for a in [i*math.pi/24 for i in range(13)]]+[(W+50,1010)]
for c,w in (((21,82,196),84),((46,125,250),66)):
    d.line(R,fill=c,width=w,joint='curve'); [d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c) for x,y in R]
m.save('tex/drive_map.png')
u=Image.new('RGBA',(W,H),(0,0,0,0)); s=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(s); q.rounded_rectangle((50,168,1120,590),80,fill=(0,0,0,110)); q.rounded_rectangle((50,2070,1120,2470),80,fill=(0,0,0,90)); q.ellipse((435,1510,735,1810),fill=(0,0,0,100)); u=Image.alpha_composite(u,s.filter(ImageFilter.GaussianBlur(26))); d=ImageDraw.Draw(u)
d.rounded_rectangle((50,150,1120,570),80,fill=(14,92,74,255)); A=[(215,490),(215,370),(225,335),(260,322),(345,322)]; d.line(A,fill='white',width=52,joint='curve'); [d.ellipse((x-26,y-26,x+26,y+26),fill='white') for x,y in A]; d.polygon([(335,218),(455,322),(335,426)],fill='white')
d.text((520,190),'0.4 mi',font=F(190,'Bold'),fill='white'); d.text((526,412),'Oak Street',font=F(104),fill=(214,240,230,255))
d.ellipse((440,1500,730,1790),fill='white'); d.ellipse((468,1528,702,1762),fill=(46,125,250,255)); d.polygon([(585,1558),(662,1718),(585,1680),(508,1718)],fill='white')
d.rounded_rectangle((50,2050,1120,2450),80,fill=(255,255,255,255)); d.text((110,2088),'8 min',font=F(200,'Bold'),fill=(16,122,84,255)); d.text((116,2310),'3.1 mi',font=F(104),fill=(95,98,104,255)); d.ellipse((860,2130,1060,2330),fill=(226,60,52,255)); [d.line(l,fill='white',width=26) for l in ((920,2190,1000,2270),(1000,2190,920,2270))]
u.save('tex/drive_ui.png')
# the plate: height picture, letters cut in
PW,PH=2000,500; p=Image.new('L',(PW,PH),255); d=ImageDraw.Draw(p); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Copperplate.ttc',246,index=1)
t="MIKE’S GARAGE"; b=d.textbbox((0,0),t,font=f); k=min(1,1760/(b[2]-b[0])); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Copperplate.ttc',int(246*k),index=1); b=d.textbbox((0,0),t,font=f); d.text(((PW-b[0]-b[2])/2,(PH-b[1]-b[3])/2),t,font=f,fill=0); d.rounded_rectangle((42,42,PW-42,PH-42),44,outline=70,width=9); p.filter(ImageFilter.GaussianBlur(2)).save('tex/drive_plate.png')
S=Image.new('RGB',(1700,1266),'gray'); v=m.crop((0,1000,W,1000+H)).convert('RGBA'); v=Image.alpha_composite(v,u).convert('RGB').resize((585,1266)); S.paste(v,(0,0)); S.paste(p.resize((1000,250)),(640,300)); S.save('out/drive_tex.jpg')
