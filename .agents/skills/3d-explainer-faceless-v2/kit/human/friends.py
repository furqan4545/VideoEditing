import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; import cast
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=47.50; FT=lambda f:T0+f/30
S=bpy.context.scene; _k=open(HERE+'/kitchen_final.py').read(); exec(_k[_k.index('def kitchen_set'):_k.index('kitchen_set()\n# ')]); kitchen_set(); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('measuring_tape')]]
# ---------- her two friends, the same as in the megaphone scene
cast.SPEC['B']=dict(macro=dict(gender=1.0,age=.5,muscle=.6,weight=.5,proportions=.75,height=.47,race=dict(asian=.0,caucasian=.05,african=.95)),skin='young_african_male',tone=(.95,1.05,.5),face=SM(.66),clothes={'top':C_('toigo_fisherman_sweater'),'legs':C_('male_casualsuit04')})
cast.SPEC['C']=dict(macro=dict(gender=1.0,age=.86,muscle=.45,weight=.58,proportions=.6,height=.52,race=dict(asian=.05,caucasian=.95,african=.0)),skin='old_caucasian_male',tone=(.86,1.0,.503),face=SM(.66),clothes={'top':C_('male_casualsuit01'),'specs':C_('frankyaye_glasses_library_male')})
h_=O.get('h',1); nh=lambda a:int(a*h_)
def friend(k,**kw):
    a=Actor(k,(0,0),0,hairs=h_); ev=eye_points(a.parts); ez,ey,ex=ev[:,2].mean(),ev[:,1].min(),ev[:,0].mean(); CC=np.array([ex,ey+.1,ez+.02]); b=a.body
    if k=='B': m=hair_mat('hb',1.0,.1,rough=.35); a.hs+=[haircut(b,ez,CC,m,MH,n=nh(90000),comb=(.1,-.2,.3),lift=1.5,top=.013,side=.005,clump=.35,messy=.7,locks=40),brows(b,ez,ey,m,n=1500),sideburn(b,ez,CC,m,n=1500,L=.004),moustache(b,m,n=1700,L=.0045)]; paint(a.parts['top'],(.80,.43,.05),1.7,.80); a.parts['top'].modifiers['room'].strength=.0085
    if k=='C': m=hair_mat('hc',.10,.1,rough=.34,rand=.5); hn=[x for x in m.node_tree.nodes if x.bl_idname=='ShaderNodeBsdfHairPrincipled'][0]; hn.parametrization='COLOR'; hn.inputs['Color'].default_value=(.40,.42,.45,1); a.hs+=[haircut(b,ez,CC,m,OH,n=nh(62000),comb=(.7,.45,.05),lift=.55,top=.045,side=.013,clump=.6,messy=.2,part=-.02),brows(b,ez,ey,m,n=1300,L=.0105),moustache(b,m,n=3000,L=.0085)]; strand(b,'wild_thick_beard',m,length=.26)
    return a
W_=Actor('W',(0,0),0,hairs=h_); B_=friend('B'); C__=friend('C'); ALL=[W_,B_,C__]
W_.hand('R','phone',(O.get('c1',-2),O.get('c2',3),3),thumb=O.get('th',[('n',22)]),kind='palm')
W_.hand('L','rest',(24,30,16),thumb=[('f',0)],kind='palm')
# ---------- the phone: a dark glass slab in a thin metal frame; its front looks to -y
PW,PH,PT,PR,BZ=.091,.183,.0082,.0155,.0031
def rrect(w,h,r,n=14): return [(sx*(w/2-r)+r*math.cos(a0+i/n*math.pi/2),sz*(h/2-r)+r*math.sin(a0+i/n*math.pi/2)) for sx,sz,a0 in ((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi)) for i in range(n+1)]
def slab(name,w,h,r,rows,mt,cap=(1,1)):                                          # rows: (y, how far the outline goes in)
    V=[];n=0
    for y,i in rows: q=rrect(w-2*i,h-2*i,max(r-i,.0005)); n=len(q); V+=[(x,y,z) for x,z in q]
    F=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(rows)-1) for j in range(n)]; side=len(F); F+=([tuple(range(n))] if cap[0] else [])+([tuple(range((len(rows)-1)*n,len(rows)*n))] if cap[1] else []); me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); [setattr(f,'use_smooth',i<side) for i,f in enumerate(me.polygons)]; o=bpy.data.objects.new(name,me); lk(o); me.materials.append(mt); return o
