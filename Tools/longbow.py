"""Continuous stave and spiral leather binding. Metres. Z is the neutral axis."""
from pathlib import Path
archery=Path(__file__).with_name('archery.py').read_text()
exec(archery.split('def bow():')[0])
exec(archery[archery.index('def shaft'):archery.index('\nbow()')])
heart,back,leather,horn,thread=range(10,15)
mats.extend(bpy.data.materials.new(n) for n in ('BowHeart','BowBack','BowWrap','BowHorn','BowServing'))
UV=[]
def loft(rings,material,n=32):
    first=len(V)
    for row in rings:V.extend(row)
    for i in range(len(rings)-1):
        for j in range(n):
            a=first+i*n+j
            b=first+i*n+(j+1)%n
            F.append((a,b,b+n,a+n))
            M.append(material if isinstance(material,int) else material(i,j))
            UV.extend([(.21+V[k][2]*1.3,.38+.18*t/n) for k,t in zip(F[-1],(j,j+1,j+1,j))])
    for offset in (0,len(rings)-1):
        F.append(tuple(first+offset*n+j for j in range(n)))
        M.append(horn if material==horn else M[-1])
        UV.extend([(.2+.01*cos(j*2*pi/n),.42+.01*sin(j*2*pi/n)) for j in range(n)])
def ring(z,r,w,dx=0,n=32):
    def pt(a):
        return (dx+r*cos(a),w*sin(a),z)
    return [pt(i*2*pi/n) for i in range(n)]
def bind(z,r,w,count,pitch,m):
    # A single continuous strip with rolled edges.
    rows=[]
    for j in range(count*36+1):
        a=j*pi/18
        rows.append([((r+h)*cos(a),(w+h)*sin(a),z+(j/36+t)*pitch)
                     for h,t in [(-.0008,0),(.0003,0),(.00072,.076),(.0008,.27),(.00062,.83),(.00031,.96),(-.0007,1),(-.001,.21)]])
    loft(rows,m,8)
def stave():
    profile=[(0,.0156,.0138),(.058,.0156,.0138),(.077,.0162,.0144),(.091,.0176,.0166),(.11,.017,.0184),(.128,.015,.0196),(.169,.0134,.02),(.247,.012,.019),(.34,.0112,.0177),(.482,.0097,.0151),(.615,.0086,.0123),(.73,.0076,.009),(.768,.0068,.0078)]
    levels=[(-z,r,w) for z,r,w in profile[:0:-1]]+profile
    rings=[]
    for (z,r,w),(Z,R,W) in zip(levels,levels[1:]):
        for j in range(4):
            t=j/4
            a=z+(Z-z)*t
            rings.append(ring(a,r+(R-r)*t,w+(W-w)*t,.0011*sin(22*a)))
    rings.append(ring(*profile[-1]))
    loft(rings,lambda i,j:back if cos((j+.5)*pi/16)>.60 else heart)
    bind(-.084,.0169,.0152,15,.0105,leather)
    for side in (-1,1):
        bind(.082 if side>0 else -.094,.0178,.0168,7,.00152,thread)
        bind(.116 if side>0 else -.122,.0166,.0191,4,.00123,leather)
        bind(.731 if side>0 else -.748,.0084,.0092,10,.00155,thread)
        loft([ring(side*z,r,r*1.07,x) for z,r,x in [(.75,.0076,-.001),(.756,.0089,-.001),(.766,.009,-.0006),(.783,.0073,0),(.79,.006,.001),(.796,.005,.0016),(.801,.0072,.002),(.806,.0065,.003),(.817,.0033,.009),(.82,.001,.012)]],horn)
        bind(.79 if side>0 else -.797,.0067,.0068,3,.00155,thread)
def export(name,kit):
    smooth=len(F)
    if kit:
        V[:]=[(z,.113-.17*(z/.82)**2+x,y+.021) for x,y,z in V]
        box(0,-.05,.021,1.59,.002,.002,linen)
        for j in range(4):
            i=len(V)
            arrow()
            V[i:]=[(x+.404,-.105-j*.039+y+.017*x,.018+z) for x,y,z in V[i:]]
    for f in F[smooth:]:
        UV.extend([(V[k][0]*1.5,V[k][1]*1.5+V[k][2]) for k in f])
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    slots=sorted(set(M))
    for i in slots:me.materials.append(mats[i])
    for f,k in zip(me.polygons,M):
        f.material_index=slots.index(k)
        f.use_smooth=f.index<smooth and len(f.vertices)==4
    layer=me.uv_layers.new(name='Stave')
    for i,uv in enumerate(UV):layer.data[i].uv=uv
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
    V.clear();F.clear();M.clear();UV.clear()
for name,kit in [('SM_Warbow',False),('SM_StrungKit',True)]:
    stave()
    export(name,kit)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Longbow.blend'))
