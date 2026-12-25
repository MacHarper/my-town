"""Copy tools/toolbar.html into every game file (each keeps its own data-root). python3 tools/sync_toolbar.py"""
import re
M0, M1 = '<!-- ===== toolbar', '<!-- ===== end toolbar ===== -->'
FILES = ['index.html', 'candy-puzzle/candy-puzzle.html', 'community-cafe/community-cafe.html', 'crane-game/crane-game.html', 'dress-up/dress-up.html',
         'four-in-a-row/four-in-a-row.html', 'checkers/checkers.html', 'block-tower/block-tower.html', 'park-puzzle/park-puzzle.html', 'vet-clinic/vet-clinic.html', 'go-kart/go-kart.html', 'air-hockey/air-hockey.html',
         'soccer/soccer.html', 'basketball/basketball.html', 'table-tennis/table-tennis.html', 'tennis/tennis.html', 'waste-center/waste-center.html', 'restaurant/restaurant.html', 'school/school.html', 'arcade-machines/arcade-machines.html']
tb = open('tools/toolbar.html').read(); tb = tb[tb.index(M0):tb.index(M1) + len(M1)]
for f in FILES:
    t = open(f).read(); s = t.index(M0); e = t.index(M1, s) + len(M1)
    root = re.search(r'<script data-root="([^"]*)"', t[s:e]).group(1)
    t = t[:s] + tb.replace('data-root="ROOT_HERE"', f'data-root="{root}"') + t[e:]
    open(f, 'w').write(t); print(f, 'root', repr(root))
