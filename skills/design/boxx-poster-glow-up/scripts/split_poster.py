"""The split look: two colours on a diagonal, halftone below the line, a slanted slab title that looks cut out of the page.

    python3 split_poster.py habanero_cut.png --word HEAT --title 8E1000 --top EE3C00 --bottom FFC000 --cutout FF5A10 \\
        --number "NO. 17" --out out/heat

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start     small title, small subject, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a thick, blocky font, and slant it
  03 colours   split the background into two colours from the subject: --top and --bottom
  04 cutout    a brighter copy of the title (--cutout) behind the title and the subject, nudged down and right
  05 finish    halftone on the subject below the line, and a glow behind it

There is one light, at the top left. The background is brightest there, the subject catches it on its edge, and the
cutout sits away from it. All positions are in pixels on the 1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2                                          # the poster is drawn at twice the page size
W, H = 1080 * S, 1440 * S
HERE = os.path.dirname(os.path.abspath(__file__))
SLAB = os.path.join(HERE, '..', 'fonts', 'AlfaSlabOne-Regular.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
LEFT, RIGHT = 1010, 150                        # where the diagonal meets the left and right edges
LIGHT = (280, 320)                             # the light
# title corners: x left, x right, top left, top right, bottom left, bottom right
BOX = (60, 1040, 1108, 630, 1400, 1140)
CAP = 600                                      # letter height while the title is being spaced
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32) / S
DOWN = YY - (LEFT + XX / 1080 * (RIGHT - LEFT))  # how far below the diagonal each pixel is
UPPER = np.clip(.5 - DOWN * S / 2, 0, 1)


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mix(a, b, k):
    return a * (1 - k) + b * k


def flat(c):
    return np.ones((H, W, 3), np.float32) * c


def over(c, col, a):
    a = a[..., None]
    return c * (1 - a) + col * a


def screen(c, col, a):
    return 255 - (255 - c) * (1 - np.clip(a, 0, 1)[..., None] * col / 255)


def shift(m, dx, dy):
    return cv2.warpAffine(m, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, H))


def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r * S)


def tone(c, power, k=1.0, white=0.0):
    """Darker or lighter without going grey: a power over 1 makes a colour richer, k makes it darker."""
    return mix(255 * (c / 255) ** power * k, 255, white)


def ramp(t, stops, c, deep):
    """One colour as light: brighter than c at the light, darker and richer far away."""
    cols = [tone(c, .55, 1, .14), tone(c, .75, 1, .04), c] + [tone(c, g, k) for g, k in zip((1.35, 1.7, 1.9), deep)]
    return np.stack([np.interp(t, stops, [v[i] for v in cols]) for i in range(3)], -1).astype(np.float32)


def load(path):
    """The subject as colour and mask. A plain white background is removed for you."""
    src = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if src is None:
        raise SystemExit(f'cannot read {path}')
    if src.dtype != np.uint8:
        src = (src / 257).astype(np.uint8)
    if src.ndim == 2:
        src = cv2.cvtColor(src, cv2.COLOR_GRAY2BGR)
    col = src[..., :3]
    if src.shape[2] == 4 and (src[..., 3] < 20).mean() > .02:
        a = src[..., 3].astype(np.float32) / 255
    else:
        n, lab, st, _ = cv2.connectedComponentsWithStats((col.min(2) > 244).astype(np.uint8), connectivity=4)
        hh, ww = lab.shape
        rim = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
        # white that touches the border, plus boxed-in gaps (between a leaf and a stem). Small shine spots stay.
        out = [i for i in range(1, n) if i in rim or st[i, 4] > hh * ww * .00013]
        bg = np.isin(lab, out).astype(np.float32)
        if bg.mean() < .02:
            raise SystemExit('the subject needs a transparent or plain white background: run cutout.py first')
        a = 1 - cv2.GaussianBlur(cv2.dilate(bg, np.ones((3, 3))), (0, 0), 1.1)
        a = np.clip((a - .35) / .6, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .3).astype(np.uint8))
    if n < 2:
        raise SystemExit('the subject image is empty')
    a = (a * np.isin(lab, [i for i in range(1, n) if st[i, 4] > 400])).astype(np.float32)   # drop loose specks
    core = (a > .98).astype(np.float32)                                    # carry clean colour out to the edge
    near = cv2.GaussianBlur(col * core[..., None], (0, 0), 4) / np.maximum(cv2.GaussianBlur(core, (0, 0), 4), 1e-3)[..., None]
    return np.where(core[..., None] > 0, col, near)[..., ::-1].astype(np.float32), a


def place(col, a, size, dx=0, dy=0, cx=540, cy=720):
    x, y, w, h = cv2.boundingRect((a > .5).astype(np.uint8))
    k = min(1040 / w, 1412 / h) * size
    m = np.float32([[k, 0, cx + dx - (x + w / 2) * k], [0, k, cy + dy - (y + h / 2) * k]]) * S
    if k * S < 1:
        col, a = cv2.GaussianBlur(col, (0, 0), .5 / (k * S)), cv2.GaussianBlur(a, (0, 0), .5 / (k * S))
    c = cv2.warpAffine(col, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(c, 0, 255), np.clip(cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR), 0, 1)


def spaced(word, path, gap=.055):
    """The word in one line, spaced by eye: equal gaps between the letters' feet, and never touching higher up."""
    f = ImageFont.truetype(path, 1000)
    b = f.getbbox('H')
    f = ImageFont.truetype(path, round(1000 * CAP / (b[3] - b[1])))
    top = f.getbbox('H')[1]
    glyphs = []
    for ch in word:
        x0, _, x1, _ = f.getbbox(ch)
        im = Image.new('L', (x1 - x0 + 2, CAP + 40))
        ImageDraw.Draw(im).text((1 - x0, 20 - top), ch, font=f, fill=255)
        g = np.array(im)
        rows = g[20:20 + CAP] > 127
        first = np.array([np.where(r)[0].min() if r.any() else 9999 for r in rows])
        last = np.array([np.where(r)[0].max() if r.any() else -9999 for r in rows])
        glyphs.append((g, first, last))
    xs = [0]
    for (_, _, last), (_, first, _) in zip(glyphs, glyphs[1:]):
        feet = (first - last)[int(CAP * .9):-4].min()
        nearest = min(first[max(0, i - 22):i + 23].min() - last[i] for i in range(CAP))
        xs.append(int(xs[-1] + max(gap * CAP - feet, .75 * gap * CAP - nearest)))
    out = np.zeros((CAP + 40, xs[-1] + glyphs[-1][0].shape[1]), np.uint8)
    for x, (g, _, _) in zip(xs, glyphs):
        out[:, x:x + g.shape[1]] = np.maximum(out[:, x:x + g.shape[1]], g)
    return out.astype(np.float32) / 255


