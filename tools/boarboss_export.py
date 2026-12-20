"""The Boar boss's pictures, ready for the game (owner passed every look Dec 20). Writes js/data/boarboss8.js (numbers
and letters only, no logic), taken straight from the draft tools so the game draws exactly what was reviewed:
  tools/dir_boarboss.py views()          stand, 8 directions
  tools/dir_boarboss_walk.py WALK        walk (4 beats)
  tools/dir_boarboss_charge.py           WIND (2), RUN (4), SKID (3), OPEN (2), STUN_HIT (1), STUN (4)
  tools/boar_boss_looks.py anims()       the side idle (7 frames), 'e' and 'w' only
He is one-sided (big tusk on his right): the left-facing views w / sw / nw are their own pictures (the tools draw his left
flank and mirror it), so all 8 directions are stored; the game never flips him.
Not in index.html yet and no fight code: this only gets the pictures ready (card BOAR1).

ANCHOR RULE (so the body never jumps between poses): every frame of a direction is drawn in that direction's own model
coordinates, so one origin per direction holds for all its poses:
  x 0 = the left edge of that direction's STANDING picture (outline included);
  y 0 = the ground row = the stand's last row (the black outline under the hooves, model row GROUND + 1).
  Up is negative y. Dust and furrows may sit left of x 0 / below y 0 (they lie on nearer ground).
  Put the direction's origin on the boss's feet point and draw every pose there: nothing slides.

Stored:
  pal   {letter: colour}, one for every pose ('.' = empty)
  ms    frame times as reviewed: walk 170 a beat, wind 250, run 90, skid [90, 90, 120] then its last frame held
        skidHold 300 (then open), open 300, stunHit 160 (the entry frame) then stun 300, idle [7 times]
  v     {dir: {stand, box, walk[4], wind[2], run[4], skid[3], open[2], stunhit[1], stun[4] (+ idle[7] on 'e' / 'w')}}
        stand = rows (top to bottom; its last row is y 0, its first col x 0)
        box   = [x, y, w, h] one canvas that holds every pose of this direction (from the origin)
        every pose = patches over the stand: [y, x, letters] = from (x, y) to the right, the letters ('.' wipes a
        pixel); rows the pose shares with the stand are not stored. Lay the patches on the stand inside box.
python3 tools/boarboss_export.py            write + self-check
python3 tools/boarboss_export.py --proof    also redraw frames from the JS file back to PNG (/tmp/boarboss_proof) and
                                            compare them pixel for pixel with the tools' own pictures
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boar_boss_looks as B          # noqa: E402
import dir_boarboss as D             # noqa: E402
import dir_boarboss_walk as W        # noqa: E402
import dir_boarboss_charge as C      # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'boarboss8.js')
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
G = D.GROUND + 1                     # model row of the ground row (the hoof outline)
IDLE_MS = [ms for p, ms in B.anims()[0]]


def colour(c):
    return C.PAL.get(c) or C.FX.get(c)          # the tools' own lookup order (dir_boarboss_charge.img)


def idle_frames():
    """The passed side idle (boar_boss_looks.anims), on the same model as the side stand; 'w' = his left flank mirrored
    on the standing axis, the same rule as every other W pose (dir_boarboss_charge._AXL)."""
    poses = [p for p, ms in B.anims()[0]]
    return {'e': [C.side_frame(p) for p in poses], 'w': [C.side_frame(p, 'L').mirror(C._AXL) for p in poses]}


def sources():
    """dir -> {pose name: [pixel dicts]} straight from the tools."""
    st = D.views(); idle = idle_frames()
    out = {}
    for d in DIRS:
        out[d] = {'stand': [st[d].px], 'walk': [f.px for f in W.WALK[d]], 'wind': [f.px for f in C.WIND[d]],
                  'run': [f.px for f in C.RUN[d]], 'skid': [f.px for f in C.SKID[d]], 'open': [f.px for f in C.OPEN[d]],
                  'stunhit': [f.px for f in C.STUN_HIT[d]], 'stun': [f.px for f in C.STUN[d]]}
        if d in idle: out[d]['idle'] = [f.px for f in idle[d]]
    return out


COUNTS = {'stand': 1, 'walk': 4, 'wind': 2, 'run': 4, 'skid': 3, 'open': 2, 'stunhit': 1, 'stun': 4, 'idle': 7}


def to_origin(px, x0):
    return {(x - x0, y - G): c for (x, y), c in px.items()}


def patches(base, frame):
    """[y, x, letters] that turn base into frame (both {(x, y): letter} from the origin)."""
    out = []
    for y in sorted({y for x, y in base} | {y for x, y in frame}):
        xs = [x for x in {x for x, yy in base if yy == y} | {x for x, yy in frame if yy == y}
              if base.get((x, y)) != frame.get((x, y))]
        if not xs: continue
        a, b = min(xs), max(xs)
        out.append([y, a, ''.join(frame.get((x, y), '.') for x in range(a, b + 1))])
    return out


def build():
    S = sources()
    pal, V, report = {}, {}, {}
    for d in DIRS:
        st = S[d]['stand'][0]
        x0 = min(x for x, y in st)
        assert max(y for x, y in st) == G, (d, 'the stand must end on the ground row', max(y for x, y in st))
        base = to_origin(st, x0)
        allf = [to_origin(f, x0) for k in S[d] for f in S[d][k]]
        X0 = min(x for f in allf for x, y in f); X1 = max(x for f in allf for x, y in f)
        Y0 = min(y for f in allf for x, y in f); Y1 = max(y for f in allf for x, y in f)
        sw = max(x for x, y in base) + 1; sh = -min(y for x, y in base) + 1
        rows = [''.join(base.get((x, y), '.') for x in range(sw)) for y in range(-sh + 1, 1)]
        v = {'stand': rows, 'box': [X0, Y0, X1 - X0 + 1, Y1 - Y0 + 1]}
        for k, frs in S[d].items():
            if k == 'stand': continue
            v[k] = [patches(base, to_origin(f, x0)) for f in frs]
        for f in allf:
            for c in f.values(): pal[c] = colour(c)
        V[d] = v
        report[d] = (sw, sh, v['box'])
    assert all(pal.values()), [c for c, v in pal.items() if not v]
    return {'pal': dict(sorted(pal.items())),
            'ms': {'walk': W.BEAT, 'wind': C.WIND_MS, 'run': C.RUN_MS, 'skid': list(C.SKID_MS), 'skidHold': C.SKID_HOLD_MS,
                   'open': C.OPEN_MS, 'stunHit': C.STUN_HIT_MS, 'stun': C.STUN_MS, 'idle': IDLE_MS},
            'v': V}, S, report


def decode(v, k, i):
    """The game's job in Python: the stand with pose k frame i's patches laid on it -> {(x, y): letter} from the origin."""
    rows = v['stand']; px = {}
    for r, line in enumerate(rows):
        for x, c in enumerate(line):
            if c != '.': px[(x, r - len(rows) + 1)] = c
    if k == 'stand': return px
    for y, x, t in v[k][i]:
        for j, c in enumerate(t):
            if c == '.': px.pop((x + j, y), None)
            else: px[(x + j, y)] = c
    return px


def self_check(M, S):
    for d in DIRS:
        assert d in M['v'], 'missing direction ' + d
        v = M['v'][d]
        for k, n in COUNTS.items():
            if k == 'idle' and d not in ('e', 'w'): continue
            got = 1 if k == 'stand' else len(v[k])
            assert got == n, (d, k, got, n)
        x0 = min(x for x, y in S[d]['stand'][0])
        for k in S[d]:
            for i, f in enumerate(S[d][k]):
                # the ground row matches: every pose shares its direction's model rows, so a hoof that is down sits on
                # y -1 (fill; outline y 0) and none ever sinks below it. Only gallop / step frames whose lowest hoof
                # is the lifted one (the tools' own note) bottom out higher; drawn at the same origin, so no jump.
                # The spike tips never go above the standing row (dir_boarboss TOP).
                dec = decode(v, k, i)
                g = to_origin(f, x0)
                hooves = [y for (x, y), c in g.items() if y <= 0 and c == 'h']
                assert hooves and max(hooves) <= -1, (d, k, i, 'hoof below the ground row', max(hooves) if hooves else None)
                if k in ('stand', 'skid', 'open', 'stunhit', 'stun', 'idle'):
                    assert max(hooves) == -1, (d, k, i, 'planted pose off the ground row', max(hooves))
                assert min(y for (x, y), c in g.items() if c in 'gGzZ') >= D.TOP - G, (d, k, i, 'spike above the stand')
                assert dec == to_origin(f, x0), (d, k, i, 'decode differs from the tool')
                bx, by, bw, bh = v['box']
                assert all(bx <= x < bx + bw and by <= y < by + bh for x, y in dec), (d, k, i, 'outside box')


def proof(path_js, S):
    """Read the written JS file back, redraw frames to PNG and compare them pixel for pixel with the tools' pictures."""
    from PIL import Image
    txt = open(path_js).read()
    M = json.loads(txt[txt.index('BOARBOSS8=') + 10:txt.rindex(';')])
    out = '/tmp/boarboss_proof'; os.makedirs(out, exist_ok=True)

    def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

    def png(px, box, lookup):
        bx, by, bw, bh = box
        im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        for (x, y), c in px.items(): im.putpixel((x - bx, y - by), rgb(lookup(c)))
        return im
    n = bad = 0
    for d in DIRS:
        v = M['v'][d]; x0 = min(x for x, y in S[d]['stand'][0])
        for k in S[d]:
            for i, f in enumerate(S[d][k]):
                a = png(decode(v, k, i), v['box'], lambda c: M['pal'][c])           # from the JS file
                b = png(to_origin(f, x0), v['box'], colour)                         # the tool's own picture
                same = a.tobytes() == b.tobytes(); n += 1; bad += not same
                if (d, i) in (('w', 0), ('sw', 1), ('e', 2), ('n', 0), ('se', 2)) or not same:
                    a.resize((a.width * 4, a.height * 4), Image.NEAREST).save(f'{out}/{d}_{k}{i}_js.png')
                    b.resize((b.width * 4, b.height * 4), Image.NEAREST).save(f'{out}/{d}_{k}{i}_tool.png')
    print('proof: %d frames redrawn from %s, %d differ from the tools (PNGs in %s)' % (n, os.path.relpath(path_js), bad, out))
    return bad == 0


def main():
    M, S, report = build()
    self_check(M, S)
    s = json.dumps(M, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write("// The Boar boss in 8 directions: stand, walk, wind-up, run, skid, open, stun hit, stun, side idle (numbers only;\n"
                 "// written by tools/boarboss_export.py from the passed draft tools). x 0 = the stand's left edge, y 0 = the ground row.\n"
                 "'use strict';\nconst BOARBOSS8=" + s + ";\n")
    print('wrote', os.path.relpath(OUT), os.path.getsize(OUT), 'bytes; colours', len(M['pal']))
    for d in DIRS:
        sw, sh, box = report[d]
        print('  %-2s stand %dx%d  box %s  %d bytes' % (d, sw, sh, box, len(json.dumps(M['v'][d], separators=(',', ':')))))
    print('self-check ok: 8 directions, every pose present, hooves never below the ground row (planted poses on it), spikes never above the stand, decode = tools')
    if '--proof' in sys.argv[1:] and not proof(OUT, S): sys.exit(1)


if __name__ == '__main__':
    main()
