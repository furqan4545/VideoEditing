import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=39.60; FT=lambda f:T0+f/30
S=bpy.context.scene; _k=open(HERE+'/kitchen_final.py').read(); exec(_k[_k.index('def kitchen_set'):_k.index('kitchen_set()\n# ')]); kitchen_set(); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('measuring_tape')]]
W_=Actor('W',(.0,.10),7,hairs=O.get('h',1)); W_.hand('L','grip',(60,74,40)); W_.hand('R','under',(14,18,10),kind='palm'); KN=chefknife(.335); k=KN['k']; TX=Vector((0,-.215,1.235))
# the knife lies across her hands, blade to our left, the flat side with the name towards her and us
def kM(t): s=math.sin(t*1.25); R=Matrix.Rotation(math.radians(-3+1.2*s),4,'Y')@Matrix.Rotation(math.radians(58),4,'X')@Matrix.Rotation(math.radians(-90),4,'Z'); return Matrix.Translation(TX+Vector((0,0,.004*math.sin(t*1.6))))@R
un=hide_all(); GP={}
for f in FR:
    t=FT(f); a=W_; a.start(); rot(a.rig,'spine02','Y',1.0*math.sin(t*1.3)); rot(a.rig,'spine03','Z',1.3*math.sin(t*1.05)); M=kM(t); GP[f]=M; u=ss(t,40.95,41.5); tg=(M@Vector((0,-.05,0))).lerp(Vector((.10,-1.5,1.86)),u*.8); a.look(tg,.84,roll=5+2*math.sin(t*1.1))
    h=M@Vector((.0,.115,0)); ax=(M.to_3x3()@Vector((0,-1,0))).normalized(); up=(M.to_3x3()@Vector((0,0,1))).normalized(); a.fingers('L','grip'); a.reach('L',('grip',hframe(h,(-.30,-.55,.62),ax)),(.9,.15,-1)); a.fingers('R','under'); b=M@Vector((.004,-.075,-.007)); a.reach('R',('under',hframe(b,(.10,-.90,.10),(-1,-.10,.0))),(-.9,.15,-1)); a.save(f)
un(); W_.ready(FR)
for f in FR: keyobj(KN,f,GP[f]@Matrix.Scale(k,4))
cycles(RW,RH,SP); hdri('brown_photostudio_02',.55,0); area((-1.5,-2.2,2.3),(0,0,1.45),1.4,40,(1,.95,.88)); area((1.7,-1.6,1.9),(0,0,1.4),1.2,17,(1,.96,.92)); area((.9,1.3,2.3),(0,.1,1.55),.7,30,(1,.92,.80)); area((0,-.9,.9),(0,0,1.5),.6,3,(1,.97,.93))
c=camera((.0,-2.5,1.60),(0,0,1.475),.98,2.5,3.2,2.44)
def step(f):
    S.frame_set(f); t=FT(f); u=ss(t,39.9,41.9); c.data.lens=36*2.5/(1.0-.06*u); S.render.use_motion_blur=False; W_.expr(t,(40.35,41.05),mouthSmile=.12+.22*ss(t,40.5,41.3),cheekSquint=.25+.25*ss(t,40.5,41.3),browInnerUp=.22*ss(t,40.1,40.7),eyeWide=-.22); bpy.context.view_layer.update(); W_.follow()
film(OUT,FR,step,RW,RH,SP)
