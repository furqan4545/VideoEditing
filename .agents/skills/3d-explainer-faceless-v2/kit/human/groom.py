"""my own haircuts: single hairs grown from the scalp with numpy, as Blender hair curves"""
import bpy, numpy as np
from mathutils import Vector
def skin_arrays(body):
    dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh(); me.calc_loop_triangles()
    V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); N=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3)
    T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); ev.to_mesh_clear(); return V,N,T
def sample(V,N,T,n,keep,rng):
    c=V[T].mean(1); T=T[keep(c)]; a=V[T]; A=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); i=rng.choice(len(T),n,p=A/A.sum()); u,v=rng.random((2,n)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; w=np.stack([1-u-v,u,v],1)[...,None]
    P=(a[i]*w).sum(1); M=(N[T[i]]*w).sum(1); return P,M/np.linalg.norm(M,axis=1,keepdims=True)
def near(A,B):
    from mathutils.kdtree import KDTree
    k=KDTree(len(A)); [k.insert(a,i) for i,a in enumerate(A)]; k.balance(); return np.fromiter((k.find(b)[1] for b in B),np.int32,len(B))
def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def noise(P,s,seed):
    r=np.random.default_rng(seed); o=np.zeros_like(P)
    for k in range(5): d=r.normal(size=(3,3))*s*(1.5**k)*.6; ph=r.random(3)*6.28; o+=np.sin(P@d.T+ph)/(1.35**k)
    return o/2.2
def curves(name,pts,rad,mat,parent):
    n,k,_=pts.shape; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',rad.astype(np.float32).ravel()); h.materials.append(mat)
    o=bpy.data.objects.new(name,h); bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def scalp(eye,line,C):
    az=np.array([a for a,_ in line],float); zz=np.array([z for _,z in line])
    def level(p):
        d=p-C; t=np.degrees(np.arctan2(np.abs(d[...,0]),-d[...,1])); return p[...,2]-(eye+np.interp(t,az,zz)),t
    return level
def sideburn(body,eye,C,mat,n=2600,L=.0075,seed=9,rad=.00005):
    rng=np.random.default_rng(seed); V,N,T=skin_arrays(body); y0=C[1]-.040
    P,M=sample(V,N,T,n*3,lambda c:(np.abs(c[:,0])>.045)&(np.abs(c[:,1]-y0)<.02)&(c[:,2]<eye+.005)&(c[:,2]>eye-.085),rng); w=.0085+.004*np.clip((eye-P[:,2])/.08,0,1); ok=np.abs(P[:,1]-y0)<w*(1+rng.normal(size=len(P))*.25); P,M=P[ok][:n],M[ok][:n]; m=len(P)
    D=np.tile([0,-.25,-1.],(m,1))+rng.normal(size=(m,3))*.18; D=unit(D-(D*M).sum(1,keepdims=True)*M); K=5; pts=np.empty((m,K,3)); pts[:,0]=P-M*.0003; d=unit(D+M*.45); l=L*(.6+.6*rng.random(m))
    for k in range(1,K): d=unit(d+D*.3); pts[:,k]=pts[:,k-1]+d*(l/(K-1))[:,None]
    return curves('sideburn',pts,np.linspace(1,.35,K)[None]*rad*np.ones((m,1)),mat,body)
def haircut(body,eye,C,mat,line,n=70000,top=.042,side=.008,comb=(.35,.9,.18),lift=.55,clump=.55,seed=1,part=None,fade=.05,rad=.000045,locks=55,messy=.34,half=.0725):
    """line = hairline height over the eyes by angle (0 front, 180 back); comb = way the top hair lies"""
    rng=np.random.default_rng(seed); V,N,T=skin_arrays(body); lev=scalp(eye,line,C)
    def keep(c): l,t=lev(c); return (l>-.004)&(c[:,2]<C[2]+.3)&~((np.abs(c[:,0])>.0705)&(c[:,1]>C[1]-.022)&(c[:,1]<C[1]+.032)&(c[:,2]>eye-.065)&(c[:,2]<eye+.012))
    P,M=sample(V,N,T,n,keep,rng); l,t=lev(P); jit=noise(P,70,seed)[:,0]*.0045+rng.normal(size=n)*.0028; ok=l+jit>0; P,M,l,t=P[ok],M[ok],l[ok],t[ok]; n=len(P)
    up=np.clip((M[:,2]-.25)/.5,0,1); up=up*up*(3-2*up)                           # 1 on top of the head, 0 on the sides
    h=np.clip(l/fade,0,1); L=(side*(.35+.65*h)*(1-up)+top*up)*(.82+.3*rng.random(n))*(.55+.45*np.clip(l/.018,0,1))
    cx=np.array(comb,float); D=np.tile(cx,(n,1)); 
    if part is not None: D[:,0]=np.where(P[:,0]>part,abs(cx[0]),-abs(cx[0]))
    sd=np.stack([P[:,0]*0,np.where(t<80,.35,.55),-np.ones(n)*.9],1); D=D*up[:,None]+sd*(1-up[:,None]); D+=noise(P,26,seed+1)*.28*up[:,None]+noise(P,90,seed+2)*.16+rng.normal(size=(n,3))*.07
    gi=rng.choice(n,max(n//locks,1),replace=False); gn=near(P[gi],P); D=D+rng.normal(size=(len(gi),3))[gn]*messy*up[:,None]; lk=(1+rng.normal(size=len(gi))*.34*messy*2)[gn].clip(.35,1.9)
    K=10; pts=np.empty((n,K,3)); pts[:,0]=P-M*.0006; s=(L/(K-1))[:,None]; wob=rng.normal(size=(n,3))*.10; sk=C+np.array([0,.0,-.012]); tan=lambda d,m: unit(d-(d*m).sum(1,keepdims=True)*m); T0=tan(D,M); rise=(lift*up*lk+.28*(1-up))*(.75+.5*rng.random(n))
    for k in range(1,K):                                                         # every hair stands up a little, then lies down along the round of the skull
        f=(k-1)/(K-2); q=pts[:,k-1]; m=unit(q-sk) if k>1 else M; d=unit(tan(T0+wob*f+noise(q,34,seed+5)*.22*up[:,None],m)+m*(rise*(1-1.75*f*up))[:,None]); pts[:,k]=q+d*s
    g,i=gi,gn                                                                    # hairs fall into locks
    G=pts[g][i]; same=(np.abs(up[g][i]-up)<.3)[:,None,None]; w=(np.linspace(0,1,K)**1.3)[None,:,None]*clump*same*(.25+.75*up)[:,None,None]; off=(P-P[g][i])[:,None]*np.linspace(.9,.28,K)[None,:,None]
    pts=pts*(1-w)+(G+off)*w; r=np.linspace(1,.35,K)[None]*rad*(.8+.4*rng.random((n,1))); return curves('haircut',pts,r,mat,body)
def lips_of(body):
    dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh(); gi=body.vertex_groups['lips'].index; L=np.array([v.co[:] for v in me.vertices if any(q.group==gi and q.weight>.5 for q in v.groups)]); ev.to_mesh_clear(); return L
def moustache(body,mat,n=4600,L=.0088,seed=12,rad=.00006,gap=.0155):
    """grown on the upper lip, thinner under the nose, running down past the corners into the beard"""
    rng=np.random.default_rng(seed); Q=lips_of(body); cx=(Q[:,0].max()+Q[:,0].min())/2; hw=(Q[:,0].max()-Q[:,0].min())/2; xs=np.linspace(-1,1,25); top=np.array([Q[np.abs(Q[:,0]-cx-x*hw)<hw*.1][:,2].max() if (np.abs(Q[:,0]-cx-x*hw)<hw*.1).any() else np.nan for x in xs]); top=np.interp(xs,xs[~np.isnan(top)],top[~np.isnan(top)]); zc=(top[0]+top[-1])/2; yf=Q[:,1].min()
    V,N,T=skin_arrays(body); P,M=sample(V,N,T,n*9,lambda c:(np.abs(c[:,0]-cx)<hw*1.42)&(c[:,2]>zc-.022)&(c[:,2]<zc+.026)&(c[:,1]<yf+.045),rng)
    u=(P[:,0]-cx)/hw; a=np.abs(u); z=P[:,2]-np.interp(u,xs,top); hi=gap*np.interp(a,[0,.1,.45,.9,1.2,1.42],[.62,.85,1,.78,.45,.2]); lo=np.interp(a,[0,.94,1.02,1.1,1.42],[.0012,.0012,-.006,-.02,-.02]); e=rng.normal(size=len(a))*.0011
    ok=(z+e<hi)&(z+e>lo)&(a+rng.normal(size=len(a))*.04<1.32)&(rng.random(len(a))<np.interp(a,[0,.07,.2,1],[.35,.7,1,.9])); P,M,u,a,z=P[ok][:n],M[ok][:n],u[ok][:n],a[ok][:n],z[ok][:n]; m=len(P)
    D=np.stack([np.sign(u)*np.interp(a,[0,.5,1,1.3],[.45,.95,.6,.15]),np.zeros(m),-np.interp(a,[0,.5,1,1.3],[1,.62,1,1])],1)+rng.normal(size=(m,3))*.16; D=unit(D-(D*M).sum(1,keepdims=True)*M); K=6; pts=np.empty((m,K,3)); pts[:,0]=P-M*.0003; d=unit(D+M*.42); l=L*(.6+.55*rng.random(m))*np.interp(z/gap,[0,.25,1],[.55,.85,1])
    for k in range(1,K): d=unit(d+D*.3-M*.04); pts[:,k]=pts[:,k-1]+d*(l/(K-1))[:,None]
    return curves('moustache',pts,np.linspace(1,.35,K)[None]*rad*np.ones((m,1)),mat,body)
def dark_scalp(body,P,eye,C,line,col=(.05,.035,.028),amt=.9):
    lev=scalp(eye,line,C); a=body.data.color_attributes.new('scalpmask','FLOAT_COLOR','POINT'); l,t=lev(P); w=np.clip((l+.001)/.012,0,1)*amt; a.data.foreach_set('color',np.stack([w,w,w,np.ones(len(w))],1).astype(np.float32).ravel())
    for m in body.data.materials[:1]:
        nt=m.node_tree; g=[n for n in nt.nodes if n.bl_idname=='ShaderNodeGroup'][0]; A=nt.nodes.new('ShaderNodeVertexColor'); A.layer_name='scalpmask'; nt.links.new(A.outputs[0],g.inputs['colorMixInStrength']); g.inputs['colorMixIn'].default_value=(*col,1)
def brows(body,eye,ey,mat,n=1500,seed=3,x0=.012,x1=.054,z=.0165,arch=.0038,thick=.0052,L=.0095,rad=.00005):
    rng=np.random.default_rng(seed); V,N,T=skin_arrays(body); out=[]
    def mid(u): return z+arch*np.sin(np.clip(u,0,1)*2.5)+.0012*np.clip(u,0,1)
    for sg in (-1,1):
        keep=lambda c:(c[:,0]*sg>x0-.004)&(c[:,0]*sg<x1+.004)&(np.abs(c[:,2]-eye-z)<.02)&(c[:,1]<ey+.05)
        P,M=sample(V,N,T,n*9,keep,rng); u=(P[:,0]*sg-x0)/(x1-x0); w=thick*np.interp(u,[0,.12,.6,1],[.75,1,.72,.22]); q=(P[:,2]-eye-mid(u))/w; ok=(u>-.03)&(u<1.02)&(np.abs(q)<1+rng.normal(size=len(q))*.18); ok&=rng.random(len(q))<np.exp(-q*q*.55); P,M,u,q=P[ok][:n],M[ok][:n],u[ok][:n],q[ok][:n]; m=len(P)
        a=np.interp(u,[0,.25,.6,1],[1.25,.75,.2,-.35])-q*.35+rng.normal(size=m)*.16; D=np.stack([np.cos(a)*sg,np.zeros(m)+.1,np.sin(a)],1); D=unit(D-(D*M).sum(1,keepdims=True)*M); K=5; pts=np.empty((m,K,3)); pts[:,0]=P-M*.0003; l=L*(.65+.5*rng.random(m))*np.interp(u,[0,.3,1],[.8,1,.75]); d=unit(D+M*.35)
        for k in range(1,K): d=unit(d+D*.3-M*.03); pts[:,k]=pts[:,k-1]+d*(l/(K-1))[:,None]
        out.append(pts)
    pts=np.concatenate(out); return curves('brows',pts,np.linspace(1,.3,5)[None]*rad*np.ones((len(pts),1)),mat,body)

def armhair(body,rig,mat,A,B,n=5200,L=.011,seed=21,rad=.000028,R=.075):
    """fine hair on a forearm, from elbow A to wrist B, lying towards the little finger side"""
    rng=np.random.default_rng(seed); V,N,T=skin_arrays(body); Mw=np.array(body.matrix_world); V=V@Mw[:3,:3].T+Mw[:3,3]; N=N@Mw[:3,:3].T; A,B=np.array(A),np.array(B); ax=(B-A)/np.linalg.norm(B-A); ln=np.linalg.norm(B-A)
    t=lambda p:(p-A)@ax; rr=lambda p:np.linalg.norm(p-A-np.outer(t(p),ax),axis=1)
    P,M=sample(V,N,T,n*2,lambda c:(t(c)>-.02)&(t(c)<ln*1.04)&(rr(c)<R),rng); up=M[:,2]; u=t(P)/ln; ok=rng.random(len(P))<np.clip(.35+.75*up,.05,1)*np.interp(u,[0,.15,.85,1.04],[.5,1,.8,.1]); P,M,u=P[ok][:n],M[ok][:n],u[ok][:n]; m=len(P)
    side=np.cross(ax,[0,0,1.]); D=ax+side*.55+rng.normal(size=(m,3))*.28+noise(P,40,seed)*.4; D=unit(D-(D*M).sum(1,keepdims=True)*M); K=6; pts=np.empty((m,K,3)); pts[:,0]=P-M*.0002; d=unit(D+M*.5); l=L*(.4+.8*rng.random(m))
    for k in range(1,K): d=unit(d+D*.28-M*.07); pts[:,k]=pts[:,k-1]+d*(l/(K-1))[:,None]
    o=curves('armhair',pts,np.linspace(1,.3,K)[None]*rad*np.ones((m,1)),mat,None); return o

def longhair(body,eye,C,mat,line,n=62000,L=.235,part=.012,seed=5,rad=.00006,guides=1500,flow=(.9,.55),wave=.0045):
    """hair that parts, falls over the ears and rests on head and neck"""
    from mathutils.kdtree import KDTree
    rng=np.random.default_rng(seed); V,N,T=skin_arrays(body); lev=scalp(eye,line,C); keep=lambda c:(lev(c)[0]>-.003)&(c[:,2]<C[2]+.3)
    up=V[:,2]>eye-.42; KV,KN=V[up],N[up]; kd=KDTree(len(KV)); [kd.insert(v,i) for i,v in enumerate(KV)]; kd.balance()
    G,GM=sample(V,N,T,guides,keep,rng); K=26; P=np.empty((guides,K,3)); P[:,0]=G; sgn=np.where(G[:,0]>part,1.,-1.); ln=L*(.93+.12*rng.random(guides))*np.interp(G[:,2]-eye,[-.06,.02,.10],[.42,.72,1.0]); s=ln/(K-1); front=np.clip(-(G[:,1]-C[1])/.08,0,1)
    d=unit(GM*.55+np.stack([sgn*flow[0],np.full(guides,flow[1]*.5)+front*.25,np.zeros(guides)],1)); lay=.0035+.013*rng.random(guides)**1.2*np.clip((G[:,2]-eye)/.07,0.25,1); ph=rng.random(guides)*6.28
    for k in range(1,K):
        f=k/(K-1); q=P[:,k-1]; fall=np.clip((C[2]+.075-q[:,2])/.075,0,1); pull=np.stack([sgn*flow[0]*(1-fall),(flow[1]*(1-fall)+.10*fall)+front*.18*(1-fall),-.35-1.5*fall],1); d=unit(d*.62+unit(pull)*.38); nx=q+d*s[:,None]
        for i in range(guides):                                                  # lie on the head, hang free under the jaw
            _,j,_=kd.find(nx[i]); w=nx[i]-KV[j]; h=w@KN[j]; lim=lay[i]*min(1,f*5+.15)
            if h<lim: nx[i]+=KN[j]*(lim-h)*.9
            elif h>lim and nx[i,2]>eye-.05: nx[i]-=KN[j]*min((h-lim)*.75,s[i]*.8)
        P[:,k]=nx; d=unit(nx-q)
    ks=KDTree(guides); [ks.insert(Vector((g_[0]+.05*a_,g_[1],g_[2])),i) for i,(g_,a_) in enumerate(zip(G,sgn))]; ks.balance(); nb=np.array([[q[1] for q in ks.find_n((g_[0]+.05*a_,g_[1],g_[2]),14)] for g_,a_ in zip(G,sgn)])
    for _ in range(5): off=P-P[:,:1]; off=off*.35+off[nb].mean(1)*.65; P=P[:,:1]+off                             # no bump over the ear
    wv=np.linspace(0,1,K)[None]**1.5; P[:,:,0]+=wave*np.sin(ph[:,None]+wv*7.5)*wv; P[:,:,1]+=wave*np.cos(ph[:,None]*1.7+wv*6.5)*wv
    R,M=sample(V,N,T,n,keep,rng); side=np.where(R[:,0]>part,1.,-1.); kg=KDTree(guides); [kg.insert(g_+Vector((.06*a,0,0)) if False else Vector((g_[0]+.05*a,g_[1],g_[2])),i) for i,(g_,a) in enumerate(zip(G,sgn))]; kg.balance()
    I=np.zeros((n,3),np.int32); Wt=np.zeros((n,3))
    for i in range(n):
        r=kg.find_n((R[i,0]+.05*side[i],R[i,1],R[i,2]),3)
        for j,(_,a,b) in enumerate(r): I[i,j]=a; Wt[i,j]=1/(b+.0025)
    Wt/=Wt.sum(1,keepdims=True); D=(P-P[:,:1])[I]; pts=R[:,None]+(D*Wt[:,:,None,None]).sum(1); lock=(P[I[:,0]]-pts)*(np.linspace(0,1,K)[None,:,None]**1.4)*.45; pts=pts+lock+rng.normal(size=(n,1,3))*.0022*np.linspace(0,1,K)[None,:,None]; cut=(.86+.16*rng.random(n))[:,None]
    u=np.linspace(0,1,K)[None]*cut*(K-1); a=np.minimum(u.astype(int),K-2); t=(u-a)[...,None]; ix=np.arange(n)[:,None]; pts=pts[ix,a]*(1-t)+pts[ix,a+1]*t
    return curves('longhair',pts,np.linspace(1,.45,K)[None]*rad*(.8+.4*rng.random((n,1))),mat,body)
