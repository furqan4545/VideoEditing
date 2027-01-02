import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=43.60; FT=lambda f:T0+f/30; h_=O.get('h',1)
S=bpy.context.scene
# ---------- camera numbers first: level, straight, so a flat thing stays a clean circle
F_=2040.0; EYE=520; CD=1.12; CAMP=Vector((0,-CD,1.45)); HY=EYE+F_*.05/CD; at=lambda px,py,d: Vector(((px-540)*d/F_,CAMP.y+d,CAMP.z-(py-HY)*d/F_))
# ---------- the front of the new house: siding, white trim, a navy door two steps up, lanterns, plants
def house_set():
    Y=3.0; ZD=.42; sid=mat('siding',Base_Color=(.47,.455,.40),Roughness=.62); trim=mat('trim',Base_Color=(.80,.79,.75),Roughness=.42); navy=mat('navy',Base_Color=(.018,.050,.085),Roughness=.30,Coat_Weight=.35,Coat_Roughness=.1); brass=mat('brassd',Base_Color=(.72,.46,.16),Metallic=1.0,Roughness=.24); blk=mat('iron',Base_Color=(.012,.012,.013),Roughness=.45); stone=mat('stone',Base_Color=(.42,.39,.35),Roughness=.8)
    V=[];F=[]; z=.0                                                              # boards that lap over each other
    while z<3.6: n=len(V); V+=[(x,y,zz) for y,zz in ((Y-.004,z),(Y-.022,z),(Y-.006,z+.155)) for x in (-3.2,3.2)]; F+=[(n,n+1,n+3,n+2),(n+2,n+3,n+5,n+4)]; z+=.15
    m=bpy.data.meshes.new('boards'); m.from_pydata(V,[],F); o=bpy.data.objects.new('boards',m); lk(o); m.materials.append(sid); box('back',(-3.2,Y,-.1),(3.2,Y+.1,3.7),sid,0)
    w=.49; H=ZD+2.10
    for a,b in (((-w-.15,Y-.055,ZD),(-w,Y+.02,H+.01)),((w,Y-.055,ZD),(w+.15,Y+.02,H+.01)),((-w-.19,Y-.065,H),(w+.19,Y+.02,H+.17)),((-w-.24,Y-.10,H+.17),(w+.24,Y+.02,H+.215)),((-w-.02,Y-.13,ZD-.03),(w+.02,Y+.02,ZD+.012))): box('trim',a,b,trim,.004)
    box('door',(-w+.004,Y-.026,ZD+.012),(w-.004,Y-.024,H-.004),navy,0); yf=Y-.046
    st=[((-w+.004,ZD+.012),(-w+.125,H-.004)),((w-.125,ZD+.012),(w-.004,H-.004)),((-w+.125,H-.135),(w-.125,H-.004)),((-w+.125,ZD+1.43),(w-.125,ZD+1.55)),((-w+.125,ZD+.012),(w-.125,ZD+.22)),((-.055,ZD+.22),(.055,ZD+1.43)),((-w+.125,ZD+.78),(w-.125,ZD+.90))]
    for (x0,z0),(x1,z1) in st: box('stile',(x0,yf,z0),(x1,Y,z1),navy,.004)
    for x in (-.125,.125): box('bar',(x-.011,yf+.004,ZD+1.55),(x+.011,Y,H-.135),navy,.002)
    gl=bpy.data.materials.new('warmglass'); nt=gl.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.20,.15,.09,1); p.inputs['Roughness'].default_value=.10; p.inputs['Emission Color'].default_value=(1,.66,.32,1); p.inputs['Emission Strength'].default_value=.85; box('panes',(-w+.12,Y-.031,ZD+1.54),(w-.12,Y-.027,H-.13),gl,0)
    box('plate',(-w+.045,yf-.006,ZD+.93),(-w+.090,yf,ZD+1.16),brass,.003); box('pull',(-w+.058,yf-.055,ZD+.95),(-w+.076,yf-.040,ZD+1.14),brass,.006)
    for i,(y0,z1) in enumerate(((Y-.75,ZD-.03),(Y-1.08,.26),(Y-1.40,.13))): box('step',(-.95,y0,-.02),(.95,Y,z1),stone,.008)
    bpy.ops.mesh.primitive_plane_add(size=9,location=(0,1,0)); bpy.context.object.data.materials.append(tex_mat('pave','cobblestone_floor_08',.9,.55,1.25,.8))
    for s in (-1,1):                                                             # lantern
        x,z=s*.83,2.02; y=Y-.13; g=mat('lg',Base_Color=(1,.8,.5),Emission_Color=(1,.62,.27),Emission_Strength=3.6); box('lb',(x-.035,Y-.03,z-.02),(x+.035,Y-.02,z+.16),blk,.003); box('la',(x-.010,y,z+.175),(x+.010,Y-.02,z+.193),blk,.003); box('lc',(x-.062,y-.062,z+.125),(x+.062,y+.062,z+.145),blk,.004); box('lt',(x-.036,y-.036,z+.145),(x+.036,y+.036,z+.178),blk,.006); box('ld',(x-.055,y-.055,z-.125),(x+.055,y+.055,z-.108),blk,.003); box('lg',(x-.040,y-.040,z-.108),(x+.040,y+.040,z+.125),g,.004); [box('lp',(x+a*.050-.005,y+b*.050-.005,z-.11),(x+a*.050+.005,y+b*.050+.005,z+.126),blk,.001) for a in (-1,1) for b in (-1,1)]
        pl=mat('planter',Base_Color=(.055,.060,.062),Roughness=.55); px,py=s*1.10,Y-1.0; box('pot',(px-.21,py-.21,0),(px+.21,py+.21,.50),pl,.008); e=load_ph('shrub_04'); bpy.context.view_layer.update(); B=np.array([(q.matrix_world@Vector(c))[:] for q in e.children_recursive if q.type=='MESH' for c in q.bound_box]); d=np.ptp(B,axis=0); k=.98/max(d[2],1e-3); print('PX shrub',d.round(2),round(k,2)); e.scale=(k*O.get('sw',1),k*O.get('sw',1),k); c=(B.min(0)+B.max(0))/2; e.rotation_euler[2]=0; e.location=(px-c[0]*k,py-c[1]*k,.47-B[:,2].min()*k)
