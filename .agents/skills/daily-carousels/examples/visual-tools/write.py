"""The free tools slideshow, the look Ali approved on 25 Dec 2026. capture.py makes the pictures, this file writes carousel.json."""
import json, sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from slides import T, big, small, save
S=[
 dict(type='cover',title=['6 free apps','that do the job','==of paid ones.=='],y=565,wall=[dict(src='ex_720.png',icon='icon_ex.png'),dict(src='sq_960.png',icon='icon_sq.png'),dict(src='hp_720.png',icon='icon_hp.png',zoom=1.24),dict(src='bp0_620.png',icon='icon_bp.png',icon_bg='#111827'),dict(src='ys_520.png',icon='icon_ys.png'),dict(src='yo_960.png',icon='icon_yo.png',zoom=1.24)]),
 dict(type='screen',step='Tool 1 of 6',icon='icon_ex.png',title='Excalidraw',what='A board to draw your plans.',was='Miro Starter, $8 a month',tint='#cdc8ff',
  windows=[big('ex_720.png','excalidraw.com',385)],
  tags=[T(1,'click','Click the square',[476,548],box=[876,80,144,144],cur=[.6,.6]),T(2,'click','Drag a box',[130,1000],box=[320,1088,680,404],cur=[.97,.93]),T(3,'get','You get a plan',[606,822])]),
 dict(type='screen',step='Tool 2 of 6',icon='icon_sq.png',title='Squoosh',what='Makes photos small.',was='TinyPNG Pro,|$3.25 a month',tint='#ffbfd8',
  windows=[small('sq0_620.png','squoosh.app'),big('sq_960.png','squoosh.app',498)],
  tags=[T(1,'click','Pick a photo',[640,424],win=0,box=[1010,1190,460,400],cur=[.93,.42],line=False),T(2,'get','You get a small photo',[120,1098]),T(3,'click','Click to save',[590,985],box=[3532,2490,250,262])],
  lens=[{'do':'get','from':[2968,2612],'px':466,'at':[330,922],'d':300,'box':[2776,2516,480,196]}]),
 dict(type='screen',step='Tool 3 of 6',icon='icon_hp.png',zoom=1.24,title='Hoppscotch',what='Checks if an API works.',was='Postman Solo, $9 a month',tint='#adf0d2',
  windows=[big('hp_720.png','hoppscotch.io',385)],
  tags=[T(1,'type','Type your API address',[150,530],box=[480,620,1370,132]),T(2,'click','Click Send',[690,742],box=[1864,620,316,132],cur=[.6,.6],line=False),T(3,'get','You get 200: it works',[470,1150])],
  lens=[{'do':'get','from':[236,1238],'px':440,'at':[776,990],'d':300,'box':[60,1208,356,60]}]),
 dict(type='screen',step='Tool 4 of 6',icon='icon_bp.png',icon_bg='#111827',title='BentoPDF',what='Joins your PDFs.',was='Adobe Acrobat',tint='#bccaff',
  windows=[small('bp0_620.png','bentopdf.com/merge-pdf'),big('bp_720.png','bentopdf.com/merge-pdf',512)],
  tags=[T(1,'click','Pick your PDFs',[600,452],win=0,box=[136,1272,2208,764],cur=[.72,.3],line=False),T(2,'click','Click Merge PDFs',[140,990],box=[132,1772,2616,192],cur=[.3,.5]),T(3,'get','You get one PDF',[590,1050])],
  pages=[dict(src='page2.png',x=760,y=720,w=210),dict(src='page1.png',x=690,y=770,w=210)]),
 dict(type='screen',step='Tool 5 of 6',icon='icon_ys.png',title='YummySEO',what='Finds what is broken on your website.',says='We made this one.',tint='#ffce9e',
  windows=[small('ys_520.png','yummyseo.com',crop=[0,0,2080,1696]),big('fix.png','yummyseo.com',560)],
  tags=[T(1,'type','Type your website',[590,190],win=0,box=[400,840,1280,160]),T(2,'click','Click the button',[600,432],win=0,box=[400,1064,1280,160],cur=[.7,.5],line=False),T(3,'get','You get the problem',[124,772]),T(4,'get','You get the fix',[124,962])],
  lens=[{'do':'get','from':[374,519],'px':626,'at':[442,896],'d':664,'h':60},{'do':'get','from':[484,891],'px':850,'at':[540,1088],'d':834,'h':74}]),
 dict(type='screen',step='Tool 6 of 6',icon='icon_yo.png',zoom=1.24,title='YummyOrange',max=66,what='Turns PNG into JPG, on your Mac.',says='We made this one.',tint='#ffbdd6',follow='Follow for more free tools like this.',follow_y=1184,
  windows=[small('yo0_800.png','yummyorange.com'),big('yo_960.png','yummyorange.com',500)],
  tags=[T(1,'click','Drag a file',[688,262],win=0,box=[230,620,330,330],cur=[.8,.8]),T(2,'type','Hold Shift',[704,392],win=0,box=[746,2032,222,196],line=False),T(3,'click','Let go on JPG',[116,650],box=[1560,690,720,300],cur=[.62,.6]),T(4,'get','You get lake.jpg',[590,1000])],
  lens=[{'do':'get','src':'yo1_960.png','from':[2528,846],'px':1010,'at':[786,905],'d':384,'h':146}])]
save(H, {k: v for k, v in json.loads((H / "carousel.json").read_text(encoding="utf8")).items() if k != "slides"}, S)
