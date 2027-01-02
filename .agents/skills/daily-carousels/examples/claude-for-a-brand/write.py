"""The Claude slideshow. capture.py runs the prompts and makes the pictures, this file writes carousel.json."""
import json, sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from slides import T, big, small, screen, save
ask=lambda k:(H/"answers"/f"{k}.md").read_text(encoding="utf8").split("\n")[0].removeprefix("PROMPT: ")
job=dict(icon="icon_claude.png",zoom=.7,link="claude.ai",free=True)
B=json.loads((H/"img/boxes.json").read_text()); SOFT=B["product"]["soft"]; LABEL=B["reply"]["label"]; R=B["reply"]["r"]; k=888/2880
S=[
 dict(type="cover",title=["4 jobs a clothing","brand can give","==to Claude today.=="],max=116,cols=2,y=528,wall=[dict(src="chart_long.png"),dict(src="banner.png",crop=[0,0,1480,917]),dict(src="product.png"),dict(src="reply.png")]),
 screen("Job 1 of 4","Make a size chart",[dict(src="chart_long.png",label="Size chart, made by Claude",x=96,y=496,w=716,crop=[0,110,1800,1760])],
  [T(1,"type","Paste this, with your sizes",[128,245]),T(2,"get","A chart in cm and inches",[430,592])],prompt=ask("chart"),**job,lens=[{"do":"get","from":[1006,1190],"px":240,"at":[850,860],"d":236,"box":[925,1128,165,120]}]),
 screen("Job 2 of 4","Design a sale banner",[dict(src="banner.png",label="Sale banner, made by Claude",x=96,y=520,w=870,crop=[0,0,1560,1119])],
  [T(1,"type","Paste this, with your sale",[128,245]),T(2,"get","3 banners from 1 message",[440,1150])],prompt=ask("banner"),**job),
 screen("Job 3 of 4","Write the product text",[big("product.png","threadandpine.example/linen-dress",520)],
  [T(1,"type","Paste this, with your facts",[128,245]),T(2,"get","Text for your page",[130,1130]),T(3,"check","I never said this",[560,0],box=SOFT,line=False)],prompt=ask("product"),**job),
 screen("Job 4 of 4","Answer an unhappy buyer",[big("reply.png","threadandpine.example/messages",496)],
  [T(1,"type","Paste this, with your offer",[128,245]),T(2,"get","A kind reply to send",[120,0]),T(3,"check","Can you keep this promise?",[330,0],box=LABEL)],prompt=ask("reply"),**job,max=62,follow="Follow for more like this.",follow_y=1190)]
meta={k:v for k,v in json.loads((H/"carousel.json").read_text(encoding="utf8")).items() if k!="slides"}
meta["proof"]="25 Dec 2026: every prompt was run once with Claude Sonnet, no tools (kit/claude.py). The full answers are in answers/. The chart and the banners are the pages Claude wrote, opened in a browser and photographed, nothing changed. The product text and the reply are Claude's exact words, placed on the made-up shop's own page (capture.py); the customer's line is ours. Inches checked: 84/2.54=33.1, 88=34.6, 94=37.0, 100=39.4, 108=42.5, 118=46.5."
S[3]["tags"][2]["at"][1]=round(520+74+SOFT[1]*k-113); S[4]["tags"][1]["at"][1]=round(496+74+R[1]*k-82); S[4]["tags"][2]["at"][1]=round(496+74+(LABEL[1]+LABEL[3])*k+34)
save(H,meta,S)
