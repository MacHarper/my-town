"""Mac's brighter hospital lobby (Dec 18, 2026): the closed-door picture is hers; the open-door one is the same picture with the open doors from the older open picture.
python3 tools/lobby_dec18.py <brighter lobby picture> <older open-door picture>"""
import base64, io, re, sys
from PIL import Image, ImageDraw, ImageFilter
L = Image.LANCZOS; W, H = 3740, 2087
new = Image.open(sys.argv[1]).convert('RGB').resize((W, H), L); old = Image.open(sys.argv[2]).convert('RGB').resize((W, H), L); k = W / 2000
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([round(v * k) for v in (1462, 285, 1962, 932)], fill=255)
opened = Image.composite(old, new, m.filter(ImageFilter.GaussianBlur(5)))
s = open('index.html').read()
for name, im, f in (('HOSP_LOBBY', new, 'hospital-lobby'), ('HOSP_LOBBY_OPEN', opened, 'hospital-lobby-open')):
    im.resize((2000, 1116), L).save(f'images/{f}.jpg', quality=93)
    b = io.BytesIO(); im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)).save(b, 'JPEG', quality=88, optimize=True, progressive=True)
    s, n = re.subn(r"(\b%s = ')[^']*'" % name, lambda q: q.group(1) + 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode() + "'", s); assert n == 1, name
open('index.html', 'w').write(s); print('lobby swapped')
