"""Puts the Vet Clinic room picture and its glows into the game (vet-clinic.html and game-parts.txt) and the town (index.html).
python3 vet-clinic/room_apply.py   then   python3 vet-clinic/room_extras.py   (the town's copy with the bowls and crate pets)"""
import base64, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_glows import GLOWS, SRC, url
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Image.open(SRC).convert('RGB').save('images/vet-room.jpg', 'JPEG', quality=90, optimize=True, progressive=True)   # Mac's full size
pic = 'data:image/jpeg;base64,' + base64.b64encode(open('images/vet-room.jpg', 'rb').read()).decode()
G = {k: (b, url(g)) for k, (b, g) in GLOWS.items()}
def one(pat, rep, t, flags=0):
    t, n = re.subn(pat, lambda m: rep(m) if callable(rep) else rep, t, flags=flags); assert n == 1, (pat[:50], n); return t
for f in ('vet-clinic/vet-clinic.html', 'vet-clinic/game-parts.txt'):
    t = open(f).read()
    t = one(r'const SHAPES = \{.*?\};', 'const SHAPES = ' + json.dumps({k: G[k][1] for k in G}) + ';', t)
    a = t.index('const TARGETS = {'); b = t.index('\n};', a); T = t[a:b]
    for k, (x, _) in G.items(): T = one(r'(\n  %s:\s+\{ name: \'[^\']+\',\s*)x: \d+,\s*y: \d+,\s*w: \d+,\s*h: \d+' % k, lambda m, x=x: m.group(1) + 'x: %d, y: %d, w: %d, h: %d' % tuple(x), T)
    t = t[:a] + T + t[b:]
    if f.endswith('html'):
        i = t.index("  room: '", t.index('const ART = {')) + 9; t = t[:i] + pic + t[t.index("'", i):]
    open(f, 'w').write(t)
t = open('index.html').read()
t = one(r'const VET_CRATE_GLOW = \{.*?\};', 'const VET_CRATE_GLOW = ' + json.dumps({k: G[k][1] for k in ('dogs', 'cats')}) + ';', t)
a = t.index("    spots: [", t.index("name: 'Vet Clinic', view:")); b = t.index('\n    ],', a); T = t[a:b]
for s, k in (('cats', 'cats'), ('dogs', 'dogs'), ('food', 'food'), ('sink', 'water'), ('bath', 'bath')):
    T = one(r"(\{ id: '%s', name: '[^']+', )x: \d+, y: \d+, w: \d+, h: \d+" % s, lambda m, k=k: m.group(1) + 'x: %d, y: %d, w: %d, h: %d' % tuple(G[k][0]), T)
t = t[:a] + T + t[b:]; open('index.html', 'w').write(t)
print('room', len(pic) // 1024, 'KB;', {k: v[0] for k, v in G.items()})
