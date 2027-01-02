import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; import cast, time
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=51.60; FT=lambda f:T0+f/30
S=bpy.context.scene; S.render.resolution_x,S.render.resolution_y=RW,RH; lin=lambda a,b,u:Vector([x+(y-x)*u for x,y in zip(a,b)]); mixM=lambda A_,B_,u: Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1)); rad=math.radians; HN=O.get('h',1); TRK=O.get('track')
# ---------- two new men
mac=lambda **k:dict(dict(gender=1.0,race=dict(asian=.03,caucasian=.95,african=.02)),**k)
cast.SPEC['TM']=dict(macro=mac(age=.64,muscle=.66,weight=.62,proportions=.6,height=.54),skin='toigo_light_skin_male_ginger',tone=(1.0,.78,.503),face=SM(.60,.45),clothes={'top':C_('male_casualsuit01')})
cast.SPEC['DR']=dict(macro=mac(age=.70,muscle=.5,weight=.55,proportions=.65,height=.57),skin='middleage_caucasian_male',tone=(.95,.84,.503),face=SM(.60,.45),clothes={'top':C_('toigo_male_suit_tie_and_jacket')})
TM=Actor('TM',(-.19,.0),52,hairs=.02 if TRK else HN); DR=Actor('DR',(.47,-.06),-50,hairs=.02 if TRK else HN); ALL=[TM,DR]
def grow(a,m,line,ms,**k):
    CC=np.array([0,a.ey+.1,a.ez+.02]); n=lambda q:int(q*(.02 if TRK else HN)); a.hs+=[haircut(a.body,a.ez,CC,m,line,n=n(110000),top=.010,side=.0165,lift=.3,clump=.5,messy=.12,rad=.00007),brows(a.body,a.ez,a.ey,m,n=1500,L=.0105),sideburn(a.body,a.ez,CC,m,n=1500 if a.k=='TM' else 800,L=.006),moustache(a.body,m,**ms)]; print('PX hair',a.k,[(o.name,len(o.data.curves)) for o in a.hs])
grow(TM,hair_mat('htm',.62,.75,rough=.32),MH,dict(n=7000,L=.0155,gap=.0175,rad=.00007)); mg=hair_mat('hdr',.93,.30,rough=.34,rand=.35); grow(DR,mg,OH,dict(n=7500,L=.0125,gap=.0165,rad=.00007))
def skinned(a,o,wt):
    """tie an object to the body: wt = list of (bone, weight) for every vertex"""
    for i,w in enumerate(wt):
        for b,x in w: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],x,'REPLACE')
    o.parent=a.rig; o.modifiers.new('arm','ARMATURE').object=a.rig
def mesh(name,V,F,mt,smooth=True,solid=0,sub=0):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V],[],F); [setattr(f,'use_smooth',smooth) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt)
    if solid: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=solid; q.offset=0
    if sub: q=o.modifiers.new('u','SUBSURF'); q.levels=q.render_levels=sub
    return o
def last_arm(o):                                                                  # bones first, then thickness
    with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_to_index(modifier='arm',index=0)
def noisy(name,c1,c2,scale,rough,bump=.3,dist=.001,**k):
    m=mat(name,Roughness=rough,**k); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.70; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=dist; L(tc.outputs['Object'],n.inputs[0]); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
# --- rolled sleeves: the shirt ends under the elbow in a thick fold, the forearm under it comes back
def roll_sleeves(a,cut=.16):
    o=a.parts['top']; rb=a.rig.data.bones; m=o.data; b=bmesh.new(); b.from_mesh(m); b.verts.ensure_lookup_table(); bd=a.body; Vb=np.array([v.co[:] for v in bd.data.vertices])
    if bd.data.shape_keys:
        kb=bd.data.shape_keys.key_blocks; B0=np.empty(len(Vb)*3); kb[0].data.foreach_get('co',B0); Vb=B0.reshape(-1,3).copy()
        for k in kb[1:]: q=np.empty(len(Vb)*3); k.data.foreach_get('co',q); Vb+=(q.reshape(-1,3)-B0.reshape(-1,3))*k.value
    for s in ('L','R'):
        E,Wr=np.array(rb['lowerarm01.'+s].head_local),np.array(rb['wrist.'+s].head_local); ln=np.linalg.norm(Wr-E); ax=(Wr-E)/ln
        def tr(P): d=P-E; t=d@ax; return t/ln,np.linalg.norm(d-np.outer(t,ax),axis=1)
        P=np.array([v.co[:] for v in b.verts]); t,r=tr(P); bmesh.ops.delete(b,geom=[v for v,x,y in zip(list(b.verts),t,r) if x>cut and y<.13],context='VERTS'); P=np.array([v.co[:] for v in b.verts]); t,r=tr(P); near_={v for v,x,y in zip(b.verts,t,r) if x>cut-.25 and y<.13}; ed=[e for e in b.edges if e.is_boundary and e.verts[0] in near_ and e.verts[1] in near_]; A_=Vector(ax)
        for v in {v for e in ed for v in e.verts}: v.co+=A_*((cut-.01-(Vector(v.co)-Vector(E)).dot(A_)/ln)*ln*.9)
        for out,al in ((.007,.004),(.004,-.006),(.001,-.030),(-.006,-.006)):       # a cuff folded back over the sleeve
            r_=bmesh.ops.extrude_edge_only(b,edges=ed); nv=[g for g in r_['geom'] if isinstance(g,bmesh.types.BMVert)]; ed=[g for g in r_['geom'] if isinstance(g,bmesh.types.BMEdge) and g.is_boundary]
            for v in nv: d=v.co-Vector(E); rd=(d-A_*d.dot(A_)).normalized(); v.co+=rd*out+A_*al
        t,r=tr(Vb); gi=[g for g in bd.vertex_groups if g.name.startswith('Delete.')]; idx=[int(i) for i in np.nonzero((t>cut-.24)&(t<1.05)&(r<.12))[0]]; [g.remove(idx) for g in gi]; print('PX sleeve',s,len(ed),len(idx),[g.name for g in gi])
    bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); [setattr(f,'use_smooth',True) for f in m.polygons]
