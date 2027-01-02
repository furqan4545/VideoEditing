import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; import cast, bmesh
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=56.20; FT=lambda f:T0+f/30
S=bpy.context.scene; h_=O.get('h',1)
# ---------- mugs: glazed, a handle on the left, a round white plate with a name on the front (-y)
MR,MH_,PR=.052,.112,.039
def tube(name,P,a,b,seg=20):                                                     # a handle: P in the x-z plane, a across, b thick
    P=spl(P,8); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); V=[]; F=[]
    for p,t in zip(P,T):
        nn=np.array((-t[1],t[0])); V+=[(p[0]+nn[0]*b*math.cos(u),a*math.sin(u),p[1]+nn[1]*b*math.cos(u)) for u in np.linspace(0,2*math.pi,seg,endpoint=False)]
    F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]; m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); return o
def mugmesh(col):
    g=mat('glaze',Base_Color=col,Roughness=.16,Coat_Weight=.6,Coat_Roughness=.05); r=MR; pf=[(0,.003),(r-.014,.003),(r-.012,0),(r-.008,0),(r-.003,.0025),(r,.009),(r,.02),(r,MH_-.012),(r,MH_-.003),(r-.0008,MH_-.0008),(r-.0022,MH_),(r-.0036,MH_-.0008),(r-.0045,MH_-.004),(r-.0045,.014),(r-.010,.008),(0,.008)]
    b=lathe('mug',pf,96); b.data.materials.append(g); h=tube('hd',[(-r+.002,MH_-.020),(-r-.016,MH_-.018),(-r-.033,MH_-.032),(-r-.036,MH_/2),(-r-.027,.030),(-r-.012,.021),(-r+.002,.022)],.0085,.0052); h.data.materials.append(g); return b.data,h.data,b,h
def platemesh(name,mt,uv0=(0,0),uvs=(1,1),sx=1.0):
    rs=[PR*k for k in (0.02,.2,.4,.6,.75,.88,.965,1.0,1.0)]; dp=[.0016]*7+[.0009,-.0015]; n=72; V=[];F=[]
    for r,e in zip(rs,dp): V+=[(r*math.cos(u)*sx,-math.sqrt(MR**2-(r*math.cos(u)*sx)**2)-e,r*math.sin(u)) for u in np.linspace(0,2*math.pi,n,endpoint=False)]
    F=[tuple(range(n))]+[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rs)-1) for j in range(n)]; m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); u=m.uv_layers.new(); [setattr(u.data[i],'uv',(uv0[0]+uvs[0]*(V[l.vertex_index][0]/sx/PR*.5+.5),uv0[1]+uvs[1]*(V[l.vertex_index][2]/PR*.5+.5))) for i,l in enumerate(m.loops)]; b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); [setattr(f,'use_smooth',True) for f in m.polygons]; m.materials.append(mt); return m
