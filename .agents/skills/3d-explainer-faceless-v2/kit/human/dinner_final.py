import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=15.10; FT=lambda f:T0+f/30
S=bpy.context.scene; lin=lambda a,b,u:Vector([x+(y-x)*u for x,y in zip(a,b)]); mixM=lambda A_,B_,u: Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1))
TZ=.9405; DZ=-.285                                                               # they sit on high stools at the island of the new kitchen
_k=open(HERE+'/kitchen_final.py').read(); exec(_k[_k.index('def kitchen_set'):_k.index('kitchen_set()\n# ')]); kitchen_set(); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('measuring_tape')]]
for m in bpy.data.materials:
    if m.name=='day':
        r=[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB'][0].color_ramp; [setattr(e,'color',q) for e,q in zip(r.elements,((.004,.008,.016,1),(.012,.022,.05,1),(.03,.055,.13,1)))]; [n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission'][0].inputs[1].default_value=1.0
W_=Actor('W',(-.325,.10),40,z=DZ+.06,hairs=O.get('h',1)); M_=Actor('M',(.325,.10),-40,z=DZ+.03,hairs=O.get('h',1)); ALL=[W_,M_]
for a,s in ((W_,'R'),(M_,'L')): a.hand(s,'glass',(52,66,36),{2:(40,58,30),5:(60,74,44)})
W_.hand('L','flat',(14,18,10),kind='palm'); M_.hand('R','flat',(14,18,10),kind='palm')
GW,GM=WineGlass('gw'),WineGlass('gm'); BO=bottle(); BO.matrix_world=Matrix.Translation((.268,-.50,TZ))@Matrix.Rotation(math.radians(-14),4,'Z')
# --- table, candles, the room at night
linen=mat('linen',Base_Color=(.62,.58,.50),Roughness=.95,Sheen_Weight=.4); box('run',(-.15,-.702,TZ),(.15,-.198,TZ+.0025),linen,.001)
can=load_ph('brass_candleholders'); keep=[o for o in can.children_recursive if o.type=='MESH']; print('CANDLES',[(o.name,[round(v,2) for v in o.dimensions],[round(v,2) for v in o.matrix_world.translation]) for o in keep])
bpy.context.view_layer.update(); small=min(keep,key=lambda o:o.dimensions.x*o.dimensions.y*o.dimensions.z); [bpy.data.objects.remove(o) for o in keep if o is not small]; bpy.context.view_layer.update(); bb=np.array([(small.matrix_world@Vector(c))[:] for c in small.bound_box]); cx,cy=(bb[:,0].min()+bb[:,0].max())/2,(bb[:,1].min()+bb[:,1].max())/2; top=bb[:,2].max(); small.parent=None; M0=small.matrix_world.copy(); CS=.60; FLM=[]
def flame(at):
    p=spl([(.0005,0),(.0042,.006),(.0052,.013),(.0030,.026),(.0006,.040)],8); o=lathe('flame',p.tolist(),24); m=bpy.data.materials.new('fl'); nt=m.node_tree; nt.nodes.clear(); q=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.52,.16,1); e.inputs[1].default_value=38; t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.82; nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],q.inputs[0]); o.data.materials.append(m); o.location=at; l=bpy.data.lights.new('cl','POINT'); l.energy=1.3; l.color=(1,.60,.28); l.shadow_soft_size=.018; lo=bpy.data.objects.new('cl',l); S.collection.objects.link(lo); lo.location=Vector(at)+Vector((0,0,.022)); FLM.append((o,l,Vector(at)))
for i,(x,y) in enumerate(((-.055,-.40),(.060,-.33))):
    o=small if i==0 else small.copy(); 
    if i: S.collection.objects.link(o)
    o.matrix_world=Matrix.Translation((x,y,TZ+.0025))@Matrix.Scale(CS*(1 if i==0 else .86),4)@Matrix.Translation((-cx,-cy,-bb[:,2].min()))@M0; flame((x,y,TZ+.0025+(top-bb[:,2].min())*CS*(1 if i==0 else .86)-.004))
# --- what the glasses do: meet in the middle, go to the lips, come down
CL=Vector((0,-.16,TZ+.335)); RIM=Z0-.004+.112
def toast(sx): return Matrix.Translation(CL+Vector((sx*.0435,0,-.145)))@Matrix.Rotation(math.radians(-sx*7),4,'Y')
def lips(a,tilt):
    """rim on the lower lip, bowl tipped towards the face"""
    hd=a.head_world(); mo=hd@a.mouth_l; fw=(hd.to_3x3()@a.face_l).normalized(); yaw=math.atan2(fw.x,-fw.y); R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(math.radians(-tilt),4,'X'); return Matrix.Translation(mo+fw*.004+Vector((0,0,-.006)))@R@Matrix.Translation(Vector((0,-(-.0345),-RIM)) if False else Vector((0,-.0335,-RIM)))
