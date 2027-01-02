import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from person import *; from groom import *; import numpy as np
from mathutils import Matrix, Quaternion
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; O=eval(A[4]) if len(A)>4 else {}
P=dict(name='cook',macro=dict(gender=1.0,age=.55,muscle=.6,weight=.5,proportions=.6,height=.55,race=dict(asian=.05,caucasian=.9,african=.05)),skin=O.get('skin','middleage_caucasian_male'),parts={'eyes':'eyes/high-poly/high-poly'},clothes={'shirt':'clothes/namuhekam_male_polo_shirt/namuhekam_male_polo_shirt'})
body,parts,rig=person(P); skin_look(body,**{'Pore strength':.5,'Pore scale':1700.,'Roughness':.5,'SSS strength':.12}); s='R'
rot(rig,'upperarm01.R','Y',-38); rot(rig,'upperarm01.R','X',-18); rot(rig,'lowerarm01.R','X',-62)
wr,f,a,n=hand_frame(rig,s); print('BEFORE fwd',f[:],'across',a[:],'palm',n[:])
def turn_to(b,frm,to): q=frm.rotation_difference(to); ax,an=q.to_axis_angle(); rot(rig,b,ax,math.degrees(an))
roll=O.get('roll',20)
fa=(W(rig,'wrist.R')-W(rig,'lowerarm01.R')).normalized()                         # turn the forearm so the palm looks down and a little inwards
want=(Vector((0,0,-1))-fa*Vector((0,0,-1)).dot(fa)).normalized(); want=Matrix.Rotation(math.radians(roll),3,fa)@want; nn=(n-fa*n.dot(fa)).normalized(); ang=math.degrees(math.atan2(fa.dot(nn.cross(want)),nn.dot(want)))
for b,w in (('lowerarm01.R',.25),('lowerarm02.R',.45),('wrist.R',.30)): rot(rig,b,fa,ang*w)
curl(rig,s,f=O.get('f',(66,78,42)),each=O.get('each',{2:(58,70,38)}),thumb=O.get('thumb',[('f',0),('ax',0),('ax',0)]))
wr,f,a,n=hand_frame(rig,s); J=lambda k,j,e='head': W(rig,f'finger{k}-{j}.R',e)
c=sum((J(k,1)*.30+J(k,2,'tail')*.25+J(k,3,'tail')*.25+J(k,2)*.20 for k in (2,3,4,5)),Vector())/4 ; c=c+n*O.get('out',0.0)+f*O.get('fw',0.0)
ks=load_glb('chefknife'); bpy.context.view_layer.update(); me=[o for o in ks if o.type=='MESH']; 
pts={m.name:np.array([(o.matrix_world@o.data.vertices[i].co)[:] for o in me for p in o.data.polygons if o.data.materials[p.material_index]==m for i in p.vertices]) for m in {m for o in me for m in o.data.materials}}
for k,v in pts.items(): print('KN',k,len(v),v.min(0).round(3),v.max(0).round(3))
hk=max(pts,key=lambda k:pts[k][:,1].mean()); bk=max((k for k in pts),key=lambda k:len(pts[k]) if k!=hk else 0); bl=min(pts,key=lambda k:pts[k][:,1].min()); h=pts[hk]; b=pts[bl]; hc=(h.max(0)+h.min(0))/2; sgn=np.sign((b[:,0].max()+b[:,0].min())/2-hc[0]); print('HANDLE',hk,hc.round(3),'BLADE',bl,'edge side',sgn)
sc=.34/1.241; along=a; along=(Matrix.Rotation(math.radians(O.get('tilt',0)),3,n)@along).normalized(); edge=(n-along*n.dot(along)).normalized()
# knife axes: blade = -y, edge = sgn*x, flat = z  ->  blade along 'along', edge out of the palm side turned down
edge=Matrix.Rotation(math.radians(O.get('edge',0)),3,along)@edge
X=edge*sgn; Y=-along; Z=X.cross(Y); R=Matrix((X,Y,Z)).transposed().to_4x4(); T=Matrix.Translation(c)@R@Matrix.Scale(sc,4)@Matrix.Translation(-Vector(hc)-Vector((0,O.get('slide',0)/sc,0)))
root=bpy.data.objects.new('knife',None); bpy.context.scene.collection.objects.link(root)
for o in ks:
    if o.parent is None: o.parent=root
