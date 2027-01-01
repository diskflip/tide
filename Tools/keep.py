"""TIDE pressure keep. Coordinates in metres, +X seaward, gate sill at the origin."""
import bpy, bmesh
from math import pi, cos, sin, radians
from mathutils import Vector
from pathlib import Path

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
V,F,M=[],[],[]
stone,trim,iron,bronze,paving,glow,glass=range(7)
mats=[bpy.data.materials.new(n) for n in ('Basalt','CutStone','Iron','Bronze','Paving','Amber','Glass')]

def solid(bottom,top,m):
    n=len(bottom)
    i=len(V)
    V.extend(bottom+top)
    F.extend([list(range(i,i+n)),list(range(i+n,i+2*n))])
    for k in range(n):
        a=i+k
        b=i+(k+1)%n
        F.append([a,b,b+n,a+n])
    M.extend([m]*(n+2))

def box(x,y,z,w,d,h,m=stone,rot=0,top=1,shift=0):
    def corners(f,t,q):
        return [(x+q+a*w*f*cos(rot)-b*d*f*sin(rot),y+a*w*f*sin(rot)+b*d*f*cos(rot),t)
                for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    solid(corners(1,z-h/2,0),corners(top,z+h/2,shift),m)

def cyl(x,y,z,r,h,m=trim,n=24,end=None):
    def ring(R,H):
        return [(x+R*cos(i*2*pi/n),y+R*sin(i*2*pi/n),H) for i in range(n)]
    solid(ring(r,z-h/2),ring(r if end is None else end,z+h/2),m)

def slab(x,thick,path,m):
    solid([(x-thick/2,y,z) for y,z in path],[(x+thick/2,y,z) for y,z in path],m)

def arch(x,y,z,r,w,thick,m=trim,scale=1,steps=28,full=False,cap=0):
    for i in range(steps):
        dt=(2 if full else 1)*pi/steps
        start=i*dt
        stop=start+dt
        def pt(a,R): return (y+R*cos(a),z+R*scale*sin(a))
        A,B=pt(start,r),pt(stop,r)
        slab(x,thick,[A,B,(B[0],cap) if cap else pt(stop,r+w),(A[0],cap) if cap else pt(start,r+w)],m)

def lamp(x,y,z,r):
    cyl(x,y,z,r,.95,glow,10)
    for s in [-1,1]:
        cyl(x,y,z+s*.50,r*1.3,.12,bronze,12)
        cyl(x,y,z+s*.66,r*(1.24 if s>0 else .4),.24,iron,12,r*(.4 if s>0 else 1.24))
    for j in range(6):
        a=j*pi/3
        cyl(x+r*cos(a),y+r*sin(a),z,.027,1,iron,6)
    cyl(x,y,z,r*1.08,.044,bronze,12)

def finish(name,bevel):
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    ids=sorted(set(M))
    for i in ids: me.materials.append(mats[i])
    me.polygons.foreach_set('material_index',[ids.index(i) for i in M])
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.update()
    uv=me.uv_layers.new(name='Masonry')
    for f in me.polygons:
        x,y,z=map(abs,f.normal)
        span=[4.8,2.1,1.7,2.4,4.2,1,1][ids[f.material_index]]
        for l in f.loop_indices:
            pt=me.vertices[me.loops[l].vertex_index].co
            u,v=(pt.x,pt.y) if z>max(x,y) else (pt.y if x>y else pt.x,pt.z)
            uv.data[l].uv=(u/span,v/span)
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    if bevel:
        b=obj.modifiers.new('Dressed edges','BEVEL')
        b.width=bevel
        b.segments=2
        b.angle_limit=radians(36)
        b.use_clamp_overlap=False
        b.harden_normals=True
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,add_leaf_bones=False)
    obj.select_set(False)
    print(name,len(F))
    V.clear();F.clear();M.clear()

