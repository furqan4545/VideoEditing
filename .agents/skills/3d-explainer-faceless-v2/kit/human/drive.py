"""inside the customer's car: her hand on the wheel, the road coming at us in morning sun, the phone in the holder from MIKE'S GARAGE"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=46.50; FT=lambda f:T0+f/30
S=bpy.context.scene; rng=random.Random(11); V3=Vector; SPEED=13.0
CAM=V3((.10,-.80,1.10)); PC=V3((0,0,1.03)); YAW=math.atan2(CAM.x,-CAM.y); DIST=math.hypot(CAM.x,CAM.y)        # the phone is turned to the camera, both upright
calm=lambda t:1-ss(t,48.7,49.3)
# ---------- dashboard: soft black top with a seam, a thin metal line, tan leather below, two vents
def soft(name,col,rough=.62,sc=900,st=.25):
    m=mat(name,Base_Color=col,Roughness=rough,Specular_IOR_Level=.35); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc; t=N('ShaderNodeTexCoord'); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=.0004; L(t.outputs['Object'],v.inputs[0]); L(v.outputs[0],b.inputs['Height']); L(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); return m
dk=soft('dashtop',(.018,.018,.020)); tan=soft('dashtan',(.185,.090,.042),.50,520,.35); alu=mat('alu',Base_Color=(.62,.61,.60),Metallic=1.0,Roughness=.28); blk=mat('blk',Base_Color=(.010,.010,.011),Roughness=.32); gum=mat('gum',Base_Color=(.016,.016,.017),Roughness=.75)
def sweep(name,prof,mt,n=10,x0=-.95,x1=.95):
    P=spl(prof,n); X=np.linspace(x0,x1,40); V=[(x,y+.05*(x/.95)**2*0,z-.018*(abs(x)/.95)**2.5) for x in X for y,z in P]; k=len(P); m=bpy.data.meshes.new(name); m.from_pydata(V,[],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(X)-1) for j in range(k-1)]); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.materials.append(mt); o=bpy.data.objects.new(name,m); lk(o); return o
sweep('dtop',[(-.052,.846),(-.055,.858),(-.050,.875),(-.030,.893),(.004,.902),(.06,.905),(.20,.907),(.40,.900),(.62,.882)],dk); sweep('dalu',[(-.050,.838),(-.0565,.839),(-.0565,.846),(-.050,.847)],alu,4); sweep('dlow',[(-.046,.840),(-.050,.832),(-.046,.80),(-.034,.74),(-.012,.66),(.02,.55)],tan)
V=[];F=[]; 
for i in range(150):                                                              # the seam, one stitch after another
    x=-.62+i*.0083; zz=.018*(abs(x)/.95)**2.5
    for a in np.linspace(0,1,5):
        for b in range(6): q=b*math.pi/3; w=.0008*(.55+.45*math.sin(math.pi*min(max(a,.02),.98))); V.append((x+.0058*a,-.0325+w*math.cos(q),.8922-zz+w*math.sin(q)))
    o=i*30; F+=[(o+j*6+b,o+j*6+(b+1)%6,o+(j+1)*6+(b+1)%6,o+(j+1)*6+b) for j in range(4) for b in range(6)]
m=bpy.data.meshes.new('seam'); m.from_pydata(V,[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); m.materials.append(mat('thread',Base_Color=(.55,.40,.24),Roughness=.8)); lk(bpy.data.objects.new('seam',m))
for cx in (-.075,.085):
    box('vf',(cx-.066,-.062,.750),(cx+.066,-.030,.815),alu,.006); box('vi',(cx-.061,-.0635,.755),(cx+.061,-.030,.810),blk,.004); [box('vs',(cx-.058,-.0665,.7615+j*.0098),(cx+.058,-.050,.7640+j*.0098),gum,.0006) for j in range(5)]; box('vk',(cx-.005,-.071,.772),(cx+.005,-.055,.793),alu,.0015)
# ---------- steering wheel, only its right side is in the picture
WC=V3((-.23,-.13,.86)); TL=math.radians(24); RR=.185; lea=soft('leather',(.020,.019,.019),.48,700,.3); WB=Matrix.Translation(WC)@Matrix.Rotation(-TL,4,'X')                     # local x right, z up, y away from her
def rimv():
    V=[];F=[];n,k=160,24
    for i in range(n):
        a=2*math.pi*i/n
        for j in range(k): b=2*math.pi*j/k; r=RR+.0150*math.cos(b); V.append((r*math.cos(a),.0168*math.sin(b),r*math.sin(a)))
        F+=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for j in range(k)]
    m=bpy.data.meshes.new('rim'); m.from_pydata(V,[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); m.materials.append(lea); o=bpy.data.objects.new('rim',m); lk(o); return o
SW=bpy.data.objects.new('SW',None); lk(SW); sw=[rimv(),box('sp',(.05,-.006,-.030),(RR,.012,.016),blk,.006),box('sp2',(.07,-.009,-.022),(RR-.028,-.003,.008),alu,.003)]; hb=lathe('hubw',[(0,.030),(.045,.028),(.066,.018),(.074,0),(.070,-.02),(0,-.02)],64); hb.data.materials.append(lea); hb.data.transform(Matrix.Rotation(math.radians(90),4,'X')); sw.append(hb); [setattr(o,'parent',SW) for o in sw]
swM=lambda t: WB@Matrix.Rotation(math.radians(1.7*math.sin((t-46.5)*1.9)+.8*math.sin(t*3.1)),4,'Y')
# ---------- the phone and its holder
FM=Matrix.Translation(PC)@Matrix.Rotation(math.pi+YAW,4,'Z'); KP=.160/.99; ph=load_glb_('iphone13'); bpy.context.view_layer.update(); PH=bpy.data.objects.new('PHONE',None); lk(PH); scr=None
for o in ph:
    if o.type=='MESH':
        if 'Wallpaper' in o.name: scr=o
        if 'Screen Glass' in o.name: o.hide_render=True
for o in [x for x in ph if x.parent is None]: o.parent=PH
me=scr.data; uv=me.uv_layers.active or me.uv_layers.new(); WMS=scr.matrix_world.copy(); P=[WMS@v.co for v in me.vertices]; SX,SZ=max(p.x for p in P),max(p.z for p in P); [setattr(uv.data[l.index],'uv',(.5-P[l.vertex_index].x/(2*SX),.5+P[l.vertex_index].z/(2*SZ))) for l in me.loops]
sm=bpy.data.materials.new('screen'); nt=sm.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; uvn=N('ShaderNodeUVMap'); uvn.uv_map=uv.name; mp=N('ShaderNodeMapping'); mp.name='scroll'; mp.inputs['Scale'].default_value=(1,2532/4200,1); L(uvn.outputs[0],mp.inputs[0]); a=N('ShaderNodeTexImage'); a.image=bpy.data.images.load(HERE+'/tex/drive_map.png'); b=N('ShaderNodeTexImage'); b.image=bpy.data.images.load(HERE+'/tex/drive_ui.png'); L(mp.outputs[0],a.inputs[0]); L(uvn.outputs[0],b.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; L(b.outputs[1],x.inputs[0]); L(a.outputs[0],x.inputs[6]); L(b.outputs[0],x.inputs[7]); hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.45; L(x.outputs[2],hs.inputs['Color']); L(hs.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=O.get('scr',1.15); p.inputs['Base Color'].default_value=(.004,.004,.005,1); p.inputs['Roughness'].default_value=.12; p.inputs['Specular IOR Level'].default_value=.3; me.materials.clear(); me.materials.append(sm)
PH.matrix_world=FM@Matrix.Scale(KP,4); HO=bpy.data.objects.new('HOLD',None); lk(HO); hw=.244*KP; hh=.495*KP; h=[]                 # holder local: +y to the camera like the phone
h+=[box('hback',(-.030,-.017,-.046),(.030,-.0045,.046),gum,.004)]
for s in (-1,1): h+=[box('harm',(min(s*.020,s*(hw+.0045)),-.014,-.013),(max(s*.020,s*(hw+.0045)),-.006,.013),blk,.002),box('hpad',(min(s*(hw+.0006),s*(hw+.0062)),-.014,-.0155),(max(s*(hw+.0006),s*(hw+.0062)),.0046,.0155),gum,.0025)]
h+=[box('hled',(-.019,-.014,-hh-.0062),(.019,.0046,-hh-.0008),gum,.002),box('hlb',(-.019,-.014,-hh-.0062),(.019,-.007,-.040),blk,.002)]
[setattr(o,'parent',HO) for o in h]; HO.matrix_world=FM; ZF=.9035                                                          # the foot stands on the dash behind the phone
FT_=Matrix.Translation((PC.x,PC.y,0))@Matrix.Rotation(math.pi+YAW,4,'Z'); st=lathe('stem',spl([(.0135,0),(.011,.010),(.0085,.022),(.0085,.060),(.0105,.068)],6).tolist()+[(0,.069)],48); st.data.materials.append(blk); st.matrix_world=FT_@Matrix.Translation((0,-.040,ZF+.020)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0125,segments=32,ring_count=16); bl=bpy.context.object; bl.data.materials.append(alu); bpy.ops.object.shade_smooth(); bl.matrix_world=FT_@Matrix.Translation((0,-.031,ZF+.094)); nk=box('nk',(-.008,-.034,ZF+.084),(.008,-.012,ZF+.104),blk,.003); nk.matrix_world=FT_
fo=box('foot',(-.056,-.070,ZF),(.056,.002,ZF+.0245),blk,.006); fo.matrix_world=FT_
pw,pz=.0505,.0126; m=bpy.data.meshes.new('plate'); m.from_pydata([(-pw,0,-pz),(pw,0,-pz),(pw,0,pz),(-pw,0,pz)],[],[(0,1,2,3)]); uv2=m.uv_layers.new(); [setattr(uv2.data[i],'uv',q) for i,q in enumerate(((1,0),(0,0),(0,1),(1,1)))]
pm=mat('plate',Metallic=.45,Roughness=.38); nt=pm.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/drive_plate.png'); t.image.colorspace_settings.name='Non-Color'; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.030,.016,.006,1); r.color_ramp.elements[0].position=.25; r.color_ramp.elements[1].color=(.86,.62,.30,1); r.color_ramp.elements[1].position=.8; L(t.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.0004; L(t.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); m.materials.append(pm); pl=bpy.data.objects.new('plate',m); lk(pl); pl.matrix_world=FT_@Matrix.Translation((0,.0030,ZF+.0124))
# ---------- roof, mirror, bonnet
rf=box('roof',(-.9,-2.2,1.43),(.9,.0,1.47),mat('roofl',Base_Color=(.45,.42,.38),Roughness=.95),0)
mb=box('mir',(-.108,-.012,-.030),(.108,.010,.030),blk,.012); mg=box('mirg',(-.101,-.0135,-.0235),(.101,-.0118,.0235),mat('mirror',Base_Color=(.82,.84,.86),Metallic=1.0,Roughness=.02),.0008); MM=Matrix.Translation((.030,.10,1.262))@Matrix.Rotation(math.radians(-4),4,'Z')@Matrix.Rotation(math.radians(5),4,'X'); [setattr(o,'matrix_world',MM) for o in (mb,mg)]; box('mst',(.022,.10,1.28),(.038,.13,1.43),blk,.004)
X=np.linspace(-.85,.85,36); Y=np.linspace(.66,1.95,24); m=bpy.data.meshes.new('bonnet'); m.from_pydata([(x,y,.836-.085*((y-.66)/1.29)**2-.05*(abs(x)/.85)**3+.012*math.exp(-((abs(x)-.42)/.10)**2)) for y in Y for x in X],[],[(i*36+j,i*36+j+1,(i+1)*36+j+1,(i+1)*36+j) for i in range(23) for j in range(35)]); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.materials.append(mat('paint',Base_Color=(.012,.045,.115),Metallic=0.,Roughness=.55,Specular_IOR_Level=.25,Coat_Weight=.15,Coat_Roughness=.15)); lk(bpy.data.objects.new('bonnet',m))
# ---------- the road and the country, on one empty that comes towards us
LAND=bpy.data.objects.new('LAND',None); lk(LAND); TRV=SPEED*3.7
def road():
    m=bpy.data.materials.new('asph'); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord').outputs['Object']; sx=N('ShaderNodeSeparateXYZ'); L(tc,sx.inputs[0])
    def no(sc,det=4): mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L(tc,mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; L(mp.outputs[0],n.inputs[0]); return n.outputs[0]
    def rg(x,a,b,c,d): n=N('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L(x,n.inputs[0]); [setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; return n.outputs[0]
    def mx(f,a,b):
        n=N('ShaderNodeMix'); n.data_type='RGBA'; L(f,n.inputs[0])
        for i,x in ((6,a),(7,b)): n.inputs.__getitem__(i).__setattr__('default_value',(*x,1)) if isinstance(x,tuple) else L(x,n.inputs[i])
        return n.outputs[2]
    def ma(op,a,b): n=N('ShaderNodeMath'); n.operation=op; L(a,n.inputs[0]); (setattr(n.inputs[1],'default_value',b) if isinstance(b,(int,float)) else L(b,n.inputs[1])); return n.outputs[0]
    asp=mx(rg(no((9,1.1,1)),.35,.65,0,1),(.060,.058,.057),(.115,.108,.100)); asp=mx(rg(no((.9,.12,1)),.45,.62,0,.5),asp,(.045,.043,.042)); gr=mx(rg(no((1.2,.5,1),6),.35,.65,0,1),(.13,.15,.040),(.33,.27,.085)); dirt=mx(rg(no((3,.8,1)),.4,.6,0,1),(.30,.20,.11),(.40,.29,.17))
    e=ma('ADD',ma('ABSOLUTE',ma('ADD',sx.outputs[0],1.75),0),ma('MULTIPLY',ma('SUBTRACT',no((1.1,.6,1)),.5),1.1)); L(mx(rg(e,4.05,4.25,0,1),asp,mx(rg(e,4.5,5.3,0,1),dirt,gr)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.72; p.inputs['Specular IOR Level'].default_value=.35; return m
m=bpy.data.meshes.new('ground'); m.from_pydata([(-160,-10,0),(160,-10,0),(160,420,0),(-160,420,0)],[],[(0,1,2,3)]); m.materials.append(road()); g=bpy.data.objects.new('ground',m); lk(g); g.parent=LAND
wp=mat('line',Base_Color=(.74,.71,.64),Roughness=.7); yl=mat('liney',Base_Color=(.80,.50,.07),Roughness=.7); ln=[box('edge',(x-.06,-10,.002),(x+.06,420,.006),wp,0) for x in (1.95,-5.45)]+[box('dash',(-1.82,y,.002),(-1.68,y+3.2,.007),yl,0) for y in np.arange(-6,300,9)]; [setattr(o,'parent',LAND) for o in ln]
def lib(n,join=False):
    e=load_ph(n); bpy.context.view_layer.update(); R=[]; M=[x for x in e.children_recursive if x.type=='MESH']; D=[]
    for o in M: d=o.data.copy(); d.transform(o.matrix_world); D.append(d)
    [bpy.data.objects.remove(o) for o in list(e.children_recursive)+[e]]
    if join:
        os_=[bpy.data.objects.new('j',d) for d in D]; [lk(o) for o in os_]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join() if len(os_)>1 else None; D=[os_[0].data]; bpy.data.objects.remove(os_[0])
    for d in D: P=np.array([v.co[:] for v in d.vertices]); c=(P.min(0)+P.max(0))/2; d.transform(Matrix.Translation((-c[0],-c[1],-P[:,2].min()))); R.append((d,float(np.ptp(P,axis=0).max())))
    print('LIB',n,[(len(d.polygons),round(s,2)) for d,s in R][:6]); return R
def put(L_,x,y,size,sink=0): d,s=rng.choice(L_); k=size/s; o=bpy.data.objects.new('sow',d); lk(o); o.parent=LAND; o.location=(x,y,-sink*size); o.rotation_euler=(0,0,rng.uniform(0,6.28)); o.scale=(k,)*3
GA=lib('grass_medium_02'); TR=lib('tree_small_02',True)
for _ in range(520):
    y=5+215*rng.random()**1.3; s=rng.choice((-1,1)); x=(2.9+(4+y*.16)*rng.random()**1.6) if s>0 else (-6.5-(4+y*.16)*rng.random()**1.6); put(GA,x,y,rng.uniform(.6,1.25))
for y in np.arange(16,330,11.5): put(TR,-10.5-rng.uniform(0,4.5),y+rng.uniform(-3,3),rng.uniform(5.2,7.6)); put(TR,8.8+rng.uniform(0,6),y+rng.uniform(-3,3)+4,rng.uniform(4.6,7.0))
po=mat('post',Base_Color=(.22,.16,.10),Roughness=.9)
for y in np.arange(4,230,3.4): [setattr(box('post',(x-.05,y-.05,0),(x+.05,y+.05,rng.uniform(1.0,1.12)),po,.01),'parent',LAND) for x in (4.1,-7.6)]
# ---------- her: only the arm and the hand are in the picture
W_=Actor('W',(0,0),180,hairs=.02); W_.hand('R','wheel',(60,80,46),thumb=[('n',26),('n',16),('n',12),('f',-16)]); sh=W_.at@W(W_.rig,'upperarm01.R'); W_.at=Matrix.Translation(V3(O.get('sh',(-.285,-.415,1.085)))-sh)@W_.at; AG=math.radians(O.get('ag',41))
un=hide_all(); HM={}
for f in FR:
    t=FT(f); a=W_; a.start(); rot(a.rig,'spine03','Z',.5*math.sin(t*1.3)); M=swM(t); tap=.0
    c_=M@V3((RR*math.cos(AG),0,RR*math.sin(AG))); tg=(M.to_3x3()@V3((-math.sin(AG),0,math.cos(AG)))).normalized(); inn=(M.to_3x3()@V3((-math.cos(AG),0,-math.sin(AG)))).normalized(); away=(M.to_3x3()@V3((0,1,0))).normalized(); HM[f]=M
    a.fingers('R','wheel'); a.reach('R',('wheel',hframe(c_,away*.62-inn*.62+V3((0,0,.10)),tg)),(-.8,-.1,-1)); a.save(f)
un(); W_.ready(FR)
for o in bpy.data.objects:
    if o.type=='CURVES': o.hide_render=True
for o in [W_.body]+list(W_.parts.values()): o.visible_glossy=False
for f in FR: keyobj(SW,f,HM[f])
# ---------- light: low morning sun from ahead on the right, soft fill from the cabin
cycles(RW,RH,SP); S.cycles.max_bounces=7; S.cycles.transparent_max_bounces=24; hdri('goegap_soft',O.get('env',1.25),-81); w_=S.world.node_tree; b_=[x for x in w_.nodes if x.type=='BACKGROUND'][0]; e_=b_.inputs[0].links[0].from_socket; m_=w_.nodes.new('ShaderNodeMix'); m_.data_type='RGBA'; m_.blend_type='MULTIPLY'; m_.inputs[0].default_value=1; m_.inputs[7].default_value=(1.14,.95,.74,1); w_.links.new(e_,m_.inputs[6]); w_.links.new(m_.outputs[2],b_.inputs[0])
l=bpy.data.lights.new('sun','SUN'); l.energy=O.get('sun',7.0); l.color=(1,.78,.52); l.angle=math.radians(1.2); su=bpy.data.objects.new('sun',l); lk(su); az,el=math.radians(48),math.radians(24); sd=V3((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); su.rotation_euler=(-sd).to_track_quat('-Z','Y').to_euler()
ar=[area((.55,-1.0,1.36),(-.02,-.05,.93),.55,O.get('fill',8.5),(1,.93,.84)),area((-.35,-.95,1.40),(-.1,-.1,.95),.4,1.6,(.90,.95,1))]; [setattr(o,'visible_glossy',False) for o in ar]
S.view_settings.exposure=O.get('exp',0.)
c=camera(CAM,(0,0,1.10),.60,DIST,5.6); S.render.use_motion_blur=False; c.rotation_euler=(math.radians(90),0,YAW); c.data.dof.focus_distance=DIST-.004
def view(f):
    t=FT(f); u=ss(t,46.3,49.3); fov=.625-.055*u; c.data.lens=36*DIST/fov; F=1920*DIST/fov; c.data.shift_y=-(960+(CAM.z-PC.z)/DIST*F-820)/1920; return t
def step(f):
    S.frame_set(f); t=view(f); LAND.location=(.03*math.sin(t*1.1),-SPEED*(t-T0)-2,.010*math.sin(t*5.3)+.006*math.sin(t*8.7)); sm.node_tree.nodes['scroll'].inputs['Location'].default_value=(0,(4200-2532-1180+(t-T0)*52)/4200,0); q=Matrix.Translation((0,0,.00035*calm(t)*(math.sin(t*23)+.6*math.sin(t*37)))); PH.matrix_world=q@FM@Matrix.Scale(KP,4); HO.matrix_world=q@FM; bpy.context.view_layer.update()
if O.get('track'):
    J={}
    for f in FR:
        step(f); px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,v)); MW=PH.matrix_world; a=px(MW@V3((SX,.0246,SZ))); b=px(MW@V3((-SX,.0246,-SZ))); J[str(f)]=dict(door=[round(x,2) for x in (*a,*b)],r=round((b[0]-a[0])*.125,2))
    json.dump(J,open(HERE+'/out/drive.json','w')); print('PX',J[str(FR[0])],J[str(FR[-20])],J[str(FR[-1])])
else: film(OUT,FR,step,RW,RH,SP)
