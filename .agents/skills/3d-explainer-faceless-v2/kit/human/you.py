import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from person import *; from groom import *; import numpy as np
FX=eval(sys.argv[-3]) if len(sys.argv)>12 else {}
TONE=FX.pop('tone',(.8,.97,.506)); P=dict(name='you',macro=dict(gender=1.0,age=.6,muscle=.6,weight=.56,proportions=.7,height=.6,race=dict(asian=.05,caucasian=.9,african=.05)),skin=FX.pop('skin','toigo_light_skin_male_bronze'),
  face=dict(mouthSmileLeft=.72,mouthSmileRight=.69,cheekSquintLeft=.72,cheekSquintRight=.7,eyeSquintLeft=.14,eyeSquintRight=.14,eyeWideLeft=.34,eyeWideRight=.34,browDownLeft=.1,browDownRight=.1,browOuterUpLeft=.16,browOuterUpRight=.16,mouthDimpleLeft=.35,mouthDimpleRight=.35,**FX),
  parts={'eyes':'eyes/high-poly/high-poly','teeth':'teeth/teeth_base/teeth_base','tongue':'tongue/tongue01/tongue01','eyelashes':'eyelashes/eyelashes01/eyelashes01'},clothes={'shirt':'clothes/male_casualsuit01/male_casualsuit01'})
body,parts,rig=person(P); skin_look(body,**{'SSS strength':.11}); skin_tone(body,TONE[0],TONE[1],TONE[2])
for s,g in (('L',1),('R',-1)): rot(rig,'upperarm01.'+s,'Y',g*40)
rot(rig,'head','Z',4); rot(rig,'head','Y',2.5); rot(rig,'head','X',-2)
nt=parts['eyes'].active_material.node_tree                                       # IRIS: natural brown instead of red
for t in [n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage']:
    L=[l.to_socket for l in t.outputs['Color'].links if l.to_socket.type=='RGBA']; print('IRIS',t.image and t.image.name,len(L))
    if L: h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.535; h.inputs['Saturation'].default_value=.72; h.inputs['Value'].default_value=1.12; nt.links.new(t.outputs['Color'],h.inputs['Color']); [nt.links.new(h.outputs[0],q) for q in L]
ev=eye_points(parts); ez,ey,ex=ev[:,2].mean(),ev[:,1].min(),ev[:,0].mean(); print('EYE',ex,ey,ez)
C=np.array([ex,ey+.1,ez+.02]); hm=hair_mat('hair',.95,.25,rough=.3); bm=hair_mat('beard',.9,.35)
strand(body,'wild_thick_beard',bm,length=.34); moustache(body,hair_mat('mo',.94,.3)); brows(body,ez,ey,hm); sideburn(body,ez,C,bm)
LINE=[(0,.057),(14,.055),(28,.056),(40,.049),(50,.037),(58,.022),(66,.004),(72,-.026),(84,-.034),(90,-.03),(104,-.03),(112,-.035),(130,-.05),(180,-.066)]
W,H,S=[int(a) for a in sys.argv[sys.argv.index('--')+1:][:3]]; which=sys.argv[sys.argv.index('--')+4]; out=sys.argv[sys.argv.index('--')+5]
V=dict(a=dict(comb=(-.45,-.5,.1),lift=.95,top=.04,side=.011,clump=.7),b=dict(comb=(.55,-.25,.2),lift=1.0,top=.046,side=.011,clump=.72,messy=.4),c=dict(comb=(.6,.6,.2),lift=1.15,top=.052,side=.012,clump=.68,messy=.3))
haircut(body,ez,C,hm,LINE,n=110000,rad=.000055,**V[which]); dg=bpy.context.evaluated_depsgraph_get(); SP=np.array([[*(k.co)] for k in body.data.shape_keys.key_blocks[0].data]); MX=np.zeros_like(SP);
base=SP.copy()
for kb in body.data.shape_keys.key_blocks[1:]:
    if kb.value: a=np.empty(len(SP)*3); kb.data.foreach_get('co',a); base+=(a.reshape(-1,3)-SP)*kb.value
dark_scalp(body,base,ez,C,LINE);  cycles(W,H,S); sc=bpy.context.scene
hdri('carpentry_shop_02',1.0,float(sys.argv[-1]))
T=(0,ey,ez-.05); area((-1.1,ey-.8,ez+.45),T,1.2,15,(1,.95,.88)); area((1.3,ey-.6,ez+.1),T,1.4,3.5,(.86,.92,1)); area((.5,ey+1.2,ez+.75),T,.9,13,(1,.92,.82))
cam=bpy.data.cameras.new('c'); cam.lens=float(sys.argv[-2]); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(.16,ey-1.35,ez+.0); co.rotation_euler=(Vector((0,ey+.05,ez-.075))-co.location).to_track_quat('-Z','Y').to_euler(); sc.camera=co
sc.render.filepath=f'{HERE}/out/{out}.png'; bpy.ops.render.render(write_still=True); print('DONE',out); bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/out/{out}.blend')
