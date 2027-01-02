import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; import cast
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=0.0; FT=lambda f:T0+f/30
S=bpy.context.scene; S.render.resolution_x,S.render.resolution_y=RW,RH; rad=math.radians; HN=O.get('h',1); TRK=O.get('track'); mixM=lambda A_,B_,u: Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1))
def mesh(name,V,F,mt,smooth=True):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V],[],F); [setattr(f,'use_smooth',smooth) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt); return o
# ---------- camera: low and level, the picture shifted up, so the sign stays a clean rectangle
D_=3.6; CZ=.88; MZ=1.392; FV=2.286; PXM=1920/FV; wx=lambda p:(p-540)/PXM; wz=lambda p:MZ+(960-p)/PXM      # picture pixels -> metres at the sign
c=camera((0,-D_,CZ),(0,0,CZ),FV,D_,2.0,3.5); c.data.shift_y=(MZ-CZ)/FV
def cam(f): t=FT(f); c.data.lens=36*D_/(FV*(1+.030*(1-ss(t,-.6,2.55)))); c.data.shift_y=(MZ-CZ)/FV; c.data.dof.focus_distance=3.55
# ---------- the sign
X0,X1,Z1,Z0_=wx(365),wx(955),wz(585),wz(965); LZ=1.308                            # LZ = underside of the lip: money goes in here
steel=mat('steel',Base_Color=(.42,.42,.43),Metallic=1.0,Roughness=.30); black=mat('blk',Base_Color=(.012,.012,.014),Roughness=.38,Coat_Weight=.4)
def panel():
    r=.016; P=[]
    for cx,cz,a0 in ((X1-r,Z1-r,0),(X0+r,Z1-r,90),(X0+r,Z0_+r,180),(X1-r,Z0_+r,270)): P+=[(cx+r*math.cos(rad(a0+k*9)),-.004,cz+r*math.sin(rad(a0+k*9))) for k in range(11)]
    m=bpy.data.materials.new('panel'); nt=m.node_tree; p=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/ads_panel.png'); nt.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=O.get('glow',4.2); p.inputs['Base Color'].default_value=(0,0,0,1); p.inputs['Roughness'].default_value=1; p.inputs['Specular IOR Level'].default_value=0
    o=mesh('panel',P,[tuple(range(len(P)))[::-1]],m,False); uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',((o.data.vertices[l.vertex_index].co.x-X0)/(X1-X0),(o.data.vertices[l.vertex_index].co.z-Z0_)/(Z1-Z0_))) for i,l in enumerate(o.data.loops)]; return o
panel()
def halo():
    m=bpy.data.materials.new('halo'); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); a=N('ShaderNodeAddShader'); t=N('ShaderNodeBsdfTransparent'); e_=N('ShaderNodeEmission'); e_.inputs[0].default_value=(1,.56,.10,1); tc=N('ShaderNodeTexCoord'); g_=N('ShaderNodeTexGradient'); g_.gradient_type='QUADRATIC_SPHERE'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.25,2.0,2.0); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.45; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],g_.inputs[0]); L(g_.outputs['Fac'],mu.inputs[0]); L(mu.outputs[0],e_.inputs[1]); L(t.outputs[0],a.inputs[0]); L(e_.outputs[0],a.inputs[1]); L(a.outputs[0],o.inputs[0]); q=mesh('halo',[(-.9,0,-.6),(.9,0,-.6),(.9,0,.6),(-.9,0,.6)],[(0,1,2,3)],m,False); q.location=((X0+X1)/2,.19,(Z0_+Z1)/2); q.visible_shadow=False; q.visible_diffuse=False; q.visible_glossy=False