# Single nave, a barrel vault with paired ribs and heavy spring piers.
box(-11,0,-4,22,28,7.82)
box(-11,0,-.095,22,24,.19,paving)
box(-23,0,7,2,28,14)
box(-12,0,15.1,24,28,2.2,stone,top=.91)
arch(-12,0,7.15,12,1,20,stone,.50,42,cap=14.05)
for s in (-1,1):
    box(-12,s*13,5,20,2,10)
    for z,w,h in [(.34,1,.68),(.81,1.17,.25),(6.72,.91,.33),(7.06,1.28,.31)]:
        box(-12,s*12,z,20,w,h,trim)
    for y in (2.36,2.52,9.42):
        box(-11,s*y,.006,21.99,.056 if y!=9.42 else .16,.016,bronze)
    box(-11,s*2.88,.002,21.95,.56,.01,iron)
    for x in (-3,-8.8,-16.1,-21):
        box(x,s*11.54,3.65,1.36,1.12,7.3)
        for z,r,h,m in [(.37,1.08,.74,trim),(.84,.94,.2,bronze),(3.72,.76,5.6,trim),(6.63,.88,.23,bronze),(6.96,1.08,.44,trim)]:
            cyl(x,s*11.38,z,r,h,m,12)
        for z in (1.25,5.95): cyl(x,s*11.38,z,.8,.14,iron,12)
        if x in (-8.8,-16.1): lamp(x,s*10.37,3.45,.20)
for x in (-3,-8.8,-16.1,-21):
    arch(x,0,7.15,11.02,1.1,.86,trim,.50,32)
    arch(x,0,7.15,10.89,.18,.48,bronze,.50,32)
# Faceted ceiling bosses and a suspended bronze light wheel.
for x in (-3,-8.8,-16.1,-21):
    cyl(x,0,12.48,.78,.47,trim,8)
    cyl(x,0,12.17,.53,.21,bronze,12)
for j in range(18):
    a=j*pi/9
    x,y=-12.4+2.54*cos(a),2.54*sin(a)
    box(x,y,7.92,.21,.92,.27,bronze,a)
    if j%3==0:
        lamp(x,y,8.5,.155)
        cyl(x,y,10.93,.038,4.28,iron,8)
for z,r,h,m in [(.012,3.24,.022,bronze),(.024,3.12,.022,iron),(.036,2.94,.02,paving)]:
    cyl(-12.4,0,z,r,h,m,56)
for j in range(16):
    a=j*pi/8
    box(-12.4+1.98*cos(a),1.98*sin(a),.05,1.56 if j%4==0 else .8,.11,.014,bronze,a)

# Front bulkhead. Solid arch spandrels, recessed viewing ports, compression bands.
for left,right in [(-14,-10.14),(-3.46,-2.4),(2.4,3.46),(10.14,14)]:
    box(-1,(left+right)/2,7,2,right-left,14)
for y in (-6.8,0,6.8):
    door=y==0
    r=2.4 if door else 3.34
    spring=3.62 if door else 5.06
    sill=0 if door else .64
    arch(-1,y,spring,r,.4,2,stone,steps=28,cap=14)
    if not door:
        box(-1,y,sill/2,2,2*r,sill)
        box(-1.05,y,.62,2.58,2*r+.6,.24,trim)
    for x in (-2.16,.16):
        arch(x,y,spring,r,.49,.55,trim,steps=22)
        arch(x,y,spring,r-.065,.13,.58,bronze,steps=22)
        for s in (-1,1):
            box(x,y+s*(r+.245),(spring+sill)/2,.55,.49,spring-sill,trim)
            box(x,y+s*r,(spring+sill)/2,.59,.13,spring-sill,bronze)
            for z in [sill+.21,spring-.13]:
                box(x,y+s*(r+.22),z,.86,.85,.31,trim)
    if not door:
        arch(-.23,y,spring,r-.24,.26,.37,iron,steps=28)
        for k in [-1,1]:
            box(-.23,y+k*1.67,4.26,.21,.115,7.16,bronze)
        box(-.23,y,spring,.23,6.67,.105,bronze)
        for j in range(9):
            a=pi*(j+.5)/9
            for s in (-1,1):
                box(-.23+s*.185,y+3.21*cos(a),spring+3.21*sin(a),.09,.14,.14,bronze)
for s in (-1,1):
    y=s*2.94
    lamp(-2.69,y,2.9,.235)
    lamp(.72,y,3.2,.23)
    for x in (-2.48,.48):
        box(x,y,2.18,.44,.38,1.35,iron)
    for x in (-2.1,.05):
        for level in [9.55,9.95,13.62]:
            box(x,s*6.9,level,.72,13.8,.34,trim if level!=9.95 else bronze)
    for x in (-2.34,.41):
        cyl(x,s*10.94,4.6,.57,9.2,trim,12)
        for z in [.56,4.75,8.84]: cyl(x,s*10.94,z,.67,.27,bronze,12)
