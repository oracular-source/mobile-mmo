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
 'lift': {'L': [(10, 3, '.kkkk'), (11, 2, 'khLLLLkk'), (12, 1, 'kbbLLLLLL'), (13, 1, 'kybbbLLk'), (14, 2, 'kyybbk'), (15, 4, 'kyyk'), (16, 5, 'kk')],
          'R': [(10, 27, 'kkkk.'), (11, 25, 'kkBBBBhk'), (12, 25, 'BBBBBBbbk'), (13, 26, 'kBBbbbyk'), (14, 27, 'kbbyyk'), (15, 27, 'kyyk'), (16, 28, 'kk')]},
 'out': {'L': [(3, 2, 'kkk'), (4, 1, 'kLLLk'), (5, 0, 'kLLLLLk'), (6, 0, 'kLLBBLLk'), (7, 0, 'kLBBBBLLk'), (8, 0, 'kLBBBBBLk'), (9, 0, 'kbBBBBBBk'), (10, 0, 'kbBBBBBk'), (11, 0, 'kbbBBBBBB'), (12, 0, 'kybbBBBBB'), (13, 0, '.kybbBBBB'), (14, 1, '.kybbBBB'), (15, 2, '.kyybBB'), (16, 4, '.kyyb')],
         'R': [(3, 30, 'kkk'), (4, 29, 'kBBBk'), (5, 28, 'kBBBBBk'), (6, 27, 'kBBBBBBk'), (7, 26, 'kBBBBBBBk'), (8, 26, 'kBBBBBBBk'), (9, 26, 'kBBBBBBbk'), (10, 27, 'kBBBBBbk'), (11, 26, 'BBBBBBbbk'), (12, 26, 'BBBBBbbyk'), (13, 26, 'BBBBbbyk.'), (14, 26, 'BBBbbyk.'), (15, 26, 'BBbyyk.'), (16, 26, 'byyk.')]},
}
def arms_up(rows, k):
    R = body_only(rows)
    for side in 'LR':
        for y, x, s in UP[k][side]: put(R, y, x, s)
    return [''.join(r) for r in R]
