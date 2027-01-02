"""Fit MakeHuman CC0 body hand regions to the stave and the serving. UE cm."""
import bpy,bmesh,json,zipfile
from math import exp
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=root/'Builds'
bpy.ops.wm.read_factory_settings(use_empty=True)
sk=json.loads((data/'default.mhskel').read_text())
weights=json.loads((data/'default_weights.mhw').read_text())['weights']
assert sk['license']=='CC0'
verts=[]; tex=[]; faces=[]
for row in (data/'base.obj').read_text().splitlines():
    if row.startswith('v '):verts.append(Vector(tuple(map(float,row.split()[1:4])))*10)
    if row.startswith('vt '):tex.append(Vector(tuple(map(float,row.split()[1:3]))))
    if row.startswith('g ') and row!='g body':break
    if row.startswith('f '):faces.append([(int(t.split('/')[0])-1,int(t.split('/')[1])-1) for t in row.split()[1:]])
# MakeHuman adult female macro and build targets with native proportions.
for shape,factor in [('archer-female',1),('maxmuscle-averageweight',.51),
                     ('maxmuscle-maxweight',.22),('averagemuscle-maxweight',.08)]:
    for row in (data/(shape+'.target')).read_text().splitlines():
        if not row or row.startswith('#'):continue
        i,*xyz=row.split()
        verts[int(i)]+=Vector(tuple(map(float,xyz)))*10*factor

def joint(name,end='head'):
    ids=sk['joints'][sk['bones'][name+'.L'][end]]
    return sum((verts[i] for i in ids),Vector())/len(ids)
origin=joint('wrist')
X=(joint('finger3-1')-origin).normalized()
Z=joint('finger2-1')-joint('finger5-1')
Y=Z.cross(X).normalized()
basis=Matrix((X,-Y,X.cross(Y)))
local=[basis@(v-origin)*1.095 for v in verts]
nodes={}
for name,pairs in weights.items():
    if name.endswith('.L') and name.startswith(('upperarm02','lowerarm','wrist','finger','metacarpal')):
        for i,w in pairs:
            if local[i].x>-36:nodes.setdefault(i,[]).append((name[:-2],w))
faces=[f for f in faces if all(i in nodes for i,t in f)]
uvs=[tex[t] for f in faces for _,t in f]
lo=Vector([min(v[k] for v in uvs) for k in range(2)])
hi=Vector([max(v[k] for v in uvs) for k in range(2)])
print('hand',len(faces),lo,hi,flush=True)
# Socket positions from the wrist to each fingertip, starting with thumb.
left=[
[(-6.4,-1.7,2.3),(-4.22,.34,2.1),(-1.7,2.41,2.35),(.95,2.42,1.84)],
[(.18,-3.04,3.05),(2.33,-1.64,3.07),(2.76,.63,2.84),(1.24,2.35,2.35)],
[(.14,-2.98,.85),(2.79,-1.05,.76),(2.54,1.35,.61),(-.4,2.01,.61)],
[(-.21,-3.01,-1.09),(2.21,-1.45,-1.15),(2.54,.92,-1.14),(-.13,2.11,-1.19)],
[(-.91,-2.66,-2.99),(1.14,-2.25,-3.01),(2.32,-1.14,-3.08),(2.32,1.12,-3.12)]]
right=[
[(-6.2,4.46,.41),(-4.6,2.3,1.07),(-3.4,.72,2.16),(-1.12,.08,2.74)],
[(-.53,4.48,2.21),(1.2,1.97,1.96),(1.12,-.27,1.92),(-.96,-1.55,1.68)],
[(.07,4.29,-1.11),(1.6,1.34,-1.64),(.99,-1.14,-1.82),(-1.58,-1.48,-1.91)],
[(-.47,4.48,-3.21),(.92,1.84,-3.66),(.54,-.48,-3.83),(-1.68,-1.11,-4.06)],
[(-1.31,4.69,-5.09),(-.46,2.66,-5.35),(-.98,1.19,-5.45),(-2.61,.67,-5.61)]]
def pose(name,points,mirror,wrist):
    change=Matrix.Diagonal((1,mirror,1))
    transform={}
    def bind(key,start,end):
        a,b=[change@(basis@(joint(key,k)-origin)*1.095) for k in ('head','tail')]
        before=b-a
        after=end-start
        rot=before.rotation_difference(after)
        scale=1.0 if key.startswith("finger") else after.length/before.length
        direction=before.normalized()
        def deform(v):
            d=v-a
            return start+rot@(d+direction*(d.dot(direction)*(scale-1)))
        transform[key]=deform
    for i,path in enumerate(points,1):
        target=list(map(Vector,path))
        # Use the contact positions as directions only. Never extend a
        # phalanx to reach the stave. Preserve the original bone lengths.
        for j in range(3):
            key='finger%d-%d'%(i,j+1)
            length=(joint(key,'tail')-joint(key)).length*1.095
            target[j+1]=target[j]+(target[j+1]-target[j]).normalized()*length
        for j in range(3):bind('finger%d-%d'%(i,j+1),target[j],target[j+1])
        if i>1:
            key='metacarpal%d'%(i-1)
            bind(key,wrist+change@(basis@(joint(key)-origin)*1.095),target[0])
    # Keep one continuous skin across wrist and elbow. The elbow stays
    # outside the sight line even as the bow rolls down into low carry.
    direction=Vector((-.76,-.21,-.62) if mirror==1 else (-.70,.61,-.42)).normalized()
    elbow=wrist+direction*((joint("lowerarm01")-origin).length*1.095)
    mid=wrist.lerp(elbow,.5)
    bind('lowerarm02',mid,wrist)
    bind('lowerarm01',elbow,mid)
    bind('upperarm02',elbow+Vector((-.72,-.44*mirror,-.54))*(joint("upperarm02")-joint("lowerarm01")).length*1.095,elbow)
    # Sculpt the dorsal wrist in the forearm frame. Dimensions are cm.
    dorsal=Vector((0,mirror,0)).cross(direction).normalized()
    across=direction.cross(dorsal)
    def contour(pos):
        offset=pos-wrist
        t=offset.dot(direction)
        if t < -5 or t > 26:return pos
        radial=offset-direction*t
        n=radial.normalized()
        x=offset.dot(across)
        def bell(d,width):
            return exp(-(d/width)**2)
        # Paired extensor ridges broaden toward the muscle belly.
        relief=(.105*bell(x+.68-.035*t,.32+.024*abs(t))
                +.08*bell(x-.58-.025*t,.26+.021*abs(t)))*bell(t-3,6)
        relief+=.22*bell(x+.95,.95)*bell(t-13,6)
        relief-=.095*bell(x-.46,.52)*bell(t-10,5)
        height=relief*max(0,n.dot(dorsal))**2
        height+=.19*bell(t-.4,1.1)*bell(n.dot(across)-.85,.24)
        height-=.12*bell(t-1.9,1.55)
        return pos+n*height*min(1,(t+5)/3,(26-t)/4)

    ids=list(nodes)
    remap={k:i for i,k in enumerate(ids)}
    positions=[]
    for k in ids:
        v=change@local[k]
        pos=sum((transform.get(key,lambda p:wrist+p)(v)*w for key,w in nodes[k]),Vector())/sum(w for _,w in nodes[k])
        if mirror==1:
            pos=Matrix.Rotation(.18,3,'Z')@contour(pos)
        positions.append((pos.x*.01,-pos.y*.01,pos.z*.01))
    me=bpy.data.meshes.new(name)
    me.from_pydata(positions,[],[[remap[i] for i,t in f] for f in faces])
    uv=me.uv_layers.new(name='Anatomy')
    for j,v in enumerate(tex[t] for f in faces for _,t in f):uv.data[j].uv=((v.x-u0)/du,(v.y-v0)/dv)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    # Both arms are open near the shoulder. Choose the outward side from
    # the radial normals on a forearm section, independent of mirror parity.
    bm.normal_update()
    section=[v for v in bm.verts if abs(v.co.x+.17)<.022]
    center=sum((v.co for v in section),Vector())/len(section)
    if sum(v.normal.dot(v.co-center) for v in section)<0:
        bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    me.materials.append(mat)
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    sub=obj.modifiers.new('Knuckles','SUBSURF')
    sub.levels=2
    bpy.ops.object.modifier_apply(modifier=sub.name)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
