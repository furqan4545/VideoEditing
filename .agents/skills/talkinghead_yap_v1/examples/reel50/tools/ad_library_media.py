import asyncio,json,re,subprocess,os
from playwright.async_api import async_playwright
BASE="https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=US&is_targeted_country=false&media_type=all&search_type=page&view_all_page_id=311353912066626"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--lang=en-US"])
        c=await b.new_context(viewport={"width":1440,"height":1000},device_scale_factor=2,locale="en-US",timezone_id="America/New_York")
        pg=await c.new_page()
        body=[]
        async def on(r):
            try:
                if 'graphql' in r.url or 'ads/library' in r.url:
                    t=await r.text()
                    if 'video_hd_url' in t: body.append(t)
            except Exception: pass
        pg.on('response',lambda r: asyncio.ensure_future(on(r)))
        await pg.goto(BASE+"&start_date[min]=&start_date[max]=2026-06-29",wait_until="domcontentloaded",timeout=90000)
        await pg.wait_for_timeout(8000)
        for _ in range(4):
            await pg.mouse.wheel(0,1200);await pg.wait_for_timeout(1200)
        html=await pg.content()
        txt=html+''.join(body)
        txt=txt.replace('\\/','/').replace('\\u0025','%')
        hd=re.findall(r'"ad_archive_id":"(\d+)".*?"video_hd_url":"?([^",]+)"?',txt,re.S)
        hd2=re.findall(r'"video_hd_url":"(https[^"]+)"',txt); sd=re.findall(r'"video_sd_url":"(https[^"]+)"',txt); pr=re.findall(r'"video_preview_image_url":"(https[^"]+)"',txt); oi=re.findall(r'"original_image_url":"(https[^"]+)"',txt)
        ids=re.findall(r'"ad_archive_id":"(\d+)"',txt)
        print(len(hd2),len(sd),len(pr),len(oi),ids[:10])
        json.dump({"hd":hd2,"sd":sd,"img":oi,"ids":ids},open("june_hd.json","w"),indent=1)
        await pg.screenshot(path="lib_june_bottom.png")
        # full page for the film: the five cards
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="lib_june_full.png",full_page=True)
        await b.close()
    seen=[]
    for u in hd2 or sd:
        k=u.split('?')[0]
        if k in seen: continue
        seen.append(k)
        f=f"ads/v{len(seen)}.mp4"
        subprocess.run(["curl","-sL","-m","60","-o",f,u]);print(f,os.path.getsize(f),subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height,codec_type:format=duration","-of","compact",f],capture_output=True,text=True).stdout.replace("\n"," "))
    s=[]
    for u in oi:
        k=u.split('?')[0]
        if k in s: continue
        s.append(k);f=f"ads/i{len(s)}.jpg";subprocess.run(["curl","-sL","-m","60","-o",f,u]);print(f,os.path.getsize(f))
asyncio.run(main())
