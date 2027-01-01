"""page.py URL OUT.png [--words "merge pdf,combine"] [--width 430] [--scale 4] [--height 1500] [--top 0]
A public page at phone width, sharp enough to zoom into, and next to it OUT.json: where its headings are and where every one of your words stands
(css px from the top left of the page). Only pages everybody can open: never one behind a login."""
import argparse, asyncio, json, re
from playwright.async_api import async_playwright
p = argparse.ArgumentParser(); p.add_argument("url"); p.add_argument("out"); p.add_argument("--words", default=""); p.add_argument("--width", type=int, default=430); p.add_argument("--scale", type=float, default=4); p.add_argument("--height", type=int, default=1500); p.add_argument("--top", type=int, default=0); a = p.parse_args()
JS = r"""re => { const hits = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), box = q => [q.left, q.top + scrollY, q.width, q.height].map(v => +v.toFixed(1)); let n; if (re) { const R = new RegExp(re, 'ig'); while (n = w.nextNode()) { let m; while (m = R.exec(n.data)) { const g = document.createRange(); g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length); const b = [...g.getClientRects()].map(box); if (b.length && b[0][2] > 4) hits.push([m[0], b]); } } } return { title: document.title, height: document.documentElement.scrollHeight, heads: [...document.querySelectorAll('h1,h2,h3')].map(e => [e.tagName, e.innerText.slice(0, 90), box(e.getBoundingClientRect())]), hits }; }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); g = await b.new_page(viewport={"width": a.width, "height": 932}, device_scale_factor=a.scale, is_mobile=a.width < 600); await g.goto(a.url, wait_until="networkidle", timeout=45000); h = await g.evaluate("document.documentElement.scrollHeight")
        for y in range(0, min(h, a.top + a.height + 1500), 700): await g.evaluate(f"scrollTo(0,{y})"); await g.wait_for_timeout(40)
        await g.evaluate("scrollTo(0,0)"); await g.wait_for_timeout(300); r = await g.evaluate(JS, "|".join(re.escape(x.strip()) for x in a.words.split(",") if x.strip()))
        await g.screenshot(path=a.out, full_page=True, clip={"x": 0, "y": a.top, "width": a.width, "height": min(a.height, h - a.top)}); json.dump(r, open(re.sub(r"\.\w+$", ".json", a.out), "w"), indent=0); await b.close(); print(a.out, f"{a.width} x {min(a.height, h - a.top)} css px at {a.scale}x;", len(r["heads"]), "headings,", len(r["hits"]), "hits; the page is", h, "px high")
asyncio.run(main())
