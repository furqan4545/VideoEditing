import asyncio,sys,io,pathlib,json
from PIL import Image,ImageDraw
from playwright.async_api import async_playwright
GPU=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist","--allow-file-access-from-files","--disable-web-security"]
L=sys.argv[2].split(','); out=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=GPU); ims=[]
        for n in L:
            m,_,ex=n.partition('?'); pg=await b.new_page(viewport={'width':400,'height':400})
            try:
                await pg.goto(pathlib.Path('film/view.html').resolve().as_uri()+'?m='+m+('&'+ex if ex else '')); await asyncio.wait_for(pg.evaluate('window.__ready'),60); inf=await pg.evaluate('window.__info'); print(m,json.dumps(inf)[:420])
                im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
            except Exception as e: print(m,'ERR',str(e)[:150]); im=Image.new('RGB',(400,400))
            ImageDraw.Draw(im).text((5,5),n,fill=(255,255,0)); ims.append(im.resize((300,300))); await pg.close()
        c=8; S=Image.new('RGB',(300*c,300*((len(ims)+c-1)//c)))
        for i,im in enumerate(ims): S.paste(im,((i%c)*300,(i//c)*300))
        S.save(out,quality=85)
asyncio.run(main())
