"""Cut Mac's 3D stuffed animal sheet (Nov 29, 2026) into play-center-art/crane/plush-<name>.png: white and the floor shadows go clear.
python3 play-center-art/crane/v2/cut3d.py [preview.png]"""
import sys
from PIL import Image, ImageFilter, ImageChops
D = 'play-center-art/crane/'
im = Image.open(D + 'v2/plush-source-3d.jpg').convert('RGB')
CELLS = {'bear': (60, 100, 530, 800), 'bunny': (560, 80, 990, 800), 'yellow': (1010, 260, 1480, 720), 'pink': (1490, 260, 1960, 720),
         'mint': (60, 1240, 530, 1700), 'blue': (560, 1240, 1000, 1700), 'potato': (1030, 1220, 1500, 1720), 'puppy': (1500, 1220, 1960, 1720)}
def cut(box):
    c = im.crop(box); w, h = c.size; px = c.load(); a = Image.new('L', c.size, 0); ap = a.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            white = min(r, g, b) > 244
            shadow = min(r, g, b) > 196 and max(r, g, b) - min(r, g, b) < 30 and abs((r - b) - 19) < 12 and r < 240
            ap[x, y] = 0 if white or shadow else 255
    # smooth the edge
    # the floor shadow's light outer edge: in the bottom band, light grey-beige counts as shadow too
    bb = a.getbbox(); y0 = bb[3] - 60 if bb else h
    for y in range(max(0, y0), h):
        for x in range(w):
            r, g, b = px[x, y]
            if min(r, g, b) > 200 and max(r, g, b) - min(r, g, b) < 34: ap[x, y] = 0
    # fill holes inside the toy (light highlights), then a smooth even edge one step in (no white rim, no ragged bits)
    from PIL import ImageDraw
    a = a.filter(ImageFilter.MaxFilter(3)); bg = a.copy(); ImageDraw.floodfill(bg, (0, 0), 128); a = bg.point(lambda v: 0 if v == 128 else 255)
    a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(.8))
    out = c.convert('RGBA'); out.putalpha(a); return out.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
pics = {k: cut(b) for k, b in CELLS.items()}
if len(sys.argv) > 1:
    W = sum(p.width for p in pics.values()) + 20 * 9; H = max(p.height for p in pics.values()) + 40
    sheet = Image.new('RGBA', (W, H), (90, 130, 200, 255)); x = 20
    for p in pics.values(): sheet.alpha_composite(p, (x, H - 20 - p.height)); x += p.width + 20
    sheet.convert('RGB').resize((W // 3, H // 3)).save(sys.argv[1]); sys.exit()
for k, p in pics.items(): p.save(D + f'plush-{k}.png')
print('cut', len(pics))
