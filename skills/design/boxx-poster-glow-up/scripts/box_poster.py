"""The box look: a stacked title down the side, and a subject climbing out of a 3D box.

    python3 box_poster.py mask_cut.png --word ONI --title FF1503 --bg 230204 --edge 35E6EC \\
        --number "NO. 03" --series "OBJECT SERIES" --out out/oni

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start    small title, small subject, white
  01 bigger   make the subject way bigger
  02 title    stack the title down the side in a thick, heavy font
  03 colour   take the colours from the subject: --bg (its darkest shadow) and --title (its main colour)
  04 box      subject in front of the title, a thin box behind it, small text on top
  05 finish   white outline, depth to the box, halftone on the letters, thin --edge colour on the letters

The subject comes out of the box on the left and tucks behind the box line on the right.
All positions are in pixels on the 1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PW, PH, S = 1080, 1440, 2                      # page size, and how much bigger the poster is drawn
W, H = PW * S, PH * S
HERE = os.path.dirname(os.path.abspath(__file__))
SLAB = os.path.join(HERE, '..', 'fonts', 'AlfaSlabOne-Regular.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
BX0, BY0, BX1, BY1, LINE = 358, 99, 1046, 1309, 5.5   # the box
TX0, TX1, TGAP = 34, 341, 16                          # the title column
CREAM = (244, 239, 228)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
XX, YY = X / S, Y / S


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def over(c, col, a):
    a = a[..., None].astype(np.float32)
    return c * (1 - a) + np.asarray(col, np.float32) * a


def rect(x0, y0, x1, y1):
    m = np.zeros((H, W), np.float32)
    m[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)] = 1
    return m


def shift(m, dx, dy):
    return cv2.warpAffine(m, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, H))


def blur(m, r):
    q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), r * S / 4), (W, H))


def dots(dark, cell=6.5, angle=30):
    """Halftone: dark (0..1) in, dot coverage (0..1) out."""
    a = np.radians(angle)
    u = (X * np.cos(a) + Y * np.sin(a)) * np.pi / (cell * S)
    v = (-X * np.sin(a) + Y * np.cos(a)) * np.pi / (cell * S)
    return ((dark - (1 - (np.cos(u) * np.cos(v) + 1) / 2)) * 5 + .5).clip(0, 1)


def paper(rng):
    n = np.zeros((H, W), np.float32)
    for size, k in [(420, 1), (210, .6), (100, .35), (48, .2)]:
        r = rng.standard_normal((H // size + 2, W // size + 2)).astype(np.float32)
        n += k * cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(1 - np.abs(n), (0, 0), 3)
    e = n - cv2.warpAffine(n, np.float32([[1, 0, 7], [0, 1, 9]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return (e / e.std()).clip(-2.5, 2.5)[..., None]


def letter(ch, font, x0, y0, x1, y1):
    """One letter squeezed to fill its box exactly."""
    f = ImageFont.truetype(font, 1600)
    b = f.getbbox(ch)
    g = Image.new('L', (b[2] - b[0], b[3] - b[1]))
    ImageDraw.Draw(g).text((-b[0], -b[1]), ch, font=f, fill=255)
    x0, y0, x1, y1 = [int(round(v * S)) for v in (x0, y0, x1, y1)]
    m = np.zeros((H, W), np.float32)
    m[y0:y1, x0:x1] = np.asarray(g.resize((x1 - x0, y1 - y0), Image.LANCZOS)) / 255
    return m


def small_text(c, s, x, y, size, track, right=False):
    f = ImageFont.truetype(MONO, int(size * S))
    adv = f.getlength('0') + track * S
    w = adv * len(s) - track * S
    x0 = x * S - (w if right else w / 2)
    im = Image.new('L', (W, H))
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(s):
        d.text((x0 + i * adv, y * S), ch, font=f, fill=255, anchor='ls')
    return over(c, CREAM, np.asarray(im) / 255)


def load_cut(path):
    """Read a transparent PNG and tidy its edge: biggest piece only, no holes, no pale fringe."""
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    if (a[..., 3] < 10).mean() < .02:
        raise SystemExit('The subject has no transparent background. Run cutout.py first.')
    s = (a[..., 3] > 180).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(s)
    s = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cs, _ = cv2.findContours(s, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    s = cv2.drawContours(np.zeros_like(s), cs, -1, 1, -1)
    s = np.pad(s, 4)[...]
    s = cv2.erode(s, np.ones((3, 3), np.uint8), iterations=2)[4:-4, 4:-4]
    al = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 1.1)
    ys, xs = np.where(al > .5)
    a = np.dstack([a[..., :3] * al[..., None], al * 255])
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def place(cut, height, left, top):
    k = height * S / cut.shape[0]
    flag = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
    im = cv2.resize(cut, None, fx=k, fy=k, interpolation=flag).clip(0, 255)
    m = cv2.warpAffine(im, np.float32([[1, 0, left * S], [0, 1, top * S]]), (W, H))
    m[..., :3] = np.minimum((m[..., :3] * 1.4 - cv2.GaussianBlur(m[..., :3], (0, 0), 2.2) * .4).clip(0, 255), m[..., 3:])
    return m


def paste(c, m, keep=None):
    a = m[..., 3:] / 255
    if keep is None:
        return c * (1 - a) + m[..., :3]
    k = keep[..., None]
    return c * (1 - a * k) + m[..., :3] * k


def deep_box(c, title, bg, lean):
    """Turn the flat box into a recess. lean > 0 sends it back to the right, < 0 to the left."""
    left, right = 146 + lean, 146 - lean
    x0, y0, x1, y1 = BX0 + left, BY0 + 133, BX1 - right, BY1 - 157
    up = ((YY - BY0) / (BY1 - BY0)).clip(0, 1)[..., None]
    inside = rect(BX0, BY0, BX1, BY1)
    walls = [  # corners, brightness at the top, brightness at the bottom
        ([(BX0, BY0), (BX1, BY0), (x1, y0), (x0, y0)], .15, .15),
        ([(BX0, BY0), (x0, y0), (x0, y1), (BX0, BY1)], .26, .59),
        ([(BX1, BY0), (BX1, BY1), (x1, y1), (x1, y0)], .20, .45),
        ([(BX0, BY1), (x0, y1), (x1, y1), (BX1, BY1)], .78, .78),
        ([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .04, .04)]
    for pts, a, b in walls:
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(np.array(pts) * S)], 255, cv2.LINE_AA)
        m = (m / 255 * inside)[..., None]
        c = c * (1 - m) + title * (a * (1 - up) + b * up) * m
    near = np.maximum(np.maximum((x0 - XX) / left, (XX - x1) / right), np.maximum((y0 - YY) / 133, (YY - y1) / 157)).clip(0, 1)
    return over(c, bg * .4, dots((1 - near) * .95) * inside)


def outline_box(c):
    return over(c, CREAM, rect(BX0, BY0, BX1 + LINE, BY1) - rect(BX0 + LINE, BY0 + LINE, BX1, BY1 - LINE))


def build(a):
    os.makedirs(a.out, exist_ok=True)
    word, title, bg, edge = a.word.upper(), rgb(a.title), rgb(a.bg), rgb(a.edge)
    font = a.font or SLAB
    rng = np.random.default_rng(5)
    if not -140 < a.lean < 140:
        raise SystemExit('--lean must be between -139 and 139')

    cut = load_cut(a.subject)
    width = a.height * cut.shape[1] / cut.shape[0]
    left, top = BX1 + a.tuck - width + a.dx, a.bottom - a.height
    big = place(cut, a.height, left, top)
    alpha = big[..., 3] / 255

    n = len(word)
    lh = (BY1 + 6 - BY0 - TGAP * (n - 1)) / n
    T = np.zeros((H, W), np.float32)
    for i, ch in enumerate(word):
        x1 = TX1 - (42 if ch == 'I' else 0)    # a full-width I reads as a block
        T = np.maximum(T, letter(ch, font, TX0, BY0 + i * (lh + TGAP), x1, BY0 + i * (lh + TGAP) + lh))

    white = np.full((H, W, 3), 255, np.float32)
    flat = np.empty((H, W, 3), np.float32)
    flat[:] = bg

    # 00 start
    f = ImageFont.truetype(font, 46 * S)
    im = Image.new('L', (W, H))
    ImageDraw.Draw(im).text((W / 2, 330 * S), word, font=f, fill=255, anchor='ms')
    sh = a.height * .5
    small = place(cut, sh, (PW - width * .5) / 2, 760 - sh / 2)
    frames = [paste(over(white, (20, 20, 20), np.asarray(im) / 255), small)]
    # 01 bigger, 02 title, 03 colour
    frames.append(paste(white, big))
    frames.append(over(paste(white, big), (17, 17, 17), T))
    frames.append(over(paste(flat, big), title, T))

    # where the subject may show: left of the box line, plus anything above --front
    keep = ((XX < BX1) | (YY < a.front)).astype(np.float32)
    right_line = rect(BX1, BY0, BX1 + LINE, BY1)

    def labels(c):
        c = small_text(c, a.number, (BX0 + BX1) / 2 - 75, 55, 24, 11)
        return small_text(c, a.series, BX1 + LINE, 1405, 20.5, 6, right=True)

    # 04 box
    c = paste(over(outline_box(flat), title, T), big, keep)
    c = over(c, CREAM, right_line * (1 - alpha * (YY < a.front)))
    frames.append(labels(c))

    # 05 finish
    c = over(flat, title * .3, np.exp(-(((X - W * .6) / (W * .5))**2 + ((Y - H * .45) / (H * .42))**2)) * .3)
    c = c + paper(rng) * 2.5
    c = outline_box(deep_box(c, title, bg, a.lean))
    c = over(c, edge, shift(T, -4.5, 2.5))
    c = over(c, title, T)
    c = over(c, bg * .4, dots((blur(shift(alpha, -20, 15), 55) * 1.2).clip(0, .97)) * T)
    solid = (cv2.GaussianBlur(alpha, (0, 0), 5) > .5).astype(np.uint8) * 255
    dist = cv2.distanceTransform(255 - solid, cv2.DIST_L2, 5)
    ring = (a.outline * S - dist + .5).clip(0, 1) if a.outline else np.zeros((H, W), np.float32)
    body = np.maximum(ring, alpha)
    for dx, dy, r, k in [(-35, 40, 45, .8), (-8, 11, 8, .7)]:
        c = over(c, (0, 0, 0), blur(shift(body, dx, dy), r) * k * (XX < BX1))
    c = over(c, (255, 255, 255), ring * keep)
    c = paste(c, big, keep)
    c = over(c, CREAM, right_line * (1 - body * (YY < a.front)))
    c = labels(c)
    c = c + cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.1)[..., None] * 10
    frames.append(c)

    ims = [Image.fromarray(q.clip(0, 255).astype(np.uint8)) for q in frames]
    ims[5].save(os.path.join(a.out, 'poster.png'))
    ims = [q.resize((PW, PH), Image.LANCZOS) for q in ims]
    for i, q in enumerate(ims):
        q.save(os.path.join(a.out, f'frame_{i:02d}.png'))

    names = ['00 Start', '01 Bigger', '02 Title', '03 Colour', '04 Box', '05 Finish']
    tw, th, pad, lab = 360, 480, 24, 56
    sheet = Image.new('RGB', (3 * tw + 4 * pad, 2 * (th + lab) + pad), (230, 228, 224))
    d = ImageDraw.Draw(sheet)
    lf = ImageFont.truetype(MONO, 24)
    for i, q in enumerate(ims):
        x, y = pad + (i % 3) * (tw + pad), pad + (i // 3) * (th + lab)
        sheet.paste(q.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 10), names[i], font=lf, fill=(10, 10, 10))
    sheet.save(os.path.join(a.out, 'steps.png'))
    print(f'saved 6 frames, steps.png and poster.png to {a.out}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='transparent PNG of the subject (cutout.py makes one)')
    p.add_argument('--word', required=True, help='3 or 4 letters, e.g. ONI, TORA')
    p.add_argument('--title', required=True, help="title hex: the subject's main colour, pushed brighter")
    p.add_argument('--bg', required=True, help="background hex: the subject's darkest shadow")
    p.add_argument('--edge', default='35E6EC', help='thin edge on the letters: a colour opposite the title')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--series', default='', help='small text at the bottom right')
    p.add_argument('--height', type=float, default=1172, help='subject height')
    p.add_argument('--bottom', type=float, default=1328, help='where the subject ends (the box ends at 1309)')
    p.add_argument('--tuck', type=float, default=55, help='how far the subject goes behind the right box line')
    p.add_argument('--dx', type=float, default=0, help='nudge the subject left (-) or right (+)')
    p.add_argument('--front', type=float, default=0, help='above this height the subject passes in front of the box line (horns, antlers)')
    p.add_argument('--outline', type=float, default=6, help='white outline thickness, 0 for none')
    p.add_argument('--lean', type=float, default=113, help='box goes back to the right (+) or the left (-), 0 = straight')
    p.add_argument('--font', default=None, help='path to another .ttf for the title (default Alfa Slab One)')
    p.add_argument('--out', required=True)
    build(p.parse_args())
