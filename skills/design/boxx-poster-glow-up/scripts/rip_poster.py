"""The rip look: a page with a living creature, torn in half to show its skeleton in the exact same position.

    python3 rip_poster.py t-rex.jpg skeleton.jpg --word BITE --page 1C5A34 --title C8FF00 --under B98A56 --ink 2B170A --out out/bite

You need two pictures of the same size: the subject, and the same picture with the subject turned into a skeleton (ask the image
model to edit the first one, so nothing else moves). --mask and --mask2 are their cut-outs (a transparent PNG, or white on black);
without them, rembg makes both for you.

Writes frame_00.png ... frame_05.png (1080x1440), steps.png (a contact sheet), poster.png (2160x2880) and torn-paper.png, the torn
edge on its own with its shadow, to lay over your own poster.

  00 start     small photo, small title, white
  01 bigger    make the subject way bigger
  02 title     make the title huge, in a tall, heavy font
  03 colours   dark for the background, bright for the title, both from the subject
  04 front     bring the subject in front of the title, and add small text
  05 rip       skeleton underneath, erase half of the top page, cover the edge with torn paper

Needs: pip install pillow numpy opencv-python (and rembg onnxruntime if you leave out the masks)
"""
import argparse
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, K = 2160, 2880, 2
HERE = os.path.dirname(os.path.abspath(__file__))
TALL = os.path.join(HERE, '..', 'fonts', 'Anton-Regular.ttf')
MONO = os.path.join(HERE, '..', 'fonts', 'JetBrainsMono-Bold.ttf')
GREY = np.float32([.299, .587, .114])
WHITE = np.float32([255, 255, 255])


def rgb(h):
    h = h.lstrip('#')
    return np.float32([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def over(base, col, a):
    return base * (1 - a[..., None]) + col * a[..., None]


def load(path):
    im = Image.open(path).convert('RGB')
    return np.asarray(im, np.float32), im


def mask(path, im):
    """the cut-out: from a file, or made with rembg"""
    if path:
        m = Image.open(path)
        m = m.getchannel('A') if m.mode in ('RGBA', 'LA') else m.convert('L')
        return np.asarray(m.resize(im.size), np.float32) / 255
    try:
        from rembg import remove, new_session
    except ImportError:
        sys.exit('No mask given. Either pass --mask and --mask2, or: pip install rembg onnxruntime')
    m = np.asarray(remove(im, session=new_session('isnet-general-use'), only_mask=True), np.float32) / 255
    return np.clip((m - .12) / .6, 0, 1)


def backdrop(im, m):
    """the photo with the subject painted out: the colours around it flow in, wider and wider"""
    hole = cv2.dilate((m > .05).astype(np.uint8), np.ones((21, 21), np.uint8)).astype(np.float32)[..., None]
    known, weight = im * (1 - hole), 1 - hole
    out, done = known.copy(), weight.copy()
    for s in (12, 40, 110, 260):
        size = (im.shape[1], im.shape[0])

        def far(z):
            return cv2.resize(cv2.GaussianBlur(cv2.resize(z, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), s / 4), size)
        w = far(weight[..., 0])[..., None]
        k = np.clip(w * 4, 0, 1) * (1 - np.clip(done, 0, 1))
        out += far(known) / np.maximum(w, 1e-4) * k
        done += k
    return np.clip(out / np.maximum(done, 1e-3), 0, 255)


def page_size(z):
    return np.clip(cv2.resize(np.float32(z), (W, H), interpolation=cv2.INTER_CUBIC), 0, 1 if z.ndim == 2 else 255)


def place(z, size, dy):
    """put the subject on the page: size 1 = as in the photo, dy = how far down (1080x1440 units)"""
    m = np.float32([[size, 0, W / 2 * (1 - size)], [0, size, dy * K]])
    return cv2.warpAffine(z, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT if z.ndim == 2 else cv2.BORDER_REPLICATE)


def make_room(photo, m, dy):
    """move the whole photo down, and stretch only the strip above the head to fill the gap"""
    top = int(np.argmax((m > .5).any(1)))
    r = (top + dy * K) / max(top, 1)
    if dy <= 0 or r > 6:
        return None
    n = 3 if r < 2.8 else 5 if r < 4.5 else 7
    c = (n - r) / (n - 1)
    y = np.arange(H, dtype=np.float32)
    t = y / (top + dy * K)
    y = np.where(t < 1, top * (c * t + (1 - c) * t ** n), y - dy * K).astype(np.float32)
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), y)
    return np.clip(cv2.remap(photo, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 255)


def tone(im, dark, mid, light, lift=False):
    """swap the photo's colours for three shades. lift keeps the page pale, so dark letters stay readable on it"""
    t = im @ GREY / 255
    if lift:
        a, b = np.percentile(t, [2, 98])
        t = np.clip((t - a) / max(b - a, .12), 0, 1) ** .8 * .55 + .42
    return np.stack([np.interp(t, [0, .5, 1], [dark[i], mid[i], light[i]]) for i in range(3)], -1).astype(np.float32)


def cloud(s, seed):
    n = np.random.default_rng(seed).normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), s / 2), (W, H))
    return n / n.std()


