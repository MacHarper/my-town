"""Cut Mac's chef sheets (restaurant-art/chef/*-sheet.jpg, Dec 17, 2026) into restaurant-art/chef/items/<name>.png, off their white page.
python3 tools/cut_chef.py [preview.png]   (run from the My Game folder)"""
import sys
sys.path.insert(0, 'waste-center')
from cut_new import cut
from PIL import Image
SHEETS = {'pizza': 'dough sauced cheesed baked sliced slice-plate bowl-sauce bowl-cheese bowl-pepperoni',
          'burger': 'patty-raw patty-cooked lettuce bun-bottom bun-top fries tray tray-raw tray-baked'}
PALE = {'dough', 'bowl-sauce', 'bowl-cheese', 'bowl-pepperoni', 'slice-plate', 'bun-bottom', 'lettuce'}
show = []
for s, names in SHEETS.items():
    sh = Image.open(f'restaurant-art/chef/{s}-sheet.jpg').convert('RGB'); W, H = sh.size
    for i, k in enumerate(names.split()):
        c = sh.crop((i % 3 * W // 3 + 8, i // 3 * H // 3 + 8, (i % 3 + 1) * W // 3 - 8, (i // 3 + 1) * H // 3 - 8))
        im = cut(c, pale=k in PALE, white=251 if k in PALE else 247); (k in ('tray-raw', 'tray-baked') or im.save(f'restaurant-art/chef/items/{k}.png'));   # the trays of fries come from fries-trays-sheet.webp now (Mac, Dec 22, 2026)
        show.append(im); print(k, im.size, end='  ')
if len(sys.argv) > 1:
    p = Image.new('RGB', (1800, 420), (60, 60, 66))
    for i, im in enumerate(show): t = im.copy(); t.thumbnail((190, 190)); p.paste(t, (5 + i % 9 * 200, 10 + i // 9 * 210), t)
    p.save(sys.argv[1])
