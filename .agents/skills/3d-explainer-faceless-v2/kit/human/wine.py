import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from person import *; from anim import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=eval(A[4]); HI=A[5] if len(A)>5 else ''
cycles(RW,RH,SP); S=bpy.context.scene; lk=S.collection.objects.link; C=S.cycles; C.max_bounces=16; C.transmission_bounces=14; C.transparent_max_bounces=16; C.caustics_reflective=C.caustics_refractive=False
def lathe(name,prof,seg=128,smooth=True,close=False):
    a=np.linspace(0,2*np.pi,seg,endpoint=False); P=np.array(prof,float); V=[(r*np.cos(t),r*np.sin(t),z) for r,z in P for t in a]; n=len(P); F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
    if close: F+=[((n-1)*seg+j,(n-1)*seg+(j+1)%seg,(j+1)%seg,j) for j in range(seg)]
    m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); m.update(); [setattr(f,'use_smooth',smooth) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); return o
def spl(P,n=10):
    P=np.array(P,float); o=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for k in range(n): u=k/n; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o+[P[-1]])
def mat(name,**kw):
    m=bpy.data.materials.new(name); p=m.node_tree.nodes['Principled BSDF']
    for k,v in kw.items(): p.inputs[k.replace('_',' ')].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and k!='Subsurface_Radius' else v
    return m
def glass(name,col=(1,1,1),ior=1.5,rough=0.0,sh=.96):
    m=bpy.data.materials.new(name); n=m.node_tree.nodes; n.clear(); N=n.new; L=m.node_tree.links.new; o=N('ShaderNodeOutputMaterial'); g=N('ShaderNodeBsdfGlass'); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); p=N('ShaderNodeLightPath'); g.inputs['Color'].default_value=(*col,1); g.inputs['IOR'].default_value=ior; g.inputs['Roughness'].default_value=rough; t.inputs[0].default_value=(*[c*sh for c in col],1); L(p.outputs['Is Shadow Ray'],x.inputs[0]); L(g.outputs[0],x.inputs[1]); L(t.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def image_mat(name,f,rough=.6,**kw):
    m=mat(name,Roughness=rough,**kw); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/'+f); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); return m
# --- the glass
GX,GY=.062,0; Z0=.098; BP=spl([(.0045,0),(.012,.0035),(.027,.016),(.0385,.034),(.0425,.052),(.0405,.074),(.0365,.096),(.0345,.112)],9); TH=.0009
inner=[(max(r-TH*(1.6 if z<.012 else 1),.0),z+ (.0028 if z<.004 else .0012*(1-min(z/.05,1)))) for r,z in BP]
prof=[(0,0),(.034,0),(.0352,.0008),(.0345,.0018),(.020,.0034),(.007,.0075),(.0040,.016),(.0035,.045),(.0036,.082)]+[(r,z+Z0-.004) for r,z in BP]+[(BP[-1][0]-TH*.5,Z0-.004+BP[-1][1]+.0006)]+[(r,z+Z0-.004) for r,z in inner[::-1]]+[(0,Z0-.004+.0032)]
gl=lathe('glass',prof,160); gl.data.materials.append(glass('glass',(.985,.99,.99),1.5)); gl.location=(GX,GY,0)
wm=glass('wine',(.40,.012,.022),1.34,0,.5); wine=[None]
IN=np.array(inner); zi=np.linspace(IN[0,1],IN[-1,1],90); ri=np.interp(zi,IN[:,1],IN[:,0])
def level(h):                                                                     # h = wine height in the bowl, 0 = empty
    if wine[0]: m=wine[0].data; bpy.data.objects.remove(wine[0]); bpy.data.meshes.remove(m); wine[0]=None
    if h<.002: return
    z=np.linspace(.0034,h,26); r=np.interp(z,zi,ri)+.00012; r[0]=min(r[0],.004); w=lathe('wine',[(0,z[0])]+list(zip(r,z))+[(r[-1]*.97,h-.0005),(0,h-.0006)],128); w.data.materials.append(wm); w.location=(GX,GY,Z0-.004); wine[0]=w
# --- the bottle, a gift: bow and tag
BX,BY=-.073,.03; bp=spl([(.030,0),(.0365,.002),(.0378,.007),(.0378,.03)],6).tolist()+spl([(.0378,.17),(.0374,.188),(.033,.205),(.0235,.222),(.0168,.237),(.0146,.252),(.0142,.285),(.0142,.292)],8).tolist()
bo=lathe('bottle',[(0,.004),(.022,.006)]+bp+[(0,.294)],128); bo.data.materials.append(mat('dark',Base_Color=(.006,.010,.007),Roughness=.04,Specular_IOR_Level=.75,Coat_Weight=1.0,Coat_Roughness=.02))
fo=lathe('foil',spl([(.0151,.236),(.0150,.262),(.0150,.286)],5).tolist()+[(.0162,.287),(.0163,.296),(.0155,.2985),(0,.2988)],96); fo.data.materials.append(mat('foil',Base_Color=(.16,.008,.014),Metallic=.85,Roughness=.28))
import bmesh
def strip(name,C_,W,mt,thick=.00035):
    n=len(C_); V=[tuple(np.array(c)+np.array(w)*s) for c,w in zip(C_,W) for s in (-1,-.33,.33,1)]; F=[(i*4+j,i*4+j+1,i*4+5+j,i*4+4+j) for i in range(n-1) for j in range(3)]; m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=thick; q=o.modifiers.new('u','SUBSURF'); q.levels=q.render_levels=2; return o
gold=mat('gold',Base_Color=(.66,.40,.10),Metallic=.55,Roughness=.30,Anisotropic=.6,Sheen_Weight=.5); parts=[]
zr=.226; rr=.0236
a=np.linspace(0,2*np.pi,60); parts.append(strip('band',[(rr*np.cos(t)*.93,rr*np.sin(t)*.93,zr) for t in a],[(0,0,.0058)]*60,gold))
fy=-rr*.93-.0012
for sx in (-1,1):
    s=np.linspace(0,1,34); c=[(sx*(.003+.037*math.sin(math.pi*u)**.85*(1-.12*u)),fy-.002-.011*math.sin(math.pi*u),zr+.0165*math.sin(2*math.pi*u)*(1.05 if u<.5 else .72)+.006*math.sin(math.pi*u)) for u in s]; parts.append(strip('loop',c,[(0,.0075*(.45+.55*math.sin(math.pi*u)),.0016) for u in s],gold))
    c=[(sx*(.002+.020*u+.004*math.sin(u*5)),fy-.004-.006*math.sin(u*3.6)-.012*u,zr-.003-.066*u) for u in s]; parts.append(strip('tail',c,[(.0062*(.5+.5*min(1,u*4)),.0008,.0016*sx) for u in s],gold))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068,location=(0,fy-.0045,zr),segments=32,ring_count=16); k=bpy.context.object; k.scale=(.95,.75,1.05); k.data.materials.append(gold); bpy.ops.object.shade_smooth(); parts.append(k)
