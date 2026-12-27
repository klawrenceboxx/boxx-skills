"""The glass look: a flat serif title in front, and square glass over everything behind it, so the subject breaks into tiny mirrors.

    python3 glass_poster.py lily-cut.png --word VEIL --bg 230020 --title EFDFFC --number "NO. 31" --out out/veil

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).
Add --glass-files to also write square-glass-map.psd and square-glass-shine.png, the same glass for Photoshop.

  00 start     small title, small subject, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a bold serif, behind the subject for now
  03 colours   take the colours from the subject, and darken the background
  04 front     bring the title in front, and add a soft shadow (it falls up and to the right)
  05 finish    square glass over everything behind the title

The layers, from the back: background, subject, glass, shadow, title. All positions are in pixels on the 1080x1440 page.

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import struct
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2                                          # the poster is drawn at twice the page size
PW, PH = 1080, 1440
W, H = PW * S, PH * S
HERE = os.path.dirname(os.path.abspath(__file__))
SERIF = os.path.join(HERE, '..', 'fonts', 'PlayfairDisplay-Variable.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
MIDDLE = 802                                   # the title is centred on this height
Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / np.float32(S)
INK = np.array([.102, .102, .102], np.float32)


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def flat(c):
    return np.ones((H, W, 3), np.float32) * c


def over(base, col, a):
    a = a[..., None] if a.ndim == 2 else a
    return base * (1 - a) + col * a


def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r * S)


def load(path):
    im = Image.open(path)
    if 'A' not in im.getbands() or np.asarray(im.getchannel('A')).min() > 250:
        sys.exit('The subject needs a transparent background. Run cutout.py on it first.')
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255
    al = np.clip((a[..., 3] - .02) / .96, 0, 1)
    return np.dstack([a[..., :3] * al[..., None], al])


def place(pm, size, dx, dy, turn, k=1., mid=None):
    """the subject on the page: size 1 = the image is as wide as the page; k scales it about the page point `mid`"""
    ih, iw = pm.shape[:2]
    s = size * PW / iw
    M = cv2.getRotationMatrix2D((iw / 2, ih / 2), turn, s)
    M[0, 2] += PW / 2 + dx - iw / 2
    M[1, 2] += PH / 2 + dy - ih / 2
    if mid:
        M = M * k
        M[0, 2] += mid[0]
        M[1, 2] += mid[1]
    M = M * S
    if k == 1:                                 # a stem that is cut at the bottom of the image carries on off the page
        pm = np.vstack([pm[:-3], np.repeat(pm[-4:-3], 500, 0)])
    else:
        pm = cv2.GaussianBlur(pm, (0, 0), max(.01, .5 / (s * k) / S))
    o = np.clip(cv2.warpAffine(pm, M, (W, H), flags=cv2.INTER_CUBIC if k == 1 else cv2.INTER_AREA), 0, 1)
    a = o[..., 3]
    return np.clip(np.where(a[..., None] > 1e-3, o[..., :3] / np.maximum(a[..., None], 1e-3), 0), 0, 1), a


def grade(c, gamma, gain):
    c = np.clip(np.clip(c, 0, 1) ** gamma * gain, 0, 1)
    return c / (1 + .8 * np.clip(c.mean(2, keepdims=True) - .72, 0, 1))      # keep the highlights from going flat white


def title(word, path, weight, track, width=1040, tallest=345, cx=539, cy=MIDDLE):
    f = ImageFont.truetype(path, 900)
    try:
        f.set_variation_by_axes([weight])
    except OSError:
        pass
    im = Image.new('L', (900 * len(word) + 1200, 1500))
    d = ImageDraw.Draw(im)
    x = 100
    for ch in word:
        d.text((x, 1200), ch, font=f, fill=255, anchor='ls')
        x += f.getlength(ch) + track
    g = np.asarray(im.crop(im.getbbox()), np.float32) / 255
    hh = min(width * g.shape[0] / g.shape[1], tallest)
    g = cv2.resize(g, (int(width * S), int(hh * S)), interpolation=cv2.INTER_AREA)
    gh, gw = g.shape
    M = np.float32([[1, 0, cx * S - gw / 2], [0, 1, cy * S - gh / 2]])
    return np.clip(cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_CUBIC), 0, 1)


def squares(size):
    """each square is a tiny pyramid: four flat sides that push the picture four ways and catch the light differently"""
    p, amp = 74 * size, 34 * size
    du, dv = ((X + Y) / p) % 1 - .5, ((X - Y) / p) % 1 - .5
    side = np.abs(du) > np.abs(dv)
    px = np.where(side, np.sign(du), np.sign(dv))
    py = np.where(side, np.sign(du), -np.sign(dv))
    light = np.where(side, np.where(du > 0, .74, 1.18), np.where(dv > 0, .95, 1.36))
    return (px * .7 + du * .9) * amp, (py * .7 + du * .4) * amp, light.astype(np.float32)


def look_through(im, dx, dy, soft):
    return cv2.remap(blur(im, soft), ((X + dx) * S).astype(np.float32), ((Y + dy) * S).astype(np.float32),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def glass(bg, c, a, size, calm):
    dx, dy, light = squares(size)
    for x, y, r, k in calm:                    # gentler glass on an eye or a pearl, so it stays readable
        e = 1 - k * np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / r ** 2) ** 2)
        dx, dy, light = dx * e, dy * e, 1 + (light - 1) * (.35 + .65 * e)
    tint = c[a > .5].mean(0)
    tint = tint / tint.max() * .9
    g = look_through(over(flat(bg), c, a), dx, dy, .9)
    g = 1 - (1 - g) * (1 - .03 * tint)
    on = look_through(a, dx, dy, .7)[..., None]
    lit = 1 + (light[..., None] - 1) * (on + .68 * (1 - on))      # softer on the plain background
    return np.clip(g * lit + .025 * np.clip(light - 1, 0, 1)[..., None] * tint, 0, 1)


def shadow(im, m):
    for d, b, k in [(20, 11, .74), (38, 28, .62)]:
        s = cv2.warpAffine(m, np.float32([[1, 0, d * S], [0, 1, -d * S]]), (W, H))
        im = im * (1 - k * np.clip(blur(s, b), 0, 1)[..., None])
    return im


def label(im, text, col, patch):
    if patch:                                  # a quiet dark spot so the number can be read on top of the subject
        im = im * (1 - .72 * np.exp(-(((X - 540) / 150) ** 2 + ((Y - 34) / 44) ** 2) ** 1.5)[..., None])
    o = Image.new('L', (W, H))
    ImageDraw.Draw(o).text((540 * S, 36 * S), text, font=ImageFont.truetype(MONO, 27 * S), fill=255, anchor='mm')
    return over(im, col, np.asarray(o, np.float32) / 255)


def psd(path, a):
    """a flat RGB .psd, because Photoshop's Displace filter only opens that format"""
    hh, ww = a.shape[:2]
    with open(path, 'wb') as f:
        f.write(b'8BPS' + struct.pack('>H6xHIIHH', 1, 3, hh, ww, 8, 3) + struct.pack('>III', 0, 0, 0) + struct.pack('>H', 0))
        for k in range(3):
            f.write(a[..., k].tobytes())


