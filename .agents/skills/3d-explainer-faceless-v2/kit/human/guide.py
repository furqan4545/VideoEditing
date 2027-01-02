"""the red guide of 1900 on a restaurant table in the evening, our bottle next to it"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from pg_kit import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; S=bpy.context.scene; K=2300; D=1.30; CH=.24; HY=631   # K = pixels per metre where book and label stand, HY = eye level in the picture
# --- the table cloth: fine weave, soft waves, two ironed folds
n=420; X=np.linspace(-1.3,1.3,n); Y=np.linspace(-1.02,1.05,n); XX,YY=np.meshgrid(X,Y); rng=np.random.default_rng(3); Z=sum(a*np.sin(XX*f*math.cos(t)+YY*f*math.sin(t)+p) for a,f,t,p in [(.0017/(1+i*.22),9+i*5.5,rng.uniform(0,6.3),rng.uniform(0,6.3)) for i in range(11)]); Z-=.0062; Z*=1; Z=np.minimum(Z,-.0004); Z+=.0022*np.exp(-((XX-.262-.004*np.sin(YY*6))/.0035)**2)+.0015*np.exp(-((YY+.335-.003*np.sin(XX*5))/.0035)**2); Z=np.minimum(Z,np.where((np.abs(YY)<.06)&(np.abs(XX)<.2),-.0003,1))
m=bpy.data.meshes.new('cloth'); m.from_pydata(np.stack([XX,YY,Z],-1).reshape(-1,3).tolist(),[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]); [setattr(f,'use_smooth',True) for f in m.polygons]; cl=bpy.data.objects.new('cloth',m); lk(cl)
def linen(name,col,sc=1500,bump=.35):
    m=mat(name,Base_Color=col,Roughness=.92,Sheen_Weight=.25,Specular_IOR_Level=.2); nt=m.node_tree; N,L=nt.nodes.new,nt.links.new; p=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); w=[]
    for ax in 'XY': q=N('ShaderNodeTexWave'); q.bands_direction=ax; q.inputs['Scale'].default_value=sc/6.28*.5; q.inputs['Distortion'].default_value=1.2; q.inputs['Detail'].default_value=1; L(tc.outputs['Object'],q.inputs[0]); w.append(q)
    a=N('ShaderNodeMath'); a.operation='MAXIMUM'; L(w[0].outputs[1],a.inputs[0]); L(w[1].outputs[1],a.inputs[1]); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.0003; L(a.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
m.materials.append(linen('cloth',(.80,.79,.77)))
# --- the book: the real cover of 1900, cut out along its own worn edge
q=json.load(open(HERE+'/tex/pg_cover.json')); BW=430/K; k=BW/q['w']; BH=q['h']*k; BX=(430-540)/K; bm=bmesh.new(); ymax=max(p[1] for p in q['p']); P=[(BX+(x-q['w']/2)*k,(ymax-y)*k) for x,y in q['p']]
fr=[bm.verts.new((x,0,z)) for x,z in P]; bk=[bm.verts.new((x,.0026,z)) for x,z in P]; f0=bm.faces.new(fr); sd=[bm.faces.new((fr[i],fr[(i+1)%len(P)],bk[(i+1)%len(P)],bk[i])) for i in range(len(P))]; bm.faces.new(bk[::-1]); uv=bm.loops.layers.uv.new(); 
for f in bm.faces:
    for l in f.loops: l[uv].uv=((l.vert.co.x-BX)/k/q['w']+.5,1-(ymax-l.vert.co.z/k)/q['h'])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('cover'); bm.to_mesh(me); bm.free(); cv=bpy.data.objects.new('cover',me); lk(cv); cm=image_mat('cover','pg_cover.png',.74,Specular_IOR_Level=.3); nt=cm.node_tree; p=nt.nodes['Principled BSDF']; t=[x for x in nt.nodes if x.bl_idname=='ShaderNodeTexImage'][0]; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.0004; nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal']); me.materials.append(cm)
red=mat('red',Base_Color=(.52,.022,.018),Roughness=.8); pg=mat('pages',Base_Color=(.80,.70,.50),Roughness=.95); x0,x1=BX-BW/2,BX+BW/2; box('pages',(x0+.004,.0026,.003),(x1-.005,.030,BH-.006),pg,.001); box('back',(x0+.002,.030,.0),(x1-.002,.0326,BH-.004),red,.001); box('spine',(x0+.0015,.002,.001),(x0+.0045,.031,BH-.004),red,.001)
# --- the bottle, label to the camera
LX=(800-540)/K; bo=bottle(); bo.matrix_world=Matrix.Translation((LX,.0385,0))@Matrix.Rotation(-math.atan(LX/(D+.0385)),4,'Z')
# --- napkin, fork and knife in front
nm=linen('nap',(.20,.215,.20),1900,.5)
def slab(w,d,z,h,seed):
    a,b=90,40; r=np.random.default_rng(seed); ph=r.uniform(0,6.3,6); V=[]; e=lambda t: (1-min(1,max(0,(abs(t)-.94)/.06))**2)**.5
    for s in (1,-1):
        for j in range(b+1):
            for i in range(a+1): u,v=i/a*2-1,j/b*2-1; th=h*.5*min(e(u),e(v)); wv=.0007*math.sin(u*5+ph[0]+v*2)+.0005*math.sin(v*7+ph[1]+u*3); V.append((u*w/2+.0012*math.sin(v*4+ph[2]),v*d/2+.0012*math.sin(u*5+ph[3]),z+h*.5+s*th+wv))
    N_=(a+1)*(b+1); F=[(j*(a+1)+i,j*(a+1)+i+1,(j+1)*(a+1)+i+1,(j+1)*(a+1)+i) for j in range(b) for i in range(a)]; F=F+[tuple(N_+x for x in f[::-1]) for f in F]; m=bpy.data.meshes.new('nap'); m.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in m.polygons]; m.materials.append(nm); o=bpy.data.objects.new('nap',m); lk(o); return o
NM=Matrix.Translation((-.030,-.190,.0))@Matrix.Rotation(math.radians(-5),4,'Z')
for i,(w,d) in enumerate(((.300,.128),(.297,.125),(.298,.1235),(.294,.121))): o=slab(w,d,.0006+.0027*i,.0029,i); o.matrix_world=NM@Matrix.Translation((.0012*i,.0016*i,0))
sv=silver(); ZN=.0125
fk=fork(sv); fk.matrix_world=NM@Matrix.Translation((-.004,.026,ZN))@Matrix.Rotation(math.radians(182),4,'Z')@Matrix.Scale(1.06,4); kn=tknife(sv); kn.matrix_world=NM@Matrix.Translation((-.004,-.024,ZN))@Matrix.Rotation(math.radians(180),4,'Z')@Matrix.Scale(1.10,4)
# --- two candles further back, the room behind
can=load_ph('brass_candleholders'); bpy.context.view_layer.update(); keep=[o for o in can.children_recursive if o.type=='MESH']; small=min(keep,key=lambda o:o.dimensions.x*o.dimensions.y*o.dimensions.z); [bpy.data.objects.remove(o) for o in keep if o is not small]; M0=small.matrix_world.copy(); small.parent=None; bb=np.array([(M0@Vector(c))[:] for c in small.bound_box]); lo,hi=bb.min(0),bb.max(0)
def flame(at):
    o=lathe('flame',spl([(.0005,0),(.0046,.006),(.0058,.014),(.0034,.028),(.0006,.044)],8).tolist(),24); m=bpy.data.materials.new('fl'); nt=m.node_tree; nt.nodes.clear(); q=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.50,.15,1); e.inputs[1].default_value=34; nt.links.new(e.outputs[0],q.inputs[0]); o.data.materials.append(m); o.location=at; l=bpy.data.lights.new('cl','POINT'); l.energy=.9; l.color=(1,.60,.28); l.shadow_soft_size=.02; x=bpy.data.objects.new('cl',l); lk(x); x.location=Vector(at)+Vector((0,-.01,.03))
for i,(x,y,h) in enumerate(((-.315,.50,.235),(.300,.62,.215))):
    o=small if i==0 else small.copy(); 
    if i: lk(o)
    s=h/(hi[2]-lo[2]); o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Scale(s,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))@M0; flame((x,y,h-.003))
bd=4.0; kb=K*D/(bd+D); ex=1.16; w=1080*ex/kb/2; zt=CH+(HY+40)/kb; zb=zt-2*w; m=bpy.data.meshes.new('bg'); m.from_pydata([(-w,bd,zb),(w,bd,zb),(w,bd,zt),(-w,bd,zt)],[],[(0,1,2,3)]); u=m.uv_layers.new(); [setattr(u.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))]; bg=bpy.data.objects.new('bg',m); lk(bg); M=bpy.data.materials.new('bg'); nt=M.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/pg_bokeh.hdr'); e.inputs[1].default_value=.30; nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o_.inputs[0]); m.materials.append(M); [setattr(bg,'visible_'+v,False) for v in ('diffuse','glossy','transmission','shadow')]
cycles(RW,RH,SP); hdri('warm_restaurant_night',.13,150); area((-.95,-.80,.62),(-.02,-.02,.12),.34,5.4,(1,.945,.87)); area((.85,-.55,.55),(.1,0,.14),.24,1.5,(1,.88,.74)); area((.25,.95,.80),(0,0,.1),.4,4.6,(1,.80,.58))
c=camera((0,-D,CH),(0,0,CH),1920/K,D,4.0); c.data.shift_y=-(960-HY)/1920; bpy.context.view_layer.update()
pj=lambda v:(lambda a:[round(a.x*1080,1),round((1-a.y)*1920,1)])(w2c(S,c,Vector(v))); cp=lambda x,y:pj((BX+(x-q['w']/2)*k,0,(ymax-y)*k)); xs=[p[0] for p in P]; zs=[p[1] for p in P]; a,b_=pj((min(xs),0,max(zs))),pj((max(xs),0,min(zs))); r0,r1=cp(460-125,1660-225),cp(460+125,1660+225); lb=[o for o in bo.children if o.name.startswith('label')][0]; lp=np.array([pj(lb.matrix_world@v.co) for v in lb.data.vertices])
J=dict(cover=a+b_,red=[round((r0[0]+r1[0])/2,1),round((r0[1]+r1[1])/2,1),round((r1[0]-r0[0])/2,1),round((r1[1]-r0[1])/2,1)],label=[round(float(v),1) for v in (*lp.min(0),*lp.max(0))]); json.dump(J,open(HERE+'/out/guide.json','w')); print('PX',J); film(OUT,[0],lambda f:None,RW,RH,SP,quality=97)
