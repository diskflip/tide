"""Loft the three strand fish from lateral photo measurements, in metres."""
from math import pi,sin,cos,sqrt
from pathlib import Path
import bpy,bmesh
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('Scales')

# Source x, dorsal edge, ventral edge, half thickness. Photos measured at 520 px wide.
def fish(species,name,height,length,outline,iris,fork):
    verts=[]; faces=[]; coords=[]
    nose=outline[0][0]
    sign=1 if outline[-1][0]>nose else -1
    tail=abs(outline[-1][0]-nose)/length
    def profile(x):
        px=nose+sign*x*length
        for a,b in zip(outline,outline[1:]):
            if sign*(px-b[0])<=.00001:break
        f=max(0,min(1,(px-a[0])/(b[0]-a[0])))
        top,bot,r=[p+(q-p)*f for p,q in zip(a[1:],b[1:])]
        taper=max(0,(x-tail+.047)/.047)**2
        inset=(bot-top)*.24*taper
        return top+inset,bot-inset,r*(1-.88*taper)
    def point(x,y,z,u,v):
        verts.append((x-.5,y,z))
        coords.append((u,1-v))
    def grid(rows,cols,wrap=False):
        start=len(verts)-rows*cols
        for i in range(rows-1):
            for j in range(cols if wrap else cols-1):
                a=start+i*cols+j
                b=start+i*cols+(j+1)%cols
                faces.append((a,b,b+cols,a+cols))
    def flank(x,y):
        top,bot,r=profile(x)
        return r*sqrt(max(.0,1-y*y))/length
    def skin(x,y,z):
        top,bot,r=profile(x)
        mid=(top+bot)/2
        # Straighten the photographed pose at the backbone, leaving the jaw and belly asymmetric.
        centre=[248+21*(1-x/tail),148-23*x/tail,145-8*x/tail][species]
        world_y=(.32*(centre-mid)+y*(bot-top)*.5)/length
        point(x,world_y,z,(nose+sign*x*length)/520,(mid-y*(bot-top)*.486)/height)
    for i in range(101):
        x=tail*i/100
        for j in range(48):
            a=j*pi/24
            skin(x,cos(a),profile(x)[2]*sin(a)/length)
    grid(101,48,True)
    faces.extend([tuple(range(48)),tuple(range(4800,4848))])
    # Raised cornea and iris follow the sloping cheek.
    ex,ey,er=iris
    for i in range(11):
        radius=.001+.999*i/10
        for j in range(32):
            a=j*pi/16
            x=abs(ex+er*radius*cos(a)-nose)/length
            top,bot,_=profile(x)
            y=(top+bot-2*(ey+er*radius*sin(a)))/(bot-top)
            skin(x,y,flank(x,y)+(.001+.009*(1-radius**2))*(1 if i<10 else -.5))
            u,v=coords[-1];coords[-1]=(u+2,v)
    grid(11,32,True)
    # Thin, overlapping gill plate, rolled back at its trailing edge.
    for i in range(26):
        y=-.83+1.53*i/25
        for j in range(7):
            t=j/6
            x=[.195,.214,.189][species]-.05*y*y-.052*(1-t)
            skin(x,y,flank(x,y)+(.007*sin(pi*i/25)*t-.001))
    grid(26,7)
    def fan(start,end,rays):
        for i in range(4*rays+1):
            t=i/(4*rays)
            a,b=start(t),end(t)
            rib=.5+.5*cos(2*pi*rays*t)
            for j in range(8):
                f=j/7
                x,y,z=[v+(w-v)*f for v,w in zip(a,b)]
                point(x,y,z+.004*sin(f*pi)+.0016*rib*f,1.01+.98*t,f)
        grid(4*rays+1,8)
    def edge(x,s):
        skin(x,s,0)
        coords.pop()
        return verts.pop()[1]
    span=[.165,.264,.18][species]
    fan(lambda t:(tail-.022+.014*abs(2*t-1),edge(tail,0)+(t-.5)*.034,0),
        lambda t:(1-fork*sin(pi*t)**1.2-.005*sin(pi*18*t)**2,edge(tail,0)+(t-.48)*span,.012*sin(3*pi*t)),18)
    def fin(s,x,l,h,lean,rays):
        fan(lambda t:(x+l*t,edge(x+l*t,s)*.85,0),
            lambda t:(x+l*t+lean,edge(x+l*t,s)+s*h*(1-t)**.75*(.82+.18*sin(t*5))*(.93+.07*cos(2*pi*t*rays)),.004),rays)
    if species==0:
        fin(1,.28,.14,.05,.075,10)
        fin(1,.57,.09,.03,.045,8)
        for i in range(5):
            for side in (-1,1):fin(side,.675+i*.029,.019,.011,.01,3)
    elif species==1:fin(1,.21,.44,.055,.08,28)
    else:
        fin(1,.37,.13,.054,.086,12)
        fin(1,.71,.048,.016,.023,6)
    fin(-1,.58,.114,.036,.074,11)
    fin(-1,.34,.062,.025,.102,8)
    def shoulder(x,y):
        return (x,edge(x,y),flank(x,y)+.002)
    fan(lambda t:shoulder(.221+.018*t,.02-.34*t),
        lambda t:shoulder(.392-.058*t+.019*sin(pi*t),-.16-.46*t),13)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    uv=mesh.uv_layers.new()
    for loop in mesh.loops:uv.data[loop.index].uv=coords[loop.vertex_index]
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(mesh);bm.free()
    for f in mesh.polygons:f.use_smooth=True
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(root/'Exports'/(name+'.fbx')),use_selection=True,
        axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',use_triangles=True)
    obj.location.y=.55*species

fish(0,'SM_Silverling',390,356,[
(380,272,275,2),(366,259,278,9),(349,248,282,13),(322,235,284,17),
(288,224,281,21),(253,216,276,22),(212,210,270,21),(177,210,262,17),
(142,216,255,13),(112,228,247,8),(83,237,242,3)],(353,264,8),.102)
fish(1,'SM_CopperBream',346.67,577,[
(463,175,193,5),(452,156,205,14),(438,136,212,22),(415,114,217,32),
(391,92,221,37),(361,77,224,41),(320,62,224,45),(271,53,222,47),
(219,56,214,46),(164,64,204,40),(111,78,190,31),(68,95,161,19),
(32,101,145,13),(4,104,141,10)],(404,131,11),.071)
fish(2,'SM_ReefPike',292.5,454,[
(33,149,154,3),(45,143,164,9),(66,134,171,14),(90,121,174,20),
(112,108,176,24),(149,101,178,27),(182,95,177,29),(215,95,174,29),
(260,97,170,25),(295,101,166,21),(340,107,157,16),(380,116,151,12),
(409,121,153,10)],(55,143,5),.046)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/StrandFish.blend'))
