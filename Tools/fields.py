"""Bake linear material inputs. Place NASA LROC 4k sRGB and LOLA 16 uint TIFFs in Builds as color and height."""
import numpy as np
from PIL import Image
from pathlib import Path

out = Path('Builds')
def pack(name, x, y, value):
    data = np.stack([.5+x, .5+y, value], -1)
    Image.fromarray(np.clip(data*255+.5,0,255).astype('uint8')).save(out/(name+'.png'))

# LOLA uses half-metre steps. Encode slopes along increasing longitude and latitude.
h = np.asarray(Image.open(out/'height.tif').convert('F').resize((4096,2048), Image.Resampling.LANCZOS))*.5
south, east = np.gradient(h, 2665.)
east /= np.maximum(.15,np.sin((np.arange(2048)+.5)*np.pi/2048))[:,None]
reflectance = np.asarray(Image.open(out/'color.tif').convert('L'),np.float32)/255
print(np.percentile(reflectance,[1,50,99]))
pack('T_Regolith',east,-south,reflectance)

# Periodic fields of wind-scoured sediment with scattered dark grains.
rng = np.random.default_rng(713)
n = 1024
def field(k, stretch=1):
    a = Image.fromarray(rng.standard_normal((k,k*stretch)).astype('f'))
    return np.asarray(Image.fromarray(np.tile(np.asarray(a),(3,3))).resize((3*n,3*n),Image.Resampling.BICUBIC))[n:2*n,n:2*n]

base = field(8)*.55+field(32)*.32+field(96)*.22
rills = abs(field(64,3)+base)*.3
grit = field(384)*.45+field(1024)*.35
relief = base+rills+grit+np.maximum(0,field(192)-1.55)*3
dx,dy = [(np.roll(relief,1,i)-np.roll(relief,-1,i))*.11 for i in (1,0)]
pack('T_Silt',dx,dy,.5+.21*base+.19*grit-.15*rills)
