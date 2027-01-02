"""things people hold: the gift bottle with bow and tag, wine glasses with real wine, built in code"""
import bpy, math, os, numpy as np, bmesh
from mathutils import Matrix, Vector
HERE=os.path.dirname(os.path.abspath(__file__)); lk=lambda o: bpy.context.scene.collection.objects.link(o)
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
import bmesh
def strip(name,C_,W,mt,thick=.00035):
    n=len(C_); V=[tuple(np.array(c)+np.array(w)*s) for c,w in zip(C_,W) for s in (-1,-.33,.33,1)]; F=[(i*4+j,i*4+j+1,i*4+5+j,i*4+4+j) for i in range(n-1) for j in range(3)]; m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=thick; q=o.modifiers.new('u','SUBSURF'); q.levels=q.render_levels=2; return o

def bottle(bow=True):
    BX,BY=-.073,.03; bp=spl([(.030,0),(.0365,.002),(.0378,.007),(.0378,.03)],6).tolist()+spl([(.0378,.17),(.0374,.188),(.033,.205),(.0235,.222),(.0168,.237),(.0146,.252),(.0142,.285),(.0142,.292)],8).tolist()
    bo=lathe('bottle',[(0,.004),(.022,.006)]+bp+[(0,.294)],128); bo.data.materials.append(mat('dark',Base_Color=(.006,.010,.007),Roughness=.04,Specular_IOR_Level=.75,Coat_Weight=1.0,Coat_Roughness=.02))
    fo=lathe('foil',spl([(.0151,.236),(.0150,.262),(.0150,.286)],5).tolist()+[(.0162,.287),(.0163,.296),(.0155,.2985),(0,.2988)],96); fo.data.materials.append(mat('foil',Base_Color=(.16,.008,.014),Metallic=.85,Roughness=.28))
    gold=mat('gold',Base_Color=(.66,.40,.10),Metallic=.55,Roughness=.30,Anisotropic=.6,Sheen_Weight=.5); parts=[]
    zr=.2055; rr=.0345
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
    return root
Z0=.098; BP=spl([(.0045,0),(.012,.0035),(.027,.016),(.0385,.034),(.0425,.052),(.0405,.074),(.0365,.096),(.0345,.112)],9); TH=.0009
inner=[(max(r-TH*(1.6 if z<.012 else 1),.0),z+ (.0028 if z<.004 else .0012*(1-min(z/.05,1)))) for r,z in BP]
prof=[(0,0),(.034,0),(.0352,.0008),(.0345,.0018),(.020,.0034),(.007,.0075),(.0040,.016),(.0035,.045),(.0036,.082)]+[(r,z+Z0-.004) for r,z in BP]+[(BP[-1][0]-TH*.5,Z0-.004+BP[-1][1]+.0006)]+[(r,z+Z0-.004) for r,z in inner[::-1]]+[(0,Z0-.004+.0032)]

