"""Dec 21, 2026 (Mac): new Overalls (striped tee underneath); Short Sweat Shorts sides filled where Gemini's thumbs were cut out; Patterned Pants deleted.
python3 dress-up/tools/dec21_overalls.py <preview folder> [--write]"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dec20_soccer.py'), encoding='utf-8').read().split("if TESTS:")[0])   # its helpers
RAW = f'{OUT}/cut-overalls.png'; NEWID = 'outfit_overalls'; GONE = ('pants_striped', 'pants_gingham'); SH = [k for k in A if k.startswith('swim_red')]
if not os.path.exists(RAW):
    r, s = fit('overalls-striped-tee'); r = clean_paper(r); p, info = green.cut_green(r, BAL); smooth_edge(p, 1.5).save(RAW); print('scale', round(s, 3), info)
def sides(p, pts, inset, y0, y1):
    """One straight side on the left and right (pts: left side as (y, x), mirrored around 389.5), filled from the fabric just inside."""
    W, H = p.size; al = p.getchannel('A'); big = Image.new('L', (W * 4, H * 4)); d = ImageDraw.Draw(big)
    L = [(x * 4, y * 4) for y, x in pts]; R = [((779 - x) * 4, y * 4) for y, x in reversed(pts)]
    d.polygon(L + R, fill=255); m = big.resize((W, H), Image.BOX)
    known = cut.erode(al.point(lambda v: 255 if v > 245 else 0), inset); zone = Image.new('L', (W, H)); zone.paste(255, (0, y0, 300, y1)); zone.paste(255, (479, y0, W, y1))
    f = green.smooth_fill(p.convert('RGB'), known, cut.dilate(m.point(lambda v: 255 if v else 0), 1)); f = Image.composite(f, f.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), known).convert('RGBA'); f.putalpha(m)   # no speckled trace of the old edge
    out = p.copy(); out.paste(f, mask=ImageChops.multiply(zone, ImageChops.invert(known))); return out
ov = sides(Image.open(RAW), [(1078, 218.2), (1140, 215)], 6, 1078, 1140)
hd, sm = cut.hands_for(ov, hands, 389), cut.shoemask(ov, 1300, 389)
shorts = {k: sides(cut.canvas(A[k]), [(1000, 231), (1052, 227), (1120, 212)], 8, 1045, 1120) for k in SH}
if '--write' not in sys.argv:
    o = Image.new('RGB', (1800, 2100), 'white')
    for i, k in enumerate(SH):
        z = Image.new('RGBA', base.size, '#faede1'); [z.alpha_composite(x) for x in (base, shorts[k], hands)]
        o.paste(z.crop((150, 980, 630, 1230)).convert('RGB').resize((900, 469)), (i % 2 * 900, i // 2 * 480))
    z = doll(ov, hd, shoe='shoe_coral_blackgray', sm=sm); o.paste(z.resize((693, 1126)), (0, 970)); o.paste(z.crop((60, 440, 600, 660)).resize((1100, 448)), (700, 970))
    m = Image.new('RGBA', base.size, '#ff00ff'); m.alpha_composite(ov); o.paste(m.crop((120, 1000, 660, 1220)).convert('RGB').resize((1100, 448)), (700, 1430)); o.save(f'{OUT}/sheet.png'); sys.exit()
def after(d, key, items):
    r = {}
    for k, v in d.items():
        r[k] = v
        if k == key: r.update(items)
    return r
A.update({k: cut.to_art(v) for k, v in shorts.items()}); A = after(A, 'outfit_shortalls', {NEWID: cut.to_art(ov)}); HA[NEWID] = hd
if sm: SM[NEWID] = sm
for d in (A, HA, TM, SM): [d.pop(g, None) for g in GONE]
for n, d in (('ART', A), ('HANDS', HA), ('TOPMASKS', TM), ('SHOEMASKS', SM)): t = du.set_block(t, n, d)
def sub1(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
sub1("  { id: 'pants_striped', cat: 'bottom', name: 'Striped Pants', group: 'Patterned Pants', sw: '#9fb08a', def: true },\n", '')
sub1("  { id: 'pants_gingham', cat: 'bottom', name: 'Gingham Pants', group: 'Patterned Pants', sw: '#e07a45' },\n", '')
sub1('"pants_striped": ["pants"], ', ''); sub1(', "pants_gingham": ["pants"]', ''); sub1("'Patterned Pants', ", '')
L = "  { id: 'outfit_shortalls', cat: 'top'"
sub1(L, f"  {{ id: '{NEWID}', cat: 'top', tab: 'dress', full: true, name: 'Overalls' }},\n" + L)
sub1('"outfit_basketball": ["everyday"],', f'"outfit_basketball": ["everyday"], "{NEWID}": ["everyday"],')
print(lock.check(old, t, {NEWID, *GONE, *SH})); open(du.GAME, 'w', encoding='utf-8').write(t)
f = '/Users/macharper/Documents/My Game/index.html'; t = open(f, encoding='utf-8').read()
sub1(', ["pants_striped", "Striped Pants", "bottom", "pants", 6], ["pants_gingham", "Gingham Pants", "bottom", "pants", 6]', '')
sub1(',"pants_striped":["Patterned Pants","#9fb08a"],"pants_gingham":["Patterned Pants","#e07a45"]', '')
sub1('["outfit_shortalls", "Denim Shortalls"', f'["{NEWID}", "Overalls", "dress", "outfits", 10], ["outfit_shortalls", "Denim Shortalls"')
open(f, 'w', encoding='utf-8').write(t); print('written')
