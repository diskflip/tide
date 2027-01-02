"""Seaward curtain, inner ward and rain shadow of the water postern, in metres."""
from pathlib import Path
gate=Path(__file__).with_name('water_gate.py').read_text()
exec(gate.split('# The wall thickness')[0])
# Leave the room unchanged, carry a narrow service stair down the bank.
mats.extend(bpy.data.materials.new(n) for n in ('WetFloor','WetStep','WetBlock'))
scales.extend([4.2,1.68,3.1])
box(2.7,0,-5,5.4,5.4,9.8,20)
box(2.7,0,-.1,5.4,5.36,.2,18)
for i in range(43):
    top=-(i+1)*.16
    x=5.4+.42*(i+.5)
    box(x,0,top-3,.43,5.3,6,19)
    for s in sides:
        box(x,s*2.52,top-1.35,.43,.46,3.25,20)
for s in sides: box(2.7,s*2.52,.13,5.4,.46,.26,19)
shell=gate.split('# The wall thickness')[1].split('\n',1)[1].split("finish('SM_LockVault'")[0]
exec('\n'.join(l for l in shell.splitlines() if not l.startswith('exec(src[')))
finish('SM_SallySteps',.005)

wet,course,slot,lamp,slate=range(21,26)
mats.extend(bpy.data.materials.new(n) for n in ('SeaWall','Dress','Recess','Rushlight','Slate'))
scales.extend([4.3,2.3,1,1,3])
drops=[]
def drip(x,y,z,h,n,spread):
    for _ in range(n): drops.append((x+rand(-.055,.055),y+rand(-spread,spread),z,h))
def band(x,y,z,w,d,h):box(x,y,z,w,d,h,course)
def tower(x,y,r,h,b=-39,roof=False,near=False):
    n=112 if near else 72
    cyl(x,y,(b+h)/2,r,h-b,wet,n)
    toe=min(h-6,max(7,b+11))
    cyl(x,y,(b+toe)/2,r+4,toe-b,wet,n,r+.11)
    for z in (toe,toe+.55,h-4.9,h-.18):
        cyl(x,y,z,r+.44 if z<h-1 else r+1.23,.37,course,n)
    cyl(x,y,h-2.05,r+.21,3.8,wet,n,r+1.16)
    # Stone string courses cut the long exposed shafts at floor intervals.
    for z in range(int(toe+9),int(h-6),20):
        cyl(x,y,z,r+.23,.46,course,n)
        cyl(x,y,z-.31,r+.14,.18,course,n)
    count=int(2*pi*r/3.9)
    for j in range(count):
        a=2*pi*j/count
        def rad(d,z,w,l,H,m):
            box(x+d*cos(a),y+d*sin(a),z,w,l,H,m,a)
        rad(r+.63,h-2.65,1.18,.75,3.9,course)
        rad(r+.48,h+.75,1.32,2.38,1.59,wet)
        rad(r+.48,h+1.59,1.47,2.48,.2,course)
        if cos(a)>-.3:
            if near and j%4==0:
                rad(r-.28,(h+toe-5)/2,2.13,1.65,h-toe-5,wet)
                for k in range(int(toe),int(h-4),10):rad(r+.15,k,1.64,1.88,.42,course)
            for z in range(int(h-9),int(toe+3),-10):
                if (j%2 and z<h-10) or (near and j%4==0):continue
                rad(r-.14,z,.33,.48,2.45,slot)
                if near:
                    rad(r+.04,z+1.32,.44,.94,.24,course)
                    for direction in sides:
                        box(x+r*cos(a)-direction*.34*sin(a),y+r*sin(a)+direction*.34*cos(a),z,.27,.22,2.47,course,a)
                rad(r+.09,z-1.27,.48,.86,.19,course)
                if rand(0,1)<.23:rad(r+.052,z,.045,.15,2.03,lamp)
            if near:
                for z,R,H in [(toe,r+.39,toe+7),(h-.36,r+1.18,h-1)]:
                    for k in range(9):
                        t=a+rand(-.09,.09)
                        drops.append((x+R*cos(t),y+R*sin(t),z,H))
    if roof:
        cyl(x,y,h+1,r*.88,3,wet,n)
        cyl(x,y,h+2.53,r*.97,.35,course,n)
        cyl(x,y,h+8,r*.98,11,slate,n,r*.3)
        cyl(x,y,h+14,r*.31,1.3,course,n)
# Outside the little door: a service gallery carried by uneven lengths of buttress.
box(-11,0,-16,20,37,31,wet)
box(-12,0,25,21,41,20,wet)
box(-1.5,0,10.65,4.5,38,10.21,wet)
for y,length in [(-10.1,4.1),(-3.46,2.47),(3.43,2.32),(10.54,5.45)]:
    box(length*.5-.2,y,-4.4,length,1.48,20,wet,top=.83)
    band(length*.5-.2,y,5.49,length+.14,1.53,.44)
    for z in (1.38,4.3):band(length*.47-.17,y,z,length+.16,1.61,.22)
for j in range(-7,8):
    y=j*2.21
    for i in range(4):band(.94+i*.22,y,5.89+i*.31,1.02+i*.41,.74,.34)
    if j%3==0:box(.76,y,10.22,.24,.36,2.74,slot)
for z,d,w in [(5.63,1.47,.24),(7.23,3.41,.36),(7.71,3.23,.63),(14.67,1.98,.49)]:
    band(.72,0,z,d,33,w)
    for y in range(-9,10):
        drip(.72+d*.5-.075,y,z-w/2,z-w/2+(3 if abs(y)>2 else 0),9,.45)
