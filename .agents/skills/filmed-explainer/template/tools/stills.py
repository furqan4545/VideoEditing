#!/usr/bin/env python3
"""Stills of comp.html at given times + a contact sheet with the IG safe area (x 100-980) drawn. stills.py OUT.jpg t1 t2 ..."""
import asyncio, sys, pathlib, io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parent.parent
OUT, TS = sys.argv[1], [float(x) for x in sys.argv[2:]]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto((R / 'comp/comp.html').as_uri()); await pg.wait_for_function('window.__ready !== undefined'); await pg.evaluate('window.__ready')
        ims = []
        for t in TS:
            await pg.evaluate(f'window.__seek({t})'); ims.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'))
        await b.close()
    if errs: print('PAGE ERRORS', errs[:3])
    W, H, C = 360, 640, min(6, len(ims)); rows = (len(ims) + C - 1) // C
    sheet = Image.new('RGB', (C * W, rows * (H + 26)), 'white'); d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(TS, ims)):
        x, y = (i % C) * W, (i // C) * (H + 26); sheet.paste(im.resize((W, H)), (x, y + 26)); d.text((x + 6, y + 6), f't={t:.2f}', fill='black')
        d.line([(x + 100 / 3, y + 26), (x + 100 / 3, y + 26 + H)], fill=(255, 0, 255)); d.line([(x + 980 / 3, y + 26), (x + 980 / 3, y + 26 + H)], fill=(255, 0, 255))
    sheet.save(OUT, quality=85)
asyncio.run(main())
