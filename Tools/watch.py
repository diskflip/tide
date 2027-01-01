"""Fortress upper works and gate watch. Uses the same metre grid as Keep."""
from pathlib import Path
source=Path(__file__).with_name('keep.py').read_text()
exec(source.split('# Single nave')[0].replace('4.2,1,1]','4.2,1,1,1,1,1,1]'))
cloth,hide,linen,water=range(7,11)
mats.extend(bpy.data.materials.new(n) for n in ['Wool','Hide','Linen','Runoff'])
def drum(x,y,r,h,base,cap):
    n=32
    cyl(x,y,(base+h)/2,r,h-base,stone,n)
    for z in [base+1,(h+base)/2,h-8,h-3]:
        cyl(x,y,z,r+.34,.56,trim,n)
        cyl(x,y,z-.39,r+.15,.2,iron,n)
    cyl(x,y,h-1.6,r+.2,2.7,trim,n,r+1.03)
    cyl(x,y,h,r+1.14,.74,trim,n)
    for j in range(n):
        a=2*pi*j/n
        def radial(d,z,w,b,t,m,top=1):
            box(x+d*cos(a),y+d*sin(a),z,w,b,t,m,a,top)
        radial(r+.54,h-1.68,1.25,.68,2.65,trim,1.36)
        if j%2==0:
            radial(r+.28,h+1.49,1.72,r*.208,2.45,stone)
            radial(r+.28,h+2.76,1.92,r*.22,.38,trim,.84)
            radial(r,h-5.5,.44,.82,3.72,iron)
            radial(r+.23,h-5.5,.05,.19,3.11,glow if j%6==0 else bronze)
            if j%4==0:
                radial(r,(base+h-8)/2,2.28,1.65,h-8-base,trim,.64)
    if cap:
        cyl(x,y,h+3,r*.87,6,stone,n,r*.71)
        cyl(x,y,h+6,r*.76,.58,bronze,n)
        cyl(x,y,h+9,r*.74,6,iron,n,.96)
        for i in range(1,5):
            cyl(x,y,h+6+i*1.2,(r*.74*(5-i)+i)/5+.12,.19,bronze,n)
        cyl(x,y,h+12,1.11,1.6,bronze,12,.21)

# A stepped curtain, corbel galleries and a high central donjon.
box(-37,0,12,25,185,41)
box(-41,0,21,32,68,57)
box(-18,0,23,18,32,15)
for s in (-1,1):
    for y in range(34,92,5):
        box(-24.9,y*s,10.5,4,2.45,37,trim,top=.48,shift=-.52)
        box(-24,y*s,34.2,2.3,2.7,3.8,trim)
        box(-23.5,y*s,26.1,.28,1,4.25,iron)
    for z in [12,21,30.5,32.2]: box(-24,61*s,z,1.94,63,.66,trim)
    for x,y,r,h,b,cap in [(-6,18,7.6,32,20,False),(-15,45,9.2,40,18,True),
                          (-34,91,12,37,-9,False),(-32,67,7,31,-9,False),
                          (-27,30,10,51,-9,True),(-50,34,11,45,-9,False),
                          (-17,10,6,41,21,True)]:
        drum(x,s*y,r,h,b,cap)
    for y in (3,7):
        box(-8.9,s*y,23,1,1.2,14,trim)
    for z in (16.3,27.8,30.45): box(-8.9,s*6,z,1.22,12,.54,trim)
    for y in (2,5,8):
        arch(-8.3,s*y,24,1.1,.24,.46,trim,1.9,12)
        box(-8.58,s*y,22,.92,2.1,4,iron)
        for offset in (-.44,.44): box(-8.08,s*y+offset,22,.08,.26,3.4,glow)
    for y in range(1,14,3): box(-.82,y*s,16.85,1.93,1.6,2.18,trim)
drum(-42,0,15,61,48,True)
# Channelled stone scuppers.
for s in (-1,1):
    for y in (4.1,9.6,13.3):
        box(.57,s*y,13.58,2,.66,.64,trim)
        box(1.58,s*y,13.59,.06,.42,.34,iron)
finish('SM_Citadel',0)

# Rounded, tapered sections, for garments and padded bedding.
def roundel(x,y,levels,m,n=16):
    for (z,w,d),(Z,W,D) in zip(levels,levels[1:]):
        def ring(z,w,d):return [(x+w*cos(i*2*pi/n),y+d*sin(i*2*pi/n),z) for i in range(n)]
        solid(ring(z,w,d),ring(Z,W,D),m)
