import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=63.70; FT=lambda f:T0+f/30
S=bpy.context.scene; BT=.99; CT=1.24                                              # bench top, top of the small drawer cabinet on it
# ---------- his bench: dark wood, a small cabinet for screws with brass knobs, his tape
dark=tex_mat('bench','wood_table_001',1.1,.55,1.25,.35,90,.40); cab=tex_mat('cab','wood_table_001',1.6,.58,1.55,.4,90,.44); cabv=tex_mat('cabv','wood_table_001',1.6,.58,1.25,.4,0,.44); brass=mat('brass',Base_Color=(.72,.46,.16),Metallic=1.0,Roughness=.26); gap=mat('gap',Base_Color=(.012,.008,.006),Roughness=.9)
box('top',(-1.3,-.95,BT-.06),(1.3,-.24,BT),dark,.006); X0,X1,Y0,Y1=-.292,-.012,-.505,-.29
box('cb',(X0+.006,Y0+.012,BT+.004),(X1-.006,Y1,CT-.014),gap,0); box('ct',(X0-.008,Y0-.010,CT-.016),(X1+.008,Y1+.006,CT),cab,.003); box('cl',(X0,Y0,BT),(X0+.014,Y1,CT-.016),cabv,.002); box('cr',(X1-.014,Y0,BT),(X1,Y1,CT-.016),cabv,.002); box('cm',(X0,Y0,BT),(X1,Y1,BT+.014),cab,.002); xm=(X0+X1)/2; box('cv',(xm-.006,Y0+.001,BT),(xm+.006,Y1,CT-.016),cabv,.001)
H=(CT-.016-BT-.014)/3
for r in range(3):
    for a,b in ((X0+.014,xm-.006),(xm+.006,X1-.014)):
        z=BT+.014+r*H; box('dr',(a+.002,Y0-.003,z+.002),(b-.002,Y0+.10,z+H-.003),cab,.0025); k=lathe('kn',[(0,0),(.0035,0),(.0035,.007),(.0085,.012),(.0092,.016),(.006,.0195),(0,.0200)],32); k.data.materials.append(brass); k.matrix_world=Matrix.Translation(((a+b)/2,Y0-.003,z+H/2))@Matrix.Rotation(math.radians(90),4,'X')
tp=load_ph('measuring_tape_01'); tp.location=(.155,-.44,BT); tp.rotation_euler[2]=math.radians(112)
# ---------- him and the two gifts
Y=Actor('YOU',(0,0),0,hairs=O.get('h',1)); Y.hand('R','neck',(66,82,44),thumb=[('n',32),('n',18),('n',14),('f',-22)]); Y.hand('R','open',(18,24,12),kind='palm'); Y.hand('R','under',(16,20,12),kind='palm'); Y.hand('L','box',(40,54,30),thumb=[('n',-26),('n',-10),('n',-8)])
BO=bottle(); KB=knifebox(); CAMP=Vector((0,-2.05,1.467)); PX=1687.
def mixM(A_,B_,u): return Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1))
wg=lambda t: ss(t,64.65,65.1)*(1-ss(t,66.1,66.55))*math.sin((t-64.75)*2*math.pi/1.5)          # weighing: one up, the other down
def botM(t):
    u=ss(t,66.5,67.12); p=Vector((-.142,-.42,1.340)).lerp(Vector((-.150,-.405,CT+.0005)),u)+Vector((0,-.01,.018))*math.sin(math.pi*u); w=wg(t); p.z+=.020*w; return Matrix.Translation(p)@Matrix.Rotation(math.radians(5),4,'Z')@Matrix.Rotation(math.radians(1.6*w),4,'Y')
def boxM(t):
    u=ss(t,67.1,67.95); p=Vector((.150,-.42,1.236)).lerp(Vector((.112,-.462,1.226)),u); w=wg(t); p.z+=-.020*w+.0016*math.sin(t*2.1); return Matrix.Translation(p)@Matrix.Rotation(math.radians(-5+2*u),4,'Z')@Matrix.Rotation(math.radians(1.6*w),4,'Y')
