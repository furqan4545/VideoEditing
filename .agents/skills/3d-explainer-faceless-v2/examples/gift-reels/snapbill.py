import asyncio,pathlib,sys
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files']); g=await b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=3); await g.goto(pathlib.Path(sys.argv[1]).resolve().as_uri()); await g.evaluate('window.__ready'); await g.evaluate('window.__seek(21.44)'); await g.evaluate("document.querySelector('#cap').style.display='none'"); await g.screenshot(path='snap_bill.jpg',type='jpeg',quality=93); await b.close()
asyncio.run(m())
