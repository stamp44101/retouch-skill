"""Uniform backdrop finish for NBP full-body shots (Maël-like target).
Neutralises backdrop tint and gradient, then sets: top backdrop 254, floor 252, darkest reflection ~225. Subject untouched."""
import sys, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
S = new_session('isnet-general-use')
TOP, FLOOR, REFL = 254., 252., 225.
def field(ch, a, rowfill):
    H, W = ch.shape
    fill = np.where(a > .3, rowfill, ch)
    sm = Image.fromarray(fill.clip(0,255).astype(np.uint8)).resize((W//8, H//8))
    sm = sm.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(12)).resize((W, H))
    return np.asarray(sm).astype(float)
def run(inp, out):
    im = Image.open(inp).convert('RGB'); x = np.asarray(im).astype(float); H, W = x.shape[:2]
    m = remove(im, session=S, only_mask=True).filter(ImageFilter.MaxFilter(5))
    a = np.asarray(m).astype(float) / 255
    feet = np.where((a > .5).any(1))[0].max()
    B = np.stack([field(x[..., c], a, np.percentile(x[..., c], 95, axis=1)[:, None]) for c in range(3)], -1)
    n = np.clip(x / np.maximum(B, 1), 0, 1.2).mean(2)             # neutral, 1 = backdrop
    up = (a < .1); up[int(feet - .1*H):] = False
    n = n / max(np.median(n[up]), .5)
    y0 = feet - .05*H
    T = np.where(np.arange(H) < y0, TOP, FLOOR)[:, None].astype(float)
    T = np.asarray(Image.fromarray(T.repeat(W,1).astype(np.uint8)).filter(ImageFilter.GaussianBlur(H*.02))).astype(float)
    zone = (np.arange(H)[:, None] > feet - .02*H) & (a < .3)
    p5 = np.percentile(n[zone], 5) if zone.sum() > 500 else .97
    k = np.clip((1 - REFL/FLOOR) / max(1 - p5, 1e-3), 1, 4)
    floorw = np.clip((np.arange(H) - (feet - .04*H)) / (.03*H), 0, 1)[:, None]
    dev = np.clip(1 - n, 0, 1) * (1 + (k-1)*floorw)
    bgv = T * np.clip(1 - dev, 0, 1)
    bg = np.repeat(bgv[..., None], 3, -1)
    y = a[..., None]*x + (1-a[..., None])*bg
    Image.fromarray(np.clip(y, 0, 255).round().astype(np.uint8)).save(out, quality=95)
    print(out, 'k', round(float(k),2))
if __name__ == '__main__':
    for i in range(1, len(sys.argv), 2): run(sys.argv[i], sys.argv[i+1])