import bmesh
met=mat('frame',Base_Color=(.17,.165,.16),Metallic=1.0,Roughness=.28); blk=mat('bezel',Base_Color=(.004,.004,.005),Roughness=.22); bck=mat('back',Base_Color=(.05,.055,.06),Roughness=.45)
scr=bpy.data.materials.new('screen'); nt=scr.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.02,.02,.02,1); e.inputs[1].default_value=1; q=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],q.inputs[0])
h2=PT/2; PHN=bpy.data.objects.new('phone',None); lk(PHN)
for o in (slab('ring',PW,PH,PR,[(-h2+.0004,.0016),(-h2,.0010),(-h2+.0003,.0004),(-h2+.0012,0),(h2-.0012,0),(h2-.0003,.0004),(h2,.0012)],met,(0,0)),slab('glass',PW-.0022,PH-.0022,PR-.0011,[(-h2+.0006,.0),(-h2+.00015,.0004)],blk,(0,1)),slab('scr',PW-2*BZ,PH-2*BZ,PR-BZ,[(-h2+.0002,0),(-h2+.00005,0)],scr,(0,1)),slab('bk',PW-.0020,PH-.0020,PR-.001,[(h2-.0006,0),(h2,.0005)],bck,(0,1)),box('btn',(PW/2-.0004,-.0016,.020),(PW/2+.0006,.0016,.043),met,.0004),box('btn2',(-PW/2-.0006,-.0016,.034),(-PW/2+.0004,.0016,.046),met,.0004),box('btn3',(-PW/2-.0006,-.0016,.018),(-PW/2+.0004,.0016,.030),met,.0004)): o.parent=PHN
# ---------- where everybody is: her eyes are the anchor, the camera stands straight in front of her, level, so the phone is a clean upright rectangle
F_=2040.0; E0=Vector((0,0,1.50)); CD=1.12; EY_=525; CAMP=Vector((0,-CD,E0.z-.05)); HY=EY_+F_*.05/CD; PX=lambda v:(540+F_*(v.x-CAMP.x)/(v.y-CAMP.y),HY+F_*(CAMP.z-v.z)/(v.y-CAMP.y))
PD=.74; P0=Vector((0,CAMP.y+PD,CAMP.z-(1005-HY)*PD/F_)); phM=lambda t: Matrix.Translation(P0+Vector((.0006*math.sin(t*1.3),.0015*math.sin(t*.9),.0007*math.sin(t*1.9+1))))
at=lambda px,py,d: Vector(((px-540)*d/F_,CAMP.y+d,CAMP.z-(py-HY)*d/F_))
WANT=dict(W=E0,B=at(O.get('bx',210),O.get('by',492),1.33),C=at(O.get('cx',866),O.get('cy',476),1.34)); US=CAMP+Vector((0,0,.0))
LOOKP=lambda t: phM(t).to_translation()+Vector((0,0,.05)); ev_=lambda a: a.head_world()@a.eye_l
def wom(t):
    a=W_; a.start(); u=ss(t,48.0,48.35)*(1-ss(t,48.75,49.05)); rot(a.rig,'spine02','Y',.7*math.sin(t*1.45+1)); rot(a.rig,'spine03','Z',O.get('wz',20)+.8*math.sin(t*1.2+2)); rot(a.rig,'spine03','X',3.5); rot(a.rig,'clavicle.R','Z',O.get('cl',14)); a.fingers('L','rest')
    a.look(US.lerp(WANT['C']+Vector((-.02,-.02,0)),0).lerp(LOOKP(t)+Vector((.10,0,.06)),u*.75),.84,roll=2.5+1.8*math.sin(t*1.25),body=0)
def arm(t):
    a=W_; M=phM(t); a.fingers('R','phone'); a.reach('R',('phone',hframe(M@Vector((O.get('hx',.014),h2+O.get('hy',.012),O.get('hz',-.055))),(O.get('fx',-.30),O.get('fy',.05),1),(1,0,O.get('fx',-.30)*-1))),(-.75,.25,-1))
