"""The Science Lab's pictures (Mac, Dec 22, 2026): cuts Mac's seven Gemini sheets in school-art/science/ into school/art/science/.
python3 school/science_art.py   (then python3 school/build.py). White around a thing (and in its holes) goes clear; white shine inside it stays."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC, OUT = 'school-art/science/', 'school/art/science/'; os.makedirs(OUT, exist_ok=True)
def clear(im, holes=(), t=242):
    """white joined to the outside -> clear, with soft edges that keep the thing's own color (no white line around it)"""
    im = im.convert('RGB'); W, H = im.size; r, g, b = im.split(); low = ImageChops.darker(ImageChops.darker(r, g), b)
    m = Image.new('L', (W + 2, H + 2), 255); m.paste(low.point(lambda v: 255 if v >= t else 0), (1, 1))   # 255 = white
    for p in [(0, 0), *[(x + 1, y + 1) for x, y in holes]]:
        assert m.getpixel(p) >= 128, ('not white here', p); ImageDraw.floodfill(m, p, 128)
    out = m.point(lambda v: 255 if v == 128 else 0).crop((1, 1, W + 1, H + 1))
    solid = ImageChops.invert(out.filter(ImageFilter.MaxFilter(7)))   # well inside the thing: true colors
    fill = im.copy(); fill.putalpha(solid); px = fill
    for _ in range(3):   # the true colors spread out over the edge
        blur = Image.merge('RGBA', [ImageChops.multiply(c, px.getchannel('A')) for c in px.split()[:3]] + [px.getchannel('A')]).filter(ImageFilter.BoxBlur(3))
        A = blur.getchannel('A').load(); Q = [c.load() for c in blur.split()[:3]]; P = px.load()
        edge = ImageChops.multiply(ImageChops.invert(px.getchannel('A')), out.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MinFilter(3)).point(lambda v: 255 - v)); box = edge.getbbox()
        if not box: break
        E = edge.load()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                if E[x, y] and P[x, y][3] < 255 and A[x, y] > 8: a = A[x, y]; P[x, y] = tuple(min(255, Q[i][x, y] * 255 // a) for i in range(3)) + (255,)
    res = Image.new('RGBA', (W, H)); R, I, O, S, P = res.load(), im.load(), out.load(), solid.load(), px.load()
    for y in range(H):
        for x in range(W):
            if S[x, y]: R[x, y] = I[x, y] + (255,); continue
            if O[x, y] and P[x, y][3] == 0: continue
            c, p = P[x, y][:3], I[x, y]
            d = sum((255 - v) ** 2 for v in c); a = 1 if d < 300 else max(0, min(1, sum((255 - p[i]) * (255 - c[i]) for i in range(3)) / d))
            if O[x, y]: a = min(a, .5) if a > .06 else 0
            R[x, y] = tuple(c) + (round(255 * a),)
    return res
def save(im, name, w, trim=True):
    if trim: im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(OUT + name + '.png'); print(name, im.size)
def sheet(f): return Image.open(SRC + f + '.jpg')
K = 2000 / 1932
def box(*v): return [round(x * K) for x in v]
def main(only=''):
    jobs = {}
    for i, n in enumerate('wood metal rock paper plastic sponge cotton rope yarn'.split()):
        c, r = i % 3, i // 3; jobs['m-' + n] = ('materials', (c * 667, r * 667, min(2000, c * 667 + 667), min(2000, r * 667 + 667)), [(970 * 2000 // 1932 - 667, 1548 * 2000 // 1932 - 1334)] if n == 'rope' else [], 420, True)
    for n, x, y in (('paper', 501, 129), ('soggy', 1431, 129), ('sponge', 501, 1051), ('plastic', 1431, 1051)): jobs['umb-' + n] = ('umbrellas', box(x - 400, y - 14, x + 400, y + 776), [], 760, False)   # all the same size, the pole in the same place
    for n, b in (('wood', (1080, 180, 1752, 852)), ('frosted', (180, 1080, 852, 1752)), ('clear', (1080, 1080, 1752, 1752))): jobs['win-' + n] = ('window', box(*b), [], 640, True)
    for n, b in (('rock', (90, 200, 890, 800)), ('metal', (1040, 200, 1850, 800)), ('cotton', (90, 1140, 890, 1730)), ('squished', (1040, 1140, 1850, 1730))): jobs['pil-' + n] = ('pillows', box(*b), [], 760, True)
    for n, y0, y1 in (('wood', 140, 300), ('metal', 730, 890), ('rope', 1330, 1810)): jobs['jump-' + n] = ('jump-ropes', box(60, y0, 1872, y1), [], 1500, False)
    for n, x in (('wood', 397), ('yarn', 1000), ('metal', 1603)): jobs['mir-' + n] = ('mirrors', (x - 260, 150, x + 260, 975), [], 520, False)
    for n, b, h in (('can', (140, 115, 640, 500), [(485, 215)]), ('flashlight', (760, 200, 1240, 425), []), ('press', (1420, 90, 1800, 525), []), ('flower', (250, 600, 520, 1030), []), ('drop', (870, 640, 1130, 990), []), ('puddle', (1360, 740, 1860, 910), [])):
        jobs['t-' + n] = ('tools', b, [(x - b[0], y - b[1]) for x, y in h], 520, True)
    for name, (f, b, holes, w, trim) in jobs.items():
        if only and not name.startswith(only): continue
        save(clear(sheet(f).crop(b), holes), name, w, trim)
    if not only or 'win-frame'.startswith(only):   # the window frame, its green opening clear
        im = clear(sheet('window').crop(box(140, 180, 890, 900))); P = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = P[x, y]
                if a and g - max(r, b) > 60: P[x, y] = (0, 104, 96, 0)
                elif a and g - max(r, b) > 14 and r < 60 and g > 112 and b < 100: k = min(1, (g - 104) / 98); P[x, y] = (0, 104, 96, round(255 * (1 - k)))
        save(im, 'win-frame', 760, False)
if __name__ == '__main__':
    import sys; main(sys.argv[1] if len(sys.argv) > 1 else '')
