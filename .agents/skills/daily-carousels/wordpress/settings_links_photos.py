# WordPress clicks photographed at 4x, with each button's box for the pointer. Run: PY settings_links_photos.py OUT_DIR PHOTO.jpg  (server: see SKILL.md)
import json,os,sys
from playwright.sync_api import sync_playwright
O=sys.argv[1]+'/'; os.makedirs(O,exist_ok=True); U='http://127.0.0.1:9400'; B={}
def main(p):
    b=p.chromium.launch(); c=b.new_context(viewport={'width':1000,'height':800},device_scale_factor=4,permissions=['clipboard-read']); g=c.new_page(); g.set_default_timeout(12000)
    def shot(n,**loc):
        g.wait_for_timeout(400); g.screenshot(path=O+n+'.png'); B[n]={k:[round(z*4) for z in v.bounding_box().values()] for k,v in loc.items()}; print(n,B[n],flush=True)
    g.goto(U+'/wp-admin/post-new.php?post_type=page'); g.wait_for_function('!!(window.wp && window.wp.apiFetch)')
    pid=g.evaluate("""async()=>{const f=wp.apiFetch;const r=await f({path:'/wp/v2/pages',method:'POST',data:{title:'Dog Grooming',status:'publish',content:'<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Our prices</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Small dogs start at $55. Big dogs start at $95.</p><!-- /wp:paragraph --><!-- wp:paragraph --><p>Want a time today? Contact us and we will call you.</p><!-- /wp:paragraph -->'}});return r.id}""")
    g.evaluate("async()=>{const f=wp.apiFetch;const r=await f({path:'/wp/v2/pages?per_page=50'});const d=r.filter(x=>x.title.rendered=='Dog Grooming').sort((a,b)=>b.id-a.id);for(const x of d.slice(1))await f({path:`/wp/v2/pages/${x.id}?force=true`,method:'DELETE'})}")
    # 4 heading
    g.goto(f'{U}/wp-admin/post.php?post={pid}&action=edit'); f=g.frame_locator('iframe[name="editor-canvas"]'); h=f.locator('h1.wp-block-heading'); h.wait_for(); g.wait_for_timeout(1200)
    for l in ('Close','Get started'):
        q=g.locator(f'[role=dialog] button[aria-label="{l}"]')
        if q.count(): q.first.click()
    h.click(); o=g.locator('button[aria-label="Transform to Heading 2"]').first; o.wait_for(); g.wait_for_timeout(500); shot('h_a',h2=o,h=h); o.click(); g.wait_for_timeout(500); shot('h_c',h=f.locator('h2.wp-block-heading'),h2=g.locator('button[aria-label="Heading 2"]').last)
    # 6 link
    q=f.locator('p',has_text='Contact us').first; bb=q.bounding_box(); q.click(); pos=q.evaluate("e=>{const t=e.firstChild,r=e.ownerDocument.createRange();const i=t.textContent.indexOf('Contact');r.setStart(t,i);r.setEnd(t,i+7);const b=r.getBoundingClientRect(),z=e.getBoundingClientRect();return [b.x-z.x+b.width/2,b.y-z.y+b.height/2]}"); q.dblclick(position={'x':pos[0],'y':pos[1]}); g.wait_for_timeout(500); lk=g.locator('button[aria-label="Link"]').first; shot('l_a',link=lk,p=q); lk.click(); g.wait_for_timeout(700); i=g.locator('.block-editor-link-control input').first; i.fill('contact'); g.wait_for_timeout(1800); o=g.locator('.block-editor-link-control [role=option]').first; shot('l_b',opt=o,inp=i); o.click(); g.wait_for_timeout(700); shot('l_c',p=q)
    sv=g.locator('button.editor-post-publish-button').first; shot('save',btn=sv); sv.click(); g.wait_for_timeout(1500)
    # 5 media
    g.evaluate("""async()=>{for(const x of await wp.apiFetch({path:'/wp/v2/media?per_page=50'}))await wp.apiFetch({path:`/wp/v2/media/${x.id}?force=true`,method:'DELETE'})}""")
    g.goto(U+'/wp-admin/media-new.php?browser-uploader'); g.locator('#async-upload').set_input_files(sys.argv[2]); g.locator('#html-upload').click(); g.wait_for_timeout(1500)
    g.goto(U+'/wp-admin/upload.php?mode=grid'); a=g.locator('.attachments .attachment').first; a.wait_for(); g.wait_for_timeout(900); shot('m_a',menu=g.locator('#menu-media > a'),pic=a); a.click(); t=g.locator('#attachment-details-two-column-alt-text, #attachment-details-alt-text').first; t.wait_for(); g.wait_for_timeout(700); shot('m_b',alt=t); t.fill('White dog after a haircut at Happy Tails in Austin'); g.keyboard.press('Tab'); g.wait_for_timeout(700); shot('m_c',alt=t)
    v=b.new_context(viewport={'width':760,'height':700},device_scale_factor=3).new_page(); v.goto(U+'/wp-sitemap.xml'); v.wait_for_timeout(700); v.evaluate("(()=>{const w=document.createTreeWalker(document.documentElement,4);let n;while(n=w.nextNode())n.data=n.data.replace(/http:..127.0.0.1:9400/g,'https://happytails.example')})()"); v.screenshot(path=O+'sm.png'); print(v.url,v.inner_text('body')[:400] if v.locator('body').count() else v.content()[:300]); v.goto(U+'/dog-grooming/'); print(v.title(),v.url); b.close()
with sync_playwright() as p:
    try: main(p)
    finally: json.dump(B,open(O+'boxes.json','w'))
