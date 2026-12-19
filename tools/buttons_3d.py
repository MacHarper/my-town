"""One look for every button (Mac, Dec 14 and 18, 2026): flat color, var(--shine) (the faint light line along the top) and a solid darker edge under it. python3 tools/buttons_3d.py, then python3 tools/sync_toolbar.py
Every raised button (a box-shadow with a solid darker edge under it) gets var(--shine) on its color (step pills: --shinepill), the mark var(--b3d) in its shadow, and var(--br), the squarer corners (Mac, Dec 15, 2026: crisp and flat like the town buildings), both set ONCE in tools/toolbar.html. Safe to run again: buttons that have it are skipped. Price tags, name tags, cards and step pills are left alone."""
import glob, re
SKIP = re.compile(r'price|-own|-name|cr-cc|clSay|cl-pop$|dr-|tu-bbox|tu-item|tu-chip|tu-job|py-chip|task|wt-step|rb-logo|bldg-logo|sb-tool|ts-tab|wt-tool|card')
RAISED = re.compile(r'(^|, )0 \d+px 0 (var|#)'); FLAT = re.compile(r'(^|, )0 0 0 (var|#)')
PILL = re.compile(r'(\.task\.cur|\.rb-task|\.wt-step\.cur|\.sb-tool\.on)$')   # the gold step you are on
LOOK = re.compile(r'(\.tu-chip|\.py-chip|\.tool\.done|\.(ok|pk-next|ms-btn)(\.[\w-]+)*:hover)$')   # the tutorial's pictures of toolbar buttons, and color changes while the mouse is over a button
# the last part of a selector that is a button; every one of these gets its corners from var(--br)
BTN = re.compile(r'(\.cc-go|\.tb-btn|\.tb-me|\.backtown|\.tp-btns button|\.back|\.tool|\.sd-btn|\.pk-close|\.pk-next|\.ok|\.ms-btn)$')
def fix(t):
    n = 0; names = set()
    def corners(m):
        nonlocal n
        sel, body = m[1], m[2]; name = ' '.join(re.sub(r'/\*.*?\*/', '', sel, flags=re.S).split())
        if 'var(--b3d)' not in body and not any(BTN.search(p.strip()) for p in name.split(',')): return m[0]
        new = re.sub(r'border-radius:\s*(?!var)[^;}]*', 'border-radius: var(--br)', body)
        if new != body: n += 1; names.add(name[:60])
        return sel + '{' + new + '}'
    def rule(m):
        nonlocal n
        sel, body = m[1], m[2]; name = ' '.join(re.sub(r'/\*.*?\*/', '', sel, flags=re.S).split())
        s = re.search(r'box-shadow:\s*([^;]*)', body)
        if not s or 'var(--b3d)' in body or 'inset' in s[1] or '\\' in body: return m[0]
        if not RAISED.search(s[1]) and not (':active' in name and FLAT.search(s[1])): return m[0]
        parts = [p for p in name.split(',') if not SKIP.search(p.replace('.tb-card', ''))]
        if not parts: return m[0]
        n += 1; names.add(name[:60])
        return sel + '{' + body[:s.start(1)] + 'var(--b3d), ' + body[s.start(1):] + '}'
    blobs = []   # picture data and other very long lines are set aside first, so this stays quick
    t = re.sub(r'[A-Za-z0-9+/=]{400,}', lambda m: (blobs.append(m[0]), f'\x00{len(blobs) - 1}\x00')[1], t)
    t = ''.join(re.sub(r'([^{}`;]{1,400})\{([^{}`]*box-shadow:[^{}`]*)\}', rule, part) if 'box-shadow' in part else part for part in re.split(r'(</?style[^>]*>|`)', t))
    t = re.sub(r'([^{}`;]{1,400})\{([^{}`]*border-radius:[^{}`]*)\}', corners, t)
    def shine(m):
        nonlocal n
        sel, body = m[1], m[2]; name = ' '.join(re.sub(r'/\*.*?\*/', '', sel, flags=re.S).split()); last = [p.strip() for p in name.split(',')]
        pill = any(PILL.search(p) for p in last)
        if not (pill or 'var(--b3d)' in body or any(LOOK.search(p) for p in last)) or '--shine' in body: return m[0]
        new = re.sub(r'background(-color)?:\s*(?!none|#fff\b|#ffffff|transparent|linear|url)(?=[#v])', 'background: var(--shine%s), ' % ('pill' if pill else ''), body, count=1)
        if new != body: n += 1; names.add(name[:60])
        return sel + '{' + new + '}'
    t = re.sub(r'([^{}`;]{1,400})\{([^{}`]*background[^{}`]*)\}', shine, t)
    return re.sub('\x00(\\d+)\x00', lambda m: blobs[int(m[1])], t), n, names
if __name__ == '__main__':
    files = [f for f in glob.glob('*.html') + glob.glob('tools/*.html') + glob.glob('*/*.html') + glob.glob('*/game-parts.txt') + glob.glob('*/build.py') if 'old versions' not in f]
    for f in sorted(set(files)):
        t = open(f).read(); u, n, names = fix(t)
        if n: open(f, 'w').write(u)
        print(f, n)
