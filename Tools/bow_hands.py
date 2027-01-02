"""Fitted gloves and vambrace. Pose in UE centimetres, export in Blender metres."""
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from math import pi,cos,sin
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
mats=[bpy.data.materials.new(n) for n in ('Buckskin','Oxblood','Bootblack','Cord','Gilt','Linen','BlueSteel','Felt')]
tan,red,dark,cord,gold,thread,steel,wool=range(8)
V,F,M=[],[],[]
def skin(rows,m,closed=False):
    a=len(V)
    n=len(rows[0])
    for row in rows:V.extend((x*.01,-y*.01,z*.01) for x,y,z in row)
    for i in range(len(rows) if closed else len(rows)-1):
        for j in range(n):
            F.append([a+k*n+l for k,l in ((i,j),(i,(j+1)%n),((i+1)%len(rows),(j+1)%n),((i+1)%len(rows),j))])
            M.append(m)
    if not closed:
        for i in (0,len(rows)-1):
            F.append(list(range(a+i*n,a+(i+1)*n)))
            M.append(m)
def tube(path,m,axis=(0,0,1),n=12,closed=False):
    rows=[]
    for i,(x,y,z,w,*size) in enumerate(path):
        v=Vector((x,y,z))
        t=(Vector(path[(i+1)%len(path) if closed else min(i+1,len(path)-1)][:3])-Vector(path[i-1 if i or closed else 0][:3])).normalized()
        a=t.cross(Vector(axis)).normalized()
        b=a.cross(t)
        rows.append([v+a*w*cos(j*2*pi/n)+b*(size[0] if size else w)*sin(j*2*pi/n) for j in range(n)])
    skin(rows,m,closed)
def cuff(path,m):
    skin([[(x,y+w*cos(i*pi/16),z+h*sin(i*pi/16)) for i in range(32)] for x,y,z,w,h in path],m)
def stud(x,y,z,r,m=gold):
    skin([[(x+w*cos(i*pi/8),y+w*sin(i*pi/8),z+h) for i in range(16)] for h,w in [(0,r),(.08,r),(.17,r*.72),(.2,r*.17)]],m)
def seam(path,axis=(0,0,1)):
    tube([(*p,.082) for p in path],cord,axis,8)
    for p,q in zip(path,path[1:]):
        a,b=Vector(p),Vector(q)
        tube([(*a.lerp(b,t),.048) for t in (.08,.17,.62,.71)],thread,axis,6)
def finish(name):
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    ids=sorted(set(M))
    for k in ids:me.materials.append(mats[k])
    me.polygons.foreach_set('material_index',[ids.index(i) for i in M])
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    sub=obj.modifiers.new('Soft seams','SUBSURF')
    sub.levels=2
    bpy.ops.object.modifier_apply(modifier=sub.name)
    uv=me.uv_layers.new(name='Hide')
    for f in me.polygons:
        f.use_smooth=True
        x,y,z=map(abs,f.normal)
        for j in f.loop_indices:
            v=me.vertices[me.loops[j].vertex_index].co
            a,b=(v.x,v.y) if z>max(x,y) else (v.y if x>y else v.x,v.z)
            uv.data[j].uv=(a/.23,b/.23)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
    V.clear();F.clear();M.clear()
# Palm, heel and thumb web behind the wrapped grip.
cuff([(-12,-3,-1,2.65,3.1),(-10,-3,-.9,2.75,3.35),(-8,-2.9,-.5,2.52,3.44),(-7,-2.65,-.35,2.75,3.9),(-5,-2.15,-.2,3.29,4.66),(-3.7,-2,-.23,3.44,4.88),(-2.1,-2.6,-.33,2.5,4.62),(-.8,-3.35,-.22,1.31,4.12),(.3,-3.25,.2,.77,3.81)],tan)
for i,(z,r,end) in enumerate([(3.06,1.15,1.52),(.93,1.19,1.23),(-1.21,1.11,1.64),(-3.18,.95,2.02)]):
    h=.26*i
    path=[(-3.5,-3.75,z-.38,1.41),(-1.6,-3.78,z-.06,1.25),(-.2,-3.66,z+.11,1.17),(.5,-3.36,z+.09,1.02),(1.8,-2.91,z,1),(2.72-h,-2.1,z,1.03),(3.08,-1.13,z,.96),(3.16,.06,z-.04,.93),(2.91,1.31-h,z-.09,.91),(2.5,1.97-h,z-.12,.83),(end,2.49-h,z-.24,.78),(end-.51,2.52-h,z-.26,.32)]
    tube([(x,y,k,w*r) for x,y,k,w in path],tan)
    seam([(x,y-w*r*.94,k+.13) for x,y,k,w in path[:5]])
