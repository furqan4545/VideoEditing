"""python cover/shot.py   -> preview/cover.png, and preview/cover_small.jpg (how it looks in the grid, 130 px)"""
import asyncio,pathlib
from PIL import Image
from playwright.async_api import async_playwright
R=pathlib.Path(__file__).resolve().parent.parent
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files']); g=await b.new_page(viewport={'width':1080,'height':1920}); await g.goto((R/'cover'/'cover.html').as_uri()); await g.wait_for_timeout(600); await g.screenshot(path=str(R/'preview'/'cover.png')); await b.close()
asyncio.run(m()); a=Image.open(R/'preview'/'cover.png').convert('RGB'); S=Image.new('RGB',(700,960),'white'); S.paste(a.resize((540,960)),(0,0)); S.paste(a.crop((0,240,1080,1680)).resize((130,173)),(555,40)); S.save(R/'preview'/'cover_small.jpg',quality=90)