root.matrix_world=T; bpy.context.view_layer.update()
def steel(m,rough=.22):
    nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(.62,.63,.65,1); p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=rough; p.inputs['Anisotropic'].default_value=.5; nt.links.new(p.outputs[0],o.inputs[0])
def wood(m,col=(.045,.022,.012)):
    nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); p=N('ShaderNodeBsdfPrincipled'); t=N('ShaderNodeTexNoise'); mp=N('ShaderNodeMapping'); tc=N('ShaderNodeTexCoord'); r=N('ShaderNodeValToRGB'); mp.inputs['Scale'].default_value=(60,3,60); t.inputs['Detail'].default_value=8; r.color_ramp.elements[0].color=(*[x*.5 for x in col],1); r.color_ramp.elements[1].color=(*[x*3 for x in col],1); p.inputs['Roughness'].default_value=.38; L=nt.links.new; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); L(t.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); L(p.outputs[0],o.inputs[0])
[wood(m) for m in bpy.data.materials if m.name=='Material.001']; steel(bpy.data.materials['Material.002'],.3); steel(bpy.data.materials[bl])
# turn him with his knife so the blade lies level on the board, edge down
pitch=math.radians(O.get('pitch',-4)); head=math.radians(O.get('heading',-28)); al=Vector((math.cos(head)*math.cos(pitch),math.sin(head)*math.cos(pitch),math.sin(pitch))); ed=(Vector((0,0,-1))-al*Vector((0,0,-1)).dot(al)).normalized(); e0=(edge-along*edge.dot(along)).normalized()
B0=Matrix((along,e0,along.cross(e0))).transposed(); B1=Matrix((al,ed,al.cross(ed))).transposed(); Q=(B1@B0.inverted()).to_4x4(); top=bpy.data.objects.new('man',None); S=bpy.context.scene; S.collection.objects.link(top)
for o in (rig,root): w=o.matrix_world.copy(); o.parent=top; o.matrix_parent_inverse=Matrix(); o.matrix_basis=w
top.matrix_world=Matrix.Translation(Vector((0,0,0)))@Q@Matrix.Translation(-c); bpy.context.view_layer.update()
kb=np.array([(o.matrix_world@v.co)[:] for o in me for v in o.data.vertices]); bd=kb[(kb@np.array(al[:]))>.06]; lo=bd[:,2].min(); top.matrix_world=Matrix.Translation(Vector((0,0,-lo+O.get('lift',.0005))))@top.matrix_world; bpy.context.view_layer.update(); print('FOREARM dir',(W(rig,'wrist.R')-W(rig,'lowerarm01.R')).normalized()[:])
armhair(body,rig,hair_mat('arm',.72,.4,rough=.35),W(rig,'lowerarm01.R'),W(rig,'wrist.R'))
bo=load_glb('cutboard'); b0=[o for o in bo if o.type=='MESH'][0]; bt=bpy.data.objects.new('board',None); S.collection.objects.link(bt); [setattr(o,'parent',bt) for o in bo if o.parent is None]; k=1.5; bt.scale=(k,k,k); ctr=al*.16; bt.rotation_euler[2]=head+math.radians(90+O.get('board',8)); bt.location=(ctr.x+.0,ctr.y-.0,-.0066*k); bpy.context.view_layer.update(); tp=max((b0.matrix_world@v.co).z for v in b0.data.vertices); bt.location.z-=tp; bpy.context.view_layer.update(); bz=min((b0.matrix_world@v.co).z for v in b0.data.vertices)
def tex_mat(name,base,scale,rough=1.0):
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; nt.nodes.clear(); o=N('ShaderNodeOutputMaterial'); p=N('ShaderNodeBsdfPrincipled'); tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(tc.outputs['Object'],mp.inputs[0]); L(p.outputs[0],o.inputs[0]); T=os.path.expanduser('~/Movies/film3d-assets/tex/'+base)
    for suf,cs in (('diff','sRGB'),('rough','Non-Color'),('nor_gl','Non-Color')):
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{T}_{suf}.jpg'); t.image.colorspace_settings.name=cs; L(mp.outputs[0],t.inputs[0])
        if suf=='diff': L(t.outputs[0],p.inputs['Base Color'])
        elif suf=='rough': L(t.outputs[0],p.inputs['Roughness'])
        else: q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=.6; L(t.outputs[0],q.inputs['Color']); L(q.outputs[0],p.inputs['Normal'])
    return m
