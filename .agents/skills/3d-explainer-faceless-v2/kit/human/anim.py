"""moving people: hair that follows the skin, lashes that follow the lids, frame by frame rendering"""
import bpy, math, os, sys, time, numpy as np
from mathutils import Matrix, Vector
def ev_verts(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); V=np.empty(len(me.vertices)*3,np.float64); me.vertices.foreach_get('co',V); e.to_mesh_clear(); return V.reshape(-1,3)
def bone_m(rig,b): return np.array(rig.pose.bones[b].matrix)
class Hair:
    """every hair keeps its root on the skin and turns with the head"""
    def __init__(s,body,rig,objs,bone='head'):
        from mathutils.kdtree import KDTree
        V=ev_verts(body); s.body,s.rig,s.bone=body,rig,bone; s.R0=bone_m(rig,bone)[:3,:3]; k=KDTree(len(V)); [k.insert(v,i) for i,v in enumerate(V)]; k.balance(); s.L=[]
        for o in objs:
            n=len(o.data.points); P=np.empty(n*3,np.float32); o.data.attributes['position'].data.foreach_get('vector',P); c=len(o.data.curves); P=P.reshape(c,-1,3).astype(np.float64); r=P[:,0]; i=np.fromiter((k.find(a)[1] for a in r),np.int32,c); s.L.append((o,P-r[:,None],i,r-V[i]))
    def update(s):
        V=ev_verts(s.body); R=bone_m(s.rig,s.bone)[:3,:3]@np.linalg.inv(s.R0)
        for o,D,i,off in s.L: P=(D@R.T)+(V[i]+off@R.T)[:,None]; o.data.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); o.data.update_tag()
class Lids:
    """lashes were fitted once; move them with the face shapes"""
    def __init__(s,body,lash,keys):
        from mathutils.kdtree import KDTree
        kb=body.data.shape_keys.key_blocks; n=len(body.data.vertices); g=lambda k:(lambda a:(kb[k].data.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(n*3)); s.kb,s.keys=kb,keys; B=g(0); s.d=[g(k)-B for k in keys]; tot=B+sum((g(k.name)-B)*k.value for k in kb[1:]); s.v0=[kb[k].value for k in keys]
        m=lash.data; L=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',L); s.L0=L.reshape(-1,3).copy(); s.m=m; k=KDTree(13380); [k.insert(v,i) for i,v in enumerate(tot[:13380])]; k.balance(); s.i=np.array([k.find(v)[1] for v in s.L0])
    def update(s):
        D=sum(d[s.i]*(s.kb[k].value-v) for d,k,v in zip(s.d,s.keys,s.v0)); s.m.vertices.foreach_set('co',(s.L0+D).ravel()); s.m.update()
def film(out,frames,step,w,h,samples,every=1,quality=95):
    S=bpy.context.scene; os.makedirs(out,exist_ok=True); S.render.resolution_x,S.render.resolution_y=w,h; S.cycles.samples=samples; S.render.use_persistent_data=True; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=quality; t0=time.time(); n=0
    for f in frames:
        p=f'{out}/{f+1:04d}.jpg'
        if os.path.exists(p): continue
        step(f); bpy.context.view_layer.update(); S.render.filepath=p; bpy.ops.render.render(write_still=True); n+=1
        if n%10==0 or n==1: print(f'FRAME {f+1} {n} done, {(time.time()-t0)/n:.1f}s each',flush=True)
    print('FILM',out,n,round(time.time()-t0),flush=True)
