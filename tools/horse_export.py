"""Mounts build (owner OK'd the horse look, Nov 28): export the approved horse frames from tools/horse_draft.py into
js/data/horses.js, so the game draws exactly what the drafts showed.
python3 tools/horse_export.py

Out: HORSE_PAL (one shared palette, a character per colour) and HORSES: coats chestnut / bay / grey (stand, alert, swish,
graze, walk, toss) for the paddock, and 'ridden' (the saddled chestnut with the stirrup taken up for a rider: stand, trot)
for your mount. Each frame is 35 x 26 text rows, facing right, hooves on the bottom row. Also RIDE_FIX (LEG_FIX) and
HORSE_T (frame times in ms)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import horse_draft as hd
import horse_south as hs, horse_north as hn

# How each class sits, as the owner approved it on the drafts (Nov 28): [leg rows, rows the body stops above the feet].
# Robed casters 2 with the robe over the thigh; Rogue 3; Warrior/Paladin/SK/Ranger/Monk 4, then the owner's LEG_FIX notes
# (SK, Monk, Ranger, Warrior 3; Bard and Necromancer 2). In the game the legs measure differently from the draft's
# pictures (the robe hem counts as legs), which gave the Wizard a too-long leg (owner, v0.223 review), so it's fixed here.
RIDE_LEG = {'druid': [2, 2], 'cleric': [2, 2], 'enchanter': [2, 2], 'wizard': [2, 2], 'magician': [2, 2], 'shaman': [2, 2],
            'rogue': [3, 3], 'necro': [2, 3], 'bard': [2, 3], 'warrior': [3, 4], 'paladin': [4, 4], 'shadowknight': [3, 4],
            'ranger': [3, 4], 'monk': [3, 4]}
CH = 'abcdefghijlmnopqrstuvwxyzABCDEFGHIJLMNOPQRSTUVWXYZ0123456789'   # no 'k' and no '.' (empty)

def main():
    sets = {}
    for c in hd.COATS:
        F = hd.frames(c)
        sets[c] = {k: F[k] for k in ('stand', 'alert', 'swish', 'graze', 'walk', 'toss')}   # toss: the snort (HS1, 28 rows tall)
    hd.RIDER_ON = True
    F = hd.frames('chestnut', hd.ridden_tack)
    sets['ridden'] = {'stand': F['stand'], 'trot': F['trot']}
    # North/south views (Art 2, owner OK'd Nov 30): 21 x 26 frames, hooves on the bottom row, centred on column 10.
    # s_* = coming toward you (horse_south.py), n_* = going away (horse_north.py). Paddock coats get stand + walk,
    # the ridden chestnut stand + trot, plus two masks drawn over the rider: s_front_* (the neck and head, nearer the
    # camera than a rider coming toward you). No saddle shows from the front or back (owner, Nov 30): only the side view.
    global NFLAP
    def mask(g, keep): return [[g[y][x] if keep(x, y) else None for x in range(len(g[0]))] for y in range(len(g))]
    for c in hd.COATS:
        S, N = hs.frames(c), hn.frames(c)
        sets[c].update({'s_stand': S['stand'], 's_walk': S['walk'], 'n_stand': N['stand'], 'n_walk': N['walk']})
    S, N = hs.frames('chestnut', 'ridden'), hn.frames('chestnut', 'ridden')
    NFLAP = {'stand': [g.flap for g in N['stand']], 'trot': [g.flap for g in N['trot']]}
    sets['ridden'].update({'s_stand': S['stand'], 's_trot': S['trot'], 'n_stand': N['stand'], 'n_trot': N['trot'],
        's_front_stand': [mask(g, lambda x, y, g=g: (x, y) in g.front) for g in S['stand']],
        's_front_trot': [mask(g, lambda x, y, g=g: (x, y) in g.front) for g in S['trot']]})
    cols = []
    # the toss frames' new colours (the breath) go last, so adding them didn't re-letter every older frame
    for s in [{k: v for k, v in s.items() if k != 'toss'} for s in sets.values()] + [{'toss': s['toss']} for s in sets.values() if 'toss' in s]:
        for fr in s.values():
            for g in fr:
                for row in g:
                    for v in row:
                        if v and v not in cols: cols.append(v)
    cols.remove('#0b0a0f'); assert len(cols) <= len(CH), len(cols)
    pal = {'k': '#0b0a0f'}; key = {'#0b0a0f': 'k'}
    for i, v in enumerate(cols): pal[CH[i]] = v; key[v] = CH[i]
    out = {s: {k: [[''.join(key[v] if v else '.' for v in row) for row in g] for g in fr] for k, fr in F2.items()} for s, F2 in sets.items()}
    js = ['// The wizard\'s horses and your mount (mounts build, owner OK\'d the look Nov 28). Made by tools/horse_export.py from',
          '// tools/horse_draft.py; don\'t edit by hand, change the draft and re-export. 35 x 26 frames facing right, hooves on the',
          '// bottom row. Numbers and pictures only.',
          "'use strict';",
          'const HORSE_PAL=' + json.dumps(pal, separators=(',', ':')) + ';',
          'const HORSE_T={walk:110,trot:70,swish:90,graze:450}; // ms a frame (owner, Nov 28: the faster trot)',
          'const HORSE_TOSS=[140,200,240,180]; // ms each frame of the snort and head toss (HS1): start up, flung up with the snort, held while the breath blows out, back down',
          'const RIDE_LEG=' + json.dumps(RIDE_LEG, separators=(',', ':')) + '; // [leg rows, body ends this many rows above the feet] per class (owner-approved seat)',
          'const HORSE_NS={w:21,h:26,sSeat:%d,nSeat:6,sLegX:[4,5,15,16],nLegX:[2,3,17,18],nFlap:%s}; // north/south views: seat row (the rider\'s lowest row, before the bob), leg columns; north: the row the rider\'s legs start under, per ridden frame' % (hs.SEAT + hs.OY, json.dumps(NFLAP, separators=(',', ':'))),
          'const HORSES={']
    for s, F2 in out.items():
        js.append('  %s:{' % s)
        for k, fr in F2.items():
            js.append('    %s:[%s],' % (k, ','.join('[' + ','.join(json.dumps(r) for r in g) + ']' for g in fr)))
        js.append('  },')
    js.append('};')
    p = os.path.join(os.path.dirname(__file__), '..', 'js', 'data', 'horses.js')
    open(p, 'w').write('\n'.join(js) + '\n')
    print('wrote', p, os.path.getsize(p), 'bytes,', len(cols) + 1, 'colours')

if __name__ == '__main__':
    main()
