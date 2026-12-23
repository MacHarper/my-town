"""Mac's guitar and drum trophies (Dec 22, 2026) -> items/trophy-gt1, gt2, dr1, dr2.webp. python3 tools/cut_trophies_dec22b.py, then tools/trophy_bases.py gt1 gt2 dr1 dr2"""
import sys; sys.path.insert(0, 'tools')
from PIL import Image
from crisp import cut_page
for i in ('gt1', 'gt2', 'dr1', 'dr2'):
    t = cut_page(Image.open(f'play-center-art/trophies/trophy-{i}.jpg').convert('RGB'), 1, 246, holes=14)
    t.thumbnail((480, 480), Image.LANCZOS); p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6))
    p.save(f'items/trophy-{i}.webp', quality=92, method=6); print(i, p.size)