IN=np.array(inner); _zi=np.linspace(IN[0,1],IN[-1,1],90); _ri=np.interp(_zi,IN[:,1],IN[:,0])
class WineGlass:
    """a glass on an empty; wine stays level while the glass tilts"""
    def __init__(s,name):
        s.root=bpy.data.objects.new(name,None); lk(s.root); g=lathe(name+'_g',prof,128); g.data.materials.append(glass(name+'_gm',(.985,.99,.99),1.5)); g.parent=s.root; s.wm=glass(name+'_wm',(.40,.012,.022),1.34,0,.5); z=np.linspace(.0034,IN[-1,1]-.004,34); r=np.interp(z,_zi,_ri)+.00012; r[0]=min(r[0],.004); v=lathe(name+'_v',[(0,z[0])]+list(zip(r,z))+[(0,z[-1])],72); s.full=v.data.copy(); s.full.transform(Matrix.Translation((0,0,Z0-.004))); bpy.data.objects.remove(v); s.w=bpy.data.objects.new(name+'_w',bpy.data.meshes.new(name+'_wine')); lk(s.w); s.w.data.materials.append(s.wm); s.w.parent=s.root
    def wine(s,M,vol):
        """vol in ml; M = where the glass is"""
        R=M.to_3x3().normalized(); up=(R.inverted()@Vector((0,0,1))).normalized(); V=np.empty(len(s.full.vertices)*3); s.full.vertices.foreach_get('co',V); h=V.reshape(-1,3)@np.array(up); lo,hi=h.min(),h.max(); best=None
        if vol<1: s.w.data.clear_geometry(); return
        for _ in range(9):
            m=(lo+hi)/2; b=bmesh.new(); b.from_mesh(s.full); r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=up*m,plane_no=up,clear_outer=True); e=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; 
            if e: bmesh.ops.contextual_create(b,geom=e)
            bmesh.ops.recalc_face_normals(b,faces=b.faces); q=abs(b.calc_volume())*1e6
            if best: best.free()
            best=b
            if q>vol: hi=m
            else: lo=m
        best.to_mesh(s.w.data); best.free(); [setattr(f,'use_smooth',len(f.vertices)<6) for f in s.w.data.polygons]
def box(name,lo,hi,mt,bevel=.003):
    lo,hi=Vector(lo),Vector(hi); c=(lo+hi)/2; d=hi-lo; b=bmesh.new(); bmesh.ops.create_cube(b,size=1); m=bpy.data.meshes.new(name); b.to_mesh(m); b.free(); m.transform(Matrix.Translation(c)@Matrix.Diagonal((*d,1))); o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt)
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=3; q.limit_method='ANGLE'; [setattr(f,'use_smooth',True) for f in m.polygons]
    return o
def tex_mat(name,base,scale=1.0,sat=1.,val=1.,bump=.5,rot=0,rough=None):
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); L(tc.outputs['Object'],mp.inputs[0]); T=os.path.expanduser('~/Movies/film3d-assets/tex/'+base)
    for suf,cs in (('diff','sRGB'),('rough','Non-Color'),('nor_gl','Non-Color')):
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{T}_{suf}.jpg',check_existing=True); t.image.colorspace_settings.name=cs; L(mp.outputs[0],t.inputs[0])
        if suf=='diff': h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L(t.outputs[0],h.inputs['Color']); L(h.outputs[0],p.inputs['Base Color'])
        elif suf=='rough':
            if rough is None: L(t.outputs[0],p.inputs['Roughness'])
            else: p.inputs['Roughness'].default_value=rough
        else: q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=bump; L(t.outputs[0],q.inputs['Color']); L(q.outputs[0],p.inputs['Normal'])
    return m

