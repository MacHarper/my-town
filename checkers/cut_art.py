"""Cut Mac's Checkers pictures (Dec 20, 2026) into checkers/art/ and items/. python3 checkers/cut_art.py
Sources in play-center-art/checkers/: pieces-sheet.jpg (red, black, red king, black king), box-source.jpg, board-source.jpg (6 by 6)."""
import os
from PIL import Image, ImageChops, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S, O = 'play-center-art/checkers/', 'checkers/art/'
def masked(im, draw):   # cut along a shape, with a soft edge (drawn 4 times bigger)
    m = Image.new('L', (im.width * 4, im.height * 4)); draw(ImageDraw.Draw(m)); im = im.convert('RGBA'); im.putalpha(m.resize(im.size, Image.LANCZOS)); return im.crop(im.getbbox())
sheet = Image.open(S + 'pieces-sheet.jpg').convert('RGB'); r, g, bl = sheet.split()
dark = ImageChops.darker(ImageChops.darker(r, g), bl).point(lambda v: 255 if v < 200 else 0)
for i, name in enumerate(['red', 'black', 'red-king', 'black-king']):   # four pieces in a row, one in each quarter
    x0 = round(sheet.width * (.058 + .2207 * i)); part = dark.crop((x0, 0, x0 + round(sheet.width * .222), sheet.height))
    a, t, b, e = part.getbbox(); a += x0; b += x0; assert .95 < (b - a) / (e - t) < 1.05, (name, a, t, b, e)
    im = sheet.crop((a, t, b, e)); w, h = im.size
    im = masked(im, lambda d: d.ellipse((6, 6, w * 4 - 7, h * 4 - 7), fill=255)).resize((300, 300), Image.LANCZOS); im.save(O + name + '.webp', quality=92); print(name, w, h)
box = Image.open(S + 'box-source.jpg').convert('RGB'); k = box.width / 1932
pts = [(413.5, 442), (595.5, 353.5), (1518.5, 483), (1518.5, 1456), (1364, 1578), (413.5, 1423)]
box = masked(box, lambda d: d.polygon([(x * k * 4, y * k * 4) for x, y in pts], fill=255)); box.thumbnail((512, 512), Image.LANCZOS)
box.save(O + 'box.webp', quality=92); box.save('items/game-checkers.webp', quality=92); print('box', box.size)
bd = Image.open(S + 'board-source.jpg').convert('RGB'); k = bd.width / 1932
bd = bd.crop(tuple(round(v * k) for v in (145.5, 145.5, 1786.5, 1786.5))).resize((1400, 1400), Image.LANCZOS); bd.save(O + 'board.webp', quality=90); print('board', bd.size)
