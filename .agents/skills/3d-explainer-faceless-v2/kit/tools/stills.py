"""a contact sheet of the film at chosen seconds.   python tools/stills.py OUT.jpg 250 0 1.5 3.2 ..."""
import asyncio,sys,pathlib,io
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
OUT,TW,TS=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3:]]; P=pathlib.Path(__file__).resolve().parent.parent/'film'/'comp.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--allow-file-access-from-files"]); pg=await b.new_page(viewport={'width':1080,'height':1920}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); await pg.goto(P.as_uri()); await pg.evaluate('window.__ready'); ims=[]
        for t in TS: await pg.evaluate(f'window.__seek({t})'); ims.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB').resize((TW,TW*16//9)))
        print('errors',er[:4],'missing pictures',await pg.evaluate('[...FILM_API.missing].slice(0,4)')); await b.close()
    C=min(8,len(ims)); S=Image.new('RGB',(C*(TW+6),((len(ims)+C-1)//C)*(TW*16//9+6)))
    for i,im in enumerate(ims): ImageDraw.Draw(im).text((6,6),f'{TS[i]:.2f}',fill='red'); S.paste(im,((i%C)*(TW+6),(i//C)*(TW*16//9+6)))
    S.save(OUT,quality=88)
asyncio.run(main())
