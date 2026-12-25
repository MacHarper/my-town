"""Tennis and Pickleball pictures (Mac, Dec 24, 2026), cut from Mac's pictures in tennis/art/:
court-<game>-src.jpg -> court-<game>.jpg (the whole picture, 2000 x 1116) and net-<game>.webp (only the net, laid over a ball behind it);
rackets-src.jpg / paddles-src.jpg -> racket-<game>.webp (the front view), racket-<game>-blue.webp (the computer's, its dark gray turned blue), ball-<game>.webp.
Also items/act-<game>.webp for the health meter.   python3 tennis/cut_art.py [preview.png]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = 'tennis/art/'
SHEET = {'tennis': 'rackets-src.jpg', 'pickleball': 'paddles-src.jpg'}
NET = {'tennis': (490, 700, 1510, 828), 'pickleball': (490, 688, 1510, 834)}   # posts, mesh and tape

def off_white(im, lo=8, hi=44):   # see-through where it is white, with the white taken out of the soft edges
    im = im.convert('RGB'); out = Image.new('RGBA', im.size); p = im.load(); o = out.load()
    for j in range(im.height):
        for i in range(im.width):
            r, g, b = p[i, j]; a = max(0, min(1, (255 - min(r, g, b) - lo) / (hi - lo)))
            if a: o[i, j] = tuple(max(0, min(255, round(255 - (255 - c) / a))) if a < 1 else c for c in (r, g, b)) + (round(a * 255),)
    return out
def racket(k):
    im = off_white(Image.open(A + SHEET[k]).crop((150, 88, 530, 835)))
    m = Image.new('L', im.size, 255); ImageDraw.Draw(m).rectangle((285, 500, 380, 747), fill=0)   # the ball beside it stays out
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return im.crop(im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox())
def blue(im):   # the dark gray turned the scoreboard's blue; the wood handle and the strings stay
    im = im.copy(); p = im.load()
    for j in range(im.height):
        for i in range(im.width):
            r, g, b, a = p[i, j]; l = (r + g + b) / 3
            if a and b >= r and l < 175:
                k = min(1, (175 - l) / 20); n = (l * .7 + 6, l * 1.45 + 26, l * 1.7 + 86)
                p[i, j] = tuple(min(255, round(c * (1 - k) + v * k)) for c, v in zip((r, g, b), n)) + (a,)
    return im
def ball(k):
    im = Image.open(A + SHEET[k]).convert('RGB').crop((446, 600, 596, 750)).convert('RGBA')
    m = Image.new('L', (600, 600)); ImageDraw.Draw(m).ellipse((5, 5, 594, 594), fill=255); im.putalpha(m.resize((150, 150), Image.LANCZOS)); return im
def net(k, court):
    x0, y0, x1, y1 = NET[k]; im = court.crop(NET[k]).convert('RGBA'); p = im.load(); last = 816 if k == 'pickleball' else 819
    for i in range(im.width):
        X = x0 + i; post = X < 513 or X > 1487; top = None
        for j in range(im.height):
            r, g, b, _ = p[i, j]; Y = y0 + j; v = 0; white = min(r, g, b) > 185
            if white and top is None and 508 < X < 1492: top = j   # the tape: the first white from the top, never a court line seen through the mesh
            if top is not None and white and j < top + 12 or white and 994 < X < 1006 and Y <= last: v = 255
            elif post and b > r + 25 and b > g or not post and top is not None and j > top and Y <= last: v = round(max(0, min(1, (98 - (r + g + b) / 3) / 22)) * 255)
            p[i, j] = (r, g, b, v)
    return im

if __name__ == '__main__':
    sheet = Image.new('RGB', (1500, 900), (120, 170, 120)); y = 0
    for k in ('tennis', 'pickleball'):
        court = Image.open(A + f'court-{k}-src.jpg').convert('RGB'); court = court.resize((2000, 1125), Image.LANCZOS) if court.size != (2000, 1125) else court
        n = net(k, court); court.crop((0, 0, 2000, 1116)).save(A + f'court-{k}.jpg', quality=90, optimize=True, progressive=True); n.save(A + f'net-{k}.webp', lossless=True)
        r = racket(k); c = blue(r); b = ball(k)
        r.save(A + f'racket-{k}.webp', quality=92); c.save(A + f'racket-{k}-blue.webp', quality=92); b.save(A + f'ball-{k}.webp', quality=92)
        pic = Image.new('RGBA', (240, 240)); q = r.resize((round(r.width * 226 / r.height), 226), Image.LANCZOS); pic.alpha_composite(q, (45, 7)); pic.alpha_composite(b.resize((74, 74), Image.LANCZOS), (138, 152)); pic.save(f'items/act-{k}.webp', quality=92)
        print(k, 'racket', r.size, 'net', n.size, 'ball', b.size)
        x = 0
        for im, s in ((r, .55), (c, .55), (b, 1), (pic, 1)): q = im.resize((round(im.width * s), round(im.height * s))); sheet.paste(q, (x, y), q); x += q.width + 15
        q = n.resize((800, round(n.height * 800 / n.width))); sheet.paste(q, (690, y + 270), q); y += 440
    if len(sys.argv) > 1: sheet.save(sys.argv[1])
