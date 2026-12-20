"""Cut Mac's Block Tower pictures (Dec 20, 2026) into block-tower/art/ and items/. python3 block-tower/cut_art.py
Sources in play-center-art/block-tower/. block-a is the tower's top front block, whole; block-b is its bottom front block with block-a's top, mirrored."""
import os
from PIL import Image, ImageDraw, ImageOps
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S, O = 'play-center-art/block-tower/', 'block-tower/art/'
def mask(size, *polys):
    m = Image.new('L', (size[0] * 4, size[1] * 4)); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([(x * 4, y * 4) for x, y in p], fill=255)
    return m.resize(size, Image.LANCZOS)
tw = Image.open(S + 'tower-source.jpg').convert('RGB'); k = tw.width / 1500; print('tower', tw.size)
P = lambda pts, ox, oy: [((x - ox) * k, (y - oy) * k) for x, y in pts]
W, H = round(687 * k), round(499 * k)
def crop(ox, oy): return tw.crop((round(ox * k), round(oy * k), round(ox * k) + W, round(oy * k) + H))
A = [(225, 455), (387, 377), (912, 632), (912, 795), (750, 876), (225, 617)]
a = crop(225, 377).convert('RGBA'); a.putalpha(mask(a.size, P(A, 225, 377)))
b = crop(588, 1301).convert('RGBA'); b.putalpha(mask(b.size, P([(588, 1553), (750, 1637), (1275, 1363 + 16), (1275, 1526), (750, 1800), (588, 1716)], 588, 1301)))
under = crop(588, 1301 - 20).convert('RGBA'); under.alpha_composite(b); b = under   # its bottom edge slopes a little less in the picture: no white paper under it
top = crop(225, 377).convert('RGBA'); top.putalpha(mask(top.size, P([(225, 455), (387, 377), (912, 632), (750, 713.5)], 225, 377))); b.alpha_composite(ImageOps.mirror(top))
b.putalpha(ImageOps.mirror(a).getchannel('A'))
for n, i in (('block-a', a), ('block-b', b)): i.resize((560, round(560 * 499 / 687)), Image.LANCZOS).save(O + n + '.webp', quality=93)
box = Image.open(S + 'box-source.jpg').convert('RGB'); k = box.width / 1932
pts = [(368, 436), (1344, 325), (1564, 413), (1556, 1449), (570, 1606), (372, 1482)]
m = mask(box.size, [(x * k, y * k) for x, y in pts]); box = box.convert('RGBA'); box.putalpha(m); box = box.crop(box.getbbox()); box.thumbnail((512, 512), Image.LANCZOS)
box.save(O + 'box.webp', quality=92); box.save('items/game-block-tower.webp', quality=92); print('box', box.size)