roll_sleeves(TM)
def ev(o): dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); V=[e.matrix_world@v.co for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return V,F
def apron(a):
    V,F=ev(a.parts['top']); T_=BVHTree.FromPolygons(V,F); a.front=lambda x,z:T_.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0].y; zt=1.335; ny,nz=33,40; X=np.linspace(-1,1,ny); Z=np.linspace(zt,.62,nz); hw=np.interp(Z,[.62,1.0,1.10,1.20,zt],[.235,.225,.205,.135,.110]); Y=np.full((nz,ny),np.nan)
    for i,z in enumerate(Z):
        for j,x in enumerate(X):
            h=T_.ray_cast(Vector((x*hw[i],-1,z)),Vector((0,1,0))); Y[i,j]=h[0].y if h[0] else np.nan
    for i in range(nz): g=~np.isnan(Y[i]); Y[i]=np.interp(X,X[g],Y[i][g])
    Y-=.009
    for _ in range(26):                                                           # leather bridges the small folds of the shirt
        Q=Y.copy(); Q[1:-1]=(Y[:-2]+Y[2:]+2*Y[1:-1])/4; Q[:,1:-1]=(Q[:,:-2]+Q[:,2:]+2*Q[:,1:-1])/4; Y=np.minimum(Y,Q)
    k=int(np.argmin(np.abs(Z-1.03)))
    for i in range(k,nz): Y[i]=np.minimum(Y[i],Y[k]*.6+Y[i]*.4)-.010*np.sin(X*9+1)*np.clip((Z[k]-Z[i])/.3,0,1)
    L_=noisy('leather',(.075,.034,.017),(.20,.105,.055),14,.46,.25,.0012,Coat_Weight=.12); o=mesh('apron',[(X[j]*hw[i],Y[i,j],Z[i]) for i in range(nz) for j in range(ny)],[(i*ny+j,i*ny+j+1,(i+1)*ny+j+1,(i+1)*ny+j) for i in range(nz-1) for j in range(ny-1)],L_,solid=.0032,sub=1)
    wz=lambda z:[(b_,max(0,1-abs(z-c)/w)) for b_,c,w in (('spine05',.98,.14),('spine04',1.10,.13),('spine03',1.20,.13),('spine02',1.33,.14))]
    def W_(z): w=[(b_,x) for b_,x in wz(min(max(z,.98),1.33)) if x>0]; s_=sum(x for _,x in w); return [(b_,x/s_) for b_,x in w]
    skinned(a,o,[W_(Z[i]) for i in range(nz) for j in range(ny)]); last_arm(o)
    def band(name,P,N_,w,up):                                                     # flat straps
        V_=[p+u*w*s_+n*.004 for p,n,u in zip(P,N_,up) for s_ in (-1,1)]; q=mesh(name,V_,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(P)-1)],L_,solid=.003); skinned(a,q,[W_(v.z) for v in V_]); last_arm(q)
    P=[];N_=[]
    for t in np.linspace(0,2*math.pi,73):
        d=Vector((math.cos(t),math.sin(t),0)); h=T_.ray_cast(Vector((0,-.01,1.075))+d,-d); 
        if h[0]: P.append(h[0]); N_.append(d)
    band('belt',P,N_,.011,[Vector((0,0,1))]*len(P))
    for sx in (-1,1):
        P=[];N_=[]
        for u in np.linspace(0,1,22):
            x,z=sx*(.100-.022*u),zt-.012+.20*u; h=T_.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
            if h[0] and h[0].y<.02: P.append(h[0]); N_.append(Vector((0,-1,.35*u)).normalized())
        band('strap',P,N_,.0115,[Vector((1,0,0))]*len(P))
