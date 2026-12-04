"""Cut the vehicle pictures (Mac, Dec 1, 2026). python3 go-kart/cut_vehicles.py <upload folder>
Store sheet 2.jpg (2x2) -> items/vehicle-*.webp; front views (3x3 sheets, one cell each) -> go-kart/art/front-*.webp"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
src = sys.argv[1]
def clear(im, tol=34, shadow=False):
    im = im.convert('RGBA'); w, h = im.size; px = im.load()
    def bg(p):
        r, g, b = p[:3]
        if min(r, g, b) > 255 - tol: return True
        return shadow and abs(r - g) < 22 and abs(g - b) < 22 and 150 < r < 245 and r - b < 30   # the soft gray ground shadow
    seen = set(); st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while st:
        x, y = st.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h): continue
        seen.add((x, y))
        if not bg(px[x, y]): continue
        px[x, y] = (255, 255, 255, 0); st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return im.crop(im.getbbox())
def biggest(im):   # keep only the biggest piece (drops bits of the row above that reach into the cell)
    a = im.split()[3].point(lambda v: 255 if v > 20 else 0); w, h = im.size; ap = a.load(); lab = {}; best = None
    for y0 in range(h):
        for x0 in range(w):
            if ap[x0, y0] and (x0, y0) not in lab:
                st, comp = [(x0, y0)], []
                lab[(x0, y0)] = 1
                while st:
                    x, y = st.pop(); comp.append((x, y))
                    for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                        if 0 <= q[0] < w and 0 <= q[1] < h and ap[q] and q not in lab: lab[q] = 1; st.append(q)
                if not best or len(comp) > len(best): best = comp
    keep = Image.new('L', im.size, 0); kp = keep.load()
    for q in best: kp[q] = 255
    out = im.copy(); out.putalpha(Image.composite(im.split()[3], keep, keep)); return out.crop(out.getbbox())
def holes(im, shadow):   # white (and for the bike, gray ground) showing through closed shapes like wheels
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            if a and (min(r, g, b) > 228 or shadow and abs(r - g) < 22 and abs(g - b) < 22 and 150 < r < 245): px[x, y] = (255, 255, 255, 0)
    return im
def defringe(im, n):   # trim the pale edge left from the white background (Mac, Dec 3, 2026: a faint white outline showed)
    a = im.split()[3]; e = a.filter(ImageFilter.MinFilter(n)); soft = e.filter(ImageFilter.GaussianBlur(.7))
    im = im.copy(); im.putalpha(ImageChops.darker(soft, e.point(lambda v: 255 if v else 0))); return im
def cutline(im):   # where the picture was cut by its sheet cell: the highest long straight edge on the left or right side, or the bottom
    a = im.split()[3].load(); w, h = im.size; best = h
    for x in (0, 1, w - 2, w - 1):
        run = 0
        for y in range(h):
            run = run + 1 if a[x, y] > 150 else 0
            if run >= 20: best = min(best, y - 19); break
    return best
sheet = Image.open(os.path.join(src, '2.jpg')); W, H = sheet.size
for i, n in enumerate(['wagon', 'bike', 'kart', 'bumper']):
    c = sheet.crop((i % 2 * W // 2, i // 2 * H // 2, (i % 2 + 1) * W // 2, (i // 2 + 1) * H // 2))
    im = defringe(biggest(holes(clear(c, shadow=True), n == 'bike')), 3); im.thumbnail((520, 520)); im.save(f'items/vehicle-{n}.webp', quality=88); print(n, im.size)
# front views: (sheet, column, row)
for n, f, cx, cy in [('wagon', '3.jpg', 1, 2), ('kart', '4.jpg', 1, 2), ('bumper', '5.jpg', 1, 2), ('bike', '6.jpg', 1, 1)]:
    s = Image.open(os.path.join(src, f)); W, H = s.size
    c = s.crop((cx * W // 3, cy * H // 3, (cx + 1) * W // 3, (cy + 1) * H // 3))
    im = defringe(biggest(clear(c)), 5); im.thumbnail((640, 640)); im.save(f'go-kart/art/front-{n}.webp', quality=88)
    print('front', n, im.size, 'cut from', round(cutline(im) / im.height, 3))   # the game keeps everything below this line under the screen's bottom edge
