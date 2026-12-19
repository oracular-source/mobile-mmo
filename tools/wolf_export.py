"""Writes js/data/mob_dirs.js: the owner-approved 8-direction art, taken straight from the draft tools so the game draws
exactly what was reviewed. Wolves (pilot round 4 + the W5 teeth fix): tools/dir_wolf3.py (the blight wolf 'wolf' and
Old Scar 'oldscar', plus his rend in 4 directions from tools/dir_rend.py) and tools/dir_greyfang3.py ('greyfang');
W5 (owner approved Dec 13, round 8): tools/dir_boar.py ('boar'), tools/dir_smallrats.py ('rat', 'trat', 'crat'),
tools/dir_bigrats.py ('brat', 'palerat', 'gnaw'; Gnawbone has his own left views AND left side bites 'w'),
tools/dir_beetles.py ('beetle', 'ironshell'); M8: tools/dir_skel.py ('skel', the crypt skeleton),
tools/dir_corpse.py ('dead', the shambling corpse), tools/dir_king.py ('boss1' head on, 'boss1h' headless), tools/dir_bride.py ('bride'). Each tool's own preview anchoring is turned into the game's ox / by.
Re-run after changing any of those tools: python3 tools/wolf_export.py

Output per game image key (the mob's def.img):
  pal: {letter: colour}
  t:   [wind, smear, hit, rec] seconds the drafts were reviewed at (the game plays the enemy timing pass, js/anim.js mobT)
  v:   walk views {dir: {stand: rows, walk: [rows x4]}} for 'e' (side, facing right), 'se', 'ne', 's' (front), 'n' (back);
       Old Scar also has his own left views 'w', 'sw', 'nw' (his blind eye is always his right eye). Every other view
       facing left is the right one mirrored.
  b:   bites {dir: {wind|smear|hit|rec: {rows, ox, by}}} for 'e', 's', 'n' (Gnawbone also 'w'). ox = where the bite's
       left edge sits against the standing picture's left edge (side bites share it, 'w' bites share the right edge;
       front/back bites are centred on the stand), by = rows the picture hangs below the ground row (dust or pincers
       under the feet; most are 0). So the body never jumps between the stand and the bite.
  v.<dir>.idle: [8 or 4 patches] his idle loop over the stand, ims = its milliseconds; v.<dir>.pop: [lift][beat] patches over
       the walk (the King keeps popping his head off as he strolls), lifts = which one each idle beat uses (-1 = plain walk).
       A patch = [[rows up from the ground row, left col, letters], ...] ('.' wipes a pixel): only what differs is stored.
  sh: shadow half width; keep: his casts and stuns stay in the 8 directions; skull, at: the headless King's held-up head
       (see dir_king.export)
  wh, far, c, ho: the ashcaller (dir_ashcaller.export): where his whirl rises (drawn in code), the views it's behind him, his cast per view
       {dir: {h: held frames, r: release frames}} as {rows, ox, by}, where his bolt leaves his hand [x, y from his feet]
  r, rt: Old Scar's rend {dir: [7 x {rows, ox, by}]} for 'e', 'w' (his own), 's', 'n', and its seconds per frame."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ns_wolves as W  # noqa: E402
import dir_wolf3 as DW  # noqa: E402
import dir_greyfang3 as DG  # noqa: E402
import dir_skel as DSk, dir_corpse as DCo, dir_king as DKi, dir_bride as DBd, dir_cult as DCu, dir_ashcaller as DAs  # noqa: E402
import dir_boar as DBo, dir_smallrats as DSr, dir_bigrats as DBr, dir_beetles as DBe, dir_rend as DR  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'mob_dirs.js')
KEYS = ('wind', 'smear', 'hit', 'rec')


def rows(g):
    return [r if isinstance(r, str) else ''.join(r) for r in g]


def check(f, what):
    assert f and all(len(r) == len(f[0]) for r in f), 'ragged frame: ' + what


def ground_by(src, mob, d, k, f):
    """How many rows of this bite frame hang below the ground row, from each draft tool's own preview anchoring."""
    if src is DBo: return DBo.BITE_GROUND[d][k]
    if src is DSr: return len(f) - 1 - DSr.FOOT[d][k]
    if src is DBe: return DBe.FRONT_PAD if d == 's' else 0
    if src is DBr: return DBr.SIDE_BY[mob][k] if d in ('e', 'w') else 0
    return 0


