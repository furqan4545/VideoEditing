"""one old car wheel from 1900 on a country road: rolls, the tread wears away, the tire goes flat. The camera travels with it"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=58.30; FT=lambda f:T0+f/30
S=bpy.context.scene; rng=random.Random(4); NR=np.random.default_rng(4)
# ---------- time: one clock for the wheel, the road and the dust
SPIN=195.; ROAD=2.3                                                               # degrees and metres per second (13 degrees a picture, a spoke gap is 36)
_t=np.arange(57.0,62.6,.002); _v=np.array([1-ss(x,60.72,61.34) for x in _t]); _d=np.cumsum(_v)*.002
vel=lambda t:float(np.interp(t,_t,_v)); run=lambda t:float(np.interp(t,_t,_d)); wear=lambda t:ss(t,59.45,60.85); flat=lambda t:ss(t,60.80,61.36)
# ---------- materials
def nodes(m): nt=m.node_tree; return nt,nt.nodes.new,nt.links.new,nt.nodes['Principled BSDF']
def setv(N,name,v): n=N('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return n.outputs[0]
def mth(N,L,op,a,b=None,clamp=False):
    n=N('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L(x,n.inputs[i])
    return n.outputs[0]
def mixc(N,L,f,a,b):
    n=N('ShaderNodeMix'); n.data_type='RGBA'; L(f,n.inputs[0]) if not isinstance(f,(int,float)) else setattr(n.inputs[0],'default_value',f)
    for i,x in ((6,a),(7,b)):
        if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
        else: L(x,n.inputs[i])
    return n.outputs[2]
def mapr(N,L,x,a,b,c=0.,d=1.):
    n=N('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L(x,n.inputs[0]); [setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; return n.outputs[0]
def woodm():
    m=bpy.data.materials.new('spoke'); nt,N,L,p=nodes(m); a=N('ShaderNodeAttribute'); a.attribute_name='g'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(7,95,95); n=N('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=8; n.inputs['Scale'].default_value=1.; q=N('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position=.32; e[0].color=(.115,.046,.016,1); e[1].position=.70; e[1].color=(.46,.235,.092,1); L(a.outputs['Vector'],mp.inputs[0]); L(mp.outputs[0],n.inputs[0]); L(n.outputs[0],q.inputs[0]); L(q.outputs[0],p.inputs['Base Color']); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.18; b.inputs['Distance'].default_value=.0008; L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); p.inputs['Roughness'].default_value=.42; p.inputs['Coat Weight'].default_value=.35; p.inputs['Coat Roughness'].default_value=.18; return m
WOOD=woodm(); iron=mat('iron',Base_Color=(.045,.043,.042),Metallic=.7,Roughness=.42); steel=mat('rimsteel',Base_Color=(.42,.40,.37),Metallic=1.0,Roughness=.34); brass=mat('brassw',Base_Color=(.70,.45,.17),Metallic=1.0,Roughness=.28); red=mat('hubred',Base_Color=(.215,.003,.006),Roughness=.30,Coat_Weight=1.0,Coat_Roughness=.05); paintg=mat('chassis',Base_Color=(.012,.020,.016),Roughness=.30,Coat_Weight=.6)
def rubber():
    m=bpy.data.materials.new('rubber'); nt,N,L,p=nodes(m); w=setv(N,'wear',0.); tc=N('ShaderNodeTexCoord').outputs['Object']; cr=N('ShaderNodeAttribute'); cr.attribute_name='crown'; cr=cr.outputs['Fac']; gr=N('ShaderNodeAttribute'); gr.attribute_name='groove'; gr=gr.outputs['Fac']
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=26; n1.inputs['Detail'].default_value=7; L(tc,n1.inputs[0]); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; n2.inputs['Detail'].default_value=3; L(tc,n2.inputs[0])
    wp=N('ShaderNodeVectorMath'); wp.operation='MULTIPLY_ADD'; L(n1.outputs['Color'],wp.inputs[0]); wp.inputs[1].default_value=(.030,)*3; L(tc,wp.inputs[2])
    vo=N('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=34; L(wp.outputs[0],vo.inputs[0]); v2=N('ShaderNodeTexVoronoi'); v2.feature='DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value=105; L(wp.outputs[0],v2.inputs[0])
    n5=N('ShaderNodeTexNoise'); n5.inputs['Scale'].default_value=17; n5.inputs['Detail'].default_value=4; L(tc,n5.inputs[0]); c1=mth(N,L,'MULTIPLY',mapr(N,L,vo.outputs[0],.004,.034,1,0),mapr(N,L,n5.outputs[0],.44,.56)); c2=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',mapr(N,L,v2.outputs[0],.01,.07,1,0),.6),mapr(N,L,n2.outputs[0],.42,.60)); ck=mth(N,L,'MULTIPLY',mth(N,L,'MAXIMUM',c1,c2),mapr(N,L,w,.25,1.))
    fresh=mixc(N,L,mth(N,L,'MULTIPLY',mth(N,L,'ADD',mapr(N,L,n2.outputs[0],.45,.75),gr,True),.30),(.0125,.0120,.0118),(.15,.105,.068)); old=mixc(N,L,mapr(N,L,n1.outputs[0],.30,.72),(.060,.056,.052),(.140,.128,.112)); base=mixc(N,L,w,fresh,old)
    cv=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',mapr(N,L,n2.outputs[0],.52,.60),cr),mapr(N,L,w,.55,1.)); base=mixc(N,L,mth(N,L,'MULTIPLY',cv,.40),base,(.25,.19,.125)); base=mixc(N,L,mth(N,L,'MULTIPLY',ck,.92),base,(.012,.010,.009)); L(base,p.inputs['Base Color'])
    p.inputs['Specular IOR Level'].default_value=.4; L(mapr(N,L,w,0,1,.50,.72),p.inputs['Roughness']); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=.0022; L(mth(N,L,'SUBTRACT',mth(N,L,'MULTIPLY',n1.outputs[0],.25),ck),b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
RUB=rubber()
# ---------- the tire: one mesh, its shape is worked out again for every picture
BL=36; HT=.0125; RB=.290
half=[(.027,.288),(.0315,.296),(.0395,.311),(.0440,.329),(.0430,.345),(.0375,.3565),(.0265,.3635),(.0135,.3668),(0,.3676)]
P_=spl(half+[(-w,r) for w,r in half[-2::-1]],14); al=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P_,axis=0).T))]); al-=al[-1]/2; E0,E1,E2=.0120,.0175,.0465
sa=np.unique(np.round(np.concatenate([np.linspace(al[0],al[-1],46)]+[[s*(e+q)] for e in (E0,E1,E2) for s in (-1,1) for q in (-.0008,.0008)]),6)); SW,SR=np.interp(sa,al,P_[:,0]),np.interp(sa,al,P_[:,1]); dw,dr=np.gradient(SW,sa),np.gradient(SR,sa); nw,nr=-dr,dw
if nr[len(nr)//2]<0: nw,nr=-nw,-nr
q=.014; pf=np.unique(np.round(np.concatenate([np.linspace(0,1,9)[:-1]+.03]+[[e-q,e+q] for e in (.04,.64,.20,.88)])%1,5)); ph=np.concatenate([(b+pf)/BL for b in range(BL)])*2*np.pi; NP,NS=len(ph),len(sa)
st=lambda x,a,b,g:np.clip((x-a+g)/(2*g),0,1)*np.clip((b-x+g)/(2*g),0,1); u_=(ph/(2*np.pi)*BL)%1; asa=np.abs(sa)
MS=st(asa,E1,E2,.0008)[None,:]*st(u_,.04,.64,q)[:,None]; MC=(asa<=E0+.0009)[None,:]*np.clip((E0-asa+.0008)/.0016,0,1)[None,:]*st(u_,.20,.88,q)[:,None]; fade=np.clip(1-.45*np.clip((asa-.028)/.02,0,1),0,1)[None,:]
blk=(ph/(2*np.pi)*BL).astype(int)%BL; rb_=NR.uniform(.78,1.25,(BL,3)); RATE=np.where(asa[None,:]<E0+.002,rb_[blk,0][:,None],np.where(sa[None,:]>0,rb_[blk,1][:,None],rb_[blk,2][:,None])); MASK=np.maximum(MS,MC)*fade
lump=sum(a*np.sin(k*ph+c)[:,None]*np.cos(j*sa*60+d)[None,:] for a,k,c,j,d in ((.0009,5,1,1,0),(.0007,11,2,2,1),(.0006,23,0,1,2),(.0004,41,3,3,1)))*np.clip(1-(asa/.045)**4,0,1)[None,:]
ribs=(.0007*(np.clip(np.cos((asa-.055)*2*np.pi/.0052),0,1)**2)*((asa>.050)&(asa<.074)))[None,:]
def tire_xyz(t,th,Hz):
    w=wear(t); H=HT*np.clip(1-w*RATE*1.0,.035,1)*MASK+ribs*(1-.7*w)+lump*w; r=SR[None,:]+nr[None,:]*H; y=SW[None,:]+nw[None,:]*H; Rt=.3676+HT*(1-w)*.96+.0005; a=(ph-math.radians(th)+math.pi/2+math.pi)%(2*math.pi)-math.pi
    ca=np.maximum(np.cos(a),.2); c0=Rt-Hz/ca; c=.5*(c0+np.sqrt(c0*c0+(.004+.016*flat(t))**2)); c[np.abs(a)>1.3]=0; k=np.clip(1-c/(Rt-RB),.12,1)[:,None]; s=np.clip((r-RB)/(Rt-RB),0,1); bul=1+1.65*(1-k)*np.sin(np.pi*np.clip(s*1.02,0,1))**.8+.5*(1-k)*s; ae=math.acos(min(1,Hz/Rt)); r=np.where(r>RB,RB+(r-RB)*k,r)+.013*flat(t)*(np.exp(-((np.abs(a)-ae-.17)/.15)**2)[:,None]*s); y=y*bul*(1+.22*flat(t)*np.exp(-((np.abs(a)-ae-.05)/.25)**2)[:,None]*np.sin(np.pi*s)); z=r*np.cos(a)[:,None]; r=np.where(z>Hz-.0006,(Hz-.0006)/ca[:,None],r)
    return np.stack([r*np.cos(ph)[:,None],r*np.sin(ph)[:,None],y],-1).reshape(-1,3)
Fq=[(i*NS+j,((i+1)%NP)*NS+j,((i+1)%NP)*NS+j+1,i*NS+j+1) for i in range(NP) for j in range(NS-1)]; tm=bpy.data.meshes.new('tire'); tm.from_pydata(tire_xyz(58.3,0,.4).tolist(),[],Fq); tm.polygons.foreach_set('use_smooth',[True]*len(Fq)); tm.materials.append(RUB)
b_=bmesh.new(); b_.from_mesh(tm); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(tm); b_.free()
for nm,v in (('crown',np.repeat(np.clip((.034-asa)/.012,0,1)[None,:],NP,0)),('groove',np.clip(1-MASK*1.6,0,1)*np.clip((.046-asa)/.004,0,1)[None,:])): at=tm.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',v.astype('f').ravel())
TIRE=bpy.data.objects.new('tire',tm); lk(TIRE)
def set_tire(t,th,Hz): tm.vertices.foreach_set('co',tire_xyz(t,th,Hz).astype('f').ravel()); tm.update(); tm.set_sharp_from_angle(angle=math.radians(38))
# ---------- wood and metal
def attr_g(o,G): at=o.data.attributes.new('g','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array(G,'f').ravel())
parts=[TIRE]; fel=lathe('felloe',[(.250,-.017),(.253,-.021),(.283,-.022),(.286,-.019),(.286,.019),(.283,.022),(.253,.021),(.250,.017)],200,close=True); fel.data.materials.append(WOOD); fel.data.set_sharp_from_angle(angle=math.radians(50)); V=np.array([v.co[:] for v in fel.data.vertices]); attr_g(fel,np.stack([np.arctan2(V[:,1],V[:,0])*.27,np.hypot(V[:,0],V[:,1]),V[:,2]],1)); parts.append(fel)
rim=lathe('rim',[(.2855,-.030),(.2855,.030),(.290,.0335),(.2985,.0355),(.3005,.0345),(.3005,.0325),(.2975,.0315),(.2925,.029),(.2925,-.029),(.299,-.0315),(.3035,-.0325),(.3035,-.0345),(.300,-.0355),(.290,-.0335)],200,close=True); rim.data.materials.append(steel); parts.append(rim)
def spoke(i):
    X=np.concatenate([np.linspace(.050,.125,10),np.linspace(.14,.252,10)]); V=[]; G=[]; n=28
    for x in X:
        u=ss(x,.070,.150); wd=min(x*math.tan(math.pi/10)*.985,.0168+.0035*(1-u)+.0*u) if x<.11 else .0168-.0022*ss(x,.16,.25)+.0035*(1-u); dp=.0235-.0075*u; e=.38+.62*u                     # square where they meet, round outside
        for k in range(n): a=2*math.pi*k/n; c,s=math.cos(a),math.sin(a); cy,cz=wd*math.copysign(abs(c)**e,c),dp*math.copysign(abs(s)**e,s); V.append((x,cy,cz)); G.append((x+i*3.1,cy+i*.7,cz))
    F=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(X)-1) for k in range(n)]; m=bpy.data.meshes.new('spoke'); m.from_pydata(V,[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); m.update(); o=bpy.data.objects.new('spoke',m); lk(o); m.materials.append(WOOD); attr_g(o,G); b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); m.transform(Matrix.Rotation(2*math.pi*i/10,4,'Z')); return o
parts+=[spoke(i) for i in range(10)]
def dome(r,h,at,mt,seg=20): o=lathe('bolt',[(0,h),(r*.5,h*.86),(r*.86,h*.5),(r,0)],seg); o.data.materials.append(mt); o.data.transform(Matrix.Translation(at)); parts.append(o)
fl=lathe('flange',[(0,.0235),(.094,.0235),(.0955,.0245),(.0955,.0295),(.094,.0308),(0,.0308)],96); fl.data.materials.append(iron); fl.data.set_sharp_from_angle(angle=math.radians(40)); parts.append(fl); fb=lathe('flangeb',[(0,-.0235),(.094,-.0235),(.0955,-.031),(.060,-.034),(.045,-.085),(0,-.085)],96); fb.data.materials.append(iron); parts.append(fb)
for i in range(10): a=2*math.pi*(i+.5)/10; dome(.0062,.0055,(.0845*math.cos(a),.0845*math.sin(a),.0308),steel); a=2*math.pi*i/10; dome(.0052,.0036,(.268*math.cos(a),.268*math.sin(a),.0215),steel)
RC=.0665; ring=lathe('ring',[(RC+.0005,.0305),(RC+.0050,.0315),(RC+.0052,.0365),(RC+.0005,.0375)],128); ring.data.materials.append(brass); parts.append(ring)
fa=np.linspace(0,math.pi/2,12); CAPZ=.074; cap=lathe('hubcap',[(RC,.030),(RC,CAPZ-.013)]+[(RC-.010+.010*math.cos(x),CAPZ-.013+.010*math.sin(x)) for x in fa[1:]]+[((RC-.010)*u,CAPZ-.003+.003*(1-u*u)) for u in np.linspace(.96,0,14)],160); cap.data.materials.append(red); parts.append(cap)
va=math.radians(18); vs=lathe('valve',[(.0032,0),(.0032,.018),(.0042,.0185),(.0042,.027),(.003,.028),(0,.028)],20); vs.data.materials.append(brass); vs.data.transform(Matrix.Rotation(va,4,'Z')@Matrix.Translation((.2505,0,.0))@Matrix.Rotation(math.radians(-90),4,'Y')); parts.append(vs)
WH=bpy.data.objects.new('WHEEL',None); lk(WH); [setattr(o,'parent',WH) for o in parts]
# the car behind it: axle, spring, frame and the other wheel, all soft
CAR=bpy.data.objects.new('CAR',None); lk(CAR); W2=bpy.data.objects.new('WHEEL2',None); lk(W2); car=[]
for o in parts:
    if o.name.startswith(('hubcap','ring','bolt','valve')): continue
    c_=o.copy(); lk(c_); c_.parent=W2; car.append(c_)
ax=lathe('axle',[(.021,.08),(.021,1.32)],32); ax.data.materials.append(iron); ax.rotation_euler[0]=math.radians(-90); ax.parent=CAR; car.append(ax)
for i,Lh in enumerate((.46,.37,.27,.17)): x=np.linspace(-Lh,Lh,40); o=strip('leaf',[(q_,.30,.038+.0085*(3-i)*-1+.030+.115*(q_/.46)**2) for q_ in x],[(0,.022,0)]*40,iron,.0075); o.parent=CAR; car.append(o)
b=box('rail',(-3.5,.275,.185),(.40,.325,.262),paintg,.006); b.parent=CAR; car.append(b); x=np.linspace(0,1,24); o=strip('horn',[(.38+.17*u,.30,.222-.055*u**1.8) for u in x],[(0,.022,0)]*24,paintg,.045); o.parent=CAR; car.append(o)
# ---------- road and land, everything hangs on one empty that runs backwards
LAND=bpy.data.objects.new('LAND',None); lk(LAND)
def ground():
    m=bpy.data.materials.new('road'); nt,N,L,p=nodes(m); T=os.path.expanduser('~/Movies/film3d-assets/tex/'); tc=N('ShaderNodeTexCoord').outputs['Object']; mb=setv(N,'blur',0.); sx=N('ShaderNodeSeparateXYZ'); L(tc,sx.inputs[0]); img=lambda f,c:(lambda i:(setattr(i.colorspace_settings,'name',c),i)[1])(bpy.data.images.load(T+f,check_existing=True))
    def smp(f,sc,K=5,cs='sRGB'):                                                  # the texture, averaged along the way it moves
        out=None
        for i in range(K):
            cx=N('ShaderNodeCombineXYZ'); L(mth(N,L,'MULTIPLY_ADD',mb,(i/(K-1)-.5) if K>1 else 0.) if False else mth(N,L,'ADD',sx.outputs[0],mth(N,L,'MULTIPLY',mb,i/(K-1)-.5)),cx.inputs[0]); L(sx.outputs[1],cx.inputs[1]); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,)*3; L(cx.outputs[0],mp.inputs[0]); t=N('ShaderNodeTexImage'); t.image=img(f,cs); L(mp.outputs[0],t.inputs[0]); out=t.outputs[0] if out is None else mixc(N,L,1/(i+1),out,t.outputs[0])
        return out
    dirt=smp('dirt_floor_diff.jpg',.62); gra=smp('withered_grass_diff.jpg',.45,3); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.3; n.inputs['Detail'].default_value=6; L(tc,n.inputs[0]); n3=N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=.35; n3.inputs['Detail'].default_value=4; L(tc,n3.inputs[0])
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=.512; hs.inputs['Saturation'].default_value=.98; hs.inputs['Value'].default_value=1.0; L(dirt,hs.inputs['Color']); g1=mixc(N,L,mapr(N,L,n3.outputs[0],.35,.65),(.30,.24,.085),(.44,.31,.12)); mu=N('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=.55; L(g1,mu.inputs[6]); L(gra,mu.inputs[7])
    e=mth(N,L,'ADD',sx.outputs[1],mth(N,L,'MULTIPLY',n.outputs[0],1.9)); f=mapr(N,L,e,2.15,3.1); rut=mth(N,L,'ABSOLUTE',mth(N,L,'ADD',sx.outputs[1],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',n.outputs[0],.5),.10))); dk=mixc(N,L,mth(N,L,'MULTIPLY',mapr(N,L,rut,.05,.20,1,0),.22),hs.outputs[0],(.20,.125,.07)); L(mixc(N,L,f,dk,mu.outputs[2]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.15
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.62,)*3; L(tc,mp.inputs[0]); t=N('ShaderNodeTexImage'); t.image=img('dirt_floor_nor_gl.jpg','Non-Color'); L(mp.outputs[0],t.inputs[0]); q=N('ShaderNodeNormalMap'); q.name='nrm'; L(t.outputs[0],q.inputs['Color']); L(q.outputs[0],p.inputs['Normal']); return m
GM=ground(); m=bpy.data.meshes.new('land'); m.from_pydata([(-60,-5,0),(60,-5,0),(60,70,0),(-60,70,0)],[],[(0,1,2,3)]); m.materials.append(GM); g=bpy.data.objects.new('land',m); lk(g); g.parent=LAND
def lib(n):
    e=load_ph(n); bpy.context.view_layer.update(); R=[]
    for o in [x for x in e.children_recursive if x.type=='MESH']:
        d=o.data.copy(); d.transform(o.matrix_world); P=np.array([v.co[:] for v in d.vertices]); c=(P.min(0)+P.max(0))/2; d.transform(Matrix.Translation((-c[0],-c[1],-P[:,2].min()))); R.append((d,float(np.ptp(P,axis=0).max())))
    [bpy.data.objects.remove(o) for o in list(e.children_recursive)+[e]]; print('LIB',n,len(R),[(len(d.polygons),round(s,2)) for d,s in R][:8]); return R
TR=run(62.2)*ROAD-run(58.2)*ROAD; X0=run(58.3)*ROAD; TA=.25
def sow(L_,n,y0,y1,size,pw=1.,sink=.0,near=False):
    for _ in range(n):
        y=y0+(y1-y0)*rng.random()**pw; hw=.60*(abs(y)+4)/4*(1.0)+.3; xc=-max(y,0)*TA; x=rng.uniform(xc-hw-.3*y*.2,xc+hw+TR); d,s=rng.choice(L_); k=rng.uniform(*size)/s; o=bpy.data.objects.new('sow',d); lk(o); o.parent=LAND; o.location=(x+X0,y,-sink*k*s); o.rotation_euler=(0,0,rng.uniform(0,6.28)); o.scale=(k,)*3
GA,GB,ST=lib('grass_medium_02'),lib('grass_medium_01'),lib('namaqualand_stones_01')
if not O.get('bare'):
    sow(GA,210,1.75,4.2,(.28,.52)); sow(GB,110,1.9,4.5,(.25,.45)); sow(GA,300,4,13,(.5,1.0)); sow(GB,120,4,13,(.5,.9)); sow(GA,260,12,40,(1.1,2.2)); sow(GA,70,1.25,1.95,(.10,.26)); sow(ST,210,-1.8,1.7,(.010,.034),sink=.25); sow(ST,60,.9,2.3,(.04,.13),sink=.3)
    pw_=mat('post',Base_Color=(.20,.145,.095),Roughness=.9); wi=mat('wire',Base_Color=(.16,.14,.12),Metallic=.6,Roughness=.5)
    for i in range(-3,9): x=i*1.9-.9+X0; o=box('post',(-.045,-.04,-.1),(.045,.04,rng.uniform(.90,1.02)),pw_,.008); o.parent=LAND; o.location=(x,3.7+rng.uniform(-.04,.04),0); o.rotation_euler=(math.radians(rng.uniform(-3,3)),math.radians(rng.uniform(-4,4)),rng.uniform(-.3,.3))
    for z in (.42,.82): o=box('wire',(-12,3.655,z),(24,3.661,z+.006),wi,0); o.parent=LAND
# ---------- dust, crumbs of rubber, two stones
def dustm():
    m=bpy.data.materials.new('dust'); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; oi=N('ShaderNodeObjectInfo'); tc=N('ShaderNodeTexCoord').outputs['Object']; ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(tc,ln.inputs[0]); n=N('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=1.5; n.inputs['Detail'].default_value=5; L(tc,n.inputs[0]); L(mth(N,L,'MULTIPLY',oi.outputs['Random'],50.),n.inputs['W']); r=mth(N,L,'ADD',ln.outputs['Value'],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',n.outputs[0],.5),1.1)); a=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',mapr(N,L,r,.05,.92,1,0),mapr(N,L,ln.outputs['Value'],.72,.98,1,0)),oi.outputs['Alpha']); e=N('ShaderNodeEmission'); L(oi.outputs['Color'],e.inputs[0]); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); L(a,x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); return m
DM=dustm(); pm=bpy.data.meshes.new('puff'); pm.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); pm.materials.append(DM); PF=[]; te=57.35
while te<61.45:
    w=ss(te,59.35,59.8)*(1-ss(te,61.25,61.45)); PF.append(dict(te=te,y=rng.uniform(-.13,.16),s=rng.uniform(.8,1.3),a=(.18+.30*w)*rng.uniform(.7,1.1),up=rng.uniform(.7,1.3)*(1+.5*w),dr=rng.uniform(-.10,.06),life=rng.uniform(.8,1.3)*(1+.5*ss(te,60.7,61.1)),gr=rng.random()*w,x=rng.uniform(-.10,.04))); te+=.060-.028*w
for p in PF: o=bpy.data.objects.new('puff',pm); lk(o); p['o']=o; lt=ss(p['te'],60.35,60.8); p['low']=1-.62*lt; p['y']=p['y'] if lt<.05 else abs(p['y'])+.07; p['life']=min(p['life'],61.95-p['te']) if p['te']>60.6 else p['life']; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
CRM=mat('crumb',Base_Color=(.03,.028,.026),Roughness=.9); CR_=[]
for i in range(96): d=rng.choice(ST)[0].copy(); d.materials.clear(); d.materials.append(CRM); o=bpy.data.objects.new('crumb',d); lk(o); CR_.append(dict(o=o,te=rng.uniform(59.5,60.95),k=rng.uniform(.004,.011)/max(1e-6,max(o.dimensions)),v=(rng.uniform(-1.9,-.3),rng.uniform(-.5,.3),rng.uniform(.5,1.9)),y=rng.uniform(-.05,.04),r=rng.uniform(-900,900)))
for te_,k,v,y in ((58.55,.022,(-1.1,-.25,1.5),-.06),(59.15,.030,(-.8,-.35,1.25),-.07),(60.05,.024,(-1.3,-.2,1.6),-.06)): d=rng.choice(ST)[0]; o=bpy.data.objects.new('kick',d); lk(o); CR_.append(dict(o=o,te=te_,k=k/max(o.dimensions),v=v,y=y,r=500))
# ---------- light and camera
cycles(RW,RH,SP); S.cycles.transparent_max_bounces=40; S.cycles.max_bounces=6; hdri('goegap_soft',O.get('env',.85),O.get('turn',-95)); _w=S.world.node_tree; _b=[x for x in _w.nodes if x.type=='BACKGROUND'][0]; _e=_b.inputs[0].links[0].from_socket; _m=_w.nodes.new('ShaderNodeMix'); _m.data_type='RGBA'; _m.blend_type='MULTIPLY'; _m.inputs[0].default_value=1; _m.inputs[7].default_value=(1.12,.90,.64,1); _w.links.new(_e,_m.inputs[6]); _w.links.new(_m.outputs[2],_b.inputs[0]); l=bpy.data.lights.new('sun','SUN'); l.energy=O.get('sun',5.6); l.color=(1,.74,.46); l.angle=math.radians(1.6); su=bpy.data.objects.new('sun',l); lk(su); az,el=math.radians(-40),math.radians(21); sd=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); su.rotation_euler=(-sd).to_track_quat('-Z','Y').to_euler()
S.view_settings.exposure=O.get('exp',0.)
c=camera((0,-4,.62),(0,0,.38),1.70,4.0,3.2); c.data.shift_y=-130/1920; S.render.use_motion_blur=False
def hubz(t): return .3676+HT*.96*(1-wear(t))-.004-.058*flat(t)+.0016*vel(t)*(math.sin(t*21)+.6*math.sin(t*34+1))
def pose(f):
    t=FT(f); Hz=hubz(t); th=SPIN*(run(t)-run(58.3))+4; M=Matrix.Translation((0,0,Hz))@Matrix.Rotation(math.radians(th),4,'Y')@Matrix.Rotation(math.radians(90),4,'X'); WH.matrix_world=M; W2.matrix_world=Matrix.Translation((0,1.40,0))@M; CAR.matrix_world=Matrix.Translation((0,0,Hz)); set_tire(t,th,Hz)
    u=ss(t,58.3,61.9); an=math.radians(11.5+4.5*u); D=4.0; foc=Vector((0,-CAPZ,.3755-.012*wear(t)-.040*ss(t,61.0,61.95))); c.location=foc+Vector((D*math.sin(an),-D*math.cos(an),.245)); c.rotation_euler=(foc-c.location).to_track_quat('-Z','Y').to_euler(); L_=(foc-c.location).length; c.data.lens=36*L_/(1.665-.05*u); c.data.dof.focus_distance=L_+.02; return t,th,Hz
def step(f):
    S.frame_set(f); t,th,Hz=pose(f); v=vel(t); d=run(t)*ROAD; LAND.location.x=-d; RUB.node_tree.nodes['wear'].outputs[0].default_value=wear(t); GM.node_tree.nodes['blur'].outputs[0].default_value=.075*v; GM.node_tree.nodes['nrm'].inputs[0].default_value=1.0-.55*v; cq=c.rotation_euler.to_quaternion()
    for p in PF:
        g=t-p['te']; o=p['o']; on=0<g<p['life']; o.hide_render=not on
        if on: q=g/p['life']; s=(.035+.30*q**.65)*p['s']*p['low']; s=min(s,.15) if p['y']<.06 else s; o.location=(p['x']-(d-run(p['te'])*ROAD)*.62+(p['dr']-.16*(1-v)*(1-p['low']))*g,p['y']*(1+q),.012+s*.42+.14*p['up']*q*p['low']); o.scale=(s*1.25,s,s); o.rotation_mode='QUATERNION'; o.rotation_quaternion=cq; k=p['gr']*.55; o.color=(.80*(1-k)+.30*k,.56*(1-k)+.27*k,.345*(1-k)+.24*k,p['a']*min(1,g/.07)*(1-q)**1.3)
    for p in CR_:
        g=t-p['te']; o=p['o']; T=2*p['v'][2]/9.8; on=0<g<2.2; o.hide_render=not on
        if on: h=min(g,T); o.location=(-.03+p['v'][0]*h-(run(t)*ROAD-run(p['te']+h)*ROAD)*1.0-(run(p['te']+h)-run(p['te']))*ROAD*.25,p['y']+p['v'][1]*h,max(.003,.012+p['v'][2]*h-4.9*h*h)); o.scale=(p['k'],)*3; o.rotation_euler=(math.radians(p['r']*h),math.radians(p['r']*.7*h),1)
    nc=O.get('nocar',True); [setattr(o,'hide_render',nc is True or f in nc) for o in car]; bpy.context.view_layer.update()
if O.get('track'):
    J={}; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,v))
    for f in FR:
        t,th,Hz=pose(f); bpy.context.view_layer.update(); R=c.matrix_world.to_3x3(); up=R@Vector((0,1,0)); a=Vector((0,-CAPZ,Hz)); w=Vector((0,0,Hz)); Ro=.3676+HT*(1-wear(t)); k=lambda p_,r:math.dist(px(p_),px(p_+up*r)); J[str(f)]=dict(hub=[round(x,2) for x in (*px(a),k(a,RC))],wheel=[round(x,2) for x in (*px(w),k(w,Ro))])
    json.dump(J,open(HERE+'/out/tire.json','w')); print('PX',J[str(FR[0])],J[str(FR[len(FR)//2])],J[str(FR[-1])])
else: film(OUT,FR,step,RW,RH,SP)