halo(); e=.024; box('back',(X0-e,.0,LZ+.03),(X1+e,.16,Z1+e),black,.006); [box('fr',a,b,steel,.004) for a,b in (((X0-e,-.016,Z1),(X1+e,.01,Z1+e)),((X0-e,-.016,Z0_-.004),(X0,.01,Z1)),((X1,-.016,Z0_-.004),(X1+e,.01,Z1)))]
box('lip',(X0-e,-.022,LZ),(X1+e,.014,Z0_-.002),steel,.006); box('lipb',(X0-e,.050,LZ),(X1+e,.16,Z0_),black,.004)
SX=wx(535); g=mat('slit',Base_Color=(0,0,0)); p_=g.node_tree.nodes['Principled BSDF']; p_.inputs['Emission Color'].default_value=(.25,1,.35,1); p_.inputs['Emission Strength'].default_value=7
box('sl',(SX-.075,.012,LZ+.012),(SX+.075,.052,LZ+.016),g,0); box('pl',(SX-.085,-.0255,LZ+.006),(SX+.085,-.020,LZ+.046),black,.003); [box('led',(SX+d-.0035,-.0275,LZ+.020),(SX+d+.0035,-.0245,LZ+.030),g,.001) for d in np.linspace(-.066,.066,7)]
px_=wx(780); pole=lathe('pole',[(0,0),(.11,0),(.11,.012),(.045,.022),(.036,.05),(.034,LZ+.02),(0,LZ+.02)],48); pole.data.materials.append(black); pole.location=(px_,.085,0)
# ---------- our own money
BL,BW=.235,.100; bm_=image_mat('bill','bill.png',.72); p=bm_.node_tree.nodes['Principled BSDF']; h_=bm_.node_tree.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value=1.5; h_.inputs['Value'].default_value=.95; mx=bm_.node_tree.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[2].default_value=(.62,.92,.62,1); q=p.inputs['Base Color'].links[0].from_socket; L_=bm_.node_tree.links.new; L_(q,h_.inputs['Color']); L_(h_.outputs[0],mx.inputs[1]); L_(mx.outputs[0],p.inputs['Base Color'])
def billmesh(bend,twist,cup,seed,n=36,k=12):
    V=[];r=np.random.default_rng(seed); ph=r.random(3)*6
    for j in range(k+1):
        for i in range(n+1): u,v=i/n-.5,j/k-.5; V.append((u*BL,v*BW,bend*(u*u*4-.33)*.5+twist*u*v*4+cup*(v*v*4)+.0022*math.sin(u*11+ph[0])*abs(u)*2))
    m=bpy.data.meshes.new('bill'); m.from_pydata(V,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)]); uv=m.uv_layers.new()
    for l in m.loops: a=l.vertex_index; uv.data[l.index].uv=((a%(n+1))/n,(a//(n+1))/k)
    [setattr(f,'use_smooth',True) for f in m.polygons]; m.materials.append(bm_); return m
def billobj(m): o=bpy.data.objects.new('bill',m); lk(o); return o
UP=Matrix(((0,-1,0),(0,0,-1),(1,0,0))).to_4x4()                                   # a note standing on its short edge, face to us
STIFF=billmesh(.004,.001,.004,1); FLY=[billmesh(b,t,c_,s) for b,t,c_,s in ((.035,.012,.006,2),(-.045,.010,.004,3),(.025,-.018,.008,4))]
HB=[billobj(STIFF),billobj(STIFF)]                                                # the two notes he feeds in
# ---------- him: the business owner, worried
cast.SPEC['YOU']['face']=dict(mouthSmileLeft=.02,mouthSmileRight=.02,mouthFrownLeft=.34,mouthFrownRight=.30,browInnerUp=.50,browDownLeft=.05,browDownRight=.05,eyeWideLeft=.38,eyeWideRight=.38,eyeSquintLeft=.06,eyeSquintRight=.06,cheekSquintLeft=.05,cheekSquintRight=.05,mouthPressLeft=.15,mouthPressRight=.15,browOuterUpLeft=.10,browOuterUpRight=.10)
Y=Actor('YOU',(-.495,-.01),36,z=-.035,hairs=.02 if TRK else HN)
Y.hand('L','pinch',(2,10,8),{2:(-3,5,3),3:(30,46,28),4:(42,56,32),5:(50,60,34)},thumb=[('f',-4),('n',-20),('n',-6)],kind='palm'); Y.hand('L','open',(-4,6,6),thumb=[('f',4),('n',8),('n',0)],kind='palm'); Y.hand('R','wad',(34,44,26),thumb=[('f',-14),('n',12),('n',0)],kind='palm')
BE=rad(10)
def grip(B): R=B.to_3x3(); return hframe(B@Vector((-.0395,.034,-.153)),R@Vector((math.cos(BE),0,math.sin(BE))),R@Vector((-math.sin(BE),0,math.cos(BE))))
def at_slot(ins): return Matrix.Translation((SX,.030,LZ+ins-BL/2))
def wadM(t): return Matrix.Translation((-.340,-.250+.003*math.sin(t*1.3),1.200+.004*math.sin(t*1.7)))@Matrix.Rotation(rad(-14),4,'Z')@Matrix.Rotation(rad(-8),4,'X')@Matrix.Rotation(rad(9),4,'Y')
def noteA(t): return at_slot(.065+.035*ss(t,.0,.30)+.22*ss(t,.30,.58)**1.3)
def noteB(t):
    if t<1.02: return wadM(t)@Matrix.Translation((.02,.012,.055))
    u=ss(t,1.02,1.62); M=mixM(wadM(1.02)@Matrix.Translation((.02,.012,.055)),at_slot(-.012),u); M.translation+=Vector((.03,-.07,.035))*math.sin(math.pi*u)
    if t>=1.62: M=at_slot(-.012+.092*ss(t,1.62,1.86)+.24*ss(t,2.36,2.60)**1.4)
    return M
def handL(t):
    """the wrist, and how open the hand is"""
    w=lambda M:M@Y.HF['pinch'].inverted(); o=Y.HF['open'].inverted(); empty=hframe((SX-.055,.0,1.085),(.90,-.30,.10),(-.05,-.35,1))@o
    if t<.33: return w(grip(noteA(t))),0
    if t<1.02:
        u=ss(t,.36,.96); m=mixM(w(grip(noteA(.33))),w(grip(noteB(1.02))),u); m.translation+=Vector((.03,-.07,-.035))*math.sin(math.pi*u); return m,ss(t,.33,.50)*(1-ss(t,.80,1.0))
    if t<2.40: return w(grip(noteB(t))),0
    u=ss(t,2.44,3.0); return mixM(w(grip(noteB(2.40))),empty,u),ss(t,2.40,2.62)
CAMP=Vector((0,-D_,CZ+.35))
def you(t):
    a=Y; a.start(); nd=lambda c_,w: math.exp(-((t-c_)/w)**2); rot(a.rig,'spine02','Y',1.0*math.sin(t*1.5+.4)); rot(a.rig,'spine03','Z',1.4*math.sin(t*1.2)); rot(a.rig,'spine03','X',4+2.5*nd(.25,.25)+3*nd(1.8,.3)-3*nd(2.52,.16)); rot(a.rig,'clavicle.L','Y',-3*ss(t,2.5,2.9)); rot(a.rig,'clavicle.R','Y',3*ss(t,2.5,2.9)) if 'clavicle.R' in a.rig.pose.bones else None
    sl=Vector((SX+.02,-.52,1.22)); wd=Vector((-.30,-.27,1.25)); g=ss(t,.50,.80)*(1-ss(t,1.10,1.40)); k=ss(t,1.68,2.0); gl=ss(t,2.44,2.58)*(1-ss(t,2.78,3.02)); a.look(sl.lerp(wd,g).lerp(CAMP,k*(1-.85*gl)),.66,roll=-3+2*math.sin(t*1.4)-3*k); rot(a.rig,'head','Z',3.0*ss(t,2.9,3.1)*math.sin((t-2.9)*9))
    m,op=handL(t); a.fingers('L','pinch','open',op); a.HF['tmp']=Matrix(); a.reach('L',('tmp',m),(-.45,.45,-.8))
    W_=wadM(t); R=W_.to_3x3(); a.fingers('R','wad'); a.reach('R',('wad',hframe(W_@Vector((-.030,-.016,-.090)),R@Vector((.96,0,.28)),R@Vector((-.28,0,.96)))),(-.8,.3,-1))
un=hide_all(); [(you(FT(f)),Y.save(f)) for f in FR]; un(); Y.ready(FR)
WAD=bpy.data.objects.new('wad',None); lk(WAD)
for i in range(9): o=billobj(STIFF); o.parent=WAD; o.matrix_local=Matrix.Translation((0,0,-.10))@Matrix.Rotation(rad((i-4)*3.6),4,'Y')@Matrix.Translation((0,.0011*i-.004,.10))@UP
for f in FR: t=FT(f); keyobj(WAD,f,wadM(t)); keyobj(HB[0],f,noteA(t)@UP); keyobj(HB[1],f,noteB(t)@UP)
# ---------- notes that come straight out of the sign again and sink to the street
FLYN=[(wx(705),-.16,1.06,.00,0),(wx(850),-.30,.97,.9,1),(wx(905),-.05,1.16,2.1,2),(wx(700),-.42,.60,3.3,1),(wx(900),-.35,.42,4.0,0),(wx(700),-.10,1.62,5.0,2),(wx(830),-.10,1.95,.5,0),(wx(720),-.22,2.25,1.7,1),(wx(890),-.20,2.45,2.6,0),(wx(850),-.30,1.42,4.4,2),(wx(600),-.34,.20,1.1,1)]; FO=[billobj(FLY[k]) for *_,k in FLYN]
def flut(i,t): x,y,z,ph,k=FLYN[i]; w=3.1+.35*(i%3); s=math.sin(w*t+ph); z=z-.50*t-.035*math.cos(2*(w*t+ph)); return Matrix.Translation((x+.085*s,y+.03*math.cos(w*t*.7+ph),z))@Matrix.Rotation(ph*1.3+.5*t,4,'Z')@Matrix.Rotation(rad(38)*math.cos(w*t+ph)+rad(18),4,'Y')@Matrix.Rotation(rad(58+22*math.sin(w*.8*t+ph*2)),4,'X')
def flyM(i,t):
    """out of the underside of the sign, edge first, then it flutters"""
    z0=FLYN[i][2]
    if z0<LZ: return flut(i,t)
    te=(z0-LZ+.118)/.50; q=flut(i,te).translation; V_=Matrix.Translation((q.x,.032,LZ-BL/2+.50*(te-t)))@UP
    if t<te-.02: return V_ if t>te-.50 else Matrix.Translation((q.x,.05,LZ+.25))@Matrix.Scale(.001,4)
    return mixM(V_,flut(i,t),ss(t,te-.02,te+.40))
for f in FR:
    for i,o in enumerate(FO): keyobj(o,f,flyM(i,FT(f)))
from bpy_extras.object_utils import world_to_camera_view as w2c
def track():
    R={}; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,Vector(v)))
    for f in FR:
        S.frame_set(f); cam(f); bpy.context.view_layer.update(); a,b=px((X0,-.004,Z1)),px((X1,-.004,Z0_)); R[f]=dict(door=[round(v,2) for v in (*a,*b)],r=round(.016*(b[0]-a[0])/(X1-X0),1))
        if f in (0,20,40,57,70,101): hd=Y.rig.matrix_world@Y.rig.pose.bones['head'].matrix; print('PX',f,R[f],'eyes',[round(v) for v in px(hd@Y.eye_l)],'hairtop',round(px(hd@(Y.eye_l+Vector((0,0,0)))+Vector((0,0,0)))[1]),'wristL',[round(v) for v in px(Y.rig.matrix_world@Y.rig.pose.bones['wrist.L'].head)],'wad',[round(v) for v in px(WAD.matrix_world.translation)],'z eye',round((hd@Y.eye_l).z,3))
    if len(FR)>90: json.dump(R,open(HERE+'/out/ads.json','w')); print('PX TRACK',len(R))
