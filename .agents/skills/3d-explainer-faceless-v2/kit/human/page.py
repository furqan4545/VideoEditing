"""one open page of a small travel book from 1900, seen straight from above (art: pg_art.py > pg_engrave.py > pg_tex.py)"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cast import *; from props import *; from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[sys.argv.index('--')+1:]; RW,RH,SP=int(A[0]),int(A[1]),int(A[2]); OUT=A[3]; S=bpy.context.scene; PX=.108/1080; D=.62   # one picture pixel in metres; camera height
XS=30                                                                             # the fold of the book, in picture pixels from the left
def zz(x,y):
    """height of the paper: out of the fold, up, then nearly flat"""
    d=np.abs(x-XS)*PX; return .0125*(1-np.exp(-d/.0085))-.0030*(1-np.exp(-np.maximum(d-.012,0)/.060))+.00022*np.sin(x/210+y/640)*np.clip(d/.02,0,1)+.00016*np.sin(y/330+x/500+1)*np.clip(d/.02,0,1)
ZF=float(zz(np.array(540.),np.array(960.)))
def sheet(x0,x1,nx,ny,mt,flip=False):
    u=np.linspace(0,1,nx+1)**1.8; X=x0+(x1-x0)*u; Y=np.linspace(-60,1980,ny+1); XX,YY=np.meshgrid(X,Y); Z=zz(XX,YY)-ZF; V=np.stack([(XX-540)*PX,(960-YY)*PX,Z],-1).reshape(-1,3); F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; m=bpy.data.meshes.new('pg'); m.from_pydata(V.tolist(),[],F); uv=m.uv_layers.new(); U=np.stack([((XX if not flip else 1080-XX)+60)/1200,1-(YY+60)/2040],-1).reshape(-1,2); L=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',L); uv.data.foreach_set('uv',U[L].ravel()); [setattr(f,'use_smooth',True) for f in m.polygons]; m.materials.append(mt); o=bpy.data.objects.new('pg',m); lk(o); return o
pm=image_mat('paper','pg_page.png',.86,Specular_IOR_Level=.28,Sheen_Weight=.12); nt=pm.node_tree; p=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/pg_page_h.png'); t.image.colorspace_settings.name='Non-Color'; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=.00016; nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
blank=mat('blank',Base_Color=(.72,.60,.40),Roughness=.9)
sheet(XS,1140,260,120,pm); sheet(XS,-60,40,60,blank)
for k in range(1,5): o=sheet(XS,1140,120,20,blank); o.location.z=-.0005*k
c=camera((0,0,D),(0,0,0),1920*PX,D,11); c.rotation_euler=(0,0,0); cycles(RW,RH,SP); hdri('brown_photostudio_02',.26,60); area((.27,.14,.15),(-.01,.01,0),.09,2.5,(1,.80,.56)); area((.1,.45,.6),(0,0,0),.4,2.6,(1,.90,.76))
bpy.context.view_layer.update(); q=json.load(open(HERE+'/out/pg_layout.json')); pj=lambda x,y:(lambda v:[round(v.x*1080,1),round((1-v.y)*1920,1)])(w2c(S,c,Vector(((x-540)*PX,(960-y)*PX,float(zz(np.array(float(x)),np.array(float(y))))-ZF)))); J={k:pj(*q[k][:2])+pj(*q[k][2:]) for k in ('hotels','restaurants','mechanics')}; x,y,r=q['wheel']; a=pj(x,y); J['wheel']=a+[round(pj(x+r,y)[0]-a[0],1)]; json.dump(J,open(HERE+'/out/page.json','w')); print('PX',J); film(OUT,[0],lambda f:None,RW,RH,SP,quality=97)
