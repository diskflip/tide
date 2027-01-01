"""Bare, tide-scoured trees. Metres, z up, origin on the soil line."""
import bpy
from mathutils import Vector as Vec
from math import sin,cos,pi
from pathlib import Path
from random import Random

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bark,heart,wet=[bpy.data.materials.new(k) for k in ('Bark','Heartwood','TideMark')]

def radial(a,z=0):
    return Vec((cos(a),sin(a),z))

def limb(points,radii,sides,root=False):
    # Continuous grain along the bent limb with fluting on the larger boughs.
    seam=rnd(0,6)
    distance=0
    for i,(p,r) in enumerate(zip(points,radii)):
        axis=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        u=axis.orthogonal().normalized() if not i else (u-axis*u.dot(axis)).normalized()
        v=axis.cross(u)
        start=len(verts)
        for j in range(sides):
            a=j*2*pi/sides
            ripple=1+.093*sin(5*a+seam+i*.32)+.048*cos(9*a-i*.41)+rnd(-.05,.05)
            verts.append(p+(u*cos(a)+v*sin(a))*r*ripple)
        if i:
            h=distance
            distance+=(p-points[i-1]).length/3.4
            for j in range(sides):
                a=start+j
                b=start+(j+1)%sides
                faces.append((a-sides,b-sides,b,a))
                w=max(.10,radii[0]*4)/sides
                coords.extend([(w*j,h),(w*(j+1),h),(w*(j+1),distance),(w*j,distance)])
                slots.append(2 if root or p.z<1.15 else 0)
        if i==0 or i==len(points)-1:
            ids=list(range(start,start+sides))
            if not i:ids.reverse()
            faces.append(ids)
            slots.append(1)
            coords.extend((.4*cos(2*pi*j/sides),.4*sin(2*pi*j/sides)) for j in ids)

def fork(p,d,length,r,depth):
    path=[p]
    n=6 if depth>=2 else 4
    snapped=rng.random()<.15
    for i in range(n):
        d=(d+radial(rnd(0,6.28),rnd(-.43,.65))*crook+Vec((0,0,lift))).normalized()
        path.append(path[-1]+d*length*rnd(.72,1.24)/n)
    taper=.49 if snapped else (.235 if depth else .036)
    limb(path,[r*(1-(1-taper)*i/n)*rnd(.91,1.09) for i in range(n+1)],12 if depth>=2 else 7 if depth else 5)
    if not depth:return
    spin=rnd(0,6.28)
    for k in range(2 if snapped or depth==1 else 3):
        idx=n-k*2
        if idx==n and snapped:idx-=1
        axis=(path[idx]-path[idx-1]).normalized()
        lateral=radial(spin+k*2.42,rnd(-.45,.57))
        way=(axis+lateral*(.76 if k==0 else 1.27)).normalized()
        fork(path[idx],way,length*rnd(.46,.72),r*(.32+.19*k),depth-1)

def tree(kind,variant):
    global rng,rnd,crook,lift,verts,faces,coords,slots
    rng=Random(279+variant+ord(kind[0])*37)
    rnd=rng.uniform
    verts,faces,coords,slots=[],[],[],[]
    height,r,crook,lift,boughs={'Oak':(7.8,1.02,.51,.065,7),'Ash':(13,.55,.265,.115,8),
                               'Willow':(4.1,.81,.39,.085,9)}[kind]
    if variant==2:height*=.74
    base=Vec((0,0,0))
    path=[Vec((0,0,-1.4)),base]
    lean=radial(rnd(0,6.28))*rnd(.04,.23)
    for i in range(1,10):
        path.append(path[-1]+(lean+radial(rnd(0,6.28),0)*crook*.66+Vec((0,0,1)))*height/9)
    radii=[r*1.51,r*1.48]+[r*(1.07-.78*(i/9)**1.37)*rnd(.91,1.09) for i in range(1,10)]
    if kind=='Willow':radii[-3:]=[r*.86,r*1.09,r*.81]
    limb(path,radii,24)
    for i in range(10):
        a=i*2*pi/10+rnd(-.18,.18)
        span=r*rnd(2.35,4.38)
        limb([path[2],radial(a)*r*.79+Vec((0,0,.84)),radial(a+.1)*r*1.46+Vec((0,0,.32)),
              radial(a-.05)*span*.65+Vec((0,0,.12)),radial(a+.14)*span+Vec((0,0,-.86))],
             [r*.51,r*.55,r*.4,r*.26,r*.065],12,True)
    for k in range(boughs):
        a=k*2.4+rnd(-.43,.43)
        idx=9+k%2 if kind=='Willow' else 4+round(6*k/(boughs-1))
        z={'Willow':rnd(.95,3.5),'Oak':rnd(.03,1.05),'Ash':rnd(.42,1.63)}[kind]
        length=rnd(2.6,5.6) if kind!='Willow' else rnd(2.1,4.15)
        fork(path[idx],radial(a,z).normalized(),length,radii[idx]*rnd(.46,.73),3 if k%3==0 else 2)
    name='SM_'+kind+str(variant)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in (bark,heart,wet):mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',slots)
    for f in mesh.polygons:f.use_smooth=f.material_index!=1
    uv=mesh.uv_layers.new()
    for loop,pt in zip(uv.data,coords):loop.uv=pt
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    # One inexpensive convex collision hull follows the base and lower trunk.
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r*.94,depth=4.7,location=(0,0,1.35))
    hull=bpy.context.object
    hull.name='UCX_'+name+'_00'
    hull.display_type='WIRE'
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,
        axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    offset=Vec((['Oak','Ash','Willow'].index(kind)*24,(variant-1)*23,0))
    obj.location+=offset
    hull.location+=offset
for k in ('Oak','Ash','Willow'):
    for i in (1,2):tree(k,i)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Woodland.blend'))
