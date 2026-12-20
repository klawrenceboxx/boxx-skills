"""List the main colours in a cut-out subject, to pick the poster's background and accent.

    python3 colours.py subject_cut.png

Rule: the background comes from the subject, but never from its biggest colour
(a pink bag on a pink background disappears). Pick a second colour: the sidekick,
the label, the nose.
"""
import sys
import numpy as np
import cv2
from PIL import Image

im = np.array(Image.open(sys.argv[1]).convert('RGBA'))
px = im[im[..., 3] > 240][:, :3].astype(np.float32)
px = px[np.random.default_rng(0).choice(len(px), min(len(px), 60000), replace=False)]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 8
_, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 4, cv2.KMEANS_PP_CENTERS)
share = np.bincount(lab.ravel(), minlength=k) / len(lab)
for i in np.argsort(-share):
    r, g, b = cen[i].astype(int)
    print(f'#{r:02X}{g:02X}{b:02X}  {share[i]*100:5.1f}%')
