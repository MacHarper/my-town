"""Start a new My Town game from the starter.
python3 tools/make_game.py <folder> "<Game Title>" <building id> "<Building Name>" "<color>" "<loading words>"
Example: python3 tools/make_game.py pet-vet "Pet Vet" vet "Pet Vet" "#3bb273" "Getting the pets ready..."
Makes <folder>/<folder>.html with the toolbar, loading screen, back button and save helper. Never overwrites."""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
folder, title, bid, bname, color, words = sys.argv[1:7]
out = os.path.join(ROOT, folder, folder + '.html')
if os.path.exists(out):
    sys.exit('Already exists: ' + out)
tools = os.path.join(ROOT, 'tools')
page = open(os.path.join(tools, 'game-starter.html'), encoding='utf-8').read()
toolbar = open(os.path.join(tools, 'toolbar.html'), encoding='utf-8').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open(os.path.join(tools, 'loading.html'), encoding='utf-8').read().replace('Getting ready...', words)
save_key = re.sub(r'[^a-z0-9]+(.)', lambda m: m.group(1).upper(), folder.lower())   # pet-vet -> petVet
for k, v in {'TITLE': title, 'BUILDING': bid, 'BUILDING_NAME': bname, 'COLOR': color, 'SAVEKEY': save_key,
             'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
os.makedirs(os.path.join(ROOT, folder, 'old versions'), exist_ok=True)
open(out, 'w', encoding='utf-8').write(page)
print('made', os.path.relpath(out, ROOT), '| save key:', save_key, '| add it to games.md')
