"""Two pictures made from Mac's own art (Mac, Dec 16, 2026): the compost sign off the wall for Health (items/act-compost.webp),
and the 4 in a Row board with a few pieces in it, the plastic thing the recycling machine makes (items/made-four-in-a-row.webp).
python3 waste-center/cut_sign_board.py   (run from the My Game folder)"""
from PIL import Image, ImageDraw
im = Image.open('waste-center/art/bg-compost.jpg').convert('RGBA'); cx, cy, r = 1800, 908, 197   # the sign's circle
c = im.crop((cx - r, cy - r, cx + r, cy + r)); m = Image.new('L', (r * 8, r * 8), 0); ImageDraw.Draw(m).ellipse((6, 6, r * 8 - 7, r * 8 - 7), fill=255)
c.putalpha(m.resize(c.size, Image.LANCZOS)); c.resize((240, 240), Image.LANCZOS).save('items/act-compost.webp', quality=92, method=6)
A = 'four-in-a-row/art/'; b = Image.open(A + 'board.webp').convert('RGBA'); px = b.load()
for y in range(b.height):
    for x in range(b.width):
        p = px[x, y]
        if p[3] and min(p[:3]) > 150: px[x, y] = p[:3] + (0,)   # leftover white around the feet
out = Image.new('RGBA', b.size)
for col, row, k in [(0, 5, 'yellow'), (1, 5, 'red'), (2, 5, 'red'), (3, 5, 'yellow'), (4, 5, 'red'), (1, 4, 'yellow'), (2, 4, 'red'), (3, 4, 'yellow'), (2, 3, 'yellow'), (3, 3, 'red')]:
    d = Image.open(A + k + '.webp').convert('RGBA').resize((170, 170), Image.LANCZOS); out.alpha_composite(d, (round(252 + col * 217.6 - 85), round(123 + row * 186.2 - 85)))
out.alpha_composite(b); out = out.crop(out.getbbox()); out.thumbnail((480, 480), Image.LANCZOS); out.save('items/made-four-in-a-row.webp', quality=92, method=6)
