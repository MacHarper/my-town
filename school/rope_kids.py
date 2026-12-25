"""The three everyday people at the Science Lab's jump rope (Mac, Dec 24, 2026: not career people), dressed in Dress Up clothes -> school/art/science/kid-*.png"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'dress-up/tools')
import store_icons as S
from PIL import Image
KIDS = {'kid-left': ('tee_yellowpocket', 'pants_navyplain', 'shoe_pink_red', 'hv_curlybuns_black'),
        'kid-right': ('tee_bluestripe', 'jeans_tancord', 'shoe_black', 'hv_tousled_mediumbrown'),
        'kid-jump': ('hoodie_pocket', 'navyplain_gray', 'shoe_mint', 'hv_bob_redtint')}
for k, (top, bottom, shoes, hair) in KIDS.items():
    p, _ = S.dress({'top': top, 'bottom': bottom, 'shoes': shoes, 'hair': hair}); p = p.crop(p.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    p = p.resize((round(p.width * 906 / p.height), 906), Image.LANCZOS); p.save(f'school/art/science/{k}.png'); print(k, p.size)
