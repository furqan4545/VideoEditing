"""the tap breaks: W behind the island, water everywhere, her eyes go to the knife on the wall. Film time 42.40 - 47.80"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; FR=list(eval(A[4])); O=eval(A[5]) if len(A)>5 else {}; T0=42.40; FT=lambda f:T0+f/30
S=bpy.context.scene; V3=Vector; TZ=.9405; mixM=lambda A_,B_,u: Matrix.LocRotScale(A_.to_translation().lerp(B_.to_translation(),u),A_.to_quaternion().slerp(B_.to_quaternion(),u),(1,1,1)); bp=lambda t,c,w: math.exp(-((t-c)/w)**2)
_k=open(HERE+'/kitchen_final.py').read(); exec(_k[_k.index('def kitchen_set'):_k.index('kitchen_set()\n# ')]); kitchen_set(); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('measuring_tape')]]
BR=[-.17,-.36,1.118]                                                              # where the tap breaks
# ---------- sink: a hole in the worktop, a steel basin under it
SX0,SX1,SY0,SY1=-.115,.245,-.625,-.305
def rrect(x0,x1,y0,y1,r,n=8): return [(cx+r*math.cos(a),cy+r*math.sin(a)) for cx,cy,a0 in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)) for a in [math.radians(a0+90*i/n) for i in range(n+1)]]
def prism(name,P,z0,z1,top=True,bot=True):
    n=len(P); m=bpy.data.meshes.new(name); m.from_pydata([(x,y,z) for z in (z0,z1) for x,y in P],[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+([tuple(range(n,2*n))] if top else [])+([tuple(range(n))[::-1]] if bot else [])); o=bpy.data.objects.new(name,m); lk(o); return o
cut=prism('cut',rrect(SX0,SX1,SY0,SY1,.03),.60,1.0); cut.hide_render=True; cut.hide_viewport=True; cut.display_type='WIRE'
for n in ('itop','icar'): m=bpy.data.objects[n].modifiers.new('sink','BOOLEAN'); m.operation='DIFFERENCE'; m.object=cut; m.solver='EXACT'
steel2=mat('sinksteel',Base_Color=(.62,.63,.64),Metallic=1.0,Roughness=.28); ba=prism('basin',rrect(SX0+.0015,SX1-.0015,SY0+.0015,SY1-.0015,.029),.72,.9005,top=False); ba.data.materials.append(steel2); q=ba.modifiers.new('s','SOLIDIFY'); q.thickness=.001; q.offset=-1
# ---------- the tap: brass, the spout sits loose on the body after it breaks
brass=mat('tapbrass',Base_Color=(.74,.47,.17),Metallic=1.0,Roughness=.17); dark=mat('tapdark',Base_Color=(.03,.03,.03),Roughness=.4)
bd=lathe('tapbody',spl([(.031,0),(.031,.004),(.029,.007),(.0225,.010),(.0215,.016),(.0215,.10),(.0215,.158)],6).tolist()+[(.0235,.160),(.0235,.171),(.0222,.173),(.016,.174),(.015,.168),(0,.168)],64); bd.data.materials.append(brass); bd.location=(BR[0],BR[1],TZ)
def tube(name,P,R,mt,seg=28):
    P=np.array(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.array((0,1.,0)); N_=np.cross(B,T); N_/=np.linalg.norm(N_,axis=1)[:,None]; B=np.cross(T,N_); a=np.linspace(0,2*np.pi,seg,endpoint=False); V=(P[:,None]+np.array(R)[:,None,None]*(np.cos(a)[None,:,None]*N_[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3); n=len(P); F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]+[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))]
    m=bpy.data.meshes.new(name); m.from_pydata(V.tolist(),[],F); m.update(); [setattr(f,'use_smooth',len(f.vertices)==4) for f in m.polygons]; o=bpy.data.objects.new(name,m); lk(o); m.materials.append(mt); return o
SR=.082; ST=.165; arc=[(0,0,z) for z in np.linspace(.0,ST,8)]+[(SR-SR*math.cos(a),0,ST+SR*math.sin(a)) for a in np.linspace(.08,math.pi,30)]+[(2*SR,0,ST-z) for z in np.linspace(.008,.05,5)]
rr=[.0128]*len(arc); rr[-3:]=[.0155]*3; rr[-4]=.0155; sp=tube('spout',arc,rr,brass); cl=lathe('collar',[(.0128,.0),(.0190,.0),(.0200,.002),(.0200,.014),(.0185,.017),(.0128,.018)],48); cl.data.materials.append(brass)
GN=bpy.data.objects.new('GN',None); lk(GN); sp.parent=GN; cl.parent=GN
lv=tube('lever',[(0,0,0),(-.02,0,0),(-.034,0,.001),(-.05,0,.012),(-.075,0,.034),(-.094,0,.052)],[.011,.011,.010,.0062,.0055,.0062],brass,20); lv.location=(BR[0]-.014,BR[1],TZ+.085)
def gooseM(t):
    u=ss(t,42.86,42.98); hold=ss(t,43.95,44.25); j=u*(1-.55*hold); up=.016*u*(1+.5*bp(t,43.0,.08))*(1-.35*hold); an=j*(-9+1.4*math.sin(t*41)+.9*math.sin(t*67+1))-5*bp(t,43.0,.09); tw=j*(4+2*math.sin(t*29)); return Matrix.Translation(V3(BR)+V3((0,0,up)))@Matrix.Rotation(math.radians(an),4,'Y')@Matrix.Rotation(math.radians(tw*.6),4,'X')
# ---------- the tall oak cabinet behind her and the knife on its strip
Lk=.43; PF=.29; KX=-.314; KZ=1.832
oakv=tex_mat('oakv','wood_table_001',1.1,.62,2.1,.35,0,.40); pn=box('larder',(-.45,-1.52,-.45),(.45,1.52,0),oakv,.003); pn.matrix_world=Matrix.Translation((-.145-.45,PF,1.5))@Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()
KN=chefknife(Lk); KR=Matrix(((-1,0,0),(0,0,-1),(0,-1,0))).to_4x4(); KN.matrix_world=Matrix.Translation((KX,PF-.0185-KN['top']-.0008,KZ))@KR@Matrix.Scale(KN['k'],4); bpy.context.view_layer.update(); KB=KN.matrix_world.copy()
bl=[x for x in KN.children_recursive if x.type=='MESH' and x.data.materials[0].name.startswith('steel')][0]; BV=np.array([(bl.matrix_world@v.co)[:] for v in bl.data.vertices]); BE=np.array([e.vertices[:] for e in bl.data.edges]); hz=max((bl2.matrix_world@v.co).z for bl2 in KN.children_recursive if bl2.type=='MESH' and bl2 is not bl for v in bl2.data.vertices)
def ext(z):                                                                       # left and right edge of the blade at a height
    a,b=BV[BE[:,0]],BV[BE[:,1]]; k=(a[:,2]-z)*(b[:,2]-z)<0; a,b=a[k],b[k]; x=a[:,0]+(z-a[:,2])/(b[:,2]-a[:,2])*(b[:,0]-a[:,0]); return (x.min(),x.max()) if len(x) else (0,0)
ZS=np.linspace(hz+.004,BV[:,2].max()-.002,90); EX=np.array([ext(z) for z in ZS]); print('PX blade z',round(hz,3),round(BV[:,2].max(),3),'widths mm',[round((b-a)*1000) for a,b in EX[::9]],'x',np.round(EX[::30],3).tolist())
NW=.053; NH=NW/6; NZ=hz+.032; e_=EX[np.abs(ZS-NZ).argmin()]; NX=(e_[0]+e_[1])/2+.001
m=bpy.data.meshes.new('d'); m.from_pydata([(-NW/2,-NH/2,0),(NW/2,-NH/2,0),(NW/2,NH/2,0),(-NW/2,NH/2,0)],[],[(0,1,2,3)]); uv=m.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; mt=bpy.data.materials.new('dm'); nt=mt.node_tree; p=nt.nodes['Principled BSDF']; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(HERE+'/tex/name.png'); nt.links.new(tx.outputs[0],p.inputs['Base Color']); nt.links.new(tx.outputs[1],p.inputs['Alpha']); p.inputs['Roughness'].default_value=.6; m.materials.append(mt); DN=bpy.data.objects.new('dec',m); lk(DN); DN.matrix_world=Matrix.Translation((NX,BV[:,1].min()-.0005,NZ))@Matrix(((1,0,0),(0,0,-1),(0,1,0))).to_4x4()
def cleanrect():                                                                  # biggest upright rectangle of plain steel, name and edges left out
    best=(0,)
    for i in range(len(ZS)):
        for j in range(i+12,len(ZS)):
            e=EX[i:j+1]; a,b=e[:,0].max()+.0035,e[:,1].min()-.002; z0,z1=ZS[i],ZS[j]
            if z0<NZ+NH/2+.003: continue
            s=(b-a)*min(z1-z0,(b-a)*3.2)
            if b>a and s>best[0]: best=(s,a,b,z0,z1)
    return best[1:]
RX0,RX1,RZ0,RZ1=cleanrect(); SYF=float(BV[:,1].min())
stm=mat('maple',Base_Color=(.52,.33,.17),Roughness=.45,Coat_Weight=.2); box('strip',(KX-.105,PF-.0185,(hz+BV[:,2].max())/2-.021),(KX+.105,PF-.0005,(hz+BV[:,2].max())/2+.021),stm,.004)
# ---------- the woman
W_=Actor('W',(-.02,.075),-12,hairs=O.get('h',1)); W_.hand('R','grip',(64,80,44)); W_.hand('R','open',(8,12,8),{2:(3,8,6),5:(12,16,10)},kind='palm'); W_.hand('L','open',(8,12,8),{2:(3,8,6),5:(12,16,10)},kind='palm'); W_.hand('L','flat',(14,18,10),kind='palm'); W_.hand('L','soft',(22,28,16),kind='palm')
_V=ev_verts(W_.body); _H=(W_.rig.matrix_world@W_.rig.pose.bones['head'].matrix).inverted(); TOPP=[_H@V3(v) for v in _V[_V[:,2]>_V[:,2].max()-.05][::6]]
KT=V3((-.45,-.22,1.90)); BUB=V3((.20,-1.1,1.95))
def wom(t):
    a=W_; r=a.rig; a.start(); st=ss(t,42.90,43.10)*(1-ss(t,43.75,44.15)); hold=ss(t,43.85,44.2)*(1-.55*ss(t,45.0,45.5)); rot(r,'spine02','Y',1.0*math.sin(t*1.5)); rot(r,'spine03','Z',1.3*math.sin(t*1.2)); rot(r,'spine02','X',-5*st+4*hold); rot(r,'spine03','X',-7*st+7*hold-1*bp(t,43.05,.12)); rot(r,'spine03','Y',2.5*st)
    G=gooseM(t); tap=G@V3((0,0,.04)); wat=V3((-.17,-.40,1.34)); tg=tap.lerp(wat,ss(t,42.92,43.05)).lerp(V3((-.19,-.62,1.33)),ss(t,43.75,44.1)).lerp(KT,ss(t,45.02,45.42)).lerp(BUB,.34*ss(t,46.5,47.0)); a.look(tg,.70,roll=-3*st+2.2*math.sin(t*1.1)+3*ss(t,46.4,47)); rot(r,'head','X',-6*st)
    wm=lambda n,F: F@a.HF[n].inverted(); a.HF['tmp']=Matrix(); k=.006*math.sin(t*13)*st
    gr=hframe(G@V3((0,0,.072)),(.62,-.78,0),G.to_3x3()@V3((0,0,1))); up=hframe((-.235+k,-.165,1.345+k),(-.16,-.22,1),(1,-.25,.1)); o=ss(t,42.90,43.12); b=ss(t,43.78,44.12); mR=mixM(mixM(wm('grip',gr),wm('open',up),o),wm('grip',gr),b); mR.translation+=V3((-.02,.06,.03))*math.sin(math.pi*b)+V3((-.05,.03,0))*math.sin(math.pi*o)
    a.fingers('R','grip','open',ss(t,42.88,43.02)*(1-ss(t,43.96,44.16))); a.reach('R',('tmp',mR),(-.9,.35,-.9))
    fl=hframe((.300,-.240,TZ+.006),(-.10,-1,-.02),(-1,.10,0)); uL=hframe((.215-k,-.185,1.335-k),(.16,-.22,1),(-1,-.25,.1)); sh=hframe((.150,-.225,1.245+.008*math.sin(t*5)),(-.25,-.35,1),(-1,.10,-.1)); o=ss(t,42.93,43.16); d=ss(t,43.95,44.45); e=ss(t,45.2,45.95); mL=mixM(mixM(mixM(wm('flat',fl),wm('open',uL),o),wm('open',sh),d),wm('flat',fl),e); mL.translation+=V3((.03,.02,.02))*math.sin(math.pi*e)
    a.fingers('L','flat','open',o*(1-e)); a.reach('L',('tmp',mL),(.9,.35,-.9))
un=hide_all()
for f in FR: wom(FT(f)); W_.save(f)
un(); cut.hide_viewport=True; W_.ready(FR)
for f in FR: keyobj(GN,f,gooseM(FT(f)))
# ---------- water: every drop is a throw with its own start time, so any frame can be drawn on its own
def water_mat():
    m=glass('water',(.97,.99,1),1.33,0,.97); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; out=[n for n in nt.nodes if n.bl_idname=='ShaderNodeOutputMaterial'][0]; old=out.inputs[0].links[0].from_socket; d=N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.92,.96,1,1); tr=N('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.92,.96,1,1); a=N('ShaderNodeAddShader'); L(d.outputs[0],a.inputs[0]); L(tr.outputs[0],a.inputs[1]); x=N('ShaderNodeMixShader'); at=N('ShaderNodeAttribute'); at.attribute_name='foam'; L(at.outputs['Fac'],x.inputs[0]); L(old,x.inputs[1]); L(a.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0]); return m
WM=water_mat(); G_=np.array((0,0,-9.81)); ON=42.92
def power(tau): sm=np.clip((tau-44.9)/.5,0,1); return (1+.10*np.exp(-((tau-43.08)/.14)**2)-.15*sm+.05*np.sin(tau*9.1)+.03*np.sin(tau*23))*np.clip((tau-ON)/.05,.35,1)
def spread(tau): return 1+.30*np.clip((tau-44.0)/.2,0,1)*(1-.5*np.clip((tau-45)/.4,0,1))
b_=bmesh.new(); bmesh.ops.create_icosphere(b_,subdivisions=2,radius=1); US=np.array([v.co[:] for v in b_.verts]); UF=np.array([[v.index for v in f.verts] for f in b_.faces]); b_.free()
class Blobs:
    def __init__(s,n,foam): s.n=n; m=bpy.data.meshes.new('drops'); F=(UF[None]+np.arange(n)[:,None,None]*len(US)).reshape(-1,3); m.from_pydata(np.zeros((n*len(US),3)).tolist(),[],F.tolist()); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); a=m.attributes.new('foam','FLOAT','POINT'); a.data.foreach_set('value',np.repeat(foam,len(US)).astype(np.float32)); m.materials.append(WM); s.o=bpy.data.objects.new('drops',m); lk(s.o)
    def set(s,P,V,R,sh=85.):
        sp=np.linalg.norm(V,axis=1)+1e-6; e1=V/sp[:,None]; e2=np.cross(e1,np.array((.13,1.,.07))); e2/=np.linalg.norm(e2,axis=1)[:,None]+1e-9; e3=np.cross(e1,e2); hl=R+.5*sp/sh*np.clip(R/.0015,0,1); w=R[:,None]*.86*(1+.34*US[None,:,0]); X=P[:,None]+e1[:,None]*(US[None,:,0]*hl[:,None])[...,None]+e2[:,None]*(US[None,:,1]*w)[...,None]+e3[:,None]*(US[None,:,2]*w)[...,None]; s.o.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); s.o.data.update()
rg=np.random.RandomState(7); ND=O.get('nd',3200); K=8; DP=rg.uniform(.62,1.0,ND); DF=rg.uniform(0,1,ND); DA=np.where(rg.rand(ND,K)<.62,rg.normal(0,17,(ND,K)),rg.uniform(-62,62,(ND,K))); DU=rg.uniform(.50,1.03,(ND,K)); DY=np.clip(rg.normal(-.22,.26,(ND,K)),-.85,.16); DR=np.clip(rg.lognormal(math.log(.00115),.48,ND),.0005,.0036); DROPS=Blobs(ND,np.clip(.05+.16*(DR<.0011)+rg.uniform(0,.06,ND),0,.3))
insink=lambda x,y:(x>SX0)&(x<SX1)&(y>SY0)&(y<SY1)
def throw(tau,ang,u,vy,age):
    a=np.radians(ang*spread(tau)); v=2.80*power(tau)*u*(1-.16*np.abs(np.sin(a))); V0=np.stack([v*np.sin(a),vy,v*np.cos(a)],-1); P0=np.array((BR[0],BR[1]-.004,BR[2]+.006))+np.stack([.016*np.sin(a),0*a,.0*a],-1); return P0+V0*age[...,None]+.5*G_*age[...,None]**2, V0+G_*age[...,None]
def drops(t):
    k=np.floor((t-ON)/DP+DF); tau=ON+(k-DF)*DP; age=t-tau; i=np.arange(ND); c=k.astype(int)%K; P,V=throw(tau,DA[i,c],DU[i,c],DY[i,c],age); ok=(tau>=ON-.005)&((P[:,2]>TZ+.002)|((insink(P[:,0],P[:,1])|(P[:,1]<-.70))&(P[:,2]>.5))); DROPS.set(P,V,np.where(ok,DR*np.clip(age/.03,.4,1),0))
NS=300; SP_=rg.uniform(.20,.38,NS); SF=rg.uniform(0,1,NS); SX=np.clip(rg.normal(-.17,.21,(NS,K)),-.78,.6); SY=rg.uniform(-.69,-.25,(NS,K)); SV=np.stack([rg.normal(0,.32,(NS,K)),rg.normal(0,.22,(NS,K)),rg.uniform(.35,1.25,(NS,K))],-1); SPL=Blobs(NS,np.full(NS,.28)); SRd=rg.uniform(.0008,.0021,NS)
def splash(t):
    k=np.floor((t-43.2)/SP_+SF); tau=43.2+(k-SF)*SP_; age=t-tau; i=np.arange(NS); c=k.astype(int)%K; P=np.stack([SX[i,c],SY[i,c],np.full(NS,TZ+.002)],-1)+SV[i,c]*age[:,None]+.5*G_*age[:,None]**2; V=SV[i,c]+G_*age[:,None]; ok=(tau>=43.28)&(P[:,2]>TZ)&~insink(SX[i,c],SY[i,c])&(np.arange(NS)<NS*min(1,(t-43.2)/.35)); SPL.set(P,V,np.where(ok,SRd,0),200.)
NJ=46; RN=44; SG=12; JA=np.linspace(-46,46,NJ)+rg.normal(0,4,NJ); JU=.96-.28*np.minimum(np.abs(JA)/40,1.2)**1.3+rg.normal(0,.08,NJ); JL=rg.uniform(.055,.17,NJ); JR=rg.uniform(.0020,.0046,NJ); JP=rg.uniform(0,6.28,(NJ,4)); JY=np.clip(rg.normal(-.18,.26,NJ),-.8,.15); jm=bpy.data.meshes.new('jets'); F=[(j*RN*SG+i*SG+a,j*RN*SG+i*SG+(a+1)%SG,j*RN*SG+(i+1)*SG+(a+1)%SG,j*RN*SG+(i+1)*SG+a) for j in range(NJ) for i in range(RN-1) for a in range(SG)]; jm.from_pydata([(0,0,0)]*(NJ*RN*SG),[],F); jm.polygons.foreach_set('use_smooth',[True]*len(jm.polygons)); at=jm.attributes.new('foam','FLOAT','POINT'); at.data.foreach_set('value',np.tile(np.repeat(np.linspace(.16,.05,RN),SG),NJ).astype(np.float32)); jm.materials.append(WM); jo=bpy.data.objects.new('jets',jm); lk(jo); CA=np.linspace(0,2*np.pi,SG,endpoint=False)
def jets(t):
    X=[]
    for j in range(NJ):
        s=np.linspace(0,JL[j],RN); tau=t-s; an=JA[j]+4*np.sin(tau*11+JP[j,0])+1.2*np.sin(tau*29+JP[j,1]); P,V=throw(tau,an,np.full(RN,JU[j]),JY[j]+.10*np.sin(tau*33+JP[j,2]),s); q=s/JL[j]; r=JR[j]*(1-q**2.2)*(1-.75*q*(.5+.5*np.sin(tau*150+JP[j,3]))*(.6+.4*np.sin(tau*83)))*(1+.5*q*np.sin(tau*61+JP[j,1])); r=np.where((tau>=ON)&(P[:,2]>TZ),np.maximum(r,0),0); r[-1]=0; g_=tau>=ON; P[~g_]=P[max(0,int(g_.sum())-1)]
        e1=V/np.linalg.norm(V,axis=1)[:,None]; e2=np.cross(e1,(0,1.,0)); e2/=np.linalg.norm(e2,axis=1)[:,None]; e3=np.cross(e1,e2); X.append(P[:,None]+r[:,None,None]*(np.cos(CA)[None,:,None]*e2[:,None]+np.sin(CA)[None,:,None]*e3[:,None]))
    jm.vertices.foreach_set('co',np.array(X,np.float32).ravel()); jm.update()
# the puddle: a thin shiny skin on the worktop that grows, with ripples
gx=np.arange(-1.05,.95,.0055); gy=np.arange(-.696,-.203,.0055); GX,GY=np.meshgrid(gx,gy); nx,ny=len(gx),len(gy); idx=np.arange(nx*ny).reshape(ny,nx); near=(GX>SX0-.006)&(GX<SX1+.006)&(GY>SY0-.006)&(GY<SY1+.006); Q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); Q=Q[~near.ravel()[Q].any(1)]
pm=bpy.data.meshes.new('puddle'); PV=np.stack([GX.ravel(),GY.ravel(),np.full(nx*ny,TZ)],-1); pm.from_pydata(PV.tolist(),[],Q.tolist()); pm.polygons.foreach_set('use_smooth',[True]*len(pm.polygons)); po=bpy.data.objects.new('puddle',pm); lk(po)
pw=bpy.data.materials.new('wet'); nt=pw.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; ou=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.60,.58,.57,1); gs=N('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.035; fr=N('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=1.27; mx=N('ShaderNodeMixShader'); nz=N('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=38; tc=N('ShaderNodeTexCoord'); bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.0022; L(tc.outputs['Object'],nz.inputs['Vector']); L(nz.outputs[0],bu.inputs['Height']); [L(bu.outputs[0],x.inputs['Normal']) for x in (gs,fr)]; L(fr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(gs.outputs[0],mx.inputs[2]); L(mx.outputs[0],ou.inputs[0]); pm.materials.append(pw)
WB=.030*np.sin(GX*23+1.3)*np.sin(GY*31)+.018*np.sin(GX*51+GY*37)+.010*np.sin(GX*97-GY*71+2)
NI=34; IX=rg.normal(-.17,.33,NI); IY=rg.uniform(-.67,-.24,NI); IT=rg.uniform(43.3,45.6,NI); IR=rg.uniform(.012,.045,NI)
def puddle(t):
    g=1-math.exp(-max(t-43.12,0)/1.5); d=np.hypot((GX+.20)/.70,(GY+.45)/.36); F=(g*1.02-d)*.36+WB*min(1,g*3)*.9 if t>43.15 else np.full(GX.shape,-1.)
    for x,y,a,r in zip(IX,IY,IT,IR):
        if t>a: F=np.maximum(F,r*min(1,.45+(t-a)/1.2)-np.hypot(GX-x,(GY-y)*1.15)+WB*.15)
    h=.0026*np.sqrt(np.clip(F/.022,0,1)); PV[:,2]=(TZ+np.where(F>0,.0003+h,-.0016)).ravel(); pm.vertices.foreach_set('co',PV.astype(np.float32).ravel()); pm.update(); nz.inputs['W'].default_value=t*3.2
# ---------- light and camera (level camera with a lens shift: the blade stays flat and upright)
cycles(RW,RH,SP); S.cycles.caustics_reflective=S.cycles.caustics_refractive=False; S.cycles.max_bounces=12; S.cycles.transparent_max_bounces=24; hdri('brown_photostudio_02',.55,0)
area((-2.0,-2.6,2.5),(0,0,1.3),1.6,62,(1,.95,.88)); area((2.2,-2.0,2.2),(.2,0,1.3),1.4,24,(1,.97,.93)); area((.56,1.75,1.75),(0,-.2,1.2),.9,34,(.88,.94,1)); area((.5,1.1,2.75),(-.05,0,1.5),.7,24,(1,.92,.80)); area((-.50,-.50,2.75),(KX,PF,KZ-.02),.35,9,(1,.78,.50)); area((.75,.15,2.1),(-.17,-.36,1.25),.35,12,(.92,.96,1))
CY=-4.25; CZ=1.85; D0=.075-CY; c=camera((0,CY,CZ),(0,0,CZ),1920/1120,D0,6.0,4.28); c.data.shift_y=-534/1920; L0=c.data.lens
def cam(f): u=ss(FT(f),43.4,47.8); z=1+.022*u; c.data.lens=L0*z; c.data.shift_y=-534/1920*z; c.data.shift_x=0
px=lambda v:(lambda q:(round(q.x*1080,2),round((1-q.y)*1920,2)))(w2c(S,c,V3(v)))
def step(f):
    S.frame_set(f); t=FT(f); cam(f); S.render.use_motion_blur=False; st=ss(t,42.90,43.04); cm=ss(t,43.8,44.3); lk_=ss(t,45.1,45.5); sm=ss(t,46.45,47.0); sc=st*(1-.55*cm)*(1-.55*lk_)*(1-sm)
    W_.expr(t,(42.62,43.55,44.55,45.22,46.35),mouthSmile=-.62-.20*st*(1-lk_)+.10*lk_+.72*sm,cheekSquint=-.40+.55*sm,browInnerUp=.15+.65*st*(1-.45*lk_)+.05*sm,browOuterUp=.45*sc,eyeWide=.50*sc-.05,jawOpen=.02+.30*sc+.05*lk_*(1-sm),mouthDimple=-.2+.25*sm); drops(t); splash(t); jets(t); puddle(t); bpy.context.view_layer.update(); W_.follow()
cam(0); bpy.context.view_layer.update(); print('PX steel',px((RX0,SYF,RZ1)),px((RX1,SYF,RZ0)),'blade',px((BV[:,0].min(),SYF,BV[:,2].max())),px((BV[:,0].max(),SYF,hz)),'tap',px(BR))
if O.get('track'):
    un=hide_all(); R={}
    for f in FR:
        S.frame_set(f); cam(f); bpy.context.view_layer.update(); a,b=px((RX0,SYF,RZ1)),px((RX1,SYF,RZ0)); H=W_.rig.matrix_world@W_.rig.pose.bones['head'].matrix; q=min((px(H@p) for p in TOPP),key=lambda v:v[1]); R[f]=dict(steel=[round((a[0]+b[0])/2,2),round((a[1]+b[1])/2,2),round((b[0]-a[0])/2,2),round((b[1]-a[1])/2,2)],head=[q[0],round(q[1]-13,2)])
    json.dump(R,open(HERE+'/out/sink.json','w')); print('PX TRACK',len(R),R[FR[0]],R[FR[-1]])
else:
    if O.get('hi'): x0,x1,y0,y1=O['hi']; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
    film(OUT,FR,step,RW,RH,SP)
