"""Run before each publish: python3 tools/sizecheck.py
Lists every game file that goes online, its size, and how much room is left.
GitHub warns at 50 MB per file and refuses 100 MB; we keep each game under 40 MB."""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 40
files = subprocess.run(['git', 'ls-files', '-z', '*.html'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0')[:-1]
total = 0
for f in sorted(files):
    mb = os.path.getsize(os.path.join(ROOT, f)) / 1e6; total += mb
    flag = 'TOO BIG: move its pictures to a folder' if mb > LIMIT else 'getting close' if mb > LIMIT * 0.8 else 'ok'
    print('%-28s %6.1f MB  %s' % (f, mb, flag))
print('%-28s %6.1f MB of about 1000 MB for the whole site' % ('all games', total))
