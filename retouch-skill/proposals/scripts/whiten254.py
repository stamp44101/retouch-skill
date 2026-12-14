"""Whiten the backdrop of a cropped angle to 254 (matches finish_bg's upper backdrop).
usage: python whiten254.py in.png out.png [in.png out.png ...]"""
import sys, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
S = new_session('isnet-general-use'); T = 254
def whiten(inp, out, grow=2):
    im = Image.open(inp).convert('RGB')
    m = remove(im, session=S, only_mask=True).filter(ImageFilter.MaxFilter(2*grow+1))
    a = np.asarray(m).astype(np.float32)[..., None]/255; x = np.asarray(im).astype(np.float32)
    Image.fromarray(np.clip(x+(1-a)*(T-x), 0, 255).round().astype(np.uint8)).save(out)
if __name__ == '__main__':
    a = sys.argv[1:]
    for i in range(0, len(a), 2): whiten(a[i], a[i+1])
