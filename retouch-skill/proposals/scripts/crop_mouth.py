"""Faceless close-up: crop from the mouth line down, 2:3, centred on the shoulders.
usage: python crop_mouth.py in.png out.png  (needs MediaPipe pose_heavy.task; set POSE_MODEL)"""
import os, sys, mediapipe as mp, numpy as np
from mediapipe.tasks.python import vision, BaseOptions
from PIL import Image
src, dst = sys.argv[1:3]
im = Image.open(src).convert('RGB'); W, H = im.size
det = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=os.environ.get('POSE_MODEL', 'pose_heavy.task'))))
lm = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(im))).pose_landmarks[0]
my = (lm[9].y+lm[10].y)/2*H; cx = (lm[11].x+lm[12].x)/2*W
top = max(0, int(my)); h = H-top; w = int(h*2/3); x0 = int(max(0, min(W-w, cx-w/2)))
im.crop((x0, top, x0+w, H)).save(dst); print(src, 'mouth', int(my))
