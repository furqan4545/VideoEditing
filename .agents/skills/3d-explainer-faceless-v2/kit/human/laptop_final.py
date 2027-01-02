import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; import cast; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=22.50; FT=lambda f:T0+f/30
S=bpy.context.scene; K_=.119; mb=load_glb('mbp16hi'); rt=bpy.data.objects.new('mbp',None); lk(rt); [setattr(o,'parent',rt) for o in mb if o.parent is None]; rt.scale=(K_,)*3; rt.location=(0,0,.0); bpy.context.view_layer.update()
scr=[o for o in mb if o.type=='MESH' and any(m and m.name.startswith('Material.008') for m in o.data.materials)][0]; P=np.array([(scr.matrix_world@v.co)[:] for v in scr.data.vertices]); x0,x1=P[:,0].min(),P[:,0].max(); lo=P[P[:,2].argmin()]; hi=P[P[:,2].argmax()]; up=Vector((0,hi[1]-lo[1],hi[2]-lo[2])); SH=up.length; up.normalize(); n=Vector((0,-1,0)); n=(n-up*n.dot(up)).normalized(); SC_=Vector(((x0+x1)/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2)); SW=(x1-x0)*.992; SH*=.992; print('SCREEN',SW,SH,'n',n[:])
# my own screen: a plane a hair in front of the old one
m=bpy.data.materials.new('ui'); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o_=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/ui.png'); e.inputs[1].default_value=2.7; g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.06; g.inputs['Color'].default_value=(.012,.012,.014,1); ad=N('ShaderNodeAddShader'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],ad.inputs[0]); nt.links.new(g.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o_.inputs[0])
scr.hide_render=True; c0=SC_+n*.0016; rx=Vector((1,0,0)); q=[c0-rx*SW/2-up*SH/2,c0+rx*SW/2-up*SH/2,c0+rx*SW/2+up*SH/2,c0-rx*SW/2+up*SH/2]; me=bpy.data.meshes.new('ui'); me.from_pydata([v[:] for v in q],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',w) for i,w in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); lk(bpy.data.objects.new('ui',me))
SP_=lambda u,v: c0+rx*(u-.5)*SW+up*(.5-v)*SH                                       # a spot on the screen, 0-1 from the top left
bpy.ops.mesh.primitive_plane_add(size=5); dk=bpy.context.object; dk.location.z=-.0005; dk.data.materials.append(tex_mat('desk','wood_floor',1.5,.55,1.7,.35,90,.42)); box('wall',(-4,2.6,-1),(4,2.7,4),mat('wl',Base_Color=(.58,.60,.60),Roughness=.9),0)
def put(nm,at,turn=0,sc=1): e=load_ph(nm); e.location=at; e.rotation_euler[2]=math.radians(turn); e.scale=(sc,)*3; return e
put('potted_plant_04',(-.245,.36,0),30,1.0); put('ceramic_vase_02',(.30,.62,0),0,.8)
mu=load_glb('mugA'); bpy.context.view_layer.update(); mp=np.array([(x.matrix_world@Vector(c))[:] for x in mu if x.type=='MESH' for c in x.bound_box]); me_=bpy.data.objects.new('mug',None); lk(me_); [setattr(x,'parent',me_) for x in mu if x.parent is None]; h=mp[:,2].max()-mp[:,2].min(); k=.095/h; me_.scale=(k,)*3; me_.location=Vector((.262,.215,0))-Vector(((mp[:,0].min()+mp[:,0].max())/2,(mp[:,1].min()+mp[:,1].max())/2,mp[:,2].min()))*k
CU,CV=json.load(open(HERE+'/tex/ui.json'))['tip']
K=None
if not O.get('noarm'):
    cast.SPEC['K']=dict(macro=dict(gender=0.0,age=.5,muscle=.45,weight=.48,proportions=.7,height=.5,cupsize=.4,firmness=.6,race=dict(asian=.0,caucasian=.2,african=.8)),skin='young_african_female',tone=(.95,1.06,.5),face=SM(.4),clothes={'top':C_('toigo_female_suit')})
    K=Actor('K',(.290,-.205),163,z=-1.015,hairs=.05); s='R'; r=K.rig
    for b in r.pose.bones: b.matrix_basis=K.rest0[b.name]
    bpy.context.view_layer.update(); wr,fw,a,nn=hand_frame(r,s); curl(r,s,f=(70,88,52),each={2:(4,5,3)},thumb=[('f',-30),('ax',30),('ax',40)]); tip=W(r,'finger2-3.R','tail'); dr=(tip-W(r,'finger2-1.R')).normalized(); F=hframe(tip,dr,a); K.HF['point']=(r.matrix_world@r.pose.bones['wrist.R'].matrix).inverted()@F; K.fing['R']['point']={b.name:b.matrix_basis.copy() for b in r.pose.bones if b.name.startswith('finger') and b.name.endswith('.R')}
    un=hide_all()
    for f in FR:
        t=FT(f); K.start(); u=ss(t,22.85,23.55); tap=math.exp(-((t-23.72)/.07)**2); tg=SP_(CU,CV)+n*(.016-.0125*tap+.002*math.sin(t*2.1)); fr=Vector((.30,-.02,.10)); p=fr.lerp(tg,u)+n*.05*math.sin(math.pi*u)+rx*.0012*math.sin(t*1.7); K.fingers('R','point'); K.reach('R',('point',hframe(p,(-n*.42+rx*-.86+up*(.34+.02*math.sin(t*1.3))),(up*.80+rx*.25+n*.30))),(.9,-.4,-.9)); K.save(f)
    un(); K.ready(FR)
    KEEP=('upperarm01.R','upperarm02.R','lowerarm01.R','lowerarm02.R','wrist.R')                # only her arm is in the room, the rest of her stands outside the picture
    for o in [K.body]+[x for k_,x in K.parts.items()]:
        gi={g.index for g in o.vertex_groups if g.name in KEEP or ((g.name.startswith('finger') or g.name.startswith('metacarpal')) and g.name.endswith('.R'))}; vg=o.vertex_groups.new(name='armonly'); vg.add([v.index for v in o.data.vertices if sum(q.weight for q in v.groups if q.group in gi)>.45],1.0,'REPLACE'); md=o.modifiers.new('armonly','MASK'); md.vertex_group='armonly'
        while o.modifiers.find('armonly')>0: bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_move_up(modifier='armonly')
    for h_ in K.hs+[x for x in bpy.data.objects if x.type=='CURVES']: h_.hide_render=True
cycles(RW,RH,SP); hdri('brown_photostudio_02',.50,35); area((-1.0,-.5,1.3),(0,.1,.1),.7,11,(1,.96,.9)); area((.9,.9,1.2),(0,.1,.1),.7,7,(.93,.97,1))
D_=1.5; c=camera(c0+n*D_,c0,.775,D_,5.6); c.data.shift_y=-.092; S.frame_set(FR[0]); bpy.context.view_layer.update(); px=lambda v:(lambda q:[round(q.x*1080,2),round((1-q.y)*1920,2)])(w2c(S,c,v)); J=dict(tl=px(SP_(0,0)),br=px(SP_(1,1)),tr=px(SP_(1,0))); print('QUAD',J); json.dump(J,open(HERE+'/out/quad.json','w'))
def step(f):
    S.frame_set(f); S.render.use_motion_blur=False; bpy.context.view_layer.update()
if O.get('hi'): a_,b_,e_,g_=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=a_,b_,1-g_,1-e_
film(OUT,FR,step,RW,RH,SP,quality=96)