def load_glb_(name):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser(f'~/Movies/film3d-assets/glb/{name}.glb')); return [x for x in bpy.data.objects if x not in a]
def chefknife(length=.34):
    """root at the middle of the knife: blade to -y, edge to +x, flat side up (z)"""
    o=load_glb_('chefknife'); bpy.context.view_layer.update(); M=[x for x in o if x.type=='MESH']; r=bpy.data.objects.new('knife',None); lk(r); B={x:np.array([(x.matrix_world@v.co)[:] for v in x.data.vertices]) for x in M}; al=np.concatenate(list(B.values())); c=(al.min(0)+al.max(0))/2; bl=min(M,key=lambda x:B[x][:,1].min()); rest=[x for x in M if x is not bl]; hd=max(rest,key=lambda x:np.ptp(B[x],axis=0).prod())
    st=bpy.data.materials.new('steel'); nt=st.node_tree; p_=nt.nodes['Principled BSDF']; p_.inputs['Base Color'].default_value=(.60,.61,.63,1); p_.inputs['Metallic'].default_value=1; p_.inputs['Roughness'].default_value=.24; p_.inputs['Anisotropic'].default_value=.55; n=nt.nodes.new('ShaderNodeTexNoise'); m_=nt.nodes.new('ShaderNodeMapping'); t=nt.nodes.new('ShaderNodeTexCoord'); m_.inputs['Scale'].default_value=(260,3,3); b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.05; b.inputs['Distance'].default_value=.0003; nt.links.new(t.outputs['Object'],m_.inputs[0]); nt.links.new(m_.outputs[0],n.inputs[0]); nt.links.new(n.outputs[0],b.inputs['Height']); pass
    wd=bpy.data.materials.new('kwood'); nt=wd.node_tree; p_=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); m_=nt.nodes.new('ShaderNodeMapping'); t=nt.nodes.new('ShaderNodeTexCoord'); m_.inputs['Scale'].default_value=(55,4,55); n.inputs['Detail'].default_value=8; q=nt.nodes.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].color=(.020,.009,.005,1); q.color_ramp.elements[1].color=(.15,.07,.035,1); p_.inputs['Roughness'].default_value=.34; nt.links.new(t.outputs['Object'],m_.inputs[0]); nt.links.new(m_.outputs[0],n.inputs[0]); nt.links.new(n.outputs[0],q.inputs[0]); nt.links.new(q.outputs[0],p_.inputs['Base Color'])
    br=mat('rivet',Base_Color=(.70,.46,.18),Metallic=1.0,Roughness=.25)
    for x in M: x.data.materials.clear(); x.data.materials.append(st if x is bl else wd if x is hd else br)
    for x in o:
        if x.parent is None: x.parent=r; x.matrix_parent_inverse=Matrix.Translation(-Vector(c))
    k=length/np.ptp(al,axis=0)[1]; r.scale=(k,)*3; r['k']=float(k); z=B[bl]; r['top']=float((z[:,2].max()-c[2])*k); r['blade']=[float((z[:,a].min()-c[a])*k) for a in (0,1)]+[float((z[:,a].max()-c[a])*k) for a in (0,1)]; return r
def knifebox():
    """a slim gift box standing up, open at the front, the knife on dark velvet; base at z 0 like the bottle"""
    r=bpy.data.objects.new('box',None); lk(r); W_,H_,D_=.047,.372,.019; wal=mat('walnut',Base_Color=(.085,.040,.022),Roughness=.32,Coat_Weight=.5,Coat_Roughness=.12); vel=mat('velvet',Base_Color=(.030,.008,.012),Roughness=1.0,Sheen_Weight=1.0); P=[box('b',(-W_,.010,0),(W_,D_,H_),wal,.0015),box('b',(-W_,-D_,0),(-W_+.0055,D_,H_),wal,.0015),box('b',(W_-.0055,-D_,0),(W_,D_,H_),wal,.0015),box('b',(-W_,-D_,0),(W_,D_,.0055),wal,.0015),box('b',(-W_,-D_,H_-.0055),(W_,D_,H_),wal,.0015),box('v',(-W_+.0055,-.004,.0055),(W_-.0055,.010,H_-.0055),vel,.001)]
    k=chefknife(.335); k.matrix_world=Matrix.Translation((.002,-.0095,H_/2+.002))@Matrix(((-1,0,0),(0,0,-1),(0,-1,0))).to_4x4()@Matrix.Scale(k['k'],4); P.append(k); g=mat('goldr',Base_Color=(.66,.40,.10),Metallic=.55,Roughness=.30,Sheen_Weight=.5); P.append(box('rb',(-W_-.0008,-D_-.0010,.048),(W_+.0008,D_+.0008,.060),g,.0006))
    for s in (-1,1):
        u=np.linspace(0,1,30); P.append(strip('lp',[(s*(.003+.030*math.sin(math.pi*a)**.85),-D_-.003-.009*math.sin(math.pi*a),.054+.013*math.sin(2*math.pi*a)) for a in u],[(0,.007*(.45+.55*math.sin(math.pi*a)),.0016) for a in u],g))
    for x in P: x.parent=r
    return r
