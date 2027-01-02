"""film.json + the pixel tracks of the scenes -> film/data.js.   python film/build.py [draft]
draft: scenes that are not rendered yet show a test picture (human/out/NAME_t) or a plain card, so zooms and captions can be judged first"""
import json,sys,os,glob,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; draft='draft' in sys.argv; F=json.load(open(R/'film.json')); H=R/'human'
def track(name,key):
    p=H/'out'/f'{name}.json'
    if not p.exists(): return None
    j=json.load(open(p))
    if isinstance(j,dict) and key in j: return j[key]                            # a still: one value
    if not (isinstance(j,dict) and '0' in j and key in j['0']): return None
    return [[round(float(v),2) for v in j[str(i)][key]] for i in range(len(j)) if str(i) in j]
need={}
for s in F['scenes']:
    for k in ('door','enter','patch'):
        v=s.get(k)
        if isinstance(v,str): need.setdefault(s['name'],set()).add((k,v))
for q in F.get('parts',[]):
    if isinstance(q.get('at'),dict): need.setdefault(q['scene'],set()).add((q['at']['track'],q['at']['track']))
N={s['name']:s for s in F['scenes']}
for n,ks in need.items():
    for k,v in ks:
        src,key=(v.split(':') if ':' in v else (N[n].get('clip',n),v)); t=track(src,key)
        if t is None: print('NO TRACK',src,key,'(using the middle of the picture)'); t=[390,660,690,1260] if k!='patch' else [540,960,60,110]
        N[n].setdefault('tracks',{})[k]=t
if draft:
    from PIL import Image,ImageDraw
    F['clips']='../human/draft/'
    for s in F['scenes']:
        if s.get('kind')=='wall': continue
        c=s.get('clip',s['name']); D=H/'draft'/c; D.mkdir(parents=True,exist_ok=True); src={}
        for f in glob.glob(str(H/'out'/f'{c}_t'/'*.jpg'))+glob.glob(str(H/'clips'/c/'*.jpg')):
            b=os.path.basename(f)[:4]
            if b.isdigit(): src[int(b)]=f
        if not src:
            im=Image.new('RGB',(1080,1920),(70,80,100)); d=ImageDraw.Draw(im); d.text((60,60),c,font_size=120,fill='white'); q=s.get('tracks',{}).get('door') or s.get('door')
            if isinstance(q,list): q=q[-1] if isinstance(q[0],list) else q; (d.ellipse((q[0]-q[2],q[1]-q[2],q[0]+q[2],q[1]+q[2]),fill=(230,200,120)) if len(q)==3 else d.rectangle(q,fill=(230,200,120)))
            im.save(D/'card.jpg'); src={1:str(D/'card.jpg')}
        for i in range(1,s.get('frames',1)+1):
            l=D/f'{i:04d}.jpg'
            if l.is_symlink() or l.exists(): l.unlink()
            l.symlink_to(os.path.abspath(src[min(src,key=lambda q:abs(q-i))]))
open(R/'film'/'data.js','w').write('window.FILM='+json.dumps(F,ensure_ascii=False,separators=(',',':'))+';\n'); print('data.js:',len(F['scenes']),'scenes,',F['dur'],'s')