def you(t):
    a=Y; a.start(); B=botM(t); K=boxM(t); dn=ss(t,66.5,67.1)*(1-ss(t,67.25,67.85)); fw=ss(t,67.2,67.95); nod=math.exp(-((t-67.78)/.17)**2)+.45*math.exp(-((t-68.2)/.15)**2)
    rot(a.rig,'spine02','Y',.5*math.sin(t*1.3)+.8*wg(t)); rot(a.rig,'spine03','X',3*dn+5*fw); rot(a.rig,'spine03','Z',.5*math.sin(t*1.1)+5.5*fw-2*dn); rot(a.rig,'head','X',6.5*nod)
    eye=Vector(CAMP)+Vector((0,0,.06)); b=B@Vector((0,-.03,.215)); k=K@Vector((0,-.02,.265)); tg=eye.lerp(b,ss(t,64.55,64.95)).lerp(k,ss(t,65.35,65.8)).lerp(b,ss(t,66.25,66.65)).lerp(eye,ss(t,67.15,67.55)); a.look(tg,.70,roll=1.6*math.sin(t*1.1)-1.5)
    gL=hframe(K@Vector((.021,-.014,.300)),K.to_3x3()@Vector((-.02,-1,.05)),K.to_3x3()@Vector((0,.05,1))); a.fingers('L','box'); a.reach('L',('box',gL),(.55,.35,-1))
    nk=hframe(B@Vector((0,0,.262)),B.to_3x3()@Vector((.16,-.98,.05)),B.to_3x3()@Vector((0,.05,1))); rl=ss(t,67.10,67.34); b1=ss(t,67.20,67.58); b2=ss(t,67.46,68.08)
    m1=nk@a.HF['neck'].inverted(); m2=hframe((-.165,-.215,1.385),(.62,-.75,.10),(.1,.1,1))@a.HF['open'].inverted(); m3=hframe(K@Vector((-.006,.0,-.003)),(.72,-.68,.03),(-.68,-.72,.0))@a.HF['under'].inverted(); m=mixM(mixM(m1,m2,b1),m3,b2); m.translation+=Vector((-.015,.0,.012))*math.sin(math.pi*b1)+Vector((0,.02,-.035))*math.sin(math.pi*b2)
    a.fingers('R','neck','open',rl) if b2<=0 else a.fingers('R','open','under',b2); a.HF['tmp']=Matrix(); a.reach('R',('tmp',m),(-.55,.35,-1))
un=hide_all()
for f in FR: you(FT(f)); Y.save(f)
un(); Y.ready(FR)
for f in FR: keyobj(BO,f,botM(FT(f))); keyobj(KB,f,boxM(FT(f)))
# ---------- light and camera: the room of his portrait
cycles(RW,RH,SP); w=hdri('carpentry_shop_02',1.0,96.5); [setattr(n.inputs['Rotation'],'default_value',(math.radians(-5.6),0,math.radians(96.5))) for n in w.node_tree.nodes if n.bl_idname=='ShaderNodeMapping']; ey,ez=-.154,1.742; T=(0,ey,ez-.05)
Ls=[area((-1.1,ey-.8,ez+.45),T,1.2,15,(1,.95,.88)),area((1.3,ey-.6,ez+.1),T,1.4,3.5,(.86,.92,1)),area((.5,ey+1.2,ez+.75),T,.9,13,(1,.92,.82)),area((-.5,-1.75,1.75),(0,-.4,1.3),.9,7,(1,.95,.88)),area((-.9,.75,1.5),(-.1,-.3,1.35),.6,7,(1,.9,.78))]; [setattr(l,'visible_camera',False) for l in Ls]
c=camera(CAMP,(0,0,CAMP.z),1920/PX,1.63,5.6,1.75)
def cam(t): u=ss(t,64.7,67.6); c.data.lens=36*1.63/(1920/PX)*(1+.022*u)
def step(f):
    S.frame_set(f); t=FT(f); cam(t); S.render.use_motion_blur=False; j=ss(t,67.3,67.9); th=ss(t,64.7,65.2)*(1-ss(t,67.0,67.5))
    Y.expr(t,(64.62,65.55,66.42,67.32,68.28),mouthSmile=-.16*th+.26*j,cheekSquint=-.12*th+.28*j,browInnerUp=.25*th,eyeWide=-.14); bpy.context.view_layer.update(); Y.follow()
from bpy_extras.object_utils import world_to_camera_view as w2c
def rects():
    px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,v)); r=lambda P:[round(g(p[i] for p in P),1) for g,i in ((min,0),(min,1),(max,0),(max,1))]
    return dict(label=r([px(BO.matrix_world@Vector((.0381*math.sin(a),-.0381*math.cos(a),z))) for a in np.linspace(-1.25,1.25,9) for z in (.045,.125)]),box=r([px(KB.matrix_world@Vector((x,-.019,z))) for x in (-.047,.047) for z in (0,.372)]))
if O.get('track'):
    un=hide_all(); R={}; S.render.resolution_x,S.render.resolution_y=1080,1920
    for f in FR: S.frame_set(f); cam(FT(f)); bpy.context.view_layer.update(); R[f]=rects()
    json.dump(R,open(HERE+'/out/ask.json','w')); [print('PX',f,R[f]) for f in (FR[0],FR[min(30,len(FR)-1)],FR[-1])]
else: film(OUT,FR,step,RW,RH,SP)
