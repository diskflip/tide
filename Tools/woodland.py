"""Drowned English woodland. Bare oak, ash and pollarded willow, in metres."""
import bpy
from mathutils import Vector as Vec
from math import sin,cos,pi
from pathlib import Path
from random import Random

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
materials=[bpy.data.materials.new(k) for k in ('Bark','Heartwood','TideMark')]

def radial(a,z=0):
    return Vec((cos(a),sin(a),z))

def limb(points,radii,sides,root=False,snap=False):
    # Interpolate structural curves before transporting the bark frame.
    rings=[]
    for i,p in enumerate(points):
        if i and sides>=10:
            q=points[i-1]
            mid=(q+p)*.5625-(points[max(i-2,0)]+points[min(i+1,len(points)-1)])*.0625
            rings.append((mid,(radii[i-1]+radii[i])*.5))
        rings.append((p,radii[i]))
    seam=rnd(0,6)
    distance=rnd(0,3)
    wraps=max(.08,round(radii[0]*3.6) if radii[0]>.27 else radii[0]*4.2)
    for i,(p,r) in enumerate(rings):
        axis=(rings[min(i+1,len(rings)-1)][0]-rings[max(0,i-1)][0]).normalized()
        u=axis.orthogonal().normalized() if not i else (u-axis*u.dot(axis)).normalized()
        v=axis.cross(u)
        start=len(verts)
        for j in range(sides):
            a=j*2*pi/sides
            # Broad root flutes run out into narrow, twisting bark ridges.
            flare=max(0,1-max(0,p.z)/3.1) if sides>=32 else 0
            ridge=(.074+.21*flare)*cos(7*a+seam+distance*.44)
            wave=.048*sin(4*a+distance)+.034*sin(17*a+seam+distance*.72)
            chip=axis*r*rnd(-.34,.69) if snap and i==len(rings)-1 else Vec()
            verts.append(p+(u*cos(a)+v*sin(a))*r*(1+ridge+wave+rnd(-.018,.018))+chip)
        if i:
            h=distance
            distance+=(p-rings[i-1][0]).length/1.43
            for j in range(sides):
                a=start+j
                b=start+(j+1)%sides
                faces.append((a-sides,b-sides,b,a))
                w=wraps/sides
                coords.extend([(w*j,h),(w*(j+1),h),(w*(j+1),distance),(w*j,distance)])
                slots.append(2 if root or p.z<1.08 else 0)
        if i==0 or i==len(rings)-1:
            ids=list(range(start,start+sides))
            if not i:ids.reverse()
            faces.append(ids)
            slots.append(1)
            coords.extend((.4*cos(2*pi*j/sides),.4*sin(2*pi*j/sides)) for j in ids)

def fork(p,d,length,r,depth):
    path=[p]
    n=[3,5,7,9,11][depth]
    snapped=depth>0 and rng.random()<(.26 if broken else .087)
    for i in range(n):
        d=(d+radial(rnd(0,6.28),rnd(-.56,.54))*crook+Vec((0,0,lift))).normalized()
        path.append(path[-1]+d*length*rnd(.72,1.24)/n)
    taper=.48 if snapped else (.34 if depth else .036)
    radii=[r*(1-(1-taper)*(i/n)**.82)*(1.22 if i==0 else rnd(.95,1.055)) for i in range(n+1)]
    limb(path,radii,[4,6,9,14,18][depth],snap=snapped)
    if not depth:return
    spin=rnd(0,6.28)
    for k in range(1 if snapped else 2 if depth==1 else 3):
        idx=n-2 if snapped else n-k*(n//3)
        axis=(path[idx]-path[idx-1]).normalized()
        lateral=radial(spin+k*2.4,rnd(-.5,.63))
        way=(axis+lateral*(.59 if k==0 else 1.18)).normalized()
        fork(path[idx],way,length*rnd(.49,.73),radii[idx]*(.78 if k else .9),depth-1)
    if depth in (1,2) and not snapped:
        for j in (1,3):
            fork(path[j],(d+radial(spin+j*2.9,.24)).normalized(),length*rnd(.19,.4),r*.21,0)

def tree(kind,variant):
    global rng,rnd,crook,lift,verts,faces,coords,slots,broken
    rng=Random(279+variant+ord(kind[0])*37)
    rnd=rng.uniform
    verts,faces,coords,slots=[],[],[],[]
    height,r,crook,lift,boughs={'Oak':(11.8,1.14,.35,.036,9),'Ash':(17,.61,.195,.083,10),
                               'Willow':(5.2,.94,.29,.064,10)}[kind]
    broken=variant==3 and kind!='Willow'
    if variant==2:height*=.78;r*=.78
    if broken:height*=.56;boughs=4
    path=[Vec((0,0,-1.9)),Vec()]
    lean=radial(rnd(0,6.28))*rnd(.045,.14)*(2.5 if variant==3 else 1)
    for i in range(1,16):
        path.append(path[-1]+(lean+radial(rnd(0,6.28))*crook*.53+Vec((0,0,1)))*height/15)
    radii=[r*1.41,r*1.36]+[r*(1.03-(.48 if broken else .81)*(i/15)**1.32)*rnd(.95,1.05) for i in range(1,16)]
    if kind=='Willow':radii[-4:]=[r*.85,r*1.03,r*1.15,r*.81]
    limb(path,radii,48,snap=True)
    for i in range(9):
        a=i*2*pi/9+rnd(-.22,.22)
        span=r*rnd(2.4,4.85)
        bend=rnd(-.34,.34)
        roots=[path[2],radial(a)*r*.68+Vec((0,0,1.03*r)),radial(a+.08)*r*1.29+Vec((0,0,.53*r)),
               radial(a+bend)*span*.66+Vec((0,0,.18)),radial(a+bend*.48)*span+Vec((0,0,-.42)),radial(a+bend)*span*1.17+Vec((0,0,-2.3))]
        limb(roots,[r*.44,r*.49,r*.37,r*.23,r*.12,r*.035],16,True)
        tip=roots[3]+radial(a+rnd(-1.2,1.2),-.24)*r*1.32
        limb([roots[2],roots[3],tip,tip+radial(a,-1.65)*r],[r*.23,r*.18,r*.115,r*.021],10,True)
    for k in range(boughs):
        a=k*2.4+rnd(-.52,.52)
        idx=14+k%3 if kind=='Willow' else 6+round(10*k/(boughs-1))
        z={'Willow':rnd(.6,3.2),'Oak':rnd(-.09,1.18),'Ash':rnd(.38,1.67)}[kind]
        length=rnd(3.4,6.5) if kind!='Willow' else rnd(2.8,5.4)
        if broken:length*=.48
        fork(path[idx],radial(a,z).normalized(),length,radii[idx]*rnd(.38,.65),2 if broken else 4 if k%3==0 else 3)
    name='SM_'+kind+str(variant)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in materials:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',slots)
    for f in mesh.polygons:f.use_smooth=f.material_index!=1
    uv=mesh.uv_layers.new()
    for loop,pt in zip(uv.data,coords):loop.uv=pt
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r*.95,depth=5.2,location=(0,0,1.5))
    hull=bpy.context.object
    hull.name='UCX_'+name+'_00'
    hull.display_type='WIRE'
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,
        axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    offset=Vec((['Oak','Ash','Willow'].index(kind)*32,(variant-1)*32,0))
    obj.location+=offset
    hull.location+=offset
for k in ('Oak','Ash','Willow'):
    for i in (1,2,3):tree(k,i)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Woodland.blend'))
