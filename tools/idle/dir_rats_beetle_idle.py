"""Card ID1: the owner-approved idle loops for the big tunnel rat (brat), the Pale Rat (palerat) and the Ironshell, ported
from the old side pictures (tools/idle/brat.json, palerat.json, ironshell.json; drawn by rats.py / boar_beetle.py) onto the
new 8-direction side stand MOB_DIRS[k].v.e.stand (js/data/mob_dirs.js). Same motions, same beats, same timings.
  Big rats (31x13, one drawing, two palettes): tail tip up 1 px / down 1 px, a double sniff (nose tip colour + one outline
  pixel up-forward), one quick ear-tip lean forward. The new ear is taller (rows 0-2, cols 21-26), so the flick moves the
  ear's top two rows 1 px forward; the old sniff's extra letter 'l' is not in the new palettes, so the nose tip changes to
  the palette's own S (Pale Rat: a lighter pink, as before) / P (big tunnel rat: no lighter pink in its palette).
  Ironshell (34x17): the new drawing is the old one with new letters (exact 1:1 letter map in frame 0), so every old frame
  is carried over through that map: shell breath (shell up 1 px), long feeler leans, short feeler flicks; pincers still.
Card ID2 (Dec 14, owner: the colour-flash sniff doesn't read): SNIFF switch, 'a' = snout tip lifts 1 px, 'b' = snout tip
  twitches 1 px back; `--sniff-takes` writes tools/idle/sniff_a|sniff_b/{brat,palerat}_d8.json (ear, tail unchanged).
Run: python3 tools/idle/dir_rats_beetle_idle.py  -> tools/idle/<key>_d8.json and docs/media/clips/v0.428-id1-<key>.gif"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from clip import save_clip


def load_dirs():
    js = ("const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
          "const i=s.indexOf('const MOB_DIRS=')+15;const t=s.slice(i);"
          "const M=eval('('+t.slice(0,t.lastIndexOf('}')+1)+')');"
          "const o={};for(const k of ['brat','palerat','ironshell'])o[k]={stand:M[k].v.e.stand,pal:M[k].pal};"
          "process.stdout.write(JSON.stringify(o))")
    return json.loads(subprocess.check_output(['node', '-e', js, os.path.join(ROOT, 'js', 'data', 'mob_dirs.js')]))


def grid(rows):
    return [list(r) for r in rows]


def done(g):
    return [''.join(r) for r in g]


def put(g, pts):
    for x, y, ch in pts:
        g[y][x] = ch


# ---------- big tunnel rat / Pale Rat (31x13) ----------
# Parts on the new stand: tail tip cols 0-1 rows 6-8 (same place and shape as the old picture, tail colour P);
# nose tip (29,6) 'p' with its outline (30,6); ear rows 0-2 cols 21-26 (tip 'kk' at (23,0),(24,0)).
SNIFF = 'flash'  # 'flash' (approved v0.428 look), 'a' (snout tip lifts 1 px), 'b' (snout tip pulls back 1 px); card ID2


def brat_frame(base, tail=0, ear=0, sniff=0, nose='S', mode=None):
    mode = mode or SNIFF
    g = grid(base)
    if tail == 1:   # tail tip lifts 1 px (old: same pixels, old 'd' -> new 'P')
        put(g, [(1, 5, 'k'), (0, 6, 'k'), (1, 6, 'P'), (0, 7, '.'), (1, 7, 'k'), (1, 8, '.')])
    if tail == -1:  # tail tip dips 1 px
        put(g, [(1, 6, '.'), (0, 7, '.'), (1, 7, 'k'), (0, 8, 'k'), (1, 8, 'P'), (1, 9, 'k')])
    if ear:         # ear's top leans 1 px forward (quick flick); the ear's base row stays put
        put(g, [(23, 0, '.'), (25, 0, 'k'),
                (22, 1, '.'), (23, 1, 'k'), (24, 1, 'p'), (25, 1, 'p'), (26, 1, 'k')])
    if sniff and mode == 'flash':  # small sniff: nose tip changes colour and its outline nudges 1 px (up-forward)
        put(g, [(29, 6, nose), (30, 5, 'k')])
    if sniff and mode == 'a':  # ID2 take A: the last 2 columns of the snout (nose + outline) lift 1 px; no colour change
        put(g, [(29, 4, 'k'), (29, 5, 'p'), (30, 5, 'k'), (29, 6, 'k'), (30, 6, '.')])
    if sniff and mode == 'b':  # ID2 take B: the nose tip twitches 1 px back into the snout (the stand's nose already
        # touches the picture's right edge, so it can't poke further forward; back-and-out reads as the same twitch)
        put(g, [(28, 6, 'p'), (29, 6, 'k'), (30, 6, '.')])
    return done(g)


BRAT_SEQ = [(0, 0, 0, 400), (1, 0, 0, 350), (0, 0, 0, 300), (0, 0, 1, 90), (0, 0, 0, 90), (0, 0, 1, 90),
            (0, 0, 0, 350), (-1, 0, 0, 350), (0, 0, 0, 250), (0, 1, 0, 120), (0, 0, 0, 300)]  # = old brat/palerat loop
NOSE = {'brat': 'P', 'palerat': 'S'}


# ---------- Ironshell (34x17) ----------
def ironshell(stand):
    old = json.load(open(os.path.join(HERE, 'ironshell.json')))
    m = {}
    for y, r in enumerate(old['frames'][0]):
        for x, ch in enumerate(r):
            m.setdefault(ch, set()).add(stand[y][x])
    assert all(len(v) == 1 for v in m.values()), ('letter map not 1:1', m)
    m = {k: v.pop() for k, v in m.items()}
    frames = [[''.join(m[ch] for ch in r) for r in f] for f in old['frames']]
    return frames, old['ms']


def check(key, frames, ms, stand, pal):
    H, W = len(stand), len(stand[0])
    assert frames[0] == stand, (key, 'frame 0 != stand')
    assert len(frames) == len(ms)
    for f in frames:
        assert len(f) == H and all(len(r) == W for r in f), (key, 'size')
        assert set(''.join(f)) <= set(pal) | {'.'}, (key, 'letter', set(''.join(f)) - set(pal))
        # outline never breaks: no coloured pixel touches empty space
        for y in range(H):
            for x in range(W):
                if f[y][x] not in '.k':
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        X, Y = x + dx, y + dy
                        assert not (0 <= X < W and 0 <= Y < H) or f[Y][X] != '.', (key, 'open outline', x, y)
        # feet never move: the bottom 3 rows match the stand
        assert f[-3:] == stand[-3:], (key, 'feet moved')


def sniff_takes():
    """Card ID2: write tools/idle/sniff_<a|b>/{brat,palerat}_d8.json (same loop, only the sniff beats differ)."""
    D = load_dirs(); res = {}
    for mode in ('a', 'b'):
        os.makedirs(os.path.join(HERE, 'sniff_' + mode), exist_ok=True)
        for key in ('brat', 'palerat'):
            st, pal = D[key]['stand'], D[key]['pal']
            frames = [brat_frame(st, t, e, s, NOSE[key], mode) for t, e, s, _ in BRAT_SEQ]
            ms = [m for *_, m in BRAT_SEQ]
            check(key, frames, ms, st, pal)
            json.dump({'frames': frames, 'ms': ms, 'pal': dict(pal)},
                      open(os.path.join(HERE, 'sniff_' + mode, key + '_d8.json'), 'w'), indent=1)
            res[(mode, key)] = (frames, ms, st, pal)
    return res


def main():
    D = load_dirs()
    out = {}
    for key in ('brat', 'palerat'):
        st, pal = D[key]['stand'], D[key]['pal']
        frames = [brat_frame(st, t, e, s, NOSE[key]) for t, e, s, _ in BRAT_SEQ]
        out[key] = (frames, [m for *_, m in BRAT_SEQ], st, pal)
    st, pal = D['ironshell']['stand'], D['ironshell']['pal']
    fr, ms = ironshell(st)
    out['ironshell'] = (fr, ms, st, pal)
    for key, (frames, ms, st, pal) in out.items():
        check(key, frames, ms, st, pal)
        json.dump({'frames': frames, 'ms': ms, 'pal': dict(pal)}, open(os.path.join(HERE, key + '_d8.json'), 'w'), indent=1)
        print(save_clip('v0.428-id1-' + key, frames, pal, ms, scale=6, today=st, today_pal=pal))
    return out


if __name__ == '__main__':
    if '--sniff-takes' in sys.argv:
        sniff_takes(); print('ok sniff takes')
    else:
        main()
