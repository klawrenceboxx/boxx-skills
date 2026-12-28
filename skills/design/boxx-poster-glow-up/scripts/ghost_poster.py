"""The ghost look: two big copies of the subject behind it, one warm and one cool, printed as halftone dots.
The title sits across the subject and changes colour where it leaves it.

    python3 ghost_poster.py glove-cut.png --word CLASH --left F0262B --right 1C57D6 --ink 04103F --number "NO. 38" --out out/clash

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start     small title, small subject, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a fat, heavy font
  03 colours   take the page and title colour from the subject (the ends of the word disappear for now)
  04 switch    turn the letters dark wherever they leave the subject
  05 finish    a big copy on each side, one per colour, both as halftone dots

The layers, from the back: page, left copy, right copy (both on multiply), subject, title. Positions are in pixels on the
1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2                                          # the poster is drawn at twice the page size
PW, PH = 1080, 1440
W, H = PW * S, PH * S
HERE = os.path.dirname(os.path.abspath(__file__))
FAT = os.path.join(HERE, '..', 'fonts', 'Archivo-Variable.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def flat(c):
    return np.ones((H, W, 3), np.float32) * np.float32(c)


def over(base, col, a):
    return base * (1 - a) + col * a


def load(path, lift):
    """the biggest shape in the picture, with a clean edge; specks around it are dropped and tiny holes are filled"""
    im = Image.open(path)
    if 'A' not in im.getbands() or np.asarray(im.getchannel('A')).min() > 250:
        sys.exit('The subject needs a transparent background. Run cutout.py on it first.')
    im = np.asarray(im.convert('RGBA'))
    m = (im[..., 3] > 110).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m)
    for i in range(1, n):
        if st[i, 4] < 1500:
            m[lab == i] = 1
    a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 2)
    a = np.clip((a - .5) * 2.6 + .45, 0, 1)
    ys, xs = np.where(m)
    box = (xs.min(), ys.min(), xs.max(), ys.max())
    return np.clip(im[..., :3].astype(np.float32) / 255 * lift, 0, 1), a, box


def place(sub, x, y, width):
    """the subject, `width` pixels wide, centred on x, y"""
    c, a, (x0, y0, x1, y1) = sub
    k = width / (x1 - x0) * S
    m = np.float32([[k, 0, x * S - (x0 + x1) / 2 * k], [0, k, y * S - (y0 + y1) / 2 * k]])
    o = cv2.warpAffine(np.dstack([c * a[..., None], a]), m, (W, H), flags=cv2.INTER_CUBIC if k > .9 else cv2.INTER_AREA)
    a = np.clip(o[..., 3:], 0, 1)
    return np.clip(o[..., :3] / np.maximum(a, 1e-3), 0, 1), a


def dots(layer, cell, angle):
    """halftone: big dots where the subject is dark, small ones where it is light"""
    c, a = layer
    light = c.max(2) * .5 + c.mean(2) * .5
    t = np.clip(1.08 - 1.05 * np.clip(light - .12, 0, 1) ** .9, .16, 1) * a[..., 0]
    t = cv2.GaussianBlur(t, (0, 0), 3 * S)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / S
    co, si = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    u, v = (x * co + y * si) / cell, (-x * si + y * co) / cell
    d = np.hypot(u - np.round(u), v - np.round(v)) * cell
    r = np.where(t < .04, 0, np.sqrt(t)) * cell * .62
    return np.clip((r - d) * S + .5, 0, 1)[..., None]


def title(word, path, x0, x1, y, height, track=8):
    """one word from x0 to x1; the default font is made wider or narrower first, so the letters are hardly stretched"""
    f = ImageFont.truetype(path, 600)

    def draw():
        im = Image.new('L', (6000, 1100))
        d = ImageDraw.Draw(im)
        x = 100
        for i, ch in enumerate(word):
            d.text((x, 100), ch, 255, font=f)
            x += f.getlength(word[i:i + 2]) - (f.getlength(word[i + 1]) if i + 1 < len(word) else 0) + track
        return im.crop(im.getbbox())

    try:
        ax = f.get_variation_axes()
        wide = [i for i, q in enumerate(ax) if 'width' in str(q['name']).lower()][0]
        best = None
        for w in range(62, 126, 3):
            f.set_variation_by_axes([w if i == wide else 900 for i in range(len(ax))])
            im = draw()
            miss = abs(im.width / im.height - (x1 - x0) / height)
            if best is None or miss < best[0]:
                best = miss, im
        im = best[1]
    except (OSError, IndexError):              # a font without a width setting
        im = draw()
    im = im.resize((int((x1 - x0) * S), int(height * S)), Image.LANCZOS)
    o = np.zeros((H, W), np.float32)
    top, left = int((y - height / 2) * S), int(x0 * S)
    o[top:top + im.height, left:left + im.width] = np.asarray(im, np.float32) / 255
    return o[..., None]


def label(text):
    f = ImageFont.truetype(MONO, 34 * S)
    im = Image.new('L', (W, H))
    ImageDraw.Draw(im).text((W / 2, 40 * S), text, 255, font=f, anchor='mm')
    return np.asarray(im, np.float32)[..., None] / 255


def save(im, path, small=True):
    g = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
    if small:
        g = cv2.resize(g, (PW, PH), interpolation=cv2.INTER_AREA)
    Image.fromarray(g).save(path)
    return g


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='one dark, solid subject on a transparent background')
    p.add_argument('--word', required=True, help='4 or 5 letters, e.g. CLASH, CLAW, RACE')
    p.add_argument('--left', required=True, help='hex of the left copy: the warm accent on the subject')
    p.add_argument('--right', required=True, help='hex of the right copy: the cool accent on the subject')
    p.add_argument('--ink', required=True, help='hex of the letters outside the subject: its main colour, almost black')
    p.add_argument('--page', default='FFEFD2', help='page hex, also the letters on the subject (default cream)')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--width', type=float, default=860, help='width of the subject')
    p.add_argument('--y', type=float, default=800, help='height of the middle of the subject')
    p.add_argument('--word-y', type=float, default=800, help='height of the middle of the title')
    p.add_argument('--word-height', type=float, default=300, help='258 suits five letters, 300 suits four')
    p.add_argument('--spread', type=float, default=250, help='how far each copy slides out')
    p.add_argument('--copies', type=float, default=1.33, help='size of the copies, compared to the subject')
    p.add_argument('--cell', type=float, default=24, help='space between the dots')
    p.add_argument('--lift', type=float, default=1, help='above 1 brightens a very dark subject')
    p.add_argument('--font', default=FAT, help='path to another .ttf for the title (default Archivo Black weight)')
    p.add_argument('--out', required=True)
    o = p.parse_args()
    os.makedirs(o.out, exist_ok=True)

    sub = load(o.subject, o.lift)
    page, ink, black = rgb(o.page), rgb(o.ink), rgb('141414')
    white, cream = flat([1, 1, 1]), flat(page)
    c, a = place(sub, PW / 2, o.y, o.width)
    word = title(o.word, o.font, 20, 1060, o.word_y, o.word_height)
    num = label(o.number)

    def finish(b):
        b = over(b, c, a)
        b = over(over(b, ink, word * (1 - a)), page, word * a)
        return over(b, ink, num)

    x0, y0, x1, y1 = sub[2]
    small_w = min(400., 640. * (x1 - x0) / (y1 - y0))
    sc, sa = place(sub, PW / 2, 830, small_w)
    frames = [over(over(white, sc, sa), black, title(o.word, o.font, 425, 655, 398, 57))]
    frames.append(over(white, c, a))
    frames.append(over(frames[1], black, word))
    frames.append(over(over(cream, c, a), page, word))
    frames.append(finish(cream))
    b = cream
    for side, col, angle in ((-1, rgb(o.left), 45), (1, rgb(o.right), 20)):
        d = dots(place(sub, PW / 2 + side * o.spread, o.y + 40, o.width * o.copies), o.cell, angle)
        b = b * (1 - d + d * col)              # multiply
    frames.append(finish(b))
    noise = np.random.default_rng(1).normal(0, .012, (H, W, 1)).astype(np.float32)
    save(frames[5] + noise, os.path.join(o.out, 'poster.png'), False)

    sheet = Image.new('RGB', (1176, 1032), (232, 232, 232))
    for i, f in enumerate(frames):
        g = save(f + noise if i > 2 else f, os.path.join(o.out, f'frame_{i:02d}.png'))
        sheet.paste(Image.fromarray(g).resize((368, 490), Image.LANCZOS), (18 + i % 3 * 386, 17 + i // 3 * 508))
    sheet.save(os.path.join(o.out, 'steps.png'))
    print(f'saved {o.out}/poster.png')


if __name__ == '__main__':
    main()
