"""silver fork and knife, made in code (root in the middle, tip to +x, lying on z 0)"""
from props import *
def loft(name,S_,mt,n=20,e=2.6):
    """S_ = rows (x, y, z, half width, half thickness)"""
    a=np.linspace(0,2*np.pi,n,endpoint=False); sg=lambda v:np.sign(v)*np.abs(v)**(2/e); V=[(x,y+w*sg(np.cos(t)),z+h*sg(np.sin(t))) for x,y,z,w,h in S_ for t in a]; m=len(S_); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range(n))[::-1],tuple((m-1)*n+j for j in range(n))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); [setattr(f,'use_smooth',True) for f in me.polygons]; o=bpy.data.objects.new(name,me); lk(o); me.materials.append(mt); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return o
def silver(): return mat('silver',Base_Color=(.80,.78,.74),Metallic=1.0,Roughness=.16)
def _grp(name,P):
    r=bpy.data.objects.new(name,None); lk(r)
    for p in P: p.parent=r
    return r
def fork(mt):
    K=spl([(-.100,0,.0036,.0098,.0012),(-.097,0,.0036,.0118,.0016),(-.080,0,.0034,.0108,.0018),(-.045,0,.0046,.0062,.0019),(-.010,0,.0085,.0034,.0020),(.018,0,.0098,.0040,.0018),(.032,0,.0070,.0098,.0013),(.046,0,.0042,.0122,.0011),(.056,0,.0032,.0124,.0010)],9); P=[loft('fk',K,mt)]
    for i in range(4): y=(i-1.5)*.0068; P.append(loft('tine',spl([(.052,y,.0034,.0026,.0010),(.066,y*.99,.0028,.0023,.0010),(.084,y*.97,.0042,.0019,.0009),(.098,y*.95,.0085,.0009,.0006)],7),mt,12))
    return _grp('fork',P)
def tknife(mt):
    P=[loft('kh',spl([(-.115,0,.0045,.0080,.0022),(-.111,0,.0046,.0098,.0034),(-.085,0,.0046,.0092,.0042),(-.030,0,.0046,.0068,.0042),(-.006,0,.0046,.0062,.0042),(-.002,0,.0046,.0070,.0046),(.002,0,.0046,.0062,.0034)],8),mt),loft('kb',spl([(.000,0,.0046,.0070,.0014),(.012,-.001,.0046,.0088,.0011),(.060,-.0016,.0046,.0100,.0009),(.095,-.0006,.0046,.0092,.0008),(.110,.0022,.0046,.0058,.0007),(.1165,.0050,.0046,.0016,.0005)],8),mt,20,3)]
    return _grp('tknife',P)
