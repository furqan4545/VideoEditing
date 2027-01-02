import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; import props
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=10.40; FT=lambda f:T0+f/30
S=bpy.context.scene; lin=lambda a,b,u:[x+(y-x)*u for x,y in zip(a,b)]
# ---------- the new kitchen
def kitchen_set():
    cream=mat('cream',Base_Color=(.66,.60,.49),Roughness=.42,Coat_Weight=.15); brass=mat('brass',Base_Color=(.72,.46,.16),Metallic=1.0,Roughness=.26); wall=mat('wall',Base_Color=(.72,.68,.61),Roughness=.9); white=mat('white',Base_Color=(.80,.79,.76),Roughness=.5); oak=tex_mat('oak','wood_table_001',1.1,.62,2.35,.35,90,.38)
    tile=bpy.data.materials.new('tile'); nt=tile.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(90),0,0); b=N('ShaderNodeTexBrick'); b.inputs['Scale'].default_value=1.0; b.inputs['Brick Width'].default_value=.20; b.inputs['Row Height'].default_value=.075; b.inputs['Mortar Size'].default_value=.0028; b.inputs['Mortar Smooth'].default_value=.3; b.inputs['Color1'].default_value=(.62,.64,.58,1); b.inputs['Color2'].default_value=(.50,.54,.49,1); b.inputs['Mortar'].default_value=(.55,.52,.46,1); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; bm=N('ShaderNodeBump'); bm.inputs['Strength'].default_value=.35; bm.inputs['Distance'].default_value=.004; mx=N('ShaderNodeMath'); mx.operation='SUBTRACT'; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],b.inputs[0]); L(tc.outputs['Object'],n.inputs[0]); L(b.outputs['Color'],p.inputs['Base Color']); L(n.outputs[0],mx.inputs[0]); L(b.outputs['Fac'],mx.inputs[1]); L(mx.outputs[0],bm.inputs['Height']); L(bm.outputs[0],p.inputs['Normal']); p.inputs['Roughness'].default_value=.12
    def front(x0,x1,z0,z1,y,handle=None):                                         # a shaker door: frame and a sunk panel
        g=.0025; x0+=g; x1-=g; z0+=g; z1-=g; w=.062; box('f',(x0,y-.019,z0),(x1,y-.008,z1),cream,.001); [box('f',a,b_,cream,.0022) for a,b_ in (((x0,y-.026,z0),(x0+w,y-.008,z1)),((x1-w,y-.026,z0),(x1,y-.008,z1)),((x0+w,y-.026,z1-w),(x1-w,y-.008,z1)),((x0+w,y-.026,z0),(x1-w,y-.008,z0+w)))]
        if handle: hx,hz,vert=handle; box('h',(hx-(.005 if vert else .065),y-.056,hz-(.065 if vert else .005)),(hx+(.005 if vert else .065),y-.046,hz+(.065 if vert else .005)),brass,.004); [box('h',(hx+dx-.004,y-.05,hz+dz-.004),(hx+dx+.004,y-.02,hz+dz+.004),brass,.001) for dx,dz in (((0,-.05),(0,.05)) if vert else ((-.05,0),(.05,0)))]
    Y=1.35; box('wall',(-3,Y+.62,-.1),(3,Y+.7,3.2),wall,0); bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0)); bpy.context.object.data.materials.append(tex_mat('floor','wood_floor',.6,.8,1.4))
    box('ceil',(-3,-4,2.95),(3,3,3.0),white,0); box('wl',(-2.6,-3.5,0),(-2.5,3,3),wall,0); box('wr',(2.5,-.2,0),(2.6,3,3),wall,0)
    xs=np.arange(-2.2,2.3,.55)
    for a,b_ in zip(xs[:-1],xs[1:]): box('car',(a,Y,.1),(b_,Y+.6,.90),cream,0); front(a,b_,.12,.70,Y,((a+b_)/2,.62,False)); front(a,b_,.70,.895,Y,((a+b_)/2,.80,False))
    box('top',(-2.3,Y-.03,.90),(2.3,Y+.62,.94),oak,.004); box('tiles',(-2.3,Y+.605,.94),(2.3,Y+.62,2.2),tile,0)
    U=Y+.27                                                                       # upper units left of the window, an oak shelf right of it
    for a,b_ in ((-1.75,-1.2),(-1.2,-.65),(-.65,-.10)): box('ucar',(a,U,1.50),(b_,U+.34,2.42),cream,0); front(a,b_,1.50,2.42,U,(b_-.05 if a<-1 else a+.05,1.60,True))
    box('corn',(-1.78,U-.03,2.42),(-.07,U+.34,2.47),cream,.004); box('cornb',(-1.78,U-.01,1.47),(-.07,U+.34,1.50),cream,.003)
    wx0,wx1,wz0,wz1=.10,1.02,1.10,2.20; lightm=bpy.data.materials.new('day'); nt=lightm.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); r=N('ShaderNodeValToRGB'); g=N('ShaderNodeSeparateXYZ'); tc=N('ShaderNodeTexCoord'); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=3; ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; L(tc.outputs['Generated'],g.inputs[0]); L(tc.outputs['Object'],nz.inputs[0]); L(nz.outputs[0],ad.inputs[0]); L(g.outputs['Z'],ad.inputs[2]); L(ad.outputs[0],r.inputs[0]); cr=r.color_ramp; cr.elements[0].position=.35; cr.elements[0].color=(.06,.13,.035,1); cr.elements[1].position=1.05; cr.elements[1].color=(.75,.88,1,1); q=cr.elements.new(.68); q.color=(.28,.42,.14,1); L(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=3.2; L(e.outputs[0],o.inputs[0]); box('view',(wx0,Y+.59,wz0),(wx1,Y+.60,wz1),lightm,0)
    for a,b_ in (((wx0-.05,Y+.55,wz0-.05),(wx0+.012,Y+.62,wz1+.05)),((wx1-.012,Y+.55,wz0-.05),(wx1+.05,Y+.62,wz1+.05)),((wx0,Y+.55,wz1-.012),(wx1,Y+.62,wz1+.05)),((wx0-.07,Y+.50,wz0-.06),(wx1+.07,Y+.62,wz0-.012)),(((wx0+wx1)/2-.018,Y+.56,wz0),((wx0+wx1)/2+.018,Y+.60,wz1)),((wx0,Y+.56,1.66),(wx1,Y+.60,1.69))): box('win',a,b_,white,.004)
    box('shelf',(1.18,Y+.36,1.56),(2.2,Y+.61,1.60),oak,.003)
    def put(n,at,turn=0,sc=1): e=load_ph(n); e.location=at; e.rotation_euler[2]=math.radians(turn); e.scale=(sc,)*3; return e
    put('brass_pot_01',(-.95,Y+.34,.94),20,.95); put('potted_plant_04',(.30,Y+.50,wz0-.012),0,.95); put('ceramic_vase_02',(1.42,Y+.48,1.60),30,.85); put('pot_enamel_01',(1.35,Y+.3,.94),15,1.1); put('wooden_bowl_01',(.55,Y+.28,.94),10,.95); [put('lemon',(.55+x,Y+.28+y,1.0+z),a) for x,y,z,a in ((-.05,0,.0,20),(.05,.03,.0,80),(0,-.05,.005,140),(.01,.01,.055,10))]
    # the island they stand at
    box('itop',(-1.7,-.70,.90),(1.7,-.20,.94),oak,.005); xs=np.arange(-1.65,1.7,.66); [front(a,b_,.1,.895,-.655,None) for a,b_ in zip(xs[:-1],xs[1:])]; box('icar',(-1.65,-.65,.0),(1.65,-.25,.90),cream,0)
    t=put('measuring_tape_01',(.33,-.48,.94),118,1.0)
    la=load_ph('hanging_industrial_lamp'); la.location=(.0,1.0,3.25); la.scale=(.62,)*3
kitchen_set()
# ---------- the people
YOU=Actor('YOU',(-.345,.045),36,hairs=O.get('h',1)); W_=Actor('W',(.365,.05),-38,hairs=O.get('h',1)); M_=Actor('M',(.525,.56),-17,z=.045,hairs=O.get('h',1)); ALL=[YOU,W_,M_]
YOU.hand('R','drill',(62,74,40),{2:(40,58,30)}); YOU.hand('R','flat',(10,14,8),kind='palm'); YOU.hand('L','neck',(40,54,30)); YOU.hand('L','open',(18,24,12),kind='palm')
W_.hand('L','under',(16,20,12),kind='palm'); W_.hand('R','body',(38,50,28))
M_.hand('L','flat',(14,18,10),kind='palm')
dr=load_ph('Drill_01'); BO=knifebox(); DG=Vector((.018,0,.088))
def drillM(t):
    u=ss(t,10.75,11.42); p=Vector(lin((-.315,-.22,1.19),(-.305,-.30,.9405),u)); yaw=math.radians(lin((62,),(38,),u)[0]); pit=math.radians(lin((-9,),(0,),u)[0]); return Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pit,4,'Y')
