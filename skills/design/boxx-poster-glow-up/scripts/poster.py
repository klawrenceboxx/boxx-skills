"""Build the 5-step poster glow-up: six frames (start + steps 1-5).

    python3 poster.py subject_cut.png --word SOUR --bg 3A64D6 --accent E8432B \\
        --header "RIDICULOUSLY SOUR CANDY" --number "NO. 01" --out out/sour

Neon version (the ROAR example):

    python3 poster.py roar_cut.png --word ROAR --bg 0B0809 --title 02FB8C --stroke --finish neon \\
        --glow 02FB8C --halo F52A7B --lit none --dark 1A1014 --header "COLD-PRESSED GINGER" --number "NO. 02" \\
        --max-w 1400 --max-h 1040 --bottom-pad 140 --out out/roar

Writes out/sour/frame_00.png ... frame_05.png (1080x1440) and steps.png (a contact sheet).
frame_05.png is the finished poster.

  00 start   small title, small subject, white
  01 scale   make the subject way bigger
  02 type    make the title huge, in a tall heavy font (Anton)
  03 colour  take the colours from the subject: --bg and --title
  04 interact the subject meets the letters (--interact), hard shadows, small text on top
               front   = subject in front of the whole title (default)
               through = title over the top of the subject, subject over the bottom: it comes up through the word
               behind  = title over the subject; the subject peeks out below it
             --stroke   = the letters move in front of the subject and keep only their outline (no fill, no shadows)
  05 finish   the biggest change (--finish)
               halftone = dots that grow down the page + off-register edge + grain (default)
               grain    = smooth gradient + heavy film grain, lifted blacks, vignette
               neon     = dark wall (--dark), title as a glowing tube (--glow), subject halo (--halo), its neon parts lit

Needs: pip install pillow numpy opencv-python
"""
import argparse
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
STROKE = 11   # outline width for --stroke and the neon tube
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


def film(img, seed=11):
    rng = np.random.default_rng(seed); a = np.array(img.convert('RGB')).astype(np.float32)
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .65 + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.8) * .9
    lum = a.mean(axis=2, keepdims=True) / 255
    a = a + g[..., None] * 22 * (.55 + 3.6 * lum * (1 - lum)) + np.dstack([cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) for _ in range(3)]) * 4
    a = a * .94 + 12
    yy, xx = np.mgrid[0:H, 0:W]; d = ((xx - W / 2) / (W * .75))**2 + ((yy - H / 2) / (H * .75))**2
    return Image.fromarray(np.clip(a * (1 - .22 * np.clip(d, 0, 1))[..., None], 0, 255).astype(np.uint8)).convert('RGBA')


def gradient(bg):
    top, bot = mix(bg, (0, 0, 0), .6), mix(bg, (255, 255, 255), .12)
    g = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        g[y, :] = mix(top, bot, (y / H) ** .9)
    return Image.fromarray(g).convert('RGBA')



def _glow(mask, col, sigmas=((60, .9), (18, 1.0), (5, 1.0))):
    """Additive glow (float HxWx3, 0-255) from an L mask. Wide blurs at quarter size."""
    m = np.asarray(mask, np.float32) / 255
    out = np.zeros((H, W, 3), np.float32)
    c = np.array(col, np.float32)
    for sg, k in sigmas:
        if sg >= 12:
            q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            b = cv2.resize(cv2.GaussianBlur(q, (0, 0), sg / 4), (W, H), interpolation=cv2.INTER_LINEAR)
        else:
            b = cv2.GaussianBlur(m, (0, 0), sg)
        out += b[..., None] * c * k
    return out


def _add(img, glow):
    a = np.asarray(img.convert('RGB'), np.float32) + glow
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def _tube(mask, px=9):
    m = np.asarray(mask, np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px, px))
    return Image.fromarray(cv2.subtract(cv2.dilate(m, k), cv2.erode(m, k)))


