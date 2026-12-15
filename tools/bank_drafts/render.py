"""Bank drafts (TB1 bank redraw, owner Dec 14 19:00): render one take of the bank in the real game, in a scratch copy.
A take is a file holding the whole `if(k==='bank'){ ... return true}` block of drawTownProp (same variables: g, R, o, X, Y,
W, H, B, shadow, AP, ah, townRoof). The bank is 5x3 tiles (80 x 48 px footprint); objImg gives 96 px of room above it.
Run from the repo root:  python3 tools/bank_drafts/render.py tools/bank_drafts/take_a.js out/bank/a
Writes <out>_x4.png (close-up, 4x) and <out>_town.png (the bank in its corner of the square, 3x). Prints JS errors."""
import os, sys, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
take, out = sys.argv[1], sys.argv[2]
name = os.path.splitext(os.path.basename(take))[0]
scratch = '/tmp/bank_scratch_' + name
if os.path.exists(scratch): shutil.rmtree(scratch)
shutil.copytree(ROOT, scratch, ignore=shutil.ignore_patterns('.git', 'out', 'docs'))
p = os.path.join(scratch, 'js/area.js'); L = open(p).read().split('\n')
a = next(i for i, l in enumerate(L) if l.startswith("  if(k==='bank'){"))
b = next(i for i, l in enumerate(L) if l.startswith("  if(k==='wizard_tower'){"))
L[a:b] = open(take).read().rstrip('\n').split('\n')
open(p, 'w').write('\n'.join(L))
pc = os.path.join(scratch, 'tools/prop_crop.py'); src = open(pc).read(); open(pc, 'w').write(src.replace("'width': 900, 'height': 900", "'width': 1800, 'height': 1800"))  # see the whole building
rj = os.path.join(scratch, 'js/render.js'); src = open(rj).read(); open(rj, 'w').write(src.replace('ZOOM_MAX=210', 'ZOOM_MAX=600'))  # scratch only: a wider view
env = dict(os.environ, CHROME=os.environ.get('CHROME', '/usr/bin/google-chrome'))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
for box, sc, suf, hero in (('20,6,28,16', 4, '_x4', '24,19'), ('13,5,32,19', 3, '_town', '22.5,21')):
    r = subprocess.run([sys.executable, os.path.join(scratch, 'tools/prop_crop.py'), 'town1', os.path.abspath(out) + suf, box,
                        '--hero', hero, '--scale', str(sc)], cwd=scratch, env=env, capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-400:])
