"""Rebuild community-cafe/community-cafe.html from the game starter, the game's code (community-cafe/game-parts.txt) and its pictures.
python3 community-cafe/build.py   (run from the My Game folder). The parts file has @@CSS@@, @@HTML@@ and @@JS@@ sections."""
import base64, io, json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
T = 'tools/'
page = open(T + 'game-starter.html').read()
toolbar = open(T + 'toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open(T + 'loading.html').read().replace('Getting ready...', 'Getting the cafe ready...')
for k, v in {'TITLE': 'Community Cafe', 'BUILDING': 'cafe', 'BUILDING_NAME': 'Community Cafe', 'COLOR': '#d38161', 'SAVEKEY': 'communityCafe',
             'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open('community-cafe/game-parts.txt').read()
g = lambda a, b: parts.split(a)[1].split(b)[0]
css, html, js = g('@@CSS@@', '@@HTML@@'), g('@@HTML@@', '@@JS@@'), parts.split('@@JS@@')[1]
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]

def webp(path, maxw=None, q=88):
    im = Image.open(path)
    if maxw and im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
ART, SIZE = {}, {}
def add(key, path, **kw):
    ART[key], SIZE[key] = webp(path, **kw)
add('kitchen', 'images/cafe-kitchen-room.jpg', q=95); add('packing', 'images/cafe-packing-room.jpg', q=95)   # rooms stay sharp (Mac, Nov 26)
add('logo', 'community-cafe/art/cafe-logo.png', maxw=200); add('chef', 'community-cafe/art/chef-doll.webp')
for f in sorted(os.listdir('community-cafe/art/items')):
    if f.endswith('.png'): add(f[:-4], 'community-cafe/art/items/' + f, maxw=420)
for f in sorted(os.listdir('community-cafe/art/singles')):
    if f.endswith('.png'): add('s-' + f[:-4], 'community-cafe/art/singles/' + f)
for f in sorted(os.listdir('community-cafe/art/side')):
    if f.endswith('.png'): add('side-' + f[:-4], 'community-cafe/art/side/' + f, maxw=300)
SINGLES = json.load(open('community-cafe/art/singles/singles.json'))
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\n'
art += 'const SIZE = ' + json.dumps(SIZE) + ';\nconst SINGLES = ' + json.dumps(SINGLES) + ';\n'
page = page.replace('const ART = {};\n', art, 1)
page = page.replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1)
page = page.replace('<h2>Community Cafe</h2>', '', 1)
open('community-cafe/community-cafe.html', 'w').write(page)
print('built community-cafe.html', round(len(page) / 1e6, 2), 'MB')
