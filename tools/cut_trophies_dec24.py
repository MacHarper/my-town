"""Mac's pickleball and tennis trophies (Dec 24, 2026) -> items/trophy-pb1..3 and tn1..3.webp. python3 tools/cut_trophies_dec24.py, then tools/trophy_bases.py pb1 pb2 pb3 tn1 tn2 tn3
Cut with tennis/cut_art.py's soft white cut, so thin strings and nets stay whole; the tennis balls (white stripes) are kept solid."""
import sys; sys.path.insert(0, 'tennis')
from PIL import Image, ImageChops, ImageDraw
from cut_art import off_white
JOBS = [('pb1', 'pickleball', 60, 440, None), ('pb2', 'pickleball', 460, 860, None), ('pb3', 'pickleball', 880, 1300, None),
        ('tn1', 'tennis', 60, 440, (281, 549, 35)), ('tn2', 'tennis', 470, 870, (672, 351, 36)), ('tn3', 'tennis', 880, 1300, (1083, 195, 58))]
K = 1.5
for i, sheet, x0, x1, ball in JOBS:
    im = Image.open(f'play-center-art/trophies/{sheet}-sheet.jpg').convert('RGB').crop((x0, 20, x1, 740)); im = im.resize((round(im.width * K), round(im.height * K)), Image.LANCZOS)
    t = off_white(im, 14, 48)
    if ball:
        x, y, r = (ball[0] - x0) * K, (ball[1] - 20) * K, ball[2] * K; m = Image.new('L', im.size); ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=255)
        t.paste(im.convert('RGBA'), (0, 0), m)
    t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()); t.thumbnail((480, 480), Image.LANCZOS)
    p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save(f'items/trophy-{i}.webp', quality=92, method=6); print(i, p.size)
