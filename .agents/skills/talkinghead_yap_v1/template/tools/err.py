import asyncio,sys,pathlib
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={"width":1080,"height":1920})
        pg.on("pageerror",lambda e:print("ERR",e.stack[:500]));pg.on("console",lambda m:print("CON",m.text[:200]) if m.type in("error","warning") else None)
        await pg.goto(pathlib.Path("film/comp.html").resolve().as_uri());await pg.wait_for_timeout(1500)
        try: print(await pg.evaluate("JSON.stringify(window.__events?window.__events().times:null)"))
        except Exception as e: print(str(e)[:300])
        await b.close()
asyncio.run(main())
