"""Bake a periodic wind spectrum into two slopes and a height channel."""
import numpy as np
from PIL import Image

size = 1024
kx, ky = np.meshgrid(np.fft.fftfreq(size)*size, np.fft.fftfreq(size)*size)
k = np.maximum(.001, np.hypot(kx, ky))
direction = (kx*.94 + ky*.34)/k
spectrum = np.exp(-(13/k)**2 - (k/285)**2) * (.07+direction**4)/k**4
white = np.random.default_rng(106).normal(size=(size,size))
waves = np.fft.fft2(white)*np.sqrt(spectrum)
def field(signal):
    return np.fft.ifft2(signal).real

x, y = field(1j*kx*waves), field(1j*ky*waves)
height = field(waves)
rgb = np.stack((x/x.std(), y/x.std(), height/height.std()),axis=-1)
Image.fromarray(np.clip(128+39*rgb,0,255).astype('uint8')).save('Builds/T_Wind.png')
