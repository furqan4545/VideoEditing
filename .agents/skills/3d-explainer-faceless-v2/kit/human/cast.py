"""the cast: the same people in every scene. They hold things, look at things, close doors. Everything is posed first, then keyed"""
from person import *; from groom import *; from anim import *; import glob, json
def C_(n): return f'clothes/{n}/'+os.path.basename(glob.glob(f'{DATA}/clothes/{n}/*.mhclo')[0])[:-6]
_t=open(HERE+'/team.py').read()                                                  # colours, hairlines and painting are shared with the megaphone scene
exec(_t[_t.index("EY={"):_t.index("PPL=[")])
YOUFACE=dict(mouthSmileLeft=.66,mouthSmileRight=.63,cheekSquintLeft=.55,cheekSquintRight=.55,eyeSquintLeft=.14,eyeSquintRight=.14,eyeWideLeft=.34,eyeWideRight=.34,browDownLeft=.1,browDownRight=.1,browOuterUpLeft=.16,browOuterUpRight=.16,mouthDimpleLeft=.3,mouthDimpleRight=.3)
SPEC=dict(
 YOU=dict(macro=dict(gender=1.0,age=.6,muscle=.6,weight=.56,proportions=.7,height=.6,race=dict(asian=.05,caucasian=.9,african=.05)),skin='toigo_light_skin_male_bronze',tone=(.8,.97,.506),face=YOUFACE,clothes={'top':C_('male_casualsuit01')}),
 W=dict(macro=dict(gender=0.0,age=.5,muscle=.45,weight=.46,proportions=.8,height=.52,cupsize=.45,firmness=.6,race=dict(asian=.15,caucasian=.8,african=.05)),skin='toigo_light_skin_with_natural_makeup',tone=(.95,.93,.503),face=SM(.80,.5),clothes={'top':C_('mindfront_knitted_sweater_01'),'legs':C_('female_casualsuit01')}),
 M=dict(macro=dict(gender=1.0,age=.56,muscle=.58,weight=.52,proportions=.65,height=.55,race=dict(asian=.05,caucasian=.92,african=.03)),skin='middleage_caucasian_male',tone=(.9,.95,.503),face=SM(.70,.45),clothes={'top':C_('namuhekam_male_polo_shirt'),'legs':C_('male_casualsuit04')}))
ss=lambda t,a,b:(lambda u:u*u*u*(u*(u*6-15)+10))(min(max((t-a)/(b-a),0),1))
def frame(o,x,y,z): return Matrix.Translation(o)@Matrix((x,y,z)).transposed().to_4x4()
def hframe(c,fwd,idx):
    """a hand in space: where, which way the fingers point, which way the index side looks"""
    y=Vector(idx).normalized(); x=Vector(fwd); x=(x-y*y.dot(x)).normalized(); return frame(Vector(c),x,y,x.cross(y))
