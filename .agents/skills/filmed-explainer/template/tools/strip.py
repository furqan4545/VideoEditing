"""strip.py VIDEO OUT.jpg FPS t0 t1 [t0 t1 ...]: frames of the given ranges side by side, to judge the joins"""
import sys,subprocess,io
from PIL import Image,ImageDraw
v,o,fps=sys.argv[1],sys.argv[2],float(sys.argv[3]); R=list(map(float,sys.argv[4:])); rows=[]
W,H=150,267
for a,b in zip(R[::2],R[1::2]):
    n=int(round((b-a)*fps)); raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',v,'-vf',f'fps={fps},scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; k=len(raw)//(W*H*3)
    rows.append((a,[Image.frombytes('RGB',(W,H),raw[i*W*H*3:(i+1)*W*H*3]) for i in range(k)]))
C=max(len(r[1]) for r in rows); s=Image.new('RGB',(C*W,len(rows)*(H+14)),'white'); d=ImageDraw.Draw(s)
for j,(a,fr) in enumerate(rows):
    for i,f in enumerate(fr): s.paste(f,(i*W,j*(H+14)+14)); d.text((i*W+2,j*(H+14)+1),f'{a+i/fps:.2f}',fill='black')
s.save(o,quality=86)