def neon(big, subj, title_glow, subj_glow, mode, head_l, head_r, dark, tube_over=True, lit_col=None):
    """Neon sign: dark wall, title as a glowing tube, subject haloed, its brightest accent lit."""
    g = np.zeros((H, W, 3), np.float32)
    top, bot = np.array(mix(dark, (0, 0, 0), .55), np.float32), np.array(dark, np.float32)
    t = (np.arange(H, dtype=np.float32) / H)[:, None, None]
    g[:] = top * (1 - t) + bot * t
    base = Image.fromarray(g.astype(np.uint8)).convert('RGBA')

    tube = _tube(big, STROKE)
    core = mix(title_glow, (255, 255, 255), .6)

    def draw_title(img, mask_word, mask_tube):
        img = _add(img, _glow(mask_tube, title_glow, ((70, .55), (22, .9), (6, .9))))
        paint(img, mask_tube, core)
        return img

    solid = subj.getchannel('A').point(lambda v: 255 if v > 200 else 0)
    if not tube_over:
        base = draw_title(base, big, tube)
    halo = _glow(solid, subj_glow, ((80, .55), (26, .5)))  # halo behind the subject
    # pockets of background boxed in by the subject (e.g. between an arm and the body) keep the plain wall colour
    open_bg = (np.asarray(subj.getchannel('A')) < 128).astype(np.uint8)
    n, lb = cv2.connectedComponents(open_bg, connectivity=4)
    seeds = set(np.unique(np.concatenate([lb[0], lb[:, 0], lb[:, -1]]))) - {0}
    pocket = ((open_bg == 1) & ~np.isin(lb, list(seeds))).astype(np.float32)
    pocket = cv2.GaussianBlur(cv2.dilate(pocket, np.ones((5, 5), np.uint8)), (0, 0), 3)
    base = _add(base, halo * (1 - np.clip(pocket, 0, 1))[..., None])
    base.alpha_composite(subj)
    # light up the subject's own neon colour (pixels close to title_glow)
    a = np.asarray(subj, np.float32)
    if lit_col == 'none':
        lit_col = title_glow; skip_lit = True
    else:
        skip_lit = False
    lit_col = lit_col or title_glow
    d = np.abs(a[..., :3] - np.array(lit_col, np.float32)).sum(axis=2)
    lit = ((d < 120) & (a[..., 3] > 200)).astype(np.uint8) * 255
    if not skip_lit:
        base = _add(base, _glow(Image.fromarray(lit), lit_col, ((30, .6), (8, .7))))
    if tube_over:
        base = draw_title(base, big, tube)
    elif mode == 'through':
        bb = big.getbbox(); cut = bb[1] + int((bb[3] - bb[1]) * .55)
        tw, tt = big.copy(), tube.copy()
        ImageDraw.Draw(tw).rectangle([0, cut, W, H], fill=0); ImageDraw.Draw(tt).rectangle([0, cut, W, H], fill=0)
        paint(base, tt, core)
    hl = Image.new('L', (W, H), 0)
    header(hl, head_l, head_r, 255)
    base = _add(base, _glow(hl, title_glow, ((10, .9),)))
    paint(base, hl, core)
    # scanlines + fine grain
    a = np.asarray(base.convert('RGB'), np.float32)
    a[::3] *= .93
    a += np.random.default_rng(5).normal(0, 6, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def compose(base, big, subj, solid, title, shade, mode):
    """Title + subject + shadows for steps 04/05, in the chosen interaction."""
    paint(base, offset(big, 12, 14), shade)
    if mode == 'behind':
        paint(base, offset(solid, 16, 18), shade); base.alpha_composite(subj); paint(base, big, title); return
    paint(base, big, title)
    paint(base, offset(solid, 16, 18), shade); base.alpha_composite(subj)
    if mode == 'through':
        bb = big.getbbox(); cut = bb[1] + int((bb[3] - bb[1]) * .55)
        top = big.copy(); ImageDraw.Draw(top).rectangle([0, cut, W, H], fill=0)
        paint(base, top, title)


def build(a):
    global ANTON
    if a.font:
        ANTON = a.font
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
    if a.stroke:   # letters move in front of the subject and keep only their outline
        f4.alpha_composite(subj)
        paint(f4, _tube(big, STROKE), title)
    else:
        compose(f4, big, subj, solid, title, shade, a.interact)
    header(f4, a.header, a.number, title)
    frames.append(f4)

    if a.finish == 'neon':
        frames.append(neon(big, subj, hexrgb(a.glow or a.accent), hexrgb(a.halo or a.title), a.interact, a.header, a.number, hexrgb(a.dark), not a.tube_under, ('none' if a.lit == 'none' else hexrgb(a.lit) if a.lit else None)))
    elif a.finish == 'grain':
        f5 = gradient(bg)
        compose(f5, big, subj, solid, title, shade, a.interact)
        header(f5, a.header, a.number, title)
        frames.append(film(f5))
    else:
        f5 = halftone(bg)
        paint(f5, offset(big, -9, 7), accent)
        compose(f5, big, subj, solid, title, shade, a.interact)
        header(f5, a.header, a.number, title)
        frames.append(grain(f5))

    for i, f in enumerate(frames):
        f.convert('RGB').save(os.path.join(a.out, f'frame_{i:02d}.png'))

    names = ['00 Start', '01 Scale', '02 Type', '03 Colour', '04 Interact', '05 Finish']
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
    p.add_argument('--interact', choices=['front', 'through', 'behind'], default='front')
    p.add_argument('--finish', choices=['halftone', 'grain', 'neon'], default='halftone')
    p.add_argument('--glow', default=None, help='neon: tube colour (default --accent)')
    p.add_argument('--halo', default=None, help='neon: subject halo colour (default --title)')
    p.add_argument('--stroke', action='store_true', help='step 4: letters in front of the subject, outline only (pairs with --finish neon)')
    p.add_argument('--tube-under', action='store_true', help='neon: tube follows --interact instead of sitting over the subject')
    p.add_argument('--lit', default=None, help='neon: subject colour to light up (default --glow; none = nothing on the subject glows)')
    p.add_argument('--dark', default='2A0A22', help='neon: wall colour at the bottom')
    p.add_argument('--font', default=None, help='path to another .ttf for the title (default Anton)')
    p.add_argument('--out', required=True)
    build(p.parse_args())
