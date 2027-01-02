import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from person import *; from groom import *; from anim import *; import glob
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=eval(A[4]); O=eval(A[5]) if len(A)>5 else {}
def C_(n): return f'clothes/{n}/'+os.path.basename(glob.glob(f'{DATA}/clothes/{n}/*.mhclo')[0])[:-6]
EY={'eyes':'eyes/high-poly/high-poly','teeth':'teeth/teeth_base/teeth_base','tongue':'tongue/tongue01/tongue01','eyelashes':'eyelashes/eyelashes01/eyelashes01'}
SM=lambda a,b=.35:dict(mouthSmileLeft=a,mouthSmileRight=a*.96,cheekSquintLeft=b,cheekSquintRight=b,eyeWideLeft=.25,eyeWideRight=.25,browOuterUpLeft=.15,browOuterUpRight=.15,mouthDimpleLeft=.2,mouthDimpleRight=.2)
MH=[(0,.057),(14,.055),(28,.056),(40,.049),(50,.037),(58,.022),(66,.004),(72,-.026),(84,-.034),(90,-.03),(104,-.03),(112,-.035),(130,-.05),(180,-.066)]
OH=[(0,.066),(14,.067),(26,.078),(38,.072),(50,.050),(60,.028),(68,.004),(74,-.022),(84,-.03),(104,-.03),(112,-.035),(130,-.05),(180,-.062)]
FH=[(0,.060),(15,.059),(30,.055),(42,.046),(52,.034),(62,.018),(72,0),(82,-.018),(104,-.02),(115,-.03),(140,-.05),(180,-.062)]
def tint(o,hue=.5,sat=1.,val=1.):
    for m in o.data.materials:
        nt=m.node_tree
        for t in [n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage']:
            L=[l.to_socket for l in t.outputs['Color'].links if l.to_socket.type=='RGBA' and 'ormal' not in l.to_socket.name]
            if L and 'nor' not in (t.image.name.lower() if t.image else ''): h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=hue; h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; nt.links.new(t.outputs['Color'],h.inputs['Color']); [nt.links.new(h.outputs[0],q) for q in L]
def paint(o,col,mix=1.0,flat=0):
    for m in o.data.materials:
        nt=m.node_tree
        for p in [n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled']:
            s=p.inputs['Base Color']; x=nt.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; 
            if s.links:
                bw=nt.nodes.new('ShaderNodeHueSaturation'); bw.inputs['Saturation'].default_value=0; bw.inputs['Value'].default_value=mix; nt.links.new(s.links[0].from_socket,bw.inputs['Color']); fl=nt.nodes.new('ShaderNodeMixRGB'); fl.inputs[0].default_value=flat; fl.inputs[2].default_value=(.62,.62,.62,1); nt.links.new(bw.outputs[0],fl.inputs[1]); nt.links.new(fl.outputs[0],x.inputs[1])
            else: x.inputs[1].default_value=(1,1,1,1)
            x.inputs[2].default_value=(*col,1); nt.links.new(x.outputs[0],s)
PPL=[dict(k='W',at=(0,0),turn=0,hand='R',name='woman',macro=dict(gender=0.0,age=.5,muscle=.45,weight=.46,proportions=.8,height=.52,cupsize=.45,firmness=.6,race=dict(asian=.15,caucasian=.8,african=.05)),skin=O.get('wskin','toigo_light_skin_with_natural_makeup'),face=SM(.80,.5),parts=EY,clothes={'top':C_(O.get('wtop','mindfront_knitted_sweater_01')),'legs':C_('female_casualsuit01')}),
     dict(k='B',at=(-.27,.36),turn=7,hand='R',name='youngman',macro=dict(gender=1.0,age=.5,muscle=.6,weight=.5,proportions=.75,height=.47,race=dict(asian=.0,caucasian=.05,african=.95)),skin='young_african_male',face=SM(.66),parts=EY,clothes={'top':C_('toigo_fisherman_sweater'),'legs':C_('male_casualsuit04')}),
     dict(k='C',at=(.27,.36),turn=-7,hand='L',name='oldman',macro=dict(gender=1.0,age=.86,muscle=.45,weight=.58,proportions=.6,height=.52,race=dict(asian=.05,caucasian=.95,african=.0)),skin='old_caucasian_male',face=SM(.66),parts=EY,clothes={'top':C_('male_casualsuit01'),'specs':C_(O.get('specs','frankyaye_glasses_library_male'))})]
only=O.get('only'); T=[]
for p in PPL:
    if only and p['k'] not in only: continue
    body,parts,rig=person(p); k=p['k']; [setattr(o,'name',k+'_'+o.name) for o in parts.values()]
    skin_look(body,**{'SSS strength':.11,'Pore strength':.5 if k!='W' else .3}); skin_tone(body,*dict(W=(.95,.93,.503),B=(.95,1.05,.5),C=(.86,1.0,.503))[k])
    for s,g in (('L',1),('R',-1)): rot(rig,'upperarm01.'+s,'Y',g*41); rot(rig,'lowerarm01.'+s,'X',-12)
    ev=eye_points(parts); ez,ey,ex=ev[:,2].mean(),ev[:,1].min(),ev[:,0].mean(); CC=np.array([ex,ey+.1,ez+.02]); hs=[]
    if k=='W': m=hair_mat('hw',.44,.35,rough=.26,rand=.35); hs=[longhair(body,ez,CC,m,FH,n=O.get('hn',62000)),brows(body,ez,ey,hair_mat('bw',.80,.3),n=1500,thick=.0042,arch=.0046,z=.0165,L=.0082)]
    if k=='B': m=hair_mat('hb',1.0,.1,rough=.35); hs=[haircut(body,ez,CC,m,MH,n=90000,comb=(.1,-.2,.3),lift=1.5,top=.013,side=.005,clump=.35,messy=.7,locks=40),brows(body,ez,ey,m,n=1500),sideburn(body,ez,CC,m,n=1500,L=.004),moustache(body,m,n=1700,L=.0045)]
    if k=='C': m=hair_mat('hc',.10,.1,rough=.34,rand=.5); hn=[x for x in m.node_tree.nodes if x.bl_idname=='ShaderNodeBsdfHairPrincipled'][0]; hn.parametrization='COLOR'; hn.inputs['Color'].default_value=(.40,.42,.45,1); hs=[haircut(body,ez,CC,m,OH,n=62000,comb=(.7,.45,.05),lift=.55,top=.045,side=.013,clump=.6,messy=.2,part=-.02),brows(body,ez,ey,m,n=1300,L=.0105),moustache(body,m,n=3000,L=.0085)]; strand(body,'wild_thick_beard',m,length=.26)
    if 'legs' in parts:                                                          # only the trousers of that outfit
        import bmesh; lo=parts['legs']; tz=np.array([v.co.z for v in parts['top'].data.vertices]).min(); b_=bmesh.new(); b_.from_mesh(lo.data); 
        seen=set(); kill=[]
        for v0 in b_.verts:
            if v0 in seen: continue
            st=[v0]; isl=[]; seen.add(v0)
            while st: v=st.pop(); isl.append(v); new=[e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in seen]; seen.update(new); st+=new
            if max(v.co.z for v in isl)>tz+.22: kill+=isl
        print('TROUSERS',k,len(kill),'of',len(b_.verts)); bmesh.ops.delete(b_,geom=kill,context='VERTS'); b_.to_mesh(lo.data); b_.free()
    if k=='W': paint(parts['top'],(.10,.36,.24),1.5); 
    if k=='B': paint(parts['top'],(.80,.43,.05),1.7,.80)
    dp=parts['top'].modifiers.new('room','DISPLACE'); dp.mid_level=0; dp.strength=dict(W=.0015,B=.0085,C=.002)[k]
    T.append(dict(k=k,p=p,body=body,parts=parts,rig=rig,hs=hs,ez=ez,ey=ey))
# --- megaphones, held by the handle
G={}
def mega(k):
    o=[x for x in load_glb('megaph') if x.type=='MESH'][0]; w=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix(); o.data.transform(w); e=bpy.data.objects.new('mg_'+k,None); bpy.context.scene.collection.objects.link(e); o.parent=e; return e
SC=.0093; U=Vector((.31,0,.951)).normalized(); Fm=(Vector((-1,0,0))-U*U.dot(Vector((-1,0,0)))).normalized(); HC=Vector((1.4,0,8.6))
for q in T:
    r,s=q['rig'],q['p']['hand']; curl(r,s,f=(64,76,42),each={2:(48,62,34)},thumb=[('f',0)]); wr,f,a,n=hand_frame(r,s); J=lambda k,j,e='head':W(r,f'finger{k}-{j}.{s}',e)
    c=sum((J(k,1)*.30+J(k,2,'tail')*.25+J(k,3,'tail')*.25+J(k,2)*.20 for k in (2,3,4,5)),Vector())/4; fp=(f-a*a.dot(f)).normalized(); MH_=Matrix((a,fp,a.cross(fp))).transposed(); MM=Matrix((U,Fm,U.cross(Fm))).transposed()
    M=Matrix.Translation(c)@(MH_@MM.inverted()).to_4x4()@Matrix.Scale(SC,4)@Matrix.Translation(-HC); q['mg']=mega(q['k']); q['mg'].matrix_world=M; q['G']=(r.matrix_world@r.pose.bones['wrist.'+s].matrix).inverted()@M; q['base']={b.name:b.matrix_basis.copy() for b in r.pose.bones}
def meg_matrix(mouth,yaw,pitch,roll=0):                                          # back end at a point, bell along yaw / pitch (0,0 = at the camera)
    R=Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(-pitch),3,'X')@Matrix.Rotation(math.radians(90),3,'Z')@Matrix.Rotation(math.radians(roll),3,'X'); return Matrix.Translation(mouth)@R.to_4x4()@Matrix.Scale(SC,4)@Matrix.Translation(Vector((-15.2,0,-18.7)))
def ikarm(rig,s,M,G,pole):
    PB=rig.pose.bones; WR=M@G.inverted(); wp=WR.to_translation(); w=lambda b:W(rig,b+'.'+s)
    def swing(b,frm,to): x=frm.rotation_difference(to); ax,an=x.to_axis_angle(); rot(rig,b+'.'+s,ax,math.degrees(an))
    S0=w('upperarm01'); E0=w('lowerarm01'); w0=w('wrist'); L1,L2=(E0-S0).length,(w0-E0).length; d=wp-S0; D=min(d.length,(L1+L2)*.995); a=(L1*L1-L2*L2+D*D)/(2*D); h=math.sqrt(max(L1*L1-a*a,0)); u=d.normalized(); pl=(pole-u*pole.dot(u)).normalized(); E=S0+u*a+pl*h
    swing('upperarm01',E0-S0,E-S0); e=w('lowerarm01'); swing('lowerarm01',w('wrist')-e,wp-e); fa=(w('wrist')-w('lowerarm01')).normalized(); cur=(rig.matrix_world@PB['wrist.'+s].matrix).to_3x3(); want=WR.to_3x3(); qd=(want@cur.inverted()).to_quaternion(); tw=2*math.atan2(Vector((qd.x,qd.y,qd.z)).dot(fa),qd.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
    rot(rig,'lowerarm01.'+s,fa,math.degrees(tw)*.25); rot(rig,'lowerarm02.'+s,fa,math.degrees(tw)*.45); bpy.context.view_layer.update(); PB['wrist.'+s].matrix=rig.matrix_world.inverted()@Matrix.LocRotScale(w('wrist'),want.to_quaternion(),(1,1,1))
ss=lambda t,a,b:(lambda u:u*u*u*(u*(u*6-15)+10))(min(max((t-a)/(b-a),0),1))
PAR=dict(W=dict(t=(1.72,2.42),dn=((-.20,-.20,-.60),-12,-32),up=(0,O.get('wp',-15)),sw=0.0),B=dict(t=(1.82,2.50),dn=((-.13,-.22,-.62),-4,-46),up=(-20,8),sw=1.3),C=dict(t=(1.88,2.58),dn=((.13,-.22,-.62),4,-46),up=(20,8),sw=2.4))
def pose(q,t):
    r=q['rig']; P=PAR[q['k']]; s=q['p']['hand']; sx=-1 if s=='R' else 1
    for b in r.pose.bones: b.matrix_basis=q['base'][b.name]
    u=ss(t,*P['t']); sw=P['sw']; y=3.2*math.sin(t*1.5+sw); rot(r,'spine02','Z',y*.35+(-sx*3)*u); rot(r,'spine03','Y',.9*math.sin(t*1.9+sw)); rot(r,'neck02','Z',y*.35); rot(r,'head','Z',y*.5+P['up'][0]*.30*u); rot(r,'head','Y',(2.4*math.sin(t*1.25+sw*2)+ {'W':3.5,'B':-3,'C':3}[q['k']])*(1-.6*u)); rot(r,'head','X',-3.2*(1-u)*ss(t,.3,1.0)+1.6*math.sin(t*2.2+sw)+(1.1*math.sin(t*9+sw))*u)
    hd=r.matrix_world@r.pose.bones['head'].matrix; l=q['mouth_l']; mo=hd@l; fw=(hd.to_3x3()@q['face_l']).normalized(); ya=P['up'][0]+y*.4; mup=mo+Vector((math.sin(math.radians(ya))*.022,-math.cos(math.radians(ya))*.022,-.004)); dn=Vector((0,0,q['ez']))+Vector(P['dn'][0])+Vector((.008*math.sin(t*1.6+sw),0,.006*math.sin(t*2.1+sw)))
    A_,B_=meg_matrix(dn,P['dn'][1],P['dn'][2]),meg_matrix(mup,ya,P['up'][1]+1.3*math.sin(t*9+sw)*u); loc=A_.to_translation().lerp(B_.to_translation(),u); mid=Vector((sx*.05,-.16,0))*math.sin(math.pi*u); aq,bq=A_.to_quaternion(),B_.to_quaternion(); pv=Vector((1.4,0,8.6)); pa,pb_=A_@pv,B_@pv; Rq=aq.slerp(bq,u).to_matrix(); hp=pa.lerp(pb_,u)+mid; M=Matrix.Translation(hp)@Rq.to_4x4()@Matrix.Scale(SC,4)@Matrix.Translation(-pv)
    ikarm(r,s,M,q['G'],Vector((sx*(.35+.55*u),.25,-1))); return M,u
# where the mouth is, in head space
for q in T:
    L=lips_of(q['body']); m=Vector((float((L[:,0].max()+L[:,0].min())/2),float(L[:,1].min()),float(L[:,2].mean()))); hd=q['rig'].matrix_world@q['rig'].pose.bones['head'].matrix; q['mouth_l']=hd.inverted()@m; q['face_l']=hd.to_3x3().inverted()@Vector((0,-1,0))
S=bpy.context.scene; vis=[o for o in bpy.data.objects if o.type in ('MESH','CURVES')]; hv={o:o.hide_viewport for o in vis}
for o in vis: o.hide_viewport=True
store={}
for f in FR:
    for q in T: M,u=pose(q,f/30); store[f,q['k']]=({b.name:b.matrix_basis.copy() for b in q['rig'].pose.bones},M,u)
for o in vis: o.hide_viewport=hv[o]
for q in T: [setattr(b,'matrix_basis',q['base'][b.name]) for b in q['rig'].pose.bones]
bpy.context.view_layer.update()
for q in T:
    kb=q['body'].data.shape_keys.key_blocks; KN={k.name.split('.')[0]:k.name for k in kb}
    for k in ('eyeBlinkLeft','eyeBlinkRight','jawOpen','mouthFunnel'):
        if k not in KN: TargetService.load_target(q['body'],f'{DATA}/targets/faceunits/{k}.target',weight=0.0)
    kb=q['body'].data.shape_keys.key_blocks; q['KN']={k.name.split('.')[0]:k.name for k in kb}; q['f0']={k:kb[n].value for k,n in q['KN'].items() if k[0].islower() and k.startswith(('eye','mouth','brow','cheek','jaw'))}; q['hair']=Hair(q['body'],q['rig'],q['hs']); q['lids']=Lids(q['body'],q['parts']['eyelashes'],[q['KN'][k] for k in q['f0']])
# --- each of them stands on the same paper backdrop
for q in T:
    e=bpy.data.objects.new('at_'+q['k'],None); S.collection.objects.link(e); q['rig'].parent=e; q['at']=e; (x,y),tr=q['p']['at'],q['p']['turn']; e.location=(x,y,0); e.rotation_euler[2]=math.radians(tr)
pm=bpy.data.materials.new('paper'); pp=pm.node_tree.nodes['Principled BSDF']; pp.inputs['Roughness'].default_value=.85; import bmesh
yb=1.9; pr=[(-4,0)]+[(yb-.9+.9*math.sin(a),.9-.9*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(yb,5)]; V=[(x,y,z) for y,z in pr for x in (-6,6)]; m=bpy.data.meshes.new('bg'); m.from_pydata(V,[],[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(pr)-1)]); [setattr(f,'use_smooth',True) for f in m.polygons]; bo=bpy.data.objects.new('bg',m); S.collection.objects.link(bo); m.materials.append(pm)
cycles(RW,RH,SP); w=hdri('brown_photostudio_02',.22,0); w.cycles_visibility.camera=False if hasattr(w,'cycles_visibility') else None
area((-1.9,-2.3,2.7),(0,.1,1.35),1.5,66,(1,.95,.89)); area((2.3,-1.9,1.9),(0,.1,1.3),1.8,15,(.93,.96,1)); area((-1.5,1.5,2.6),(0,.2,1.5),.9,42,(1,.95,.9)); area((1.6,1.5,2.5),(0,.2,1.5),.9,34,(1,.97,.94)); BL=area((0,.9,3.2),(0,1.9,1.3),1.6,14,(1,1,1))
cam=bpy.data.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); D_=3.3; co.location=(0,-D_,1.52); tgt=Vector((0,0,O.get('cz',1.40))); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=36*D_/O.get('fov',1.76); S.camera=co; cam.dof.use_dof=True; cam.dof.focus_distance=D_-.1; cam.dof.aperture_fstop=5.0
if 'eye' in O: q=T[0]; c0=Vector((q['p']['at'][0],q['p']['at'][1]-1.5,q['ez'])); co.location=c0; co.rotation_euler=(Vector((q['p']['at'][0],q['p']['at'][1],q['ez']-.03))-c0).to_track_quat('-Z','Y').to_euler(); cam.lens=36*1.5/.5; cam.dof.use_dof=False
bpy.context.view_layer.update(); S.render.motion_blur_shutter=.5
for q in T:                                                                      # keys, so the fast lift gets real motion blur
    PB=q['rig'].pose.bones; f0=FR[0]; mv=[b.name for b in PB if any(max(abs(a-c) for r1,r2 in zip(store[f,q['k']][0][b.name],store[f0,q['k']][0][b.name]) for a,c in zip(r1,r2))>1e-6 for f in FR)] if len(FR)>1 else []; q['mg'].rotation_mode='QUATERNION'
    for b in PB: b.rotation_mode='QUATERNION'; b.matrix_basis=store[f0,q['k']][0][b.name]
    for f in FR:
        bs,M,a=store[f,q['k']]
        for n in mv: PB[n].matrix_basis=bs[n]; PB[n].keyframe_insert('location',frame=f); PB[n].keyframe_insert('rotation_quaternion',frame=f)
        q['mg'].matrix_world=q['at'].matrix_world@M; [q['mg'].keyframe_insert(c,frame=f) for c in ('location','rotation_quaternion','scale')]
    print('KEYED',q['k'],len(mv))
TEAL,RED=np.array([.045,.27,.24]),np.array([.42,.008,.010])
def step(f):
    S.frame_set(f); S.render.use_motion_blur=(49<=f<=80); t=f/30; u=ss(t,1.9,2.55); pp.inputs['Base Color'].default_value=(*(TEAL*(1-u)+RED*u),1)
    for q in T:
        bs,M,a=store[f,q['k']]; r=q['rig']; kb=q['body'].data.shape_keys.key_blocks; V_=lambda k:kb[q['KN'][k]]; sw=PAR[q['k']]['sw']
        for k,v in q['f0'].items(): V_(k).value=v
        bl=max(min(1,1.25*math.exp(-((t-c)/.055)**2)) for c in {'W':(.95,2.85),'B':(1.3,3.0),'C':(.55,3.2)}[q['k']]); talk=.5+.5*math.sin(t*9+sw)
        for s in ('Left','Right'): V_('eyeBlink'+s).value=bl; V_('eyeWide'+s).value=q['f0']['eyeWide'+s]*(1-bl); V_('mouthSmile'+s).value=q['f0']['mouthSmile'+s]*(1-.35*a)+.10*ss(t,.4,1.1)*(1-a); V_('cheekSquint'+s).value=q['f0']['cheekSquint'+s]+.25*a
        a2=ss(a,.72,1.0); V_('jawOpen').value=a2*(.20+.26*talk); V_('mouthFunnel').value=a2*.25
    bpy.context.view_layer.update()
    for q in T: q['lids'].update(); q['hair'].update()
def where(f):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    (S.frame_set(f) if O.get('track') else step(f)); bpy.context.view_layer.update(); q=T[0]; R=q['mg'].matrix_world; c=w2c(S,co,R@Vector((-21.9,0,18.7))); e=w2c(S,co,R@Vector((-21.9,11.4,18.7))); k_=w2c(S,co,R@Vector((-9,0,18.7))); BT[f]=(round(k_.x*1080,2),round((1-k_.y)*1920,2)); print('BELL',f,round(c.x*1080,1),round((1-c.y)*1920,1),'r',round(abs(e.x-c.x)*1080,1),'cap',BT[f])
    if f!=FR[-1]: return
    for q in T: h=w2c(S,co,q['at'].matrix_world@Vector((0,q['ey']+.1,q['ez']+.13))); print('HEADTOP',q['k'],round(h.x*1080),round((1-h.y)*1920))
if O.get('hi'):
    x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
BT={}; import json
if O.get('track'):
    for o in vis: o.hide_viewport=True
    for f in FR[:-1]: where(f)
    for o in vis: o.hide_viewport=hv[o]
where(FR[-1]); json.dump(BT,open(HERE+'/out/bell.json','w')) if O.get('track') else None
if not O.get('track'): film(OUT,FR,step,RW,RH,SP)
