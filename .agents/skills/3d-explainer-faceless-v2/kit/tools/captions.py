"""words.json -> the captions in film.json: 1 to 4 words, at most 26 letters, new one after a comma or full stop, one yellow key word each. Read them once and move the <b> where it belongs"""
import json,re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; W=json.load(open(R/'words.json'))['words']; F=json.load(open(R/'film.json')); SMALL=set("because why how these those then than now here there more most just only a an the and or but of to in on at for with is are was it its it's you your they them their he she his her this that have has do does be will who what when if so as by from up we our i not no they'll you'll".split()); C=[]; cur=[]
def flush():
    global cur
    if not cur: return
    ws=[w[0] for w in cur]; c=[i for i,w in enumerate(ws) if re.sub(r"[^\w$']",'',w.lower()) not in SMALL]; n=[i for i in c if re.search(r'[\d$]',ws[i])]; k=(n or sorted(c,key=lambda i:-len(ws[i])) or [None])[0]
    if k is not None: ws[k]=f'<b>{ws[k]}</b>'
    C.append([round(cur[0][1],2),' '.join(ws)]); cur=[]
for i,w in enumerate(W):
    if cur and (w[3]!=cur[-1][3] or len(cur)>=4 or len(' '.join(x[0] for x in cur)+' '+w[0])>26): flush()
    cur.append(w)
    if w[0][-1] in '.,?!:': flush()
flush(); F['captions']=C; json.dump(F,open(R/'film.json','w'),ensure_ascii=False,indent=1); print(len(C),'captions'); [print(t,h) for t,h in C]
