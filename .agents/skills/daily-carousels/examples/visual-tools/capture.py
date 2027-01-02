"""Whole screens of the six tools. capture.py TOOL [WIDTH HEIGHT]. Each tool does its real steps, then the whole window is photographed."""
import re, sys, pathlib
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[3]/".agents/skills/daily-carousels/kit"))
from shots import Shots
I=H/"img"; which=sys.argv[1]; W,HT=(int(v) for v in (sys.argv[2:4] or (960,806))); T=f"_{W}"
with Shots(I,width=W,height=HT,scale=4) as s:
    g=s.g; g.set_default_timeout(20000)
    if which=="excalidraw":
        s.go("https://excalidraw.com"); g.wait_for_timeout(2500); cx,cy=W/2,HT/2+20
        def draw(k,x,y,w,h): g.keyboard.press(k); g.mouse.move(x,y); g.mouse.down(); g.mouse.move(x+w,y+h,steps=8); g.mouse.up(); g.wait_for_timeout(150)
        def label(x,y,t): g.mouse.dblclick(x,y); g.wait_for_timeout(150); g.keyboard.type(t); g.keyboard.press("Escape"); g.keyboard.press("Escape"); g.wait_for_timeout(150)
        bw,bh=170,100; A=(cx-280,cy-50); B=(cx+110,cy-170); C=(cx+110,cy+70)
        for a in (A,B,C): draw("r",*a,bw,bh)
        draw("a",A[0]+bw+10,cy-16,B[0]-A[0]-bw-20,-94); draw("a",A[0]+bw+10,cy+16,C[0]-A[0]-bw-20,94); g.keyboard.press("Escape")
        for p,t in ((A,"Home"),(B,"Dresses"),(C,"Cart")): label(p[0]+bw/2,p[1]+bh/2,t)
        g.mouse.click(cx-200,cy+230); s.shot("ex"+T,rect=g.locator('[title^="Rectangle"]'))
    if which=="squoosh":
        s.go("https://squoosh.app"); g.wait_for_timeout(2500); d=g.get_by_text("DISMISS")
        if d.count(): d.first.click()
        g.wait_for_timeout(600); b=g.locator("button:has-text('2.8MB')").first; s.shot("sq0"+T,drop=g.get_by_text("Drop OR").first,btn=b); b.click()
        for _ in range(40):
            g.wait_for_timeout(1000)
            if re.search(r"\d ?kB", g.inner_text("body")): break
        g.wait_for_timeout(2500); s.shot("sq"+T,size=g.locator("text=/kB/").last)
    if which=="hoppscotch":
        s.go("https://hoppscotch.io"); g.wait_for_timeout(4000); u=g.get_by_text("https://echo.hoppscotch.io").first; b=g.get_by_text("Send",exact=True).first; b.click(); g.wait_for_timeout(4500); s.shot("hp"+T,url=u,send=b,json=g.get_by_text("method").first)
    if which=="bentopdf":
        for n,t in (("invoice-1","Invoice 1"),("invoice-2","Invoice 2")):
            q=s.browser.new_page(); q.set_content(f"<body style='font:22px -apple-system,sans-serif;margin:40px;color:#222'><div style='display:flex;justify-content:space-between;align-items:center;background:#5f7f68;color:#fff;padding:34px'><b style='font-size:44px'>Thread and Pine</b></div><h1 style='font-size:64px;margin:60px 0 10px'>{t}</h1><p style='font-size:30px;color:#777'>Austin, Texas</p>"+"".join(f"<div style='display:flex;justify-content:space-between;font-size:34px;border-top:3px solid #ddd;padding:30px 0;margin-top:0'><span>{a}</span><b>{b}</b></div>" for a,b in (("Linen dress, M","$68"),("Linen dress, L","$68"),("Total","$136")))); q.pdf(path=str(I/f"{n}.pdf")); q.close()
        s.go("https://www.bentopdf.com/merge-pdf"); g.wait_for_timeout(3000); s.shot("bp0"+T,drop=g.get_by_text("Click to select a file").first)
        g.locator("input[type=file]").first.set_input_files([str(I/"invoice-1.pdf"),str(I/"invoice-2.pdf")]); g.wait_for_timeout(4000); b=g.get_by_role("button",name="Merge",exact=False).last; g.evaluate("(e)=>window.scrollTo(0,window.scrollY+e.getBoundingClientRect().bottom-innerHeight+34)",b.element_handle()); g.wait_for_timeout(700); s.shot("bp"+T,btn=b,one=g.get_by_text('invoice-1.pdf').first,two=g.get_by_text('invoice-2.pdf').first)
        with g.expect_download() as dl: b.click()
        dl.value.save_as(str(I/'merged.pdf')); print("GOT",dl.value.suggested_filename)
    if which=="yummyseo":
        s.go("https://yummyseo.com"); g.wait_for_timeout(1500); f=g.get_by_placeholder("example.com"); f.fill("yummyorange.com"); g.evaluate("document.activeElement.blur()"); s.shot("ys"+T,url=f,btn=g.get_by_role("button",name="Start free audit"))
    if which=="yummyorange":
        s.go("https://yummyorange.com"); g.wait_for_timeout(2500); f=g.get_by_text("lake.png").first; f.scroll_into_view_if_needed(); g.wait_for_timeout(600); g.evaluate("(e)=>{while(e&&e.offsetHeight<380)e=e.parentElement;window.scrollTo(0,scrollY+e.getBoundingClientRect().bottom-innerHeight+22)}",f.element_handle()); g.wait_for_timeout(1200); z=f.bounding_box(); s.shot("yo0"+T,file=f,shift=g.get_by_text("shift",exact=True).first)
        g.mouse.move(z["x"]+30,z["y"]-22); g.mouse.down(); g.mouse.move(W/2,HT/2,steps=15); g.keyboard.down("Shift"); g.wait_for_timeout(1500); j=g.get_by_text("JPG",exact=True).first
        c=j.bounding_box(); g.mouse.move(c["x"]+c["width"]/2,c["y"]+c["height"]/2,steps=12); g.wait_for_timeout(900); s.shot("yo"+T,jpg=j,shift=g.get_by_text("shift",exact=True).first); g.mouse.up(); g.keyboard.up("Shift"); g.wait_for_timeout(3000); s.shot("yo1"+T,got=g.get_by_text("lake.jpg").first)
    if which=="icons":
        g.set_default_timeout(9000)
        for n,u in (("ex","https://excalidraw.com"),("sq","https://squoosh.app"),("hp","https://hoppscotch.io"),("bp","https://www.bentopdf.com"),("ys","https://yummyseo.com"),("yo","https://yummyorange.com")):
            try:
                s.go(u); L=g.evaluate("[...document.querySelectorAll('link[rel*=icon]')].map(l=>[l.rel,l.sizes+'',l.href])"); print(n,L)
                best=sorted(L,key=lambda l:(l[2].endswith('.svg') or 'svg' in l[2], 'apple' in l[0], int((re.findall(r'\d+',l[1]) or [0])[0])))[-1][2]
                g.set_content(f"<body style='margin:0;background:transparent'><img src='{best}' style='width:160px;height:160px;display:block'>"); g.wait_for_timeout(1200); g.locator("img").screenshot(path=str(I/f"icon_{n}.png"),omit_background=True)
            except Exception as x: print(n,"FAILED",str(x)[:120])
