"""Yew bow, linen string and grey goose arrows. Metres, arrow point at origin."""
from pathlib import Path
src=Path(__file__).with_name('sword.py').read_text()
exec(src.split('# Taper and distal')[0].replace('.78,1.5]', '.78,1.5,.35,.24,.74]'))
mats.extend(bpy.data.materials.new(n) for n in ('Linen','Hide','Heartwood'))
linen,hide,sap=7,8,9
def bow():
    def ring(z,r,w):
        return [(r*cos(i*pi/10),w*sin(i*pi/10),z) for i in range(20)]
    profile=[(0,.017,.016),(.085,.017,.016),(.113,.014,.021),(.18,.013,.022),(.34,.012,.018),(.54,.009,.014),(.72,.007,.009),(.77,.006,.007),(.79,.008,.008),(.807,.006,.005),(.82,.001,.001)]
    for s in (-1,1):
        for (a,r,w),(b,R,W) in zip(profile,profile[1:]):
            solid(ring(a*s,r,w),ring(b*s,R,W),wood)
            M[-20:]=[black if a>=.77 else sap if cos((i+.5)*pi/10)>.37 else wood for i in range(20)]
        for z,r,w,h,m in [(.091,.019,.019,.012,gold),(.102,.018,.021,.008,black),(.114,.016,.023,.005,gold),(.156,.015,.024,.004,gold),(.166,.015,.024,.009,wrap),(.177,.015,.024,.003,gold),(.746,.009,.011,.026,wrap),(.762,.009,.01,.005,gold),(.79,.009,.01,.005,linen)]:
            solid(ring(s*z,r,w),ring(s*(z+h),r,w),m)
        for i in range(7):
            z=s*(.119+.005*i)
            box(-.0146,0,z,.001,.003*(4-abs(3-i)),.005,gold)
    for i in range(25):
        z=(i-12)*.0072
        cyl(0,0,z,.019,.007,wrap if i%6 else hide,24,.018)
def shaft(x,X,r,R,m):
    def ring(t,d):return [(t,d*cos(i*pi/6),d*sin(i*pi/6)) for i in range(12)]
    solid(ring(x,r),ring(X,R),m)
def arrow():
    shaft(-.79,-.071,.0046,.0053,sap)
    shaft(-.091,-.047,.007,.006,black)
    shaft(-.048,0,.006,.00025,steel)
    for s in (-1,1):
        solid([(-.055,0,0),(-.06,s*.014,0),(0,0,0)],[(-.054,0,.003),(-.059,s*.014,.0003),(-.001,0,.0002)],edge)
    for x in (-.771,-.749,-.617,-.601,-.101):shaft(x,x+.007,.0057,.0057,wrap)
    for x in (-.754,-.61,-.095):shaft(x,x+.003,.0059,.0059,gold)
    for j in range(3):
        a=j*2*pi/3
        def barb(t,d):
            return [(-.747+.127*t+q,d*cos(a)-l*sin(a),d*sin(a)+l*cos(a)) for q,l in [(0,-.00045),(.004,-.00045),(.004,.00045),(0,.00045)]]
        for i in range(31):
            t=i/31
            solid(barb(t,.004),barb(t+.08,.005+.013*(1-t)**.65*min(1,(i+1)/3)),felt if j==1 else linen)
bow()
finish('SM_Yew',0)
arrow()
finish('SM_Bodkin',0)
shaft(0,1,.0013,.0013,linen)
finish('SM_String',0)
bow()
V[:]=[(z,.113-.17*(z/.82)**2+x,y+.02) for x,y,z in V]
box(0,-.057,.02,1.59,.002,.002,linen)
for j in range(4):
    i=len(V)
    arrow()
    V[i:]=[(x+.404,-.105-j*.039+y+.017*x,.018+z) for x,y,z in V[i:]]
finish('SM_BowKit',0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Archery.blend'))
