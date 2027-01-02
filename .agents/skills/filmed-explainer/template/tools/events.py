"""comp.html -> sound/events.json (clicks, enter, typing, soft air), no two cues within 0.3 s"""
import asyncio,json,pathlib
from playwright.async_api import async_playwright
R=pathlib.Path(__file__).resolve().parent.parent
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920}); await pg.goto((R/'comp/comp.html').as_uri()); await pg.evaluate('window.__ready'); ev=await pg.evaluate('window.__events()'); await b.close()
    pr={'click':3,'enter':2,'type':3,'air':1}; out=[]
    for e in sorted(ev,key=lambda e:e['t']):
        if out and e['k']!='type' and out[-1]['k']!='type' and e['t']-out[-1]['t']<.3:
            if pr[e['k']]>pr[out[-1]['k']]: out[-1]=e
            continue
        out.append(e)
    json.dump(out,open(R/'sound/events.json','w'),indent=1); print(len(out),'cues:',' '.join(f"{e['t']:.2f}{e['k'][0]}" for e in out))
asyncio.run(main())
