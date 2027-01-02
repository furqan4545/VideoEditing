"""STARTER SCENE: one person holds something flat up to the camera, and the next scene opens inside it. Copy this file, rename it, change the marked lines.
quick look:  ./btest.sh starter.py 540 960 24 "$PWD/out/starter_t" "[0,30,59]" "dict(h=.4)"      pixel track:  ./btest.sh starter.py 540 960 8 "$PWD/out/x" "range(60)" "dict(track=1,h=.02)"
"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from parts3d import *
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}
NAME='starter'; T0=0.0; FT=lambda f:T0+f/30                                      # <- clip name, film second of frame 0
S=bpy.context.scene; kitchen()                                                   # <- the place. Without kitchen(): only the light photo behind her, e.g. hdri('warm_restaurant',.8,120)
W_=Actor('W',(0,0),0,hairs=O.get('h',1))                                         # <- who: YOU, W, M, or your own SPEC (references/people.md)
W_.hand('R','hold',(-2,3,3),thumb=[('n',22)],kind='palm'); W_.hand('L','rest',(24,30,16),thumb=[('f',0)],kind='palm')
P=Plate('card',.105,.150,img=O.get('img','starter_card.png'))                    # <- the thing: 'phone' or 'card', size in metres, picture in tex/
V_=View(); E0=V_.eye; US=V_.cam.copy(); P0=V_.at(540,1005,.74)                   # <- where the thing stands: pixel x, y, metres from the camera
UP=lambda t: ss(t,.10,.70)
def pM(t): u=UP(t); return Matrix.Translation(P0+Vector((.02,.10,-.16))*(1-u)+Vector((.0006*math.sin(t*1.3),.0012*math.sin(t*.9),.0007*math.sin(t*1.9+1))))@Matrix.Rotation(math.radians(24*(1-u)),4,'Z')      # she lifts it up, then it stays still
def her(t):
    a=W_; a.start(); u=ss(t,.55,.95); rot(a.rig,'spine02','Y',.8*math.sin(t*1.45+1)); rot(a.rig,'spine03','Z',20+.9*math.sin(t*1.2+2)); rot(a.rig,'spine03','X',3.5); rot(a.rig,'clavicle.R','Z',14); a.fingers('L','rest')
    a.look((pM(t).to_translation()+Vector((.06,0,.06))).lerp(US,u),.84,roll=2.5+1.8*math.sin(t*1.25),body=0)
def arm(t): M=pM(t); a=W_; a.fingers('R','hold'); R=M.to_3x3(); a.reach('R',('hold',hframe(M@Vector((.014,P.h2+.012,-P.h/2+.037)),R@Vector((-.30,.05,1)),R@Vector((1,0,.30)))),(-.75,.25,-1))
un=hide_all(); eyes_to(W_,E0,her,1.2)
for f in FR: t=FT(f); her(t); arm(t); W_.save(f)
un(); W_.ready(FR)
for f in FR: keyobj(P.root,f,pM(FT(f)))
cycles(RW,RH,SP); day_light(); c=V_.make()
def step(f):
    S.frame_set(f); t=FT(f); S.render.use_motion_blur=False; y=ss(t,.7,1.1); W_.expr(t,(.35,1.55),mouthSmile=.08+.20*y,cheekSquint=.12+.22*y,eyeWide=-.18); bpy.context.view_layer.update(); W_.follow()
if O.get('track'): write_track(NAME,FR,lambda f: dict(door=[*px_of(c,P.root.matrix_world@P.corners()[0]),*px_of(c,P.root.matrix_world@P.corners()[1])]))
else: film(OUT,FR,step,RW,RH,SP)