apron(TM)
# --- hats, made to measure from each head
def head_ring(a,dz):
    V,_,_=skin_arrays(a.body); q=V[(np.abs(V[:,2]-a.ez-dz)<.008)&(np.abs(V[:,0])<.12)&(V[:,1]<.2)]; top=V[:,2].max(); return (q[:,0].max()-q[:,0].min())/2,(q[:,1].max()-q[:,1].min())/2,(q[:,1].max()+q[:,1].min())/2,top
def hatshell(name,a,dz,RF,HF,mt,fwd=0,drop=0,tilt=0,seg=72,wob=0):
    rx,ry,cy,top=head_ring(a,dz); z0=a.ez+dz; V=[]; rg=np.random.default_rng(2); ph=rg.random(6)*6.28
    for k,(r,h) in enumerate(zip(RF,HF)):
        for j in range(seg):
            t=j/seg*2*math.pi; c,s_=math.sin(t),-math.cos(t); w=1+wob*min(k,3)/3*(math.sin(3*t+ph[0])+.7*math.sin(7*t+ph[1]+k*.4)+.5*math.sin(11*t+ph[2])); fr=max(0,-s_); k_=min(1,r); V.append(Vector((rx*r*w*c,ry*r*w*s_-fwd*h/HF[-1],h*(1-drop*fr*k_)*(1+(w-1)*k_)+tilt*(-s_)*ry*k_))+Vector((0,cy,z0)))
    n=len(RF); F=[(k*seg+j,k*seg+(j+1)%seg,(k+1)*seg+(j+1)%seg,(k+1)*seg+j) for k in range(n-1) for j in range(seg)]; o=mesh(name,V,F,mt,solid=.003,sub=1); skinned(a,o,[[('head',1.0)]]*len(V)); last_arm(o); return rx,ry,cy,z0,top
tweed=noisy('tweed',(.045,.036,.028),(.16,.125,.09),220,.95,.5,.0012,Sheen_Weight=.5); felt=noisy('felt',(.012,.011,.012),(.030,.028,.028),160,.72,.25,.0006,Sheen_Weight=.6); satin=mat('satin',Base_Color=(.008,.008,.009),Roughness=.32,Sheen_Weight=.3)
_,_,_,top=head_ring(TM,.054); H_=top+.013-TM.ez-.054; rx,ry,cy,z0,_=hatshell('cap',TM,.054,[1.07,1.11,1.21,1.30,1.30,1.17,.88,.48,.01],[-.004,H_*.10,H_*.27,H_*.48,H_*.66,H_*.84,H_*.95,H_*.99,H_],tweed,fwd=.024,drop=.34,tilt=-.05,wob=.008)
V=[];n=31
for i in range(6):
    for j in range(n): t=(j/(n-1)-.5)*2*1.05; e=i/5*.052*math.cos(t*.93)**.6; V.append(Vector(((rx*1.06+e*.55)*math.sin(t),cy-(ry*1.06+e)*math.cos(t),z0+.004-.05*ry*math.cos(t)-e*.36-.010*math.sin(t)**2*i/5)))
v=mesh('visor',V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(5) for j in range(n-1)],tweed,solid=.0045,sub=1); skinned(TM,v,[[('head',1.0)]]*len(V)); last_arm(v)
_,_,_,top=head_ring(DR,.050); H_=top+.030-DR.ez-.050; br=[(1.52,.016),(1.50,.0195),(1.44,.011),(1.33,.002),(1.18,-.001),(1.07,.001)]; dm=[(1.065,.010),(1.07,H_*.28),(1.06,H_*.52),(1.00,H_*.72),(.85,H_*.88),(.60,H_*.965),(.30,H_*.995),(.02,H_)]
hatshell('bowler',DR,.050,[a for a,_ in br+dm],[b for _,b in br+dm],felt,tilt=.04); hatshell('ribbon',DR,.050,[1.088,1.092,1.090],[.004,.016,.029],satin,tilt=.04)
# --- clothes: linen shirt with dark trousers, charcoal suit
o=TM.parts['top']; m=o.data; m1=m.materials[0]; m2=m1.copy(); m.materials.append(m2); [setattr(p,'material_index',1) for p in m.polygons if p.center.z<1.0]; paint(o,(.86,.78,.64),2.6,.55)
for x in m2.node_tree.nodes:
    if x.bl_idname=='ShaderNodeMixRGB' and x.blend_type=='MULTIPLY': x.inputs[2].default_value=(.13,.11,.10,1)
