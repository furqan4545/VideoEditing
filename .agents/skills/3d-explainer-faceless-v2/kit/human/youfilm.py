import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from person import *; from anim import *
A=sys.argv[sys.argv.index('--')+1:]; OUT,W_,SP=A[0],int(A[1]),int(A[2]); FR=eval(A[3]) if len(A)>3 else range(102)
bpy.ops.wm.open_mainfile(filepath=HERE+'/out/still_you.blend'); cycles(W_,W_,SP); S=bpy.context.scene
body=bpy.data.objects['you']; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; lash=[o for o in bpy.data.objects if 'eyelash' in o.name.lower()][0]; print('BONES',[b.name for b in rig.pose.bones if 'eye' in b.name or 'jaw' in b.name]); kb=body.data.shape_keys.key_blocks; KN={k.name.split('.')[0]:k.name for k in kb}; print('KEYS',[k for k in KN if k.startswith(('eye','mouth','brow','cheek'))])
for k in ('eyeBlinkLeft','eyeBlinkRight'):
    if k not in KN: TargetService.load_target(body,f'{DATA}/targets/faceunits/{k}.target',weight=0.0)
kb=body.data.shape_keys.key_blocks; KN={k.name.split('.')[0]:k.name for k in kb}
V=lambda k:kb[KN[k]]; base={k:V(k).value for k in KN if k[0].islower() and k.startswith(('eye','mouth','brow','cheek'))}
hair=Hair(body,rig,[bpy.data.objects[n] for n in ('haircut','brows','moustache','sideburn')]); lids=Lids(body,lash,[KN[k] for k in base])
B0={b:rig.pose.bones[b].matrix_basis.copy() for b in ('head','neck02','spine02','eye.L','eye.R') if b in rig.pose.bones}
cam=S.camera; cam.data.lens=float(A[4]) if len(A)>4 else 118; cam.data.dof.use_dof=False
# frame the face in the middle of the circle
H=rig.matrix_world@rig.pose.bones['head'].head; ev=ev_verts([o for o in bpy.data.objects if 'high-poly' in o.name or 'eyes' in o.name.lower()][0]); ez,ey=ev[:,2].mean(),ev[:,1].min(); aim=Vector((0,ey+.05,ez-.022)); cam.location=(.03,ey-1.35,ez+.01); cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
bump=lambda p,c,w: math.exp(-(((p-c+.5)%1-.5)/w)**2)
def step(f):
    p=f/102; tau=2*math.pi
    for b,m in B0.items(): rig.pose.bones[b].matrix_basis=m
    yaw=5.6*math.sin(tau*p+2.6); pitch=1.5*math.sin(2*tau*p+.4)-1.6*bump(p,.58,.10); roll=1.9*math.sin(tau*p+.9)
    rot(rig,'spine02','Z',yaw*.22); rot(rig,'neck02','Z',yaw*.35); rot(rig,'head','Z',yaw*.55-3.0); rot(rig,'head','X',pitch); rot(rig,'head','Y',roll)
    for e in ('eye.L','eye.R'):
        if e in B0: rot(rig,e,'Z',-(yaw*.9-3.0)+1.2); rot(rig,e,'X',-pitch*.9)
    bl=max(min(1,1.25*bump(p,c,.0165)) for c in (.235,.83)); joy=bump(p,.58,.17)
    for k,v in base.items(): V(k).value=v
    for s in ('Left','Right'):
        V('eyeBlink'+s).value=min(1,bl*1.0); V('mouthSmile'+s).value=base['mouthSmile'+s]*(.86+.06*math.sin(tau*p))+.24*joy; V('cheekSquint'+s).value=base['cheekSquint'+s]*.9+.28*joy; V('browOuterUp'+s).value=base['browOuterUp'+s]+.3*joy; V('eyeWide'+s).value=base['eyeWide'+s]*(1-bl)
    bpy.context.view_layer.update(); lids.update(); hair.update()
film(OUT,FR,step,W_,W_,SP)
