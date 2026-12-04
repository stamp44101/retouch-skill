"""to_srgb.py — make an original safe to upload: whatever colour space it is in, end up in sRGB.

usage: python3 to_srgb.py in.jpg out.jpg

Decided per file from its embedded ICC profile, nothing is forced:
- profile is already sRGB      -> file copied unchanged (no re-encode)
- profile is anything else     -> converted from that profile to sRGB
  (Adobe RGB, Display P3, ProPhoto, a camera or CMYK profile ...)
- no profile                   -> assumed sRGB, copied unchanged, with a warning
Prints one line per file: the profile it found and what it did.
"""
import io, shutil, sys
from PIL import Image, ImageCms


def profile_name(icc):
    try:
        p = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        return (ImageCms.getProfileDescription(p) or '').strip()
    except Exception:
        return 'unreadable profile'


def to_srgb(src, dst):
    im = Image.open(src)
    icc = im.info.get('icc_profile')
    if not icc:
        shutil.copyfile(src, dst)
        return 'no profile: assumed sRGB, copied unchanged (check the source if colours look off)'
    name = profile_name(icc)
    if 'srgb' in name.lower().replace(' ', '').replace('-', ''):
        shutil.copyfile(src, dst)
        return f'{name}: already sRGB, copied unchanged'
    srgb = ImageCms.createProfile('sRGB')
    out = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), srgb,
                                    outputMode='RGB', renderingIntent=0)
    out.save(dst, quality=95, icc_profile=ImageCms.ImageCmsProfile(srgb).tobytes())
    return f'{name}: converted to sRGB'


if __name__ == '__main__':
    print(sys.argv[1], '->', to_srgb(sys.argv[1], sys.argv[2]))
