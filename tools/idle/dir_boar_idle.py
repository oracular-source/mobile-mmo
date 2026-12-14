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

Card ID2 (Dec 14, owner: the ear motion doesn't read; tail is good): `--ear-takes` writes take A (bold ear flick:
whole ear swings 2 px back over the last bristle (100 ms), then springs up 3 px tall, tip 1 px forward (130 ms), dark ear
colour against the light bristles) to
tools/idle/boar_ear_a/boar_d8.json and take B (no ear motion, tail only) to tools/idle/boar_ear_b/boar_d8.json.

Card ID3 (Dec 14, owner: ear motion dropped for good, take B's tail-only loop ships; try a small snout like the rat's
take A): `--snout-takes` keeps take B's tail flicks exactly and adds a snout twitch on the old ear beats (4 = 120 ms,
rest 5 = 100 ms, 6 = 130 ms: twice). Only the nose disc moves: column 30 (pink disc rows 9-11 with outline caps at
rows 8 and 12) and its outline column 31; head, tusks, eye, body never move.
  s1: the nose disc and its outline lift 1 px (snout tip tips up, like the rat's take A) -> tools/idle/boar_snout_s1/
  s2: the nose disc and its outline push 1 px down toward the ground (snuffling)       -> tools/idle/boar_snout_s2/

Card ID2 final (Dec 14, owner 15:03: the snout motion doesn't read; "maybe just make it blink and spin its tail and
just call it good"): `--final` drops the snout and ear, keeps the body still and plays its own beat list (FINAL):
  blink   : the one red eye pixel (23,8) closes to a dark 'd' lid line for one short beat, then opens.
  twirl   : the curled tail tip goes round like a pig's tail, 4 quick beats: hangs down (1,9) -> flicks straight back
            (tip folds away, (1,8) closes to outline) -> flips up (1,6) -> curls forward over the rump (2,6) -> rests
            curled down again at (1,8). All inside x 0-2, rows 5-10; legs, feet and head never move (eye aside).
  -> tools/idle/boar_final/boar_d8.json and docs/media/clips/v0.439-id4-boar-final(-full).gif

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
    # Card ID2 take A (owner Dec 14: the 1 px ear moves didn't read): a bold flick of the whole ear in dark 'h'.
    # ear_back: tip swings 2 px back (and 1 up), laid over the last bristle: dark ear against the light bristle.
    'ear_back': {(21, 3): ('h', 'h'), (20, 3): ('T', 'h'), (20, 2): ('T', 'h'), (19, 2): ('k', 'h'),
                 (19, 1): ('.', 'k'), (20, 1): ('k', 'k'), (21, 2): ('k', 'k'), (18, 1): ('k', 'k')},
    # ear_upfwd: the ear springs up as a tall 2-px-wide flap (dark 'h' back edge, brown 'a' inside), tip 1 px forward at
    # (22,1), clear of the bristles, so the head's outline changes (a silhouette change is what reads at real size).
    'ear_upfwd': {(21, 3): ('h', 'h'), (22, 3): ('k', 'a'), (21, 2): ('k', 'h'), (22, 2): ('.', 'a'), (22, 1): ('.', 'h'),
                  (22, 0): ('.', 'k'), (21, 1): ('.', 'k'), (23, 1): ('.', 'k'), (23, 2): ('.', 'k'), (23, 3): ('.', 'k')},
    # Card ID3 snout takes (no ear motion): the 2 front columns shift 1 px up (s1) or down (s2) as one piece.
    'snout_up': {(30, 7): ('.', 'k'), (30, 8): ('k', 'p'), (30, 11): ('p', 'k'), (30, 12): ('k', '.'),
                 (31, 8): ('.', 'k'), (31, 11): ('k', '.')},
    'snout_down': {(30, 8): ('k', '.'), (30, 9): ('p', 'k'), (30, 12): ('k', 'p'), (30, 13): ('.', 'k'),
                   (31, 9): ('k', '.'), (31, 12): ('.', 'k')},
    # Card ID2 final: tail twirl extras and the blink.
    'tw_back': {(1, 8): ('h', 'k'), (0, 8): ('k', '.'), (1, 9): ('k', '.')},
    'tw_fwd': {(2, 6): ('k', 'h'), (2, 5): ('.', 'k'),
               (1, 8): ('h', 'k'), (0, 8): ('k', '.'), (1, 9): ('k', '.')},
    'blink': {(23, 8): ('e', 'd')},
}
TWIRL = [('tail_down', 90), ('tw_back', 90), ('tail_up', 90), ('tw_fwd', 90)]
FINAL = ([(None, 500)] + TWIRL + [(None, 600), ('blink', 120), (None, 700)]
         + [(m, 80) for m, _ in TWIRL] + [(None, 450), ('blink', 100), (None, 90), ('blink', 100), (None, 500)])
SNOUT = {'s1': 'snout_up', 's2': 'snout_down'}
SNOUT_BEATS = (4, 6)  # the old ear slots: twitch 120 ms, rest 100 ms, twitch 130 ms
# EAR: None = approved v0.428 loop; 'a' = bold flick (back 2 px, then up/forward); 'b' = no ear motion (tail only)
EAR_A = {4: None, 5: 'ear_back', 6: 'ear_upfwd'}  # beat index -> move: rest 120, ear back 100, ear up/forward 130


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


def main(ear=None, outdir=None, snout=None, final=False):
    stand, pal = load_stand()
    old = json.load(open(os.path.join(HERE, 'boar.json')))
    moves = [classify(old['frames'][0], f) for f in old['frames']]
    ms = list(old['ms'])
    if final:
        moves = [m for m, _ in FINAL]; ms = [t for _, t in FINAL]
    if ear == 'a':
        moves = [EAR_A.get(i, m) for i, m in enumerate(moves)]
    if ear == 'b':
        moves = [None if m and m.startswith('ear') else m for m in moves]
    if snout:  # start from take B (tail only), add the snout twitch on the old ear beats
        moves = [None if m and m.startswith('ear') else m for m in moves]
        moves = [SNOUT[snout] if i in SNOUT_BEATS else m for i, m in enumerate(moves)]
    frames = [frame(stand, m) for m in moves]
    assert frames[0] == stand
    for f in frames:
        assert len(f) == len(stand) and all(len(r) == len(stand[0]) for r in f)
        assert set(''.join(f)) <= set(pal) | {'.'}
        for y in range(11, len(stand)):  # legs and feet never move (snout tip columns 30-31 aside)
            assert f[y][:30] == stand[y][:30] and (snout or f[y] == stand[y])
        for y in range(len(stand)):  # head (x>=25) never moves; a snout take may move only its 2 tip columns
            if final:  # only the tail (x 0-4) and the eye pixel (23,8) may ever change
                assert all(f[y][x] == stand[y][x] for x in range(5, len(stand[0])) if (x, y) != (23, 8)), ('moved', y)
            assert f[y][25:30] == stand[y][25:30] if snout else f[y][25:] == stand[y][25:]
        assert f[14:] == stand[14:], 'feet moved'
        for y in range(len(stand)):  # outline never breaks: no coloured pixel touches empty space
            for x in range(len(stand[0])):
                if f[y][x] not in '.k':
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        X, Y = x + dx, y + dy
                        assert not (0 <= X < len(stand[0]) and 0 <= Y < len(stand)) or f[Y][X] != '.', ('open', x, y)
    if outdir:
        os.makedirs(os.path.join(HERE, outdir), exist_ok=True)
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, outdir, 'boar_d8.json'), 'w'))
        return frames, ms, stand, pal
    json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, 'boar_d8.json'), 'w'))
    for i, (m, t) in enumerate(zip(moves, ms)):
        print(i, t, m or '-')
    print('clip:', save_clip('v0.428-id1-boar', frames, pal, ms, scale=6, today=stand, today_pal=pal))


if __name__ == '__main__':
    if '--final' in sys.argv:  # card ID2 final: blink + tail twirl -> tools/idle/boar_final/boar_d8.json
        frames, ms, stand, pal = main(outdir='boar_final', final=True)
        print(ms, sum(ms))
        print('clip:', save_clip('v0.439-id4-boar-final-full', frames, pal, ms, scale=6, today=stand, today_pal=pal))
        print('clip:', save_clip('v0.439-id4-boar-final', frames, pal, ms, scale=10))
    elif '--snout-takes' in sys.argv:  # card ID3: tools/idle/boar_snout_s1/ and boar_snout_s2/boar_d8.json
        main(None, 'boar_snout_s1', 's1'); main(None, 'boar_snout_s2', 's2'); print('ok snout takes')
    elif '--ear-takes' in sys.argv:  # card ID2: tools/idle/boar_ear_a/ and boar_ear_b/boar_d8.json
        main('a', 'boar_ear_a'); main('b', 'boar_ear_b'); print('ok ear takes')
    else:
        main()
