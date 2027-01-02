# Clean real run of Shopify's tool: keeps only a run whose list has "Sunday Oven Cookies" in the first 6 rows. cap_shop2.py OUT N
import sys,json,threading
from playwright.sync_api import sync_playwright
out,n=sys.argv[1],int(sys.argv[2])
HIDE="""()=>{document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e);if((s.position==='fixed'||s.position==='sticky')&&e.offsetHeight>0){ if(e.querySelector('main')||e.tagName==='MAIN')return; e.style.setProperty('position','absolute','important'); if(s.bottom!=='auto'&&s.top==='auto'||/select a name/i.test(e.innerText)) e.style.setProperty('display','none','important'); }})}"""
ROWS="""()=>{const o=[];const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){if(n.textContent.trim()!=='Get name'||!n.parentElement.offsetHeight)continue;let q=n.parentElement;while(q&&q.innerText.trim()==='Get name')q=q.parentElement;const R=q.getBoundingClientRect();o.push([q.innerText.split('\\n')[0].trim(),R.x,R.y+scrollY,R.width,R.height])}return o}"""
def run(k):
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={'width':540,'height':960},device_scale_factor=4,locale='en-US',timezone_id='America/New_York')
        c.add_cookies([{'name':'localization','value':'US','domain':'.shopify.com','path':'/'}])
        pg=c.new_page(); pg.set_default_timeout(8000)
        pg.goto('https://www.shopify.com/tools/business-name-generator',wait_until='domcontentloaded',timeout=25000); pg.wait_for_timeout(2000)
        t=pg.locator('main input:visible, main textarea:visible').first; t.fill('homemade cookies'); t.press('Enter')
        pg.wait_for_function("document.querySelector('main').innerText.includes('Get name')",timeout=20000); pg.wait_for_timeout(2000)
        names=pg.evaluate(ROWS)
        pos=[i for i,x in enumerate(names) if x[0]=='Sunday Oven Cookies']
        print(k,pos,[x[0] for x in names][:7])
        if pos and 2<=pos[0]<=6:
            pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(300); pg.evaluate(HIDE); pg.wait_for_timeout(300)
            names=pg.evaluate(ROWS)
            find=lambda s: pg.evaluate("s=>{const w=document.createTreeWalker(document.querySelector('main')||document.body,4);let n,o=[];while(n=w.nextNode())if(n.textContent.includes(s)&&n.parentElement.offsetHeight>0){const r=document.createRange();r.selectNodeContents(n);const q=r.getBoundingClientRect();o.push([n.textContent.slice(0,40),q.x,q.y+scrollY,q.width,q.height])}return o}",s)
            info={'names':names,'ready':find('Ready to start selling'),'trial':find('trial'),'free':find('days free'),'h':pg.evaluate('document.documentElement.scrollHeight')}
            pg.screenshot(path=f'{out}/clean_{k}.png',full_page=True); json.dump(info,open(f'{out}/clean_{k}.json','w')); print('SAVED',k,json.dumps(info)[:900])
        b.close()
ts=[threading.Thread(target=run,args=(i,)) for i in range(n)]; [t.start() for t in ts]; [t.join() for t in ts]
