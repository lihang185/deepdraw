"""Bake OpenSKP material tint into image pixels without the SketchUp SDK.

HSL is evaluated in image RGB space, not linear-light space. Old MFC files
have no decoded colorize mode in the pinned parser; use HSL shift there to
preserve image colour variation. This is an approximation of SDK colorization.
"""
import colorsys
from io import BytesIO

import numpy as np
from PIL import Image


def _to_hls(rgb):
    high, low = rgb.max(axis=-1), rgb.min(axis=-1)
    delta = high-low
    light = (high+low)*0.5
    saturation = np.divide(delta, 1-np.abs(2*light-1),
                           out=np.zeros_like(light), where=delta > 0)
    safe = np.where(delta > 0, delta, 1)
    r, g, b = np.moveaxis(rgb, -1, 0)
    sector = rgb.argmax(axis=-1)
    hue = np.where(sector == 0, (g-b)/safe,
                   np.where(sector == 1, (b-r)/safe+2, (r-g)/safe+4))/6
    hue = np.where(delta > 0, hue % 1, 0)
    return hue, light, saturation


def _from_hls(hue, light, saturation):
    # Piecewise HSL->RGB, with hue offsets for R/G/B.
    k = (hue[..., None]*12 + np.array([0., 8., 4.])) % 12
    wave = np.maximum(-1, np.minimum(np.minimum(k-3, 9-k), 1))
    amplitude = saturation*np.minimum(light, 1-light)
    return light[..., None]-amplitude[..., None]*wave


def bake_texture(material):
    """Return original bytes for plain textures, lossless PNG for tinted ones.

Alpha is preserved byte-for-byte and material opacity remains independent.
No files are written. Each material is baked independently even when its
embedded source image is shared with differently tinted materials.
"""
    source = material['texture']['data']
    if not material['colorized']:
        return source
    mode = material['colorize_type'] if material['colorize_type_known'] else 0
    if mode not in (0, 1):
        raise ValueError('Unsupported OpenSKP texture colorize mode: {}'.format(mode))
    with Image.open(BytesIO(source)) as image:
        rgba = np.array(image.convert('RGBA'))
    # Fully transparent pixels should not bias the visible texture's average.
    weights = rgba[..., 3].astype(np.float64)
    total = weights.sum()
    if total == 0:
        return source
    average = [np.sum(rgba[..., channel]*weights)/total/255 for channel in range(3)]
    base_h, base_l, base_s = colorsys.rgb_to_hls(*average)
    target = material['color'][:3]
    if len(target) != 3 or any(not 0 <= v <= 255 for v in target):
        raise ValueError('Invalid OpenSKP texture tint')
    target_h, target_l, target_s = colorsys.rgb_to_hls(*(v/255 for v in target))
    for start in range(0, rgba.shape[0], 128):
        block = rgba[start:start+128]
        hue, light, saturation = _to_hls(block[..., :3].astype(np.float64)/255)
        light = np.clip(light+target_l-base_l, 0, 1)
        if mode == 0:
            hue = (hue+target_h-base_h) % 1
            saturation = np.clip(saturation+target_s-base_s, 0, 1)
        else:
            hue = np.full_like(hue, target_h)
            saturation = np.full_like(saturation, target_s)
        rgb = _from_hls(hue, light, saturation)
        block[..., :3] = np.rint(np.clip(rgb, 0, 1)*255).astype(np.uint8)
    output = BytesIO()
    Image.fromarray(rgba, 'RGBA').save(output, format='PNG')
    return output.getvalue()
