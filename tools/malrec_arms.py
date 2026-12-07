"""Malrec's empty sleeves lifting while he casts (Art 2, owner Dec 7). Used by tools/malrec_wire.py; rows come back
padded PAD columns on the left (the left sleeve reaches past the old grid), so the frame's ax and eye box move by PAD."""
PAD = 6
def put(R, y, x, s):
    for i, c in enumerate(s):
        if c == ' ': continue
        R[y][x + i] = '.' if c == '_' else c
def body_only(rows):
    """Plain cast body padded, with both hanging sleeves taken off (robe sides showing underneath)."""
    R = [list('.' * PAD + r + '...') for r in rows]
    P = PAD
    for y in range(12, 19):          # left: robe edge at orig col 2
        for x in range(0, 2 + P): R[y][x] = '.'
        R[y][2 + P], R[y][3 + P] = 'k', ('b' if y < 18 else 'b')
    for y in range(13, 19):          # right: robe edge at orig col 20
        for x in range(21 + P, len(R[y])): R[y][x] = '.'
        R[y][20 + P] = 'k'; R[y][19 + P] = 'y' if y == 18 else 'b'
    return R
UP = {
 # owner Dec 7: lift the arms up a little and back down, no arm wiggle; then "bigger, like a really extravagant church
 # robe the Pope would wear". References: a priest's chasuble / papal vestments with the arms raised (orans): the wide
 # vestment lifts with the arms and hangs from each raised wrist in a big curved drape down to the robe's side, its gold
 # hem following the curve. lift = on the way up/down, out = held while the bar fills.
 # Dec 7 01:17 (owner: raised too high, looked like wings): raised just a bit, the sleeves come up and out to about
 # shoulder level with the cuffs open outward, the vestment hanging under each in a drape with its gold hem.
 'lift': {'L': [(11, 3, 'kkk'), (12, 2, 'khLLLL'), (13, 2, 'kbbLLL'), (14, 2, '.kybbB'), (15, 3, '.kyyb'), (16, 5, '.kk')],
          'R': [(11, 29, 'kkk'), (12, 27, 'BBBBhk'), (13, 27, 'BBBbbk'), (14, 27, 'Bbbyk.'), (15, 27, 'byyk.'), (16, 27, 'kk.')]},
 'out': {'L': [(9, 2, 'kkkk'), (10, 1, 'kLLLLkk'), (11, 0, 'khLLLLLLk'), (12, 0, 'khbLLLLBB'), (13, 0, '.kybbBBBB'), (14, 1, '.kybbBBB'), (15, 2, '.kyybBB'), (16, 4, '.kyyb')],
         'R': [(9, 29, 'kkkk'), (10, 27, 'kkBBBBk'), (11, 26, 'kBBBBBBhk'), (12, 26, 'BBBBBBbhk'), (13, 26, 'BBBBbbyk.'), (14, 26, 'BBBbbyk.'), (15, 26, 'BBbyyk.'), (16, 26, 'byyk.')]},
}
def arms_up(rows, k):
    R = body_only(rows)
    for side in 'LR':
        for y, x, s in UP[k][side]: put(R, y, x, s)
    return [''.join(r) for r in R]
