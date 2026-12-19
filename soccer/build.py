"""Soccer (Rec Center soccer field, Mac Dec 6, 2026). Makes soccer/soccer.html from Air Hockey's shell (task bar, cards, frame, toolbar)
the first time; later runs only swap in game.js and the pictures. python3 soccer/build.py
Pictures: soccer/art/field-goal2.jpg (Mac's field with the bigger net, Dec 6, 2026), goalie-1..9.webp and goalie.json (soccer/cut_goalie.py), ball.webp and net.webp (cut by soccer/cut_art.py)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'soccer/soccer.html'
d = lambda f, t='webp': f'data:image/{t};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
art = {'field': d('soccer/art/field-goal2.jpg', 'jpeg'), 'ball': d('soccer/art/ball.webp'), 'net': d('soccer/art/net.webp'), 'goal': d('soccer/art/goal.webp')}
art.update({f'goalie{i}': d(f'soccer/art/goalie-{i}.webp') for i in range(1, 10)})   # Mac's goalie, 9 poses (soccer/cut_goalie.py, Dec 6, 2026)
import json
art_js = 'const ART = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in art.items()) + '};\n'
art_js += 'const GOALIE = ' + json.dumps([{k: g[k] for k in ('w', 'h', 'box', 'grid')} for g in json.load(open('soccer/art/goalie.json'))]) + ';\n'
game = open('soccer/game.js').read()
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('air-hockey/air-hockey.html').read()
    rep = [('<title>Air Hockey</title>', '<title>Soccer</title>'), ('<h2>Air Hockey</h2>', '<h2>Soccer</h2>'),
           ('<div class="ad-career">Air Hockey</div>', '<div class="ad-career">Soccer</div>'), ('aria-label="Air Hockey"', 'aria-label="Soccer"'),
           ("'airHockey'", "'soccer'"), ('"airHockey"', '"soccer"'),
           ('<h3 class="ad-title" id="hiTitle">Play air hockey!</h3>', '<h3 class="ad-title" id="hiTitle">Kick a goal!</h3>'),
           ('<p class="ad-text">You are red. Move your paddle to hit the puck into the blue goal. First to score 3 wins!</p>',
            '<p class="ad-text">Kick the ball past the goalie into the net. A harder flick kicks it higher. You get 5 kicks!</p>'),
           ('<h1 class="bldg-name">Arcade</h1>', '<h1 class="bldg-name">Rec Center</h1>'),
           ('<img class="bl-logo" src="../items/logo-play-center.webp" alt="">Back to Arcade', '<img class="bl-logo" src="../items/logo-rec-center.webp" alt="">Back to Rec Center'),
           ('.ok.ad-town { background: #4a9be0; box-shadow: 0 5px 0 #3479b8;', '.ok.ad-town { background: #3a64b8; box-shadow: 0 5px 0 #284b91;'),
           ('.ok.ad-town:hover { background: var(--shine), #4293d8; }', '.ok.ad-town:hover { background: var(--shine), #3359a8; }'),
           ('.ok.ad-town:active { box-shadow: var(--b3d), 0 1px 0 #3479b8; }', '.ok.ad-town:active { box-shadow: var(--b3d), 0 1px 0 #284b91; }'),
           ('/* Back to Arcade wears the Arcade\'s logo and color (Mac, Nov 29, 2026) */', '/* Back to Rec Center wears the Rec Center\'s logo and color (Mac, Nov 29, 2026 rule) */'),
           ('#room { touch-action: none; cursor: none; }', '#room { touch-action: none; cursor: grab; }'),
           ('<img src="../items/logo-play-center.webp" alt="Arcade logo">', '<img src="../items/logo-rec-center.webp" alt="Rec Center logo">'),
           ("$('hiPic').src = ART.table;", "$('hiPic').src = ART.ball;"),
           ("location.href = '../index.html#playcenter'; });\n})();", "location.href = '../index.html#rec'; });\n})();"),
           ('viewBox="0 0 1984 1116"', 'viewBox="0 0 2000 1116"'), ('1984 / 1116', '2000 / 1116'),
           ('Getting the table ready...', 'Pumping up the ball...'), ('/* air hockey (Mac, Dec 3, 2026) */', '/* soccer (Mac, Dec 6, 2026) */')]
    for a, b in rep:
        if a not in s: print('not found:', a[:60])
        s = s.replace(a, b)
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
if s[j:].startswith('const GOALIE = '): j = s.index('\n', j) + 1   # the goalie's list from the last build
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
