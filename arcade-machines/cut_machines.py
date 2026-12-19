"""Cut the yellow and blue machines out of Mac's picture (arcade-machines/art/machines-sheet.webp, Dec 18, 2026).
python3 arcade-machines/cut_machines.py  -> art/yellow.webp, art/blue.webp, art/floor.webp and items/act-arcade.webp"""
import os
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
im = Image.open('arcade-machines/art/machines-sheet.webp').convert('RGB')
BOX = {'blue': (10, 70, 394, 806), 'yellow': (370, 70, 734, 806)}
POLY = {
  'blue': [(29, 88), (38, 78), (60, 78), (70, 88), (356, 88), (359, 78), (376, 78), (382, 88), (382, 178), (389, 209), (388, 455), (377, 510), (377, 560), (382, 575), (381, 796), (378, 799),
           (359, 799), (356, 797), (52, 797), (49, 799), (31, 799), (28, 796), (28, 573), (15, 559), (15, 511), (42, 456), (44, 212), (29, 177)],
  'yellow': [(384, 88), (393, 78), (410, 78), (420, 88), (689, 88), (699, 78), (715, 78), (722, 88), (722, 178), (726, 210), (724, 450), (723, 500), (722, 575), (721, 795), (718, 799),
             (700, 799), (697, 797), (408, 797), (405, 799), (387, 799), (384, 796), (384, 575), (379, 560), (379, 512), (390, 455), (392, 212), (384, 180)]}
for k, (x0, y0, x1, y1) in BOX.items():
    m = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * 4, (y - y0) * 4) for x, y in POLY[k]], fill=255)
    c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 70, 2)).convert('RGBA')
    c.putalpha(m.resize(c.size, Image.LANCZOS)); c.save(f'arcade-machines/art/{k}.webp', quality=92, method=6)
    if k == 'yellow':
        t = c.crop(c.getbbox()); t.thumbnail((300, 300), Image.LANCZOS); t.save('items/act-arcade.webp', quality=90, method=6)
im.crop((0, 806, 1774, 887)).resize((1774, 81)).save('arcade-machines/art/floor.webp', quality=90)
print('cut')
