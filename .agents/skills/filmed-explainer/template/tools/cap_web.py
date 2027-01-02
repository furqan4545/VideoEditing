# Real pages at phone width, 4x sharp, scrolled to the thing the film shows, sticky bars hidden. Prints the exact box of that thing: use it for marks.
#   cap_web.py OUT_DIR '[["name","https://...","text on the page or a=part-of-a-link",960,120], ...]'      (name, url, find, spare, px above it)
import sys,json,threading
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]
JOBS=json.loads(sys.argv[2])
def run(name,url,find,h,pad):
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={'width':540,'height':960},device_scale_factor=4,locale='en-US',color_scheme='light',user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36')
        pg=c.new_page(); pg.set_default_timeout(8000); pg.goto(url,wait_until='domcontentloaded',timeout=25000); pg.wait_for_timeout(2500)
        r=pg.evaluate("""async([find,h,pad])=>{
          const kill=()=>document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e);if((s.position==='fixed'||s.position==='sticky')&&e.offsetHeight>0)e.style.setProperty('display','none','important')});
          kill(); let el=null;
          if(find.startsWith('a=')) el=[...document.querySelectorAll('a[href*="'+find.slice(2)+'"]')].find(a=>a.innerText.trim().length>3&&a.offsetHeight>0);
          else { const w=document.createTreeWalker(document.body,4); let n; while(n=w.nextNode()){ if(n.textContent.replace(/\\s+/g,' ').includes(find)&&n.parentElement.offsetHeight>0){ const r=document.createRange(); const i=n.textContent.indexOf(find.split(' ')[0]); r.selectNodeContents(n); el=r; break; } } }
          if(!el) return null; let q=el.getBoundingClientRect(); scrollTo(0,q.y+scrollY-pad); document.querySelectorAll('img').forEach(i=>{i.loading='eager'; const s=i.dataset.src||i.dataset.lazySrc; if(s)i.src=s}); await new Promise(r=>setTimeout(r,2600)); kill(); await new Promise(r=>setTimeout(r,300)); q=el.getBoundingClientRect();
          return {x:q.x,y:q.y,w:q.width,h:q.height,rects:[...el.getClientRects()].map(k=>[k.x,k.y,k.width,k.height])}}""",[find,h,pad])
        pg.screenshot(path=f'{OUT}/{name}.png'); print(name,json.dumps(r)); b.close()
ts=[threading.Thread(target=run,args=tuple(j)) for j in JOBS]
[t.start() for t in ts]; [t.join() for t in ts]
