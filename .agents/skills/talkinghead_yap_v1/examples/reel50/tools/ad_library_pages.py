import asyncio,json,re
from playwright.async_api import async_playwright
BASE="https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=US&is_targeted_country=false&media_type=all&search_type=page&view_all_page_id=311353912066626"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--lang=en-US"])
        c=await b.new_context(viewport={"width":820,"height":1400},device_scale_factor=2,locale="en-US",timezone_id="America/New_York")
        for name,u in (("m_all",BASE),("m_june",BASE+"&start_date[min]=&start_date[max]=2026-06-29")):
            pg=await c.new_page();await pg.goto(u,wait_until="domcontentloaded",timeout=90000);await pg.wait_for_timeout(8000)
            if name=="m_all":
                for _ in range(4): await pg.mouse.wheel(0,1800);await pg.wait_for_timeout(1200)
                await pg.evaluate("window.scrollTo(0,0)");await pg.wait_for_timeout(2000)
            h=await pg.evaluate("document.documentElement.scrollHeight")
            await pg.screenshot(path=f"{name}.png",clip={"x":0,"y":0,"width":820,"height":min(h,5200)},full_page=True)
            el=await pg.evaluate("""()=>{const o={};for(const e of document.querySelectorAll('*')){if(e.children.length)continue;const t=(e.textContent||'').trim();if(/^~[\\d,]+ results?$/.test(t)||/On or before/.test(t)||/Impressions by date/.test(t)){const r=e.getBoundingClientRect();o[t]=[r.x,r.y,r.width,r.height]}}return o}""")
            print(name,h,el)
        await b.close()
asyncio.run(main())
