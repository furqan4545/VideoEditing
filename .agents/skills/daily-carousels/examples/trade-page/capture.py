"""Whole screens for the clothing shop. capture.py google | wp | yummyseo. Thread and Pine is a made-up shop on a throwaway WordPress."""
import sys, pathlib
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[3]/".agents/skills/daily-carousels/kit"))
from shots import Shots, day_business
B=day_business("2026-12-25"); I=H/"img"; what=sys.argv[1]
if what=="google":
    with Shots(I,width=int(sys.argv[2]),height=int(sys.argv[3])) as s:
        s.go("https://www.google.com/?hl=en&gl=us"); g=s.g; t=g.locator("textarea[name=q], input[name=q]").first; t.click(); g.keyboard.type("linen dress",delay=90); g.wait_for_timeout(1800); l=g.locator("ul[role=listbox]"); s.shot("goog_"+sys.argv[2],box=t,list=l,row=l.locator("li").nth(1),last=l.locator("li").last)
if what=="yummyseo":
    with Shots(I,width=720,height=664) as s:
        s.go("https://yummyseo.com"); g=s.g; g.wait_for_timeout(1500); f=g.get_by_placeholder("example.com"); f.fill("threadandpine.example"); g.evaluate("document.activeElement.blur()"); s.shot("ys_720",url=f,btn=g.get_by_role("button",name="Start free audit")); g.screenshot(path=str(I/"ys_long.png"),full_page=True)
if what=="wp":
    with Shots(I,wp=B,width=800,height=650) as s:
        g=s.g; size=lambda w,h:(g.set_viewport_size({"width":w,"height":h}),g.wait_for_timeout(700))
        s.go("/wp-admin/edit.php?post_type=page"); s.shot("add",menu=g.locator("#menu-pages > a"),btn=g.locator("a.page-title-action"))
        f=s.editor(); h=f.locator("h1.wp-block-post-title"); h.click(); g.keyboard.type("Linen Dresses in Austin, From $68"); size(800,580); s.shot("title",title=h); size(640,464); s.shot("title_640",title=h); size(800,650)
        P=f.locator("p.wp-block-paragraph, p[data-type='core/paragraph']"); Q=f.locator("h2.wp-block-heading, h2[data-type='core/heading']").first
        g.keyboard.press("Enter"); g.keyboard.type("Washed linen, made in small batches. Sizes XS to 3XL. Each dress is $68."); g.keyboard.press("Enter"); g.keyboard.type("## What size should I buy?"); g.keyboard.press("Enter"); g.keyboard.type("Buy your normal size. The fit is loose. Between two sizes? Take the smaller one.")
        for w,hh in ((640,592),(800,740)): size(w,hh); s.shot(f"words_{w}",title=h,text=P.first,head=Q,answer=P.nth(1))
        size(800,740); P.first.click(); g.keyboard.press("End"); g.keyboard.press("Enter"); g.keyboard.type("/image"); g.wait_for_timeout(900); g.keyboard.press("Enter"); g.wait_for_timeout(900)
        up=f.locator("figure[data-type='core/image'], .wp-block-image").first
        with g.expect_file_chooser() as fc: up.get_by_role("button",name="Upload").click()
        fc.value.set_files(str(I/"green-linen-dress.png")); g.wait_for_timeout(3500)
        im=f.locator("figure[data-type='core/image'] img, .wp-block-image img").first; im.click(); g.wait_for_timeout(600); a=g.get_by_label("Alternative text").first; a.fill("Green linen dress on a wooden hanger"); im.scroll_into_view_if_needed(); s.shot("alt",field=a,img=im)
        size(800,650); g.get_by_role("button",name="Publish",exact=True).first.click(); g.wait_for_timeout(1200); q=g.locator(".editor-post-publish-panel").get_by_role("button",name="Publish",exact=True); s.shot("publish",btn=q); q.click(); g.wait_for_timeout(2500)
        u=g.locator(".editor-post-publish-panel").get_by_role("link",name="View Page").first.get_attribute("href")
        c=g.context.browser.new_context(viewport={"width":760,"height":700},device_scale_factor=4,locale="en-US").new_page(); c.goto(u); c.wait_for_timeout(900); s.g=c  # a visitor's view, without the admin bar
        s.shot("live",h=c.locator("h1").first,img=c.locator("main img, .wp-block-image img").first); c.set_viewport_size({"width":760,"height":552}); s.shot("live_low",h=c.locator("h1").first); c.set_viewport_size({"width":560,"height":900}); s.shot("live_560",h=c.locator("h1").first)