for y in range(-15,17,4):
    box(-1.18,y,24.3,1.32,1.64,18,course,top=.68)
    box(-.93,y+1.7,27,.18,.68,3.38,slot)
for z in (17,31.76,34.73):band(-1.34,0,z,1.57,40,.49)
tower(1,-21,12.88,55,near=True)
tower(-5,24,12.1,76,near=True,roof=True)
finish('SM_OuterGallery',.044)

# Receding curtains. Vary the setbacks as well as the skyline.
for y0,y1,x,h in [(-310,-193,-48,38),(-193,-107,-23,54),(-107,-34,-12,46),(-34,47,-24,33),(47,131,-27,52),(131,235,-55,37)]:
    box(x-23,(y0+y1)/2,(h-50)/2,46,y1-y0,h+50,wet)
    for z in (6,h-5,h-.19):band(x,(y0+y1)/2,z,1.75,y1-y0,.57)
    for y in range(y0,y1,5):
        box(x,y,h+.92,1.82,3,2.08,wet)
        box(x+.01,y,h-9,.24,.52,2.8,slot)
        if (y-y0)%15==0:
            box(x,y,(h-26)/2,6,3.7,h+16,wet,top=.46,shift=-.8)
    tower(x+1,y0,14,h+rand(9,24),roof=y0 in (-107,47))
for x,y,r,h in [(-35,-231,17,60),(-8,-151,17,78),(-3,-61,16,69),(-16,88,18,86),(-42,164,16,54),(-55,234,18,69)]:
    tower(x,y,r,h,roof=h>60)
finish('SM_CurtainWard',0)
# The city and dominant keep sit well off the postern axis.
for x,y,w,d,h in [(-94,-86,99,219,84),(-87,-84,68,77,167),(-122,69,89,110,71),(-72,22,62,54,105),(-106,-173,70,54,118)]:
    box(x,y,(h-45)/2,w,d,h+45,wet)
    front=x+w/2
    for z in range(51,h-1,18):
        band(front,y,z,1.33,d,.56)
        for k in range(-int(d/2)+4,int(d/2)-2,5):
            box(front,y+k,z+5,.26,1.28,4.9,slot)
            if rand(0,1)<.34:box(front+.15,y+k,z+5,.08,.35,4.44,lamp)
    for k in range(-int(d/2),int(d/2),10):
        box(front,y+k,(h+26)/2,4.1,2.4,h-26,course,top=.69)
    for z in (h-4,h):band(x,y,z,w+2,d+2,.89)
    for s in sides:tower(front,y+s*d*.49,10,h+rand(8,32),roof=True)
tower(-92,-84,23,206,roof=True)
tower(-79,-56,11,186)
finish('SM_HillWard',0)

# Bake the first surface beneath each lip. Each group shares its drop's
# flight time, with two small secondary beads launched on contact.
from mathutils.bvhtree import BVHTree
verts,faces=[],[]
for obj in bpy.context.scene.objects:
    base=len(verts)
    verts.extend(v.co.copy() for v in obj.data.vertices)
    faces.extend([i+base for i in f.vertices] for f in obj.data.polygons)
bvh=BVHTree.FromPolygons(verts,faces)
uvs=[]
for x,y,z,limit in drops:
    hit,normal,idx,dist=bvh.ray_cast((x,y,z-.04),(0,0,-1),limit+12)
    if hit is None or dist<.34:continue
    seed=rng.randint(1,254)/256
    for j in range(3):
        i=len(V)
        r=rand(.008,.017) if j==0 else .009
        length=r*rand(1.7,3.1) if j==0 else r
        for dx,dy,dz in [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]:
            V.append((x+r*dx,y+r*dy,z+dz*length))
            uvs.append((seed+2*j,1-dist))
        for k in range(4):
            F.extend([[i+k,i+(k+1)%4,i+4],[i+(k+1)%4,i+k,i+5]])
me=bpy.data.meshes.new('SM_Eaves')
me.from_pydata(V,[],F)
me.materials.append(bpy.data.materials.new('Drops'))
layer=me.uv_layers.new(name='Flight')
for l in me.loops:layer.data[l.index].uv=uvs[l.vertex_index]
obj=bpy.data.objects.new(me.name,me)
bpy.context.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
print('Drip points',len(V)//18)
bpy.ops.export_scene.fbx(filepath=str(root/'Exports/SM_Eaves.fbx'),use_selection=True,mesh_smooth_type='FACE',bake_anim=False)
obj.select_set(False)
V.clear(); F.clear(); M.clear()
# Keep the original inner face and lifting pivot.
exec(gate.split('# Gate slides')[1].split('\n',1)[1].split("finish('SM_Sluice'")[0])
for j in range(-6,7):
    box(-.423,j*.296,2.1,.074,.289,4.2,wood)
    for z in (.23,.82,2.36,3.24):
        boss(-.274,j*.296,z,.042,bronze)
for z in (.23,.82,2.36,3.24):box(-.343,0,z,.103,3.82,.152,iron)
for s in sides:
    box(-.371,s*1.61,1.63,.12,.137,3.24,iron)
    box(-.358,s*.134,2,.081,.079,4,iron)
    for z in (1.12,2.07):box(-.327,s*1.58,z,.135,.61,.185,iron)
finish('SM_SeaHatch',.008)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/SeaWall.blend'))