if TRK: track()
else:
    # ---------- two people walking by, real motion, they never look
    PD=os.path.expanduser('~/Movies/film3d-assets/people/')
    def imp(n): a=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=PD+n+'.fbx'); return [x for x in bpy.data.objects if x not in a]
    def walker(ch,an,at,head,speed,ph):
        ob=imp(ch); arm=[x for x in ob if x.type=='ARMATURE'][0]; src=imp(an); sa=[x for x in src if x.type=='ARMATURE'][0]; fr=sa.animation_data.action.frame_range; n=fr[1]-fr[0]; E=bpy.data.objects.new('walk',None); lk(E); E.matrix_world=Matrix.Translation((*at,0))@Matrix.Rotation(rad(head),4,'Z')
        def smp(q): S.frame_set(int(fr[0]+q),subframe=(fr[0]+q)%1); return sa.matrix_world.copy(),{b.name:(b.parent.matrix.inverted()@b.matrix if b.parent else b.matrix.copy()) for b in sa.pose.bones}
        m0,_=smp(0); m1,_=smp(n); adv=m1.translation-m0.translation; hip=lambda:sa.matrix_world@sa.pose.bones[0].head
        S.frame_set(int(fr[0])); h0=hip(); S.frame_set(int(fr[1])); adv=hip()-h0; adv.z=0; arm.animation_data_clear(); arm.parent=E; arm.rotation_mode='QUATERNION'; [setattr(b,'rotation_mode','QUATERNION') for b in arm.pose.bones]
        for f in FR:
            q=ph*n+FT(f)*30*speed; k=int(q//n); mw,B=smp(q%n); arm.matrix_local=Matrix.Translation(adv*k-adv*ph)@mw; [arm.keyframe_insert(x,frame=f) for x in ('location','rotation_quaternion','scale')]
            for b in arm.pose.bones:
                if b.name in B: rl=b.parent.bone.matrix_local.inverted()@b.bone.matrix_local if b.parent else b.bone.matrix_local; bs=rl.inverted()@B[b.name]; b.rotation_quaternion=bs.to_quaternion(); b.location=bs.to_translation() if b.parent is None else (0,0,0); b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f)
        for o in ob:
            if o.type!='MESH': continue
            for m in o.data.materials:
                kind='head' if 'head' in m.name else 'body'; fn=PD+f'{ch}_{kind}_c.jpg'; fn=PD+f'{ch}_opacity_c.png' if 'opacity' in m.name else fn
                if not os.path.exists(fn): continue
                nt=m.node_tree; nt.nodes.clear(); u=nt.nodes.new('ShaderNodeOutputMaterial'); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fn,check_existing=True); p.inputs['Roughness'].default_value=.7; nt.links.new(t.outputs[0],p.inputs['Base Color']); nt.links.new(p.outputs[0],u.inputs[0]); nt.links.new(t.outputs[1],p.inputs['Alpha']) if 'opacity' in m.name else None
        [bpy.data.objects.remove(x) for x in src]; print('PX walk',ch,'step',[round(v,2) for v in adv],n)
    walker('Business_Female_02','anim_f_walk_neutral',(.50,4.7),172,.72,.2); walker('Business_Male_04','anim_m_walk_neutral',(1.15,6.4),-96,.78,.55)
    # ---------- wet cobbles, a real night street behind
    gr=tex_mat('cob','cobblestone_floor_08',.55,.75,.38,.55); nt=gr.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.9; n.inputs['Detail'].default_value=3; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.58; r.color_ramp.elements[0].color=(.03,.03,.03,1); r.color_ramp.elements[1].color=(.30,.30,.30,1); [nt.links.remove(l) for l in list(p.inputs['Roughness'].links)]; L(tc.outputs['Object'],n.inputs[0]); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Roughness']); nm=[x for x in nt.nodes if x.bl_idname=='ShaderNodeNormalMap'][0]; r2=N('ShaderNodeMapRange'); r2.inputs['From Min'].default_value=.42; r2.inputs['From Max'].default_value=.60; r2.inputs['To Min'].default_value=.06; r2.inputs['To Max'].default_value=.60; L(n.outputs[0],r2.inputs[0]); L(r2.outputs[0],nm.inputs[0]); p.inputs['Coat Weight'].default_value=.5; p.inputs['Coat Roughness'].default_value=.06
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,20,0)); bpy.context.object.data.materials.append(gr); rg=random.Random(8)
    for i,(x,y) in enumerate(((.28,1.55),(.80,1.9),(-.02,2.3),(.55,2.7),(1.05,3.1),(-.75,2.0),(.30,3.6))): o=billobj(FLY[i%3]); o.matrix_world=Matrix.Translation((x,y,.012))@Matrix.Rotation(rg.uniform(0,6.28),4,'Z')@Matrix.Scale(.35,4,(0,0,1))
    cycles(RW,RH,SP); hdri('cobblestone_street_night',O.get('hd',.58),O.get('turn',-68)); fx=Vector((-.44,-.05,1.66))
    area((.12,-.62,1.62),fx,.45,O.get('sg',8),(1,.72,.28)); area((-1.5,-2.5,2.3),(-.4,0,1.35),1.2,O.get('key',26),(.86,.91,1)); area((-1.25,1.5,2.5),(-.45,0,1.5),.6,38,(1,.64,.32)); area((.35,-1.15,1.05),(0,.02,1.17),.4,5,(1,.93,.80)); area((.9,-1.0,1.5),(.35,-.2,.8),.6,5,(1,.85,.55))
    def step(f):
        S.frame_set(f); t=FT(f); cam(f); S.render.use_motion_blur=False; w=ss(t,1.7,2.0); z=ss(t,2.42,2.62); Y.expr(t,(.62,1.60,2.70),browInnerUp=.25*w+.15*z,mouthFrown=.22*w+.12*z,eyeWide=.12*w+.10*math.exp(-((t-2.5)/.12)**2)); bpy.context.view_layer.update(); Y.follow()
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
