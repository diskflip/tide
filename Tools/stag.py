"""White hart. Model in deer proportions, scale the single mesh in Planet."""
import bpy, random
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector as V, Matrix
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(37)
rand=random.uniform
verts=[]; faces=[]; slots=[]
mats=[]
for name,color in [('Winter',(.8,.74,.62)),('Pearl',(.98,.94,.85)),('Dove',(.55,.49,.41)),('Velvet',(.25,.154,.082)),('Ivory',(.57,.4,.22)),('Onyx',(.017,.012,.009)),('Gilt',(.76,.39,.08)),('Lunar',(.35,.7,1)),('Amber',(.26,.096,.016)),('Inner',(.36,.215,.155))]:
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    mats.append(m)

def ring(points,last,mat):
    start=len(verts)
    verts.extend(points)
    now=list(range(start,len(verts)))
    if last:
        for i in range(len(now)):
            faces.append((last[i-1],last[i],now[i],now[i-1]))
            slots.append(mat)
    return now

def oval(p,r,mat=0,tilt=0,n=20):
    last=None
    for j in range(n//2+1):
        a=pi*(j/n*2-.5)*.998
        path=[]
        for i in range(n):
            t=2*pi*i/n
            x,y,z=r[0]*cos(t)*cos(a),r[1]*sin(t)*cos(a),r[2]*sin(a)
            path.append(V(p)+V((x*cos(tilt)-z*sin(tilt),y,z*cos(tilt)+x*sin(tilt))))
        last=ring(path,last,mat)

def tube(keys,mat=0,n=14,steps=4,flute=0):
    # Cubic centreline and parallel transported cross sections
    pts=list(map(V,keys))
    samples=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for j in range(steps):
            t=j/steps
            samples.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
    samples.append(pts[-1])
    last=None
    for i,k in enumerate(samples):
        axis=(samples[min(i+1,len(samples)-1)]-samples[max(0,i-1)]).xyz.normalized()
        u=axis.orthogonal().normalized() if not i else (u-axis*u.dot(axis)).normalized()
        v=axis.cross(u)
        path=[]
        for j in range(n):
            t=2*pi*j/n
            r=k.w*(1+flute*(sin(7*t+i*.13)+.5*sin(11*t-i*.21)))
            path.append(k.xyz+r*(u*cos(t)+v*sin(t)))
        last=ring(path,last,mat)
        if i in (0,len(samples)-1):
            faces.append(tuple(last if i else reversed(last)))
            slots.append(mat)

def make(name):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:mesh.materials.append(m)
    for f,s in zip(mesh.polygons,slots):
        f.material_index=s
        f.use_smooth=s!=7
    verts.clear();faces.clear();slots.clear()
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    return obj

# Sloping loin, deep brisket, withers, poll and tapered muzzle
oval((0,0,1.17),(.85,.321,.372),0,.065)
oval((.405,0,1.2),(.417,.378,.488),0,.29)
oval((-.541,0,1.205),(.368,.315,.36))
oval((.65,0,1.548),(.328,.298,.613),0,-.45)
oval((.847,0,1.84),(.244,.212,.37),0,-.27)
oval((.99,0,2.055),(.243,.167,.19),0,-.36)
oval((1.163,0,1.966),(.24,.103,.103),0,-.48)
oval((1.13,0,1.897),(.228,.098,.075),0,-.355)
oval((-.88,0,1.263),(.085,.074,.216),0,-.36)
feet=[]
for s in [-1,1]:
    y=s*.198
    oval((.42,y,1.22),(.199,.147,.382),0,-.265)
    oval((-.55,y,1.131),(.237,.162,.403),0,-.29)
    oval((1.061,.117*s,2.095),(.117,.061,.054),0,-.21)
    h=-.59-s*.183
    if s<0:
        # Flex the carpus and fold the pastern back beneath the lifted knee.
        tube([(.49,y,1.17,.162),(.495,y,.91,.125),(.64,y,.738,.092),(.863,y,.611,.069),(.89,y,.551,.064),(.838,y,.455,.047),(.759,y,.341,.038),(.749,y,.299,.052),(.73,y,.229,.043)])
        feet.append((.725,y,.152,-.84))
    else:
        tube([(.46,y,1.173,.165),(.387,y,.894,.12),(.418,y,.698,.075),(.441,y,.528,.061),(.439,y,.46,.048),(.416,y,.216,.039),(.41,y,.164,.055),(.454,y,.078,.049)])
        feet.append((.454,y,0,-.21))
    tube([(-.624,y,1.225,.197),(-.51,y,.94,.165),(-.487,y,.824,.116),(h-.081,y,.59,.075),(h-.114,y,.504,.062),(h-.09,y,.422,.043),(h,y,.179,.039),(h,y,.148,.053),(h+.047,y,.074,.044)])
    feet.append((h+.047,y,0,-.21))
body=make('Hart')
body.data.remesh_voxel_size=.009
bpy.ops.object.voxel_remesh()
def apply(kind,**settings):
    mod=body.modifiers.new(kind,kind)
    for k,v in settings.items():setattr(mod,k,v)
    bpy.ops.object.modifier_apply(modifier=mod.name)
apply('SMOOTH',factor=.82,iterations=6)
apply('DECIMATE',ratio=.19)
for f in body.data.polygons:f.use_smooth=True
for x,y,lift,angle in feet:
    for s in [-1,1]:
        # Cloven hoof with a sloping front wall and flat bearing surface.
        last=None
        for z,dx,rx,ry in [(0,.025,.079,.027),(.009,.025,.08,.028),(.066,.006,.067,.027),(.103,-.01,.046,.022),(.114,-.014,.032,.016)]:
            points=[]
            for j in range(20):
                t=j*pi/10
                w=dx+rx*cos(t)
                a=angle+.21
                points.append(V((x+w*cos(a)-(z-.06)*sin(a),y+s*(.025+dx*.14)+ry*sin(t),lift+.06+w*sin(a)+(z-.06)*cos(a))))
            last=ring(points,last,5)
            if z in (0,.114):
                faces.append(tuple(last if z else reversed(last)))
                slots.append(5)
        oval((x-.045,y+.03*s,.122+lift),(.022,.013,.033),3,-.32)
# Overlapping tapered locks follow the shoulder, ruff and belly.
for f in body.data.polygons:
    p=f.center
    x,y,z=p
    if z<.69 or z>2.125 or (x>1.005 and z>1.78):continue
    mane=x>.36 and z>.93
    if random.random()>(.49 if mane else .18):continue
    normal=f.normal
    length=rand(.106,.32) if mane else rand(.048,.107)
    if z>1.92:length*=.44
    fall=V((rand(-.42,.03) if mane else -.77,rand(-.135,.135),-1))
    r=length*rand(.033,.072)
    a=p-normal*r
    b=p+length*(normal*.105+fall*.29)
    c=p+length*(normal*.165+fall*.7)
    d=p+length*(normal*rand(.19,.36)+fall)
    tube([(*a,r*.52),(*b,r),(*c,r*.48),(*d,.0003)],random.choice([0,0,0,1,1,2]),5,1)
    if mane and random.random()<.32:
        w=V((rand(-.016,.016),rand(-.016,.016),0))
        tube([(*a,r*.44),(*(b+w),r*.47),(*(c+w*1.3),r*.21),(*(d+w*2+fall*.035),.0001)],1,4,1)
# Turn from the shoulders to look downhill, with the haunches in profile.
def turn(p,weight=1):
    pivot=V((.84,0,1.98))
    rot=Matrix.Rotation(.85*weight,3,'Z') @ Matrix.Rotation(.215*weight,3,'Y')
    return pivot+rot@(p-pivot)
def neck(p):
    t=min(1,max(0,(p.z-1.35)/.535))
    return turn(p,t*t*(3-2*t))
for v in body.data.vertices:v.co=neck(v.co)
verts[:]=[neck(v) for v in verts]
head_start=len(verts)
# Nose leather, chin and lip
oval((1.36,0,1.864),(.058,.082,.048),5,-.31)
oval((1.294,0,1.817),(.083,.075,.03),2,-.21)
for s in (-1,1):
    def pair(keys,*args):
        tube([(x,y*s,z,r) for x,y,z,r in keys],*args)
    pair([(1.389,0,1.817,.003),(1.356,.057,1.819,.003),(1.302,.083,1.827,.003),(1.245,.089,1.85,.001)],5)
    pair([(1.407,.026,1.863,.004),(1.398,.052,1.88,.012),(1.382,.073,1.873,.007)],3)
    oval((1.099,s*.143,2.052),(.055,.034,.035),5,-.23)
    oval((1.119,s*.163,2.052),(.029,.016,.026),8)
    oval((1.129,s*.172,2.052),(.022,.009,.019),5)
    oval((1.141,s*.178,2.061),(.005,.005,.005),1)
    pair([(1.035,.172,2.076,.004),(1.087,.181,2.096,.014),(1.143,.144,2.069,.012),(1.176,.108,2.037,.002)],1)
    pair([(.932,.12,2.089,.034),(.887,.232,2.115,.075),(.87,.331,2.149,.061),(.88,.476,2.21,.001)],0,22)
    pair([(.983,.165,2.093,.008),(.943,.246,2.116,.056),(.92,.319,2.153,.043),(.896,.431,2.194,.001)],9)
    pair([(1.052,.171,2.057,.003),(1.101,.181,2.022,.01),(1.135,.158,2.027,.008),(1.166,.113,2.006,.003)],2)
    pair([(1.053,.172,2.088,.002),(1.101,.174,2.091,.009),(1.137,.151,2.065,.006),(1.155,.129,2.041,.001)],3)
    # Sweep the cheek hair back from the orbital ridge.
    rng=random.Random(447+s)
    for j in range(270):
        t=rng.random()
        x=1.098-.188*t
        y=.133+.025*sin(t*pi)
        z=2.001+.117*t+rng.uniform(-.077,.015)
        length=rng.uniform(.045,.124)
        pair([(x,y-.044,z,.005),(x-.02,y,z-.008,.009),(x-.053,y+.022,z-.034,.006),
              (x-length,y+.027+rng.random()*.038,z-length*.68,.0004)],rng.choice([0,0,1,2]),5,1)
    # Swept beams with brows, bays, trez and forked crown
    beam=[(.93,.095,2.163,.083),(.855,.29,2.324,.091),(.76,.62,2.385,.077),(.698,.94,2.352,.068),(.59,1.29,2.46,.062),(.46,1.635,2.687,.049),(.402,1.738,2.951,.036),(.433,1.699,3.155,.021),(.52,1.58,3.31,.001)]
    pair(beam,3,32,7,.091)
    def tine(origin,offsets,r):
        x,y,z=origin[:3]
        k=rand(.81,1.23)
        keys=[(x,y,z,r)]+[(x+a*k,y+b*(2-k),z+c*k,r*w) for (a,b,c),w in zip(offsets,[.79,.48,.24,.012])]
        pair(keys,4,24,7,.094)
        return keys
    for i in range(1,6):
        a=beam[i]
        h=[0,.36,.565,.49,.74,.53][i]
        fork=tine(a,[(.09,-.108,h*.22),(.122,-.148,h*.54),(.095,-.112,h*.8),(.048,-.018,h)],.067-i*.004)
        if i in (2,4,5):
            tine(fork[2],[(0,-.08,.07),(-.04,-.126,.142),(-.064,-.132,.215),(-.07,-.107,.29)],.027)
    tine(beam[1],[(.224,.086,.031),(.405,.127,.105),(.509,.106,.23),(.525,.066,.35)],.052)
    for i in [3,4]:
        a=beam[i]
        tine(a,[(.09,.195,-.09),(.17,.41,-.123),(.215,.56,-.055),(.224,.654,.038)],.044)
    distal=tine(beam[4],[(-.037,.356,.022),(-.102,.707,.104),(-.126,1.002,.231),(-.096,1.133,.461)],.061)
    for j in (1,2,3):
        branch=tine(distal[j],[(.023,.093,.121),(.009,.105,.265),(-.016,.052,.403),(-.065,-.043,.494)],.037)
    tine(beam[6],[(-.028,.165,.052),(-.061,.281,.164),(-.073,.333,.31),(-.064,.308,.423)],.037)
    for origin,d in [(beam[6],1),(branch[2],1),(distal[2],-1)]:
        tine(origin,[(.057,d*.076,.018),(.11,d*.16,.068),(.123,d*.205,.145),(.093,d*.211,.22)],.025)
    for base in [distal[1],branch[1],beam[3],beam[5]]:
        tine(base,[(-.098,.064,.053),(-.147,.151,.134),(-.157,.213,.25),(-.12,.195,.347)],.031)
    for i in (1,4):
        a=V(beam[i][:3])
        direction=(V(beam[i+1][:3])-V(beam[i-1][:3])).normalized()
        r=beam[i][3]*1.21
        pair([(*(a+direction*t*r),w*r) for t,w in [(-.68,.96),(-.66,1.08),(-.53,1.08),(-.49,1),(.49,1),(.53,1.08),(.66,1.08),(.68,.96)]],6,32,1)
for i in range(10):
    tube([(.637+.024*cos(t)*(i%2),-1.29+.024*cos(t)*(1-i%2),2.371-.079*i+.054*sin(t),.007) for t in [j*pi/10 for j in range(21)]],6,8,1)
oval((1.044,0,2.249),(.076,.104,.134),6,.22)
oval((1.093,0,2.27),(.088,.099,.143),7,.29,8)
for i in range(head_start,len(verts)):
    p=verts[i]
    # Flaring beams and slight left/right variation.
    if abs(p.y)>.44:
        a=abs(p.y)-.44
        p.x+=.03*sin(p.z*14)*a+.062*sin(a*5)*a
        p.z+=.048*sin(p.y*5)*a+.022*sin(p.y*8+p.z*8)*min(1,a*4)+.023*sin(p.y*14)*a
        p.y*=1+.19*min(1,a)
    verts[i]=turn(p)
details=make('Crown')
bpy.context.view_layer.objects.active=body
bpy.ops.object.join()
body.name='SM_MoonStag'
mesh=body.data
uv=mesh.uv_layers.new()
for f in mesh.polygons:
    a=max(range(3),key=lambda i:abs(f.normal[i]))
    offset=[int(c*4) for c in f.center]
    for i in f.loop_indices:
        p=mesh.vertices[mesh.loops[i].vertex_index].co
        uv.data[i].uv=tuple(p[k]*4-offset[k] for k in ((a+1)%3,(a+2)%3))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/MoonStag.blend'))
bpy.ops.export_scene.fbx(filepath=str(root/'Exports/SM_MoonStag.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,use_triangles=True,mesh_smooth_type='FACE')
