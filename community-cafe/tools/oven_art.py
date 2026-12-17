"""Pictures for the oven batch (Mac, Nov 26): the open oven (a patch over the kitchen picture), the pans' side views (in the oven)
and low views (raw pan on the room counter), the oven mitt front and side, and the brownie side view without its light shadow line.
python3 community-cafe/tools/oven_art.py"""
import os, shutil, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__)); from cut_sheet import cut, background
A = 'community-cafe/art/'; IT = A + 'items/'
# the open oven: the open picture is the kitchen with only the oven changed, so a soft-edged patch of it goes over the kitchen
BOX = (1328, 556, 1772, 948)
im = Image.open(A + 'cafe-kitchen-oven-open.jpg').convert('RGB').crop(BOX)
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([14, 14, im.width - 15, im.height - 15], fill=255)
im.putalpha(m.filter(ImageFilter.GaussianBlur(6))); im.save(IT + 'oven-open.png'); print('oven-open at', BOX[:2])
# pans: side views (row 1) and low views (row 2)
pans = ['cupcake-tin', 'cookie-tray', 'muffin-tin', 'brownie-pan', 'roll-pan', 'cake-pan']
tmp = A + 'pans-b3'; os.makedirs(tmp, exist_ok=True)
cut(A + 'sheet-b3-pans.jpg', [p + '-side' for p in pans] + [p + '-low' for p in pans] + [p + '-angled' for p in pans], 3, tmp, colgap=10)
for p in pans: shutil.copy(f'{tmp}/{p}-side.png', IT)
for p in ['cookie-tray', 'brownie-pan', 'roll-pan', 'cake-pan']: shutil.copy(f'{tmp}/{p}-low.png', IT)   # the tins' low views are empty, so they keep their raw picture
# the oven mitt: front (waiting on the tray) and side (holding a pan, fingers toward it)
for src, out, flip in [('oven-mitt-front.png', 'oven-mitt.png', False), ('oven-mitt-side.png', 'oven-mitt-side.png', True)]:
    s = Image.open(A + src).convert('RGB'); a = ImageChops.invert(background(s, 240)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    s = s.convert('RGBA'); s.putalpha(a); s = s.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
    if flip: s = s.transpose(Image.FLIP_LEFT_RIGHT)
    s.save(IT + out); print(out, s.size)
# the brownie and the cake on the plate: drop the light cream shadow under them (it showed as a line or a rim). Same rule for cake.png (Mac, Nov 26)
b = Image.open('community-cafe/old versions/2026-11-26-oven/brownie.png').convert('RGBA'); px = b.load()
for y in range(b.height):
    for x in range(b.width):
        r, g, bb, al = px[x, y]
        if al and (r + g + bb) / 3 > 150 and r - bb < 70: px[x, y] = (r, g, bb, 0)
al = b.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)); b.putalpha(al); b = b.crop(al.getbbox())
b.save(A + 'side/brownie.png'); print('brownie', b.size)
