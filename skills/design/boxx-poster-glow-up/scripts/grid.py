"""The "repeat the steps and you get these" frame: one poster in the middle, three on each side.

    python3 grid.py main.png a.png b.png c.png d.png e.png f.png --out grid.png [--bg transparent|B09A72]
"""
import argparse
from PIL import Image, ImageFilter

p = argparse.ArgumentParser()
p.add_argument('main')
p.add_argument('sides', nargs=6)
p.add_argument('--out', required=True)
p.add_argument('--bg', default='transparent')
a = p.parse_args()

W, CH, CW, GAP = 1080, 720, 540, 18
SH = (CH - 2 * GAP) // 3
SW = int(SH * 0.75)
x0 = (W - (SW * 2 + CW + GAP * 2)) // 2
bg = (0, 0, 0, 0) if a.bg == 'transparent' else tuple(int(a.bg[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
c = Image.new('RGBA', (W, CH + 60), bg)


def put(path, x, y, w, h):
    im = Image.open(path).convert('RGBA').resize((w, h), Image.LANCZOS)
    s = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    s.paste((0, 0, 0, 110), (20, 26, 20 + w, 26 + h))
    c.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)), (x - 20, y - 20))
    c.alpha_composite(im, (x, y))


for i, path in enumerate(a.sides[:3]):
    put(path, x0, 30 + i * (SH + GAP), SW, SH)
for i, path in enumerate(a.sides[3:]):
    put(path, x0 + SW + GAP + CW + GAP, 30 + i * (SH + GAP), SW, SH)
put(a.main, x0 + SW + GAP, 30, CW, CH)
c.save(a.out)
print(f'saved {a.out}')
