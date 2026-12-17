"""Cut Mac's cars seen from above (images/cars/cars-sheet.jpg, Dec 17, 2026), turn them to point right and write them into index.html as CAR_PICS.
python3 tools/cut_cars.py [preview.png]   (run from the My Game folder)"""
import base64, io, json, re, sys
sys.path.insert(0, 'waste-center')
from cut_new import cut
from PIL import Image, ImageChops, ImageFilter
# where each one is on the sheet, which way its front points, and how long it is on the map
CARS = {'bus': ((365, 70, 645, 615), 'down', 70), 'fire': ((865, 90, 1135, 605), 'down', 67), 'garbage': ((1360, 95, 1625, 603), 'down', 67), 'ambulance': ((380, 655, 632, 1050), 'down', 54), 'police': ((885, 660, 1117, 1045), 'up', 51),
        'red': ((1380, 677, 1610, 1025), 'up', 47), 'blue': ((395, 1085, 617, 1438), 'up', 47), 'orange': ((882, 1086, 1117, 1438), 'up', 47), 'green': ((1378, 1090, 1609, 1434), 'up', 47)}
def whole(c, pale):   # cut off the white; white roofs that touch the white background come back, using the other side of the car (both sides are the same shape)
    im = cut(c, trim=False, pale=pale, white=0); a = im.getchannel('A'); l, t, r, b = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    s = Image.new('L', a.size, 0); s.paste(a.crop((l, t, r, b)).transpose(Image.FLIP_LEFT_RIGHT), (l, t)); s = ImageChops.lighter(a, s); f = s.copy(); p = f.load()
    for y in range(t + round((b - t) * .035), b):
        xs = [x for x in range(l, r) if p[x, y] > 200]
        for x in range(xs[0], xs[-1]) if xs else (): p[x, y] = 255
    gap = ImageChops.subtract(f, a); big = gap.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(11)); gap = ImageChops.darker(gap, big)
    rgb = Image.composite(im.convert('RGB'), c, a.point(lambda v: 255 if v > 200 else 0)) if gap.getbbox() else im.convert('RGB')
    rgb = Image.composite(rgb, im.convert('RGB'), big); rgb.putalpha(ImageChops.lighter(a, gap)); return rgb.crop((l, t, r, b))
sheet = Image.open('images/cars/cars-sheet.jpg').convert('RGB'); out, show = {}, []
for k, (b, way, L) in CARS.items():
    im = whole(sheet.crop(b), k == 'ambulance').transpose(Image.ROTATE_270 if way == 'up' else Image.ROTATE_90)
    W = round(L * im.height / im.width, 1); im = im.resize((L * 5, round(W * 5)), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, 'WEBP', quality=90, method=6); out[k] = {'w': L, 'h': W, 'img': 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()}; show.append(im); print(k, L, W)
block = '// CAR_PICS start (made by tools/cut_cars.py)\nconst CAR_PICS = ' + json.dumps(out) + ';\n// CAR_PICS end\n'
t = open('index.html').read()
if '// CAR_PICS start' in t: t = re.sub(r'// CAR_PICS start.*?// CAR_PICS end\n', lambda m: block, t, flags=re.S)
else: assert t.count('// A car seen from above, pointing right\n') == 1; t = t.replace('// A car seen from above, pointing right\n', block + '// A car seen from above, pointing right\n', 1)
open('index.html', 'w').write(t)
if len(sys.argv) > 1:
    p = Image.new('RGB', (1120, 620), (158, 158, 160))
    for i, im in enumerate(show): p.paste(im, (10 + i % 3 * 370, 10 + i // 3 * 200), im)
    p.save(sys.argv[1])
