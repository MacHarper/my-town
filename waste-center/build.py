"""Rebuild waste-center/waste-center.html from the game starter, the game's code (waste-center/game-parts.txt) and its pictures.
python3 waste-center/build.py   (run from the My Game folder). Pictures come from waste-center/cut_art.py; the town room is waste-center/room.py."""
import base64, io, json, os
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
page = open('tools/game-starter.html').read()
toolbar = open('tools/toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open('tools/loading.html').read().replace('Getting ready...', 'Opening the center...')
for k, v in {'TITLE': 'Waste and Recycling Center', 'BUILDING': 'waste', 'BUILDING_NAME': 'Waste and Recycling Center', 'COLOR': '#468a5e', 'SAVEKEY': 'wasteCenter', 'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open('waste-center/game-parts.txt').read()
css, rest = parts.split('@@CSS@@')[1].split('@@HTML@@'); html, js = rest.split('@@JS@@')
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]
ART, SIZE = {}, {}
def add(key, im, q=90, maxw=None):
    if maxw and im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); ART[key], SIZE[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
A = 'waste-center/art/'
from PIL import ImageFilter
def room(im):   # room pictures 10% bigger than before, with a light sharpen (Mac, Dec 17, 2026)
    im = im.convert('RGB'); w = min(round(im.width * 1.1), 3960); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
for k, f in (('bgRecycle', 'bg-recycle.jpg'), ('bgTrash', 'bg-trash.jpg'), ('bgCompost', 'bg-compost-crisp.jpg')): add(k, room(Image.open(A + f)) if k != 'bgCompost' else Image.open(A + f), q=92)
add('logo', Image.open(A + 'logo.png'))
add('worker', Image.open('items/career-sanitation.webp'))   # Dress Up's Sanitation Worker Uniform, drawn by dress-up/tools/career_doll.py
for k in 'pizza chips toycar sponge pouch sock plate mug candy block leverbase lever banana apple eggs carrot lettuce orange coffee bread leaves sticks pile chopper can fork worm1 worm2 bag cola box water tin paper jar cup glass news shopbag'.split(): add(k, Image.open(f'{A}items/{k}.png'), maxw=360)   # Mac's items, cut by waste-center/cut_items.py and cut_white.py
for k in 'baleplastic balemetal balepaper scoop scoopfull presspole gear1 gear2'.split(): add(k, Image.open(f'{A}items/{k}.png'), maxw=420)   # Mac's Dec 17, 2026 pictures, cut by waste-center/cut_new.py
for k in 'board pressframe pressplate maker truck dozer hill plant-droopy plant-leafy plant-pot plant-sunflower plant-daisy plant-tulip plant-succulent'.split(): add(k, Image.open(f'{A}items/{k}.png'), maxw=1300)
for k, f in (('bgTruck', 'truck-scene.jpg'), ('bgLandfill', 'landfill.jpg')): add(k, room(Image.open(A + f).convert('RGB').crop((0, 5, 2000, 1121))), q=92)
sign = Image.open(A + 'sign.png'); add('sign', sign, maxw=200)
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + ';\n'
page = page.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1).replace('<h2>Waste and Recycling Center</h2>', '', 1)
open('waste-center/waste-center.html', 'w').write(page); print('built waste-center.html', round(len(page) / 1e6, 2), 'MB')