tint(DR.parts['top'],.5,.35,.72)
# ---------- hands
def grips(a,s,sg):
    a.hand(s,'book',(-8,2,2),thumb=[('f',sg*10),('n',-sg*12),('n',0)],kind='palm'); a.hand(s,'open',(-4,4,4),thumb=[('f',sg*4),('n',-sg*12),('n',0)],kind='palm'); a.hand(s,'rest',(16,22,14),thumb=[('f',sg*12),('n',-sg*22),('n',0)],kind='palm')
for a in ALL: grips(a,'L',1); grips(a,'R',-1)
BW,BH,BT_=.138,.210,.021; BE=rad(25)
def grip(B,sx):                                                                   # palm behind a lower corner, fingers up across the back, thumb on the front edge
    R=B.to_3x3(); return hframe(B@Vector((sx*(BW/2-.026),BT_/2+.0155,-.085)),R@Vector((-sx*math.cos(BE),0,math.sin(BE))),R@Vector((sx*math.sin(BE),0,math.cos(BE))))
def book():
    r=bpy.data.objects.new('book',None); lk(r); pg=mat('pages',Base_Color=(.74,.66,.50),Roughness=.9); nt=pg.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); w=nt.nodes.new('ShaderNodeTexWave'); w.bands_direction='Y'; w.inputs['Scale'].default_value=420; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.0004; nt.links.new(tc.outputs['Object'],w.inputs[0]); nt.links.new(w.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    red=noisy('redcloth',(.115,.004,.006),(.160,.007,.010),60,.82,.3,.0004,Sheen_Weight=.3); w,h,t=BW/2,BH/2,BT_/2; P=[box('pg',(-w+.004,-t+.0024,-h+.0035),(w-.0035,t-.0024,h-.0035),pg,.0006),box('bk',(-w,t-.0024,-h),(w,t,h),red,.0009),box('ft',(-w,-t,-h),(w,-t+.0024,h),red,.0009),box('sp',(-w-.0012,-t+.0006,-h),(-w+.0020,t-.0006,h),red,.0012)]
    c=image_mat('cover','car_cover.png',.80); nt=c.node_tree; p=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(HERE+'/tex/car_gold.png'); g.image.colorspace_settings.name='Non-Color'; nt.links.new(g.outputs[0],p.inputs['Metallic']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.80; mr.inputs['To Max'].default_value=.30; nt.links.new(g.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],p.inputs['Roughness']); b=nt.nodes.new('ShaderNodeBump'); b.invert=True; b.inputs['Strength'].default_value=.5; b.inputs['Distance'].default_value=.0004; nt.links.new(g.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
    e=.0006; f=mesh('cover',[(-w+e,-t-.00025,-h+e),(w-e,-t-.00025,-h+e),(w-e,-t-.00025,h-e),(-w+e,-t-.00025,h-e)],[(0,1,2,3)],c,False); uv=f.data.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; P.append(f); [setattr(x,'parent',r) for x in P]; return r
BK=book()
# the book: under his right arm, drawn out with the left hand, held out, taken, held up
def bookM(t):
    a=TM; tk=a.at@Vector((-.150,-.155,1.225)); O_=Vector((.085,-.270,1.245)); F_=Vector((.200,-.270,1.306)); u=ss(t,53.50,54.58); v=ss(t,54.80,55.50); th0=118+a.turn; yaw=th0+(338-th0)*u+22*v+1.4*v; p=tk.lerp(O_,u)+Vector((.02,-.075,-.01))*math.sin(math.pi*u); p=p.lerp(F_,v)+Vector((0,-.012,.012))*math.sin(math.pi*v); lean=-9*math.sin(math.pi*min(u,1))*(1-v)-7*u*(1-v); idle=(1-ss(t,55.3,55.6))*.003*math.sin(t*2.1)
    return Matrix.Translation(p+Vector((0,0,idle)))@Matrix.Rotation(rad(yaw),4,'Z')@Matrix.Rotation(rad(lean),4,'X')
TR=54.90                                                                          # he lets go here
def side(a,s,p,fw=(0,-.25,-1)): R=a.at.to_3x3(); return hframe(a.at@Vector(p),R@Vector(fw),R@Vector((0,-1,0)))
def wr(a,n,M): return M@a.HF[n].inverted()
def put(a,s,m,pole): a.HF['tmp']=Matrix(); a.reach(s,('tmp',m),a.at.to_3x3()@Vector(pole))
def nod(t,c,w=.17): return math.exp(-((t-c)/w)**2)
def tire(t):
    a=TM; a.start(); of=ss(t,53.8,54.6)*(1-ss(t,54.95,55.7)); rot(a.rig,'spine02','Y',.9*math.sin(t*1.3)); rot(a.rig,'spine03','Z',1.1*math.sin(t*1.1)); ax=a.at.to_3x3().inverted()@Vector((0,0,1)); rot(a.rig,'spine03','X',3+2.5*nod(t,52.25)+7*of); B=bookM(t)
    e=DR.head_world()@DR.eye_l+Vector((-.04,-.20,0)); bk=B.to_translation(); g=ss(t,53.35,53.7)*(1-ss(t,54.15,54.5)); h=ss(t,55.55,55.95); a.look(e.lerp(bk+Vector((.10,0,.10)),.8*g).lerp(bk+Vector((.02,0,.13)),.55*h),.62,roll=-2+1.6*math.sin(t*1.2)); rot(a.rig,'head','X',9*nod(t,52.25)+5*nod(t,52.66,.14)+5*nod(t,55.15))
    if t<TR: a.fingers('L','book'); m=wr(a,'book',grip(B,-1))
    else:
        q=ss(t,TR,TR+.16); a.fingers('L','book','open',q); q2=ss(t,TR+.03,TR+.66); a.fingers('L','open','rest',q2) if q>=1 else None; m=mixM(wr(a,'book',grip(bookM(TR),-1)),wr(a,'rest',side(a,'L',(.27,-.13,.93))),q2); m.translation+=a.at.to_3x3()@Vector((.05,-.02,-.01))*math.sin(math.pi*q2)
    put(a,'L',m,(.9,-.15,-1)); a.fingers('R','open'); R=a.at.to_3x3(); cl=ss(t,53.6,54.3); put(a,'R',wr(a,'open',hframe(a.at@Vector((-.065-.02*cl,a.front(-.065,.985)-.020,.985+.003*math.sin(t*1.6))),R@Vector((1,.05,-.30)),R@Vector((.30,0,1)))),(-1,.25,-.15))
def driver(t):
    a=DR; a.start(); rot(a.rig,'spine02','Y',.8*math.sin(t*1.2+2)); rot(a.rig,'spine03','Z',1.0*math.sin(t*1.05+1)); rg=ss(t,54.1,54.7); rot(a.rig,'spine03','X',3*nod(t,52.05)+8*rg*(1-.6*ss(t,54.9,55.5))); B=bookM(t); bk=B.to_translation()
    e=TM.head_world()@TM.eye_l+Vector((.04,-.20,0)); g=ss(t,53.65,54.0)*(1-ss(t,54.72,55.0)); h=ss(t,55.22,55.60); a.look(e.lerp(bk+Vector((0,0,.06)),.85*g).lerp(bk+Vector((0,-.05,.07)),h),.62,roll=2+1.5*math.sin(t*1.15+1)); rot(a.rig,'head','X',9*nod(t,52.05)+5*nod(t,52.46,.14)+6*nod(t,55.02,.15))
    v=ss(t,54.02,54.72); q=ss(t,54.45,54.78); a.fingers('R','rest','open',ss(t,54.05,54.4)) if t<54.45 else a.fingers('R','open','book',q); m=mixM(wr(a,'rest',side(a,'R',(-.27,-.09,.92))),wr(a,'book',grip(B,1)),v); m.translation+=Vector((.075,-.02,-.01))*math.sin(math.pi*v); put(a,'R',m,(-.9,-.1,-1))
    a.fingers('L','rest'); put(a,'L',wr(a,'rest',side(a,'L',(.275,-.07+.004*math.sin(t*1.3),.91))),(.5,.9,-.2))
un=hide_all()
for f in FR: t=FT(f); driver(t); tire(t); TM.save(f); DR.save(f)
un(); [a.ready(FR) for a in ALL]
for f in FR: keyobj(BK,f,bookM(FT(f)))
# ---------- camera: a slow push from the lamp to the book
CZ=1.45; D_=3.6
c=camera((0,-D_,CZ),(0,0,1.38),2.3,D_,1.8,3.6)
def cam(f):
    t=FT(f); u=ss(t,51.7,56.5); x=-.10+.24*u; c.data.lens=36*D_/(2.3-.5*u)/O.get('wide',1); c.location=(x,-D_,CZ); c.rotation_euler=(Vector((x,0,1.38))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=4.06+(3.58-4.06)*ss(t,51.9,52.9)+(3.42-3.58)*ss(t,54.6,55.6)
# ---------- the headlight: big, brass, looks straight at us
LP=Vector((-.580,.50,1.085)); LR=.116
def lamp():
    r=bpy.data.objects.new('lamp',None); lk(r); br=mat('lbrass',Base_Color=(.80,.52,.19),Metallic=1.0,Roughness=.17,Coat_Weight=.2); blk=mat('liron',Base_Color=(.012,.012,.013),Roughness=.35,Coat_Weight=.5); P=[lathe('lh',spl([(.0,-.175),(.030,-.173),(.046,-.160),(.050,-.135),(.072,-.100),(.108,-.055),(.128,-.015),(.133,.0)],6).tolist()+[(.144,.001),(.1465,.006),(.1465,.016),(.143,.021),(.134,.0225),(.127,.019),(.122,.012),(LR,.008)],128)]
    P[0].data.materials.append(br); g=bpy.data.materials.new('lglass'); nt=g.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.006,.005,.005,1); p.inputs['Roughness'].default_value=.06; p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.01; tc=N('ShaderNodeTexCoord'); le=N('ShaderNodeVectorMath'); le.operation='LENGTH'; sp=N('ShaderNodeVectorMath'); sp.operation='MULTIPLY'; sp.inputs[1].default_value=(1/LR,1/LR,0); cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1,.80,.48,1); e[1].position=1; e[1].color=(.10,.022,.004,1)
    for po,co in ((.16,(1,.66,.28,1)),(.34,(.62,.27,.06,1)),(.62,(.34,.115,.020,1)),(.70,(.46,.17,.032,1)),(.88,(.20,.058,.010,1))): q=e.new(po); q.color=co
    L(tc.outputs['Object'],sp.inputs[0]); L(sp.outputs[0],le.inputs[0]); L(le.outputs['Value'],cr.inputs[0]); L(cr.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=0; gl=lathe('lg',spl([(0,.030),(.035,.0285),(.070,.023),(.098,.015),(LR+.0015,.007)],6).tolist(),96); gl.data.materials.append(g); P.append(gl)
    ch=lathe('chim',[(.034,-.012),(.034,.032),(.030,.036),(.030,.044),(.045,.048),(.047,.054),(.030,.066),(.012,.073),(.006,.080),(0,.081)],64); ch.data.materials.append(br); ch.matrix_world=Matrix.Translation((0,.118,-.055))@Matrix.Rotation(rad(-90),4,'X'); P.append(ch)
    for sx in (-1,1): k=lathe('knob',[(0,0),(.010,0),(.010,.016),(.017,.018),(.017,.026),(.010,.030),(0,.031)],32); k.data.materials.append(br); k.matrix_world=Matrix.Translation((sx*.128,0,-.030))@Matrix.Rotation(rad(90*sx),4,'Y'); P.append(k)
    def tube(pts,rr,mt): cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(s.points[i],'co',(*q,1)) for i,q in enumerate(pts)]; cu.bevel_depth=rr; cu.bevel_resolution=6; s.use_smooth=True; o=bpy.data.objects.new('tube',cu); lk(o); cu.materials.append(mt); return o
    P.append(tube([(.158*math.cos(a),.158*math.sin(a),-.030) for a in np.linspace(0,-math.pi,40)],.0075,blk)); P.append(tube([(0,-.158,-.030),(0,-.30,-.030),(0,-.60,-.035)],.011,blk)); [setattr(x,'parent',r) for x in P]; f=(Vector((-.10,-D_,CZ))-LP).normalized(); xa=Vector((0,0,1)).cross(f).normalized(); r.matrix_world=frame(LP,xa,f.cross(xa),f); l=bpy.data.lights.new('ll','POINT'); l.color=(1,.60,.26); l.shadow_soft_size=.06; l.energy=0; lo=bpy.data.objects.new('ll',l); lk(lo); lo.location=LP+f*.16; return r,p.inputs['Emission Strength'],l
LAMP,GLOW,LL=lamp()
if not TRK:
    # ---------- the old open car behind it
    t0=time.time(); ob=load_glb('fordt'); bpy.context.view_layer.update(); M=[x for x in ob if x.type=='MESH']; keep=[]; sc,sy=.40,.33
    for x in M:
        bb=np.array([(x.matrix_world@Vector(q))[:] for q in x.bound_box]); lo,hi=bb.min(0),bb.max(0)
        if hi[2]>5.62 or (lo[0]>1.05 and hi[0]<1.62 and lo[2]>4.70) or x.name.startswith(('pCylinder479','pCylinder483','pCylinder486','pCylinder485','pCylinder477','pCylinder473')): bpy.data.objects.remove(x); continue
        keep.append(x)
    print('PX CAR',len(keep),'of',len(M)); K=dict(gold=((.58,.36,.13),1.0,.27),silver=((.55,.54,.52),1.0,.30),black=((.014,.014,.015),0,.30),leather=((.060,.018,.012),0,.42),wood=((.20,.095,.04),0,.40),red=((.115,.012,.012),0,.16),glass=((.02,.02,.02),0,.05),lights=((.5,.32,.1),.5,.2),lambert=((.05,.05,.05),.5,.4))
    for m in {m for x in keep for m in x.data.materials}:
        for k,(col,me,ro) in K.items():
            if k in m.name: p=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(p.inputs['Base Color'].links)]; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Metallic'].default_value=me; p.inputs['Roughness'].default_value=ro; p.inputs['Coat Weight'].default_value=.6 if k in ('black','red') else 0; p.inputs['Alpha'].default_value=1
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in keep]; bpy.context.view_layer.objects.active=keep[0]; bpy.ops.object.join(); ca=bpy.context.view_layer.objects.active; ca.data.transform(ca.matrix_world); ca.parent=None; ca.matrix_world=Matrix(); hd=rad(O.get('head',-118)); R=Matrix.Rotation(hd,4,'Z'); base=R@Matrix.Diagonal((sc,sy,sc,1))@Vector((3.72,1.08,0)); ca.matrix_world=Matrix.Translation((LP.x-base.x,LP.y+.10-base.y,-1.114*sc))@R@Matrix.Diagonal((sc,sy,sc,1)); [bpy.data.objects.remove(x) for x in [x for x in bpy.data.objects if x.type=='EMPTY' and x.name.startswith(('pC','group','Sketch','RootN','GLTF','Gltf'))]]; print('PX joined %.1fs'%(time.time()-t0),len(ca.data.vertices))
    # ---------- the workshop
    dirt=tex_mat('dirt','dirt_floor',.45,.85,1.15,.8); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,15,0)); bpy.context.object.data.materials.append(dirt)
    brick=tex_mat('brick','red_brick_03',.42,.80,1.25,.9); wall=mesh('fac',[(-1.05,5.6,0),(7,5.6,0),(7,5.6,6.5),(-1.05,5.6,6.5),(-1.05,12,0),(-1.05,12,6.5)],[(0,1,2,3),(4,0,3,5)],brick,False); uv=wall.data.uv_layers.new(); 
    for l,lp in enumerate(wall.data.loops): v=wall.data.vertices[lp.vertex_index].co; uv.data[l].uv=(v.x+v.y,v.z)
    def uvmat(m,sc_):
        nt=m.node_tree; mp=[n for n in nt.nodes if n.bl_idname=='ShaderNodeMapping'][0]; tc=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexCoord'][0]; nt.links.new(tc.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(sc_,)*3
    uvmat(brick,.95); wood=tex_mat('wshop','brown_planks_08',.8,.75,.80,.9); uvmat(wood,.8); woodd=tex_mat('wshopd','brown_planks_08',.8,.55,.42,.9); uvmat(woodd,.8); dark=mat('dark_in',Base_Color=(.012,.009,.007),Roughness=.9)
    def plank(lo,hi,mt,vert=True):
        o=box('pl',lo,hi,mt,.006); uv=o.data.uv_layers.new(); 
        for l,lp in enumerate(o.data.loops): v=o.data.vertices[lp.vertex_index].co; uv.data[l].uv=(v.z+lo[0]*3.1,v.x+v.y) if vert else (v.x+v.y,v.z+lo[2]*1.7)
        return o
    Y=5.6; plank((-.95,Y-.10,0),(3.6,Y-.02,3.45),woodd); plank((-1.02,Y-.16,2.78),(3.7,Y-.04,3.56),wood,False); plank((-1.08,Y-.26,3.56),(3.76,Y+.02,3.66),woodd,False); [plank((x,Y-.17,0),(x+.13,Y-.04,2.80),wood) for x in (-1.0,-.02,1.52,2.9)]
    box('dr',(.13,Y-.13,0),(1.50,Y-.105,2.45),dark,0); plank((.11,Y-.16,2.42),(1.54,Y-.05,2.60),wood,False); d=plank((.13,Y-.95,0),(.18,Y-.13,2.42),wood); box('wn',(-.86,Y-.13,1.0),(-.05,Y-.105,2.42),mat('pane',Base_Color=(.02,.025,.025),Roughness=.05,Coat_Weight=1.0),0); [plank(a_,b_,wood) for a_,b_ in (((-.90,Y-.16,.94),(-.02,Y-.09,1.02)),((-.48,Y-.15,1.0),(-.44,Y-.10,2.42)),((-.88,Y-.15,1.70),(-.04,Y-.10,1.74)))]; box('wn2',(1.68,Y-.13,1.0),(2.86,Y-.105,2.42),bpy.data.materials['pane'],0); [plank(a_,b_,wood) for a_,b_ in (((1.64,Y-.16,.94),(2.9,Y-.09,1.02)),((2.24,Y-.15,1.0),(2.28,Y-.10,2.42)),((1.66,Y-.15,1.70),(2.88,Y-.10,1.74)))]
    sg=mesh('sign',[(-.62,Y-.215,2.84),(1.34,Y-.215,2.84),(1.34,Y-.235,3.43),(-.62,Y-.235,3.43)],[(0,1,2,3)],image_mat('sign','car_sign.png',.75),False); uv=sg.data.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; plank((-.64,Y-.21,2.82),(1.36,Y-.17,3.45),woodd,False)
    # two stacks of worn tires, a few on the wall
    ti=load_glb('oldtires'); bpy.context.view_layer.update(); tm=[x for x in ti if x.type=='MESH']; V=lambda x:np.array([(x.matrix_world@v.co)[:] for v in x.data.vertices]); src=[x for x in tm if '003' in x.name][0]; W_=V(src); cn=(W_.min(0)+W_.max(0))/2; me=src.data.copy(); me.transform(src.matrix_world); me.transform(Matrix.Translation(-Vector(cn))); me.transform(Matrix.Scale(.0082,4)); hgt=np.ptp(W_[:,2])*.0082; [bpy.data.objects.remove(x) for x in ti]; rub=noisy('rubber',(.030,.027,.024),(.095,.082,.066),9,.85,.4,.002); me.materials.clear(); me.materials.append(rub); rg=random.Random(5)
    def tire_(M_): o=bpy.data.objects.new('tire',me); lk(o); o.matrix_world=M_
    for x,y,n,z in ((.42,5.05,9,.0),(-.72,5.0,8,.0),(1.62,4.9,9,.0)):
        for i in range(n): tire_(Matrix.Translation((x+rg.uniform(-.03,.03),y+rg.uniform(-.03,.03),z+hgt*(i+.5)*.97))@Matrix.Rotation(rg.uniform(0,6),4,'Z'))
    # ---------- late golden light
    cycles(RW,RH,SP); hdri('evening_field',O.get('hd',.50),O.get('turn',60)); s=bpy.data.lights.new('sun','SUN'); s.energy=O.get('sun',2.7); s.color=(1,.66,.36); s.angle=rad(2.2); so=bpy.data.objects.new('sun',s); lk(so); so.rotation_euler=Vector((.62,.72,-.40)).to_track_quat('-Z','Y').to_euler()
    area((1.9,-2.3,2.1),(-.1,0,1.5),1.6,15,(1,.84,.66)); area((.2,2.3,3.0),(.1,0,1.6),1.2,26,(1,.70,.42)); area((-1.3,-1.6,1.2),(LP.x,LP.y,LP.z),.8,2.5,(1,.88,.74))