# Cast-metal tide dial and embedded vertical key above both faces.
for x in [-2.32,.36]:
    arch(x,0,8.05,1.48,.28,.36,iron,steps=36,full=True)
    arch(x,0,8.05,1.39,.11,.43,bronze,steps=36,full=True)
    arch(x,0,8.05,.66,.11,.44,bronze,steps=24,full=True)
    for j in range(12):
        a=j*pi/6
        box(x,1.15*cos(a),8.05+1.15*sin(a),.49,.072,.072,bronze)
    slab(x,.52,[(-.22,8.05),(0,9.33),(.22,8.05),(0,6.84)],bronze)
# Continuous battered seawalls and squat pressure towers.
for s in [-1,1]:
    box(-18,s*27,1.5,14,33,19)
    box(-18,s*27,11.45,15,34,1.24,trim,top=.96)
    box(-17,s*26,9.78,14.2,33,.42,bronze)
    for k in [22,28,34,40]:
        box(-9,s*k,.8,8,4,17,stone,top=.53,shift=-2)
        box(-8.6,s*k,.6,7.9,1,17.4,trim,top=.54,shift=-2)
    for x,y,r,h in [(-6,18,7.7,18.5),(-15,45,9.4,16.4),(-28,12,9.5,20.9)]:
        y*=s
        cyl(x,y,(h-9)/2,r,h+9,stone,48)
        cyl(x,y,-1.6,r+2.7,12,trim,48,r+.12)
        for z in (4.65,h-4,h-1.45):
            cyl(x,y,z,r+.35,.63,trim,48)
            cyl(x,y,z-.48,r+.14,.22,bronze,48)
        for j in range(20):
            a=j*pi/10
            xx=x+(r+.28)*cos(a)
            yy=y+(r+.28)*sin(a)
            box(xx,yy,h-2.69,.68,.47,2.14,iron,a)
            box(xx+.35*cos(a),yy+.35*sin(a),h-2.69,.12,.22,1.81,bronze,a)
            if j%2==0:
                box(x+(r+.39)*cos(a),y+(r+.39)*sin(a),8.9,2.35,1.18,9.2,trim,a,top=.58)
        cyl(x,y,h+.14,r+.44,.75,iron,48)
        cyl(x,y,h+.68,r+.33,.46,trim,48)
        cyl(x,y,h+1.5,r,1.3,stone,48,r*.68)
        cyl(x,y,h+2.23,r*.68,.22,bronze,48)
    box(-7,s*12.95,-.9,21,3,14,stone,top=.82,shift=-1)
# Landing and broad steps that sink into the uneven sea floor.
box(2.7,0,-4,5.4,13,7.8)
box(2.7,0,-.1,5.4,13,.2,paving)
for i in range(43):
    top=-(i+1)*.16
    x=5.4+.42*(i+.5)
    box(x,0,top-.6,.42,12,1.2,trim)
    box(x-.17,0,top+.002,.05,11.95,.013,iron)
    for s in [-1,1]:
        box(x,s*6.2,top-1.5,.43,1.1,4.2,stone)
        box(x,s*6.2,top+.69,.43,1.26,.2,trim)
for s in [-1,1]:
    box(2.69,s*6.12,.41,5.4,1,.82,trim)
    for i in (0,10,20,30):
        cyl(5.6+.42*i,s*6.2,1-.16*i,.69,1.56,trim,10)
        cyl(5.6+.42*i,s*6.2,1.81-.16*i,.73,.17,bronze,10)
finish('SM_Keep',.013)

# Sliding pressure gate, separate pivot. Steel core behind overlapping bronze plates.
box(-.65,0,3.12,.54,5.1,6.32,iron)
for x,sign in [(-.92,-1),(-.38,1)]:
    for s in (-1,1):
        for k in range(5):
            box(x+.03*sign,s*(.27+.46*k),3.02,.1,.433,5.98,bronze)
        for y in (.09,2.23):
            box(x+.12*sign,s*y,3.08,.17,.17,6.12,iron)
    for z in [.36,1.52,3.67,4.79,5.81]:
        box(x+.12*sign,0,z,.19,4.9,.22,iron)
        for j in range(-5,6):
            box(x+.23*sign,.436*j,z,.075,.083,.083,bronze)
    for r in (.61,.89):
        arch(x+.27*sign,0,2.61,r,.116,.16,bronze if r<.8 else iron,steps=24,full=True)
    slab(x+.29*sign,.19,[(-.38,2.61),(0,3.4),(.38,2.61),(0,1.82)],iron)
    slab(x+.4*sign,.07,[(-.19,2.61),(0,3),(.19,2.61),(0,2.22)],glow)
finish('SM_Gate',.012)
for s in (-1,1):
    box(-.04,6.8*s,4.54,.049,6.66,7.84,glass)
finish('SM_Ports',0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Keep.blend'))