def gl(a,sx,t):
    up=ss(t,15.10,16.02); bk=ss(t,16.22,16.86); dn=ss(t,17.28,18.05); ti=6+44*ss(t,16.62,17.02)*(1-ss(t,17.16,17.5)); lo=Matrix.Translation((sx*.150,-.165,TZ+.115+.004*math.sin(t*1.8+sx)))@Matrix.Rotation(math.radians(-sx*3),4,'Y'); A_=Matrix.Translation(CL+Vector((sx*.15,-.0,-.24)))@Matrix.Rotation(math.radians(sx*3),4,'Y'); b=.006*math.exp(-((t-16.07)/.05)**2); M=mixM(A_,toast(sx),up); M.translation.x+=sx*b
    if bk>0: M=mixM(M,lips(a,ti),bk); M.translation+=Vector((0,-.035,-.02))*math.sin(math.pi*bk)
    if dn>0: M=mixM(M,lo,dn); M.translation+=Vector((0,-.05,0))*math.sin(math.pi*dn)
    return M
GP={}
def act(a,sx,side,oth,t,f):
    a.start(); w=1.3 if sx<0 else 2.1; rot(a.rig,'spine02','Y',.9*math.sin(t*1.3+w)); rot(a.rig,'spine03','Z',1.1*math.sin(t*1.1+w)); rot(a.rig,'spine03','X',5*math.exp(-((t-16.05)/.5)**2)); bk=ss(t,16.3,16.9)*(1-ss(t,17.2,17.6)); eye=oth.head_world()@oth.eye_l if oth.key or True else None
    th=(ss(t,17.25,17.60)*(1-ss(t,17.90,18.25))*(1 if sx<0 else .35))+ss(t,18.15,18.50)*(1 if sx>0 else .45); bub=Vector((-sx*.10,-.35,TZ+.80)); tg=Vector((-sx*.325,.06,TZ+.60)).lerp(CL+Vector((0,0,-.02)),.75*math.exp(-((t-16.0)/.30)**2)).lerp(bub,.8*th); a.look(tg,.58,roll=(-2 if sx<0 else 2)+1.5*math.sin(t*1.2+w)); rot(a.rig,'head','X',-9*ss(t,16.62,17.02)*(1-ss(t,17.16,17.5)))
    M=gl(a,sx,t); GP[f,sx]=M; h=hframe(M@Vector((0,0,.082)),M.to_3x3()@Vector((-sx*.62,-.78,0)),M.to_3x3()@Vector((0,0,1))); a.fingers(side,'glass'); a.reach(side,('glass',h),(sx*.9,.25,-.9))
    o='L' if side=='R' else 'R'; a.fingers(o,'flat'); a.reach(o,('flat',hframe((sx*.235,-.165,TZ+.006),(-sx*.55,-.83,0),(sx*.83,-.55,0))),(sx*.9,.3,-1))
un=hide_all()
for f in FR: t=FT(f); act(W_,-1,'R',M_,t,f); W_.save(f); act(M_,1,'L',W_,t,f); M_.save(f)
un(); [a.ready(FR) for a in ALL]
for f in FR: keyobj(GW.root,f,GP[f,-1]); keyobj(GM.root,f,GP[f,1])
cycles(RW,RH,SP); S.cycles.caustics_reflective=S.cycles.caustics_refractive=False; S.cycles.max_bounces=12; S.cycles.transparent_max_bounces=14; hdri('brown_photostudio_02',.035,0); K=area((-.5,-2.1,2.5),(0,0,1.45),1.2,15,(1,.83,.64)); area((-1.7,.7,2.3),(-.3,.1,1.5),.6,11,(1,.74,.48)); area((1.7,.5,2.2),(.3,.1,1.5),.6,9,(.60,.74,1)); area((-.9,1.50,1.465),(-.9,1.6,.94),.5,5.5,(1,.72,.42)); area((.0,.95,2.36),(0,.95,1),.30,17,(1,.76,.48)); area((1.5,1.5,2.4),(1.5,1.75,1.5),.3,4,(1,.74,.45))
CAMP=Vector((0,-2.9,1.56)); c=camera(CAMP,(0,0,1.44),1.48,2.9,3.2,2.82)
def cam(f): t=FT(f); u=ss(t,15.6,18.9); c.data.lens=36*2.9/(1.50-.07*u)/O.get('wide',1); c.location=CAMP+Vector((.018*math.sin(t*.9),0,0)); c.rotation_euler=(Vector((0,0,1.435+.01*u))-c.location).to_track_quat('-Z','Y').to_euler()
def step(f):
    S.frame_set(f); t=FT(f); cam(f); S.render.use_motion_blur=False; drunk=ss(t,16.7,17.2); [g.wine(GP[f,s],72-30*drunk) for g,s in ((GW,-1),(GM,1))]
    for i,(o,l,p) in enumerate(FLM): n=.5+.5*math.sin(t*11.3+i*2)*math.sin(t*7.1+i); l.energy=1.15+.3*n; o.scale=(1+.06*n,1+.06*n,.92+.16*n); o.rotation_euler=(.05*math.sin(t*6+i),.06*math.sin(t*5.2+i*3),0)
    sip=ss(t,16.6,16.95)*(1-ss(t,17.15,17.4)); joy=math.exp(-((t-16.1)/.4)**2)
    for a,bl in ((W_,(15.5,17.1,18.05)),(M_,(15.8,16.95,18.0))): a.expr(t,bl,mouthSmile=.10*joy-.45*sip,cheekSquint=.25*joy,mouthPucker=.35*sip,browInnerUp=.25*ss(t,17.3,17.6))
    bpy.context.view_layer.update(); [a.follow() for a in ALL]
if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
film(OUT,FR,step,RW,RH,SP)
