import os, numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage
_s=None; GARMENT=(4,5,6,7,8,17)
def parse(im, size=768):
    """segformer_b2_clothes labels at full image res"""
    global _s
    if _s is None: _s=ort.InferenceSession(os.environ.get('SEGFORMER_ONNX','models/segformer.onnx'),providers=['CPUExecutionProvider'])
    W,H=im.size; s=size/max(W,H); w,h=int(W*s)//32*32,int(H*s)//32*32
    x=np.asarray(im.convert('RGB').resize((w,h),Image.BICUBIC),np.float32)/255.
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    lg=_s.run(None,{_s.get_inputs()[0].name:x})[0][0]           # C,h/4,w/4
    up=np.stack([np.asarray(Image.fromarray(c).resize((W,H),Image.BILINEAR)) for c in lg.astype(np.float32)])
    return up.argmax(0).astype(np.uint8)
def garment(im):
    m=np.isin(parse(im),GARMENT)
    m=ndimage.binary_opening(m,iterations=2)
    return m
