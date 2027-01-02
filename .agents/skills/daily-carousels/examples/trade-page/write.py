"""The clothing shop slideshow. capture.py makes the pictures, this file writes carousel.json."""
import json, sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from slides import T, big, small, screen, save
WP="threadandpine.example/wp-admin"; LIVE="threadandpine.example/linen-dresses"
S=[
 dict(type="cover",title=["If I owned a","clothing shop,","==I'd get found on==","==Google like this.=="],max=112,
  windows=[big("live.png",LIVE,600,x=404,w=580,crop=[0,184,3040,2800]),dict(src="goog_800.png",url="google.com",x=96,y=720,w=336)],
  lens=[{"do":"get","win":1,"from":[920,1550],"px":860,"at":[322,1150],"d":452,"h":68}]),
 screen("Step 1","See what buyers type",[big("goog_800.png","google.com",318)],
  [T(1,"type","Type what you sell",[470,704],box=[624,1148,2108,200],line=False),T(2,"get","Real searches people do",[430,880],box=[470,1376,2260,1196],line=False)],what="They type what they want, not your shop’s name."),
 screen("Step 2","Make a page for it",[small("add.png","threadandpine.example"),big("title.png",WP,512)],
  [T(1,"click","Click Add Page",[640,232],win=0,box=[509,200,340,128],cur=[.8,.6]),T(2,"type","Type what, where and price",[130,985],box=[96,640,1888,144],line=False)],what="One page for one thing. This is WordPress.",
  lens=[{"do":"type","from":[960,712],"px":1760,"at":[506,884],"d":770,"h":92}]),
 screen("Step 3","Write what they ask",[big("words_640.png",WP,318)],
  [T(1,"type","Cloth, sizes and price",[440,816],box=[96,1106,2368,230],line=False),T(2,"type","Their question",[560,896],box=[96,1464,1100,133],line=False),T(3,"type","Your short answer",[440,1022],box=[96,1693,2368,230],line=False)],what="Every clothing buyer asks about the size."),
 screen("Step 4","Describe the photo",[big("alt.png",WP,318)],
  [T(1,"click","Click your photo",[140,1080],box=[96,941,1888,1888],cur=[.62,.42],line=False),T(2,"type","Say what you see",[560,776],box=[2144,1694,992,400])],what="Google reads these words to understand it.",
  lens=[{"do":"type","from":[2560,1848],"px":820,"at":[770,1072],"d":420,"h":128}]),
 screen("Step 5","Put it online",[small("publish.png","threadandpine.example"),big("live_low.png",LIVE,512,crop=[0,184,3040,2208])],
  [T(1,"click","Click Publish, twice",[590,220],win=0,box=[2656,192,480,128],cur=[.7,.6]),T(2,"get","A page Google can find",[130,1120])],what="Google can take days or weeks to show it."),
 screen("Step 6","Check it for free",[big("ys_720.png","yummyseo.com",366,crop=[0,0,2880,2150])],
  [T(1,"type","Type your website",[580,754],box=[800,1060,1280,160],line=False),T(2,"click","Click the button",[560,880],box=[800,1284,1280,160],cur=[.3,.6],line=False)],icon="icon_ys.png",max=80,what="It shows what is broken, and how to fix it.",says="We made this one.",follow="Follow for more SEO like this.",follow_y=1144)]
meta={k:v for k,v in json.loads((H/"carousel.json").read_text(encoding="utf8")).items() if k!="slides"}
meta["proof"]="25 Dec 2026: Thread and Pine is made up. The page was built, published and opened in a throwaway WordPress 7.2 on this Mac (capture.py wp); the address in the window is the made-up shop's. The Google page is a real capture of google.com, signed out. The dress is a drawing I made. Google says suggestions reflect real searches (support.google.com/websearch/answer/7368877) and that alt text is the most important attribute for an image (developers.google.com/search/docs/appearance/google-images). The YummySEO form is live; from this network it asked for a free account."
save(H,meta,S)
