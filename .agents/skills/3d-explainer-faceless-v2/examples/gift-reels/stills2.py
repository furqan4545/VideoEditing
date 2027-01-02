import asyncio, sys, pathlib, io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
OUT, TW, TS = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3:]]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files"]); pg = await b.new_page(viewport={'width': 1080, 'height': 1920}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        await pg.goto(pathlib.Path(__import__('os').environ.get('COMP','comp.html')).resolve().as_uri()); await pg.evaluate('window.__ready'); ims = []
        for t in TS: await pg.evaluate(f'window.__seek({t})'); ims.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB').resize((TW, TW * 16 // 9)))
        await b.close(); print('errors', errs[:4])
    C = min(8, len(ims)); S = Image.new('RGB', (C * (TW + 6), ((len(ims) + C - 1) // C) * (TW * 16 // 9 + 6)), 'black')
    for i, im in enumerate(ims): d = ImageDraw.Draw(im); d.text((6, 6), f'{TS[i]:.2f}', fill='red'); S.paste(im, ((i % C) * (TW + 6), (i // C) * (TW * 16 // 9 + 6)))
    S.save(OUT, quality=88)
asyncio.run(main())