B0=Vector((.03,-.275,.9405)); B1=Vector((.055,-.215,1.12)); B2=Vector((.125,-.17,1.135))
def botM(t):
    u=ss(t,12.72,13.95); v=ss(t,14.75,15.5); p=B0.lerp(B1,u)+Vector((0,-.02,.05))*math.sin(math.pi*u); p=p.lerp(B2,v); tilt=math.radians(5.5*math.sin(math.pi*u)-4*u*(1-v)); return Matrix.Translation(p)@Matrix.Rotation(tilt,4,'Y')@Matrix.Rotation(math.radians(-6+4*u),4,'Z')
def mixM(A_,B_,u): return Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1))
CAMP=Vector((0,-3.15,1.50))
def you(t):
    a=YOU; a.start(); D=drillM(t); B=botM(t); sway=1.2*math.sin(t*1.7)
    rot(a.rig,'spine02','Y',.8*math.sin(t*1.3)); bp=lambda c,w: math.exp(-((t-c)/w)**2); rot(a.rig,'spine03','X',8*bp(11.45,.38)+11*bp(12.72,.42)+3*bp(14.2,.6)); rot(a.rig,'spine03','Z',sway*.4-4*ss(t,12.2,13)+10*ss(t,12.9,13.9))
    g=ss(t,11.55,12.25); h=ss(t,12.5,13.1); k=ss(t,13.5,14.1); tg=Vector(lin(CAMP,B.to_translation()+Vector((0,0,.2)),g)).lerp(W_.head_world()@W_.eye_l,max(h,0)) if g<1 or h>0 else B.to_translation()+Vector((0,0,.2)); a.look(tg,.72,roll=2.2*math.sin(t*1.1)-2)
    r=ss(t,11.52,11.95); tdr=('drill',hframe(D@DG,D.to_3x3()@Vector((-1,0,0)),D.to_3x3()@Vector((.10,0,1)))); rest=hframe((-.475,-.262,.946),(.18,-1,-.02),(1,.18,.0))
    if r<=0: a.fingers('R','drill'); a.reach('R',tdr,(-.6,.5,-1))
    else:                                                                         # lets go of the drill, the palm comes down next to it
        a.fingers('R','drill','flat',r); m1=tdr[1]@a.HF['drill'].inverted(); m2=rest@a.HF['flat'].inverted(); m=mixM(m1,m2,r); m.translation+=Vector((-.05,.05,.07))*math.sin(math.pi*r); a.HF['tmp']=Matrix(); a.reach('R',('tmp',m),(-.6,.5,-1))
    nk=hframe(B@Vector((-.012,.004,.300)),(.45,-.80,0) if False else B.to_3x3()@Vector((.55,-.83,.06)),B.to_3x3()@Vector((0,0,1))); side=hframe((-.150,-.035,.865),(.10,-.28,-1),(-.72,-.62,.05)); ap=ss(t,12.05,12.66); rl=ss(t,14.42,14.66); aw=ss(t,14.52,15.35)
    away=side; m0=side@a.HF['open'].inverted(); m1=nk@a.HF['neck'].inverted(); m2=away@a.HF['open'].inverted()
    if aw<=0: m=mixM(m0,m1,ap); m.translation+=Vector((-.02,.0,.06))*math.sin(math.pi*ap)
    else: m=mixM(m1,m2,aw); m.translation+=Vector((-.05,.02,.04))*math.sin(math.pi*aw)
    if t<14.42: a.fingers('L','open','neck',ss(t,12.35,12.72))
    else: a.fingers('L','neck','open',rl)
    a.HF['tmp']=Matrix(); a.reach('L',('tmp',m),(.25,.55,-1))
