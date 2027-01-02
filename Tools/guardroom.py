"""Guardroom fitted to the existing keep. Same metre grid and gate datum."""
from pathlib import Path
from random import Random
src=Path(__file__).with_name('keep.py').read_text().split('# Single nave')[0]
exec(src.replace('b.segments=2','b.segments=1').replace('[4.8,2.1,1.7,2.4,4.2,1,1]','scales').replace('bpy.ops.export_scene.fbx(', 'bpy.ops.export_scene.fbx(use_triangles=True,mesh_smooth_type="FACE",'))
scales=[3.4,2.1,1.1,1.2,4.2,1,1,1.75,.72,.56,.65,1.1,1.4,.64,.5]
wood,cloth,linen,hide,ash,lightstone,wax,brass=range(7,15)
mats.extend(bpy.data.materials.new(n) for n in ['Oak','Wool','Linen','Hide','Ashlar','Chalk','Wax','Gilt'])
rng=Random(733)
rand=rng.uniform
def boss(x,y,z,r,m=brass):
    def ring(X,R):return [(X,y+R*cos(j*pi/5),z+R*sin(j*pi/5)) for j in range(10)]
    solid(ring(x,r),ring(x-r*.68,r*.64),m)
def surround(x,y,z,r,w,n,scale=1):
    for j in range(n):
        a=pi*j/n+.002
        b=pi*(j+1)/n-.002
        q=rand(-.026,.026)
        outer=r+w+(.12 if j==n//2 else q)
        slab(x+q,.255,[(y+t*cos(v),z+t*sin(v)*scale) for v,t in ((a,r),(b,r),(b,outer),(a,outer))],lightstone if j%5 else ash)
def courses(x,left,right,bottom,rows,h):
    for j in range(rows):
        y=left
        while y<right-.02:
            size=rand(.59,1.22)
            if right-y<size+.36:size=right-y
            box(x+rand(-.026,.026),y+size/2,bottom+h*(j+.5),.21,size-.014,h-.014,rng.choice([ash,ash,ash,lightstone]))
            y+=size
def barrel(x,y,z,s=1):
    # Individually curved oak staves and raised hoops.
    for i in range(16):
        a=i*pi/8+.006
        b=(i+1)*pi/8-.006
        def stave(h,r):
            return [(x+s*R*cos(t),y+s*R*sin(t),z+s*h) for t,R in [(a,r),(b,r),(b,r-.024),(a,r-.024)]]
        for h,H,r,R in [(0,.22,.308,.353),(.22,.48,.353,.366),(.48,.76,.366,.35),(.76,.97,.35,.309)]:
            solid(stave(h,r),stave(H,R),wood)
    for h,r in [(.058,.328),(.235,.364),(.735,.363),(.912,.33)]:
        cyl(x,y,z+s*h,r*s,.048*s,iron,24)
    cyl(x,y,z+s*.932,.296*s,.038*s,wood)
    cyl(x+.13*s,y,z+.958*s,.04*s,.026*s,hide,10)
def candle(x,y,z,h):
    cyl(x,y,z+.019,.072,.038,bronze,20,.105)
    cyl(x,y,z+.034+h/2,.046,h,wax,16,.041)
    for j in range(5):
        a=rand(0,2*pi)
        d=rand(.027,h*.73)
        cyl(x+.041*cos(a),y+.041*sin(a),z+h+.03-d/2,.009,d,wax,7)
    cyl(x,y,z+h+.052,.006,.041,iron,6)
    cyl(x,y,z+h+.082,.021,.059,glow,9,.003)
def chest(x,y):
    for i in range(5):box(x,y,.08+i*.083,1.14,.565,.08,wood)
    for i in range(10):
        a=i*pi/10
        b=a+pi/10-.008
        slab(x,1.14,[(y+r*cos(t),.455+.66*r*sin(t)) for t,r in [(a,.296),(b,.296),(b,.253),(a,.253)]],wood)
    for s in (-1,1):
        arch(x+s*.57,y,.455,.012,.273,.033,wood,.66,12)
        for a in (-.418,.418):
            box(x+a,y+s*.285,.25,.072,.025,.43,iron)
            for z in (.092,.242,.394):cyl(x+a,y+s*.3,z,.021,.032,bronze,8)
    for a in (-.418,.418):arch(x+a,y,.455,.293,.023,.076,iron,.66,16)
    for z in (.075,.442):box(x,y,z,1.19,.61,.048,iron)
    box(x,y-.315,.42,.115,.029,.154,bronze)
    box(x,y-.331,.415,.024,.014,.049,iron)
def bedding(x,y,z,w,d,h,m,fall=0):
    # Tufted, compressed linen with turned down wool at the aisle.
    nx,ny=24,17
    for i in range(nx+1):
        for j in range(ny+1):
            u,v=i/nx,j/ny
            a,b=2*u-1,2*v-1
            edge=(1-a**6)*(1-b**6)
            fold=.011*sin(29*u+4*v)+.009*sin(20*v+9*u)
            sag=fall*max(0,(v-.78)/.22)**1.35
            k=len(V)
            V.append((x+w*a*.5+.017*sin(v*9),y+d*(min(v,.80 if fall else 1)-.5)+.017*sin(u*24),z+h*edge+fold-sag))
            if i and j:
                F.append([k-ny-2,k-1,k,k-ny-1]);M.append(m)
def cot(x,y):
    for a in (-1,1):
        for b in (-1,1):
            cyl(x+a*1.06,y+b*.47,.59,.061,1.18,wood,10)
            for z in (.11,.45,.92,1.13):cyl(x+a*1.06,y+b*.47,z,.068,.052,iron,10)
        box(x,y+a*.48,.393,2.14,.095,.225,wood)
        for i in range(6):box(x+a*1.06,y+(i-2.5)*.156,.66,.066,.149,.62 if a<0 else .365,wood)
    box(x,y,.53,2.06,.935,.178,linen,top=.93)
    bedding(x,y,.613,2,.94,.059,linen)
    bedding(x-.739,y,.664,.47,.77,.143,linen)
    bedding(x+.258,y+.09,.68,1.43,1.41,.052,cloth,.39)
    for a in (-.33,-.255):box(x+a,y+.532,.48,.028,.023,.344,hide)

# Deep stone embrasures, fitted banding and bolts through the compression rings.
for s in (-1,1):
    y=s*6.8
    courses(-2.12,y-3.32,y+3.32,0,2,.256)
    for j in range(9):
        box(-1.28,y+(j-4)*.742,.724,2.28,.735,.154,lightstone)
    for x,z,w,h,m in [(-2.326,.56,.138,.105,ash),(-2.362,.646,.145,.063,lightstone),(-2.42,.786,.067,.045,bronze)]:
        box(x,y,z,w,6.72,h,m)
    surround(-2.47,y,5.06,3.41,.476,27)
    arch(-2.546,y,5.06,3.358,.073,.126,bronze,steps=36)
    arch(-2.444,y,5.06,3.926,.109,.199,ash,steps=36)
    for a in (-1,1):
        for i in range(11):
            box(-2.445+rand(-.014,.014),y+a*3.612,.82+(i+.5)*.385,.27,.413,.378,lightstone)
        for i in range(14):
            box(-1.16,y+a*3.29,.78+(i+.5)*.306,1.69,.157,.298,ash if i%3 else lightstone)
        for j in range(11):
            y1=y+a*3.233
            boss(-.404,y1,.97+.384*j,.042)
        box(-.32,y+a*3.215,2.925,.134,.178,4.32,iron)
    for i in range(33):
        a=(i+.5)*pi/33
        boss(-.447,y+3.20*cos(a),5.06+3.20*sin(a),.045)
    for z in (1.78,5.06):
        box(-.353,y,z,.14,6.54,.099,iron)
        box(-.427,y,z-.031,.023,6.5,.017,brass)
        for k in (-1,1):
            box(-.447,y+k*1.67,z,.079,.257,.248,bronze)
            for a in (-1,1):
                for b in (-1,1):boss(-.494,y+k*1.67+a*.082,z+b*.075,.024)
    for k in (-1,1):
        box(-.368,y+1.67*k,4.306,.097,.081,7.02,iron)
        for z in (1.01,3.24,4.95,6.6,7.74):
            box(-.369,y+1.67*k,z,.198,.177,.131,bronze)
            boss(-.473,y+1.67*k,z,.037)
    # Bundled shafts and stepped capitals on the old gate piers.
    for yy,r in [(10.73,.33),(11.24,.23),(3.038,.196)]:
        for j in range(16):
            cyl(-2.45,yy*s,.49+j*.494,r,.485,lightstone if j%4 else ash,14)
        for z,f,h,m in [(.17,1.44,.34,ash),(.411,1.33,.13,lightstone),(.56,1.19,.11,bronze),(4.87,1.15,.127,lightstone),(5.01,1.27,.117,bronze),(5.19,1.43,.213,lightstone),(8.12,1.3,.22,ash)]:
            cyl(-2.45,yy*s,z,r*f,h,m,14)
    for x in (-7.5,-12.2,-16.7):
        cot(x,s*8.6)
        chest(x+1.34,s*7.57)
    barrel(-3.28,s*9.37,0,.976)
    barrel(-3.95,s*9.15,0,.77)
    barrel(-3.12,s*8.66,0,.9)
    for j in range(3):
        candle(-2.15-.05*j,s*(8.88+.216*j),.802,.155+j*.068)
    # Gate lantern caps and riveted iron cage.
    for z in (2.39,2.56,2.89,3.24,3.41):
        cyl(-2.69,s*2.94,z,.284,.054,iron,20)
    for j in range(14):
        a=j*pi/7
        cyl(-2.69+.245*cos(a),s*2.94+.245*sin(a),2.907,.014,.985,iron,8)
    cyl(-2.69,s*2.94,3.532,.329,.237,bronze,18,.112)
    # Projecting blind arcade behind the bunks.
    # Continuous backing behind the vault arcade.
    box(-11.04,s*10.39,5.44,18.12,.53,11.16,stone)
    for j in range(8):
        box(-11.04,s*10.1,.211+j*.403,18.12,.39,.39,ash)
    for z in (3.22,5.55,7.31,7.51,9.44):
        box(-11.04,s*10.01,z,18.12,.34,.155,ash)
    for x in (-17.9,-10.6,-5.5):
        lamp(x,s*9.69,3.98,.149)
    for j in range(5):
        xx=-19.85+j*3.65
        for z,r,h in [(.297,.474,.594),(2.94,.31,4.72),(5.34,.422,.206),(5.55,.529,.22)]:
            cyl(xx,s*9.86,z,r,h,lightstone,12)
        if j==4:continue
        k=len(V)
        surround(0,0,5.55,1.53,.35,17)
        for n in range(k,len(V)):
            a,b,c=V[n]
            V[n]=(xx+1.825+b,s*(9.92+a),c)
# Door reveal, jointed jambs and heavy archivolt.
surround(-2.461,0,3.62,2.466,.425,23)
arch(-2.536,0,3.62,2.409,.067,.151,bronze,steps=32)
for s in (-1,1):
    for j in range(9):box(-2.45,s*2.675,.2+j*.402,.241,.42,.391,lightstone)
    for j in range(7):box(-1.71,s*2.39,.255+j*.517,1.27,.164,.509,ash)
# The wall behind the iron pressure shell, with deep recessed storage bays.
box(-19.62,0,6.85,.52,20.6,13.72,stone)
courses(-19.33,-10.12,10.12,0,28,.401)
for z in (6.76,7.04,9.55,10.8,11.16):
    box(-19.09,0,z,.53,20.3,.228,ash)
for y in (-9.23,-5.4,-1.8,1.8,5.4,9.23):
    for z,w,h,m in [(3.26,.31,6.52,ash),(6.49,.43,.28,lightstone),(6.81,.48,.21,bronze),(8.97,.29,4.19,lightstone)]:
        cyl(-18.94,y,z,w,h,m,12)

for y in (-7.2,-3.6,0,3.6,7.2):
    surround(-18.99,y,4.08,1.44,.334,17,1.52)
    for a in (-1,1):
        for i in range(10):
            box(-19.014,y+a*1.604,.20+i*.41,.399,.336,.399,lightstone)
    if abs(y)<4:
        chest(-18.33,y)
        continue
    for z in (.42,1.83,3.24):
        box(-18.54,y,z,.93,2.86,.169,wood)
        for a in (-1,1):box(-18.19,y+a*1.31,z+.59,.143,.137,1.38,wood)
    for j in range(3):
        barrel(-18.51,y+(j-1)*.858,.508,rand(.81,1.11))
        barrel(-18.51,y+(j-1)*.871,1.917,rand(.73,1.08))
# Table beside the gate for the original pickup. No bench at the player's feet.
box(-3.2,-2.14,.75,.62,.65,.16,wood)
for a in (-1,1):box(-3.2,-2.14+a*.254,.415,.62,.086,.83,wood)
# A few objects left by the watch on the deep window seat.
for x,y,z in [(-2.077,-5.12,.802),(-2.01,-5.32,.802),(-2.205,-5.43,.802)]:
    candle(x,y,z,rand(.12,.33))
chest(-3.31,5.02)
# Wool hangings sewn around a brass rail, with folded selvages and a
# crescent worked into the fabric. All embroidery follows the cloth surface.
def hanging(x,y,h,w,rot):
    def pos(u,v,offset=0):
        depth=.051*sin(u*31.416+.42*sin(v*7))+.018*cos(u*19+v*6)+offset
        across=w*(u-.5)
        return (x+depth*cos(rot)-across*sin(rot),y+depth*sin(rot)+across*cos(rot),h-v*w*2.09-.19*sin(pi*u)*v)
    def patch(u,v,U,V2,m,off):
        a=len(V)
        V.extend([pos(u,v,off),pos(u,V2,off),pos(U,V2,off),pos(U,v,off)])
        F.append([a,a+1,a+2,a+3]);M.append(m)
    for i in range(42):
        for j in range(34):
            patch(i/42,j/34,(i+1)/42,(j+1)/34,cloth,0)
        for v in (.055,.91,.93):patch(i/42,v,(i+1)/42,v+.009,bronze,.009)
    for u in (.046,.94):
        for j in range(24):patch(u,j/24,u+.012,(j+1)/24,bronze,.009)
    for i in range(40):
        a=pi*(.28+1.44*i/40)
        b=pi*(.28+1.44*(i+1)/40)
        k=len(V)
        for t,r in [(a,.285),(a,.285-.124*sin(pi*i/40)),(b,.285-.124*sin(pi*(i+1)/40)),(b,.285)]:
            V.append(pos(.5+r*cos(t),.38-r*sin(t)/2,.015))
        F.append([k,k+1,k+2,k+3]);M.append(brass)
    box(x,y,h+.035,.092,w+.31,.092,bronze,rot)
for y in (-3.6,0,3.6):hanging(-18.73,y,9.42,2.32,0)
for s in (-1,1):
    for x in (-4.03,-11.82,-15.93):
        hanging(x,9.54*s,7.25,1.45,-s*pi/2)
finish('SM_Guardroom',.007)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Guardroom.blend'))
