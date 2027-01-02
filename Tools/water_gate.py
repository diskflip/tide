"""Lower water postern. Metres relative to the existing pressure seal."""
from pathlib import Path
from random import Random
src=Path(__file__).with_name('keep.py').read_text()
helpers=Path(__file__).with_name('guardroom.py').read_text()
exec(src.split('# Single nave')[0].replace('[4.8,2.1,1.7,2.4,4.2,1,1]','scales')
     .replace('bpy.ops.export_scene.fbx(', 'bpy.ops.export_scene.fbx(use_triangles=True,mesh_smooth_type="FACE",')
     .replace('b.segments=2','b.segments=3 if bevel>.02 else 1'))
exec(helpers[helpers.index('scales=['):helpers.index('def chest')])
stone,trim,iron=15,16,17
scales.extend([3.1,1.68,1.35])
mats.extend(bpy.data.materials.new(n) for n in ['Fieldstone','Limestone','Forged'])
ash=lightstone=trim
sides=(-1,1)
# The wall thickness is also the window seat. Narrower postern within the old seal.
box(-11,0,-4,22,28,7.82,stone)
box(-11,0,-.095,22,24,.19,paving)
exec(src[src.index('# Landing and broad'):src.index("finish('SM_Keep'")])
for s in sides:
    box(-11,10.92*s,3,22,2.14,6.1,stone)
    box(-1,3.05*s,3,2,2.44,6.1,stone)
    box(-1,10.45*s,3,2,3.2,6.1,stone)
    box(-1,6.56*s,.42,2,4.62,.84,stone)
    box(-1.16,6.56*s,.84,2.28,4.87,.18,trim)
    box(-16,5.65*s,3,6,8.85,6,stone)
    box(-20.5,8*s,3,3,5,6,stone)
    for i in range(3):
        cyl(-6,18*s,-8+i*12,7.65,12.1,stone,48)
        cyl(-6,18*s,-2+i*12,7.94,.66,trim,48)
    cyl(-15,45*s,1,9.21,36,stone,48)
    box(-11,17*s,-4,22,14,20,stone)
    for j in range(3):
        box(-.12,s*(10.1+j*2),6,.92,1.05,13,trim,top=.68)
box(-11,0,10.7,22,30,9.6,stone)
box(-11,0,14.96,22.8,31,.68,trim)
box(-21.9,0,3,.4,23,6,stone)
for i in range(20):
    h=.154*(i+1)
    box(-13.3-.33*i,0,h/2,.34,2.48,h,trim)
box(-20.7,0,1.51,2.25,11,3.1,stone)
arch(-13.3,0,2,1.23,.3,.63,stone,cap=5.98)
for y in (-6.56,0,6.56):
    arch(-7.47,y,2.6,3.29,0,11.1,stone,.64,36,cap=6)
    r=2.30 if y else 1.84
    arch(-1,y,2.32,r,0,2,stone,.73,32,cap=6)
finish('SM_LockVault',.005)

# Worn voussoirs and turned load bearing piers. Rib joints break up the soffit.
for x in (-2.24,-7.48,-12.62):
    for s in sides:
        y=s*3.28
        for z,Z,r,R in [(0,.24,.88,.87),(.23,.44,.86,.7),(.43,.54,.72,.72),(.53,2.2,.64,.58),(2.19,2.32,.66,.66),(2.31,2.55,.65,.85),(2.54,2.69,.88,.88)]:
            cyl(x,y,(z+Z)/2,r,Z-z,trim,32,R)
        for Y in (y,s*9.84):
            box(x,Y,2.66,1.12,1.14,.23,trim)
        box(x,9.82*s,1.29,1.02,1.05,2.59,stone)
    for y in (-6.56,0,6.56):
        for i in range(19):
            a,b=i*pi/19+.001,(i+1)*pi/19-.001
            r=rand(2.91,2.95)
            slab(x,rand(.58,.63),[(y+R*cos(t),2.59+.64*R*sin(t)) for t,R in [(a,r),(b,r),(b,3.36),(a,3.36)]],trim)
for y in (-6.56,0,6.56):
    r=2.30 if y else 1.84
    for x in (-2.055,.04):
        surround(x,y,2.32,r,.36,17,.73)
        for s in sides:
            for j in range(5):
                box(x+rand(-.014,.014),y+s*(r+.18),.232+j*.464,.27,.36,.465,trim)
surround(-12.95,0,2,1.23,.32,13)
finish('SM_LockRibs',.033)

