"""round name plates for the mugs: cafe_names.png (6 x 5 names, a white enamel plate each) and cafe_sarah.png"""
from PIL import Image,ImageDraw,ImageFont
F='/System/Library/Fonts/Supplemental/Futura.ttc'; N='TOM ANNA LEO EMMA JACK MAYA BEN LUCY OMAR NINA PAUL ROSE MAX ELLA IVAN ZOE ADAM KATE SAM LILY NOAH RUTH DAN AMY HUGO IVY ERIC MIA JOE EVA'.split()
def plate(n,S,ink=(38,30,26),ring=(20,86,104)):
    k=3; s=S*k; i=Image.new('RGB',(s,s),(250,248,243)); d=ImageDraw.Draw(i); w=int(s*.012); m=int(s*.055); d.ellipse((m,m,s-m,s-m),outline=ring,width=w); z=int(s*.30)
    while True:
        f=ImageFont.truetype(F,z,index=2); sp=z*.05; L=sum(f.getlength(c)+sp for c in n)-sp
        if L<s*.70: break
        z-=4
    x=s/2-L/2
    for c in n: d.text((x,s/2),c,font=f,fill=ink,anchor='lm'); x+=f.getlength(c)+sp
    return i.resize((S,S),Image.LANCZOS)
A=Image.new('RGB',(6*320,5*320))
for j,n in enumerate(N): A.paste(plate(n,320),(j%6*320,j//6*320))
A.save('tex/cafe_names.png'); plate('SARAH',1400).save('tex/cafe_sarah.png')