def check_pal(frames, pal, what):
    bad = {c for f in frames for r in f for c in r if c != '.' and c not in pal}
    assert not bad, '%s: no colour for %s' % (what, sorted(bad))


SOURCES = [('wolf', DW, W.PALS['wolf']), ('oldscar', DW, dict(W.PALS['oldscar'], **DR.REND_PAL)),
           ('greyfang', DG, W.PALS['greyfang']), ('boar', DBo, DBo.PALS['boar'])] + \
          [(m, DSr, DSr.PALS[m]) for m in DSr.MOBS] + [(m, DBr, DBr.PALS[m]) for m in DBr.MOBS] + \
          [(m, DBe, DBe.PALS[m]) for m in DBe.MOBS]


def patch(base, frame):
    """What turns base into frame: both the same width, feet on the same last row."""
    w = len(base[0]); assert all(len(r) == w for r in frame)
    out = []
    for up in range(max(len(base), len(frame))):
        a = base[-1 - up] if up < len(base) else '.' * w; b = frame[-1 - up] if up < len(frame) else '.' * w
        xs = [x for x in range(w) if a[x] != b[x]]
        if xs: out.append([up, xs[0], b[xs[0]:xs[-1] + 1]])
    return out


def two_legged(M, key, D, what):
    for d, v in D['v'].items():
        for f in [v['stand']] + v['walk']: check(f, what + d); check_pal([f], D['pal'], what + d)
    for d, fr in D['b'].items():
        for k in KEYS: check(fr[k]['rows'], '%s attack %s %s' % (what, d, k)); check_pal([fr[k]['rows']], D['pal'], what + ' attack ' + d)
    M[key] = D


def undead(M):
    # the shambling corpse: his sag as the idle, in every direction
    D = DCo.export(); L, R, g = DCo.OX - 6, DCo.OX + 22, DCo.OY + DCo.GROUND
    for d, v in D['v'].items(): v['idle'] = [patch(v['stand'], DCo.crop(c, L, R, g)) for c in DCo.idle(d)]
    D['ims'] = DCo.IDLE_MS; D['sh'] = 7; two_legged(M, 'dead', D, 'corpse ')
    # the Skeleton King with his head on: the head pop standing, and the same pop over each walking beat
    D = DKi.export(); g = DKi.OY + DKi.GROUND; a = DKi.OX + 12 - 15
    lifts = sorted({max(0.5, l) for l in DKi.LIFT[1:]})
    def cut(c):
        top = min(y for y, q in enumerate(c) if set(q) != {'.'}); return [''.join(q[a:a + 31]) for q in c[top:g + 1]]
    for d, v in D['v'].items():
        v['idle'] = [patch(v['stand'], f) for f in v['idle']]
        v['pop'] = [[patch(v['walk'][i], cut(DKi.hold(DKi.body(d, False, i, dy, pop=l), d, dy, DKi.CARRY))) for i, dy in enumerate((1, 0, 1, 0))] for l in lifts]
    D.update(ims=DKi.POP_MS, lifts=[-1] + [lifts.index(max(0.5, l)) for l in DKi.LIFT[1:]], sh=10, keep=1); two_legged(M, 'boss1', D, 'king ')
    D = DKi.export(True); D.update(sh=10, keep=1); two_legged(M, 'boss1h', D, 'headless king ')

    # the Weeping Bride (owner OK'd Dec 15): her sway in every direction; her wail has no view of its own, so it stays front on
    D = DBd.export(); L, R, g = DBd.OX, DBd.OX + DBd.BW, DBd.OY + DBd.GROUND
    for d, v in D['v'].items(): v['idle'] = [patch(v['stand'], DBd.crop(f, L, R, g)) for f in DBd.VIEWS[d]['idle']]
    D['ims'] = D.pop('ms'); D.pop('idle'); D['sh'] = 8; two_legged(M, 'bride', D, 'bride ')