def glass_files(size, out):
    dx, dy, light = squares(size)
    pct = round(max(np.abs(dx).max(), np.abs(dy).max()) * S / 128 * 100)
    ch = [np.clip(128 - d * S / (pct * 1.28) * 127, 0, 255).round().astype(np.uint8) for d in (dx, dy)]
    psd(os.path.join(out, 'square-glass-map.psd'), np.dstack(ch + [np.full((H, W), 128, np.uint8)]))
    sh = np.where(light > 1, .5 + (light - 1) * .55, .5 - (1 - light))
    Image.fromarray((np.clip(sh, 0, 1) * 255).round().astype(np.uint8)).save(os.path.join(out, 'square-glass-shine.png'))
    print(f'Displace scale: {pct} / {pct}')


def save(im, path, small=True):
    im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8))
    (im.resize((PW, PH), Image.LANCZOS) if small else im).save(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='one simple subject on a transparent background')
    p.add_argument('--word', required=True, help='4 or 5 letters, e.g. VEIL, PEARL, CREST')
    p.add_argument('--bg', required=True, help='background hex: a dark colour from the subject, darkened until it is almost black')
    p.add_argument('--title', required=True, help='title hex: a very light tint of the subject, or its small bright colour')
    p.add_argument('--number', default='NO. 01', help='small text at the top')
    p.add_argument('--size', type=float, default=1.1, help='1 = the image is as wide as the page')
    p.add_argument('--dx', type=float, default=0, help='nudge the subject left (-) or right (+)')
    p.add_argument('--dy', type=float, default=0, help='nudge the subject up (-) or down (+)')
    p.add_argument('--turn', type=float, default=0, help='turn the subject, in degrees (+ is anticlockwise)')
    p.add_argument('--gamma', type=float, default=1, help='below 1 lifts the dark parts of the subject')
    p.add_argument('--gain', type=float, default=1, help='above 1 makes the subject brighter')
    p.add_argument('--glass', type=float, default=.65, help='size of the squares')
    p.add_argument('--calm', action='append', default=[], metavar='X,Y,R,K',
                   help='gentler glass on one spot, such as an eye: page x, page y, radius, how much (0 to 1). Repeat per spot')
    p.add_argument('--track', type=float, default=22, help='space between the letters')
    p.add_argument('--no-patch', action='store_true', help='no dark spot behind the number')
    p.add_argument('--font', default=SERIF, help='path to another .ttf for the title (default Playfair Display)')
    p.add_argument('--weight', type=float, default=660, help='boldness of the default font, 400 to 900')
    p.add_argument('--glass-files', action='store_true', help='also write the glass as two files for Photoshop')
    p.add_argument('--out', required=True)
    o = p.parse_args()
    os.makedirs(o.out, exist_ok=True)

    pm, bg, col = load(o.subject), rgb(o.bg), rgb(o.title)
    c, a = place(pm, o.size, o.dx, o.dy, o.turn)
    c = grade(c, o.gamma, o.gain)
    m = title(o.word, o.font, o.weight, o.track)
    white, page = flat(np.ones(3, np.float32)), over(flat(bg), c, a)
    num = lambda im: label(im, o.number, col, not o.no_patch)

    # the start frame shows the whole subject, small, with a small title under it
    ys, xs = np.where(pm[..., 3] > .3)
    s = o.size * PW / pm.shape[1]
    k = min(500 / ((ys.max() - ys.min()) * s), 420 / ((xs.max() - xs.min()) * s))
    bx = ((xs.min() + xs.max()) / 2 - pm.shape[1] / 2) * s + PW / 2 + o.dx
    by = ((ys.min() + ys.max()) / 2 - pm.shape[0] / 2) * s + PH / 2 + o.dy
    c0, a0 = place(pm, o.size, o.dx, o.dy, o.turn, k, (540 - bx * k, 680 - by * k))
    small = title(o.word, o.font, o.weight, o.track, 190, 62, 540, 1045)

    frames = [over(over(white, grade(c0, o.gamma, o.gain), a0), INK, small),
              over(white, c, a),
              over(over(white, INK, m), c, a),
              num(over(over(flat(bg), col, m), c, a)),
              num(over(shadow(page, m), col, m))]
    calm = [[float(v) for v in t.split(',')] for t in o.calm]
    final = shadow(glass(bg, c, a, o.glass, calm), m)
    if not o.no_patch:
        final = label(final, '', col, True)
    final = label(over(final, col, m), o.number, col, False)
    final = final + np.random.default_rng(4).normal(0, .006, (H, W, 1)).astype(np.float32)
    frames.append(final)

    for i, f in enumerate(frames):
        save(f, os.path.join(o.out, f'frame_{i:02d}.png'))
    save(final, os.path.join(o.out, 'poster.png'), False)
    tw, th, gap = 360, 480, 24
    sheet = Image.new('RGB', (tw * 3 + gap * 4, th * 2 + gap * 3), (229, 227, 223))
    for i in range(6):
        t = Image.open(os.path.join(o.out, f'frame_{i:02d}.png')).resize((tw, th), Image.LANCZOS)
        sheet.paste(t, (gap + (i % 3) * (tw + gap), gap + (i // 3) * (th + gap)))
    sheet.save(os.path.join(o.out, 'steps.png'))
    if o.glass_files:
        glass_files(o.glass, o.out)
    print('saved', o.out)


if __name__ == '__main__':
    main()
