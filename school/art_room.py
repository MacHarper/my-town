"""The Art Room's pictures (Mac, Dec 20, 2026): cuts school-art/art-room/ into school/art/art-room/, items/art-frame.webp and items/act-art.webp.
python3 school/art_room.py   then python3 school/build.py   (run from the My Game folder)
Each painting becomes one soft mask per area (they add up to the whole picture, so painted areas meet with no gap) and a faint line picture."""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A, O = 'school-art/art-room/', 'school/art/art-room/'; os.makedirs(O, exist_ok=True)
if 'supplies' not in sys.argv:   # the easel up close: the same 2000 x 1116 cut as every room
    im = Image.open(A + 'easel-close.jpg').convert('RGB'); k = im.width / 2000
    im.crop((0, round(4 * k), im.width, round(1120 * k))).resize((3400, 1897), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2)).save(O + 'easel.jpg', quality=93)
def cut(c, holes=()):   # off its white background; the edge takes the color just inside, so no white rim is left
    t = c.copy()
    for p in [(0, 0), (c.width - 1, 0), (0, c.height - 1), (c.width - 1, c.height - 1), *holes]: ImageDraw.floodfill(t, p, (255, 0, 255), thresh=60)
    r, g, b = t.split(); bg = ImageChops.darker(ImageChops.darker(r.point(lambda v: 255 * (v == 255)), g.point(lambda v: 255 * (v == 0))), b.point(lambda v: 255 * (v == 255)))
    m = ImageChops.invert(bg); core = m.filter(ImageFilter.MinFilter(7)); solid = Image.composite(c, Image.new('RGB', c.size), core)
    blur, kb = solid.filter(ImageFilter.GaussianBlur(3)), core.filter(ImageFilter.GaussianBlur(3)); out = c.copy(); bp, kp, cp, op, mp = blur.load(), kb.load(), core.load(), out.load(), m.load()
    for y in range(c.height):
        for x in range(c.width):
            if mp[x, y] and not cp[x, y] and kp[x, y] > 8: op[x, y] = tuple(min(255, round(v * 255 / kp[x, y])) for v in bp[x, y])
            elif not mp[x, y] and kp[x, y] > 4: op[x, y] = tuple(min(255, round(v * 255 / kp[x, y])) for v in bp[x, y])
    a = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)); out = out.convert('RGBA'); out.putalpha(a); return out
trim = lambda i: i.crop(i.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
# supplies-2 (Mac, Dec 21, 2026): the pots, cup and towel seen from lower, like the table; the palette and brush stay from the first sheet
SHEETS = {f: Image.open(A + f + '.jpg').convert('RGB') for f in ('supplies', 'supplies-2')}
BOX = {'pot-red': (130, 125, 510, 495), 'pot-yellow': (583, 125, 963, 495), 'pot-blue': (1036, 125, 1416, 495), 'pot-white': (1489, 125, 1869, 495),
       'palette': (110, 620, 532, 1005), 'artbrush': (715, 555, 833, 1055), 'cup': (1070, 620, 1383, 1005), 'cloth': (1467, 655, 1890, 985)}   # for a sheet 2000 wide
for n, b in BOX.items():
    S = SHEETS['supplies' if n in ('palette', 'artbrush') else 'supplies-2']; k = S.width / 2000; b = [round(v * k) for v in b]; c = S.crop(b); hole = [(round(357 * k) - b[0], round(715 * k) - b[1])] if n == 'palette' else []
    i = trim(cut(c, hole)); i.save(O + n + '.png'); print(n, i.size)
if 'supplies' in sys.argv: sys.exit()   # python3 school/art_room.py supplies: only these
# the bristles by themselves: the game colors them with the paint
br = Image.open(O + 'artbrush.png'); h = br.height; m = Image.new('L', br.size, 0); ImageDraw.Draw(m).rectangle((0, 0, br.width, round(h * .291)), fill=255)
b = br.copy(); b.putalpha(ImageChops.darker(br.getchannel('A'), m)); b.save(O + 'bristles.png')
# the frame, its middle cut out
F = Image.open(A + 'frame.jpg').convert('RGB'); f = cut(F, [(F.width // 2, F.height // 2)]); bb = f.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); f = f.crop(bb)
a = f.getchannel('A'); row = [x for x in range(f.width) if a.getpixel((x, f.height // 2)) < 128]; col = [y for y in range(f.height) if a.getpixel((f.width // 2, y)) < 128]
row = [x for x in row if 100 < x < f.width - 100]; col = [y for y in col if 100 < y < f.height - 100]
f.resize((1100, round(f.height * 1100 / f.width)), Image.LANCZOS).save(O + 'frame.png'); g = f.resize((640, round(f.height * 640 / f.width)), Image.LANCZOS); g.save('items/art-frame.webp', quality=92, method=4)
print('frame', f.size, 'opening', [round(v, 4) for v in (row[0] / f.width, col[0] / f.height, row[-1] / f.width, col[-1] / f.height)])
# the paintings
PAL = [(229, 72, 63), (255, 201, 60), (47, 127, 208), (245, 138, 51), (91, 174, 90), (138, 91, 181), (245, 154, 176), (169, 216, 240), (255, 255, 255)]
P = Image.new('P', (1, 1)); P.putpalette([v for c in PAL for v in c] + list(PAL[-1]) * (256 - len(PAL)))
for n in ('balloon', 'flowers', 'boat'):
    im = Image.open(A + f'painting-{n}.jpg').convert('RGB'); L = Image.frombytes('L', im.size, im.quantize(palette=P, dither=0).tobytes()).point(lambda v: min(v, 8)).filter(ImageFilter.ModeFilter(11))
    if n == 'flowers':   # the two yellow middles are two areas
        half = Image.new('L', L.size, 0); ImageDraw.Draw(half).rectangle((L.width // 2, 0, L.width, L.height), fill=255); L.paste(20, (0, 0), ImageChops.darker(half, L.point(lambda v: 255 * (v == 1))))
    ids = [v for c, v in sorted(L.getcolors(), reverse=True) if c > 4000]; stray = [v for c, v in L.getcolors() if c <= 4000]
    if stray: print('  stray', stray)
    for i, v in enumerate(ids):
        m = L.point(lambda q: 255 * (q == v)).resize((1000, 750), Image.BOX); o = Image.new('RGBA', m.size, (255, 255, 255, 0)); o.putalpha(m); o.save(O + f'{n}-{i}.png')
    e = ImageChops.difference(L.point([i * 12 if i < 21 else 0 for i in range(256)]).filter(ImageFilter.MaxFilter(7)), L.point([i * 12 if i < 21 else 0 for i in range(256)]).filter(ImageFilter.MinFilter(7))).point(lambda v: 255 if v else 0).resize((1000, 750), Image.LANCZOS)
    o = Image.new('RGBA', e.size, (160, 147, 182, 0)); o.putalpha(e); o.save(O + f'{n}-lines.png'); im.resize((720, 540), Image.LANCZOS).save(O + f'{n}.jpg', quality=90); print(n, len(ids), 'areas')
# the health meter's picture of the activity: the palette, in the same 240 square as the others
p = Image.open(O + 'palette.png'); p.thumbnail((216, 216), Image.LANCZOS); o = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); o.paste(p, ((240 - p.width) // 2, (240 - p.height) // 2)); o.save('items/act-art.webp', quality=92, method=6)