house_set()
# ---------- the key ring: a round brass tag, a split ring under it, two real keys. Front looks to -y, the middle of the tag is the origin
TR=.0425; K=bpy.data.objects.new('keyring',None); lk(K); SW=[]
br=mat('brasst',Base_Color=(.80,.58,.27),Metallic=1.0,Roughness=.27); nik=mat('nickel',Base_Color=(.62,.61,.58),Metallic=1.0,Roughness=.24); bk=mat('brassk',Base_Color=(.68,.47,.20),Metallic=1.0,Roughness=.30)
dq=lathe('tag',[(0,-.0016),(TR-.0008,-.0016),(TR,-.0008),(TR,.0014),(TR-.0005,.0020),(TR-.0016,.0020),(TR-.0022,.0015),(0,.0015)],160); dq.data.materials.append(br)
fm=bpy.data.materials.new('tagface'); nt=fm.node_tree; p=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
def im(f,cs): t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/'+f); t.image.colorspace_settings.name=cs; return t
tc,th_,tm=im('house_tag.png','sRGB'),im('house_tag_h.png','Non-Color'),im('house_tag_m.png','Non-Color'); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.0005; L(tc.outputs[0],p.inputs['Base Color']); L(th_.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=.90; iv.use_clamp=True; L(tm.outputs[0],iv.inputs[1]); L(iv.outputs[0],p.inputs['Metallic']); p.inputs['Roughness'].default_value=.30
NN=160; FR_=TR-.0021; m=bpy.data.meshes.new('face'); m.from_pydata([(FR_*math.cos(q),FR_*math.sin(q),.00158) for q in np.linspace(0,2*np.pi,NN,endpoint=False)],[],[tuple(range(NN))]); uv=m.uv_layers.new(); [setattr(uv.data[l],'uv',(.5+m.vertices[m.loops[l].vertex_index].co.x/FR_*.498,.5+m.vertices[m.loops[l].vertex_index].co.y/FR_*.498)) for l in range(NN)]; m.materials.append(fm); fo=bpy.data.objects.new('face',m); lk(fo)
RX=Matrix.Rotation(math.radians(90),4,'X')
for o in (dq,fo): o.data.transform(RX); o.parent=K
def torus(R,r,mt,M): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=72,minor_segments=14); o=bpy.context.object; o.matrix_world=Matrix(); o.data.transform(M); bpy.ops.object.shade_smooth(); o.data.materials.append(mt); return o
torus(.0040,.0011,br,Matrix.Translation((0,0,-TR-.0030))@Matrix.Rotation(math.radians(90),4,'Y')).parent=K
HG=bpy.data.objects.new('hang',None); lk(HG); HG.parent=K; HG.location=(0,0,-TR-.0045); RR=.0135                   # everything below swings from here
for i,y in enumerate((-.0007,.0007)): torus(RR,.00085,nik,Matrix.Translation((0,y,-RR))@RX).parent=HG
def key(mt,teeth,wd=.0125):
    """a house key in the picture plane, the middle of its hole at the origin, hanging down"""
    c=bpy.data.curves.new('key','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.00085; c.bevel_depth=.00028; c.bevel_resolution=2; cy=-wd+.0050; hd=[(wd*math.cos(a),cy+wd*.92*math.sin(a)) for a in np.linspace(math.radians(-62),math.radians(242),44)]; b0=.0044; y0=cy-wd*.92*math.sin(math.radians(62)); yb=y0-.0045; out=hd+[(-b0-.0016,yb+.0018),(-b0-.0016,yb),(-b0,yb-.0008),(-b0,yb-.0265),(-b0+.0022,yb-.0295),(0,yb-.0300)]; n=len(teeth); z=yb-.0285
    for i,d in enumerate(teeth): out+=[(b0-d*.0034-.0008,z+.0002),(b0-d*.0034-.0008,z+.0014)]+([(b0-.0006,z+.0027)] if i<n-1 else []); z+=.0255/n
    out+=[(b0,yb-.0008),(b0+.0016,yb),(b0+.0016,yb+.0018)]
    for P in (out,[(.0031*math.cos(a),.0031*math.sin(a)) for a in np.linspace(0,2*np.pi,28,endpoint=False)]): s=c.splines.new('POLY'); s.points.add(len(P)-1); [setattr(q,'co',(x,y,0,1)) for q,(x,y) in zip(s.points,P)]; s.use_cyclic_u=True
    c.materials.append(mt); o=bpy.data.objects.new('key',c); lk(o); gr=box('groove',(-.0007,yb-.0262,.00088),(.0010,yb+.0005,.00122),mat('gr',Base_Color=(.18,.16,.13),Metallic=1.0,Roughness=.5),0); gr.parent=o; return o
for mt,te,an,y,ro in ((nik,(.3,.9,.5,1,.2,.7),-112,-.0026,-15),(bk,(.8,.2,.9,.4,1,.3),-66,.0030,17)):
    a=math.radians(an); e=bpy.data.objects.new('kp',None); lk(e); e.parent=HG; e.location=(RR*math.cos(a),y,-RR+RR*math.sin(a)-.0018); k=key(mt,te); k.parent=e; k.matrix_local=Matrix.Rotation(math.radians(-ro*.8),4,'Y')@Matrix.Rotation(math.radians(ro*.9),4,'Z')@RX; SW.append((e,ro))
KP=at(540,O.get('ky',1030),.74); KA=KP+Vector((.02,.12,-.10)); ss2=lambda t:ss(t,43.62,44.62)
def kM(t):
    u=ss2(t); q=1-ss(t,45.7,46.3); p=KA.lerp(KP,u)+Vector((0,-.02,0))*math.sin(math.pi*u)+Vector((.0016*math.sin(t*1.4),.001*math.sin(t*.9),.0016*math.sin(t*2.0)))*(.3+.7*q); return Matrix.Translation(p)@Matrix.Rotation(math.radians(30*(1-u)+(1.8*math.sin(t*2.2))*q*u),4,'Z')@Matrix.Rotation(math.radians(-9*(1-u)+.8*math.sin(t*1.7)*q),4,'Y')
# ---------- the couple
W_=Actor('W',(0,0),0,hairs=h_); M_=Actor('M',(0,0),0,hairs=h_); ALL=[W_,M_]; WANT=dict(W=at(O.get('wx',384),EYE,CD),M=at(O.get('mx',716),O.get('my',462),1.26)); US=CAMP.copy(); ev_=lambda a:a.head_world()@a.eye_l
HO=dict(hx=-.004,hy=.0105,hz=-.066,fx=.22); HO.update(O.get('ho',{})); hm=lambda M: hframe(M@Vector((HO['hx'],HO['hy'],HO['hz'])),M.to_3x3()@Vector((HO['fx'],.05,1)),M.to_3x3()@Vector((-1,0,HO['fx'])))
best=None                                                                        # the thumb closes until it lies on the rim
for n in range(-70,-8,3):
    W_.hand('L','tag',(-2,3,3),thumb=[('n',n)],kind='palm'); r=W_.rig
    for q,mm in W_.fing['L']['tag'].items(): r.pose.bones[q].matrix_basis=mm
    bpy.context.view_layer.update(); X=hm(Matrix())@((r.matrix_world@r.pose.bones['wrist.L'].matrix)@W_.HF['tag']).inverted(); tp=X@W(r,'finger1-3.L','tail'); j3=X@W(r,'finger1-3.L'); d=min(math.hypot(q.x,q.z) for q in (tp,j3,(tp+j3)/2)); e=abs(d-(TR+.0040)); best=min(best or (9,),(e,n,[round(v*1000) for v in tp],round(d*1000)))
    W_.start()
print('PX thumb',best); W_.hand('L','tag',(-2,3,3),thumb=[('n',O.get('th',best[1]))],kind='palm'); W_.hand('R','rest',(24,30,16),thumb=[('f',0)],kind='palm')
def wom(t):
    a=W_; a.start(); u=ss(t,44.0,44.4); g=ss(t,45.15,45.4)*(1-ss(t,45.75,46.0)); rot(a.rig,'spine02','Y',3+.8*math.sin(t*1.45+1)); rot(a.rig,'spine03','Y',2.5); rot(a.rig,'spine03','Z',-19+1.0*math.sin(t*1.2+2)); rot(a.rig,'spine03','X',3); rot(a.rig,'clavicle.L','Z',-12); a.fingers('R','rest')
    tg=(kM(t).to_translation()+Vector((0,.0,.05))).lerp(US,u).lerp(ev_(M_),g*.55); a.look(tg,.84,roll=4.5+1.8*math.sin(t*1.5),body=0)
def arm(t): M=kM(t); W_.fingers('L','tag'); W_.reach('L',('tag',hm(M)),(.75,.25,-1))
def man(t):
    a=M_; a.start(); u=ss(t,44.75,45.15); rot(a.rig,'spine02','Y',-5+.8*math.sin(t*1.3+.4)); rot(a.rig,'spine03','Y',-5); rot(a.rig,'spine03','X',5); rot(a.rig,'spine03','Z',5+.8*math.sin(t*1.1)); rot(a.rig,'upperarm01.R','Y',24); rot(a.rig,'upperarm01.R','X',27); rot(a.rig,'lowerarm01.R','X',62)                     # that hand is out of sight behind her
    a.look(kM(t).to_translation().lerp(US,u),.80,roll=-4+1.8*math.sin(t*1.35+2),body=0); d=2.6*math.sin((t-45.2)*2*math.pi*1.5)*ss(t,45.2,45.45)*(1-ss(t,46.1,46.5)); rot(a.rig,'head','X',d); [rot(a.rig,e,'X',-d) for e in ('eye.L','eye.R')]
PO={'W':wom,'M':man}; un=hide_all()
for a in (M_,W_):
    for _ in range(2): PO[a.k](FT(60)); bpy.context.view_layer.update(); a.at=Matrix.Translation(WANT[a.k]-ev_(a))@a.at
    print('PX place',a.k,[round(v,3) for v in a.at.to_translation()])
for f in FR: t=FT(f); man(t); wom(t); arm(t); [a.save(f) for a in ALL]
un(); [a.ready(FR) for a in ALL]
for f in FR:
    t=FT(f); keyobj(K,f,kM(t)); s=math.exp(-max(0,t-44.35)*1.5)*(1 if t>44.35 else ss(t,43.6,44.35)); HG.rotation_euler=(math.radians(5*s*math.sin(t*9)),math.radians(10*s*math.sin((t-44.0)*10.5)+1.0*math.sin(t*2.1)),0); HG.keyframe_insert('rotation_euler',frame=f)
    for i,(e,ro) in enumerate(SW): e.rotation_euler=(0,math.radians(7*s*math.sin((t-44.0)*12+i*2.2)),0); e.keyframe_insert('rotation_euler',frame=f)
# ---------- morning light
cycles(RW,RH,SP); hdri('goegap_soft',O.get('hs',.65),O.get('ht',0)); su=bpy.data.lights.new('sun','SUN'); su.energy=O.get('sun',3.3); su.angle=math.radians(9); su.color=(1,.90,.74); so=bpy.data.objects.new('sun',su); lk(so); so.rotation_euler=(Vector((0,0,0))-Vector((-1.5,-1.5,1.75))).to_track_quat('-Z','Y').to_euler()
area((-1.5,-2.2,2.3),(0,0,1.45),1.5,26,(1,.95,.88)); area((1.7,-1.9,1.9),(0,0,1.4),1.5,18,(1,.96,.92)); area((1.2,1.5,2.5),(0,.1,1.55),.8,26,(1,.90,.74))
area((0,-2.3,1.62),(0,-.4,1.3),1.3,O.get('tl',11),(1,.97,.92))                       # what the brass mirrors
c=camera(CAMP,CAMP+Vector((0,1,0)),1920/F_,1.0,O.get('fs',5.6),.92); c.data.shift_y=(HY-960)/1920
def step(f):
    S.frame_set(f); t=FT(f); S.render.use_motion_blur=False; y=ss(t,44.1,44.6); z=ss(t,44.8,45.2); W_.expr(t,(44.12,45.45,46.15),mouthSmile=.10+.16*y,cheekSquint=.15+.22*y,eyeWide=-.18); M_.expr(t,(44.85,46.0),mouthSmile=.10+.22*z,cheekSquint=.10+.25*z,eyeWide=-.18,browInnerUp=.12*z); bpy.context.view_layer.update(); [a.follow() for a in ALL]
if O.get('track'):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    S.render.resolution_x,S.render.resolution_y=1080,1920; R={}
    for f in FR:
        S.frame_set(f); bpy.context.view_layer.update(); M=K.matrix_world; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,M@v)); a=px(Vector((0,-.0016,0))); b=px(Vector((0,-.0016,FR_))); R[f]=dict(door=[round(a[0],2),round(a[1],2),round(math.hypot(b[0]-a[0],b[1]-a[1]),2)])
    json.dump(R,open(HERE+'/out/house.json','w')); print('PX',len(R),R[FR[0]],R[FR[-20]],R[FR[-1]])
else:
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
