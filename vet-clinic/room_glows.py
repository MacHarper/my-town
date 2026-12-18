"""The Vet Clinic room (Mac's picture of Dec 18, 2026) and the glow around each thing in it.
Everything uses the game's 1984 x 1116 numbers; the picture itself is saved bigger (2720 wide, Mac's full size) so it stays sharp.
Outlines are traced on the real edges. `front`: things standing in front, where the glow hides behind them. `holes`: places you can see through.
python3 vet-clinic/room_glows.py preview.png   only draws the outlines on the picture, to check them
The game and the town read boxes and glows from here through vet-clinic/room_apply.py."""
import base64, io, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'vet-clinic/art/vet-room-2026-12-18.jpg')
CAT1 = [(284, 376), (288, 373), (328, 357), (504, 357), (504, 541), (473, 565), (284, 565), (284, 551), (228, 559), (218, 555), (218, 410), (224, 406), (284, 411)]
CAT2 = [(536, 376), (540, 373), (574, 357), (753, 357), (753, 411), (780, 406), (786, 411), (786, 554), (776, 558), (741, 552), (725, 565), (536, 565)]
DOG_DOOR = [(723, 620), (735, 620), (826, 642), (832, 648), (832, 841), (822, 845), (723, 812)]
SINK = [(1366, 582), (1370, 579), (1536, 579), (1582, 605), (1588, 613), (1588, 638), (1585, 646), (1577, 650), (1577, 820), (1404, 820), (1371, 784), (1371, 628), (1366, 618)]
SHAPES = {
  'dogs': dict(polys=[[(233, 577), (302, 541), (784, 541), (788, 545), (788, 634), (826, 642), (832, 648), (832, 841), (822, 845), (768, 827), (756, 838), (233, 838), (233, 829), (178, 845), (167, 842), (167, 650), (171, 644), (233, 628)]], front=[CAT1, CAT2]),
  'cats': dict(polys=[CAT1, CAT2]),
  'food': dict(polys=[[(1008, 606), (1032, 580), (1050, 580), (1043, 491), (1039, 488), (1039, 478), (1054, 460), (1090, 459), (1092, 454), (1106, 452), (1120, 454), (1121, 459), (1157, 460), (1172, 477), (1172, 488), (1168, 491), (1161, 580), (1182, 580), (1206, 606), (1206, 820), (1008, 820)]]),
  'scale': dict(polys=[[(1224, 786), (1230, 782), (1343, 782), (1350, 785), (1376, 820), (1376, 830), (1370, 834), (1248, 834), (1242, 830), (1224, 795)]]),
  'water': dict(polys=[SINK, [(1428, 581), (1428, 569), (1446, 569), (1446, 581)], [(1477, 581), (1477, 569), (1495, 569), (1495, 581)],
      [(1456, 581), (1456, 525), (1459, 509), (1467, 498), (1478, 493), (1490, 497), (1499, 508), (1504, 526), (1506, 530), (1505, 536), (1487, 536), (1486, 528), (1489, 525), (1487, 513), (1478, 504), (1472, 510), (1469, 522), (1469, 581)]]),
  'bath': dict(polys=[[(1588, 463), (1590, 460), (1880, 460), (1908, 470), (1912, 477), (1943, 606), (1944, 610), (1944, 700), (1941, 711), (1934, 716), (1934, 832), (1908, 832), (1895, 822), (1895, 806), (1872, 806), (1860, 800), (1860, 716), (1790, 716), (1784, 727),
      (1808, 741), (1808, 750), (1803, 750), (1803, 774), (1826, 788), (1826, 797), (1819, 797), (1819, 824), (1842, 838), (1842, 847), (1837, 847), (1837, 877), (1727, 877), (1674, 832), (1648, 832), (1596, 787), (1596, 683), (1588, 672)]], front=[SINK]),
  'tree': dict(polys=[[(803, 538), (808, 529), (830, 520), (860, 517), (880, 516), (905, 517), (930, 520), (950, 528), (957, 536), (958, 550), (956, 575), (948, 584), (930, 590), (893, 596), (893, 678), (985, 678), (989, 683), (982, 705), (976, 711), (971, 711), (971, 776), (987, 776), (990, 784), (982, 815), (974, 825),
      (812, 825), (812, 711), (806, 710), (803, 698), (812, 678), (863, 678), (863, 596), (830, 591), (812, 582), (806, 570)], [(932, 588), (935, 588), (935, 628), (932, 628)], [(934 + 10 * a, 635 + 10 * b) for a, b in ((0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7))]],
      holes=[[(925, 711), (942, 711), (942, 776), (925, 776)]], front=[DOG_DOOR]),
}
K = 3   # drawn bigger, then shrunk, so the line is smooth
def glow(polys, front=(), holes=()):
    xs = [p[0] for q in polys for p in q]; ys = [p[1] for q in polys for p in q]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(-(-max(xs) // 1)), int(-(-max(ys) // 1)); box = [x0, y0, x1 - x0, y1 - y0]
    at = lambda q: [((x - x0 + 16) * K, (y - y0 + 16) * K) for x, y in q]
    m = Image.new('L', ((box[2] + 32) * K, (box[3] + 32) * K), 0); d = ImageDraw.Draw(m)
    for q in polys: d.polygon(at(q), fill=255)
    for q in holes: d.polygon(at(q), fill=0)
    inner, outer = m.filter(ImageFilter.MaxFilter(3)), m.filter(ImageFilter.MaxFilter(3))
    for _ in range(2): inner = inner.filter(ImageFilter.MaxFilter(3))   # the line starts right at the edge
    for _ in range(4): outer = outer.filter(ImageFilter.MaxFilter(5))
    outer = outer.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(5))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.2 * K)).point(lambda v: round(v * .88))
    a = ImageChops.lighter(ring, m.point(lambda v: 50 if v > 128 else 0)); d = ImageDraw.Draw(a)
    for q in front: d.polygon(at(q), fill=0)
    a = a.resize((box[2] + 32, box[3] + 32), Image.LANCZOS)
    im = Image.new('RGBA', a.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
GLOWS = {k: glow(**v) for k, v in SHAPES.items()}
def url(im): b = io.BytesIO(); im.save(b, 'WEBP', quality=90, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
if __name__ == '__main__':
    r = Image.open(SRC).convert('RGB').resize((1984, 1116), Image.LANCZOS).convert('RGBA'); r.alpha_composite(Image.new('RGBA', r.size, (30, 20, 60, 110)))
    for k, ((x, y, w, h), g) in GLOWS.items(): r.alpha_composite(g, (x - 16, y - 16)); print(k, [x, y, w, h])
    r.convert('RGB').crop((140, 330, 1984, 900)).save(sys.argv[1])
