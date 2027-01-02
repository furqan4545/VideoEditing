from playwright.sync_api import sync_playwright
import pathlib
H=pathlib.Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto((H/'cover.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400); pg.screenshot(path=str(H/'cover.png')); b.close()
