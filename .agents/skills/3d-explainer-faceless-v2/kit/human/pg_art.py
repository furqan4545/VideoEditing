"""three little scenes rendered for the old book page: light, normals, depth and part numbers; pg_engrave.py turns them into line engravings"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from pg_kit import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; WHICH=A[4].strip('[]').split(','); os.makedirs(OUT,exist_ok=True)
S=bpy.context.scene; S.render.film_transparent=True; R_=math.radians; cnt=[1]; MC={}; INFO={}
def al(v,metal=0,rough=.9):
    k=(v,metal,rough)
    if k not in MC or MC[k] is None: MC[k]=mat('a',Base_Color=(v,v,v),Roughness=rough,Metallic=float(metal))
    return MC[k]
def tag(o,ang=0,rnd=0,i=None):
    """ang = direction of the lines in degrees, rnd = how much they bend round the form (1 = tyre: lines run to the middle)"""
    if i is None: cnt[0]+=1; i=cnt[0]
    o.color=((i*.6180339)%1*.96+.02,(ang%180)/180,rnd,1); return o
def bx(lo,hi,a=.8,ang=0,bev=0): return tag(box('b',lo,hi,a if not isinstance(a,(int,float)) else al(a),bev),ang)
def la(prof,a,at=(0,0,0),ang=0,rnd=.5,seg=96,M=None):
    o=lathe('l',prof,seg); o.data.materials.append(a if not isinstance(a,(int,float)) else al(a)); o.matrix_world=Matrix.Translation(at)@(M or Matrix()); return tag(o,ang,rnd)
def poly(P,y0,y1,a,ang=0):
    """a flat outline (x,z) pushed from y0 to y1"""
    n=len(P); m=bpy.data.meshes.new('p'); m.from_pydata([(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]); o=bpy.data.objects.new('p',m); lk(o); m.materials.append(al(a)); b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); return tag(o,ang)
def tube(P,r,a,ang=0,n=10):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; s=c.splines.new('POLY'); s.points.add(len(P)-1); [setattr(s.points[i],'co',(*p,1)) for i,p in enumerate(P)]; c.bevel_depth=r; c.bevel_resolution=3; o=bpy.data.objects.new('t',c); lk(o); c.materials.append(al(a) if isinstance(a,(int,float)) else a); return tag(o,ang,.3)
def ball(at,r,a,ang=0,rnd=.5,sub=3,i=None): bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=sub,location=at); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(al(a)); return tag(o,ang,rnd,i)
def sheet_(fn,nu,nv,a,ang=0,rnd=0):
    V=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; m=bpy.data.meshes.new('s'); m.from_pydata(V,[],[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]); [setattr(f,'use_smooth',True) for f in m.polygons]; o=bpy.data.objects.new('s',m); lk(o); m.materials.append(al(a)); return tag(o,ang,rnd)
def sun(d,e,ang=3): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=R_(ang); o=bpy.data.objects.new('s',l); lk(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
def sky(v): w=bpy.data.worlds.new('w'); S.world=w; n=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); n.inputs[0].default_value=(1,1,1,1); n.inputs[1].default_value=v
def level(x,y,z,dist,height,sx=0,sy=0):
    """a level camera (upright lines stay upright); height = metres seen at dist"""
    c=camera((x,y,z),(x,y+1,z),height,dist,64); c.data.dof.use_dof=False; c.data.shift_x=sx; c.data.shift_y=sy; c.data.clip_end=500; return c

def hotels():
    rng=np.random.default_rng(4); wall=.80
    bx((-20,0,0),(20,13,10.3),wall); bx((-4.3,-.9,0),(4.3,2,11.6),.84); bx((-20.15,-.15,0),(20.15,.1,.7),.55); bx((-4.45,-1.05,0),(4.45,0,.7),.55)
    for z,d,h in ((4.25,.30,.32),(7.55,.16,.16),(10.1,.55,.42)): bx((-20-d,-d,z),(20+d,.1,z+h),.9); bx((-4.3-d,-.9-d,z),(4.3+d,0,z+h),.9)
    bx((-4.85,-1.45,11.5),(4.85,2,11.9),.9)
    def win(x,z,w,h,y,ped=True,arch=False):
        bx((x-w/2-.16,y-.14,z-.1),(x+w/2+.16,y+.05,z+h+.16),.92); bx((x-w/2,y-.17,z),(x+w/2,y,z+h),.035,90)
        for q in (0,): bx((x-.045,y-.22,z),(x+.045,y-.1,z+h),.9)
        bx((x-w/2,y-.22,z+h*.62),(x+w/2,y-.1,z+h*.62+.08),.9); bx((x-w/2-.28,y-.34,z-.24),(x+w/2+.28,y,z-.08),.9)
        if ped: bx((x-w/2-.3,y-.38,z+h+.2),(x+w/2+.3,y,z+h+.36),.92)
    X=[-18.4+2.63*i for i in range(15)]
    for i,x in enumerate(X):
        mid=6<=i<=8; y=-.9 if mid else 0
        win(x,5.05,1.15,2.1,y); win(x,8.15,1.1,1.55,y,False)
        if not mid:                                                                # tall ground floor windows with striped awnings
            win(x,1.0,1.5,2.5,0,False); n=7; w=2.1
            for k in range(n): a=x-w/2+w*k/n; b=a+w/n; m=bpy.data.meshes.new('aw'); m.from_pydata([(a,-.1,3.95),(b,-.1,3.95),(b,-1.35,3.05),(a,-1.35,3.05),(b,-1.35,2.75),(a,-1.35,2.75)],[],[(0,1,2,3),(3,2,4,5)]); o=bpy.data.objects.new('aw',m); lk(o); m.materials.append(al(.95 if k%2 else .16)); tag(o,90)
            bx((x-1.0,-.75,4.62),(x+1.0,0,4.74),.9); bx((x-1.0,-.75,5.42),(x+1.0,-.68,5.50),.25)
            for k in range(8): bx((x-1.0+k*.28,-.74,4.74),(x-.95+k*.28,-.69,5.44),.25)
    bx((-4.3,-1.9,4.62),(4.3,-.9,4.76),.9); bx((-4.3,-1.9,5.45),(4.3,-1.82,5.55),.25); [bx((-4.3+k*.3,-1.89,4.76),(-4.25+k*.3,-1.83,5.47),.25) for k in range(29)]
    for x in (-3.9,-1.35,1.35,3.9): la([(.34,0),(.30,.5),(.27,3.2),(.38,3.5)],.93,(x,-1.35,.7),90,.0,24)
    bx((-1.05,-1.12,.5),(1.05,-.9,3.5),.05,90); bx((-.04,-1.2,.5),(.04,-1.0,3.5),.9); bx((-4.6,-3.1,3.75),(4.6,-.9,4.0),.7); [tube([(x,-3.0,3.8),(x,-3.0,0)],.07,.2) for x in (-4.3,4.3)]
    for k in range(4): bx((-2.2-k*.25,-1.5-k*.4,0),(2.2+k*.25,-.9,.6-k*.15),.9)
    def mans(x0,x1,y0,y1,z0,z1,ins,a): m=bpy.data.meshes.new('m'); m.from_pydata([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0+ins,y0+ins,z1),(x1-ins,y0+ins,z1),(x1-ins,y1-ins,z1),(x0+ins,y1-ins,z1)],[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]); o=bpy.data.objects.new('m',m); lk(o); m.materials.append(al(a)); return tag(o,0)
    mans(-20,20,0,13,10.5,13.1,1.3,.20); bx((-18.8,1.2,13.05),(18.8,1.45,13.35),.7)
    for i,x in enumerate(X):
        if 6<=i<=8: continue
        bx((x-.62,-.05,10.6),(x+.62,1.5,12.2),.9); bx((x-.40,-.10,10.9),(x+.40,0,11.95),.04,90); bx((x-.03,-.13,10.9),(x+.03,0,11.95),.9); poly([(x-.82,12.15),(x+.82,12.15),(x,12.85)],-.2,1.6,.85)
    o=la([(r*1.0,z) for r,z in spl([(4.1,0),(4.0,.9),(3.3,2.2),(2.0,3.2),(.7,3.7),(.6,3.75)],8)],.24,(0,2.6,11.9),0,.9); o.scale=(1,.8,1); la([(.62,0),(.55,.1),(.55,1.0),(.8,1.05),(.5,1.5),(.1,1.9),(0,2.0)],.8,(0,2.6,15.6)); tube([(0,2.6,17.3),(0,2.6,20.2)],.05,.1); sheet_(lambda u,v:(u*2.5,2.6+.25*math.sin(u*7),18.75+v*1.35-.25*u+.10*math.sin(u*7+.5)),24,4,.35,90,.5)
    bx((-1.9,-1.5,9.95),(1.9,-.85,11.3),.9) if False else None
    for x in (-15,-7.5,7.5,15): bx((x-.6,5,12.5),(x+.6,6,15.0),.55); bx((x-.75,4.85,14.9),(x+.75,6.15,15.15),.85); [la([(.16,0),(.16,.5)],.3,(x+q,5.5,15.15),90,0,16) for q in (-.3,.3)]
    f=bpy.data.curves.new('tx','FONT'); f.body='GRAND HOTEL'; f.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'); f.size=1.28; f.space_character=1.1; f.align_x='CENTER'; f.extrude=.05; o=bpy.data.objects.new('tx',f); lk(o); f.materials.append(al(.01)); o.location=(0,-1.5,10.47); o.rotation_euler=(R_(90),0,0); tag(o); bx((-4.6,-1.46,10.25),(4.6,-.9,11.55),.97)
    bx((-60,-60,-.3),(60,60,-.15),.93); bx((-60,-6.2,-.2),(60,0,0),.97); 
    for sx in (-1,1):
        for x0,y0,h in ((23.5,-1.5,8.5),(28,1.5,10.5)):
            tube([(sx*x0,y0,0),(sx*(x0+.1),y0,h*.5)],.22,.25,90)
            for k in range(230): p=rng.normal(0,1,3); p/=np.linalg.norm(p); q=rng.uniform(.6,1); ball((sx*x0+p[0]*2.9*q,y0+p[1]*2*q,h*.66+p[2]*h*.36*q),rng.uniform(.28,.62),.34,rng.uniform(-60,-15),.15,1)
        la([(.45,0),(.6,.1),(.7,1.0),(.62,1.02)],.7,(sx*3.1,-3.3,0),0,.6,32); [ball((sx*3.1+rng.normal(0,.36),-3.3+rng.normal(0,.3),1.9+rng.normal(0,.42)),.24,.26,-35,.15,1) for k in range(60)]
        tube([(sx*9.5,-5.6,0),(sx*9.5,-5.6,4.1)],.09,.06); la([(.26,0),(.2,.3),(.12,1.2)],.1,(sx*9.5,-5.6,0)); la([(.1,0),(.3,.55),(.34,.6),(.1,.85),(0,1.0)],.85,(sx*9.5,-5.6,4.1))
    sun((.55,.75,-.75),3.4); sky(.55); return level(4,-60,5.5,60,23.2,-4/23.2,(10.2-5.5)/23.2)

def restaurants():
    hdri('brown_photostudio_02',.62,40); sv=mat('sv',Base_Color=(.9,.9,.9),Metallic=1.0,Roughness=.14); cloth=.93; rng=np.random.default_rng(2); Rt=.66
    la([(0,0),(Rt-.01,0),(Rt,-.006)],cloth,(0,0,0),0,0,160)
    sheet_(lambda u,v:((Rt+(.012+.055*v)*(1+math.sin(u*2*math.pi*19+.8*math.sin(u*25)))*.9*min(1,v*3))*math.cos(u*2*math.pi),(Rt+(.012+.055*v)*(1+math.sin(u*2*math.pi*19+.8*math.sin(u*25)))*.9*min(1,v*3))*math.sin(u*2*math.pi),-.006-.50*v),760,16,cloth,82,0)
    at=(-.02,-.02); la(spl([(0,.004),(.17,.005),(.20,.012),(.222,.018),(.223,.021),(.20,.016),(0,.010)],5).tolist(),sv,(*at,0),0,.3,128); la(spl([(.176,.014),(.180,.018),(.172,.028),(.168,.060),(.150,.115),(.105,.158),(.045,.176),(.012,.180)],8).tolist()+[(.010,.186),(.010,.196)]+spl([(.010,.196),(.021,.204),(.022,.214),(.012,.224),(0,.226)],5).tolist(),sv,(*at,0),0,1.0,160)
    bp=spl([(.030,0),(.0365,.002),(.0378,.007),(.0378,.03)],6).tolist()+spl([(.0378,.17),(.0374,.188),(.033,.205),(.0235,.222),(.0168,.237),(.0146,.252),(.0142,.285),(.0165,.288),(.0165,.298),(.014,.300)],8).tolist(); la([(r*1.12,z*1.12) for r,z in bp]+[(0,.336)],mat('bo',Base_Color=(.02,.02,.02),Roughness=.08),(.285,.06,0),0,.5)
    t=np.linspace(-1.2,1.2,30)-.2; m=bpy.data.meshes.new('lb'); m.from_pydata([(.285+.0431*math.sin(q),.06-.0431*math.cos(q),z) for z in (.055,.15) for q in t],[],[(i,i+1,31+i,30+i) for i in range(29)]); lb=bpy.data.objects.new('lb',m); lk(lb); m.materials.append(al(.97)); tag(lb,0,.5)
    for z,w in ((.128,.6),(.112,.8),(.085,.45),(.074,.45)): m=bpy.data.meshes.new('lb'); m.from_pydata([(.285+.0434*math.sin(q*w-.2*(1-w)),.06-.0434*math.cos(q*w-.2*(1-w)),zz) for zz in (z,z+.007) for q in t],[],[(i,i+1,31+i,30+i) for i in range(29)]); l2=bpy.data.objects.new('lb',m); lk(l2); m.materials.append(al(.03)); tag(l2)
    for x,y,f in ((-.335,.10,1),(.44,-.07,1),(.17,.30,1)):
        G=[(r*1.1,z*1.1) for r,z in prof[:10+len(BP)]]; la(G,.97,(x,y,0),0,.35); zz=np.linspace(.006,.062,14); la([((np.interp(z,BP[:,1],BP[:,0])+.0006)*1.1,(z+Z0-.004)*1.1) for z in zz]+[(0,(.062+Z0-.004)*1.1)],.10,(x,y,0),0,.7)
    for x,y,s in ((-.33,-.26,1),(.33,-.30,-1)):
        la(spl([(0,.004),(.07,.004),(.085,.008),(.125,.018),(.127,.021),(.085,.0125),(0,.009)],5).tolist(),.96,(x,y,0),0,.25,128); la(spl([(0,.012),(.05,.012),(.062,.014),(.088,.022),(.089,.024),(.06,.018),(0,.015)],5).tolist(),.96,(x,y,0),0,.25,128)
        sheet_(lambda u,v:(x+(.060*(1-v)**.8+.004)*math.sin((u-.5)*5.4)*(1+.10*math.sin(u*19)),y-.0+(.046*(1-v)**.8+.004)*-math.cos((u-.5)*5.4)*(1+.10*math.sin(u*19)),.016+.145*v+.012*math.sin(u*9)*v),60,20,.97,76,.5)
        a=fork(sv); a.matrix_world=Matrix.Translation((x-.165,y-.02,.001))@Matrix.Rotation(R_(90),4,'Z'); b=tknife(sv); b.matrix_world=Matrix.Translation((x+.165,y-.02,.001))@Matrix.Rotation(R_(90),4,'Z'); [tag(c,90,.3) for r in (a,b) for c in r.children]
    can=load_ph('brass_candleholders'); bpy.context.view_layer.update(); keep=[o for o in can.children_recursive if o.type=='MESH']; big=max(keep,key=lambda o:o.dimensions.z); M0=big.matrix_world.copy(); big.parent=None; big.matrix_world=M0; [bpy.data.objects.remove(o) for o in keep if o is not big]; bpy.context.view_layer.update(); bb=np.array([(big.matrix_world@Vector(c))[:] for c in big.bound_box]); k=.33/np.ptp(bb[:,2]); big.matrix_world=Matrix.Translation((-.215,.25,0))@Matrix.Scale(k,4)@Matrix.Translation((-(bb[:,0].min()+bb[:,0].max())/2,-(bb[:,1].min()+bb[:,1].max())/2,-bb[:,2].min()))@M0; tag(big,0,.6); la([(.0005,0),(.006,.008),(.0075,.018),(.004,.036),(.0006,.056)],1.0,(-.215,.25,.325),90,0)
    for sx in (-1,1): sheet_(lambda u,v:(sx*(.50+.62*u-.24*max(0,(v-.35)/.65)**1.6*(1-u)),1.0+.05*math.sin(u*34+1.5*v)+.02*math.sin(u*71),-.5+1.3*v),220,24,.46,88,0)
    bx((-1.5,1.3,-.6),(1.5,1.35,.9),.62); bx((-.30,1.22,-.02),(.30,1.30,.9),.92); bx((-.26,1.20,.03),(.26,1.24,.9),.30); [bx((q-.006,1.18,.03),(q+.006,1.22,.9),.95) for q in (-.13,0,.13)]; [bx((-.26,1.18,q),(.26,1.22,q+.012),.95) for q in (.20,.38)]
    sun((.70,.62,-.62),1.75,6); c=level(0,-2.6,.52,2.6,.64,0,0); c.rotation_euler=(R_(90-9.5),0,0); return c

def mechanics():
    rng=np.random.default_rng(6); wood=.42; st=mat('st',Base_Color=(.55,.55,.55),Metallic=1.0,Roughness=.35); hdri('brown_photostudio_02',.34,40)
    DY=1.9
    for k in range(26): x=-5.4+k*.42; bx((x,-1.5,-.03),(x+.413,2.6+DY,0),.60+.16*rng.random(),88)
    for k in range(40): x=-5.9+k*.30; bx((x,2.6+DY,0),(x+.292,2.65+DY,3.4),.44+.14*rng.random(),90)
    def up():
        bx((.62,2.52,1.05),(1.72,2.62,2.0),.9); bx((.70,2.50,1.12),(1.64,2.56,1.95),1.0); [bx((q-.016,2.46,1.12),(q+.016,2.54,1.95),.9) for q in (1.01,1.33)]; bx((.70,2.46,1.50),(1.64,2.54,1.53),.9)
        bx((-3.1,1.6,.80),(-.35,2.5,.88),.66,0); bx((-3.1,1.62,.62),(-.35,1.68,.80),.5); [bx((x,1.64,0),(x+.10,1.78,.8),.45,90) for x in (-2.9,-1.7,-.55)]; bx((-3.0,1.75,.22),(-.4,2.4,.27),.5)
        bx((-1.62,1.5,.88),(-1.40,1.75,1.0),.16); bx((-1.68,1.42,1.0),(-1.34,1.50,1.14),.16); bx((-1.68,1.58,1.0),(-1.34,1.72,1.14),.16); tube([(-1.51,1.42,.98),(-1.51,1.18,.98)],.022,.2); tube([(-1.63,1.19,.90),(-1.51,1.19,.98),(-1.39,1.19,1.06)],.011,.2)
        la([(.0,0),(.10,0),(.10,.03),(.02,.17),(.012,.20),(.007,.34)],.3,(-1.02,1.85,.88),0,.8); la([(0,0),(.07,0),(.07,.2),(.03,.25),(.03,.29),(0,.29)],.35,(-2.15,1.9,.88),0,.8)
        def wrench(x,z,L,a): P=[(-.014,-L/2),(.014,-L/2),(.014,L/2-.05),(.045,L/2),(.040,L/2+.055),(.018,L/2+.065),(.018,L/2+.02),(-.018,L/2+.02),(-.018,L/2+.065),(-.040,L/2+.055),(-.045,L/2),(-.014,L/2-.05)]; c,s=math.cos(R_(a)),math.sin(R_(a)); poly([(x+p*c-q*s,z+p*s+q*c) for p,q in P],2.55,2.60,.10,90)
        bx((-2.6,2.50,1.62),(-.5,2.60,1.68),.5); [wrench(-1.02-.19*i,1.36,.44-.05*i,0) for i in range(4)]
        tube([(-1.95,2.53,1.62),(-1.95,2.53,1.18)],.018,.5); bx((-2.05,2.49,1.14),(-1.85,2.57,1.22),.1); poly([(-2.55,1.58),(-2.12,1.58),(-2.16,1.44),(-2.42,1.12),(-2.52,1.12)],2.55,2.58,.5,20)
    a0=set(bpy.data.objects); up(); [setattr(o,'location',o.location+Vector((0,DY,0))) for o in bpy.data.objects if o not in a0]
    # the wheel, seen exactly from the side
    X90=Matrix.Rotation(R_(90),4,'X'); C=(0,0,.425); W=lambda pr,a,rnd=0,ang=0,seg=160: la(pr,a,C,ang,rnd,seg,X90)
    a=np.linspace(0,2*np.pi,40); W([(.360+.064*math.cos(q),.064*math.sin(q)) for q in a],.30,1.0,0,200); W([(.325,-.03),(.325,.046),(.305,.050),(.292,.046),(.292,-.03)],.85,0,20); W([(.290,-.02),(.290,.036),(.268,.036),(.268,-.02)],wood,0,0)
    for i in range(12):
        t=2*math.pi*i/12+math.pi/12; o=loft('sp',[(r,0,0,w,h) for r,w,h in ((.05,.016,.016),(.10,.0165,.018),(.16,.0145,.016),(.24,.0125,.015),(.272,.016,.016))],al(.80),16,2.2); o.matrix_world=Matrix.Translation(C)@X90@Matrix.Rotation(t,4,'Z'); tag(o,math.degrees(t)%180,.4)
        ball((C[0]+.307*math.cos(t),-.050,C[2]+.307*math.sin(t)),.008,.25,0,.5,2)
    W([(.098,-.03),(.098,.030),(.090,.036),(.060,.038)],.62,0,35); W([(.060,.02),(.060,.060),(.052,.085),(.040,.096),(0,.100)],.85,.8,0); [ball((C[0]+.079*math.cos(q),-.040,C[2]+.079*math.sin(q)),.009,.15,0,.5,2) for q in np.linspace(0,2*np.pi,9)[:-1]]
    for s in (-1,1): poly([(s*.10,0),(s*.34,0),(s*.34,.13),(s*.27,.13)],-.05,.05,.7,10)
    # anvil on its stump, hammer, toolbox, oil can, tyres
    la([(.0,0),(.20,0),(.185,.30),(0,.30)],.55,(.98,.25,0),90,.2,40); bx((.84,.15,.30),(1.12,.35,.345),.14); bx((.90,.18,.345),(1.06,.32,.42),.14); bx((.80,.17,.42),(1.16,.33,.51),.14); la([(.045,0),(.040,.06),(.022,.15),(.004,.21)],.14,(.80,.25,.475),0,.6,32,Matrix.Rotation(R_(-90),4,'Y')); tube([(.90,.20,.532),(1.24,.12,.60)],.014,.65); o=bx((-.045,-.032,-.032),(.045,.032,.032),.12); o.matrix_world=Matrix.Translation((.915,.20,.543))@Matrix.Rotation(R_(70),4,'Z')
    for k in range(3): la([(.24+.075*math.cos(q),.075*math.sin(q)) for q in a],.30,(1.62,1.1,.075+.148*k),90,.3,90)
    o=load_glb_('toolboxM'); bpy.context.view_layer.update(); x=[q for q in o if q.type=='MESH'][0]; M0=x.matrix_world.copy(); x.parent=None; bb=np.array([(M0@Vector(c))[:] for c in x.bound_box]); x.matrix_world=Matrix.Translation((-.98,.15,0))@Matrix.Rotation(R_(78),4,'Z')@Matrix.Scale(.34,4)@Matrix.Translation((-bb[:,0].mean(),-bb[:,1].mean(),-bb[:,2].min()))@M0; x.data.materials.clear(); x.data.materials.append(al(.28)); tag(x,0,0)
    la([(0,0),(.055,0),(.058,.01),(.052,.07),(.012,.12),(.010,.13)],.7,(-.60,-.05,0),0,.8,48); tube([(-.60,-.05,.12),(-.61,-.05,.17),(-.66,-.05,.25)],.006,.4)
    INFO['mechanics']=dict(C=C,R=.424); sun((.55,.75,-.75),1.7,5); return level(0,-3.4,.86,3.4,1.12,0,(.475-.86)/1.12)

def flat(kind,near,far):
    m=bpy.data.materials.new(kind); n=m.node_tree.nodes; n.clear(); L=m.node_tree.links.new; N=n.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); L(e.outputs[0],o.inputs[0])
    if kind=='id': q=N('ShaderNodeObjectInfo'); L(q.outputs['Color'],e.inputs[0])
    if kind=='nor': q=N('ShaderNodeNewGeometry'); v=N('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.5,)*3; v.inputs[2].default_value=(.5,)*3; L(q.outputs['Normal'],v.inputs[0]); L(v.outputs[0],e.inputs[0])
    if kind=='dep': q=N('ShaderNodeCameraData'); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=near; r.inputs[2].default_value=far; L(q.outputs['View Z Depth'],r.inputs[0]); L(r.outputs[0],e.inputs[0])
    return m
for w in WHICH:
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; MC.clear(); c=globals()[w](); cycles(RW,RH,SP); S.view_settings.look='None'; S.view_settings.view_transform='Standard'; im=S.render.image_settings; im.file_format='PNG'; im.color_mode='RGBA'; im.color_depth='16'; VL=S.view_layers[0]; VL.material_override=None; S.cycles.pixel_filter_type='BLACKMAN_HARRIS'; S.cycles.filter_width=1.5; S.render.filepath=f'{OUT}/{w}_lit.png'; bpy.ops.render.render(write_still=True)
    nf=dict(hotels=(45,85),restaurants=(1.6,4.2),mechanics=(2.8,6.2))[w]; S.view_settings.view_transform='Raw'; S.cycles.samples=1; S.cycles.use_denoising=False; S.cycles.pixel_filter_type='BOX'; S.cycles.filter_width=.01
    for k in ('id','nor','dep'): VL.material_override=flat(k,*nf); S.render.filepath=f'{OUT}/{w}_{k}.png'; bpy.ops.render.render(write_still=True)
    if w in INFO: bpy.context.view_layer.update(); p=lambda v:(lambda q:[q.x*RW,(1-q.y)*RH])(w2c(S,c,Vector(v))); a=p((0,-.03,.425)); b=p((.424,-.03,.425)); json.dump(dict(c=a,r=b[0]-a[0]),open(f'{OUT}/wheel.json','w')); print('PX WHEEL',a,b[0]-a[0])
    print('FILM',w,len(bpy.data.objects))