bpy.ops.mesh.primitive_plane_add(size=2.4,location=(0,0,bz)); tb=bpy.context.object; tb.data.materials.append(tex_mat('table',O.get('table','wood_table_001'),O.get('ts',.8))); pn=[q for q in tb.active_material.node_tree.nodes if q.bl_idname=='ShaderNodeBsdfPrincipled'][0]; hs=tb.active_material.node_tree.nodes.new('ShaderNodeHueSaturation'); lk=pn.inputs['Base Color'].links[0].from_socket; hs.inputs['Saturation'].default_value=.62; hs.inputs['Value'].default_value=O.get('tv',1.5); hs.inputs['Hue'].default_value=.515; tb.active_material.node_tree.links.new(lk,hs.inputs['Color']); tb.active_material.node_tree.links.new(hs.outputs[0],pn.inputs['Base Color']); pn.inputs['Specular IOR Level'].default_value=.3; tb.location.y=-.55
# cut peppers: curved little pieces, shiny skin outside, pale and wet inside, dropped on the board by real physics
rng=random.Random(4); cols=[(.62,.012,.008),(.80,.33,.01),(.10,.30,.02)]; inner=[(.75,.16,.08),(.85,.55,.12),(.42,.58,.16)]; mats=[]
for cc,ii in zip(cols,inner):
    for q,rg,sss in ((cc,.16,.08),(ii,.3,.35)):
        m=bpy.data.materials.new('pep'); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*q,1); p.inputs['Roughness'].default_value=rg; p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.01,.004,.002); p.inputs['Coat Weight'].default_value=.5 if rg<.2 else .25; p.inputs['Coat Roughness'].default_value=.08; mats.append(m)
import bmesh
def piece(kind):
    bm=bmesh.new(); w,d,t=rng.uniform(.009,.014),rng.uniform(.009,.015),rng.uniform(.0035,.005); n=4; g=[]
    for z in (0,1):
        g.append([[bm.verts.new(((i/n-.5)*w,(j/n-.5)*d,(z-.5)*t-((i/n-.5)**2)*w*w*26-((j/n-.5)**2)*d*d*9)) for j in range(n+1)] for i in range(n+1)])
    for i in range(n):
        for j in range(n):
            q=bm.faces.new((g[1][i][j],g[1][i+1][j],g[1][i+1][j+1],g[1][i][j+1])); q.material_index=0; q=bm.faces.new((g[0][i][j+1],g[0][i+1][j+1],g[0][i+1][j],g[0][i][j])); q.material_index=1
    for i in range(n):
        for (a0,b0) in (((i,0),(i+1,0)),((i+1,n),(i,n)),((0,i+1),(0,i)),((n,i),(n,i+1))): q=bm.faces.new((g[0][a0[0]][a0[1]],g[0][b0[0]][b0[1]],g[1][b0[0]][b0[1]],g[1][a0[0]][a0[1]])); q.material_index=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me_=bpy.data.meshes.new('pep'); bm.to_mesh(me_); bm.free(); me_.materials.append(mats[kind*2]); me_.materials.append(mats[kind*2+1]); o=bpy.data.objects.new('pep',me_); S.collection.objects.link(o)
    bv=o.modifiers.new('b','BEVEL'); bv.width=.0006; bv.segments=2; su=o.modifiers.new('s','SUBSURF'); su.levels=0; su.render_levels=1; [setattr(f,'use_smooth',True) for f in me_.polygons]; return o
