"""The drip look: the subject hangs in front of a slanted serif title, and a copy of it is blurred straight down behind everything.

    python3 drip_poster.py wisteria-cut.png --word HUSH --bg 1A0222 --title F8DBFF --blur 5B17A0 A650E4 E2A4FF \\
        --number "NO. 24" --out out/hush

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start     small title, small subject, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a bold, slanted serif
  03 colours   take the colours from the subject, and darken the background
  04 front     bring the subject in front of the title, and add a shadow so it lifts off the page
  05 finish    duplicate the subject, blur it straight down, and slide that behind everything

The layers, from the back: background, blur, title, subject. All positions are in pixels on the 1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2                                          # the poster is drawn at twice the page size
PW, PH = 1080, 1440
W, H = PW * S, PH * S
HERE = os.path.dirname(os.path.abspath(__file__))
SERIF = os.path.join(HERE, '..', 'fonts', 'DMSerifDisplay-Italic.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
LEFT, RIGHT, MIDDLE = 14, 1066, 814            # the title runs from LEFT to RIGHT, centred on MIDDLE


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


def shift(m, dx, dy):
    return cv2.warpAffine(m, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, H))


def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r * S)


def smooth(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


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
        a = np.clip((src[..., 3].astype(np.float32) / 255 - .06) / .9, 0, 1)
    else:
        n, lab, st, _ = cv2.connectedComponentsWithStats((col.min(2) > 240).astype(np.uint8), connectivity=4)
        bg = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 8]).astype(np.uint8)          # also the small gaps between leaves
        if bg.mean() < .02:
            raise SystemExit('the subject needs a transparent or plain white background: run cutout.py first')
        # the rim is part subject, part white: work out how much of each, then take the white back out of the colour
        rim = cv2.dilate(bg, np.ones((7, 7))) * (1 - bg)
        core = (1 - bg - rim).astype(np.float32)
        near = cv2.GaussianBlur(col * core[..., None], (0, 0), 4) / np.maximum(cv2.GaussianBlur(core, (0, 0), 4), 1e-3)[..., None]
        part = np.clip((255. - col.min(2)) / np.maximum(255 - near.min(2), 40), 0, 1)
        a = np.where(rim > 0, np.clip((part - .12) / .8, 0, 1), 1 - bg).astype(np.float32)
        clean = np.clip((col - 255. * (1 - part[..., None])) / np.maximum(part, .25)[..., None], 0, 255)
        col = np.where(rim[..., None] > 0, clean, col)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .15).astype(np.uint8))
    if n < 2:
        raise SystemExit('the subject image is empty')
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 40]).astype(np.uint8)          # drop loose specks
    return col[..., ::-1].astype(np.float32), (a * cv2.dilate(keep, np.ones((5, 5)))).astype(np.float32)


def matrix(col, size, dx, dy):
    k = PW / col.shape[1] * size
    return k, np.float32([[k, 0, 540 * (1 - size) + dx], [0, k, dy]])


def place(col, a, size=1., dx=0., dy=0.):
    """The image fills the page width at size 1. Colour comes back multiplied by the mask."""
    k, m = matrix(col, size, dx, dy)
    pre = col * a[..., None]
    if k * S < 1:
        pre, a = cv2.GaussianBlur(pre, (0, 0), .5 / (k * S)), cv2.GaussianBlur(a, (0, 0), .5 / (k * S))
    f = lambda z: cv2.warpAffine(z, m * S, (W, H), flags=cv2.INTER_CUBIC)
    return np.clip(f(pre), 0, 255), np.clip(f(a), 0, 1)


def put(c, pre, a):
    return c * (1 - a[..., None]) + pre


def letters(word, path, gaps):
    """One mask per letter, together filling the width of the page."""
    f, x, out = ImageFont.truetype(path, 1200), 300, []
    for i, ch in enumerate(word):
        im = Image.new('L', (1100 * len(word) + 900, 2000), 0)
        ImageDraw.Draw(im).text((x, 1500), ch, font=f, fill=255, anchor='ls')
        out.append(np.asarray(im))
        x += f.getlength(ch) + (gaps[i] * 2 if i < len(gaps) else 0)
    ys, xs = np.where(np.maximum.reduce(out) > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    tall = int(np.clip((y1 - y0) * (RIGHT - LEFT) / (x1 - x0), 278, 335))
    top, w = int((MIDDLE - tall / 2) * S), (RIGHT - LEFT) * S
    masks = []
    for m in out:
        page = np.zeros((H, W), np.float32)
        page[top:top + tall * S, LEFT * S:LEFT * S + w] = cv2.resize(m[y0:y1, x0:x1], (w, tall * S), interpolation=cv2.INTER_AREA) / 255.
        masks.append(page)
    return masks


def motion(pre, a, shades, seed=7):
    """The subject driven straight down the page, in streaks of three widths. Returns colour and mask."""
    p, m = [cv2.resize(z, (PW, PH), interpolation=cv2.INTER_AREA) for z in (pre, a)]
    y, x = np.arange(PH, dtype=np.float32)[:, None], np.arange(PW, dtype=np.float32)
    w = 1 - smooth((y - 430) / 250) * .8                                   # the top of the subject feeds the blur most
    run, acc, fade = np.zeros(PW, np.float32), np.zeros_like(m), np.exp(-1 / 900)
    for i in range(PH):
        run = run * fade + m[i] * w[i]
        acc[i] = run
    den = 1 - np.exp(-cv2.GaussianBlur(acc, (0, 0), sigmaX=30, sigmaY=1) / 115)
    line = lambda q, r: cv2.GaussianBlur(np.float32(q)[None], (0, 0), sigmaX=r)[0]
    norm = lambda q: (q - q.mean()) / (q.std() + 1e-4)
    rng = np.random.default_rng(seed)
    noise = lambda r: norm(line(rng.normal(size=PW), r))
    own = (p * w[..., None])[140:560].mean(0).mean(1)                      # light and dark columns of the subject itself
    own = own - line(own, 90)
    wide = norm(line(own, 30)) * .5 + noise(40) * .5
    medium = norm(line(own, 9) - line(own, 26)) * .5 + noise(10) * .45
    fine = norm(line(own, 2) - line(own, 7)) * .5 + noise(2) * .3
    streak = wide * .24 + medium * .22 + fine * .16
    level = .5 + .46 * smooth((y - 880 - 90 * noise(20)) / 420)            # calmer behind the title, brightest at the bottom
    v = level * .86 - .04 + streak * (.5 + .5 * smooth((y - 250) / 500))
    den = np.clip(den * 1.25, 0, 1) * np.log1p(np.exp(v * 7)) / 7          # soft floor: no hard black gaps
    den = .93 * np.tanh(den / .93) * smooth((x - 10) / 190) * smooth((1075 - x) / 200)
    den = np.clip(cv2.GaussianBlur(np.float32(np.clip(den, 0, 1)), (0, 0), sigmaX=1.6, sigmaY=24) * 1.2, 0, 1)
    u = np.clip(den * 1.02, 0, 1)[..., None]
    low, mid, high = shades
    col = np.where(u < .55, mix(low, mid, u / .55), mix(mid, high, (u - .55) / .45)).astype(np.float32)
    return [cv2.resize(z, (W, H), interpolation=cv2.INTER_CUBIC) for z in (col, den)]


def strands(paths, col, size, dx, dy, width):
    """A mask along hand-drawn paths ("x,y x,y ..." in pixels of the subject image)."""
    out = np.zeros((H, W), np.float32)
    k, m = matrix(col, size, dx, dy)
    for path in paths:
        q = np.float32([[float(v) for v in pt.split(',')] for pt in path.split()])
        q = (q * k + m[:, 2]) * S
        t, i = np.linspace(0, len(q) - 1, 400), np.arange(len(q))
        q = np.stack([np.interp(t, i, q[:, 0]), np.interp(t, i, q[:, 1])], 1)
        cv2.polylines(out, [np.int32(q)], False, 1., int(2 * width * k * S), cv2.LINE_AA)
    return out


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
    p.add_argument('subject', help='a hanging subject on a transparent or plain white background, 3:4')
    p.add_argument('--word', required=True, help='4 or 5 letters, e.g. HUSH, WILD, DRIFT')
    p.add_argument('--bg', required=True, help='background hex: a dark colour from the subject, darkened until it is almost black')
    p.add_argument('--title', required=True, help='title hex: the lightest colour in the subject')
    p.add_argument('--blur', required=True, nargs=3, metavar=('DARK', 'MID', 'LIGHT'), help='three shades of the subject for the blur')
    p.add_argument('--shadow', default=None, help='shadow on the letters (default: between --bg and the dark blur shade)')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--size', type=float, default=1, help='1 = the image fills the page width')
    p.add_argument('--dx', type=float, default=0, help='nudge the subject left (-) or right (+)')
    p.add_argument('--dy', type=float, default=0, help='nudge the subject up (-) or down (+)')
    p.add_argument('--gaps', default='', help='extra space after each letter, e.g. "-22,0,0"; use --gaps=-22,0,0')
    p.add_argument('--behind', default='', help='letters that go in FRONT of the subject, for thick subjects that hide the word')
    p.add_argument('--strand', action='append', default=[], help='with --behind: a thin part that still crosses over, as "x,y x,y ..." in image pixels. Repeat per strand')
    p.add_argument('--strand-width', type=float, default=15, help='half the width of a strand, in image pixels')
    p.add_argument('--font', default=SERIF, help='path to another .ttf for the title (default DM Serif Display Italic)')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    word = a.word.upper()
    if not 3 <= len(word) <= 7:
        p.error('--word needs 3 to 7 letters (4 or 5 looks best)')
    behind = a.behind.upper()
    if set(behind) - set(word):
        p.error('--behind can only name letters that are in --word')

    bg, tone, ink = rgb(a.bg), rgb(a.title), rgb('1A1A1A')
    shades = [rgb(v) for v in a.blur]
    shade = rgb(a.shadow) if a.shadow else mix(bg, shades[0], .6)
    deep = bg * .5
    num = (a.number, 22, 23, 13, MONO, tone)
    col, al = load(a.subject)
    pre, A = place(col, al, a.size, a.dx, a.dy)
    each = letters(word, a.font, [float(v) for v in a.gaps.split(',') if v.strip()])
    T = np.maximum.reduce(each)
    # letters that sit on top of the subject, and the thin strands that still cross over them
    Z = np.maximum.reduce([m for m, ch in zip(each, word) if ch in behind]) if behind else np.zeros_like(T)
    del each
    thin = strands(a.strand, col, a.size, a.dx, a.dy, a.strand_width) if a.strand else np.zeros_like(T)
    os.makedirs(a.out, exist_ok=True)
    small = []

    def save(c):
        im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
        if len(small) == 5:
            im.save(os.path.join(a.out, 'poster.png'))
        im = im.resize((PW, PH), Image.LANCZOS)
        im.save(os.path.join(a.out, f'frame_{len(small):02d}.png'))
        small.append(im)

    def stack(c, finish):
        """Title, shadows and subject on top of c."""
        cast = shift(blur(A, 5), 11, 15)                                   # the subject's shadow, down and to the right
        if finish:
            c = over(c, deep, shift(blur(T, 15), 12, 18) * .9)             # the title's shadow on the blur
        if not behind:
            c = over(over(c, tone, T), shade, cast * T * .85)
            if finish:
                c = over(c, deep, cast * (1 - T) * .48)
            return put(c, pre, A)
        c = put(over(c, deep, cast * .4) if finish else c, pre, A)
        c = over(c, deep, shift(blur(Z, 12), 9, 14) * (1 - T) * .62)
        c = over(c, tone, T)
        c = over(c, shade, (cast * (1 - Z) + shift(blur(A * thin, 5), 11, 15) * Z) * T * .85)
        top = A * (1 - cv2.dilate(Z, np.ones((3 * S, 3 * S))) * (1 - thin)) * cv2.dilate(T, np.ones((3 * S, 3 * S)))
        top = np.maximum(top, A * thin)
        return over(c, pre / np.maximum(A, .02)[..., None], top)

    white = flat(rgb('FFFFFF'))
    save(write(put(white, *place(col, al, .36, dy=455)), word, 1040, 60, 0, a.font, ink))
    big = put(white, pre, A)
    save(big)
    save(over(big, ink, T))
    del white, big
    page = flat(bg)
    save(write(over(put(page, pre, A), tone, T), *num))
    save(write(stack(page, False), *num))
    c, v = motion(pre, A, shades)
    save(write(stack(over(page, c, v), True), *num))

    sheet = Image.new('RGB', (3 * 380 + 36, 2 * 507 + 71), (230, 228, 224))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(MONO, 16)
    for i, (im, name) in enumerate(zip(small, ['start', '1 bigger', '2 slanted serif title', '3 colours, dark page', '4 in front + shadow', '5 blurred straight down'])):
        x, y = 9 + i % 3 * 389, 9 + i // 3 * 538
        sheet.paste(im.resize((380, 507), Image.LANCZOS), (x, y))
        d.text((x, y + 511), name, font=f, fill=(15, 15, 15))
    sheet.save(os.path.join(a.out, 'steps.png'))
    print(f'wrote 6 frames, steps.png and poster.png to {a.out}')


if __name__ == '__main__':
    main()
