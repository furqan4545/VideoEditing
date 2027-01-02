"""realistic people in code: Blender + MPFB (free human generator). Every person is a dict in people.py"""
import bpy, os, sys, math, random
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=HERE+'/blender-home/extensions/.user/user_default/mpfb/data'
def boot():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
boot()
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.objectservice import ObjectService
def mod_in(ob,mod,sock,val):
    m=ob.modifiers.get(mod); i=getattr(m.properties.inputs,sock,None) if m else None
    if i is None: print('!! no setting',ob.name,mod,sock); return
    try: i.value=val
    except Exception: setattr(m.properties.inputs,sock,val)
SET=dict(amount=('GeometryNodes',None,'Amount'),radius=(None,'Set Hair Curve Profile','Input_3'),length=(None,'Set Hair Curve Profile','Socket_1'),density=(None,'Set Hair Curve Profile','Socket_0'),noise=(None,'Hair Curves Noise','Input_3'),noise_d=(None,'Hair Curves Noise','Input_14'),frizz=(None,'Frizz Hair Curves','Input_3'),clump=(None,'Clump Hair Curves','Input_7'),roll=(None,'Roll Hair Curves','Input_10'),curl=(None,'Curl Hair Curves','Input_2'))
def hair_mat(name,mel,red,rough=.28,rand=.25):
    m=bpy.data.materials.new(name); n=m.node_tree.nodes; n.clear(); o=n.new('ShaderNodeOutputMaterial'); h=n.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'
    for k,v in {'Melanin':mel,'Melanin Redness':red,'Roughness':rough,'Radial Roughness':.35,'Coat':.05,'Random Color':rand,'Random Roughness':.2,'IOR':1.55}.items():
        if k in h.inputs: h.inputs[k].default_value=v
    m.node_tree.links.new(h.outputs[0],o.inputs[0]); return m
def strand(body,name,mat,**kw):
    body.add_rest_position_attribute=True
    with bpy.data.libraries.load(f'{DATA}/hair/haireditor/hair.blend',link=False) as (a,b): b.objects=[o for o in (name,name+'_brace') if o in a.objects]
    hair=None
    for o in b.objects:
        bpy.context.collection.objects.link(o); o.parent=body; o.matrix_parent_inverse=body.matrix_world.inverted()
        if o.type=='CURVES': hair=o
    hair.data.surface=body; hair.data.materials.clear(); hair.data.materials.append(mat)
    for k,v in kw.items():
        g,mod,sock=SET[k]
        if g:
            for m in hair.modifiers:
                if m.type=='NODES' and m.node_group.name.startswith('Duplicate'): mod_in(hair,m.name,'Input_2',v)
        else: mod_in(hair,mod,sock,v)
    return hair
def person(p):
    mac=TargetService.get_default_macro_info_dict(); mac.update(p['macro'])
    body=HumanService.create_human(macro_detail_dict=mac); body.name=p['name']
    for t,w in p.get('targets',{}).items():
        f=TargetService.target_full_path(t)
        if f: TargetService.load_target(body,f,weight=w)
        else: print('!! no target',t)
    face_unit(body,**p.get('face',{})); rig=HumanService.add_builtin_rig(body,'default')
    HumanService.set_character_skin(f'{DATA}/skins/{p["skin"]}/{p["skin"]}.mhmat',body,skin_type='ENHANCED_SSS')
    parts={}
    for kind,f in {**p['parts'],**p.get('clothes',{})}.items(): parts[kind]=HumanService.add_mhclo_asset(f'{DATA}/{f}.mhclo',body,asset_type='Clothes' if kind in p.get('clothes',{}) else kind.capitalize(),subdiv_levels=2 if kind in p.get('clothes',{}) else 1)
    s=body.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=2
    return body,parts,rig

def area(loc,to,size,power,col):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cycles(w,h,samples=96):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
    if hasattr(pr,'kernel_optimization_level'): pr.kernel_optimization_level='OFF'   # the per-scene graphics build jams on big scenes; OFF always works
    for d in pr.devices: d.use=(d.type=='METAL')
    c.device='GPU'; c.samples=samples; c.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.cycles_curves.shape='RIBBONS' if hasattr(sc,'cycles_curves') else 'RIBBONS'