arc=np.linspace(-1.25,1.25,48); V=[(.0381*math.sin(t),-.0381*math.cos(t),z) for z in (.045,.125) for t in arc]; m=bpy.data.meshes.new('label'); m.from_pydata(V,[],[(i,i+1,49+i,48+i) for i in range(47)]); uv=m.uv_layers.new(); [setattr(uv.data[l],'uv',((m.loops[l].vertex_index%48)/47,m.loops[l].vertex_index//48)) for l in range(len(m.loops))]; [setattr(f,'use_smooth',True) for f in m.polygons]; lb=bpy.data.objects.new('label',m); lk(lb); m.materials.append(image_mat('label','label.png',.62)); parts.append(lb)
m=bpy.data.meshes.new('tag'); w_,h_=.0165,.026; m.from_pydata([(-w_,0,-2*h_),(w_,0,-2*h_),(w_,0,0),(-w_,0,0)],[],[(0,1,2,3)]); uv=m.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; tg=bpy.data.objects.new('tag',m); lk(tg); m.materials.append(image_mat('tag','tag.png',.8)); q=tg.modifiers.new('s','SOLIDIFY'); q.thickness=.0006; tg.location=(.030,fy-.0155,zr-.030); tg.rotation_euler=(math.radians(-7),math.radians(-11),math.radians(14)); parts.append(tg)
s=np.linspace(0,1,14); parts.append(strip('string',[(.002+.0305*u,fy-.006-.0095*u,zr-.002-.0325*u+.004*math.sin(math.pi*u)*-1) for u in s],[(.0004,0,.0004)]*14,mat('string',Base_Color=(.35,.22,.1),Roughness=.9)))
root=bpy.data.objects.new('B',None); lk(root)
for o in [bo,fo]+parts: o.parent=root
root.location=(BX,BY,0); root.rotation_euler[2]=math.radians(12)
# --- table, room: the same restaurant at night and in the morning
T_=os.path.expanduser('~/Movies/film3d-assets/tex/wood_table_001'); tm=bpy.data.materials.new('table'); nt=tm.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.25,)*3; L(tc.outputs['Object'],mp.inputs[0])
for suf,cs in (('diff','sRGB'),('rough','Non-Color'),('nor_gl','Non-Color')):
    t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{T_}_{suf}.jpg'); t.image.colorspace_settings.name=cs; L(mp.outputs[0],t.inputs[0])
    if suf=='diff': h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.8; h.inputs['Value'].default_value=1.25; L(t.outputs[0],h.inputs['Color']); L(h.outputs[0],p.inputs['Base Color'])
    elif suf=='rough': L(t.outputs[0],p.inputs['Roughness'])
    else: q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=.5; L(t.outputs[0],q.inputs['Color']); L(q.outputs[0],p.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=1.6); tb=bpy.context.object; tb.data.materials.append(tm); tb.location=(0,.32,0)
w=bpy.data.worlds.new('w'); S.world=w; n=w.node_tree.nodes; n.clear(); N=n.new; L=w.node_tree.links.new; o=N('ShaderNodeOutputWorld'); mx=N('ShaderNodeMixShader'); tc=N('ShaderNodeTexCoord'); L(mx.outputs[0],o.inputs[0]); BG=[]
TURN=float(os.environ.get('TURN','40'))
for i,(h,st) in enumerate((('warm_restaurant_night',1.0),('warm_restaurant',1.0))):
    e=N('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{HERE}/hdri/{h}.hdr'); m_=N('ShaderNodeMapping'); m_.inputs['Rotation'].default_value[2]=math.radians(TURN); b=N('ShaderNodeBackground'); b.inputs[1].default_value=st; L(tc.outputs['Generated'],m_.inputs[0]); L(m_.outputs[0],e.inputs[0]); L(e.outputs[0],b.inputs[0]); L(b.outputs[0],mx.inputs[1+i]); BG.append(b)
K1=area((-.55,-.45,.55),(0,0,.12),.35,5.5,(1,.72,.45)); K2=area((.75,.35,.65),(0,0,.1),.7,0,(.93,.97,1)); K3=area((-.2,.7,.5),(0,0,.14),.4,3,(1,.8,.6))
cam=bpy.data.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; co=bpy.data.objects.new('c',cam); lk(co); D_=1.35; tgt=Vector((-.006,0,.128)); el=math.radians(7.5); co.location=tgt+Vector((0,-D_*math.cos(el),D_*math.sin(el))); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=36*D_/.545; S.camera=co; cam.dof.use_dof=True; cam.dof.focus_distance=D_; cam.dof.aperture_fstop=3.2; cam.clip_start=.01
ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(max((t-a)/(b-a),0),1))
def step(f):
    t=f/30; level(.060*(1-ss(t,.04,.92))); m=ss(t,.42,1.12); mx.inputs[0].default_value=m; K1.data.energy=5.5*(1-.85*m); K3.data.energy=3*(1-m)+1.2*m; K2.data.energy=9*m
bpy.context.view_layer.update(); R=[]; 
for zz in np.linspace(.0035,.1125,46):                                            # the outline of the bowl in picture units
    r=float(np.interp(zz,BP[:,1],BP[:,0])); q=[w2c(S,co,Vector((GX+r*math.cos(a),GY+r*math.sin(a),Z0-.004+zz))) for a in np.linspace(0,2*np.pi,48)]; R.append((min(a.x for a in q),max(a.x for a in q),sum(a.y for a in q)/48,max(a.y for a in q)))
rt=[w2c(S,co,Vector((GX+BP[-1][0]*math.cos(a),GY+BP[-1][0]*math.sin(a),Z0-.004+BP[-1][1]))) for a in np.linspace(0,np.pi,24)]
import json; json.dump([[a[1],1-a[2]] for a in R]+[[q.x,1-q.y] for q in rt]+[[a[0],1-a[2]] for a in R[::-1]],open(HERE+'/out/bowl.json','w')); print('BOWL x',round(min(a[0] for a in R),4),round(max(a[1] for a in R),4),'y',round(1-max(q.y for q in rt),4),round(1-R[0][2],4))
if HI:
    x0,x1,y0,y1=eval(HI); S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
film(OUT,FR,step,RW,RH,SP,quality=96)
