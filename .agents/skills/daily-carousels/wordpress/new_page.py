# WordPress clicks photographed at 4x, with each button's box for the pointer. Run: PY new_page.py OUT_DIR PHOTO.jpg  (server: see SKILL.md)
import json,sys
from playwright.sync_api import sync_playwright
O=sys.argv[1]+'/'; U='http://127.0.0.1:9400'; B={}
def main(p):
    b=p.chromium.launch(); c=b.new_context(viewport={'width':1000,'height':800},device_scale_factor=4); g=c.new_page(); g.set_default_timeout(12000)
    def shot(n,**loc):
        g.wait_for_timeout(450); g.screenshot(path=O+n+'.png'); B[n]={k:[round(z,1) for z in v.bounding_box().values()] for k,v in loc.items()}; print(n,B[n],flush=True)
    g.goto(U+'/wp-admin/post-new.php?post_type=page'); g.wait_for_function('!!(window.wp && window.wp.apiFetch)')
    print(g.evaluate("""async()=>{const f=wp.apiFetch;for(const t of ['pages','media'])for(const x of await f({path:`/wp/v2/${t}?per_page=50&status=${t=='pages'?'publish,draft,auto-draft':'inherit'}`}))if(t=='media'||!/About|Contact/.test(x.title.rendered))await f({path:`/wp/v2/${t}/${x.id}?force=true`,method:'DELETE'});
      await f({path:'/wp/v2/pages',method:'POST',data:{title:'Our Services',status:'publish',content:'<!-- wp:paragraph --><p>We wash, cut and brush dogs of every size.</p><!-- /wp:paragraph -->'}});return (await f({path:'/wp/v2/pages'})).map(x=>x.title.rendered)}"""))
    g.goto(U+'/wp-admin/edit.php?post_type=page'); g.wait_for_timeout(600)
    add=g.locator('a.page-title-action').first; shot('list',pages=g.locator('#menu-pages > a'),add=add); add.click()
    f=g.frame_locator('iframe[name="editor-canvas"]'); t=f.locator('h1.wp-block-post-title'); t.wait_for(); g.wait_for_timeout(1500)
    for l in ('Close','Get started'):
        q=g.locator(f'[role=dialog] button[aria-label="{l}"]')
        if q.count(): q.first.click()
    shot('t0',title=t); t.click(); g.keyboard.type('Dog Groomer Prices in Austin'); shot('t1',title=t)
    K=g.keyboard; K.press('Enter'); K.type('We wash, cut and brush dogs of every size.'); K.press('Enter'); K.type('/heading'); g.wait_for_timeout(900)
    shot('h0',pop=g.locator('.components-autocomplete__popover').last,opt=g.locator('.components-autocomplete__popover [role=option]').first); K.press('Enter'); g.wait_for_timeout(400)
    K.type('How much should I pay for a dog groom?'); K.press('Enter'); K.type('Small dogs start at $55. Big dogs start at $95.'); K.press('Enter'); K.type('/heading'); g.wait_for_timeout(900); K.press('Enter'); g.wait_for_timeout(400)
    K.type('Why is dog grooming so expensive?'); K.press('Enter'); K.type('One dog takes us about two hours. You pay for a bath, a haircut and nails.'); shot('h1',h=f.locator('h2').first,h2=f.locator('h2').nth(1),last=f.locator('p').last)
    K.press('Enter'); K.type('/image'); g.wait_for_timeout(900); shot('i0',opt=g.locator('.components-autocomplete__popover [role=option]').first); K.press('Enter'); g.wait_for_timeout(900)
    up=f.locator('button:has-text("Upload")').first; shot('i1',up=up)
    f.locator('input[type=file]').first.set_input_files(sys.argv[2]); g.wait_for_timeout(3500)
    im=f.locator('figure.wp-block-image img').first; im.scroll_into_view_if_needed(); im.click(); g.wait_for_timeout(700)
    if not g.locator('textarea').count(): g.locator('button[aria-label="Settings"]').first.click(); g.wait_for_timeout(700)
    a=g.locator('textarea').first; a.wait_for(); shot('a0',alt=a,img=im); a.click(); a.fill('White dog after a haircut at Happy Tails in Austin'); shot('a1',alt=a,img=im)
    pb=g.locator('button.editor-post-publish-panel__toggle, .editor-header__settings button:text-is("Publish")').first; shot('p0',pub=pb); pb.click(); g.wait_for_timeout(1200)
    p2=g.locator('.editor-post-publish-panel button.editor-post-publish-button').first; shot('p1',pub=p2); p2.click(); g.wait_for_timeout(2500); shot('p2',panel=g.locator('.editor-post-publish-panel').first)
    v=b.new_context(viewport={'width':760,'height':900},device_scale_factor=3).new_page(); v.goto(U+'/dog-groomer-prices-in-austin/'); v.wait_for_timeout(1000); v.screenshot(path=O+'live.png',full_page=True); print(v.title(),v.url); b.close()
with sync_playwright() as p:
    try: main(p)
    finally: json.dump(B,open(O+'boxes.json','w'))
