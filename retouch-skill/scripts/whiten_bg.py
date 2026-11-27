"""Lift only the background to pure white (255), using a soft person matte. Subject pixels untouched."""
import sys, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
def whiten(inp, out, grow=2):
    im = Image.open(inp).convert('RGB')
    m = remove(im, session=new_session('isnet-general-use'), only_mask=True)
    if grow: m = m.filter(ImageFilter.MaxFilter(2*grow+1))          # keep a hair of margin around the subject
    a = np.asarray(m).astype(float)[..., None] / 255
    x = np.asarray(im).astype(float)
    y = x + (1 - a) * (255 - x)                                       # background -> 255, partial at soft edges
    Image.fromarray(np.clip(y, 0, 255).round().astype(np.uint8)).save(out)
if __name__ == '__main__': whiten(sys.argv[1], sys.argv[2])