tube([(-8,-2.38,-.36,2.25,3.29),(-5.69,-.45,.24,2.41,3.35),(-4.62,1.12,.89,2.21,2.65),(-3.48,2.18,1.9,1.74,1.83),(-2.34,2.81,2.45,1.34,1.47),(-1.8,2.94,2.56,1.28,1.35),(-.92,3.06,2.81,1.31,1.31),(.39,3.18,3.09,1.18,1.19),(1.33,3.22,3.28,.92,.91),(1.69,3.22,3.31,.25,.27)],tan)
seam([(-6.2,.94,.98),(-5.62,1.97,1.07),(-4.71,2.93,1.29),(-3.71,3.66,1.57),(-2.81,4,1.94),(-1.77,4.19,2.29),(-.78,4.29,2.57),(.34,4.29,2.89),(1.19,4.02,3.03)])
for x in (-8.3,-8.8,-9.45):
    cuff([(x+.3,-2.95,-.65,2.65,3.44),(x,-2.95,-.65,3.03,3.73),(x-.41,-2.95,-.65,2.64,3.39)],tan)
finish('SM_BowGlove')
# String hand, index above the nock, middle and ring fingers underneath.
cuff([(-12,9,-2,3,3.5),(-9,7,-1.75,2.91,3.5),(-6.5,5.9,-1.53,2.49,4.1),(-3.2,4.7,-1.04,2.2,4.86),(-1,4,-.94,1.9,4.91),(.21,3.86,-.87,1.32,4.07)],red)
for i,z in enumerate((1.96,-1.76,-3.68,-5.28)):
    a=.27*i
    tube([(-3,4.22,z+.37,1.41),(-1.11,3.87,z+.26,1.32),(.21,3.4,z+.12,1.18),(1.1-a,2.68,z,1.09),(1.46-a,1.24,z,1.06),(1.49-a,.24,z,1.05),(.89-a,-.77,z,.93),(-.1-a,-1.26,z,.91),(-1.01-a,-1.19,z,.77),(-1.44-a,-1.02,z,.21)],tan)
    tube([(-1.9,4.34,z+.28,1.22),(-.72,4.16,z+.23,1.16),(.37,3.67,z+.06,1.04),(.83,3.19,z,.82)],red)
tube([(-7,6,.02,2.4),(-5,4.18,1,2.26),(-4,2.2,1.3,1.8),(-3.2,1.51,1.55,1.39),(-2.5,.73,1.92,1.28),(-1.78,.5,2.23,.69)],tan)
finish('SM_StringGlove')
# Vambrace axis runs back from the wrist, with nested cuff and laced straps.
cuff([(1,0,0,3,3.32),(.8,0,0,3.79,4.09),(-1,0,0,4.02,4.23),(-3,0,0,3.81,4.12),(-7,0,0,4.71,4.9),(-17,0,0,5.72,5.84),(-22,0,0,5.94,6.21),(-23,0,0,5.88,6)],red)
for x,r,w in [(0,4.02,1.35),(-3.6,4.38,1.78),(-15,5.74,2.2),(-21.51,6.14,1.42)]:
    cuff([(x+w*t,0,0,r+q,r+q+.29) for t,q in [(.54,-.45),(.51,.13),(.46,.29),(-.44,.29),(-.51,.21),(-.54,-.27)]],dark)
    for t in (-.32,.32):
        cuff([(x+w*t+d,0,0,r+.32,r+.63) for d in (-.06,0,.06)],cord if w>1.5 else gold)
    for y in (-1,1):stud(x,y,r+.46,.29)
for s in (-1,1):
    seam([(-5-i*.72,s*1.6,4.56+i*.089) for i in range(14)])
for i in range(7):
    x=-5.1-i*1.25
    z=4.87+i*.15
    for s in (-1,1):
        tube([(x,s*1.14,z-.32,.11),(x,s*.94,z+.13,.123),(x-.56,0,z+.23,.115),(x-1.12,-s*.97,z+.19,.115),(x-1.12,-s*1.14,z-.22,.11)],cord,(0,0,1),8)
        stud(x,s*1.16,z-.12,.21)
cuff([(-20.5,0,0,5,5.5),(-22,0,0,6,6.2),(-23.6,0,0,7.2,7.14),(-25,0,0,6.35,6.58),(-26,0,0,7.24,7.1),(-30,0,0,7.5,7.4),(-47,0,0,8,8)],wool)
finish('SM_Vambrace')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/BowHands.blend'))