def step(f):
    S.frame_set(f); t=FT(f); cam(f); S.render.use_motion_blur=False; on=ss(t,52.45,53.0)*(1+.03*math.sin(t*17)*math.sin(t*7.3)); GLOW.default_value=2.3*on; LL.energy=3*on; joy=ss(t,54.75,55.15); hi=nod(t,52.25,.5)
    TM.expr(t,(51.95,53.45,54.35,55.9),mouthSmile=.10*hi+.24*joy,cheekSquint=.10*hi+.25*joy,browInnerUp=.15*hi); DR.expr(t,(52.3,53.75,54.95,56.25),mouthSmile=.10*hi+.26*joy,cheekSquint=.10*hi+.25*joy,browInnerUp=.25*ss(t,54.0,54.4)*(1-.5*ss(t,55.6,56.0)))
    bpy.context.view_layer.update(); [a.follow() for a in ALL]
from bpy_extras.object_utils import world_to_camera_view as w2c
if TRK:
    un=hide_all(); R={}; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,v))
    for f in FR:
        S.frame_set(f); cam(f); bpy.context.view_layer.update(); L=LAMP.matrix_world; o=px(L@Vector((0,0,.007))); e=px(L@Vector((LR,0,.007))); B=BK.matrix_world; q=[px(B@Vector((sx*BW/2,-BT_/2,sz*BH/2))) for sx in (-1,1) for sz in (-1,1)]; R[f]=dict(lamp=[round(o[0],2),round(o[1],2),round(e[0]-o[0],2)],book=[round(min(a for a,_ in q),2),round(min(b for _,b in q),2),round(max(a for a,_ in q),2),round(max(b for _,b in q),2)])
        if f in (0,40,70,92,100,112,FR[-1]): hp=lambda a:[round(v) for v in px(a.rig.matrix_world@a.rig.pose.bones['head'].matrix@a.eye_l)]; el=px(TM.rig.matrix_world@TM.rig.pose.bones['lowerarm01.R'].head); print('PX',f,R[f],'eyes',hp(TM),hp(DR),'elbowR',[round(v) for v in el])
    if len(FR)>100: json.dump(R,open(HERE+'/out/car.json','w')); print('PX TRACK',len(R))
else:
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
