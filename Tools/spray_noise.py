"""Periodic density, distortion and turbulence for windblown spray."""
from PIL import Image
import numpy as np

rng = np.random.default_rng(415)
k = np.fft.fftfreq(1024)*1024
radius = np.hypot(k[:,None], k)
def noise(power):
    white = np.fft.fft2(rng.standard_normal(radius.shape))
    field = np.fft.ifft2(white/(64+radius**2)**power).real
    return field/field.std()
rgb = np.stack([noise(.74),noise(.98),noise(.61)],axis=2)
Image.fromarray(np.clip(128+44*rgb,0,255).astype('uint8')).save('Builds/T_Mist.png')
