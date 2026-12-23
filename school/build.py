"""Rebuild school/school.html from the game starter, the game's code (school/game-parts.txt) and its pictures.
python3 school/build.py   (run from the My Game folder). The town's school rooms are tools/school_rooms.py."""
import base64, hashlib, io, json, os, tempfile
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
page = open('tools/game-starter.html').read()
toolbar = open('tools/toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open('tools/loading.html').read().replace('Getting ready...', 'Opening the school...')
for k, v in {'TITLE': 'School', 'BUILDING': 'school', 'BUILDING_NAME': 'School', 'COLOR': '#2f8ca3', 'SAVEKEY': 'school', 'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open('school/game-parts.txt').read()
css, rest = parts.split('@@CSS@@')[1].split('@@HTML@@'); html, js = rest.split('@@JS@@')
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]
ART, SIZE = {}, {}
CACHE = os.path.join(tempfile.gettempdir(), 'mytown-webp'); os.makedirs(CACHE, exist_ok=True)   # pictures already packed once are not packed again (a rebuild takes seconds)
def webp(im, q):
    f = os.path.join(CACHE, hashlib.sha1(im.tobytes() + f'{im.mode}{im.size}{q}'.encode()).hexdigest())
    if not os.path.exists(f): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6); open(f, 'wb').write(o.getvalue())
    return 'data:image/webp;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
def add(key, f, maxw=640, q=90):
    im = Image.open(f)
    if im.mode != 'RGB': im = im.convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())   # things stand right on the table
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    ART[key], SIZE[key] = webp(im, q), im.size
add('table', 'school/art/lab-table-crisp.jpg', 3740, 93); add('logo', 'school-art/logo.png'); add('scientist', 'items/career-scientist.webp')
# the Music Room's piano: cut by school/piano_art.py; not trimmed, so every picture keeps its measured shape
def raw(key, f, q=92):
    im = Image.open(f); ART[key], SIZE[key] = webp(im, q), im.size
raw('pianoClose', 'school/art/piano/piano-close.jpg', 90); add('musician', 'items/career-musician.webp')
for k in 'key-white key-black note-quarter note-half note-whole clef'.split(): raw(k, f'school/art/piano/{k}.png')
# the guitar and the drums: cut by school/guitar_drums_art.py
raw('guitarClose', 'school/art/guitar/guitar-close.jpg', 88); raw('drumsClose', 'school/art/drums/drums-close.jpg', 88); raw('drumsKit', 'school/art/drums/drums-kit.jpg', 90)
for i in range(7): raw(f'neck-{i}', f'school/art/guitar/neck-{i}.png', 90)
for k in 'B S F T1 T2 H C1 C2'.split(): raw('drum-' + k, f'school/art/drums/drum-{k}.png', 92)
# the Art Room: cut by school/art_room.py
AR = 'school/art/art-room/'; raw('easel', AR + 'easel.jpg', 90); add('artist', 'items/career-artist.webp'); raw('frame', AR + 'frame.png', 92)
for k in 'pot-red pot-yellow pot-blue pot-white palette artbrush bristles cup cloth'.split(): raw(k, f'{AR}{k}.png')
for k, n in {'balloon': 9, 'flowers': 10, 'boat': 8}.items():
    raw('art-' + k, f'{AR}{k}.jpg', 90)
    for i in [*range(n), 'lines']: ART[f'{k}-{i}'] = 'data:image/png;base64,' + base64.b64encode(open(f'{AR}{k}-{i}.png', 'rb').read()).decode()
# the Science Lab: cut by school/science_art.py from Mac's sheets (Dec 22, 2026); not trimmed, so the four umbrellas and three mirrors line up
SC = 'school/art/science/'
for f in sorted(os.listdir(SC)):
    if f.endswith('.png'): raw(f[:-4], SC + f, 90)
for k in 'sanitation engineer teacher doctor waitress'.split(): add(k, f'items/career-{k}.webp')
# the robot course: cut by school/robot_art.py (Dec 22, 2026); the robot's views keep one size
RB = 'school/art/robots/'; raw('rb-course', RB + 'course.jpg', 90); add('mechatronics', 'items/career-mechatronics.webp'); add('environmental', 'items/career-environmental.webp')
for f in sorted(os.listdir(RB)):
    if f.endswith('.png'): raw('rb-' + f[:-4], RB + f, 92)
# the Engineering Lab's problems: they go in once all of Mac's pictures are in (school-art/engineering-lab-plan.md). ENG_ART and OUT: a test build with stand-ins, never the real file
EN = os.environ.get('ENG_ART', 'school/art/engineering/')
if os.path.exists(EN + 'under.jpg'):
    for f in sorted(os.listdir(EN)):
        if f.endswith(('.png', '.jpg')) and f not in ('whiteboard.jpg', 'badge-environment.png'): raw('eng-' + f[:-4], EN + f, 90)
        raw('eng-landfill', 'school/art/engineering-landfill.jpg', 90)   # the bulldozer's place at the landfill, like the Waste Center's
    for k in 'dozer bag truck'.split(): add('eng-' + k, f'waste-center/art/items/{k}.png', 900)
    add('eng-can', 'items/junk-watering-can.webp')
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + ';\n'
page = page.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1).replace('<h2>School</h2>', '', 1)
open(os.environ.get('OUT', 'school/school.html'), 'w').write(page); print('built', os.environ.get('OUT', 'school.html'), round(len(page) / 1e6, 2), 'MB')
