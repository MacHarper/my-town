"""Arcade machines (Mac, Dec 18, 2026): makes arcade-machines/arcade-machines.html from page.html, game.js, tools/keypad.js and tools/toolbar.html.
python3 arcade-machines/build.py   Pictures: arcade-machines/cut_machines.py (from Mac's art/machines-sheet.webp)."""
import base64, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = lambda f: 'data:image/webp;base64,' + base64.b64encode(open(f'arcade-machines/art/{f}.webp', 'rb').read()).decode()
tb = open('tools/toolbar.html').read(); a, b = '<!-- ===== toolbar', '<!-- ===== end toolbar ===== -->'
tb = tb[tb.index(a):tb.index(b) + len(b)].replace('data-root="ROOT_HERE"', 'data-root="../"')
s = open('arcade-machines/page.html').read()
for k, v in {'TOOLBAR': tb, 'ART': 'const ART = {\n' + ''.join(f"  {k}: '{d(k)}',\n" for k in ('yellow', 'blue', 'floor')) + '};',
             'KEYPAD': open('tools/keypad.js').read(), 'GAME': open('arcade-machines/game.js').read()}.items(): s = s.replace('{{%s}}' % k, v)
open('arcade-machines/arcade-machines.html', 'w').write(s); print('made', len(s) // 1000, 'KB')
