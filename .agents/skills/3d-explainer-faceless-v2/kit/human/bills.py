import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]
S=bpy.context.scene; BW=.285; BH=BW*1275/3000                                    # the picture is .36 m wide, so a bill fills most of it
tm=tex_mat('tw','wood_table_001',1.6,.72,1.25,.6); bpy.ops.mesh.primitive_plane_add(size=3); pl=bpy.context.object; pl.data.materials.append(tm); pl.rotation_euler[2]=math.radians(90)
bm_=image_mat('bill','bill.png',.78); nt=bm_.node_tree; p=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; n.inputs['Detail'].default_value=4; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.16; b.inputs['Distance'].default_value=.0004; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs[0]); nt.links.new(n.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
def bill(x,y,rot_,z,seed):
    """flat in the middle where the face is, a little wave and lifted corners outside"""
    nx,ny=96,42; V=[]; r=np.random.default_rng(seed); ph=r.random(4)*6
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx-.5,j/ny-.5; e=max(0,abs(u)-.16)/.34; h=.0016*e*e*(1+math.sin(u*9+ph[0]))+.0105*(max(0,abs(u)-.30)/.2)**2.2*(.55+.45*math.sin(ph[1]+np.sign(u)*1.4+v*3))*(.4+1.2*abs(v)); V.append((u*BW,v*BH,h))
    m=bpy.data.meshes.new('bill'); m.from_pydata(V,[],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]); uv=m.uv_layers.new()
    for l in m.loops: k=l.vertex_index; uv.data[l.index].uv=((k%(nx+1))/nx,(k//(nx+1))/ny)
    [setattr(f,'use_smooth',True) for f in m.polygons]; m.materials.append(bm_); o=bpy.data.objects.new('bill',m); lk(o); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.00018; o.location=(x,y,z); o.rotation_euler[2]=math.radians(rot_); return o
B=[bill(-.004,.0865,3.2,.0006,3),bill(.006,-.0455,-2.6,.0006,8)]
# the empty bottle and the cork, the morning after
bo=bottle(); bo.matrix_world=Matrix.Translation((.165,.212,.0385))@Matrix.Rotation(math.radians(-94),4,'Z')@Matrix.Rotation(math.radians(90),4,'X')@Matrix.Rotation(math.radians(8),4,'Z') if False else Matrix.Translation((.200,.232,.0385))@Matrix.Rotation(math.radians(4),4,'Z')@Matrix.Rotation(math.radians(-90),4,'Y')@Matrix.Rotation(math.radians(90),4,'Z')
ck=lathe('cork',[(0,0),(.0108,0),(.0114,.002),(.0113,.040),(.0106,.043),(0,.043)],40); cm=mat('cork',Base_Color=(.48,.29,.14),Roughness=.95); ck.data.materials.append(cm); nn=cm.node_tree.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=260; rr=cm.node_tree.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color=(.14,.05,.02,1); rr.color_ramp.elements[0].position=.38; rr.color_ramp.elements[1].color=(.52,.33,.17,1); rr.color_ramp.elements[1].position=.5; cm.node_tree.links.new(nn.outputs[0],rr.inputs[0]); cm.node_tree.links.new(rr.outputs[0],cm.node_tree.nodes['Principled BSDF'].inputs['Base Color']); ck.matrix_world=Matrix.Translation((.088,-.222,.0114))@Matrix.Rotation(math.radians(35),4,'Z')@Matrix.Rotation(math.radians(90),4,'Y')
cycles(RW,RH,SP); hdri('brown_photostudio_02',.55,60); area((-.55,.55,.75),(0,0,0),.35,7.5,(1,.95,.88)); area((.7,-.3,.9),(0,0,0),.7,3,(.92,.96,1))
c=camera((0,0,1.6),(0,0,0),.64,1.6,16); c.rotation_euler=(0,0,0); bpy.context.view_layer.update(); R=[]
for o in B:
    px=lambda u,v:(lambda q:[round(q.x*1080,2),round((1-q.y)*1920,2)])(w2c(S,c,o.matrix_world@Vector((u*BW,v*BH,.0003)))); R.append(dict(c=px(0,.0063),x=px(.1,.0063),y=px(0,.0063-.30196)))
print('OVAL',json.dumps(R)); json.dump(R,open(HERE+'/out/oval.json','w')); film(OUT,[0],lambda f:None,RW,RH,SP,quality=97)
