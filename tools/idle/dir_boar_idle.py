"""Card ID1 (boar part): the thornback boar's owner-approved idle loop (ears + tail only, Dec 13; tools/idle/boar.json,
drawn on the OLD side picture) ported onto the new 8-direction side stand, MOB_DIRS.boar.v.e.stand (32x17, faces right).
Same 25 beats and the same ms as the old loop. Each old frame is classified by its pixel diff against old frame 0
(tail up / tail down / ear up / ear forward / still) and the matching motion is drawn on the new stand.
Head, body, bristles, legs and feet never move (docs/area-rules.md, "Idle motion while standing still").

Where the parts sit on the new stand:
  ear  = the dark flap behind the bristles, tip at (21,3), front edge (22,3)-(23,4)-(24,5).
  tail = the strip at the rump, row 7 x1-4, tip curling down at (1,8).
Motions (all 1 px):
  ear up   : tip pricks up 1 px  -> (21,2) ear, new outline (21,1),(22,2)
  ear fwd  : front edge flops forward 1 px at row 4 -> (23,4) ear, outline (23,3),(24,4)
  tail up  : the curled tip flips up above the tail line -> tip (1,6), outline (1,5),(0,6); old tip spot (1,8) closes to outline
  tail down: the curled tip hangs 1 px lower -> tip (1,9), outline (0,9),(1,10)

Run from the repo root: python3 tools/idle/dir_boar_idle.py
  -> tools/idle/boar_d8.json and docs/media/clips/v0.428-id1-boar.gif"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from clip import save_clip

OLD_MOVES = {  # old loop's diffs against its frame 0 (tools/idle/boar.json)
    'tail_up': {(0, 5): 'k', (0, 6): 'k'},
    'tail_down': {(0, 9): 'k', (0, 10): 'k'},
    'ear_up': {(21, 3): 'k', (21, 4): 'd'},
    'ear_fwd': {(22, 3): 'k', (22, 4): 'd', (23, 4): 'k'},
}
NEW_MOVES = {  # same motions on the new stand: (x, y): (expected today, new)
    'ear_up': {(21, 2): ('k', 'h'), (21, 1): ('.', 'k'), (22, 2): ('.', 'k')},
    'ear_fwd': {(23, 4): ('k', 'h'), (23, 3): ('.', 'k'), (24, 4): ('.', 'k')},
    'tail_up': {(1, 6): ('k', 'h'), (1, 5): ('.', 'k'), (0, 6): ('.', 'k'),
                (1, 8): ('h', 'k'), (0, 8): ('k', '.'), (1, 9): ('k', '.')},
    'tail_down': {(1, 9): ('k', 'h'), (0, 9): ('.', 'k'), (1, 10): ('.', 'k')},
}


def load_stand():
    js = os.path.join(ROOT, 'js', 'data', 'mob_dirs.js')
    out = subprocess.check_output(['node', '-e',
        "const s=require('fs').readFileSync(process.argv[1],'utf8');"
        "const M=new Function(s+';return MOB_DIRS;')();"
        "process.stdout.write(JSON.stringify({stand:M.boar.v.e.stand,pal:M.boar.pal}))", js])
    d = json.loads(out)
    return d['stand'], d['pal']


def classify(old0, f):
    diff = {(x, y): ch for y, r in enumerate(f) for x, ch in enumerate(r) if ch != old0[y][x]}
    if not diff:
        return None
    for k, m in OLD_MOVES.items():
        if diff == m:
            return k
    raise SystemExit('unknown old beat: %r' % diff)


def frame(stand, move):
    g = [list(r) for r in stand]
    if move:
        for (x, y), (was, now) in NEW_MOVES[move].items():
            assert g[y][x] == was, (move, x, y, g[y][x])
            g[y][x] = now
    return [''.join(r) for r in g]


def main():
    stand, pal = load_stand()
    old = json.load(open(os.path.join(HERE, 'boar.json')))
    moves = [classify(old['frames'][0], f) for f in old['frames']]
    frames = [frame(stand, m) for m in moves]
    ms = list(old['ms'])
    assert frames[0] == stand
    for f in frames:
        assert len(f) == len(stand) and all(len(r) == len(stand[0]) for r in f)
        assert set(''.join(f)) <= set(pal) | {'.'}
        for y in range(11, len(stand)):  # legs and feet never move
            assert f[y] == stand[y]
        for y in range(len(stand)):  # head (x>=25) never moves
            assert f[y][25:] == stand[y][25:]
    json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, 'boar_d8.json'), 'w'))
    for i, (m, t) in enumerate(zip(moves, ms)):
        print(i, t, m or '-')
    print('clip:', save_clip('v0.428-id1-boar', frames, pal, ms, scale=6, today=stand, today_pal=pal))


if __name__ == '__main__':
    main()
