"""The window look: the subject shows through huge rounded letters, then again underneath, printed in halftone dots.

    python3 window_poster.py scarab_cut.png --word GLOW --title 7BF5AE --bg 00140A \\
        --number "NO. 10" --series "OBJECT SERIES  /  STAINED GLASS" --out out/glow

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start    small title, small subject, white
  01 bigger   make the subject way bigger
  02 title    make the title huge, in a fat, rounded font, two letters per row
  03 colour   take the colours from the subject: --bg (its darkest shade) and --title (a bright one)
  04 window   the subject shows inside the letters, and again underneath, small text on top
  05 finish   a halftone that fades away from the subject, with a hard shadow behind the letters

The dots follow one rule: biggest next to the subject, smaller as they move away. Inside the letters they are darker
than the title (a shadow). Behind the small subject they are brighter than the background (a glow).
All positions are in pixels on the 1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import colorsys
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2                                          # the poster is drawn at twice the page size
W, H = 1080 * S, 1440 * S
HERE = os.path.dirname(os.path.abspath(__file__))
FAT = os.path.join(HERE, '..', 'fonts', 'Unbounded-Black.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
X0, X1, Y0, ROW, GAP = 28, 1052, 86, 424, 12   # the title block: two rows of two letters
SMALL_Y = 1158                                 # middle of the small subject
ROUND = 20                                     # corner radius of the letters
# letters whose gaps would close up when they are fattened: thin them first by this much
THIN = {'S': 13, 'C': 11, 'B': 9, 'E': 9, 'R': 8, 'P': 7, 'A': 7, 'K': 5, 'D': 5}
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32) / S


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def deeper(c):
    """The same hue, richer and darker: the dot colour when none is given."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255))
    return np.array(colorsys.hsv_to_rgb(h, max(s, .92), v * .7), np.float32) * 255


def flat(c):
    return np.ones((H, W, 3), np.float32) * c


def over(c, col, a):
    a = a[..., None]
    return c * (1 - a) + col * a


def disc(r):
    r = int(r)
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def grow(m, r):
    return cv2.dilate(m, disc(r * S))


def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r * S)


def shift(m, dx, dy):
    return cv2.warpAffine(m, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, H))


def dots(v, pitch, angle=45):
    """v (0-1) as round dots: more v, bigger dots."""
    a = np.deg2rad(angle)
    u = (XX * np.cos(a) + YY * np.sin(a)) / pitch
    w = (-XX * np.sin(a) + YY * np.cos(a)) / pitch
    d = np.hypot(u - np.floor(u) - .5, w - np.floor(w) - .5)
    r = np.sqrt(np.clip(v, 0, 1)) * .72
    return (np.clip((r - d) * pitch * S * .9 + .5, 0, 1) * (v > .015)).astype(np.float32)


def glyph(ch, box, font):
    """One letter stretched to fill its box, with rounded corners."""
    x0, y0, x1, y1 = [int(v * S) for v in box]
    r, thin, pad = ROUND * S, THIN.get(ch, 0) * S, 40 * S
    f = ImageFont.truetype(font, 1000)
    b = f.getbbox(ch)
    m = Image.new('L', (b[2] - b[0] + 4, b[3] - b[1] + 4))
    ImageDraw.Draw(m).text((-b[0], -b[1]), ch, font=f, fill=255)
    m = m.crop(m.getbbox())
    i = r - thin
    g = np.array(m.resize((x1 - x0 - 2 * i, y1 - y0 - 2 * i), Image.LANCZOS))
    if ch == 'B' and font == FAT:
        g[:, :int(g.shape[1] * .09)] = 255     # this font's B has a pinched stem
    o = np.zeros((H + 2 * pad, W + 2 * pad), np.uint8)
    o[pad + y0 + i:pad + y1 - i, pad + x0 + i:pad + x1 - i] = g
    if thin:
        o = cv2.erode(o, disc(thin))
    o = cv2.dilate(o, disc(r))
    if ch == 'G' and font == FAT:              # cut the G open again, then round the cut
        ys = pad + y0 + (y1 - y0) * .405
        cv2.rectangle(o, (int(pad + x0 + (x1 - x0) * .56), int(ys - 7.5 * S)), (pad + x1 + 4, int(ys + 7.5 * S)), 0, -1)
        o = cv2.morphologyEx(o, cv2.MORPH_OPEN, disc(14 * S))
    return o[pad:-pad, pad:-pad]


