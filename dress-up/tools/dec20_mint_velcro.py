"""Dec 20, 2026 (Mac's picture): Mint Green Velcro Sneakers. python3 dress-up/tools/dec20_mint_velcro.py <preview.png> [--write]"""
import sys, re
from PIL import Image, ImageChops, ImageFilter
import du, cut, lock
PID, NAME = 'shoe_velcro_mint', 'Mint Green Velcro Sneakers'
rgb = Image.open(du.GAME.replace('dress-up.html', 'gemini/mint-velcro-sneakers.jpg')).convert('RGB'); W, H = rgb.size
bg = cut.background(rgb, 242)
skin = cut.bin_from(lambda p: p[0] > 165 and p[0] - p[2] > 62 and p[0] - p[1] > 38, rgb)
m = ImageChops.invert(ImageChops.lighter(bg, cut.dilate(skin, 2)))
m = cut.components(m, 20000); m = cut.erode(cut.dilate(m, 2), 3)
piece = cut.finish(rgb, m, 4)
t = old = du.load(); A = du.get_block(t, 'ART'); ref = A['shoe_velcro']; rim = du.to_img(ref['src'])
def sides(im):
    a = im.getchannel('A').point(lambda v: 255 if v > 60 else 0); w = im.width // 2
    b = a.crop((0, 0, w, im.height)).getbbox(); c = a.crop((w, 0, im.width, im.height)).getbbox()
    return b, (c[0] + w, c[1], c[2] + w, c[3])
K = 2                                                      # twice the older shoes' size, so it stays crisp
rs, ps = sides(rim), sides(piece); out = Image.new('RGBA', (rim.width * K, rim.height * K * 2))
base = max(r[3] for r in rs) * K + rim.height * K
for r, p in zip(rs, ps):
    c = piece.crop(p); s = (r[2] - r[0]) * K / c.width
    c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS); out.alpha_composite(c, (r[0] * K, base - c.height))
bb = out.getchannel('A').getbbox(); u, v = ref['w'] / (rim.width * K), ref['h'] / (rim.height * K)
art = {'l': round(ref['l'] + bb[0] * u, 3), 't': round(ref['t'] + (bb[1] - rim.height * K) * v, 3), 'w': round((bb[2] - bb[0]) * u, 3), 'h': round((bb[3] - bb[1]) * v, 3), 'src': du.to_src(out.crop(bb))}
print({k: x for k, x in art.items() if k != 'src'}, len(art['src']) // 1024, 'KB', bb)
if '--write' not in sys.argv: import json; json.dump(art, open(sys.argv[1], 'w')); sys.exit()
ROOT = du.GAME.replace('dress-up/dress-up.html', '')
def one(s, a, b): assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)
def dress(t):                                              # text edits only, so nothing else in the file moves
    i = t.index('const ART = {') + len('const ART = '); e = du.block_span(t, 'ART')[1]
    t = t[:e - 1] + ', ' + du.json.dumps(PID) + ': ' + du.json.dumps(art) + t[e - 1:]
    x = "{ id: 'shoe_velcro', cat: 'shoes', name: 'Blue and Red Velcro Sneakers' },\n"; t = one(t, x, x + f"  {{ id: '{PID}', cat: 'shoes', name: '{NAME}' }},\n")
    return one(t, '"shoe_velcro": ["sneakers"], ', f'"shoe_velcro": ["sneakers"], "{PID}": ["sneakers"], ')
def town(s): x = '["shoe_wavestripe", "Navy High Top Skate Shoes", "shoes", "sneakers", 8]'; return one(s, x, f'["{PID}", "{NAME}", "shoes", "sneakers", 8], ' + x)
if __name__ == '__main__' and '--write' in sys.argv:
    a, b = (sys.argv[2:4] if len(sys.argv) > 4 else (du.GAME, ROOT + 'index.html'))   # two file names before --write: edit those instead
    for f, fn in ((a, dress), (b, town)):
        o = open(f, encoding='utf-8').read(); n = fn(o)
        if fn is dress: print(lock.check(o, n, {PID}))
        open(f, 'w', encoding='utf-8').write(n)
