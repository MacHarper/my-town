"""The things added Dec 16 to 18, 2026, crisp and bigger (Mac, Dec 18, 2026). Run after cut_cat_toys.py, cut_chef.py, restaurant_food.py or waste-center/cut_new.py if one is run again.
python3 tools/crisp_items.py cats|chef|food|prizes|plants ...   (start the groups side by side; each writes only its own pictures)"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tools', 'waste-center']
from crisp import crisp, cut_page
from PIL import Image
def save(im, f, most=760):
    im.thumbnail((most, most), Image.LANCZOS); im.save(f, **({'quality': 90, 'method': 6} if f.endswith('webp') else {'optimize': True})); print(os.path.basename(f), im.size, end='; ')
for job in sys.argv[1:]:
    if job == 'cats':
        src = open('tools/cut_cat_toys.py').read(); ns = {}; sys.argv = ['x', 'none']; exec(src.split('for r in range(3):\n    for c in range(3):')[0], ns); im, T = ns['im'], ns['T']
        for r in range(3):
            for c in range(3):
                n = ns['NAMES'][r][c]; cell = im.crop((T[c], T[r], T[c + 1], T[r + 1])); cell = ns['unface'](cell, ns['FACE'][n]) if n in ns['FACE'] else cell
                save(cut_page(cell, 1.5, 244 if n in ('spinner', 'tunnel', 'rope-mouse') else 232, holes=90 if n in ('yarn-ball', 'feather-wand') else 0), f'items/cat-{n}.webp', 640)
    elif job == 'chef':
        for s, names in {'pizza': 'dough sauced cheesed baked sliced slice-plate bowl-sauce bowl-cheese bowl-pepperoni', 'burger': 'patty-raw patty-cooked lettuce bun-bottom bun-top fries tray tray-raw tray-baked'}.items():
            sh = Image.open(f'restaurant-art/chef/{s}-sheet.jpg').convert('RGB'); W, H = sh.size
            for i, k in enumerate(names.split()):
                f = f'restaurant-art/chef/items/{k}.png'
                if k == 'slice-plate': im = Image.open(f); save(crisp(im, 1.5) if im.width < 700 else im, f, 860); continue   # a white plate: the first cut keeps its rim
                c = sh.crop((i % 3 * W // 3 + 8, i // 3 * H // 3 + 8, (i % 3 + 1) * W // 3 - 8, (i // 3 + 1) * H // 3 - 8))
                save(cut_page(c, 1.6, 244 if 'bowl' in k else 232, holes=60 if k in ('fries', 'lettuce') else 0), f, 880)
    elif job == 'food':
        for f in sorted(glob.glob('items/food-*.webp')):
            im = Image.open(f)
            if 500 < im.width < 560: save(crisp(im, 1.4), f, 800)
            elif max(im.size) < 400 and f[11:-5] in 'brownie cake cookie cupcake muffin roll'.split(): save(crisp(im, 1.8), f, 640)
    elif job.startswith('prizes'):
        from cut_new import PRIZE, PALE, cut, do, wires
        ks = list(PRIZE); n = int(job[6:] or 0) if '=' not in job else 0   # prizes1, prizes2, prizes3: a third each; prizes=junk-whisk: just one
        for k in ([job[7:]] if job[6:7] == '=' else ks[n - 1::3] if n else ks):
            im = cut(do(PRIZE[k]), pale=k in PALE, white=0 if k in ('junk-newspapers', 'junk-flashlight') else 251 if k in PALE else 247); im = wires(im) if k == 'junk-whisk' else im
            save(crisp(im, 1.4, 0 if 'whisk' in k else 2), f'items/{k}.webp', 640)
            if k in ('junk-whisk', 'junk-flashlight'):   # lying down, for the recycling room's shelf
                o = Image.open(f'items/{k}.webp').rotate(-90 if 'whisk' in k else -30, Image.BICUBIC, expand=True); save(o.crop(o.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()), f'items/made-{k[5:]}.webp', 680)
    elif job == 'plants':
        for k in 'leafy sunflower daisy tulip succulent'.split():
            p = Image.open(f'waste-center/art/items/plant-{k}.png'); p = p.crop(p.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); save(crisp(p, 1.2), f'items/plant-{k}.webp', 720)
        for k in ('milk-carton', 'sponge'):
            p = Image.open('waste-center/art/items/%s.png' % {'milk-carton': 'carton'}.get(k, k)).convert('RGBA'); p = p.crop(p.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); save(crisp(p, 1.7, 3), f'items/junk-{k}.webp', 640)
