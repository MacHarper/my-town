"""Go-kart track (Arcade door, Mac Dec 1, 2026). Makes go-kart/go-kart.html from the Crane Game's shell (task bar, cards, frame)
the first time; later runs only swap in game.js and the pictures. python3 go-kart/build.py
Pictures: go-kart/art/front-*.webp (cut by go-kart/cut_vehicles.py) and the Department Store logo from index.html."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'go-kart/go-kart.html'
d = lambda f: 'data:image/webp;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
art = {'frontWagon': d('go-kart/art/front-wagon.webp'), 'frontBike': d('go-kart/art/front-bike.webp'),
       'frontKart': d('go-kart/art/front-kart.webp'), 'frontBumper': d('go-kart/art/front-bumper.webp'),
       **{k: d(f'go-kart/art/s-{k}.webp') for k in ('tree', 'bush', 'cone', 'light', 'flag', 'treeline')},   # the scenery (go-kart/cut_scenery.py)
       'dept': re.search(r"const DEPT_LOGO = '([^']+)'", open('index.html').read()).group(1)}
art_js = 'const ART = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in art.items()) + '};\n'
game = open('tools/keypad.js').read() + open('go-kart/game.js').read()
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('crane-game/crane-game.html').read()
    s = s.replace('Crane Game', 'Go-Kart Track').replace("'craneGame'", "'goKart'").replace('Setting up the game...', 'Getting the track ready...')
    s = s.replace('<svg id="room" viewBox="0 0 1984 1116" preserveAspectRatio="xMidYMid meet" aria-label="Go-Kart Track"></svg>',
                  '<canvas id="road" aria-label="The go-kart track"></canvas><img id="ride" alt="" hidden><canvas id="map" aria-hidden="true"></canvas>')
    pick = """    <div class="overlay" id="pick" aria-hidden="true">
      <div class="pick-panel" role="dialog" aria-labelledby="pickTitle">
        <h3 id="pickTitle">Pick your ride</h3>
        <div class="pick-grid" id="pickGrid"></div>
        <p class="pick-note" id="pickNote" hidden>Buy a ride at the Department Store's Sports sign.</p>
        <button class="ok to-dept" id="pickDept" hidden><img class="bl-logo" src="DEPT_LOGO" alt="">Go to the Department Store</button>
      </div>
    </div>
"""
    s = s.replace('    <div class="overlay" id="allDone"', pick + '    <div class="overlay" id="allDone"', 1)
    css = """
  /* ---------- Go-kart track (Mac, Dec 1, 2026) ---------- */
  #room { display: none; }
  #road { position: absolute; inset: 0; width: 100%; height: 100%; display: block; touch-action: none; }
  #ride { position: absolute; left: 50%; transform: translateX(-50%); transform-origin: 50% 100%; pointer-events: none; filter: drop-shadow(0 16px 12px rgba(30, 30, 45, .4)); }   /* its shadow on the road, so it doesn't float */
  #map { position: absolute; left: 1.6%; top: 3%; width: 19%; aspect-ratio: 1.6; border-radius: 16px; background: rgba(255, 255, 255, .82); box-shadow: 0 6px 16px rgba(74, 59, 92, .18); pointer-events: none; }
  .pick-panel { width: min(94%, 860px); background: #fff; border-radius: 28px; box-shadow: 0 12px 34px rgba(74, 59, 92, .25); display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 18px 22px 22px; transform: scale(.94); transition: transform .25s ease-out; }
  .overlay.open .pick-panel { transform: none; }
  .pick-panel h3 { margin: 0; font-size: clamp(22px, 3.4vw, 34px); color: #4a3b5c; }
  .pick-grid { width: 100%; display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
  .ride-card { position: relative; aspect-ratio: 1; border: none; border-radius: 22px; background: #fdeee4; display: flex; align-items: center; justify-content: center; padding: 12px 12px 48px; transition: transform .15s, box-shadow .15s; }
  .ride-card img { max-width: 100%; max-height: 100%; object-fit: contain; pointer-events: none; }
  .ride-card:hover, .ride-card:focus-visible { transform: translateY(-4px); box-shadow: 0 0 0 5px #fff6b0, 0 8px 18px rgba(74, 59, 92, .2); outline: none; }
  .ride-card.locked { background: #f2f1f4; } .ride-card.locked img { filter: grayscale(.85); opacity: .7; }
  .ride-card .lockcov { position: absolute; inset: 0; border-radius: inherit; pointer-events: none; }
  .ride-card .lockcov svg { position: absolute; top: 10px; right: 10px; width: 32px; height: 32px; }
  .rc-name { position: absolute; left: 50%; bottom: 10px; transform: translateX(-50%); background: #fff; border: 3px solid #4a3b5c; border-radius: 999px; padding: 3px 14px; font-size: clamp(12px, 1.7vw, 17px); font-weight: bold; color: #4a3b5c; white-space: nowrap; }
  .pick-note { margin: 0; font-size: clamp(16px, 2.4vw, 20px); color: #3f5573; text-align: center; }
  /* Go to the Department Store wears the store's brick red and its logo (activity-rules.md 11) */
  .ok.to-dept { background: var(--shine), #c85c50; box-shadow: var(--b3d), 0 5px 0 #a24539; display: inline-flex; align-items: center; justify-content: center; gap: 10px; padding: 8px 26px; }
  .ok.to-dept:hover { background: var(--shine), #b75247; } .ok.to-dept:active { box-shadow: var(--b3d), 0 1px 0 #a24539; }
  .ok.to-dept .bl-logo { width: 46px; height: 38px; object-fit: contain; flex: none; pointer-events: none; }
  .ok.to-dept[hidden], #guide:empty { display: none; }
  .ok.back-pick { background: var(--shine), #4a9be0; box-shadow: var(--b3d), 0 5px 0 #3479b8; }
  .ok.back-pick:active { box-shadow: var(--b3d), 0 1px 0 #3479b8; }
  @media (max-width: 560px) { .pick-grid { grid-template-columns: repeat(2, 1fr); } .ride-card { aspect-ratio: 1.3; } }
  .pick-panel { max-height: 96%; overflow-y: auto; box-sizing: border-box; } .pick-panel > * { flex: none; }   /* phones: the card scrolls, so every button can be reached (Mac, Dec 22, 2026) */
"""
    i = s.index('</style>\n</head>'); s = s[:i] + css + s[i:]
    i = s.index('// @@GAME@@\n'); j = s.index('// ---------- the frame:')
    s = s[:i] + '// @@GAME@@\n' + game + '\n' + s[j:]
    i = s.index("$('bldgLogo').innerHTML"); j = s.index('hideLoading();\n</script>', i)
    s = s[:i] + "$('bldgLogo').innerHTML = `<img src=\"../items/logo-play-center.webp\" alt=\"\">`;\n\n// ---------- go ----------\nplaceBack();\nboot();\n" + s[j:]
    os.makedirs('go-kart/old versions', exist_ok=True)
else:
    s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
s = s[:i] + art_js + s[j:]
s = re.sub(r'(<button class="ok to-dept" id="pickDept" hidden><img class="bl-logo" src=")[^"]*"', lambda m: m.group(1) + art['dept'] + '"', s)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
