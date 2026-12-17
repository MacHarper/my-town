"""Cut each object off a white Gemini item sheet into its own PNG (pure Pillow).
python3 community-cafe/tools/cut_sheet.py   (cuts sheets A and B into community-cafe/art/items/)"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def background(im, white=244):
    """background = near-white pixels joined to the sheet's edge, plus closed near-white gaps (whisk loops) that are pure white"""
    W, H = im.size
    m = Image.frombytes('L', im.size, bytes(255 if min(p) >= white else 0 for p in im.getdata()))
    f = Image.new('L', (W + 2, H + 2), 255); f.paste(m, (1, 1))
    ImageDraw.floodfill(f, (0, 0), 128)
    return f.crop((1, 1, W + 1, H + 1)).point(lambda v: 255 if v == 128 else 0)

def runs(proj, gap):
    """split a projection into [start, end) runs of content separated by at least gap empty pixels"""
    out, s, empty = [], None, 0
    for i, v in enumerate(proj + [0] * (gap + 1)):
        if v: 
            if s is None: s = i
            empty = 0
        elif s is not None:
            empty += 1
            if empty > gap: out.append((s, i - empty + 1)); s = None; empty = 0
    return out

HOLES = {'milk-jug', 'cup-1', 'tape-roll'}

def cut(path, names, rows, outdir, gap=24, colgap=24):
    im = Image.open(path).convert('RGB'); W, H = im.size
    fg = ImageChops.invert(background(im))
    fg = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # drop specks
    px = fg.load()
    rowproj = [sum(1 for x in range(0, W, 2) if px[x, y]) for y in range(H)]
    bands = [r for r in runs([1 if v > 2 else 0 for v in rowproj], gap) if r[1] - r[0] > 40]
    assert len(bands) == rows, ('rows', bands)
    k = 0
    for y0, y1 in bands:
        colproj = [1 if sum(1 for y in range(y0, y1, 2) if px[x, y]) > 2 else 0 for x in range(W)]
        cols = [c for c in runs(colproj, colgap) if c[1] - c[0] > 40]
        for x0, x1 in cols:
            box = (max(0, x0 - 8), max(0, y0 - 8), min(W, x1 + 8), min(H, y1 + 8))
            a = fg.crop(box)
            if names[k] in HOLES:   # the white gap inside a handle is background too
                cb = im.crop(box); hole = Image.frombytes('L', cb.size, bytes(255 if min(p) >= 246 else 0 for p in cb.getdata()))
                a = ImageChops.subtract(a, hole.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)))
            a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))   # one pixel in, so no white edge; soft, clean edge
            piece = im.crop(box).convert('RGBA'); piece.putalpha(a)
            piece = piece.crop(piece.getbbox())
            piece.save(os.path.join(outdir, names[k] + '.png'), optimize=True); k += 1
    assert k == len(names), ('pieces', k, len(names))
    return k

if __name__ == '__main__':
    out = 'community-cafe/art/items'; os.makedirs(out, exist_ok=True)
    A = ['flour-jar', 'sugar-jar', 'butter', 'egg-carton', 'egg', 'milk-jug', 'cocoa-jar', 'blueberries',
         'cinnamon-jar', 'cup-1', 'cup-half', 'tablespoon', 'teaspoon', 'mixing-bowl', 'whisk', 'oven-mitt']
    pans = ['cupcake-tin', 'cookie-tray', 'muffin-tin', 'brownie-pan', 'roll-pan', 'cake-pan']
    B = [p + '-empty' for p in pans] + [p + '-raw' for p in pans] + [p + '-baked' for p in pans]
    print('A', cut('community-cafe/art/sheet-a-tools.jpg', A, 4, out))
    print('B', cut('community-cafe/art/sheet-b-pans.jpg', B, 3, out, colgap=10))
