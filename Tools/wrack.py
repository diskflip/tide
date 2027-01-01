"""Stranded bladderwrack, mussels, and broken stone caught on the old route."""
from pathlib import Path
from random import Random
from mathutils import Vector
exec(Path(__file__).with_name('keep.py').read_text().split('# Single nave')[0])
mats=[bpy.data.materials.new(n) for n in ('Wrack','Dulse','Mussel','Lime','Shingle')]
rng=Random(1607)
rand=rng.uniform
def shell(x,y,z,l,m):
    a=rand(0,2*pi)
    w=l*rand(.38,.75)
    def ring(t,r):
        pts=[]
        for i in range(7):
            b=2*pi*i/7
            u=l*cos(b)*r
            v=w*sin(b)*r*(1-.28*cos(b))
            pts.append((x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z+w*t))
        return pts
    solid(ring(-.38,.86),ring(.41,1),m)
    solid(ring(.41,1),ring(.78,.5),m)

def weed(path,width,m):
    # Tapered ribbons with a raised midrib. The material is two-sided.
    for j,p in enumerate(path):
        t=j/(len(path)-1)
        v=Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])
        side=Vector((v.y,-v.x,0)).normalized()*width*(.12+sin(pi*t)**.58)*rand(.73,1.18)
        k=len(V)
        p=Vector(p)
        V.extend([p-side,p+Vector((0,0,width*.43)),p+side])
        if j:
            F.extend([[k-3,k-2,k+1,k],[k-2,k-1,k+2,k+1]])
            M.extend([m,m])

def fan(x,y,z,dir,n,scale):
    for i in range(n):
        a=dir+rand(-.93,.93)
        l=rand(.41,1.56)*scale
        path=[]
        for j in range(11):
            t=j/10
            u=l*t
            v=sin(10*t+i)*t*.11
            path.append((x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+.04+.041*sin(t*8+i)))
        weed(path,rand(.025,.084)*scale,i%2)

for k in range(3):
    for i in range(18):
        x,y=rand(-.87,.87),rand(-.3,.3)
        shell(x,y,.01,rand(.085,.36),4)
    for i in range(24):
        shell(rand(-.72,.72),rand(-.39,.39),.084,rand(.05,.126),2 if i%5 else 3)
    if k!=2:fan(-.29,0,.047,k*pi,13,1)
    finish('SM_Wrack'+str(k),0)

# Matted weeds snagged against the stair posts and the foot of each parapet.
for s in (-1,1):
    for i in (0,10,20,30):
        x=5.6+.42*i
        z=-37.3-.16*i
        for k in range(26):
            shell(x+rand(-.69,.69),s*rand(5.01,5.83),z+rand(-.08,.02),rand(.058,.173),2 if k%4 else 3)
        fan(x,5.28*s,z+.014,-s*1.75,12,1.13)
        for k in range(10):
            a=rand(-.55,.55)
            path=[(x+a,6.42*s,z+.84),(x+a,5.72*s,z+.93),(x+a,5.49*s,z+.74)]
            for n in range(9):
                path.append((x+a+.08*sin(n+k),s*(5.45-.06*n),z+max(.01,.67-.114*n)+rand(0,.046)))
            weed(path,.064,k%2)
finish('SM_HighWaterLine',0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Wrack.blend'))