def guy(a,t,s,ph,t1):                                                            # s: +1 stands left and leans to the right
    a.start(); g=ss(t,t1,t1+.42); nod=ss(t,t1+.35,t1+.6); rot(a.rig,'spine02','Y',s*5+.8*math.sin(t*1.3+ph)); rot(a.rig,'spine03','Y',s*(6+1.0*g)); rot(a.rig,'spine03','X',6); rot(a.rig,'spine03','Z',-s*6+.8*math.sin(t*1.1+ph))
    rot(a.rig,'upperarm01.'+('L' if s>0 else 'R'),'Y',-s*24); rot(a.rig,'upperarm01.'+('L' if s>0 else 'R'),'X',27)                     # the arm on her side goes behind her back
    a.look((LOOKP(t)).lerp(US,g),.80,roll=s*(-1.5)+1.8*math.sin(t*1.2+ph),body=0); d=3.6*math.sin((t-t1)*2*math.pi*1.55)*nod; rot(a.rig,'head','X',d); rot(a.rig,'neck02','X',d*.4); rot(a.rig,'eye.L','X',-d*1.3); rot(a.rig,'eye.R','X',-d*1.3)
PO={'W':wom,'B':lambda t:guy(B_,t,1,.4,48.80),'C':lambda t:guy(C__,t,-1,2.1,49.00)}
un=hide_all()
for a in ALL:                                                                    # move each of them so that the eyes are where the picture wants them
    for _ in range(2): PO[a.k](FT(36)); bpy.context.view_layer.update(); a.at=Matrix.Translation(WANT[a.k]-ev_(a))@a.at
    print('PX place',a.k,[round(v,3) for v in a.at.to_translation()],'phone',[round(v,3) for v in P0])
for f in FR:
    t=FT(f); [PO[a.k](t) for a in ALL]; arm(t); [a.save(f) for a in ALL]
un(); [a.ready(FR) for a in ALL]
for f in FR: keyobj(PHN,f,phM(FT(f)))
# ---------- light and camera
cycles(RW,RH,SP); hdri('brown_photostudio_02',.55,0); area((-1.6,-2.3,2.4),(0,0,1.45),1.5,50,(1,.95,.88)); area((1.8,-1.9,2.0),(0,0,1.4),1.4,22,(1,.96,.92)); area((.9,1.3,2.3),(0,.1,1.55),.7,28,(1,.92,.80)); area((-.8,1.2,2.5),(-.1,.15,1.55),.7,11,(1,.92,.80)); area((0,-1.5,.95),(0,0,1.45),.8,5.5,(1,.97,.93))
c=camera(CAMP,CAMP+Vector((0,1,0)),1920/F_*1.0,1.0,O.get('fs',7.0),1.0); c.data.shift_y=(HY-960)/1920
def step(f):
    S.frame_set(f); t=FT(f); S.render.use_motion_blur=False; y=ss(t,49.05,49.5); W_.expr(t,(47.95,49.10,50.15),mouthSmile=.06+.14*y,cheekSquint=.12+.18*y,eyeWide=-.18); B_.expr(t,(48.78,49.95),mouthSmile=.14+.26*y,cheekSquint=.10+.30*y,eyeWide=-.15,browInnerUp=.15*y); C__.expr(t,(48.2,49.02,50.1),mouthSmile=.12+.22*y,cheekSquint=.08+.22*y,eyeWide=-.15,browInnerUp=.15*y); bpy.context.view_layer.update(); [a.follow() for a in ALL]
if O.get('track'):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    R={}; S.render.resolution_x,S.render.resolution_y=1080,1920; sw,sh=PW/2-BZ,PH/2-BZ
    for f in FR:
        S.frame_set(f); bpy.context.view_layer.update(); M=PHN.matrix_world; px=lambda v:(lambda q:(q.x*1080,(1-q.y)*1920))(w2c(S,c,M@v)); a,b=px(Vector((-sw,-h2,sh))),px(Vector((sw,-h2,-sh))); R[f]=dict(screen=[round(v,2) for v in (*a,*b)],r=round((PR-BZ)*(b[0]-a[0])/(2*sw),2))
    json.dump(R,open(HERE+'/out/friends.json','w')); print('PX',len(R),R[FR[0]],R[FR[-1]])
else:
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
