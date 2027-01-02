"""shared pieces for new scenes: slabs, phone, picture card, the level camera, eyes on a pixel, the door track. Use:  from cast import *; from props import *; from parts3d import *"""
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
def take(f,a,b):
    """source lines from another scene file, from marker a up to marker b:  exec(take('five.py','def paper','def put'))"""
    s=open(f'{HERE}/{f}').read(); i=s.index(a); return s[i:s.index(b,i)]
def kitchen(tools=False):
    """the house kitchen by day: cream cabinets, dark oak island (top z .94), window behind"""
    exec(take('kitchen_final.py','def kitchen_set','kitchen_set()\n# '),globals()); globals()['S']=bpy.context.scene; kitchen_set()
    if not tools: [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith(('measuring_tape','Drill'))]]
def night():
    """the same window after dark"""
    for m in bpy.data.materials:
        if m.name=='day': r=[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB'][0].color_ramp; [setattr(e,'color',q) for e,q in zip(r.elements,((.004,.008,.016,1),(.012,.022,.05,1),(.03,.055,.13,1)))]; [n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission'][0].inputs[1].default_value=1.0
def day_light():
    """the light of the gift reels: soft photo studio, warm key left, fill right, two hair lights, a low front fill"""
    hdri('brown_photostudio_02',.55,0); area((-1.6,-2.3,2.4),(0,0,1.45),1.5,50,(1,.95,.88)); area((1.8,-1.9,2.0),(0,0,1.4),1.4,22,(1,.96,.92)); area((.9,1.3,2.3),(0,.1,1.55),.7,28,(1,.92,.80)); area((-.8,1.2,2.5),(-.1,.15,1.55),.7,11,(1,.92,.80)); area((0,-1.5,.95),(0,0,1.45),.8,5.5,(1,.97,.93))
def rrect(w,h,r,n=14): return [(sx*(w/2-r)+r*math.cos(a0+i/n*math.pi/2),sz*(h/2-r)+r*math.sin(a0+i/n*math.pi/2)) for sx,sz,a0 in ((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi)) for i in range(n+1)]
def slab(name,w,h,r,rows,mt,cap=(1,1)):
    """a rounded plate standing up, front to -y. rows: (y, how far the outline goes in)"""
    V=[];n=0
    for y,i in rows: q=rrect(w-2*i,h-2*i,max(r-i,.0005)); n=len(q); V+=[(x,y,z) for x,z in q]
    F=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(rows)-1) for j in range(n)]; side=len(F); F+=([tuple(range(n))] if cap[0] else [])+([tuple(range((len(rows)-1)*n,len(rows)*n))] if cap[1] else []); me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); [setattr(f,'use_smooth',i<side) for i,f in enumerate(me.polygons)]; o=bpy.data.objects.new(name,me); lk(o); me.materials.append(mt); return o
def screen_mat(img=None,col=(.02,.02,.02),power=1.0):
    """a lit screen or a printed picture; img = a file in tex/, mapped over the plate"""
    m=bpy.data.materials.new('screen'); nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=power; q=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],q.inputs[0])
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/tex/{img}'); g=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['UV'],t.inputs[0]); nt.links.new(t.outputs[0],e.inputs[0])
    return m
def uv_front(o,w,h): uv=o.data.uv_layers.new(); [setattr(uv.data[l],'uv',(o.data.vertices[o.data.loops[l].vertex_index].co.x/w+.5,o.data.vertices[o.data.loops[l].vertex_index].co.z/h+.5)) for l in range(len(o.data.loops))]
class Plate:
    """something flat to hold up: kind 'phone' (dark glass, metal rim) or 'card' (a printed board). .root moves it, .rect() gives the door corners"""
    def __init__(s,kind='phone',w=.091,h=.183,img=None,back=(.05,.055,.06)):
        s.w,s.h=w,h; t=s.t=.0082 if kind=='phone' else .006; h2=s.h2=t/2; r=.0155 if kind=='phone' else .008; s.bz=.0031 if kind=='phone' else .0012; s.r=r-s.bz; s.root=bpy.data.objects.new(kind,None); lk(s.root)
        met=mat('rim',Base_Color=(.17,.165,.16) if kind=='phone' else (.62,.42,.16),Metallic=1.0,Roughness=.28); blk=mat('bezel',Base_Color=(.004,.004,.005) if kind=='phone' else (.93,.90,.84),Roughness=.22 if kind=='phone' else .7); bck=mat('back',Base_Color=back,Roughness=.45)
        if kind=='card' and img: sc=mat('print',Roughness=.62); n=sc.node_tree.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{HERE}/tex/{img}'); sc.node_tree.links.new(n.outputs[0],sc.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        else: sc=screen_mat(img)
        f=slab('scr',w-2*s.bz,h-2*s.bz,s.r,[(-h2+.0002,0),(-h2+.00005,0)],sc,(0,1)); uv_front(f,w-2*s.bz,h-2*s.bz)
        for o in (slab('ring',w,h,r,[(-h2+.0004,.0016),(-h2,.0010),(-h2+.0003,.0004),(-h2+.0012,0),(h2-.0012,0),(h2-.0003,.0004),(h2,.0012)],met,(0,0)),slab('glass',w-.0022,h-.0022,r-.0011,[(-h2+.0006,.0),(-h2+.00015,.0004)],blk,(0,1)),f,slab('bk',w-.0020,h-.0020,r-.001,[(h2-.0006,0),(h2,.0005)],bck,(0,1))): o.parent=s.root
    def corners(s): a,b=s.w/2-s.bz,s.h/2-s.bz; return Vector((-a,-s.h2,b)),Vector((a,-s.h2,-b))
class View:
    """a level camera straight in front, so flat things stay upright rectangles. scale = pixels per metre at 1 m; eye_y = the pixel line of the eyes"""
    def __init__(v,eye=(0,0,1.50),dist=1.12,scale=2040.0,eye_y=525): v.F=scale; v.cam=Vector((0,-dist,eye[2]-.05)); v.hy=eye_y+scale*.05/dist; v.eye=Vector(eye)
    def at(v,px,py,d): return Vector(((px-540)*d/v.F,v.cam.y+d,v.cam.z-(py-v.hy)*d/v.F))                   # the world point behind a pixel, d metres from the camera
    def make(v,fs=7.0,focus=1.0): c=camera(v.cam,v.cam+Vector((0,1,0)),1920/v.F,1.0,fs,focus); c.data.shift_y=(v.hy-960)/1920; return c
def eyes_to(a,want,pose,t):
    """move a person so that the eyes are at a world point, in the pose of second t"""
    for _ in range(2): pose(t); bpy.context.view_layer.update(); a.at=Matrix.Translation(Vector(want)-a.head_world()@a.eye_l)@a.at
def px_of(c,v): q=w2c(bpy.context.scene,c,v); return q.x*1080,(1-q.y)*1920
def write_track(name,FR,get):
    """get(f) -> {"door":[...], ...} in 1080x1920 pixels, for every frame"""
    S=bpy.context.scene; S.render.resolution_x,S.render.resolution_y=1080,1920; R={}
    for f in FR: S.frame_set(f); bpy.context.view_layer.update(); R[f]={k:[round(float(x),2) for x in v] for k,v in get(f).items()}
    os.makedirs(HERE+'/out',exist_ok=True); json.dump(R,open(f'{HERE}/out/{name}.json','w')); print('PX',name,len(R),R[FR[0]],R[FR[-1]])
