"""Upper gatehouse and Norman great tower, aligned to the existing gate sill."""
from pathlib import Path
exec(Path(__file__).with_name('watch.py').read_text().split('# A stepped curtain')[0])

def arcade(x,y,z,r):
    # Recessed lancets with a narrow warm interior behind the jambs.
    box(x,y,z,.43,2*r,4.8,iron)
    for sign in (-1,1):
        box(x+.22,y+sign*r,z,.66,.38,5.1,trim)
        box(x+.23,y+sign*.33*r,z,.09,.15,4.27,glow)
    arch(x+.26,y,z+2.42,r,.31,.56,trim,1.55,12)
    box(x+.23,y,z-2.48,.89,2*r+.75,.43,trim)

# Gate turrets continue the two existing circular drums.
for s in (-1,1):
    drum(-6,s*18,7.45,64,30,False)
    drum(-7,s*18,4.2,73,64,True)
    drum(-15,s*45,8.8,61,38,False)
    drum(-28,s*30,9.45,79,50,True)
    for y in (5,10):
        box(-8,s*y,40,2.1,1.7,29,trim,top=.68)
    for z in (36,47):
        arcade(-7.77,2.51*s,z,1.33)
        arcade(-7.77,7.42*s,z,1.15)
box(-15,0,41,14,28,28)
for z in (31,41,53,54.7):box(-7.92,0,z,1.18,27,.84,trim)
for j in range(-4,5):
    box(-7.9,j*2.7,56,1.84,1.44,2.69)
    box(-7.9,j*2.7,57.34,2,1.67,.38,trim)

# Tall square donjon with stepped pilasters and four corner towers.
box(-43,0,73,34,43,53)
for z in (54,67,80,93,98,99.5):
    box(-43,0,z,35.6,44.5,.86,trim)
for y in (-16,-8,0,8,16):
    box(-25.58,y,74,3,2.33,49,trim,top=.67)
for z in (59,72,85,94):
    for y in (-12,-4,4,12):
        for dy in (-1.42,1.42):arcade(-25.87,y+dy,z,1.01)
for s in (-1,1):
    for x in (-58,-28):
        drum(x,19*s,5.35,109,48,False)
    for x in (-50,-42,-34):
        box(x,21.44*s,73,2.42,2.35,50,trim)
    for j in range(-5,6):
        box(-43+3*j,21*s,101,1.87,2.2,3.25,stone)
        box(-43+3*j,21*s,102.69,2.12,2.4,.39,trim)
    for j in range(-6,7):
        box(-43+17*s,j*3,101,2,1.87,3.25,stone)
        box(-43+17*s,j*3,102.69,2.33,2.16,.39,trim)
drum(-44,0,8.8,106,98,True)
finish('SM_HighKeep',0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/HighKeep.blend'))
