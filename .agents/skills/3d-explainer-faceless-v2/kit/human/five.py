"""five gift boxes on the island of the kitchen in the evening; each opens on its word, the front middle one opens towards us"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=40.90; FT=lambda f:T0+f/30; R_=math.radians
S=bpy.context.scene; TZ=.9405; _k=open(HERE+'/kitchen_final.py').read(); exec(_k[_k.index('def kitchen_set'):_k.index('kitchen_set()\n# ')]); kitchen_set(); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('measuring_tape')]]
for m in bpy.data.materials:
    if m.name=='day': r=[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB'][0].color_ramp; [setattr(e,'color',q) for e,q in zip(r.elements,((.004,.008,.016,1),(.012,.022,.05,1),(.03,.055,.13,1)))]; [n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission'][0].inputs[1].default_value=1.0
gold=mat('gold',Base_Color=(.90,.60,.20),Metallic=.78,Roughness=.30,Anisotropic=.5,Sheen_Weight=.3)
def paper(name,col):
    """heavy matt gift paper with a fine linen grain"""
    m=mat(name,Base_Color=col,Roughness=.62,Specular_IOR_Level=.35,Sheen_Weight=.15); nt=m.node_tree; N,L=nt.nodes.new,nt.links.new; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; n.inputs['Detail'].default_value=3; b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.18; b.inputs['Distance'].default_value=.0006; L(tc.outputs['Object'],n.inputs[0]); L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); return m
def glow(name):
    m=bpy.data.materials.new(name); nt=m.node_tree; nt.nodes.clear(); N,L=nt.nodes.new,nt.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.50,.14,1); e.inputs[1].default_value=0; L(e.outputs[0],o.inputs[0]); tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-.5,-.5,0); mp.inputs['Scale'].default_value=(1,1,0); g=N('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.62,.22,.04,1); r.color_ramp.elements[1].color=(1.0,.66,.30,1); r.color_ramp.elements[0].position=.2; r.color_ramp.elements[1].position=.95; L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],g.inputs[0]); L(g.outputs[1],r.inputs[0]); L(r.outputs[0],e.inputs[0]); return m,e
def bow(s,seed,tails=True):
    """a full gift bow: two rings of loops and a knot, lying on z 0"""
    r=bpy.data.objects.new('bow',None); lk(r); rng=np.random.default_rng(seed); P=[]
    for n,L_,el,w,ph in ((6,.048,20,.0098,15),(5,.036,48,.0088,40),(2,.022,78,.0080,0)):
        for k in range(n):
            a=R_(ph+360*k/n+rng.uniform(-6,6)); e=R_(el+rng.uniform(-5,5)); L=L_*rng.uniform(.92,1.06); u=np.linspace(0,1,26); out=np.array([math.cos(a),math.sin(a),0]); tn=np.array([-math.sin(a),math.cos(a),0]); ax=out*math.cos(e)+np.array([0,0,1])*math.sin(e); nx=-out*math.sin(e)+np.array([0,0,1])*math.cos(e); fat=L*.36
            c=[ax*L*math.sin(math.pi*q)**.72+nx*(fat*math.sin(2*math.pi*q)*(.9 if q<.5 else .55))+np.array([0,0,.006]) for q in u]; P.append(strip('loop',c,[tn*w*(.34+.66*math.sin(math.pi*q)**.8) for q in u],gold,.0005))
    if tails:
        for a in (R_(-62),R_(-118)):
            u=np.linspace(0,1,20); out=np.array([math.cos(a),math.sin(a),0]); tn=np.array([-math.sin(a),math.cos(a),0]); P.append(strip('tail',[out*.082*q+np.array([0,0,.007+.006*math.sin(q*7)*(1-q*.4)-.004*q]) for q in u],[tn*.0095*(.45+.55*min(1,q*4)) for q in u],gold,.0005))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0095,location=(0,0,.012),segments=32,ring_count=16); k=bpy.context.object; k.scale=(1.05,1.05,.8); k.data.materials.append(gold); bpy.ops.object.shade_smooth(); P.append(k)
    for p in P: p.parent=r
    r.scale=(s,)*3; return r
def gbox(name,w,d,h,pm,lid=.050,rb=.0125,bs=1.0,seed=1,g0=2.6):
    """a box with a cap lid; base at z 0, lid hinged at its back edge. Returns (root, lid hinge, light strength setter)"""
    r=bpy.data.objects.new(name,None); lk(r); t=.0032; g,e=glow(name+'_g'); inn=mat(name+'_in',Base_Color=(.86,.66,.36),Roughness=.7); hl=h-.006; P=[box('b',(-w/2,-d/2,0),(w/2,d/2,t),pm,.0008)]
    for a,b in (((-w/2,-d/2,0),(w/2,-d/2+t,hl)),((-w/2,d/2-t,0),(w/2,d/2,hl)),((-w/2,-d/2,0),(-w/2+t,d/2,hl)),((w/2-t,-d/2,0),(w/2,d/2,hl))): P.append(box('b',a,b,pm,.0010))
    i=t+.0006; lin_=[((-w/2+t,-d/2+t,t),(w/2-t,-d/2+i,hl-.001)),((-w/2+t,d/2-i,t),(w/2-t,d/2-t,hl-.001)),((-w/2+t,-d/2+t,t),(-w/2+i,d/2-t,hl-.001)),((w/2-i,-d/2+t,t),(w/2-t,d/2-t,hl-.001))]; P+=[box('i',a,b,inn,0) for a,b in lin_]; P.append(box('g',(-w/2+i,-d/2+i,t),(w/2-i,d/2-i,t+.002),g,0))
    o=.0007; P+=[box('r',(-rb,-d/2-o,.0),(rb,-d/2+.0002,hl-.02),gold,.0003),box('r',(-rb,d/2-.0002,0),(rb,d/2+o,hl-.02),gold,.0003),box('r',(-w/2-o,-rb,0),(-w/2+.0002,rb,hl-.02),gold,.0003),box('r',(w/2-.0002,-rb,0),(w/2+o,rb,hl-.02),gold,.0003)]
    H=bpy.data.objects.new(name+'_lid',None); lk(H); H.parent=r; c=.0016; W,D=w/2+c+t,d/2+c+t; z0,z1=h-lid,h; Q=[box('l',(-W,-D,z1-t),(W,D,z1),pm,.0012),box('l',(-W,-D,z0),(W,-D+t,z1),pm,.0010),box('l',(-W,D-t,z0),(W,D,z1),pm,.0010),box('l',(-W,-D,z0),(-W+t,D,z1),pm,.0010),box('l',(W-t,-D,z0),(W,D,z1),pm,.0010),box('li',(-W+t,-D+t,z1-t-.0006),(W-t,D-t,z1-t),inn,0)]
    Q+=[box('r',(-rb,-D-o,z0),(rb,D+o,z1+o),gold,.0003),box('r',(-W-o,-rb,z0),(W+o,rb,z1+o),gold,.0003)]; b=bow(bs,seed); b.location=(0,0,z1+.0006); Q.append(b); hp=Vector((0,D,z0))
    for p in P: p.parent=r
    for p in Q: p.parent=H; p.location=p.location-hp
    H.location=hp; l=bpy.data.lights.new('bl','POINT'); l.color=(1,.62,.28); l.shadow_soft_size=.03; l.energy=0; lo=bpy.data.objects.new('bl',l); lk(lo); lo.parent=r; lo.location=(0,0,h*.55)
    def power(k): e.inputs[1].default_value=g0*k; l.energy=.55*k*w*d/.03
    return r,H,power
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('itop')]; box('tab',(-1.7,-1.75,.90),(1.7,-.18,.94),bpy.data.materials['oak'],.005)   # the same wood, a deep table in front of us
wine,green,cream_,navy=paper('p_wine',(.20,.012,.020)),paper('p_green',(.012,.075,.045)),paper('p_cream',(.74,.66,.52)),paper('p_navy',(.014,.028,.075))
# K px per metre at the front of the big box; eye level at HY in the picture
K=1540; D=1.80; HY=455; CH=.51; YF=-.655; px=lambda x,k=K:(x-540)/k
HW,HH,HD=.206,.246,.17                                                            # the big box lies on its side: its lid looks at us
B=[]
def put(x,y,w,d,h,pm,turn,t,**k): r,H,pw=gbox('gb%d'%len(B),w,d,h,pm,**k); r.matrix_world=Matrix.Translation((x,y,TZ))@Matrix.Rotation(R_(turn),4,'Z'); B.append((r,H,pw,t)); return r
put(-.168,-.325,.190,.17,.345,green,7,41.98,seed=3,bs=1.12); put(.172,-.33,.195,.17,.300,cream_,-8,42.26,seed=4,bs=1.12)
put(-.226,-.545,.152,.135,.150,cream_,9,41.69,seed=5,bs=.95,lid=.042); put(.226,-.545,.152,.135,.165,navy,-9,42.56,seed=6,bs=.95,lid=.042)
r,H,pw=gbox('hero',HW,HH,HD,wine,seed=7,bs=1.18,lid=.046,g0=2.1); r.matrix_world=Matrix.Translation((0,YF+HD,TZ+HH/2+.0055))@Matrix.Rotation(R_(90),4,'X'); HERO=(r,H,pw,42.93); YM=YF+.006
cycles(RW,RH,SP); S.cycles.max_bounces=8; hdri('brown_photostudio_02',.05,0); area((-1.0,-1.9,2.15),(0,-.5,1.05),.9,24,(1,.88,.74)); area((1.5,-.9,1.7),(0,-.5,1.05),.5,5,(.66,.78,1)); area((.0,.15,2.2),(0,-.45,1.1),.35,9,(1,.80,.55)); area((-.9,1.50,1.465),(-.9,1.6,.94),.5,5.5,(1,.72,.42)); area((.0,.95,2.36),(0,.95,1),.30,17,(1,.76,.48)); area((1.5,1.5,2.4),(1.5,1.75,1.5),.3,4,(1,.74,.45))
[setattr(o,'visible_glossy',False) for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='AREA' and o.location.y>0]
c=camera((0,YM-D,TZ+CH),(0,YM,TZ+CH),1920/K,D,3.4,D+.03); c.data.shift_y=-(960-HY)/1920
def spring(u): return 0 if u<=0 else 1-math.exp(-5.2*u)*math.cos(6.2*u)          # opens, goes a touch too far, settles
def step(f):
    S.frame_set(f); t=FT(f); S.render.use_motion_blur=False; z=ss(t,40.9,43.3); c.data.lens=36*D/(1920/K)*(.955+.045*z)
    for i,(r,H,pw,t1) in enumerate(B): u=(t-t1+.06)/.34; a=spring(u); H.rotation_euler=(R_(-25*a),0,0); H.location.z=H.get('z0',H.location.z); H['z0']=H.location.z; H.location.z+=.006*a; pw(ss(t,t1-.05,t1+.16)*(1+.05*math.sin(t*5+i*2)))
    r,H,pw,t1=HERO; u=ss(t,t1,43.40); v=1-(1-u)**1.6; H.rotation_euler=(R_(-118*v),0,0); pw(.62*ss(t,t1,t1+.2)*(1+.04*math.sin(t*4)))
pj=lambda v:(lambda q:[round(q.x*1080,1),round((1-q.y)*1920,1)])(w2c(S,c,Vector(v)))
def track():
    J={}; i=.0042
    for f in range(96): step(f); bpy.context.view_layer.update(); M=HERO[0].matrix_world; a,b=pj(M@Vector((-HW/2+i,HH/2-i,HD-.006))),pj(M@Vector((HW/2-i,-HH/2+i,HD-.006))); J[str(f)]=dict(door=a+b,r=2)
    json.dump(J,open(HERE+'/out/five.json','w')); print('PX',J['0'],J['76'],J['95'])
track(); film(OUT,FR,step,RW,RH,SP)
