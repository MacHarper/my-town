"""Every room and game background 10% bigger and a touch sharper (Mac, Dec 18, 2026).
    python3 tools/rooms_bigger.py            all games (or name the html files)
Run it last, after sharpen_pictures.py and any room or game builder. Pictures already done are skipped, so running it again
changes nothing. Where a picture sits on the screen never changes: the games place them in percents."""
import base64, io, re, sys
from PIL import Image, ImageFilter
# file: the widths before -> 10% bigger. Anything not listed (trucks, x-ray films, the town map) is left alone.
TOWN = {3400: 3740, 4000: 4400, 2720: 2992}
FILES = {
  'index.html': TOWN, 'vet-clinic/vet-clinic.html': {2720: 2992}, 'school/school.html': {3400: 3740},
  'dress-up/dress-up.html': {2000: 2200, 1350: 1485},
  'air-hockey/air-hockey.html': {1878: 2066}, 'basketball/basketball.html': {2000: 2200}, 'soccer/soccer.html': {2000: 2200},
  'tennis/tennis.html': {2000: 2200}, 'table-tennis/table-tennis.html': {2000: 2200, 1830: 2013}, 'community-cafe/community-cafe.html': {2000: 2200},
  'restaurant/restaurant.html': {2000: 2200, 3600: 3960}, 'waste-center/waste-center.html': {3080: 3388, 2860: 3146, 3960: 4356, 2200: 2420},
}
for f in sys.argv[1:] or FILES:
    s = open(f).read(); names = []
    def swap(m):
        im = Image.open(io.BytesIO(base64.b64decode(m.group(2)))); w = FILES[f].get(im.width)
        if not w or im.height < 900: return m.group(0)
        im = im.convert('RGBA' if im.mode == 'RGBA' else 'RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=2))
        b = io.BytesIO()
        if m.group(1) == 'jpeg': im.save(b, 'JPEG', quality=87, optimize=True, progressive=True)
        else: im.save(b, 'WEBP', quality=88, method=6)
        names.append(w); return f'data:image/{m.group(1)};base64,' + base64.b64encode(b.getvalue()).decode()
    t = re.sub(r'data:image/(jpeg|webp);base64,([A-Za-z0-9+/=]{20000,})', swap, s)
    if t != s and open(f).read() == s: open(f, 'w').write(t)   # (never over a change another chat just made)
    elif t != s: print('CHANGED MEANWHILE, run again:', f)
    print(f, len(names), 'pictures', len(s) // 1024, '->', len(t) // 1024, 'KB')
