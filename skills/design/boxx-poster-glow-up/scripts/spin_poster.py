"""The spin look: an athlete in a place they don't belong. One colour over the whole photo, the athlete a little lighter and
in front of the title, and the room behind them spun into motion blur.

    python3 spin_poster.py cyclist.jpg laundromat.jpg --cut cyclist-cut.png --word SPIN --colour 2E7D5F --out out/spin

You need two pictures of the same size: the scene, and the same room with the athlete removed (ask the image model to edit the
first one, so nothing else moves). --cut is the athlete on a transparent background; without it, rembg makes the cut for you.

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet) and poster.png (2160x2880).

  00 start     small photo, small title, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a fat, heavy font
  03 colour    one colour over the whole photo, the subject a little lighter
  04 front     bring the subject in front of the title, with a shadow on the letters, and add small text
  05 finish    spin the room until it blurs, and keep the face sharp

Needs: pip install pillow numpy opencv-python (and rembg onnxruntime if you leave out --cut)
"""
import argparse
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 2160, 2880
HERE = os.path.dirname(os.path.abspath(__file__))
FAT = os.path.join(HERE, '..', 'fonts', 'DelaGothicOne-Latin.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'SpaceMono-Bold.ttf')
GREY = np.float32([.3, .59, .11])


def rgb(h):
    h = h.lstrip('#')
    return np.float32([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def over(base, col, a):
    return base * (1 - a[..., None]) + col * a[..., None]


def blur(im, s):
    return cv2.GaussianBlur(im, (0, 0), s)


def ramp(c):
    """five shades of one colour, almost black to almost white"""
    return np.stack([c * .13, c * .46, c, c * .42 + 255 * .58, c * .06 + 255 * .94])


def tone(im, shades, gamma=1.2, lo=.02, hi=.84):
    """swap the photo's colours for the shades: dark parts get the dark shade, light parts the light one (a gradient map)"""
    t = np.clip((im @ GREY / 255 - lo) / (hi - lo), 0, 1) ** gamma
    return np.stack([np.interp(t, np.linspace(0, 1, 5), shades[:, i]) for i in range(3)], -1).astype(np.float32)


def spin(im, c, deg, n=61):
    """radial blur, set to spin: the average of many tiny turns around c"""
    s = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    o = np.zeros_like(s)
    for t in np.linspace(-deg, deg, n):
        m = cv2.getRotationMatrix2D((c[0] / 2, c[1] / 2), float(t), 1)
        o += cv2.warpAffine(s, m, (s.shape[1], s.shape[0]), borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(o / n, (W, H), interpolation=cv2.INTER_CUBIC)


def cut(path, scene):
    if path:
        im = Image.open(path)
        if 'A' not in im.getbands():
            sys.exit('--cut needs a transparent background.')
        return np.asarray(im.getchannel('A'), np.float32) / 255
    try:
        from rembg import new_session, remove
    except ImportError:
        sys.exit('No --cut given. Run: pip install rembg onnxruntime')
    m = remove(Image.fromarray(scene.astype(np.uint8)), session=new_session('isnet-general-use'), only_mask=True)
    return np.clip((np.asarray(m, np.float32) / 255 - .2) / .6, 0, 1)


def empty(scene, room, m):
    """the room without the athlete, but with their shadow kept, so there is no bright rim around them"""
    d = blur(cv2.dilate((m > .03).astype(np.float32), np.ones((11, 11))), 4)
    q = np.clip((blur(scene @ GREY, 3) + 6) / (blur(room @ GREY, 3) + 6), .15, 1.3)
    v = (d < .005).astype(np.float32)
    num, den = np.zeros_like(q), np.zeros_like(q)
    for s, w in ((6, 1), (18, .05), (50, .002), (140, .0001)):
        num, den = num + w * blur(q * v, s), den + w * blur(v, s)
    return over(scene, room * (num / np.maximum(den, 1e-9))[..., None], d)


def clean(scene, m):
    """the athlete's own colour pushed out to the edge of the cut"""
    solid = (m > .97).astype(np.float32)
    den = blur(solid, 2.5)
    e = np.clip((.97 - m) / .3, 0, 1) * (den > .05) * .7
    return over(scene, blur(scene * solid[..., None], 2.5) / np.maximum(den, .05)[..., None], e)


def title(word, font, x0, y0, x1, y1, gap):
    f = ImageFont.truetype(font, 900)
    gs = []
    for ch in word:
        b = f.getbbox(ch)
        g = Image.new('L', (b[2] - b[0], b[3] - b[1]))
        ImageDraw.Draw(g).text((-b[0], -b[1]), ch, 255, font=f)
        gs.append(g.crop(g.getbbox()))
    kx = (x1 - x0 - gap * (len(word) - 1)) / sum(g.width for g in gs)
    ky = (y1 - y0) / max(g.height for g in gs)
    im, x = Image.new('L', (W, H)), x0
    for g in gs:
        g = g.resize((round(g.width * kx), round(g.height * ky)), Image.LANCZOS)
        im.paste(g, (round(x), round((y0 + y1 - g.height) / 2)))
        x += g.width + gap
    return np.asarray(im, np.float32) / 255


def label(items):
    im = Image.new('L', (W, H))
    d = ImageDraw.Draw(im)
    for x, y, text, size, side, space in items:
        f = ImageFont.truetype(MONO, size)
        for line in text.split('|'):
            w = sum(d.textlength(q, f) + space for q in line) - space
            cx = x - {'l': 0, 'c': w / 2, 'r': w}[side]
            for q in line:
                d.text((cx, y), q, 255, font=f)
                cx += d.textlength(q, f) + space
            y += round(size * 1.42)
    return np.asarray(im, np.float32) / 255


def save(im, path, small=True):
    g = (np.clip(im, 0, 255) + .5).astype(np.uint8)
    if small:
        g = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    Image.fromarray(g).save(path)
    return g


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('scene', help='the photo: one athlete in action, vertical 3:4, empty space at the top')
    p.add_argument('room', help='the same photo with the athlete removed, same size')
    p.add_argument('--cut', help='the athlete on a transparent background, same size (leave out to cut with rembg)')
    p.add_argument('--word', required=True, help='4 or 5 letters, e.g. SPIN, SAVE, SWISH')
    p.add_argument('--colour', '--color', required=True, help='hex: one strong, middle shade from the photo')
    p.add_argument('--letters', default='FFF1D6', help='title hex (default cream)')
    p.add_argument('--number', default='NO. 01', help='small text, top left')
    p.add_argument('--top', default='', help='small text, top middle')
    p.add_argument('--top-right', default='', help='small text, top right')
    p.add_argument('--note', default='', help='small text under the title; | starts a new line')
    p.add_argument('--foot', default='', help='small text, bottom right; | starts a new line')
    p.add_argument('--zoom', type=float, default=2.2, help='page pixels per photo pixel (bigger = closer)')
    p.add_argument('--middle', default='543,765', help='the photo pixel that lands in the middle of the page')
    p.add_argument('--turn', default='', help='the photo pixel the room turns around: their chest (default: found for you)')
    p.add_argument('--title-bottom', type=float, default=1010, help='where the title ends; it should reach just past the hair')
    p.add_argument('--spin', type=float, default=2.6, help='blur in degrees; too much and nobody can tell where they are')
    p.add_argument('--lighter', type=float, default=1, help='how much lighter the subject is; lower it for pale clothes')
    p.add_argument('--font', default=FAT, help='path to another .ttf for the title')
    p.add_argument('--out', required=True)
    o = p.parse_args()
    os.makedirs(o.out, exist_ok=True)

    read = lambda f: np.asarray(Image.open(f).convert('RGB'), np.float32)
    scene, room = read(o.scene), read(o.room)
    if scene.shape != room.shape:
        sys.exit('The two photos must be the same size.')
    m = cut(o.cut, scene)
    if m.shape != scene.shape[:2]:
        sys.exit('--cut must be the same size as the photo.')
    z, (mx, my) = o.zoom, [float(v) for v in o.middle.split(',')]
    sh, sw = m.shape
    mx = min(max(mx, W / 2 / z), sw - W / 2 / z) if sw * z > W else sw / 2
    my = min(max(my, H / 2 / z), sh - H / 2 / z) if sh * z > H else sh / 2
    if o.turn:
        cx, cy = [float(v) for v in o.turn.split(',')]
    else:
        ys, xs = np.where(m > .5)
        cx, cy = np.median(xs), np.percentile(ys, 28)
    c = ((cx - mx) * z + W / 2, (cy - my) * z + H / 2)

    def put(im, edge=cv2.BORDER_REFLECT):
        a = np.float32([[z, 0, W / 2 - mx * z], [0, z, H / 2 - my * z]])
        return cv2.warpAffine(im, a, (W, H), flags=cv2.INTER_CUBIC, borderMode=edge)

    rng = np.random.default_rng(4)
    noise = lambda s: (lambda n: n / n.std())(blur(rng.normal(0, 1, (H, W)).astype(np.float32), s))
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    photo, bg = put(scene), put(empty(scene, room, m))
    who, a = put(clean(scene, m)), np.clip(put(m, cv2.BORDER_CONSTANT), 0, 1)
    shades, cream, black = ramp(rgb(o.colour)), rgb(o.letters), rgb('141414')

    # a darker ceiling behind the title and a darker corner behind the small text
    v = np.clip(1 - np.hypot((xx - W) / 1000, (yy - H) / 700), 0, 1) ** .6 * (1 if o.foot else 0)
    up = np.clip(1 - (yy - o.title_bottom * .8) / 700, 0, 1)
    dark = (1 - .72 * v - .34 * up * (1 - v))[..., None]
    r = np.hypot(xx - c[0], yy - c[1])
    b = over(spin(bg, c, o.spin) * .72 + bg * .28, spin(bg, c, o.spin * 2.2), np.clip((r - 900) / 900, 0, 1) * .8)
    still, moving = tone(bg * dark, shades), tone(b * dark, shades)
    light = shades * (1 - .17 * o.lighter) + np.stack([shades[1] * .4, shades[2] * .8, shades[3] * .8, shades[4], [255] * 3]) * .17 * o.lighter
    lit = tone(np.clip((who - 110) * 1.12 + 101 + 10 * o.lighter, 0, 255), light.astype(np.float32), 1.05 - .15 * o.lighter, .02, .86)

    word = title(o.word, o.font, 60, 190, 2100, o.title_bottom, 14)
    fine, coarse = noise(1.3), cv2.resize(noise(1.3)[:H // 16, :W // 16], (W, H), interpolation=cv2.INTER_CUBIC)
    coarse = blur(coarse, 60)
    coarse /= coarse.std()
    ink = cream * (1 + .035 * coarse + .045 * fine)[..., None]
    worn = word * (1 - np.clip((fine + .5 * coarse - 2.35) * 2, 0, 1) * .75)
    move = lambda x, y, s: blur(cv2.warpAffine(a, np.float32([[1, 0, x], [0, 1, y]]), (W, H)), s)
    shadow = np.clip(.75 * move(-46, -16, 24) + .75 * move(-84, -14, 62) + .35 * move(0, -24, 40), 0, 1) * .95 * word
    side = [(70, 70, o.number, 40, 'l', 6), (W / 2, 70, o.top, 40, 'c', 6), (2090, 70, o.top_right, 40, 'r', 6),
            (70, o.title_bottom + 80, o.note, 34, 'l', 3),
            (2090, 2776 - 48 * o.foot.count('|'), o.foot, 34, 'r', 3)]
    text, grain = label([s for s in side if s[2]]), noise(1.1)[..., None] * 7

    def build(back, colour, alpha):
        q = over(over(back, ink, worn), shades[0] * .45 + shades[1] * .55, shadow)
        return over(q * (1 - alpha[..., None]) + colour + grain, cream, text)

    # the bike, feet and hands join the blur; the face and chest do not
    pre = np.dstack([lit * a[..., None], a * 255])
    k = np.clip((r - 700) / 900, 0, .75)[..., None]
    trail = pre * (1 - k) + spin(pre, c, o.spin / 2) * k

    start = np.ones((H, W, 3), np.float32) * 255
    h0 = round(960 * sh / sw)
    start[640:640 + h0, 600:1560] = cv2.resize(scene, (960, h0), interpolation=cv2.INTER_AREA)
    frames = [over(start, black, title(o.word, o.font, 820, 2060, 1340, 2220, 4)), photo, over(photo, black, word),
              over(over(still, lit, a), ink, worn) + grain, build(still, pre[..., :3], a),
              build(moving, trail[..., :3], np.clip(trail[..., 3] / 255, 0, 1))]
    save(frames[5], os.path.join(o.out, 'poster.png'), False)
    sheet = Image.new('RGB', (1176, 1032), (232, 232, 232))
    for i, f in enumerate(frames):
        g = save(f, os.path.join(o.out, f'frame_{i:02d}.png'))
        sheet.paste(Image.fromarray(g).resize((368, 490), Image.LANCZOS), (18 + i % 3 * 386, 17 + i // 3 * 508))
    sheet.save(os.path.join(o.out, 'steps.png'))
    print(f'saved {o.out}/poster.png')


if __name__ == '__main__':
    main()
