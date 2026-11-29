"""Bake 'boiling' frames of art.png: small wobble, posterize, tiny colour shift. Usage: bake_boil.py SRC OUTDIR"""
import sys
import numpy as np
from PIL import Image, ImageEnhance

src, out = sys.argv[1], sys.argv[2]
base = Image.open(src).convert("RGB")
W, H = base.size
a = np.asarray(base).astype(np.float32) / 255.0
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def noise(rng, cells):
    g = rng.uniform(-1, 1, (max(2, H // cells), max(2, W // cells))).astype(np.float32)
    return np.asarray(Image.fromarray(g, mode="F").resize((W, H), Image.BICUBIC))

def sample(img, xs, ys):
    xs = np.clip(xs, 0, W - 1.001); ys = np.clip(ys, 0, H - 1.001)
    x0 = xs.astype(np.int32); y0 = ys.astype(np.int32); fx = (xs - x0)[..., None]; fy = (ys - y0)[..., None]
    top = img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx
    bot = img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx
    return top * (1 - fy) + bot * fy

LEVELS, AMP = 6, 3.2
for i, (seed, hue, sat) in enumerate([(3, 0, 1.12), (11, 5, 1.2), (29, -5, 1.08), (47, 3, 1.25)]):
    rng = np.random.default_rng(seed)
    dx = noise(rng, 70) + 0.5 * noise(rng, 30)
    dy = noise(rng, 70) + 0.5 * noise(rng, 30)
    f = sample(a, X + dx * AMP, Y + dy * AMP)
    f = np.round(f * LEVELS) / LEVELS
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    im = ImageEnhance.Color(im).enhance(sat)
    if hue:
        h, s, v = im.convert("HSV").split()
        h = h.point(lambda p: (p + int(hue / 360 * 255)) % 256)
        im = Image.merge("HSV", (h, s, v)).convert("RGB")
    im.save(f"{out}/boil{i}.webp", "WEBP", quality=84, method=6)
    print(f"boil{i}.webp")
