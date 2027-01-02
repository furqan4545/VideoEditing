import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); WHAT=A[3].split(','); OUT=A[4]
S=bpy.context.scene; MP=.40/1080; X=lambda px:(px-540)*MP; Y=lambda py:-(py-960)*MP
bpy.ops.mesh.primitive_plane_add(size=3); pl=bpy.context.object; pl.data.materials.append(tex_mat('tw','wood_table_001',1.6,.72,1.25,.6)); pl.rotation_euler[2]=math.radians(90)
def decal(f,w,h,M,metal=False):
    m=bpy.data.meshes.new('d'); m.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=m.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; mt=bpy.data.materials.new('dm'); nt=mt.node_tree; p=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/'+f); nt.links.new(t.outputs[0],p.inputs['Base Color']); nt.links.new(t.outputs[1],p.inputs['Alpha']); p.inputs['Roughness'].default_value=.6; m.materials.append(mt); o=bpy.data.objects.new('dec',m); lk(o); o.matrix_world=M; return o
def lay(py,rot_):
    k=chefknife(.34); R=Matrix.Translation((X(560),Y(py),k['top']*0+.0062))@Matrix.Rotation(math.radians(-90+rot_),4,'Z'); k.matrix_world=R@Matrix.Scale(k['k'],4); b=k['blade']; return k,R,b
def onblade(k,R,b,f): w=.168; return decal(f,w,w/6,R@Matrix.Translation(((b[0]+b[2])/2-.0015,-.046,k['top']+.0004))@Matrix.Rotation(math.radians(90),4,'Z'))
KA,RA,bA=lay(860,1.5); DN=onblade(KA,RA,bA,'name.png'); KB,RB,bB=lay(330,-2.5); DL=onblade(KB,RB,bB,'logo.png'); red=mat('plastic',Base_Color=(.42,.012,.010),Roughness=.30,Coat_Weight=.4); hb=[x for x in KB.children_recursive if x.type=='MESH' and x.data.materials and x.data.materials[0].name.startswith('kwood')]; [x.data.materials.__setitem__(0,red) for x in hb]
# nine one-cent coins
cm=bpy.data.materials.new('cent'); nt=cm.node_tree; p=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/coinf.png'); h=nt.nodes.new('ShaderNodeTexImage'); h.image=bpy.data.images.load(HERE+'/tex/coin_h.png'); h.image.colorspace_settings.name='Non-Color'; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=.0005; nt.links.new(t.outputs[0],p.inputs['Base Color']); nt.links.new(h.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal']); p.inputs['Metallic'].default_value=.72; p.inputs['Roughness'].default_value=.33
em=mat('rim',Base_Color=(.50,.22,.10),Metallic=.9,Roughness=.3); CR=.01015; rng=random.Random(5); CX,CY=X(540),Y(1130)
for i in range(9):
    gx,gy=i%3-1,i//3-1; a=0 if i==4 else rng.uniform(-26,26); x,y=CX+gx*.0216+(0 if i==4 else rng.uniform(-.0004,.0004)),CY+gy*.0216+(0 if i==4 else rng.uniform(-.0004,.0004)); o=lathe('c',[(0,0),(CR,0),(CR+.00012,.0005),(CR,.0014),(CR-.0002,.00152)],96); o.data.materials.append(em); o.location=(x,y,0)
    m=bpy.data.meshes.new('f'); N=96; m.from_pydata([(CR*math.cos(q),CR*math.sin(q),0) for q in np.linspace(0,2*np.pi,N,endpoint=False)],[],[tuple(range(N))]); uv=m.uv_layers.new(); [setattr(uv.data[l],'uv',(.5+m.vertices[m.loops[l].vertex_index].co.x/CR*.4975,.5+m.vertices[m.loops[l].vertex_index].co.y/CR*.4975)) for l in range(N)]; m.materials.append(cm); f=bpy.data.objects.new('f',m); lk(f); f.location=(x,y,.00155); f.rotation_euler[2]=math.radians(a)
cycles(RW,RH,SP); hdri('brown_photostudio_02',.60,60); area((-.55,.55,.75),(0,0,0),.40,7.5,(1,.95,.88)); area((.7,-.3,.9),(0,0,0),.7,3.2,(.92,.96,1)); area((-.1,-.75,.55),(0,.05,0),.5,2.4,(1,.98,.95))
c=camera((0,0,1.0),(0,0,0),.7,1.0,16); c.rotation_euler=(0,0,0); c.data.type='ORTHO'; c.data.dof.use_dof=False
LV=dict(coins=(.0745*1920/1080,(CX,CY-(960-800)*.0745/1080)),plain=(.7111,(0,0)),name=(.7111,(0,0)),both=(.7111,(0,0)))
q=lambda v:(lambda u:[round(u.x*1080,2),round((1-u.y)*1920,2)])(w2c(S,c,v)); J={}
for w in WHAT:
    c.data.ortho_scale,(x,y)=LV[w]; c.location=(x,y,1.0); [setattr(o,'hide_render',w!='both') for o in [DL]+[z for z in KB.children_recursive]]; DN.hide_render=w in('plain','coins'); bpy.context.view_layer.update(); MW=DN.matrix_world; J[w]=dict(coin=q(Vector((CX,CY,0))),cr=CR/c.data.ortho_scale*1920,tl=q(MW@Vector((-.084,.014,0))),tr=q(MW@Vector((.084,.014,0))),bl=q(MW@Vector((-.084,-.014,0))),ltl=q(DL.matrix_world@Vector((-.084,.014,0))),lbr=q(DL.matrix_world@Vector((.084,-.014,0)))); film(f'{OUT}{w}',[0],lambda f:None,RW,RH,SP,quality=97)
print('BL',json.dumps(J)); json.dump(J,open(HERE+'/out/blade.json','w'))
