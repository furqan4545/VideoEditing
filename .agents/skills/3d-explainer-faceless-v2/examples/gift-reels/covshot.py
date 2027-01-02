import asyncio,sys,pathlib
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files']); g=await b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1); await g.goto(pathlib.Path(sys.argv[1]).resolve().as_uri()); await g.wait_for_timeout(600); await g.screenshot(path=sys.argv[2]); await b.close()
asyncio.run(m())