def title(word, font):
    f = ImageFont.truetype(font, 1000)
    half = (len(word) + 1) // 2
    o = np.zeros((H, W), np.uint8)
    for r, row in enumerate((word[:half], word[half:])):
        y = Y0 + r * (ROW + GAP)
        if row == 'OW':                        # the W leans into the O
            cells = [('O', 28, 500), ('W', 478, 1052)]
        else:
            w = np.array([f.getbbox(c)[2] - f.getbbox(c)[0] for c in row], float)
            w = np.maximum(w / w.sum(), .27 if len(row) == 2 else .2)
            w = w / w.sum() * (X1 - X0 - GAP * (len(row) - 1))
            cells, x = [], X0
            for c, cw in zip(row, w):
                cells.append((c, x, x + cw))
                x += cw + GAP
        for c, a, b in cells:
            o = np.maximum(o, glyph(c, (a, y, b, y + ROW), font))
    return cv2.GaussianBlur(o, (0, 0), .6).astype(np.float32) / 255


class Subject:
    def __init__(self, path, brighten, eyes):
        src = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if src is None:
            raise SystemExit(f'cannot read {path}')
        if src.ndim != 3 or src.shape[2] != 4:
            raise SystemExit('the subject needs a transparent background: run cutout.py first')
        if src.dtype != np.uint8:
            src = (src / 257).astype(np.uint8)
        col, a = src[..., :3].copy(), src[..., 3]
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 90).astype(np.uint8))
        if n < 2:
            raise SystemExit('the subject image is empty')
        main = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
        a = a * cv2.dilate(main, np.ones((3, 3), np.uint8))               # drop loose specks
        solid = cv2.erode((a > 235).astype(np.uint8), np.ones((3, 3), np.uint8))
        near = cv2.dilate((a > 0).astype(np.uint8), np.ones((9, 9), np.uint8))
        col = cv2.inpaint(col, near * (1 - solid), 3, cv2.INPAINT_TELEA)  # no pale fringe round the cut
        col[near == 0] = 0
        for ex, ey, er in eyes:                # lift dark eyes so the dots do not swallow them
            yy, xx = np.mgrid[:col.shape[0], :col.shape[1]]
            d = np.hypot(xx - ex, yy - ey)
            v = col.max(2).astype(np.float32)
            lo, hi = np.percentile(v[d < er], (12, 88))
            v = np.clip((.42 + .62 * np.clip((v - lo) / max(hi - lo, 1), 0, 1)) * 255, 0, 255)[..., None]
            ring, eye = np.clip(er + 4.5 - d, 0, 1)[..., None], np.clip(er - d + .5, 0, 1)[..., None]
            col = (col * (1 - ring)).astype(np.float32)
            col = (col * (1 - eye) + v * eye).astype(np.uint8)
            a = np.maximum(a, (ring[..., 0] * 255).astype(np.uint8))
        self.col, self.a, self.gamma = col, a, .9 / brighten
        self.x, self.y, self.w, self.h = cv2.boundingRect((a > 128).astype(np.uint8))

    def place(self, k, cx, cy, sharpen=True):
        """Draw the subject k times its size with its middle at cx, cy. Returns colour and mask."""
        m = np.float32([[k, 0, cx - (self.x + self.w / 2) * k], [0, k, cy - (self.y + self.h / 2) * k]]) * S
        col, a = self.col, self.a
        if k * S < 1:
            q = .5 / (k * S)
            col, a = cv2.GaussianBlur(col, (0, 0), q), cv2.GaussianBlur(a, (0, 0), q)
        c = cv2.warpAffine(col, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255
        c = 255 * (c[..., ::-1].astype(np.float32) / 255) ** self.gamma
        if sharpen:
            c = np.clip(c + .6 * (c - cv2.GaussianBlur(c, (0, 0), 2.2 * S)), 0, 255)
        return c, np.clip((a - .35) / .5, 0, 1)


def printed(col, pitch, main, mid, light, bg):
    """The subject in four flat colours: dots for the shading, solid dark lines."""
    v = col.max(2) / 255
    tone = np.clip((blur(v, 1.4) - .12) / .78, 0, 1)
    line = np.clip((blur(v, .7) - .12) / .78, 0, 1)
    c = over(flat(main), mid, dots(np.clip(1.15 - tone * 1.25, 0, 1), pitch))
    c = over(c, light, dots(np.clip((tone - .78) * 3, 0, 1), pitch, 20))
    return over(c, bg, np.clip((.34 - line) / .09, 0, 1))


def write(c, items, col):
    im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for text, y, size, gap, font in items:
        f = ImageFont.truetype(font, size * S)
        x = W / 2 - (sum(d.textlength(q, f) + gap * S for q in text) - gap * S) / 2
        for q in text:
            d.text((x, y * S), q, font=f, fill=tuple(int(v) for v in col))
            x += d.textlength(q, f) + gap * S
    return np.array(im).astype(np.float32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='transparent PNG of the subject (cutout.py makes one)')
    p.add_argument('--word', required=True, help='4 letters work best, e.g. GLOW, COIL, BUZZ')
    p.add_argument('--title', required=True, help='title hex: a bright shade of the subject')
    p.add_argument('--bg', required=True, help="background hex: the subject's darkest shade, almost black")
    p.add_argument('--dots', default=None, help='dot and shadow hex: between the two (default: worked out for you)')
    p.add_argument('--light', default=None, help='highlight hex (default: the title colour, almost white)')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--series', default='', help='small text at the bottom')
    p.add_argument('--width', type=float, default=None, help='width of the big subject (default: 1010, or less for a tall one)')
    p.add_argument('--top', type=float, default=70, help='where the big subject starts; negative pushes it off the top')
    p.add_argument('--dx', type=float, default=0, help='nudge the big subject left (-) or right (+)')
    p.add_argument('--small', type=float, default=402, help='height of the small subject underneath')
    p.add_argument('--brighten', type=float, default=1, help='over 1 lifts a dark subject, e.g. 1.45')
    p.add_argument('--eye', action='append', default=[], metavar='X,Y,R', help='an eye to brighten, in pixels of your image; repeat for each eye')
    p.add_argument('--font', default=FAT, help='path to another .ttf for the title (default Unbounded Black)')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    word = a.word.upper()
    if not 3 <= len(word) <= 6:
        p.error('--word needs 3 to 6 letters (4 looks best)')

    bg, main_c = rgb(a.bg), rgb(a.title)
    mid = rgb(a.dots) if a.dots else deeper(main_c)
    light = rgb(a.light) if a.light else main_c * .15 + 255 * .85
    sub = Subject(a.subject, a.brighten, [tuple(float(v) for v in e.split(',')) for e in a.eye])
    T = title(word, a.font)
    k = a.width / sub.w if a.width else min(1010 / sub.w, 1350 / sub.h)
    B, A = sub.place(k, 540 + a.dx, a.top + sub.h * k / 2)
    ks = min(a.small / sub.h, 430 / sub.w)
    sm, sa = sub.place(ks, 540, SMALL_Y, sharpen=False)
    small_text = [(a.number, 32, 26, 9, MONO), (a.series, 1384, 26, 6, MONO)]
    tiny = [(word, 1280, 44, 0, a.font)]
    ink, white = rgb('111111'), flat(rgb('FFFFFF'))
    frames = [write(over(white, *sub.place(ks, 540, 1010, sharpen=False)), tiny, ink),
              write(over(white, B, A), tiny, ink),
              over(over(white, B, A), ink, T),
              over(over(flat(bg), B, A), main_c, T),
              write(over(over(flat(bg), over(flat(main_c), B, A), T), sm, sa), small_text, main_c)]

    # step 5: glow behind the small subject, hard shadow, then the printed subject inside the letters
    fade = np.clip(1 - np.hypot((XX - 540) / 620, (YY - 1150) / 330), 0, 1) ** 1.1 * .62 * np.clip((1352 - YY) / 70, 0, 1)
    c = over(flat(bg), mid, dots(fade, 16) * (1 - T))
    c = over(c, mid, np.clip(shift(T, 16, 20) - T, 0, 1))
    near = np.clip(blur(A, 34) * .95, 0, 1) * (1 - A)
    inside = over(over(flat(main_c), mid, dots(near, 13)), printed(B, 10, main_c, mid, light, bg), A)
    c = over(c, inside, T)
    c = over(over(c, bg, grow(sa, 9)), light, grow(sa, 4))
    c = over(c, printed(sm, 7, main_c, mid, light, bg), sa)
    frames.append(write(c, small_text, main_c))

    os.makedirs(a.out, exist_ok=True)
    small = []
    for i, f in enumerate(frames):
        im = Image.fromarray(f.clip(0, 255).astype(np.uint8))
        if i == 5:
            im.save(os.path.join(a.out, 'poster.png'))
        small.append(im.resize((1080, 1440), Image.LANCZOS))
        small[-1].save(os.path.join(a.out, f'frame_{i:02d}.png'))
    sheet = Image.new('RGB', (3 * 380 + 36, 2 * 507 + 71), (230, 228, 224))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(MONO, 16)
    for i, (im, name) in enumerate(zip(small, ['start', '1 bigger', '2 title', '3 colours', '4 inside + again', '5 halftone + shadow'])):
        x, y = 9 + i % 3 * 389, 9 + i // 3 * 538
        sheet.paste(im.resize((380, 507), Image.LANCZOS), (x, y))
        d.text((x, y + 511), name, font=f, fill=(15, 15, 15))
    sheet.save(os.path.join(a.out, 'steps.png'))
    print(f'wrote 6 frames, steps.png and poster.png to {a.out}')


if __name__ == '__main__':
    main()
