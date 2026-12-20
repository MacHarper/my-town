"""Mac's Checkers Champ and Master Pianist trophies (Dec 20, 2026) -> items/trophy-ch1.webp, items/trophy-pn2.webp. python3 tools/cut_trophies_dec20.py"""
import sys; sys.path.insert(0, 'tools')
from PIL import Image
from crisp import cut_page
for src, o, keep in (('play-center-art/trophies/trophy-ch1.jpg', 'ch1', None), ('school-art/piano/trophy-pn2-source.jpg', 'pn2', (172, 124, 500, 176))):
    im = Image.open(src).convert('RGB'); t = cut_page(im, 1, 235, holes=14)
    if keep: t.paste(cut_page(im, 1, 235, holes=0).crop(keep), keep[:2])   # the piano's white keys are not paper (place measured in the cut picture)
    t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); t.thumbnail((420, 420), Image.LANCZOS)
    p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save(f'items/trophy-{o}.webp', quality=92, method=6); print(o, p.size)