def eyes_of(parts):
    e=parts['eyes']; c=[e.matrix_world@v.co for v in e.data.vertices]; return sum(v.z for v in c)/len(c),min(v.y for v in c)
def face_unit(body,**kw):
    for k,w in kw.items(): TargetService.load_target(body,f'{DATA}/targets/faceunits/{k}.target',weight=w)

def hdri(name,strength=1.0,turn=0.0,blur=0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; nt=w.node_tree; n=nt.nodes; n.clear(); o=n.new('ShaderNodeOutputWorld'); b=n.new('ShaderNodeBackground'); e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{HERE}/hdri/{name}.hdr'); c=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=math.radians(turn); b.inputs[1].default_value=strength
    nt.links.new(c.outputs['Generated'],m.inputs[0]); nt.links.new(m.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],b.inputs[0]); nt.links.new(b.outputs[0],o.inputs[0]); return w

def rot(rig,b,axis,deg):
    from mathutils import Matrix
    pb=rig.pose.bones[b]; bpy.context.view_layer.update(); M=rig.matrix_world@pb.matrix; R=Matrix.Rotation(math.radians(deg),4,axis); h=M.to_translation(); pb.matrix=rig.matrix_world.inverted()@Matrix.Translation(h)@R@Matrix.Translation(-h)@M; bpy.context.view_layer.update()
def skin_look(body,**kw):
    d={'Pore strength':.6,'Pore scale':1400.,'Pore detail':4.,'Roughness':.47,'Clearcoat':.08,'SSS strength':.17}; d.update(kw)
    for m in body.data.materials:
        for n in m.node_tree.nodes:
            if n.bl_idname=='ShaderNodeGroup':
                for k,v in d.items():
                    if k in n.inputs: n.inputs[k].default_value=v
def eye_points(parts):
    import numpy as np
    dg=bpy.context.evaluated_depsgraph_get(); o=parts['eyes']; e=o.evaluated_get(dg); me=e.to_mesh(); return np.array([(e.matrix_world@v.co)[:] for v in me.vertices])

def W(rig,b,end='head'):
    bpy.context.view_layer.update(); pb=rig.pose.bones[b]; return rig.matrix_world@(pb.head if end=='head' else pb.tail)
def hand_frame(rig,s):
    w,i,m,p=[W(rig,b+'.'+s) for b in ('finger3-1','finger2-1','finger3-1','finger5-1')]; wr=W(rig,'wrist.'+s); fwd=(m-wr).normalized(); across=(i-p).normalized(); n=fwd.cross(across).normalized(); n=n if n.dot(W(rig,'finger3-3.'+s,'tail')-m)>0 else -n; return wr,fwd,across,n           # n = out of the palm
def curl(rig,s,f=(62,82,45),spread=0,each=None,thumb=None):
    wr,fwd,ac,n=hand_frame(rig,s); ax=fwd.cross(n).normalized()                  # bending turns the finger from forward to the palm
    for k in range(2,6):
        a=(each or {}).get(k,f)
        for j in range(3): rot(rig,f'finger{k}-{j+1}.{s}',ax,a[j])
    for j,(axis,deg) in enumerate(thumb or []):
        d=dict(n=n,ax=ax,f=fwd,a=ac)[axis]; rot(rig,f'finger1-{1+j%3}.{s}',d,deg)
def load_glb(name,parent=None):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser(f'~/Movies/film3d-assets/glb/{name}.glb')); o=[x for x in bpy.data.objects if x not in a]; return o

def skin_tone(body,sat=.8,val=1.0,hue=.5):
    """calm the photo skin: less orange, no red lids"""
    seen=set()
    for m in body.data.materials:
        for g in m.node_tree.nodes:
            if g.bl_idname=='ShaderNodeGroup' and g.node_tree.name not in seen:
                seen.add(g.node_tree.name); nt=g.node_tree
                for t in [n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage' and n.name in ('DiffuseTexture','SssTexture')]:
                    L=[(l.to_socket) for l in t.outputs['Color'].links]
                    if not L: continue
                    h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; h.inputs['Hue'].default_value=hue; nt.links.new(t.outputs['Color'],h.inputs['Color']); [nt.links.new(h.outputs[0],q) for q in L]