def put(d,M,p=None): o=bpy.data.objects.new(d.name,d); lk(o); o.matrix_world=M; o.parent=p; return o
Tm=Matrix.Translation; COL=[(.020,.115,.155),(.42,.060,.035),(.62,.36,.07),(.60,.55,.46),(.055,.13,.075),(.028,.030,.034)]; MM=[mugmesh(c) for c in COL]; PZ=MH_/2
pm=image_mat('plates','cafe_names.png',.28,Coat_Weight=.5); hp=image_mat('plateS','cafe_sarah.png',.50,Coat_Weight=.05); hp.use_fake_user=pm.use_fake_user=True
# ---------- the shop: whitewashed brick, three wooden shelves full of mugs, a wooden counter that ends where she stands
SY=.47; wood=tex_mat('wd','wood_table_001',1.1,.70,1.75,.35,90,.42); wall=tex_mat('bw','red_brick_03',1.35,.66,1.55,1.0,0,.85)
def panel(w,h,M,mt): m=bpy.data.meshes.new('p'); m.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); m.materials.append(mt); return put(m,M)
panel(5,4,Tm((0,SY+.16,1.6))@Matrix.Rotation(math.radians(90),4,'X'),wall); panel(6,6,Tm((0,-1,0)),tex_mat('fl','wood_floor',.6,.8,1.1)); iron=mat('iron',Base_Color=(.02,.02,.02),Metallic=.9,Roughness=.45)
k=0; rg=np.random.default_rng(4)
for r,z in enumerate((1.997,1.737,1.477,1.217)):
    box('sh',(-1.2,SY-.085,z-.030),(1.2,SY+.155,z),wood,.003); [box('br',(x-.008,SY-.06,z-.036),(x+.008,SY+.158,z-.030),iron,.001) for x in (-.66,-.22,.22,.66)]
    l=bpy.data.lights.new('strip','AREA'); l.shape='RECTANGLE'; l.size=1.9; l.size_y=.02; l.energy=7.0; l.color=(1,.80,.55); lo=bpy.data.objects.new('strip',l); lk(lo); lo.location=(0,SY-.065,z+.218); lo.rotation_euler=(math.radians(14),0,0); lo.visible_camera=False
    for q,x in enumerate(np.arange(-.72+.04*(r%2),.75,.160)):
        if r==1 and q==5: continue                                               # her mug is missing here: it is in his hands
        M=Tm((x+rg.uniform(-.006,.006),SY+rg.uniform(-.01,.01),z))@Matrix.Rotation(math.radians(-math.degrees(math.atan2(x,1.75))+rg.uniform(-7,7)),4,'Z'); b,h,_,_=MM[(k*5+r)%6]; put(b,M); put(h,M); j=k%30; put(platemesh('pl',pm,(j%6/6,1-(j//6+1)/5),(1/6,1/5)),M@Tm((0,0,PZ))); k+=1
[bpy.data.objects.remove(o) for m in MM for o in m[2:]]
CT=.906; CX=.035; grn=mat('pan',Base_Color=(.030,.060,.050),Roughness=.5); box('ctop',(-1.6,-.70,CT-.040),(CX,-.24,CT),wood,.005); box('cb',(-1.6,-.66,.0),(CX-.03,-.28,CT-.040),grn,.002)
# ---------- the barista, a new person, with an apron cut out of his own shirt
cast.SPEC['BA']=dict(macro=dict(gender=1.0,age=.48,muscle=.58,weight=.48,proportions=.75,height=.49,race=dict(asian=.93,caucasian=.05,african=.02)),skin='young_asian_male',tone=(1.02,.90,.5),face=SM(.66,.4),clothes={'top':C_('toigo_basic_tucked_t-shirt'),'legs':C_('male_casualsuit04')})
B=Actor('BA',(-.145,-.01),5,hairs=h_); ev=eye_points(B.parts); ez,ey,ex=ev[:,2].mean(),ev[:,1].min(),ev[:,0].mean(); CC=np.array([ex,ey+.1,ez+.02]); m=hair_mat('hba',.99,.1,rough=.28); nh=lambda a:int(a*h_); B.hs+=[haircut(B.body,ez,CC,m,OH,n=nh(95000),rad=.000055,comb=(.55,-.35,.25),lift=.95,top=.044,side=.010,clump=.62,messy=.3),brows(B.body,ez,ey,m,n=1500),sideburn(B.body,ez,CC,m,n=800,L=.004)]
top=B.parts['top']; paint(top,(.055,.055,.060),1.0,.75); sz=W(B.rig,'upperarm01.L').z; zb,zw=sz-.085,sz-.275; canvas=mat('canvas',Base_Color=(.235,.125,.060),Roughness=.82,Sheen_Weight=.3); leather=mat('leather',Base_Color=(.060,.026,.014),Roughness=.5)
nt=canvas.node_tree; w1=nt.nodes.new('ShaderNodeTexNoise'); w1.inputs['Scale'].default_value=900; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0006; nt.links.new(w1.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
def piece(name,planes,mt,off,front=True,it=14):
    o=top.copy(); o.data=top.data.copy(); lk(o); o.name=name; b=bmesh.new(); b.from_mesh(o.data)
    for co,no in planes: bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    b.normal_update()
    if front: bmesh.ops.delete(b,geom=[f for f in b.faces if f.normal.y>.45],context='FACES')
    for _ in range(it): bmesh.ops.smooth_vert(b,verts=b.verts,factor=.5,use_axis_x=False,use_axis_y=True,use_axis_z=False)
    b.to_mesh(o.data); b.free(); o.data.materials.clear(); o.data.materials.append(mt); [setattr(f,'material_index',0) for f in o.data.polygons]; o.modifiers['room'].strength=off; q=o.modifiers.new('so','SOLIDIFY'); q.thickness=.0018; q.offset=1; print('PX piece',name,len(o.data.polygons)); return o
side=lambda s,x0,z0,x1,z1,keep: ((s*x0,0,z0),tuple(Vector((z1-z0,0,-(x1-x0))).normalized()*(1)) if s>0 else tuple(Vector((-(z1-z0),0,-(x1-x0))).normalized())) if keep else ((s*x0,0,z0),tuple(-v for v in side(s,x0,z0,x1,z1,True)[1]))
AP=[piece('bib',[((0,0,zb),(0,0,1)),((0,0,zw-.006),(0,0,-1)),side(1,.128,zw,.098,zb,True),side(-1,.128,zw,.098,zb,True)],canvas,.0070)]+[piece('st',[((0,0,zb-.012),(0,0,-1)),side(s,.094,zb,.066,sz+.06,True),side(s,.072,zb,.044,sz+.06,False)],leather,.0095,False,3) for s in (1,-1)]
def ring(z,o): v=ev_verts(o); v=v[(abs(v[:,2]-z)<.012)&(abs(v[:,0])<.24)]; return float(abs(v[:,0]).max()),float(v[:,1].min()),float(v[:,1].max())
def wrap(name,zs,g,a0,mt,fold=0,n=90):                                           # a cloth round the hips: front only, or all round for the band
    Rz=[ring(max(z,zw-.055) if z>zw-.075 else zw-.13,top if z>zw-.075 else B.parts['legs']) for z in zs]; V=[]; 
    for i,(z,(x,y0,y1)) in enumerate(zip(zs,Rz)):
        x,y0,y1=(max(q[0] for q in Rz[:i+1]),min(q[1] for q in Rz[:i+1]),max(q[2] for q in Rz[:i+1])); yc,ry=(y0+y1)/2,(y1-y0)/2+g
        for p in np.linspace(-a0,a0,n): k_=1+fold*min(1,i/4)*math.sin(p*6.5+1); V.append(((x*.97+g)*math.sin(p)*k_,yc-ry*math.cos(p)*k_,z))
    m=bpy.data.meshes.new(name); m.from_pydata(V,[],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(zs)-1) for j in range(n-1)]); [setattr(f,'use_smooth',True) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.002; q.offset=1; o.matrix_world=B.at; return o
wrap('skirt',[zw+.012,zw,zw-.03,zw-.07,zw-.13,zw-.22,zw-.33,zw-.45],.019,1.45,canvas,.016); wrap('band',[zw+.020,zw+.002,zw-.018],.0245,1.42,leather)
# ---------- Sarah
G=Actor('W',(.262,-.075),-46,hairs=h_); G.hand('L','heart',(5,8,5),kind='palm'); G.hand('L','rest',(20,26,14),kind='palm')
B.hand('R','cup',(9,11,7),thumb=[('f',-22),('f',-8)],kind='palm'); B.hand('L','cup',(9,11,7),thumb=[('f',22),('f',8)],kind='palm')
tv=ev_verts(G.parts['top']); hz=G.ez-.262; q=tv[(abs(tv[:,0]-.01)<.03)&(abs(tv[:,2]-hz)<.02)]; HY=float(q[:,1].min()); print('PX heart',HY,hz,'eyes',B.ez,G.ez,'shoulder',sz)
CZ=B.ez-.276; FP=1646.; CY=-1.325; MG=bpy.data.objects.new('mug',None); lk(MG); HM=Matrix(); [put(d,HM,MG) for d in MM[0][:2]]; put(platemesh('sarah',hp,sx=1.021),Tm((0,0,PZ)),MG); coffee=None
P1=Vector((-.018,-.550,CZ-.030-PZ)); P0=Vector((-.02,-.42,CZ-.075-PZ))
def mugM(t): u=ss(t,56.95,58.25); p=P0.lerp(P1,u)+Vector((0,0,.012))*math.sin(math.pi*u)+Vector((0,0,.0025*math.sin(t*2.0)))*(1-ss(t,58.0,58.9)); return Tm(p)@Matrix.Rotation(math.radians(24*(1-u)),4,'Z')
def mixM(A_,B_,u): return Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1))
def bar(t):
    a=B; a.start(); M=mugM(t); u=ss(t,56.95,58.25); rot(a.rig,'spine02','Y',.8*math.sin(t*1.3)); rot(a.rig,'spine03','X',1+8*u); rot(a.rig,'spine03','Z',.9*math.sin(t*1.1)); R3=M.to_3x3()
    us=Vector((0,CY-.1,CZ+.05)); g=G.head_world()@G.eye_l+Vector((0,-.05,0)); tg=(M@Vector((0,0,.10))).lerp(g,ss(t,56.3,56.7)).lerp(us,ss(t,57.15,57.65)).lerp(g,ss(t,58.95,59.4)*.85); a.look(tg,.72,roll=2+1.8*math.sin(t*1.15))
    a.fingers('R','cup'); a.fingers('L','cup'); a.reach('R',('cup',hframe(M@Vector((-.041,.076,-.006)),R3@Vector((.20,-.97,.06)),R3@Vector((-.93,-.18,.32)))),(-.75,.25,-1)); a.reach('L',('cup',hframe(M@Vector((.041,.076,-.006)),R3@Vector((-.20,-.97,.06)),R3@Vector((.93,-.18,.32)))),(.75,.25,-1))
def sarah(t):
    a=G; a.start(); M=mugM(t); u=ss(t,56.55,57.40); rot(a.rig,'spine02','Y',.9*math.sin(t*1.4+1)); rot(a.rig,'spine03','Z',1.0*math.sin(t*1.2+2)); rot(a.rig,'spine03','X',2+1.5*u)
    bar_=B.head_world()@B.eye_l; mg=M@Vector((0,-.03,.07)); a.look(mg.lerp(bar_,.30*(1-ss(t,56.6,57.1))+.30*ss(t,58.7,59.3))+Vector((0,-.25*ss(t,58.7,59.3),0)),.74,roll=-4*u+2*math.sin(t*1.2))
    R=a.at.to_3x3(); hb=a.at@a.rig.matrix_world@a.rig.pose.bones['spine02'].matrix; c1=a.at@Vector((.012,HY+.003,hz)); m1=hframe(c1,R@Vector((-.90,.02,.42)),R@Vector((.42,.05,.90)))@a.HF['heart'].inverted(); m0=hframe(a.at@Vector((.235,-.07,hz-.43)),R@Vector((.03,-.22,-.97)),R@Vector((-.25,-.94,.2)))@a.HF['rest'].inverted(); m=mixM(m0,m1,u); m.translation+=R@Vector((.05,-.07,0))*math.sin(math.pi*u); a.HF['tmp']=Matrix(); a.fingers('L','rest','heart',u); a.reach('L',('tmp',m),R@Vector((.7,.25,-1)))
un=hide_all()
for f in FR: t=FT(f); bar(t); sarah(t); B.save(f); G.save(f)
un(); B.ready(FR); G.ready(FR)
for f in FR: keyobj(MG,f,mugM(FT(f)))
# ---------- steam
sm=bpy.data.materials.new('steam'); nt=sm.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); xy=N('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'],xy.inputs[0]); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.6,1.5,1); L(tc.outputs['UV'],mp.inputs[0]); n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.5; n1.inputs['Detail'].default_value=2.5; n1.inputs['Distortion'].default_value=1.6; L(mp.outputs[0],n1.inputs[0])
def mth(op,a,b=None,c=None):
    n=N('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: L(v,n.inputs[i])
    return n.outputs[0]
def smo(v,a,b): n=N('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L(v,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
dx=mth('ABSOLUTE',mth('SUBTRACT',xy.outputs[0],.5)); al=mth('MULTIPLY',mth('MULTIPLY',smo(n1.outputs[0],.44,.70),smo(dx,.42,.10)),mth('MULTIPLY',smo(xy.outputs[1],.0,.14),smo(xy.outputs[1],1.0,.25))); al=mth('MULTIPLY',al,.36)
tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=(1,.97,.93,1); em.inputs[1].default_value=.75; mx=N('ShaderNodeMixShader'); L(al,mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); ou=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],ou.inputs[0])
st=bpy.data.meshes.new('steam'); st.from_pydata([(-.065,0,0),(.065,0,0),(.065,0,.20),(-.065,0,.20)],[],[(0,1,2,3)]); uv=st.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; st.materials.append(sm); ST=bpy.data.objects.new('steam',st); lk(ST); ST.visible_shadow=False; ST.visible_glossy=False; ST.visible_diffuse=False
# ---------- light and camera
cycles(RW,RH,SP); S.cycles.transparent_max_bounces=16; hdri('warm_restaurant',.42,120)
Ls=[area((-1.5,-1.9,2.3),(0,-.2,1.45),1.2,27,(1,.93,.83)),area((1.5,-1.7,1.8),(.1,-.1,1.4),1.1,10,(1,.96,.91)),area((.55,.30,2.35),(.15,-.15,1.55),.5,9,(1,.88,.70)),area((-.55,.30,2.35),(-.1,-.05,1.55),.5,7,(1,.88,.70)),area((-.1,-1.75,1.15),(0,-.4,1.35),.7,3.2,(1,.97,.93))]; [setattr(l,'visible_camera',False) for l in Ls]
c=camera((0,CY,CZ),(0,0,CZ),1920/FP,1.0,9,.85)
def cam(t): u=ss(t,56.3,59.3); c.location=(0,CY-.13*(1-u),CZ+.012*(1-u)); c.data.dof.focus_distance=.85+.13*(1-u)
def step(f):
    S.frame_set(f); t=FT(f); cam(t); S.render.use_motion_blur=False; M=MG.matrix_world; ST.location=M.to_translation()+Vector((0,0,MH_-.012)); mp.inputs['Location'].default_value=(.10*math.sin(t*.9),-(t-T0)*.42,(t-T0)*.16)
    j=ss(t,57.3,58.2); k=ss(t,58.9,59.4); B.expr(t,(56.9,58.45,59.75),mouthSmile=.04+.20*j,cheekSquint=.05+.25*j,browInnerUp=.12*j,eyeWide=-.14); g=ss(t,57.0,57.35)*(1-ss(t,57.9,58.5)); G.expr(t,(56.72,58.30,59.55),mouthSmile=-.05+.22*ss(t,57.6,58.4),cheekSquint=.02+.30*ss(t,57.7,58.4),browInnerUp=.35*ss(t,57.0,57.4),browOuterUp=.30*g,jawOpen=.16*g+.05*ss(t,58,58.6),eyeWide=.12*g-.08); bpy.context.view_layer.update(); B.follow(); G.follow()
if O.get('track'):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    R={}; S.render.resolution_x,S.render.resolution_y=1080,1920; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,v))
    for f in FR:
        S.frame_set(f); cam(FT(f)); bpy.context.view_layer.update(); M=MG.matrix_world; P=[px(M@Vector((PR*math.cos(a)*1.021,-math.sqrt(MR**2-(PR*math.cos(a)*1.021)**2)-.0009,PZ+PR*math.sin(a)))) for a in np.linspace(0,2*math.pi,32,endpoint=False)]; x=(max(p[0] for p in P)+min(p[0] for p in P))/2; y=(max(p[1] for p in P)+min(p[1] for p in P))/2; R[f]=dict(door=[round(x,2),round(y,2),round(min(math.hypot(p[0]-x,p[1]-y) for p in P),2)])
    json.dump(R,open(HERE+'/out/cafe.json','w')); [print('PX',f,R[f]) for f in (FR[0],FR[-20],FR[-1])]
else: film(OUT,FR,step,RW,RH,SP)
