"""The rackets and paddles sold at the Department Store's Sports sign (Mac, Dec 24, 2026): the front view of each sheet
(tennis/art/gear-<game>-<color>-src.jpg) -> items/<racket|paddle>-<color>.webp. Every sheet has the same shape in the same place as Mac's
gray one, so the gray one's cut-out (racket-<game>.webp) is used for all: white stripes stay white.   python3 tennis/cut_gear.py [preview.png]"""
import glob, os, sys
sys.path.insert(0, 'tennis')
from PIL import Image, ImageChops
from cut_art import racket, off_white, A, SHEET
KIND = {'tennis': 'racket', 'pickleball': 'paddle'}
def grown(k):   # the gray one's alpha on the whole crop, so it lines up; the paddle has no holes
    from PIL import ImageDraw
    im = off_white(Image.open(A + SHEET[k]).crop((150, 88, 530, 835))); m = Image.new('L', im.size, 255)
    ImageDraw.Draw(m).rectangle((285, 500, 380, 747), fill=0); a = ImageChops.multiply(im.getchannel('A'), m)
    return a, a.point(lambda v: 255 if v > 60 else 0).getbbox()
# each paddle's handle goes with its colors, like the rackets' (Mac, Dec 24, 2026); the wrap lines, shade and shine stay
HANDLE = {'pink-purple': (112, 62, 152), 'teal-coral': (240, 108, 82), 'navy-yellow': (48, 158, 214), 'blue-gold': (34, 104, 180), 'green': (122, 188, 160), 'black': (92, 97, 104)}
def handle(im, c):
    p = im.load(); base = (222 + 160 + 108) / 3
    for y in range(525, im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]; w = max(0, min(1, (r - b - 22) / 30))   # only the tan, not the collar above it
            if y > 545: w = 1
            if a and w:
                f = (r + g + b) / 3 / base; n = [v * f if f <= 1 else v + (255 - v) * min(1, (f - 1) * 1.3) for v in c]
                p[x, y] = tuple(max(0, min(255, round(o * (1 - w) + v * w))) for o, v in zip((r, g, b), n)) + (a,)
    return im
out = []
for k in KIND:
    a, bb = grown(k); ap = a.load()
    for f in sorted(glob.glob(A + f'gear-{k}-*-src.jpg')):
        im = Image.open(f).convert('RGB'); im = im.resize((2000, 1500), Image.LANCZOS) if im.width != 2000 else im
        im = im.crop((150, 88, 530, 835)).convert('RGBA'); p = im.load(); off = 0
        for j in range(im.height):
            for i in range(im.width):
                t = ap[i, j] / 255; r, g, b, _ = p[i, j]
                if min(r, g, b) < 200 and t < .2 and not (i > 285 and j > 500): off += 1   # color outside the gray one's shape: it would not line up
                p[i, j] = tuple(max(0, min(255, round(255 - (255 - c) / t))) if 0 < t < 1 else c for c in (r, g, b)) + (ap[i, j],)
        im = im.crop(bb); n = f"{KIND[k]}-{os.path.basename(f)[len('gear-' + k) + 1:-8]}"
        if n[7:] in HANDLE and k == 'pickleball': im = handle(im, HANDLE[n[7:]])
        im.save(f'items/{n}.webp', quality=92, method=6); out.append(im); print(n, im.size, 'outside', off)
if len(sys.argv) > 1:
    s = Image.new('RGB', (6 * 230, 2 * 460), (120, 170, 120))
    for i, im in enumerate(out): q = im.resize((220, round(im.height * 220 / im.width))); s.paste(q, (i % 6 * 230 + 5, i // 6 * 460 + 5), q)
    s.save(sys.argv[1])
