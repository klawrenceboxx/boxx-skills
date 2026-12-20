"""Cut a subject out of a white-background image and keep its ground shadow.

    python3 cutout.py subject.png --out subject_cut.png

Needs: pip install rembg onnxruntime opencv-python pillow numpy
(rembg downloads its model, about 170 MB, the first time it runs.)

Already have a transparent PNG with its shadow? Skip this step.
"""
import argparse
import numpy as np
import cv2
from PIL import Image


def cut(src, dst, hole_px=15000):
    from rembg import new_session, remove
    im = Image.open(src).convert('RGB')
    m = np.array(remove(im, session=new_session('isnet-general-use'), only_mask=True)).astype(np.float32) / 255
    rgb = np.array(im).astype(np.float32)

    # White labels and eyeballs can be read as background. Fill big enclosed holes,
    # keep small real ones (a pretzel loop, a gummy ring).
    solid = (m > 0.5).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - solid, 4)
    hh, ww = solid.shape
    for k in range(1, n):
        x, y, w, h, area = st[k]
        if not (x == 0 or y == 0 or x + w >= ww or y + h >= hh) and area > hole_px:
            m[lb == k] = 1.0

    # Ground shadow: how much darker than white the floor is, away from the subject's edge.
    lum = rgb.mean(axis=2)
    sh = cv2.GaussianBlur(np.clip((252 - lum) / 252 * 1.25, 0, 0.85), (0, 0), 1.2)
    ring = cv2.dilate((m > 0.05).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    sh = sh * (1 - ring)
    sh[sh < 0.04] = 0

    # Remove the white fringe from soft edges.
    a = m[..., None]
    fg = np.clip((rgb - 255 * (1 - a)) / np.maximum(a, 0.05), 0, 255)
    fg = np.where(a > 0.98, rgb, fg)

    out_a = m + sh * (1 - m)
    out_rgb = (fg * m[..., None]) / np.maximum(out_a[..., None], 1e-3)
    out = np.dstack([np.clip(out_rgb, 0, 255), out_a * 255]).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(dst)
    print(f'saved {dst}')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src')
    p.add_argument('--out', required=True)
    p.add_argument('--hole-px', type=int, default=15000, help='enclosed holes bigger than this get filled')
    a = p.parse_args()
    cut(a.src, a.out, a.hole_px)