def wom(t):
    a=W_; a.start(); B=botM(t); rot(a.rig,'spine02','Y',.9*math.sin(t*1.45+1)); rot(a.rig,'spine03','Z',1.0*math.sin(t*1.2+2))
    p0=Vector((-1.1,.35,1.95)); p1=YOU.head_world()@YOU.eye_l; p2=B.to_translation()+Vector((0,-.02,.17)); g=ss(t,11.3,12.1); h=ss(t,13.0,13.6); k=ss(t,14.75,15.3); a.look(p0.lerp(p1,g).lerp(p2,h*(1-.75*k)),.66,roll=3.0+2*math.sin(t*1.2))
    ar=ss(t,13.15,14.05); up=hframe(B@Vector((.006,0,-.002)),(-.70,-.10,.10) if False else (-.80,-.38,.04),(.38,-.80,.0)); m1=up@a.HF['under'].inverted(); m0=hframe((.34,-.10,1.06),(-.35,-.93,0),(.9,-.35,.25))@a.HF['under'].inverted(); m=mixM(m0,m1,ar); m.translation+=Vector((.02,0,-.05))*math.sin(math.pi*ar); a.HF['tmp']=Matrix(); a.fingers('L','under'); a.reach('L',('tmp',m),(.7,.35,-1))
    bd=hframe(B@Vector((0,0,.105)),(-.52,-.80,.05),(0,0,1)); m1=bd@a.HF['body'].inverted(); m0=hframe((.20,.02,1.08),(-.45,-.88,0),(-.45,.2,.9))@a.HF['body'].inverted(); m=mixM(m0,m1,ar); m.translation+=Vector((.05,.03,0))*math.sin(math.pi*ar); a.fingers('R','body'); a.reach('R',('tmp',m),(-.2,.9,-1))
