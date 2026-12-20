"""Crisp pictures for the places the game shows close up (Mac, Dec 18, 2026): straight from the biggest originals, edges sharp with no white or dark halo (crisp.py).
    python3 tools/crisp_zooms.py table | kitchen | compost | hall      (one each, so they can run at the same time)
table: the counter behind the Science Lab job. town_kitchen: the kitchen you walk into, straight into index.html. kitchen: the stove wall the chef cooks at (room-cook.jpg) and its open oven (oven-open.jpg), for restaurant/build.py.
compost: the compost room, for waste-center/build.py. hall: the School's main room, school-art/hallway-crisp.jpg, for tools/school_rooms.py."""
import sys
from PIL import Image, ImageChops, ImageFilter
sys.path.insert(0, 'tools')
from crisp import sharp
OVEN_BOX = (1450, 686, 550, 439)   # the same as DOOR in restaurant/game-parts.txt
def big(im, w, h):   # like crisp.sharp, without its speckle cleaner, which clips tiny corners (only the small compost picture needs that one)
    k = w / im.width; b = im.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .3)); n = max(3, int(k * 1.5) * 2 + 1)
    lo, hi = b.filter(ImageFilter.MinFilter(n)), b.filter(ImageFilter.MaxFilter(n))
    for _ in range(2): b = ImageChops.darker(hi, ImageChops.lighter(lo, b.filter(ImageFilter.UnsharpMask(k * 1.1, 130, 5))))
    return b.filter(ImageFilter.GaussianBlur(.17 * k))
def table():
    sci = Image.open('school-art/science.jpg').convert('RGB'); k = sci.width / 2000; H = 940   # the counter: cut at 520, 428, 800 wide in the 2000-wide picture
    t = Image.open('school/art/lab-table.jpg').convert('RGB').resize((3740, 2087), Image.LANCZOS); h = round(H * 1.1)
    t.paste(big(sci.crop(tuple(round(v * k) for v in (520, 428, 1320, 428 + H * 800 / 3400))), 3740, h), (0, 0)); t.save('school/art/lab-table-crisp.jpg', quality=96)
def kitchen():   # Mac's close view (Dec 20, 2026), and the open oven out of the same view with the door open
    for src, out, box in (('', 'room-cook', None), ('-open', 'oven-open', OVEN_BOX)):
        im = Image.open(f'restaurant-art/kitchen-cook-view{src}.jpg').convert('RGB'); im = big(im, 3740, round(im.height * 3740 / im.width)); k = 3740 / 2000
        if box: x, y, w, h = box; im = im.crop(tuple(round(v * k) for v in (x, y, x + w, y + h)))
        im.save(f'restaurant/art/{out}.jpg', quality=96)
def town_kitchen():
    import base64, io, re
    im = Image.open('restaurant-art/kitchen-source.jpg').convert('RGB'); k = im.height / 1125
    im = big(im.crop((0, round(5 * k), im.width, round(1121 * k))), 3740, 2087); im.resize((2000, 1116), Image.LANCZOS).save('images/restaurant-kitchen.jpg', quality=93)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90, optimize=True, progressive=True); s = open('index.html').read()
    s, n = re.subn(r"(const REST_KITCHEN = ')[^']*'", lambda m: m[1] + 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode() + "'", s); assert n == 1
    open('index.html', 'w').write(s)
def compost():
    im = Image.open('waste-center/art/compost.jpg').convert('RGB'); sharp(im, 4356 / im.width, True).save('waste-center/art/bg-compost-crisp.jpg', quality=96)
def hall():
    im = Image.open('school-art/hallway.jpg').convert('RGB'); big(im, 4400, 2475).save('school-art/hallway-crisp.jpg', quality=96)
globals()[sys.argv[1]](); print(sys.argv[1], 'done')