if O.get('food',1):
    bpy.ops.rigidbody.world_add(); S.rigidbody_world.substeps_per_frame=20; side=al.cross(Vector((0,0,1)))
    def rb(o,t,shape,fr=.8): bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.rigidbody.object_add(type=t); o.rigid_body.collision_shape=shape; o.rigid_body.friction=fr; o.rigid_body.use_margin=True; o.rigid_body.collision_margin=.0004; o.select_set(False)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.05)); fl=bpy.context.object; fl.scale=(2,2,.1); fl.hide_render=True; rb(fl,'PASSIVE','BOX'); bpy.ops.mesh.primitive_cube_add(size=1); wl=bpy.context.object; wl.hide_render=True; wl.scale=(.5,.007,.2); wl.location=al*.2+Vector((0,0,.1)); wl.rotation_euler[2]=head; rb(wl,'PASSIVE','BOX',.2)
    for q in range(O.get('n',120)):
        o=piece(rng.choice([0,0,1,1,2])); u=rng.gauss(.0,1)*.045; v=(abs(rng.gauss(0,.032))+.018)*(1 if rng.random()<.72 else -1); o.location=al*(.19+u)+side*v+Vector((0,0,.02+q*.0035)); o.rotation_euler=[rng.uniform(-.8,.8),rng.uniform(-.8,.8),rng.uniform(0,6.3)]; rb(o,'ACTIVE','CONVEX_HULL',.9); o.rigid_body.mass=.003; o.rigid_body.linear_damping=.3; o.rigid_body.angular_damping=.5
    S.frame_end=120; S.rigidbody_world.point_cache.frame_end=120
    for fno in range(1,121): S.frame_set(fno)
cycles(RW,RH,SP); S=bpy.context.scene; hdri(O.get('hdr','brown_photostudio_02'),O.get('hs',1.15),O.get('turn',0))

from anim import *
def view(o):
    look=al*o.get('at',.10)+Vector((o.get('dx',0),0,o.get('up',.045))); cam=bpy.data.cameras.new('c'); cam.lens=o.get('lens',58); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); co.location=look+Vector(o.get('cam',(.16,-.70,.43))); co.rotation_euler=(look-co.location).to_track_quat('-Z','Y').to_euler(); S.camera=co; cam.clip_start=.01; cam.dof.use_dof=True; cam.dof.focus_distance=(al*.17-co.location).length; cam.dof.aperture_fstop=o.get('fs',6.3); cam.shift_x,cam.shift_y=o.get('shift',(0,0)); return co
cam=view(O); area(Vector((-.6,.35,.85)),al*.12,.6,8,(1,.95,.88)); S.camera.data.sensor_fit='VERTICAL'
# --- the cut: the tip stays on the board, the heel of the knife goes up and comes down, the arm follows from shoulder and elbow
tipd=max((kb@np.array(al[:]))); TIP=al*(tipd-.02)+Vector((0,0,.002)); AX=al.cross(Vector((0,0,1))).normalized()
S.frame_set(120); S.rigidbody_world.enabled=False; pep=[o for o in bpy.data.objects if o.name.startswith('pep')]
mats0={o:o.matrix_world.copy() for o in pep}
for o in pep: bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.rigidbody.objects_remove() if hasattr(bpy.ops.rigidbody,'objects_remove') else None
for o,m in mats0.items(): o.matrix_world=m
arm=bpy.data.objects['armhair']; rw=rig.matrix_world.copy(); KN0=root.matrix_world.copy(); PB=rig.pose.bones
WR0=rw@PB['wrist.R'].matrix; SH=rw@PB['upperarm01.R'].head; EL0=rw@PB['lowerarm01.R'].head; WP0=WR0.to_translation(); L1,L2=(EL0-SH).length,(WP0-EL0).length; basis0={b.name:b.matrix_basis.copy() for b in PB}
def swing(b,frm,to): q=frm.rotation_difference(to); ax,an=q.to_axis_angle(); rot(rig,b,ax,math.degrees(an))
def pose(th,slide):
    for b in PB: b.matrix_basis=basis0[b.name]
    R=Matrix.Translation(TIP+slide)@Matrix.Rotation(-th,4,AX)@Matrix.Translation(-TIP); wr=(R@WR0).to_translation(); d=wr-SH; D=min(d.length,(L1+L2)*.999); a=(L1*L1-L2*L2+D*D)/(2*D); h_=math.sqrt(max(L1*L1-a*a,0)); u=d.normalized(); pole=(EL0-SH); pole=(pole-u*pole.dot(u)).normalized(); E=SH+u*a+pole*h_
    bpy.context.view_layer.update(); swing('upperarm01.R',(rw@PB['lowerarm01.R'].head)-SH,E-SH); e=rw@PB['lowerarm01.R'].head; swing('lowerarm01.R',(rw@PB['wrist.R'].head)-e,wr-e)
    M=R@WR0; PB['wrist.R'].matrix=rw.inverted()@Matrix.LocRotScale((rw@PB['wrist.R'].head),M.to_quaternion(),WR0.to_scale()); return R@KN0
