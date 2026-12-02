"""captions.py - measure the picture behind every caption chunk and pick its spot in the lower third (y 1395, 1490; 1270 only if it must):
white captions on the darkest calm one, few moves; black ink only on a bright calm picture -> film/capplan.js. Run it after every picture change."""
import asyncio, json, pathlib, sys
from playwright.async_api import async_playwright
GPU = ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--allow-file-access-from-files", "--disable-web-security"]
JS = """async ([times, zones]) => {
  const cv = document.createElement('canvas'); cv.width = 270; cv.height = 480; const g = cv.getContext('2d', { willReadFrequently: true }); const out = [];
  for (const t of times) { await window.__seek(t); g.drawImage(KIT.renderer.domElement, 0, 0, 270, 480); const res = {};
    for (const [name, top] of zones) { const y0 = Math.round((top - 12) / 4), h = Math.round(84 / 4), d = g.getImageData(30, y0, 210, h).data; let s = 0, s2 = 0, dark = 0, n = 0;
      for (let i = 0; i < d.length; i += 4) { const L = (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255; s += L; s2 += L * L; if (L < 0.5) dark++; n++; }
      const m = s / n; res[name] = [m, Math.sqrt(Math.max(0, s2 / n - m * m)), dark / n]; }
    out.push(res); }
  return out; }"""
ZONES=[("lower",1395),("floor",1490),("mid",1270)]
PREF={"lower":0.0,"floor":.25,"mid":2.5}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=GPU); pg=await b.new_page(viewport={"width":1080,"height":1920})
        await pg.goto(pathlib.Path("film/comp.html").resolve().as_uri()+"?nocaps=1"); await pg.evaluate("window.__ready")
        ch=await pg.evaluate("StoryCaption.chunks.map((c,i)=>({i:i,t0:c.show0,t1:c.show1,text:c.words.map(w=>w[0]).join(' ')}))")
        print(len(ch)); rows=[]
        for c in ch:
            ts=[c['t0']+.05,(c['t0']+c['t1'])/2,c['t1']-.05]; st=await pg.evaluate(JS,[ts,ZONES]); z={};lo={}
            for n,_ in ZONES:
                a=[s[n] for s in st]; z[n]=(max(x[0] for x in a),max(x[1] for x in a)); lo[n]=min(x[0] for x in a)
            rows.append({**c,'st':z,'lo':lo})
        await b.close()
    json.dump(rows,open('look/capstats.json','w'))
    cost=lambda m,sd:max(0,m-.22)*9+max(0,sd-.16)*5
    best=[{n:cost(*rows[0]['st'][n])+PREF[n] for n,_ in ZONES}]; back=[{}]
    for i in range(1,len(rows)):
        cur={};bk={}
        for n,_ in ZONES:
            v,s=min((best[-1][s]+(1.3 if s!=n else 0),s) for s,_ in ZONES); cur[n]=v+cost(*rows[i]['st'][n])+PREF[n]; bk[n]=s
        best.append(cur);back.append(bk)
    s=min(best[-1],key=best[-1].get);path=[s]
    for i in range(len(rows)-1,0,-1): s=back[i][s];path.append(s)
    path.reverse();plan={}
    for r,z in zip(rows,path):
        m,sd=r['st'][z]; lo=r['lo'][z]; plan[r['i']]={'top':dict(ZONES)[z],'theme':'dark' if lo>.7 and sd<.12 else 'light'}
        print(f"{r['i']:3d} {r['t0']:6.2f} {z:6s} mean {m:.2f} sd {sd:.2f} {'  <-- bright' if m>.4 else ''}  {r['text']}")
    open('film/capplan.js','w').write('window.CAP_PLAN='+json.dumps(plan)+';')
asyncio.run(main())
