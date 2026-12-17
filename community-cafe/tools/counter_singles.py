"""The single baked goods cut out of the counter-angle pans (Dec 16, 2026), for the Plate step: python3 community-cafe/tools/counter_singles.py
singles.json: every spot in the baked pan is [center x, center y (parts of the pan picture), picture, size, group]; a group comes out together, 3 at a time."""
import json, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter
IT = 'community-cafe/art/items/'; OUT = 'community-cafe/art/singles/'
for f in os.listdir(OUT):
    if f.split('-')[0] in ('cupcake', 'muffin', 'cookie', 'brownie', 'roll', 'cake'): os.remove(OUT + f)
def load(n): return Image.open(IT + n + '-baked.png').convert('RGBA')
def save(im, m, key):
    m = ImageChops.darker(m.filter(ImageFilter.GaussianBlur(1)), im.getchannel('A')); c = im.copy(); c.putalpha(m); b = m.point(lambda v: 255 if v > 40 else 0).getbbox()
    c.crop(b).save(OUT + key + '.png'); return b
def drawn(im, *shapes):
    m = Image.new('L', (im.width * 4, im.height * 4)); d = ImageDraw.Draw(m)
    for kind, pts in shapes: getattr(d, kind)([tuple(v * 4 for v in p) for p in pts], fill=255)
    return m.resize(im.size, Image.LANCZOS)
info = {}
def rows(k, im, key, box, spots):   # spots: [center x, top or bottom, size, group]; all use one whole front piece
    info[k] = [[round(cx / im.width, 4), round((b - (box[3] - box[1]) * z / 2) / im.height, 4), key, z, g] for cx, b, z, g in spots]
im = load('cupcake-tin')
dome = drawn(im, ('ellipse', [(155, 70), (266, 126)]), ('polygon', [(157, 110), (265, 110), (261, 128), (256, 141), (236, 146), (210, 147), (185, 146), (166, 141), (160, 128)]))
b = save(im, dome, 'cupcake-0')
rows('cupcake', im, 'cupcake-0', b, [(x, y, z, g) for g, (xs, y, z) in enumerate((((101, 210, 320), 64, .82), ((91, 210, 331), 103, .9), ((82, 210, 339), 147, 1))) for x in xs])
im = load('muffin-tin')
m = drawn(im, ('ellipse', [(211, 81), (351, 154)]), ('polygon', [(213, 125), (350, 125), (345, 145), (338, 161), (312, 167), (281, 168), (250, 167), (224, 161), (217, 145)]))
b = save(im, m, 'muffin-0')
rows('muffin', im, 'muffin-0', b, [(x, y, z, g) for (xs, y, z) in (((117, 266), 72, .81), ((109, 273), 120, .91), ((101, 281), 168, 1)) for g, x in enumerate(xs)])
im = load('cookie-tray'); px = im.load()
sat = Image.new('L', im.size); sat.putdata([255 if p[3] > 200 and p[0] - p[2] > 78 else 0 for p in im.getdata()]); sat = sat.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
info['cookie'] = []
for g, (y0, y1, xs) in enumerate(((13, 47, (118, 210, 304)), (46, 79, (106, 210, 314)), (78, 119, (96, 210, 324)))):
    for i, x in enumerate(xs):
        cell = Image.new('L', im.size); ImageDraw.Draw(cell).rectangle([x - 54, y0, x + 54, y1], fill=255); b = save(im, ImageChops.darker(sat, cell), f'cookie-{g * 3 + i}')
        info['cookie'].append([round((b[0] + b[2]) / 2 / im.width, 4), round((b[1] + b[3]) / 2 / im.height, 4), f'cookie-{g * 3 + i}', 1, g])
im = load('brownie-pan'); Y = (19, 48, 81, 120); ED = ((62, 40), (145, 133), (226, 243), (318, 345)); at = lambda e, y: e[0] + (e[1] - e[0]) * (y - 19) / 101
info['brownie'] = []
for g in range(3):
    for i in range(3):
        a, c = Y[g], Y[g + 1]; b = save(im, drawn(im, ('polygon', [(at(ED[i], a), a), (at(ED[i + 1], a), a), (at(ED[i + 1], c), c), (at(ED[i], c), c)])), f'brownie-{g * 3 + i}')
        info['brownie'].append([round((b[0] + b[2]) / 2 / im.width, 4), round((b[1] + b[3]) / 2 / im.height, 4), f'brownie-{g * 3 + i}', 1, g])
im = load('roll-pan')
b = save(im, drawn(im, ('ellipse', [(129, 76), (248, 118)]), ('polygon', [(129, 98), (248, 98), (247, 112), (236, 119), (188, 122), (141, 119), (130, 112)])), 'roll-0'); print('roll', b)
rows('roll', im, 'roll-0', b, [(188, 43, .88, 0), (96, 66, .95, 0), (280, 66, .95, 0), (188, 84, .98, 0), (86, 109, 1, 1), (290, 109, 1, 1), (188, 122, 1.06, 1)])
im = load('cake-pan')
m = Image.new('L', im.size); m.putdata([255 if p[3] > 60 and sum(p[:3]) < 400 else 0 for p in im.getdata()]); m = m.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3))
b = save(im, m, 'cake-0'); info['cake'] = [[round((b[0] + b[2]) / 2 / im.width, 4), round((b[1] + b[3]) / 2 / im.height, 4), 'cake-0', 1, 0]]; print('cake', b)
json.dump(info, open(OUT + 'singles.json', 'w')); print({k: len(v) for k, v in info.items()})
