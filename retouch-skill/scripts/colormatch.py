"""colormatch.py — pull the garment colour of a retouch back to the original (no credits).
usage: python3 colormatch.py original_srgb.jpg retouch.png out.png
Default = match_hist (per-channel Lab quantile match of the main garment colours; trims under 8% left alone).
1. original is read through its embedded ICC profile → sRGB (what you see on a colour-managed screen)
2. garment mask = person (rembg isnet-general-use) minus skin / lips / hair (Lab hue rules)
3. garment colours of the original are split into k colour groups (k-means in Lab);
   the retouch garment is split into the same groups, and each group's median Lab is moved
   onto the original's (soft assignment, so prints and shading stay intact)
4. only garment pixels change (feathered mask); skin, hair and backdrop are untouched
"""
import io, argparse, numpy as np
from PIL import Image, ImageCms, ImageFilter
from skimage.color import rgb2lab, lab2rgb
from scipy import ndimage
from sklearn.cluster import KMeans
from rembg import new_session, remove
SRGB = ImageCms.createProfile('sRGB'); _sess = None

def load_srgb(path):
    im = Image.open(path); icc = im.info.get('icc_profile')
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode='RGB')
    return im.convert('RGB')

def garment_mask(im):
    """SegFormer clothes parse (no hair/skin/face) intersected with rembg person matte."""
    global _sess
    from parse import garment
    _sess = _sess or new_session('isnet-general-use')
    person = np.asarray(remove(im, session=_sess, only_mask=True)).astype(float) / 255
    m = garment(im) & (person > 0.5)
    return m, rgb2lab(np.asarray(im) / 255.)

def _robust(x):      # drop the 5% most extreme pixels (edges, leaks)
    med = np.median(x, 0); d = np.linalg.norm(x - med, axis=1)
    return x[d < np.percentile(d, 95)]

def _qmap(src, ref, vals):
    """map vals through the quantile function src→ref"""
    q = np.linspace(0, 100, 201)
    return np.interp(vals, np.percentile(src, q), np.percentile(ref, q))

def match_hist(orig_path, ret_path, out_path, strength=1.0, size=1600, channels=(0, 1, 2),
               k=4, min_share=0.08, trim_de=18.0):
    """Per-channel quantile matching (Lab) of the main garment colours.
    Trims and accessories (rope, bows, buttons: colours that make up <8% of the garment)
    are left untouched, and are kept out of the statistics."""
    o = load_srgb(orig_path); r = load_srgb(ret_path)
    o = o.resize((int(o.width * size / o.height), size))
    mo, lo = garment_mask(o); mr, lr = garment_mask(r)
    xo = lo[mo]; xr = lr[mr]
    km = KMeans(n_clusters=k, n_init=4, random_state=0).fit(xo[::5])
    share = np.bincount(km.labels_, minlength=k) / len(km.labels_)
    main = km.cluster_centers_[share >= min_share]
    shift = np.median(xr, 0) - np.median(xo, 0)
    def near_main(x, centers):                      # distance to the closest main garment colour
        return np.sqrt(((x[:, None, :] - centers[None]) ** 2).sum(-1)).min(1)
    xo_m = xo[near_main(xo, main) < trim_de]
    xr_m = xr[near_main(xr, main + shift) < trim_de]
    new = lr.copy()
    for c in channels:
        new[..., c] = _qmap(xr_m[:, c], xo_m[:, c], lr[..., c])
    d = near_main(lr.reshape(-1, 3), main + shift).reshape(lr.shape[:2])
    keep = np.exp(-np.maximum(d - trim_de * 0.6, 0) ** 2 / (2 * 5.0 ** 2))   # fade out away from garment colours
    soft = Image.fromarray((mr * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    w = ((np.asarray(soft).astype(float) / 255) * keep)[..., None] * strength
    out = lab2rgb(lr + w * (new - lr))
    Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8)).save(
        out_path, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
    return np.median(xo_m, 0), np.median(xr_m, 0)

def match(orig_path, ret_path, out_path, k=3, strength=1.0, size=1600):
    o = load_srgb(orig_path); r = load_srgb(ret_path)
    o = o.resize((int(o.width * size / o.height), size))
    mo, lo = garment_mask(o); mr, lr = garment_mask(r)
    xo = _robust(lo[mo]); xr = lr[mr]
    km = KMeans(n_clusters=k, n_init=4, random_state=0).fit(xo[::7])
    co = km.cluster_centers_
    # cluster the retouch starting from the original groups, shifted by the global offset
    shift0 = np.median(xr, 0) - np.median(xo, 0)
    kr = KMeans(n_clusters=k, init=co + shift0, n_init=1, random_state=0).fit(_robust(xr)[::7])
    cr = kr.cluster_centers_
    lab_o = km.predict(xo); lab_r = kr.predict(_robust(xr))
    xr_rob = _robust(xr)
    med_o = np.array([np.median(xo[lab_o == i], 0) for i in range(k)])
    med_r = np.array([np.median(xr_rob[lab_r == i], 0) if (lab_r == i).any() else cr[i] for i in range(k)])
    delta = med_o - med_r                                        # per-group correction
    # soft assignment of every retouch pixel to the groups
    flat = lr.reshape(-1, 3)
    d2 = ((flat[:, None, :] - cr[None]) ** 2).sum(-1)
    wgt = np.exp(-(d2 - d2.min(1, keepdims=True)) / (2 * 6.0 ** 2)); wgt /= wgt.sum(1, keepdims=True)
    corr = (wgt @ delta).reshape(lr.shape) * strength
    soft = Image.fromarray((mr * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    w = (np.asarray(soft).astype(float) / 255)[..., None]
    out = lab2rgb(lr + w * corr)
    Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8)).save(
        out_path, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
    return med_o, med_r

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('orig'); p.add_argument('ret'); p.add_argument('out')
    p.add_argument('--strength', type=float, default=1.0)
    a = p.parse_args(); mo, mr = match_hist(a.orig, a.ret, a.out, a.strength)
    print(f'garment Lab: original {mo.round(1)}  retouch before {mr.round(1)}')