vis=[o for o in bpy.data.objects if o.type=='MESH' and o.parent in (rig,body)]+[body]
def angle(t):                                                                    # 3.1 cuts a second, blade down at .18+(i+.99)/3.1, quick down, soft up
    p=((t-.18)*3.1)%1; i=math.floor((t-.18)*3.1); hi=math.radians(12.5+1.6*math.sin(i*2.1)); up=p/.62; return hi*(up*up*(3-2*up) if p<.62 else 1-((p-.62)/.37)**1.7 if p<.99 else 0),i
FR=eval(A[5]); FPS=30; store={}
hide={o:o.hide_viewport for o in vis}
for o in vis: o.hide_viewport=True                                               # pose first without the heavy skin
for f in FR:
    t=f/FPS; th,i=angle(t); th=max(th,0); s_=(t/3.6); sl=AX*(-.006+.012*s_)+al*(.004*math.sin(t*1.7)); kn=pose(th,sl); store[f]=({b.name:b.matrix_basis.copy() for b in PB},kn)
for o in vis: o.hide_viewport=hide[o]
# hair of the forearm rides on the skin
ah=None
root.rotation_mode='QUATERNION'; KB=('upperarm01.R','lowerarm01.R','wrist.R')
for b in KB: PB[b].rotation_mode='QUATERNION'
def setpose(f):
    bs,kn=store[f]
    for b in PB: b.matrix_basis=bs[b.name]
    root.matrix_basis=Matrix(); root.matrix_world=kn
for b in PB: b.matrix_basis=basis0[b.name]
bpy.context.view_layer.update()
class ArmHair(Hair):
    def __init__(s): 
        super().__init__(body,rig,[],'lowerarm02.R'); n=len(arm.data.points); P=np.empty(n*3,np.float32); arm.data.attributes['position'].data.foreach_get('vector',P); c=len(arm.data.curves); P=P.reshape(c,-1,3).astype(float); s.Mw=np.array(body.matrix_world); V=ev_verts(body)@s.Mw[:3,:3].T+s.Mw[:3,3]
        from mathutils.kdtree import KDTree
        k=KDTree(len(V)); [k.insert(v,i) for i,v in enumerate(V)]; k.balance(); r=P[:,0]; s.i=np.fromiter((k.find(a)[1] for a in r),np.int32,c); s.D=P-r[:,None]; s.off=r-V[s.i]; s.R0=np.array(rw@PB['lowerarm02.R'].matrix)[:3,:3]
    def update(s):
        V=ev_verts(body)@s.Mw[:3,:3].T+s.Mw[:3,3]; R=np.array(rw@PB['lowerarm02.R'].matrix)[:3,:3]@np.linalg.inv(s.R0); P=(s.D@R.T)+(V[s.i]+s.off@R.T)[:,None]; arm.data.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); arm.data.update_tag()
ah=ArmHair()
def hop(f):                                                                      # pieces next to the blade jump a little when it lands
    for o,m in mats0.items():
        v=m.to_translation(); d=abs((v.x*AX.x+v.y*AX.y)); t=f/FPS; i=math.floor((t-.18)*3.1-.99+1e-6)+1; c=.18+(i-1+.99)/3.1; u=t-c; r=(hash(o.name)%97)/97; amp=.0055*math.exp(-d/.02)*(.3+r) if i>0 else 0; z=max(0,amp*(1-((u-.065)/.065)**2)) if 0<u<.13 else 0; M=m.copy(); M.translation=v+Vector((0,0,z)); o.matrix_world=M if z==0 else M@Matrix.Rotation(z*40*(r-.5),4,'X')
for f in FR:
    setpose(f); bpy.context.view_layer.update()
    for b in KB: [PB[b].keyframe_insert(c,frame=f) for c in ('location','rotation_quaternion')]
    [root.keyframe_insert(c,frame=f) for c in ('location','rotation_quaternion','scale')]
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.55
def step(f): S.frame_set(f); hop(f); bpy.context.view_layer.update(); ah.update()
if O.get('wide'):                                                               # the same view with more around it, for inside the glass
    k=2840/1920; c=S.camera.data; c.sensor_fit='VERTICAL'; c.sensor_height=c.sensor_height*k; c.shift_y=c.shift_y/k
film(OUT,FR,step,RW,RH,SP)