mat=bpy.data.materials.new('ArcherSkin')
# Bake only texels touched by the arm and hand UV islands, padded for mipmaps.
import numpy as np
u0,v0=.4375,0
du,dv=.5,1
mask=np.zeros((2048,1024),bool)
for f in faces:
    pts=[tex[t] for i,t in f]
    x,y=zip(*[(int((v.x-u0)*2048),int(v.y*2048)) for v in pts])
    mask[min(y)-7:max(y)+8,min(x)-7:max(x)+8]=True
with zipfile.ZipFile(data/'mhskin01.zip') as pack:
    for k in ('diffuse','NRM'):
        source=data/('Archer_'+k+'.png')
        if k=='diffuse':
            source.write_bytes(pack.read('skins/toigo_light_skin_female_freckles/young_lightskinned_female_diffuse_freckles.png'))
        else:
            with zipfile.ZipFile(data/'mhskin.zip') as normals:
                source.write_bytes(normals.read('skins/mindfront_aksel_skin/Aksel_Skin_NRM.png'))
        atlas=bpy.data.images.load(str(source))
        atlas.colorspace_settings.name='Non-Color'
        buf=np.empty(2048*2048*4,dtype=np.float32)
        atlas.pixels.foreach_get(buf)
        buf=buf.reshape(2048,2048,4)[:,int(u0*2048):int(u0*2048)+1024].copy()
        buf[~mask]=(.5,.5,1,1) if k=='NRM' else (.56,.36,.27,1)
        if k=='NRM':buf[:,:,1]=1-buf[:,:,1]
        out=bpy.data.images.new('T_Huntress_'+('nor_dx' if k=='NRM' else 'diff'),1024,2048,alpha=False)
        out.colorspace_settings.name='Non-Color'
        out.pixels.foreach_set(buf.ravel())
        out.filepath_raw=str(data/(out.name+'.png'))
        out.file_format='PNG'
        out.save()
        bpy.data.images.remove(atlas)
u0=int(u0*2048)/2048
pose('SM_ArcherHold',left,1,Vector((-10.04,-2.98,-.12)))
pose('SM_ArcherPull',right,-1,Vector((-9.44,6.53,-1.23)))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/ArcherHands.blend'))