def build():
    M = {}
    for mob, src, pal in SOURCES:
        pal = dict(pal)
        V = {}
        for d, v in src.VIEWS[mob].items():
            s = rows(v['stand']); w = [rows(f) for f in v['walk']]
            assert len(w) == 4, mob + d
            for i, f in enumerate([s] + w):
                check(f, '%s %s %d' % (mob, d, i))
                assert len(f[0]) == len(s[0]) and len(f) == len(s), 'walk frames must match the stand: %s %s' % (mob, d)
            check_pal([s] + w, pal, '%s %s' % (mob, d))
            V[d] = {'stand': s, 'walk': w}
        B = {}
        for d, fr in src.BITES[mob].items():
            sw = len(V[d]['stand'][0])
            col = max([sw] + [len(fr[k][0]) for k in KEYS])
            B[d] = {}
            for k in KEYS:
                f = rows(fr[k]); check(f, '%s bite %s %s' % (mob, d, k)); check_pal([f], pal, '%s bite %s %s' % (mob, d, k))
                # side bites anchored on the stand's left edge ('w': right edge); front / back bites centred in one column
                ox = 0 if d == 'e' else sw - len(f[0]) if d == 'w' else (col - len(f[0])) // 2 - (col - sw) // 2
                B[d][k] = {'rows': f, 'ox': ox, 'by': ground_by(src, mob, d, k, f)}
        t = src.BITE_T[mob] if isinstance(src.BITE_T, dict) else src.BITE_T
        M[mob] = {'pal': pal, 't': list(t), 'v': V, 'b': B}
    # Old Scar's rend in 4 directions: the shake ox on top of the bite's own placement (same rules as above)
    R = {}
    for d, fr in DR.RENDS['oldscar'].items():
        sw = len(M['oldscar']['v'][d]['stand'][0])
        R[d] = []
        for F in fr:
            f = rows(F['rows']); check(f, 'rend ' + d); check_pal([f], M['oldscar']['pal'], 'rend ' + d)
            base = 0 if d == 'e' else sw - len(f[0]) if d == 'w' else (max(sw, len(f[0])) - len(f[0])) // 2 - (max(sw, len(f[0])) - sw) // 2
            R[d].append({'rows': f, 'ox': base + F['ox'], 'by': F['by']})
    M['oldscar']['r'] = R; M['oldscar']['rt'] = list(DR.REND_T)
    # Two-legged monsters (M8, Dec 15): their tool already gives ox / by, and they have their own left views and swings (sword hand)
    M['skel'] = DSk.export()
    for d, v in M['skel']['v'].items():
        for f in [v['stand']] + v['walk']: check(f, 'skel ' + d); check_pal([f], M['skel']['pal'], 'skel ' + d); assert (len(f[0]), len(f)) == (len(v['stand'][0]), len(v['stand'])) or f is not v['stand']
    for d, fr in M['skel']['b'].items():
        for k in KEYS: check(fr[k]['rows'], 'skel swing %s %s' % (d, k)); check_pal([fr[k]['rows']], M['skel']['pal'], 'skel swing ' + d)
    undead(M)
    # The fen zealot (owner OK'd Dec 16): keep = a stun or sleep leaves him in the view he had; cult.js holds his death and portrait
    D = DCu.export(); D['sh'] = 7; D['keep'] = 1; D['ims'] = D.pop('ms'); two_legged(M, 'zealot', D, 'zealot ')
    # The ashcaller (owner OK'd round 2 Dec 18, ASH9): his whirl is drawn by the game (wh, far), his Ash Bolt cast in 8 views (c), the bolt from his hand (ho)
    D = DAs.export(); D['sh'] = 8; D['keep'] = 1; D['ims'] = D.pop('ms'); two_legged(M, 'ashcaller', D, 'ashcaller ')
    for d, q in D['c'].items():
        for f in q['h'] + q['r']: check(f['rows'], 'ashcaller cast ' + d); check_pal([f['rows']], D['pal'], 'ashcaller cast ' + d)
    return M


def main():
    M = build()
    out = ['// 8-direction walks and bites for the wolves, boar, rats, Gnawbone and beetles (numbers only; written by tools/wolf_export.py).',
           "'use strict';", 'const MOB_DIRS={']
    for k, d in M.items():
        out.append('  %s:%s,' % (k, json.dumps(d, separators=(',', ':'))))
    out.append('};')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(out) + '\n')
    for k, d in M.items():
        print(k, 'views', sorted(d['v']), 'bites', {v: {s: (len(f['rows'][0]), len(f['rows']), f['ox']) for s, f in b.items()}
                                                     for v, b in d['b'].items()})
    print('wrote', os.path.relpath(OUT))


if __name__ == '__main__':
    main()
