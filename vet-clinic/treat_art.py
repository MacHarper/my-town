"""Mac's dog biscuits (Dec 21, 2026) -> vet-clinic/art/food/biscuit*.webp: the pile without its front biscuit, the front biscuit by itself, and the pile's glow.
python3 vet-clinic/treat_art.py   (run from the My Game folder). Prints the places the game uses (BISC in game-parts.txt)."""
import sys; sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from crisp import cut_page
O = 'vet-clinic/art/food/'
pile = cut_page(Image.open('vet-clinic/art/food-sheet-2-closed.jpg').convert('RGB').crop((1470, 1080, 1910, 1365)), 1, 240); W, H = pile.size
hard = pile.getchannel('A').point(lambda v: 255 if v > 128 else 0); rgb = pile.convert('RGB'); f = Image.new('L', pile.size); f.putdata([255 if h and p[0] - p[1] < 77 else 0 for p, h in zip(rgb.getdata(), hard.getdata())])   # the yellow biscuits (the ones behind are orange)
f = f.filter(ImageFilter.MedianFilter(5)); ImageDraw.floodfill(f, (round(W * .55), round(H * .8)), 77)
one = f.point(lambda v: 255 if v == 77 else 0); print('pile', W, H, 'front biscuit alone:', one.getbbox())
near = one.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)).point(lambda v: max(0, min(255, (v - 100) * 4))); a = pile.getchannel('A')
front, rest = pile.copy(), pile.copy(); front.putalpha(ImageChops.multiply(a, near)); rest.putalpha(ImageChops.multiply(a, ImageChops.invert(near)))
b = front.getbbox(); front = front.crop(b); print('front box', b)
front.putdata([(236, 176, 92, p[3]) if p[3] and p[0] - p[1] > 78 else p for p in front.getdata()])   # no orange left along its top edge
knob = rest.crop((312, 100, 376, 163)); under = Image.new('RGBA', rest.size); under.paste(knob, (184, 103)); rest = Image.alpha_composite(under, rest)   # the back biscuit's end, which the front one hid: the other orange biscuit's end
rest.save(O + 'biscuits.webp', quality=90, method=6); front.save(O + 'biscuit.webp', quality=90, method=6)
P = 40; big = Image.new('L', (W + 2 * P, H + 2 * P)); big.paste(hard, (P, P))   # the glow: a line that follows the pile's own edge
def grow(m, r):   # the shape r bigger all around
    o = m.copy(); d = ImageDraw.Draw(o); p = m.load()
    for y in range(1, m.height - 1):
        for x in range(1, m.width - 1):
            if p[x, y] and not (p[x - 1, y] and p[x + 1, y] and p[x, y - 1] and p[x, y + 1]): d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return o
solid = ImageChops.invert(grow(ImageChops.invert(grow(big, 24)), 24)); solid.paste(255, mask=big)   # small gaps between the biscuits closed
ring = ImageChops.subtract(grow(solid, 26), grow(solid, 9)).filter(ImageFilter.GaussianBlur(1.2)); g = Image.new('RGBA', big.size, (255, 233, 112, 0)); g.putalpha(ring); g.save(O + 'biscuits-glow.webp', quality=85, method=6)
if len(sys.argv) > 1:
    s = Image.new('RGB', (1200, 380), '#7fbf95'); s.paste(rest, (P, P), rest); s.paste(front, (460, 60), front); s.paste(g, (720, 0), g); s.save(sys.argv[1])
