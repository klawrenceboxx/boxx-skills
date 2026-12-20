"""Build the 5-step poster glow-up: six frames (start + steps 1-5).

    python3 poster.py subject_cut.png --word SOUR --bg 3A64D6 --accent E8432B \\
        --header "RIDICULOUSLY SOUR CANDY" --number "NO. 01" --out out/sour

Writes out/sour/frame_00.png ... frame_05.png (1080x1440) and steps.png (a contact sheet).
frame_05.png is the finished poster.

  00 start   small title, small subject, white
  01 scale   make the subject way bigger
  02 type    make the title huge, in a tall heavy font (Anton)
  03 colour  take the colours from the subject: --bg and --title
  04 front   subject in front of the letters, hard shadows, small text on top
  05 print   halftone that grows down the page, off-register edge, grain

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = os.path.join(HERE, '..', 'fonts', 'Anton-Regular.ttf')


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def word_mask(text, width=1024, top=225, track=-6):
    lo, hi = 100, 1400
    for _ in range(25):
        mid = (lo + hi) / 2
        f = ImageFont.truetype(ANTON, int(mid))
        w = sum(f.getbbox(c)[2] - f.getbbox(c)[0] for c in text) + track * (len(text) - 1)
        lo, hi = (mid, hi) if w < width else (lo, mid)
    f = ImageFont.truetype(ANTON, int(lo))
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    x = (W - width) // 2
    asc = f.getbbox(text[0])[1]
    for c in text:
        bx = f.getbbox(c)
        d.text((x - bx[0], top - asc), c, font=f, fill=255)
        x += bx[2] - bx[0] + track
    return m


def small_word(text):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    f = ImageFont.truetype(ANTON, 44)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, 385), text, font=f, fill=255)
    return m


def paint(base, mask, col):
    layer = Image.new('RGBA', (W, H), col + (255,))
    layer.putalpha(mask)
    base.alpha_composite(layer)


def offset(mask, dx, dy):
    m = Image.new('L', (W, H), 0)
    m.paste(mask, (dx, dy))
    return m


def halftone(bg, step=15):
    top_base, bot_base = mix(bg, (0, 0, 0), .6), mix(bg, (0, 0, 0), .25)
    top_dot, bot_dot = bg, mix(bg, (255, 255, 255), .35)
    g = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        g[y, :] = mix(top_base, bot_base, y / H)
    img = Image.fromarray(g)
    d = ImageDraw.Draw(img)
    n = int((W + H) / step) + 4
    for j in range(-n, n):
        for i in range(-n, n):
            x = (i - j) * step * 0.7071 + W / 2
            y = (i + j) * step * 0.7071 + H / 2
            if not (-20 < x < W + 20 and -20 < y < H + 20):
                continue
            t = min(1, max(0, (y - 120) / (H - 220)))
            r = step * 0.66 * t ** 0.85
            if r > 0.5:
                d.ellipse([x - r, y - r, x + r, y + r], fill=mix(top_dot, bot_dot, t))
    return img.convert('RGBA')


def grain(img, amt=13):
    a = np.array(img.convert('RGB')).astype(np.int16)
    n = cv2.GaussianBlur(np.random.default_rng(7).normal(0, amt, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8)).convert('RGBA')


def header(img, left, right, col):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(ANTON, 38)

    def tracked(x, y, t, anchor='l', sp=3):
        w = sum(d.textlength(c, font=f) + sp for c in t) - sp
        if anchor == 'r':
            x -= w
        for c in t:
            d.text((x, y), c, font=f, fill=col)
            x += d.textlength(c, font=f) + sp

    tracked(48, 80, left)
    if right:
        tracked(W - 48, 80, right, 'r')
    d.line([48, 144, W - 48, 144], fill=col, width=3)


def place_subject(path, max_w, max_h, dx, bottom_pad):
    c = Image.open(path).convert('RGBA')
    c = c.crop(c.getbbox())
    s = min(max_w / c.width, max_h / c.height)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(c, ((W - c.width) // 2 + dx, H - c.height + bottom_pad))
    return layer, c


def build(a):
    bg, title, accent = hexrgb(a.bg), hexrgb(a.title), hexrgb(a.accent)
    shade = mix(bg, (0, 0, 0), .72)
    os.makedirs(a.out, exist_ok=True)

    subj, crop = place_subject(a.subject, a.max_w, a.max_h, a.dx, a.bottom_pad)
    solid = subj.getchannel('A').point(lambda v: 255 if v > 200 else 0)   # shadows only from the solid subject
    big, small = word_mask(a.word), small_word(a.word)

    frames = []
    f0 = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    paint(f0, small, (20, 20, 20))
    sm = crop.resize((int(crop.width * .55), int(crop.height * .55)), Image.LANCZOS)
    f0.alpha_composite(sm, ((W - sm.width) // 2, 820 - sm.height // 2))
    frames.append(f0)

    f1 = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    paint(f1, small, (20, 20, 20))
    f1.alpha_composite(subj)
    frames.append(f1)

    f2 = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    f2.alpha_composite(subj)
    paint(f2, big, (17, 17, 17))
    frames.append(f2)

    f3 = Image.new('RGBA', (W, H), bg + (255,))
    f3.alpha_composite(subj)
    paint(f3, big, title)
    frames.append(f3)

    f4 = Image.new('RGBA', (W, H), bg + (255,))
    paint(f4, offset(big, 12, 14), shade)
    paint(f4, big, title)
    paint(f4, offset(solid, 16, 18), shade)
    f4.alpha_composite(subj)
    header(f4, a.header, a.number, title)
    frames.append(f4)

    f5 = halftone(bg)
    paint(f5, offset(big, 12, 14), shade)
    paint(f5, offset(big, -9, 7), accent)
    paint(f5, big, title)
    paint(f5, offset(solid, 16, 18), shade)
    f5.alpha_composite(subj)
    header(f5, a.header, a.number, title)
    frames.append(grain(f5))

    for i, f in enumerate(frames):
        f.convert('RGB').save(os.path.join(a.out, f'frame_{i:02d}.png'))

    names = ['00 Start', '01 Scale', '02 Type', '03 Colour', '04 Front', '05 Halftone']
    tw, th, pad, lab = 360, 480, 24, 56
    sheet = Image.new('RGB', (3 * tw + 4 * pad, 2 * (th + lab) + pad), (230, 228, 224))
    d = ImageDraw.Draw(sheet)
    lf = ImageFont.truetype(ANTON, 26)
    for i, f in enumerate(frames):
        x, y = pad + (i % 3) * (tw + pad), pad + (i // 3) * (th + lab)
        sheet.paste(f.convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 10), names[i], font=lf, fill=(10, 10, 10))
    sheet.save(os.path.join(a.out, 'steps.png'))
    print(f'saved 6 frames and steps.png to {a.out}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='transparent PNG of the subject (cutout.py makes one)')
    p.add_argument('--word', required=True, help='3-6 letters work best, e.g. SOUR')
    p.add_argument('--bg', required=True, help='background hex, taken from a second colour of the subject')
    p.add_argument('--title', default='FDF3DE', help='title hex (default off-white)')
    p.add_argument('--accent', default='E8432B', help='off-register edge hex, another subject colour')
    p.add_argument('--header', default='', help='small text top left')
    p.add_argument('--number', default='NO. 01', help='small text top right')
    p.add_argument('--max-w', type=int, default=1180, help='largest subject width in px')
    p.add_argument('--max-h', type=int, default=1060, help='largest subject height in px')
    p.add_argument('--dx', type=int, default=0, help='nudge the subject left (-) or right (+)')
    p.add_argument('--bottom-pad', type=int, default=15, help='how far the subject runs off the bottom')
    p.add_argument('--out', required=True)
    build(p.parse_args())
