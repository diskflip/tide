"""An arming sword and oak trestle. Blade along +X, guard at origin."""
from pathlib import Path
src=Path(__file__).with_name('keep.py').read_text().split('# Single nave')[0]
exec(src.replace('bpy.ops.export_scene.fbx(', 'bpy.ops.export_scene.fbx(use_triangles=True,mesh_smooth_type="FACE",').replace('[4.8,2.1,1.7,2.4,4.2,1,1]','[.48,.16,.28,.21,.23,.78,1.5]'))
mats=[bpy.data.materials.new(n) for n in ('Steel','Hone','BlueSteel','Gilt','Cord','Oak','Felt')]
steel,edge,black,gold,wrap,wood,felt=range(7)
# Taper and distal taper. Material transitions follow the grind and fuller.
sections=[]
for x,w,h,g in [(0,.031,.0048,1),(.045,.03,.0046,1),(.18,.027,.0042,1),(.51,.021,.0037,.94),(.635,.018,.0031,.62),(.676,.0167,.0029,0),(.78,.011,.002,0),(.83,.006,.0015,0),(.864,.00019,.00014,0)]:
    section=[]
    for s in (1,-1):
        for y,t in [(-1,.05),(-.88,.37),(-.43,.97),(-.36,1),(-.27,1-.31*g),(0,1-.48*g),(.27,1-.31*g),(.36,1),(.43,.97),(.88,.37),(1,.05)]:
            section.append((x,w*y*s,h*t*s))
    sections.append(section)
for a,b in zip(sections,sections[1:]):
    solid(a,b,steel)
    M[-22:]=[edge,steel,edge,steel,black,black,steel,edge,steel,edge,edge]*2
# Inlaid compass rose and double gold lines in the channel.
for side in (1,-1):
    z=side*.00295
    for y in (-.0033,.0033):
        box(.061,y,z,.083,.00068,.00046,gold)
        box(.244,y,z,.161,.00065,.00038,gold)
    for i in range(8):
        a=i*pi/4
        box(.131+.004*cos(a),.004*sin(a),z,.007,.001,.00041,gold,a)
    for x in (.109,.131,.153,.33):box(x,0,z,.003,.003,.0005,gold,pi/4)
# Octagonal quillons flare toward the tips.
for s in (-1,1):
    def guard(y,x,w,h):
        return [(x+a*w,y*s,b*h) for a,b in [(-1,-.61),(-.67,-1),(.67,-1),(1,-.61),(1,.61),(.67,1),(-.67,1),(-1,.61)]]
    prev=guard(0,0,.016,.012)
    for y,x,w,h,m in [(.033,0,.011,.01,black),(.038,0,.012,.011,gold),(.087,.009,.006,.007,black),(.106,.016,.008,.008,black),(.111,.018,.009,.009,gold),(.12,.021,.012,.01,black),(.124,.022,.011,.009,gold)]:
        end=guard(y,x,w,h)
        solid(prev,end,m)
        prev=end
    for z,r,h,m in [(.012,.021,.005,gold),(.015,.017,.004,black),(.017,.011,.002,gold),(.018,.008,.002,black)]:
        cyl(0,0,z*s,r,h,m,12)
    for i in range(4):box(0,0,.0192*s,.015 if i%2==0 else .01,.00145,.00065,gold,i*pi/4)
# Oval leather grip with raised binding and turned ferrules.
def lathe(x,r,m):
    def ring(X,R):return [(X,R*cos(i*pi/16),R*.78*sin(i*pi/16)) for i in range(32)]
    for (X,R),(Y,S) in zip(zip(x,r),zip(x[1:],r[1:])):solid(ring(X,R),ring(Y,S),m)
lathe([-.014,-.04,-.124,-.155],[.018,.017,.013,.014],wrap)
for i in range(28):
    x=-.022-.00455*i
    r=.0179-.0046*min(i/22,1)
    lathe([x,x-.001,x-.0037,x-.00455],[r,r+.0008,r+.0007,r],gold if i in (0,1,26,27) else wrap)
for x in (-.016,-.148):
    lathe([x+.003,x,x-.003],[.017,.019,.017],gold)
# Wheel pommel with recessed fields and cardinal points.
for s in [-1,1]:
    for z,r,h,m in [(.005,.033,.011,black),(.011,.032,.003,gold),(.013,.029,.002,steel),(.015,.026,.003,black),(.017,.009,.004,gold)]:
        cyl(-.18,0,s*z,r,h,m,48)
    for i in range(16):
        a=i*pi/8
        box(-.18+.015*cos(a),.015*sin(a),s*.0166,.017 if i%4==0 else .01,.0016,.001,gold,a)
finish('SM_Sword',0)

# Thick planks with pegged trestles, iron straps, faded wool and selvedge.
for i in range(4):
    box(0,(i-1.5)*.168,.831,1.72,.166,.078,wood)
for s in (-1,1):
    x=.605*s
    box(x,0,.73,.124,.65,.13,wood)
    box(x,0,.082,.147,.672,.15,wood)
    for t in (-1,1):
        box(x,.211*t,.427,.128,.128,.67,wood,top=.8)
        for z in (.178,.652):box(x,.211*t,z,.146,.146,.055,black)
        box(x,t*.335,.84,.086,.012,.112,black)
        cyl(x,t*.299,.873,.013,.008,gold,10)
    box(x,0,.875,.084,.675,.01,black)
    box(0,s*.295,.752,1.31,.042,.096,wood)
box(0,0,.285,1.52,.116,.165,wood)
box(0,0,.884,1.34,.462,.019,felt)
for s in (-1,1):
    for d in (.193,.205):box(0,s*d,.894,1.31,.005,.002,gold)
    for i in range(50):box(s*.679,(i-24.5)*.009,.877,.035,.005,.009,felt)
finish('SM_Table',.002)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Sword.blend'))