for s in [-1,1]:
    for x in [-6.9,-11.5,-14.2,-18.6]:
        y=s*8.46
        for a in [-1,1]:
            for b in [-1,1]:
                cyl(x+a*1.03,y+b*.49,1.08,.052,2.16,bronze,10)
                cyl(x+a*1.03,y+b*.49,2.18,.083,.1,bronze,10,.04)
        for z in (.42,1.75):
            box(x,y,z,2.16,1,.12,iron)
            box(x,y,z+.127,2,.98,.18,linen,top=.96)
            box(x+.27,y,z+.205,1.37,1.015,.12,cloth,top=.965)
            box(x-.73,y,z+.267,.42,.75,.16,linen,top=.79)
            for dx in (.66,.76):box(x+dx,y,z+.269,.04,1,.012,hide)
            box(x+.29,y-s*.505,z-.016,1.34,.045,.48,cloth)
        box(x+1.36,y,.26,.51,.91,.52,hide)
        for b in [-1,1]:box(x+1.36,y+b*.32,.263,.54,.058,.55,bronze)
for x,y,w,d in [(-6.33,-6,.57,2.18),(-3.2,-2.14,.62,.65)]:
    h=.46 if x<-5 else .83
    box(x,y,h-.08,w,d,.16,hide)
    for a in [-1,1]:box(x,y+a*d*.39,h/2,w,.086,h,iron)
finish('SM_Barracks',.019)

# Watchman's plated harness, sallet, bevor, wool mantle and articulated arm.
x,y=-3.32,2.29
for s in [-1,1]:
    Y=y+s*.159
    box(x+.04,Y,.083,.36,.15,.16,hide)
    roundel(x,Y,[(.14,.088,.079),(.38,.1,.095),(.52,.092,.096),(.92,.138,.132)],iron)
    cyl(x,Y,.51,.116,.094,bronze)
roundel(x,y,[(.59,.26,.35),(.96,.17,.207),(1.36,.227,.32),(1.49,.154,.19)],cloth)
roundel(x,y,[(.92,.19,.23),(1.12,.201,.258),(1.34,.254,.321),(1.48,.173,.24)],iron)
for z in [.95,1,1.33]:roundel(x,y,[(z,.263 if z>1.1 else .211,.324 if z>1.1 else .25),(z+.027,.26 if z>1.1 else .212,.324 if z>1.1 else .25)],bronze)
roundel(x-.144,y,[(.18,.145,.419),(1.34,.152,.38),(1.52,.124,.19)],cloth)
for s in [-1,1]:
    roundel(x,y+s*.288,[(1.29,.179,.14),(1.48,.165,.13),(1.535,.091,.086)],iron)
    cyl(x,y+s*.29,1.3,.174,.028,bronze)
roundel(x,y+.34,[(.82,.079,.073),(1.07,.11,.104),(1.38,.114,.116)],hide)
roundel(x,y,[(1.43,.205,.195),(1.62,.16,.145),(1.73,.143,.125),(1.84,.095,.086),(1.89,.018,.015)],iron)
for z,r,m in [(1.62,.17,bronze),(1.681,.177,iron),(1.718,.18,bronze)]:
    cyl(x,y,z,r,.026,m)
box(x+.137,y,1.658,.045,.21,.043,cloth)
box(x+.171,y,1.649,.038,.019,.11,bronze)
finish('SM_Watchman',.006)
box(.27,-.075,0,.57,.145,.156,iron)
for X in [.24,.41,.53]:box(X,-.075,0,.046,.16,.175,bronze)
box(.59,-.075,0,.16,.16,.162,hide)
cyl(.61,-.075,0,.038,.47,bronze)
finish('SM_Lever',.012)
roundel(-3.23,-2.27,[(.83,.175,.15),(1.22,.18,.185),(1.33,.14,.148)],hide)
for z in [.94,1.2]:cyl(-3.23,-2.27,z,.189,.034,bronze)
cyl(-3.28,-1.97,1.06,.104,.39,glow)
for z in [.87,1.26]:cyl(-3.28,-1.97,z,.126,.063,bronze)
finish('SM_Kit',.006)
for s in (-1,1):
    for y in (4.1,9.6,13.3):
        for i in range(3):
            x=1.59
            Y=y*s+(i-1)*.12
            for j in range(12):
                t=j/12
                T=(j+1)/12
                def point(t):return (x+(.81+.13*i)*t,Y,13.57-20*t*t)
                X,_,Z=point(t)
                U,_,H=point(T)
                box(X,Y,(Z+H)/2,.048,.143,Z-H,water,shift=U-X)
finish('SM_Runoff',0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Watch.blend'))