def load_ph(n):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{HERE}/models/{n}/{n}.gltf'); o=[x for x in bpy.data.objects if x not in a]; e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); [setattr(x,'parent',e) for x in o if x.parent is None]; return e
class Actor:
    def __init__(s,k,at=(0,0),turn=0,z=0,hairs=1.0):
        p=dict(SPEC[k]); p['name']=k; p['parts']=EY; s.k=k; s.body,s.parts,s.rig=person(p); body,parts,rig=s.body,s.parts,s.rig; [setattr(o,'name',k+'_'+o.name) for o in parts.values()]
        skin_look(body,**{'SSS strength':.11,'Pore strength':.3 if k=='W' else .55}); skin_tone(body,*p['tone'])
        for a,g in (('L',1),('R',-1)): rot(rig,'upperarm01.'+a,'Y',g*41); rot(rig,'lowerarm01.'+a,'X',-12)
        ev=eye_points(parts); ez,ey,ex=ev[:,2].mean(),ev[:,1].min(),ev[:,0].mean(); s.ez,s.ey=float(ez),float(ey); CC=np.array([ex,ey+.1,ez+.02]); n=lambda a:int(a*hairs); hs=[]
        if k=='W': m=hair_mat('hw',.44,.35,rough=.26,rand=.35); hs=[longhair(body,ez,CC,m,FH,n=n(62000)),brows(body,ez,ey,hair_mat('bw',.80,.3),n=1500,thick=.0042,arch=.0046,z=.0165,L=.0082)]
        if k=='YOU':
            m=hair_mat('hy',.95,.25,rough=.3); b=hair_mat('by',.9,.35); hs=[haircut(body,ez,CC,m,MH,n=n(100000),rad=.000055,comb=(-.45,-.5,.1),lift=.95,top=.04,side=.011,clump=.7),brows(body,ez,ey,m),sideburn(body,ez,CC,b),moustache(body,hair_mat('mo',.94,.3))]; strand(body,'wild_thick_beard',b,length=.34)
        if k=='M': m=hair_mat('hm',.72,.35,rough=.3); b=hair_mat('bm',.7,.4); hs=[haircut(body,ez,CC,m,OH,n=n(85000),rad=.00005,comb=(.75,.35,.12),lift=.7,top=.046,side=.013,clump=.66,messy=.24),brows(body,ez,ey,m,n=1400),sideburn(body,ez,CC,m,n=900,L=.0045)]
        if 'legs' in parts:
            lo=parts['legs']; tz=np.array([v.co.z for v in parts['top'].data.vertices]).min(); import bmesh; b_=bmesh.new(); b_.from_mesh(lo.data); seen=set(); kill=[]
            for v0 in b_.verts:
                if v0 in seen: continue
                st=[v0]; isl=[]; seen.add(v0)
                while st: v=st.pop(); isl.append(v); new=[e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in seen]; seen.update(new); st+=new
                if max(v.co.z for v in isl)>tz+.22: kill+=isl
            bmesh.ops.delete(b_,geom=kill,context='VERTS'); b_.to_mesh(lo.data); b_.free()
        if k=='W': paint(parts['top'],(.10,.36,.24),1.5)
        if k=='YOU':
            nt=parts['eyes'].active_material.node_tree
            for t in [x for x in nt.nodes if x.bl_idname=='ShaderNodeTexImage']:
                L=[l.to_socket for l in t.outputs['Color'].links if l.to_socket.type=='RGBA']
                if L: h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.535; h.inputs['Saturation'].default_value=.72; h.inputs['Value'].default_value=1.12; nt.links.new(t.outputs['Color'],h.inputs['Color']); [nt.links.new(h.outputs[0],q) for q in L]
        dp=parts['top'].modifiers.new('room','DISPLACE'); dp.mid_level=0; dp.strength=.002
        L=lips_of(body); m=Vector((float((L[:,0].max()+L[:,0].min())/2),float(L[:,1].min()),float(L[:,2].mean()))); hd=rig.matrix_world@rig.pose.bones['head'].matrix; s.mouth_l=hd.inverted()@m; s.face_l=hd.to_3x3().inverted()@Vector((0,-1,0)); s.eye_l=hd.inverted()@Vector((float(ex),float(ey)+.012,float(ez)))
        s.hs=hs; s.at=Matrix.Translation((at[0],at[1],z))@Matrix.Rotation(math.radians(turn),4,'Z'); s.turn=turn; s.HF={}; s.key={}; s.face_fn=None
        s.rest0={b.name:b.matrix_basis.copy() for b in rig.pose.bones}; s.fing={'L':{},'R':{}}
    def L(s,M): return s.at.inverted()@M                                         # world -> this person
    def hand(s,side,name,f,each=None,thumb=None,kind='fist'):
        """remember a finger pose and where a held thing sits in it"""
        r=s.rig
        for b in r.pose.bones: b.matrix_basis=s.rest0[b.name]
        bpy.context.view_layer.update(); wr,fw,a,n=hand_frame(r,side); curl(r,side,f=f,each=each or {},thumb=thumb or [('f',0)]); J=lambda k,j,e='head':W(r,f'finger{k}-{j}.{side}',e)
        if kind=='fist': c=sum((J(k,1)*.30+J(k,2,'tail')*.25+J(k,3,'tail')*.25+J(k,2)*.20 for k in (2,3,4,5)),Vector())/4
        else: c=wr+(J(3,1)-wr)*.62+n*.022                                         # the middle of the palm, on the skin
        F=hframe(c,fw,a); s.HF[name]=(r.matrix_world@r.pose.bones['wrist.'+side].matrix).inverted()@F; s.fing[side][name]={b.name:b.matrix_basis.copy() for b in r.pose.bones if b.name.startswith('finger') and b.name.endswith('.'+side)}
        for b in r.pose.bones: b.matrix_basis=s.rest0[b.name]
    def fingers(s,side,a,b=None,u=0):
        for n,m in s.fing[side][a].items():
            q=m.to_quaternion()
            if b: q=q.slerp(s.fing[side][b][n].to_quaternion(),u)
            s.rig.pose.bones[n].matrix_basis=Matrix.LocRotScale(m.to_translation(),q,(1,1,1))
    def start(s):
        for b in s.rig.pose.bones: b.matrix_basis=s.rest0[b.name]
        bpy.context.view_layer.update()
    def reach(s,side,M,pole):
        """M = world frame for the hand pose: x = fingers forward, y = towards the index side, z = out of the palm"""
        r=s.rig; PB=r.pose.bones; WR=s.L(M[1])@s.HF[M[0]].inverted(); wp=WR.to_translation(); w=lambda b:W(r,b+'.'+side); pole=s.at.to_3x3().inverted()@Vector(pole)
        def swing(b,frm,to): x=frm.rotation_difference(to); ax,an=x.to_axis_angle(); rot(r,b+'.'+side,ax,math.degrees(an))
        S0=w('upperarm01'); E0=w('lowerarm01'); w0=w('wrist'); L1,L2=(E0-S0).length,(w0-E0).length; d=wp-S0; D=min(d.length,(L1+L2)*.995); q_=d.length/(L1+L2); s.far=max(getattr(s,'far',0),q_); s.miss=getattr(s,'miss',[])+([(side,round(q_,2))] if q_>1.0 else []); a=(L1*L1-L2*L2+D*D)/(2*D); h=math.sqrt(max(L1*L1-a*a,0)); u=d.normalized(); pl=(pole-u*pole.dot(u)).normalized(); E=S0+u*a+pl*h
        swing('upperarm01',E0-S0,E-S0); e=w('lowerarm01'); swing('lowerarm01',w('wrist')-e,wp-e); fa=(w('wrist')-w('lowerarm01')).normalized(); cur=(r.matrix_world@PB['wrist.'+side].matrix).to_3x3(); want=WR.to_3x3(); qd=(want@cur.inverted()).to_quaternion(); tw=2*math.atan2(Vector((qd.x,qd.y,qd.z)).dot(fa),qd.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
        rot(r,'lowerarm01.'+side,fa,math.degrees(tw)*.25); rot(r,'lowerarm02.'+side,fa,math.degrees(tw)*.45); bpy.context.view_layer.update(); PB['wrist.'+side].matrix=r.matrix_world.inverted()@Matrix.LocRotScale(w('wrist'),want.to_quaternion(),(1,1,1)); bpy.context.view_layer.update()
    def handM(s,side,name): return s.at@s.rig.matrix_world@s.rig.pose.bones['wrist.'+side].matrix@s.HF[name]
    def look(s,target,head=.62,roll=0,body=0.12):
        """turn neck, head and eyes to a point in the world"""
        r=s.rig; bpy.context.view_layer.update(); t=s.at.inverted()@Vector(target); hd=r.matrix_world@r.pose.bones['head'].matrix; e=hd@s.eye_l; d=(t-e).normalized(); yaw=math.degrees(math.atan2(d.x,-d.y)); pit=math.degrees(math.asin(d.z)); rot(r,'spine02','Z',yaw*body); rot(r,'neck02','Z',yaw*head*.4); rot(r,'head','Z',yaw*head*.6); rot(r,'head','X',-pit*head*.9); rot(r,'head','Y',roll)
        hd=r.matrix_world@r.pose.bones['head'].matrix; e=hd@s.eye_l; d=(t-e).normalized(); f=(hd.to_3x3()@s.face_l).normalized(); y2=math.degrees(math.atan2(d.x,-d.y)-math.atan2(f.x,-f.y)); p2=math.degrees(math.asin(d.z)-math.asin(max(-1,min(1,f.z)))); y2=max(-26,min(26,y2)); p2=max(-20,min(20,p2))
        for b in ('eye.L','eye.R'): rot(r,b,'Z',y2); rot(r,b,'X',-p2)
    def head_world(s): return s.at@s.rig.matrix_world@s.rig.pose.bones['head'].matrix
    def save(s,f):
        if getattr(s,'miss',None): print('TOO FAR',s.k,f,s.miss); s.miss=[]
        s.key[f]={b.name:b.matrix_basis.copy() for b in s.rig.pose.bones}
    def ready(s,FR):
        """keys for all moving bones, hair and lashes tied to the skin"""
        PB=s.rig.pose.bones; f0=FR[0]; mv=[b.name for b in PB if len(FR)>1 and any(max(abs(a-c) for r1,r2 in zip(s.key[f][b.name],s.key[f0][b.name]) for a,c in zip(r1,r2))>1e-6 for f in FR)]
        for b in PB: b.rotation_mode='QUATERNION'; b.matrix_basis=s.rest0[b.name]
        bpy.context.view_layer.update(); kb=s.body.data.shape_keys.key_blocks; KN={k.name.split('.')[0]:k.name for k in kb}
        for k in ('eyeBlinkLeft','eyeBlinkRight','jawOpen','mouthFunnel','browInnerUp','mouthPucker'):
            if k not in KN: TargetService.load_target(s.body,f'{DATA}/targets/faceunits/{k}.target',weight=0.0)
        kb=s.body.data.shape_keys.key_blocks; s.KN={k.name.split('.')[0]:k.name for k in kb}; s.f0={k:kb[n].value for k,n in s.KN.items() if k[0].islower() and k.startswith(('eye','mouth','brow','cheek','jaw'))}; s.hair=Hair(s.body,s.rig,s.hs); s.lids=Lids(s.body,s.parts['eyelashes'],[s.KN[k] for k in s.f0])
        e=bpy.data.objects.new('at_'+s.k,None); bpy.context.scene.collection.objects.link(e); s.rig.parent=e; e.matrix_world=s.at; prev={}
        for b in PB: b.matrix_basis=s.key[f0][b.name]
        for f in FR:
            for n in mv:
                PB[n].matrix_basis=s.key[f][n]; q=PB[n].rotation_quaternion
                if n in prev and prev[n].dot(q)<0: PB[n].rotation_quaternion=-q
                prev[n]=PB[n].rotation_quaternion.copy(); PB[n].keyframe_insert('location',frame=f); PB[n].keyframe_insert('rotation_quaternion',frame=f)
        print('KEYED',s.k,len(mv),'arm reach %.2f'%getattr(s,'far',0))
    def face(s,**kw):
        kb=s.body.data.shape_keys.key_blocks
        for k,v in s.f0.items(): kb[s.KN[k]].value=kw.get(k,v)
    def blink(s,t,times): return max([0]+[min(1,1.25*math.exp(-((t-c)/.055)**2)) for c in times])
    def expr(s,t,blinks=(),**add):
        bl=s.blink(t,blinks); k={a:v for a,v in s.f0.items()}
        for a,v in add.items():
            for n in ([a] if a in k else [a+'Left',a+'Right']): k[n]=k.get(n,0)+v
        for a in ('Left','Right'): k['eyeBlink'+a]=bl; k['eyeWide'+a]*=1-bl
        s.face(**k)
    def follow(s): s.lids.update(); s.hair.update()
def keyobj(o,f,M):
    o.rotation_mode='QUATERNION'; q0=o.rotation_quaternion.copy(); o.matrix_world=M
    if q0.dot(o.rotation_quaternion)<0: o.rotation_quaternion=-o.rotation_quaternion
    [o.keyframe_insert(c,frame=f) for c in ('location','rotation_quaternion','scale')]
def hide_all():
    v=[o for o in bpy.data.objects if o.type in ('MESH','CURVES')]; h={o:o.hide_viewport for o in v}; [setattr(o,'hide_viewport',True) for o in v]; return lambda: [setattr(o,'hide_viewport',h[o]) for o in v]
def camera(loc,tgt,fov,dist,fs=5.0,focus=None):
    S=bpy.context.scene; c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=36*dist/fov; c.dof.use_dof=True; c.dof.focus_distance=focus or dist; c.dof.aperture_fstop=fs; c.clip_start=.02; return o
