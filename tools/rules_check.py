"""Check a game's code against activity-rules.md section 10 (the parts a script can see).
python3 tools/rules_check.py community-cafe/game-parts.txt   (or any game .html / parts file). Prints problems, or 'rules check: ok'."""
import glob, os, re, sys
src = open(sys.argv[1]).read(); bad = []
lines = src.split('\n')
for n, l in enumerate(lines, 1):
    if re.search(r'<(polygon|path|polyline)[^>]*(stroke="#fff6b0"|rgba\(255, ?246, ?176)', l) or (re.search(r'class="flap"', l) and 'fff6b0' in src[src.find(l):src.find(l) + 600]):
        bad.append(f'{n}: a glow drawn by hand over part of a picture (use the outline glow, glowF; only tool rings in a pop-up are rounded boxes, section 2)')
    if re.search(r"""(guide|say|showToast)\W.{0,40}['"`]Rub the (?!soap|towel|shampoo|conditioner)""", l) or re.search(r"""say: ['"`]Rub the (?!soap|towel|shampoo|conditioner)""", l):
        bad.append(f'{n}: "Rub" for something you don\'t rub (say what you do)')
    near_ = '\n'.join(lines[n - 1:n + 10])
    if re.search(r"href=\"\$\{ART\.(packing|kitchen|room)\}\".{0,80}clip-path", l) and re.search(r"style\.transform\s*=\s*['`\"]translate\(\d", near_):
        bad.append(f'{n}: a copied piece of the room picture (only the thing moves)')
    if re.search(r"getElementById\('(room|game)'\)\.style\.transform", l):
        bad.append(f'{n}: moves the whole screen')
# the task bar shows the building, never the game (Mac, Dec 4, 2026)
BUILDINGS = {'Arcade', 'Community Cafe', 'Restaurant', 'School', 'Vet Clinic', 'Hospital', 'Department Store', 'Hair Salon', 'Rec Center', 'Waste and Recycling Center', 'Boutique'}
for m in re.finditer(r'<h1 class="bldg-name">([^<]+)</h1>', src):
    if m.group(1).strip() not in BUILDINGS:
        bad.append(f'{src[:m.start()].count(chr(10)) + 1}: the task bar says "{m.group(1)}"; it must say the building\'s name (section 9)')
# no close (X) button on a task pop-up: a job is finished, not closed (Mac, Dec 6, 2026); task pop-ups used the \u2715 letter
for n, l in enumerate(lines, 1):
    if re.search(r'<button[^>]*>\s*(&#x2715;|\u2715|&times;)', l):   # (shop, Careers and Settings pop-ups keep their drawn X)
        bad.append(f'{n}: a close (X) button; task pop-ups have none, only Back to town leaves (section 1)')
# a game that charges starts with a Buy button with the money card (Mac, Dec 4, 2026)
if any(re.search(r"\btbSpend\(\d+, '", l) and not l.strip().startswith('//') for l in lines) and 'class="ok buy"' not in src and 'by-go' not in src:
    bad.append('a game that takes money needs the green Buy button with the money card and price (section 5)')
# every "Meet a ..." career card in the town is on the career dashboard and has an outfit line (Mac, Dec 18, 2026, section 9)
if 'const UNIFORMS = {' in src:
    dash = set(re.findall(r"\{ id: '\w+', name: '[^']+',[^\n]*? room: '(\w+)', done:", src)); uni = src[src.index('const UNIFORMS = {'):]; uni = uni[:uni.index('\n  };')]
    for room in re.findall(r"^  (\w+): \{ title: '[^']+', kicker: 'MEET AN?'", src, re.M):
        if room not in dash: bad.append(f'the {room} career card is not on the career dashboard (CAREERS in tools/toolbar.html)')
        if not re.search(r'\b' + room + r': \[', uni): bad.append(f'the {room} career has no outfit line, so the store may sell it (UNIFORMS in tools/toolbar.html)')
# scoreboards: colors say who is who, no YOU or COMPUTER words (Mac, Dec 6, 2026, section 12)
for n, l in enumerate(lines, 1):
    if re.search(r"""['"`>](YOU|COMPUTER)['"`<]""", l) and not l.strip().startswith('//'):
        bad.append(f'{n}: YOU or COMPUTER on a scoreboard; the red and blue colors say who is who (section 12)')
# directions: the speaker button on every line, and space beside the words (Mac, Dec 24, 2026, section 6)
if '<!-- ===== toolbar' in src and ('const RD_DIR' not in src or 'Space beside the words' not in src):
    bad.append('an old toolbar: short directions have no speaker button (run tools/sync_toolbar.py, section 6)')
RD = re.search(r"const RD_DIR = '([^']+)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'toolbar.html')).read()).group(1).split(', ')
for m in re.finditer(r'<(?:div|p|span)\b[^>\n]{0,200}>', src):   # a directions line the toolbar doesn't know
    at = dict(re.findall(r'\b(id|class)="([^"$]*)"', m.group(0))); names = ['#' + at.get('id', '')] + ['.' + c for c in at.get('class', '').split()]
    if any(re.search(r'(^[.#]guide|[sS]ays?)$', x) for x in names) and not any(x in RD for x in names) and not {'.ad-say', '.say'} & set(names):
        bad.append(f'{src.count(chr(10), 0, m.start()) + 1}: the directions line {" ".join(x for x in names if len(x) > 1)} is not in RD_DIR (tools/toolbar.html), so short words get no speaker button (section 6)')
for n, l in enumerate(lines, 1):   # a directions box in a picture sized too tight
    m = re.search(r'text\.length \* \d+ \+ (\d+), lx', l)
    if m and int(m.group(1)) < 90: bad.append(f'{n}: a directions box with too little space beside the words (section 6)')
# a building logo is cut to its own shape, so a button never shows a white box behind it (Mac, Dec 18, 2026, section 11)
from PIL import Image
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'items', 'logo-*.webp'))):
    a = Image.open(f).convert('RGBA').getchannel('A'); w, h = a.size
    if max(a.getpixel(c) for c in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))) > 40:
        bad.append(f'items/{os.path.basename(f)}: the logo has a solid box around it; cut it to its own shape (section 11)')
# Dress Up: no gap between a top's hem and the pants (Mac, Dec 25, 2026)
if 'const TOPMASKS = ' in src:
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dress-up', 'tools', 'gap_check.py'), os.path.abspath(sys.argv[1])], capture_output=True, text=True)
    if r.returncode: bad.append('a gap between the hem and the pants (remake its tuck shape with cut.topmask): ' + (r.stdout or r.stderr)[-600:].strip())
print('\n'.join(bad) if bad else 'rules check: ok')
sys.exit(1 if bad else 0)
