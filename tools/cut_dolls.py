"""Cut Mac's boxed dolls (Dec 14, 2026): play-center-art/dolls/<name>.jpg -> items/toy-doll-<name>.webp, sold at the Department Store's Toys sign.
python3 tools/cut_dolls.py cuts all; add names to cut only those. Don't run defringe_items.py after."""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFilter
names = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob('play-center-art/dolls/*.jpg'))
for n in names:
    im = Image.open(f'play-center-art/dolls/{n}.jpg').convert('RGB')
    g = Image.eval(im, lambda v: 255 - v); r, gg, b = g.split()   # how far from the white page
    from PIL import ImageChops
    m = ImageChops.lighter(ImageChops.lighter(r, gg), b).point(lambda v: 255 if v > 24 else 0)
    ImageDraw.floodfill(m, (0, 0), 128)   # the page outside the box; white clothes inside stay
    a = m.point(lambda v: 0 if v == 128 else 255)
    a = a.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(a); im = im.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox()); im.thumbnail((440, 440), Image.LANCZOS)
    im.save(f'items/toy-doll-{n}.webp', quality=90); print(n, im.size)