def man(t):
    a=M_; a.start(); B=botM(t); rot(a.rig,'spine02','Y',.8*math.sin(t*1.25+2)); p1=YOU.head_world()@YOU.eye_l; p2=B.to_translation()+Vector((0,0,.15)); h=ss(t,13.2,13.9)*(1-ss(t,14.9,15.4)); a.look(Vector((-.3,1.2,2.2)).lerp(p1,ss(t,11.1,11.9)).lerp(p2,h),.6,roll=-3+2*math.sin(t*1.3))
un=hide_all()
for f in FR:
    t=FT(f); you(t); YOU.save(f); man(t); wom(t); W_.save(f); M_.save(f)
un()
for a in ALL: a.ready(FR)
for f in FR: keyobj(dr,f,drillM(FT(f))); keyobj(BO,f,botM(FT(f)))
# ---------- light and camera
cycles(RW,RH,SP); hdri('brown_photostudio_02',.55,0); area((-2.0,-2.6,2.5),(0,0,1.3),1.6,62,(1,.95,.88)); area((2.2,-2.0,2.2),(.2,0,1.3),1.4,24,(1,.97,.93)); area((.56,1.75,1.75),(0,-.2,1.2),.9,34,(.88,.94,1)); area((-.6,1.1,2.75),(-.2,0,1.4),.8,22,(1,.9,.75))
c=camera(CAMP,(0.03,0,1.40),1.90,3.15,4.0,3.02); c0=c.rotation_euler.copy()
def step(f):
    S.frame_set(f); t=FT(f); u=ss(t,10.6,15.4); c.data.lens=36*3.15/(1.90-.20*u)/(O.get('wide',1)); c.location=CAMP+Vector((.02*math.sin(t*.9),0,-.03*u)); c.rotation_euler=(Vector((.03+.01*u,0,1.40-.02*u))-c.location).to_track_quat('-Z','Y').to_euler()
    S.render.use_motion_blur=False; j=ss(t,13.2,14.2)
    YOU.expr(t,(11.7,13.55,15.0),mouthSmile=.10*ss(t,11.0,11.6)+.08*j,cheekSquint=.15*j); W_.expr(t,(10.9,12.6,14.5),mouthSmile=.16*j,cheekSquint=.25*j,browInnerUp=.35*ss(t,13.1,13.6)*(1-.5*ss(t,14.6,15.2)) if 'browInnerUp' in W_.f0 else 0); M_.expr(t,(11.4,13.0,14.8),mouthSmile=.12*j,cheekSquint=.15*j)
    bpy.context.view_layer.update(); [a.follow() for a in ALL]
from bpy_extras.object_utils import world_to_camera_view as w2c
if O.get('track'):
    un=hide_all(); R={}
    for f in FR:
        S.frame_set(f); t=FT(f); u=ss(t,10.6,15.4); c.data.lens=36*3.15/(1.90-.20*u); c.location=CAMP+Vector((.02*math.sin(t*.9),0,-.03*u)); c.rotation_euler=(Vector((.03+.01*u,0,1.40-.02*u))-c.location).to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update(); M=BO.matrix_world; rt=c.matrix_world.to_3x3()@Vector((1,0,0)); px=lambda v:(lambda q:(round(q.x*1080,2),round((1-q.y)*1920,2)))(w2c(S,c,v)); ax=M.to_3x3()@Vector((0,0,1)); pr=[(.0405,.070),(.0405,.150),(.0405,.230),(.0405,.310)]
        R[f]=[px(M@Vector((0,0,z))-rt*r) for r,z in pr]+[px(M@Vector((0,0,z))+rt*r) for r,z in pr[::-1]]+[px(M@Vector((0,0,.372)))]
    json.dump(R,open(HERE+'/out/kit2.json','w')); print('TRACK',len(R),R[FR[-1]])
else:
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