def title(word, top, bottom, worn):
    f = ImageFont.truetype(TALL, 900)
    x0, y0, x1, y1 = f.getbbox(word)
    im = Image.new('L', (x1 - x0, y1 - y0))
    ImageDraw.Draw(im).text((-x0, -y0), word, font=f, fill=255)
    w, h = 1000 * K, (bottom - top) * K
    m = np.zeros((H, W), np.float32)
    m[top * K:top * K + h, 40 * K:40 * K + w] = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    if worn:
        t = cloud(5, 1) * .6 + cloud(40, 2) * .9 + np.random.default_rng(3).normal(0, .45, (H, W)).astype(np.float32)
        m *= 1 - .55 * np.clip((cv2.GaussianBlur(t, (0, 0), 1.2) - 1.75) * 3, 0, 1)
    return m


def small(rows):
    im = Image.new('L', (W, H))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(MONO, 19 * K)
    for x, y, s, anchor in rows:
        d.text((x * K, y * K), s, font=f, fill=255, anchor=anchor)
    return np.asarray(im, np.float32) / 255


def wobble(n, seed, parts):
    r, o = np.random.default_rng(seed), np.zeros(n)
    for step, size in parts:
        k = int(n // step + 3)
        o += np.interp(np.arange(n) / step, np.arange(k), r.normal(0, size, k))
    return o


def tear(p, q, seed):
    """a torn edge from p to q. What is right of the direction p to q gets torn off.
    Returns: what is left of the top page, the same plus the white edge, the paper itself, and its shadow."""
    p, q = np.float32(p) * K, np.float32(q) * K
    n = float(np.linalg.norm(q - p))
    u = (q - p) / n
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    s = (x - p[0]) * u[0] + (y - p[1]) * u[1]
    d = -(x - p[0]) * u[1] + (y - p[1]) * u[0]
    N = int(n) + 3200
    at = np.clip(s + 1600, 0, N - 1).ravel()
    ink = wobble(N, seed, [(460, 26), (140, 10), (44, 4.8), (14, 2.2), (4, 1.2)])
    wide = 40 * np.clip(.95 + .45 * wobble(N, seed + 1, [(240, .8), (80, .5)]), .3, 2) + wobble(N, seed + 2, [(28, 4), (6, 2.2)])
    ink, wide = [np.interp(at, np.arange(N), v).reshape(H, W).astype(np.float32) for v in (ink, np.maximum(wide, 6))]
    keep, edge, t = np.clip(ink - d + .5, 0, 1), np.clip(ink + wide - d + .5, 0, 1), np.clip((d - ink) / wide, 0, 1)
    fibre = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.4)
    paper = np.float32([246, 242, 233]) * (1 - .10 * np.exp(-(t / .16) ** 2) - .07 * t ** 3 + .022 * fibre / fibre.std() + .02 * cloud(7, seed))[..., None]

    def fall(b, dx, dy):
        return cv2.warpAffine(cv2.GaussianBlur(edge, (0, 0), b * K), np.float32([[1, 0, dx * K], [0, 1, dy * K]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return keep, edge, paper, np.clip(.62 * fall(16, 5, 13) + .35 * fall(3.5, 2, 4), 0, .85)


def finish(c, seed=5):
    """a little paper and grain, so every layer looks printed"""
    g = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)
    return np.clip(c * (1 + .018 * cloud(3, 8) + .012 * cloud(60, 9))[..., None] + g[..., None] * 10, 0, 255)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('subject', help='the living subject, in its scene')
    p.add_argument('skeleton', help='the same picture, with the subject as a skeleton')
    p.add_argument('--mask', help='cut-out of the subject')
    p.add_argument('--mask2', help='cut-out of the skeleton')
    p.add_argument('--word', required=True)
    p.add_argument('--page', required=True, help='dark background colour, from the subject')
    p.add_argument('--title', required=True, help='bright title colour, from the subject')
    p.add_argument('--under', required=True, help='pale background colour of the page underneath')
    p.add_argument('--ink', required=True, help='dark title colour of the page underneath')
    p.add_argument('--side', choices=['right', 'left'], default='right', help='which side is torn off. Pick the side the nose points to')
    p.add_argument('--rip', default='', help='where the tear crosses the top and the bottom of the page, for example 800,330')
    p.add_argument('--seed', type=int, default=13, help='another number, another tear')
    p.add_argument('--size', type=float, default=1.0)
    p.add_argument('--dy', type=int, default=30, help='move the subject down, to give the title room')
    p.add_argument('--number', default='NO. 01')
    p.add_argument('--label', default='ALIVE')
    p.add_argument('--label2', default='MILLIONS OF YEARS LATER', help='use | for a new line')
    p.add_argument('--label2-at', default='', help='x,y of the second label')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)

    photo, im = load(a.subject)
    bones, im2 = load(a.skeleton)
    if im.size != im2.size:
        sys.exit(f'The two pictures must be the same size: {im.size} and {im2.size}')
    m1, m2 = mask(a.mask, im), mask(a.mask2, im2)
    room, room2 = page_size(backdrop(photo, m1)), page_size(backdrop(bones, m2))
    S, A = place(page_size(photo), a.size, a.dy), place(page_size(m1), a.size, a.dy)
    B, M = place(page_size(bones), a.size, a.dy), place(page_size(m2), a.size, a.dy)
    page, bright, under, ink = rgb(a.page), rgb(a.title), rgb(a.under), rgb(a.ink)

    right = a.side == 'right'
    top_x, bottom_x = [int(v) for v in a.rip.split(',')] if a.rip else (800, 330) if right else (250, 690)
    line = ((bottom_x, 1440), (top_x, 0)) if right else ((top_x, 0), (bottom_x, 1440))
    lx, ly = [int(v) for v in a.label2_at.split(',')] if a.label2_at else (1040, 1350) if right else (40, 1350)
    near, far = (40, 1040) if right else (1040, 40)

    def anchor(x):
        return 'lm' if x < 540 else 'rm'
    text1 = small([(near, 34, 'FIG. A', anchor(near)), (540, 34, a.label, 'mm')])
    text2 = small([(far, 34, a.number, anchor(far)), (lx, ly, 'FIG. B', anchor(lx))] + [(lx, ly + 28 * (i + 1), s, anchor(lx)) for i, s in enumerate(a.label2.split('|'))])

    plain, worn = title(a.word, 66, 560, False), title(a.word, 66, 560, True)

    def pop(x, k, b=0):
        return np.clip((x - 128) * k + 128 + b, 0, 255)

    def sheet(bg, col, sub, cut, words, dark):
        """background, title, soft shadow, subject, small text"""
        c = over(bg, col, worn)
        sh = cv2.warpAffine(cv2.GaussianBlur(cut, (0, 0), 14 * K), np.float32([[1, 0, 6 * K], [0, 1, 10 * K]]), (W, H))
        return over(over(c * (1 - dark * sh)[..., None], sub, cut), col, words)

    night = tone(room, page * .18, page, page * .5 + WHITE * .32) * .66
    scene = make_room(page_size(photo), page_size(m1), a.dy) if a.size == 1 else None
    scene = over(room, S, A) if scene is None else scene
    first = rgb('F7F7F7') if (scene[60 * K:560 * K] @ GREY).mean() < 92 else rgb('141414')
    living = sheet(night, bright, pop(S, 1.12), A, text1, .45)
    dead = sheet(tone(room2, under * .3, under, under * .25 + WHITE * .72, True), ink, pop(B, 1.1, 8), M, text2, .5)

    f0 = np.full((H, W, 3), 255, np.float32)
    f0[330 * K:943 * K, 310 * K:770 * K] = cv2.resize(scene, (460 * K, 613 * K), interpolation=cv2.INTER_AREA)
    tiny = Image.new('L', (W, H))
    ImageDraw.Draw(tiny).text((W // 2, 1020 * K), a.word, font=ImageFont.truetype(TALL, 84 * K), fill=255, anchor='mm')
    keep, edge, paper, shade = tear(*line, a.seed)
    ripped = over(over(dead * (1 - shade)[..., None], paper, edge), living, keep)
    frames = [over(f0, rgb('141414'), np.asarray(tiny, np.float32) / 255), scene, over(scene, first, plain),
              over(over(night, pop(S, 1.12), A), bright, plain), finish(living), finish(ripped)]

    white = edge * (1 - keep)
    alpha = white + shade * (1 - keep) * (1 - white)
    lone = np.dstack([paper * (white / np.maximum(alpha, 1e-4))[..., None], alpha * 255])
    Image.fromarray(np.clip(lone, 0, 255).astype(np.uint8)).save(f'{a.out}/torn-paper.png')

    strip = Image.new('RGB', (3 * 540 + 4 * 20, 2 * 720 + 3 * 20), (229, 227, 223))
    for i, f in enumerate(frames):
        im = Image.fromarray(np.clip(f + .5, 0, 255).astype(np.uint8))
        if i == 5:
            im.save(f'{a.out}/poster.png')
        im.resize((1080, 1440), Image.LANCZOS).save(f'{a.out}/frame_{i:02d}.png')
        strip.paste(im.resize((540, 720), Image.LANCZOS), (20 + i % 3 * 560, 20 + i // 3 * 740))
    strip.save(f'{a.out}/steps.png')
    print(f'{a.out}/poster.png')


if __name__ == '__main__':
    main()