# Gate slides into the wall with its dogs and winding hub.
box(-.65,0,2.1,.4,3.94,4.24,wood)
for j in range(13):
    y=(j-6)*.296
    box(-.89,y,2.1,.1,.29,4.21,iron)
    for z in (.19,.52,1.7,2.91,3.23):
        boss(-1.031,y,z,.038,bronze)
for z in (.19,.52,1.7,2.91,3.23):
    box(-.98,0,z,.107,3.87,.16,iron)
for s in sides:
    box(-1.07,s*1.47,1.63,.135,.17,3.27,iron)
    for z in (.86,2.43):
        box(-1.16,s*1.45,z,.19,1.07,.16,iron)
        box(-1.21,s*1.4,z,.22,.21,.31,bronze)
arch(-1.23,0,1.7,.42,.054,.071,bronze,steps=48,full=True)
for j in range(6):
    a=j*pi/3
    slab(-1.22,.062,[(r*cos(a)-q*sin(a),1.7+r*sin(a)+q*cos(a)) for r,q in [(0,-.028),(.55,-.028),(.55,.028),(0,.028)]],iron)
boss(-1.21,0,1.7,.151,bronze)
finish('SM_Sluice',.009)

for s in sides:
    y=6.56*s
    arch(-.24,y,2.32,2.15,.18,.32,iron,.73)
    for k in range(-3,4):
        h=1.4+1.6*(1-(k*.63/2.2)**2)**.5
        box(-.23,y+k*.63,.91+h/2,.16,.067,h,iron)
        for z in (1.56,2.32):
            box(-.32,y+k*.63,z,.095,.146,.146,iron)
            boss(-.37,y+k*.63,z,.037)
    for z in (.98,1.56,2.32):box(-.23,y,z,.16,4.62,.09,iron)
    for z in (1.2,2.32):
        cyl(-2.24,s*3.28,z,.636 if z<2 else .67,.082,iron,36)
    x,y=-2.97,3.14*s
    box(-2.76,y,2.49,.48,.07,.07,iron)
    cyl(x,y,2.22,.102,.42,glow,12)
    for z in (2,2.44):cyl(x,y,z,.157,.058,bronze)
    cyl(x,y,2.525,.165,.135,iron,16,.038)
    for i in range(6):cyl(x+.113*cos(i*pi/3),y+.113*sin(i*pi/3),2.22,.014,.44,iron,8)
    for j in range(8):
        x=-2.75-j*1.22
        box(x,s*1.93,.007,1.214,.253,.015,hide)
        for k in range(12):box(x+.1*(k-5.5),1.93*s,.019,.034,.246,.028,iron)
        for t in sides:box(x,1.93*s+t*.13,.018,1.214,.036,.034,iron)
    barrel(-8.56,s*9.13,0)
    barrel(-9.34,s*9.25,0,.82)
    for dy,h in [(0,.24),(.14,.12)]:
        candle(-2.16,s*(7.93+dy),.93,h)
box(-3.2,-2.14,.75,.62,.65,.16,wood)
for a in sides:box(-3.2,-2.14+a*.254,.415,.62,.086,.83,wood)
finish('SM_LockGear',.004)
# Match the stepped towers above the curtain without stretching their foundations.
for s in sides:
    for x,y,r,base,h in [(-15,45,8.95,35,49),(-28,30,9.76,48,75),(-58,19,5.57,-18,71),(-28,19,5.57,44,71)]:
        cyl(x,y*s,(base+h)/2,r,h-base,0,40)
        for z in range(base+3,h,7):
            cyl(x,y*s,z,r+.23,.62,1,40)
            cyl(x,y*s,z-.45,r+.12,.27,2,40)
    for y in (2.99,9.37):
        box(.13,s*y,6.3,1.12,1.37,13.2,stone,top=.72,shift=-.15)
        for z in (3.88,7.24,12.86):
            box(.12,s*y,z,1.32,1.55,.34,trim)
    for y in (5,6.56,8.12):
        arch(.21,s*y,9.73,.68,.21,.48,trim,1.54,16)
        for k in sides:box(.16,s*y+k*.785,7.88,.48,.21,3.72,trim)
        box(.034,s*y,8.03,.09,1.34,3.87,iron)
        for k in sides:box(.1,s*y+.34*k,8.04,.06,.14,3.48,2)
for z in (5.72,11.66,13.09):box(.125,0,z,.71,25,.37,trim)
arch(.26,0,2.32,2.28,.55,.65,trim,.73)
for s in sides:box(.27,s*2.55,1.17,.65,.56,2.34,trim)
finish('SM_PosternButtress',.035)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/WaterGate.blend'))
