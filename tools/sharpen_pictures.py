"""Sharper pictures without a slow game (Mac, Dec 5, 2026). Run LAST, after any room builder:
    python3 tools/sharpen_pictures.py
Room pictures (about 2000 x 1116) are saved 1.7x bigger with a light sharpen; the operating room, which the game shows
zoomed in, 2x. Career doll cards (about 173 x 453) are saved 2x bigger (Mac asked for sharper again, Dec 5, 2026). Pictures already done are skipped
(they are bigger than these sizes), so running it again changes nothing. Works on index.html and items/career-*.webp."""
import base64, glob, io, re
from PIL import Image, ImageFilter

def bigger(im, k):
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.1 * k, percent=60, threshold=2))

def encode(im, fmt):
    b = io.BytesIO()
    if fmt == 'jpeg': im.convert('RGB').save(b, 'JPEG', quality=86, optimize=True, progressive=True)
    else: im.save(b, 'WEBP', quality=88, method=6)
    return b.getvalue()

def kind(im):
    w, h = im.size
    if 1900 <= w <= 2100 and 1000 <= h <= 1200: return 'room'
    if w < 220 and 400 <= h <= 470: return 'doll'

s = open('index.html').read(); before = len(s)
OR_AT = s.index('const HOSP_OR_ROOMS'); OR_END = s.index('\n', OR_AT)
done = {'room': 0, 'doll': 0}; out = []; last = 0
for m in re.finditer(r'data:image/(jpeg|webp|png);base64,([A-Za-z0-9+/=]{2000,})', s):
    try: im = Image.open(io.BytesIO(base64.b64decode(m.group(2)))); im.load()
    except Exception: continue
    k = kind(im)
    if not k: continue
    if k == 'room':
        new = encode(bigger(im.convert('RGB'), 2.0 if OR_AT < m.start() < OR_END else 1.7), m.group(1) if m.group(1) != 'png' else 'jpeg')
        fmt = m.group(1) if m.group(1) != 'png' else 'jpeg'
    else:
        new = encode(bigger(im.convert('RGBA'), 2.0), 'webp'); fmt = 'webp'
    out.append(s[last:m.start()]); out.append(f'data:image/{fmt};base64,' + base64.b64encode(new).decode()); last = m.end(); done[k] += 1
out.append(s[last:]); s = ''.join(out)
open('index.html', 'w').write(s)
files = 0
for f in glob.glob('items/career-*.webp'):
    im = Image.open(f)
    if kind(im) == 'doll': open(f, 'wb').write(encode(bigger(im.convert('RGBA'), 2.0), 'webp')); files += 1
print('rooms', done['room'], 'dolls', done['doll'], 'card files', files, 'index.html', before // 1024, '->', len(s) // 1024, 'KB')
