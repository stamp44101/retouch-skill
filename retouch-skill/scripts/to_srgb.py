"""to_srgb.py — convert a studio original from its embedded ICC profile (e.g. Adobe RGB) to sRGB before upload.
usage: python3 to_srgb.py in.jpg out.jpg"""
import io, sys
from PIL import Image, ImageCms
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src); icc = im.info.get('icc_profile'); srgb = ImageCms.createProfile('sRGB')
if icc:
    im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), srgb, outputMode='RGB', renderingIntent=0)
im.convert('RGB').save(dst, quality=95, icc_profile=ImageCms.ImageCmsProfile(srgb).tobytes())
print(src, '→ sRGB' if icc else '(no profile, saved as-is)')
