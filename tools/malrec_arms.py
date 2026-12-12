"""Malrec's empty sleeves lifting while he casts (Art 2, owner Dec 7). Used by tools/malrec_wire.py; rows come back
padded PAD columns on the left (the left sleeve reaches past the old grid), so the frame's ax and eye box move by PAD.

How it's built (owner Dec 7 01:34: the raised sleeves looked like they came out of nowhere and the gold lines jumped):
his two wide sleeves are the dark mass hanging over the robe's sides from the shoulders (row 11) to their gold hems
(row 18). Lifting them takes that mass away (the robe underneath shows: dark sides, the red front's gold edges carry
on) and redraws each sleeve as one piece growing out of its shoulder, raised a little, with the SAME gold hem now
round its open end. lift = halfway (on the way up and down), out = held while the bar fills."""
PAD = 6
EDGE_L, EDGE_R = 9, 25          # the robe's side outline under the sleeves, rows 13-18 (padded columns)


def put(R, y, x, s):
    for i, c in enumerate(s):
        if c != ' ':
            R[y][x + i] = c


def body_only(rows):
    """The plain cast body padded, with both hanging sleeves taken off: the robe underneath shows."""
    R = [list('.' * PAD + r + '...') for r in rows]
    for y in range(12, 19):
        # where the red front's gold edge sits on this row (left and right): keep everything from it inward
        # (row 12 sits under the collar, above the red front: keep only its middle; row 18 is the old hem band)
        G = [x for x in range(EDGE_L, EDGE_R + 4) if R[y][x] in 'yY'] if 12 < y < 18 else []
        gl, gr = (min(G), max(G)) if G else ((14, 22) if y == 18 else (16, 20))
        for x in range(len(R[y])):
            if x < EDGE_L or x > EDGE_R:
                R[y][x] = '.'
            elif x == EDGE_L or x == EDGE_R:
                R[y][x] = 'k'
            elif x == EDGE_L + 1 or x == EDGE_R - 1:
                R[y][x] = 'b'
            elif x < gl or x > gr:
                R[y][x] = 'B'
        if y == 18:
            R[y][gl], R[y][gr] = 'y', 'y'
    return R


# Left sleeve (light 'L' cloth, 'b' its shaded underside, 'y' the gold hem round the open cuff); the right one is its
# mirror in the darker 'B'. Rows 11-13 join the shoulder; the underside meets the robe's side at row 14.
LEFT = {
    # Dec 11 (owner: same idea, but too long for the arms we see): both 3 px shorter, about the hanging sleeves' length
    'lift': [(12, 7, 'kkLLL'), (13, 6, 'kyLLLLk'), (14, 5, 'kyLLLbk'), (15, 5, 'kybbk'), (16, 5, 'kyyk')],
    'out': [(9, 5, 'kkk'), (10, 4, 'kyLLkk'), (11, 3, 'kyLLLLLLL'), (12, 3, 'kyLLLLLLL'), (13, 3, 'kybbLLLk'),
            (14, 4, 'kybbbk'), (15, 5, 'kkk')],
}


def mirror(rows):
    return [(y, 34 - (x + len(t) - 1), t.replace('L', 'B')[::-1]) for y, x, t in rows]


UP = {k: {'L': v, 'R': mirror(v)} for k, v in LEFT.items()}


def arms_up(rows, k):
    R = body_only(rows)
    for side in 'LR':
        for y, x, s in UP[k][side]:
            put(R, y, x, s)
    return [''.join(r) for r in R]