def title(word, path):
    """The word, slanted. Longer words get shorter letters, so they are not squashed."""
    m = spaced(word, path)
    k = min(1, (spaced('HEAT', path).shape[1] / m.shape[1]) ** .62)
    x0, x1, tl, tr, bl, br = BOX
    u = (XX - x0) / (x1 - x0)
    low = bl + u * (br - bl)
    tall = ((bl - tl) + u * ((br - tr) - (bl - tl))) * k
    v = (YY - low) / np.maximum(tall, 1) + 1
    q = m.shape[1] / ((x1 - x0) * S)
    if q > 1:
        m = cv2.GaussianBlur(m, (0, 0), .4 * q)
    return cv2.remap(m, u * (m.shape[1] - 1), v * CAP + 20, cv2.INTER_LINEAR, borderValue=0)


def write(c, text, y, size, gap, path, col):
    im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(path, size * S)
    x = W / 2 - (sum(d.textlength(q, f) + gap * S for q in text) - gap * S) / 2
    for q in text:
        d.text((x, y * S), q, font=f, fill=tuple(int(v) for v in col))
        x += d.textlength(q, f) + gap * S
    return np.array(im).astype(np.float32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='the subject on a transparent or plain white background')
    p.add_argument('--word', required=True, help='4 or 5 letters work best, e.g. HEAT, ZEST, JUICE')
    p.add_argument('--title', required=True, help='title hex: a very dark subject colour')
    p.add_argument('--top', required=True, help='hex for the top half: a strong subject colour')
    p.add_argument('--bottom', required=True, help='hex for the bottom half: a lighter subject colour')
    p.add_argument('--cutout', required=True, help='hex for the copy behind the title: a bright subject colour')
    p.add_argument('--dots', default=None, help='halftone dot hex (default: between --title and --top)')
    p.add_argument('--invert', action='store_true', help='big dots on the light areas instead of the dark ones (HEAT uses this)')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--size', type=float, default=1, help='1 fills the page; try 0.9 to 1.2')
    p.add_argument('--dx', type=float, default=0, help='nudge the subject left (-) or right (+)')
    p.add_argument('--dy', type=float, default=0, help='nudge the subject up (-) or down (+)')
    p.add_argument('--font', default=SLAB, help='path to another .ttf for the title (default Alfa Slab One)')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    word = a.word.upper()
    if not 3 <= len(word) <= 7:
        p.error('--word needs 3 to 7 letters (4 or 5 looks best)')

    dark, top, bot, cut = rgb(a.title), rgb(a.top), rgb(a.bottom), rgb(a.cutout)
    dot = rgb(a.dots) if a.dots else mix(dark, top, .55)
    pale, ink = mix(bot, 255, .72), rgb('141414')
    num = (a.number, 32, 26, 9, MONO, mix(top, 255, .85))
    col, al = load(a.subject)
    P, A = place(col, al, a.size, a.dx, a.dy)
    T = title(word, a.font)
    C = shift(T, 13, 27)                       # the cutout, moved away from the light
    LIP = C * (1 - shift(C, -4, -4))           # its thin bright edge
    os.makedirs(a.out, exist_ok=True)
    small = []

    def save(c):
        im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
        if len(small) == 5:
            im.save(os.path.join(a.out, 'poster.png'))
        im = im.resize((1080, 1440), Image.LANCZOS)
        im.save(os.path.join(a.out, f'frame_{len(small):02d}.png'))
        small.append(im)

    white = flat(rgb('FFFFFF'))
    save(write(over(white, *place(col, al, .31, cy=760)), word, 380, 60, 1, a.font, ink))
    big = over(white, P, A)
    save(big)
    save(over(big, ink, T))
    del white, big
    page = over(flat(bot), top, UPPER)
    save(write(over(over(page, P, A), dark, T), *num))
    page = over(over(page, cut, C), pale, LIP)
    save(write(over(over(page, P, A), dark, T), *num))
    del page

    # step 5: light the page from the top left
    far = np.hypot(XX - LIGHT[0], YY - LIGHT[1])
    halo = blur(A, 75)
    up = ramp(far / 750 - .16 * halo, (0, .14, .34, .60, .95, 1.3), top, (.83, .62, .44))
    edge = np.clip(blur(shift(A, -10, -8), 35) * .8, 0, 1) * np.clip(1.23 - XX / 650, 0, 1) * np.clip(2 - YY / 450, .15, 1)
    glow = tone(top, .55, 1, .14)
    up = screen(up, glow, edge)
    near = np.clip(blur(shift(A, 20, 15), 75) * 1.45, 0, 1) * np.clip((XX - 30) / 450, .25, 1)
    away = (1 - near) * .53 + .42 * np.clip(XX / 1080 * .55 + YY / 1440 * .75 - .62, 0, 1) + .4 * np.clip(XX / 1080 - .75, 0, 1)
    down = ramp(blur(away, 20), (0, .16, .36, .60, .82, 1.05), bot, (.93, .81, .66))
    c = over(down, up, UPPER)
    c = over(over(c, cut, C), pale, LIP)
    del up, halo, edge

    # the subject: shaded towards the line, with a bright edge on the side of the light
    lit = np.clip(-DOWN * .782 / 200, 0, 1) ** .62
    side = np.clip((XX - 165) / 750, 0, 1) * np.clip(1 + DOWN / 575, 0, 1)
    shine = blur(np.clip((P.min(2) / 255 - .62) / .33, 0, 1), .75)
    s = 255 * (P / 255) ** 1.12
    k = (1 - (1 - lit) * .8 * .85) * (1 - side * .19)
    s = s * mix(dark / 255 * .9, 1, k[..., None])
    s = over(s, rgb('FFFBEE'), shine * .35 * lit)
    fall = np.clip(1 - (XX - 125) / 750, .18, 1)
    s = screen(s, glow, A * np.clip(1 - blur(shift(A, 15, 12), 6.5), 0, 1) * .62 * fall)
    s = screen(s, mix(bot, 255, .6), A * np.clip(1 - blur(shift(A, 6, 5), 2.5), 0, 1) * .85 * fall)

    # halftone: dots on a 45 degree grid, bigger where the subject is darker
    pitch = 18
    g = blur(P @ np.float32([.299, .587, .114]), pitch * .28)
    lo, hi = np.percentile(g[(A > .9) & (UPPER < .5)], (4, 96))
    g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)
    size = g ** .72 * .80 + .17 if a.invert else (1 - g) ** 1.1 * .80 + .09
    u, v = (XX + YY) * .70711 / pitch, (YY - XX) * .70711 / pitch
    grid = .5 - .25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))
    D = np.clip((size - grid) * pitch * S / 5 + .5, 0, 1)
    half = over(mix(mix(bot, 255, .18), down, .25), dot, D)
    c = over(c, over(half, s, UPPER), A)
    del s, half, down
    face = mix(dark * .78, dark * 1.12, np.clip(1.2 - (far - 450) / 750, 0, 1)[..., None])
    c = over(c, face, T)
    c += np.random.default_rng(3).normal(0, 3, (H, W, 1)).astype(np.float32)
    save(write(c, *num))

    sheet = Image.new('RGB', (3 * 380 + 36, 2 * 507 + 71), (230, 228, 224))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(MONO, 16)
    for i, (im, name) in enumerate(zip(small, ['start', '1 bigger', '2 title', '3 two colours', '4 cutout title', '5 halftone + glow'])):
        x, y = 9 + i % 3 * 389, 9 + i // 3 * 538
        sheet.paste(im.resize((380, 507), Image.LANCZOS), (x, y))
        d.text((x, y + 511), name, font=f, fill=(15, 15, 15))
    sheet.save(os.path.join(a.out, 'steps.png'))
    print(f'wrote 6 frames, steps.png and poster.png to {a.out}')


if __name__ == '__main__':
    main()
