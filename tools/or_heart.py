"""Mac's Gemini heart and heart patch (Dec 5, 2026) for the operating room's Fix the heart pop-up.
Cuts both off the white, places the heart in the pop-up and finds its hole. python3 tools/or_heart.py"""
import base64, io, json, re
from PIL import Image, ImageDraw, ImageFilter
src = Image.open('hospital-art/new/heart-patch.jpg').convert('RGB')
def b64(im):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=90); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def cut(box):
    c = src.crop(box); w, h = c.size
    m = Image.frombytes('L', c.size, bytes(0 if min(p) > 238 else 255 for p in c.getdata()))
    ImageDraw.floodfill(m, (0, 0), 128); m = m.point(lambda v: 0 if v == 128 else 255)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    t = c.convert('RGBA'); t.putalpha(m); bb = m.point(lambda v: 255 if v > 40 else 0).getbbox()
    return t.crop(bb), (box[0] + bb[0], box[1] + bb[1])
heart, ho = cut((80, 160, 1000, 960))
patch, _ = cut((1120, 200, 1880, 920))
HOLE = (702, 456)   # the hole's middle in Mac's picture
W = 420; s = W / heart.width; H = heart.height * s; x, y = 370 - W / 2, 262 - H / 2   # where the old drawn heart was in the pop-up
hole = [round(x + (HOLE[0] - ho[0]) * s), round(y + (HOLE[1] - ho[1]) * s)]
heart = heart.resize((W * 2, round(H * 2)), Image.LANCZOS); patch.thumbnail((300, 300), Image.LANCZOS)
D = {'heart': b64(heart), 'box': [round(x), round(y), W, round(H)], 'hole': hole, 'patch': b64(patch), 'pAspect': round(patch.height / patch.width, 3)}
print('heart box', D['box'], 'hole', hole, 'patch', patch.size)
block = f"// OR_HEART start (made by tools/or_heart.py)\nconst HOSP_HEART = {json.dumps(D)};\n// OR_HEART end\n"
t = open('index.html').read()
if '// OR_HEART start' in t: t = re.sub(r'// OR_HEART start.*?// OR_HEART end\n', lambda m: block, t, flags=re.S)
else: t = t.replace('// OR_TOOLS2 start', block + '// OR_TOOLS2 start', 1)
open('index.html', 'w').write(t)
