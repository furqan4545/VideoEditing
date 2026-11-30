import asyncio,pathlib,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={"width":1080,"height":1920})
        await pg.goto(pathlib.Path("film/comp.html").resolve().as_uri());await pg.evaluate("window.__ready")
        e=await pg.evaluate("window.__events()");json.dump(e,open("sound/events.json","w"),indent=1);print(len(e["events"]));await b.close()
asyncio.run(main())
