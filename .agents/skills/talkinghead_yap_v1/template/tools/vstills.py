"""Vertical contact sheet of a 1080x1920 onetake comp: python vstills.py comp.html out.jpg t1,t2,... [cols] [tile_w]"""
import asyncio, io, sys, pathlib
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright
comp, out, times = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8; TW = int(sys.argv[5]) if len(sys.argv) > 5 else 300; TH = TW * 16 // 9
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(pathlib.Path(comp).resolve().as_uri()); await pg.evaluate("window.__ready")
        ims = []
        for t in times:
            await pg.evaluate(f"window.__seek({t})")
            im = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB").resize((TW, TH), Image.LANCZOS)
            d = ImageDraw.Draw(im); d.rectangle([0, 0, 64, 16], fill="black"); d.text((3, 2), f"{t:.2f}", fill="yellow"); ims.append(im)
        await b.close()
        rows = (len(ims) + cols - 1) // cols; sh = Image.new("RGB", (cols * TW, rows * TH), "black")
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * TW, (i // cols) * TH))
        sh.save(out, quality=88); print("wrote", out, "errors:", errs[:3])
asyncio.run(main())
