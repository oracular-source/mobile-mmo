"""Draft (Art 1, Dec 6, wolf pilot): Greyfang's diagonal walks (se = down-right toward the camera, ne = up-right away)
and his front / back bites (s = toward the camera, n = away). Not in the game. Drawn by hand at real size in the
greyfang palette (tools/ns_wolves.py PALS), fill only, the black outline added by ns_wolves.outline().
Left-facing diagonals are these mirrored.
import dir_greyfang as G; G.DIAG['greyfang']['se']['walk'] / G.ATK['greyfang']['s']['wind2'] -> text rows."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

MOB = 'greyfang'

def _rows(lines, w=None):
    w = w or max(len(l) for l in lines)
    out = []
    for l in lines:
        assert len(l) <= w, (l, len(l), w)
        out.append(l + '.' * (w - len(l)))
    return out

def _legs(top, legs, lift, swing=1):
    """Paint legs under/over a top block. legs: name -> (x cols, top row, foot row, (upper, lower, paw)).
    lift: {name: px}. Grid grows to the deepest foot."""
    H = max(v[2] for v in legs.values()) + 1
    Wd = len(top[0])
    g = [list(r) for r in top] + [['.'] * Wd for _ in range(H - len(top))]
    for name, (cols, t, f, (up, lo, paw)) in legs.items():
        l = lift.get(name, 0); foot = f - l
        for y in range(t, foot + 1):
            sh = swing if (l and y > (t + foot) // 2) else 0   # a lifted paw swings forward
            for x in cols:
                x += sh
                c = paw if y == foot else (up if y < (t + foot) // 2 else lo)
                if g[y][x] == '.' or y >= len(top): g[y][x] = c
    return [''.join(r) for r in g]

# =====================================================================================================================
# SE: walking down-right toward the camera. Head lower-right and nearest (three-quarter face, both ice-blue eyes in the
# dark mask, muzzle pointing down-right, snarl), the pale ruff round the neck, his RIGHT flank toward us with the two
# broken arrows standing out of it, the dark saddle along the spine, the hindquarters smaller and higher up-left, the
# tail trailing back and a little down from the rump (dark, pale tip: no second-head read). Near legs (his right side) light, far legs a step up-right, darker and a row shorter.
# =====================================================================================================================
SE_TOP = _rows([
    ".........f...f.......A...A...",   # 0 fletching, ear tips
    ".........s...s......Aa..aA...",   # 1 shafts, ears
    ".........s..s......wAdaAadAw.",   # 2 ears dark inside, ruff
    "....aAAAAsAAsAA...wAaAAAAAaA.",   # 3 back: one smooth line from rump to shoulder
    "...aAdddddddddAAAwAdkeaAaekd.",   # 4 saddle; ice-blue eyes in the dark mask
    "..aAadddddddddddwAaaddaAAAad.",   # 5 round rump, muzzle starts
    ".dAaAaaaaaaaaaawAaadd.aAAAAa.",   # 6 tail leaves the rump; muzzle
    "dDAaaaSaaaaaaaaawAadd.daAAAAN",   # 7 tail (dark) trailing back and down; scar
    "Dd.daaaSaaaaaaawAaaddd.dwwww.",   # 8 tail
    "w..daaaaSaaaaaaawAaadd.drrrr.",   # 9 pale tail tip; snarl
    "....ddaaaaaaaaawAaaad...dwwd.",   # 10 lower teeth, jaw tapers
    ".....dddddaaaaaawAad.........",   # 11
    "...........ddddwAaaaaddd.....",   # 12 belly, chest ruff
    "...............wAAaAw........",   # 13
], 29)
SE_LEGS = {   # cols, top row, foot row, (upper, lower, paw)
    'fhind': ((10, 11), 10, 15, ('D', 'D', 'D')),   # his left hind (far): up-right of the near hind, dark
    'nhind': ((5, 6),   10, 16, ('a', 'd', 'a')),   # his right hind (near)
    'ffore': ((21, 22), 12, 18, ('D', 'D', 'D')),   # his left fore (far)
    'nfore': ((16, 17), 13, 19, ('a', 'd', 'a')),   # his right fore (near)
}

def se_frames():
    st = W.outline(_legs(SE_TOP, SE_LEGS, {}))
    a = W.outline(_legs(SE_TOP, SE_LEGS, {'nfore': 1, 'fhind': 1}))
    b = W.outline(_legs(SE_TOP, SE_LEGS, {'ffore': 1, 'nhind': 1}))
    return st, a, b

# =====================================================================================================================
# NE: walking up-right, away from us. Back of the head and both ears upper-right (smaller, further), the pale ruff
# showing either side of the neck, the dark saddle along the spine running down-left to the rump, his RIGHT flank toward
# us (lower edge of the body) with the two arrows standing out of it and the scar, the rump nearest us lower-left with
# a lit haunch, the tail hanging out behind down-left. Near legs (his right) lower on screen, far legs up-left and dark.
# =====================================================================================================================
NE_TOP = _rows([
    "...................A....A....",   # 0 ear tips
    "...................Aa..aA....",   # 1
    "..................aAAAAAAa...",   # 2 back of the head
    "..................AaAAAAaA...",   # 3
    "...........s..s..wAaddddaAw..",   # 4 dark nape, ruff
    "...........s..s.wAAadDDdaAAw.",   # 5 shafts
    "......AAAAAsAAsAwAadDDDdaAw..",   # 6 shoulders
    "....AAAAddddddddddaDDDDdaAw..",   # 7 saddle starts
    "...AAdddDDDDDDDDDDDDdddaaw...",   # 8 saddle down the spine
    "..AAadDDDDDDDDDDDdddaaaAw....",   # 9
    "..AaAaaaaaSaaaaaaaaaAd.......",   # 10 flank, scar
    ".aAAAaaaaaaSaaaaaadd.........",   # 11 haunch
    "aAaAAaaaaaaaSddd.............",   # 12 tail out of the rump
    "ad.AAad......................",   # 13 rump nearest us
    "aD...........................",   # 14 tail hanging behind
    "dD...........................",   # 15
    ".D...........................",   # 16 tail tip
], 29)
NE_LEGS = {
    'fhind': ((3, 4),   13, 18, ('D', 'D', 'D')),   # his left hind (far): up-left, dark
    'nhind': ((6, 7),   13, 19, ('a', 'd', 'a')),   # his right hind (near, nearest of all)
    'ffore': ((14, 15), 11, 16, ('D', 'D', 'D')),   # his left fore (far)
    'nfore': ((17, 18), 10, 17, ('a', 'd', 'a')),   # his right fore (near)
}

def ne_frames():
    st = W.outline(_legs(NE_TOP, NE_LEGS, {}))
    a = W.outline(_legs(NE_TOP, NE_LEGS, {'nfore': 1, 'fhind': 1}))
    b = W.outline(_legs(NE_TOP, NE_LEGS, {'ffore': 1, 'nhind': 1}))
    return st, a, b

DIAG = {MOB: {}}
ATK = {MOB: {}}
_st, _a, _b = se_frames()
DIAG[MOB]['se'] = {'stand': _st, 'walk': [_st, _a, _st, _b]}
_st, _a, _b = ne_frames()
DIAG[MOB]['ne'] = {'stand': _st, 'walk': [_st, _a, _st, _b]}

# =====================================================================================================================
# BITES (owner-approved v0.270 bite: legs stay down in every frame, no rear-up). He coils back low (wind), his jaws gape
# wide (wind2: the tell), lunges in low (smear), clamps his jaws shut on your face and holds it (hit), settles (rec).
# s = toward the camera (from the front stand), n = away (from the back stand). Fill 19 wide like the stands.
# =====================================================================================================================
def _chk(rows, w=19):
    for r in rows: assert len(r) == w, (r, len(r))
    return rows

S_WIND = _chk([          # coiled low: the whole front drops 2 rows on bent legs, shoulders hunch up beside the
    "...................",   # lowered head, the ruff bunches out wider at the cheeks
    "....f..............",
    "..f.s..A.......A...",
    "..s.sDDAa.....aADD.",
    "..sDDDAdaAAAAAadADD",
    "..DDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    "waaaDdd.aAa.ddDaaAw",
    "wwAaaDd.aAa.dDaaAww",
    ".wAAaad.NNN.daaAAw.",
    "wwAaAaadwrwdaaAaAww",
    ".wwAaAaadrdaaAaAww.",
    "..wwAaAaadaaAaAww..",
    "...waAaAaAaAaAaw...",
    "....D.aD...aD.D....",
    "....D.ad...ad.D....",
    "......aa...aa......",
])
S_WIND2 = S_WIND[:12] + _chk([   # the tell: the jaws gape wide, a big red mouth, fangs top and bottom, throat dark
    "wwAaAadwwwwwdaAaAww",
    ".wwAaAdrkkkrdAaAww.",
    "..wwAadrrrrrdaAww..",
    "...waAdwwwwwdAaw...",
    "....D.dAaaaAd.D....",
    "....D.ad...ad.D....",
    "......aa...aa......",
])
S_SMEAR = _chk([         # the lunge: head thrust low at us (his back humps up behind it), ears pinned flat out to
    "...................",   # the sides, jaws at their widest, forelegs braced out to the sides
    "....f..............",
    "..f.s..............",
    "..s.s..aDDDDDDDa...",
    "..sDDAaDDDDDDDaADD.",
    "..DDdAdaAAAAAadAdD.",
    "..DdddaAAAAAAAaddD.",
    ".wDdddkeaAAAaekddw.",
    "wwADddd.aAa.dddDAww",
    ".wAaaDd.aAa.dDaaAw.",
    "wwAaaad.aAa.daaaAww",
    ".wAAaad.NNN.daaAAw.",
    "wwAaAadwwwwwdaAaAww",
    ".wAaAdrkkkkkrdAaAw.",
    "wwAaadrrkkkrrdaaAww",
    "..wwAdrrrrrrrdAww..",
    "...adwwwwwwwwwda...",
    "...ad.daaaaad.da...",
    "...aa.........aa...",
])
S_HIT = S_SMEAR[:12] + _chk([    # clamped: the jaws shut on your face, fangs locked together, blood at the corners, held
    "wwAaAadrwkwrdaAaAww",
    ".wAaAadkwkwkdaAaAw.",
    "wwAaaaddaaaddaaaAww",
    ".wwdAaAadddaAaAdww.",
    "...adAaAaAaAaAda...",
    "...ad.........da...",
    "...aa.........aa...",
])
S_REC = ["." * 19] + W.GF_S_TOP + [W.GF_S_LEGS['s'][i] for i in (0, 2, 3, 4)]   # settling: the head still a row low

# Back view: 22 rows (the stand gets 3 empty rows on top) so the surge has room above him.
NH = 22
def _npad(rows): return ['.' * 19] * (NH - len(rows)) + rows
N_STAND = _npad(W.GF_N_TOP + W.gf_n_bottom('s', 0))
N_WIND = _npad(_chk([   # head dipped between the shoulders, ears flat back, the ruff bunched up at both sides
    ".....aA.....Aa.....",
    "...wwAaAAAAAaAww...",
    "..wwAaaAAAAAaaAww..",
]) + W.GF_N_TOP[4:] + W.gf_n_bottom('s', 0))
N_WIND2 = _npad(_chk([  # the tell from behind: the head sunk lower still, shoulders bunched high past it
    "..w.............w..",
    "..wwaA.......Aaww..",
    "..wAwAaAAAAAaAwAw..",
    "..wAaaAAAAAAAaaAw..",
]) + W.GF_N_TOP[5:] + W.gf_n_bottom('s', 0))
# the tail streams out straight behind him (toward us), longer than at rest
N_BOT_STREAM = _chk([".daAAadkdDDkdaAAad.",
                     ".ddaaad.adD.daaadd.",
                     "..dadd..adD..ddad..",
                     "...ad...adD...da...",
                     "...ad...dDD...da...",
                     "...ad...dDD...da...",
                     "...aa....D....aa..."])
N_SMEAR = _npad(_chk([  # the surge: head and shoulders thrust up past the top of his body, the muzzle showing
    ".......w...w.......",   # beyond the skull with the jaws gaping (fang tips, the red mouth between), ears pinned flat
    ".......arrra.......",
    "......aAaaaAa......",
    ".....aAAAAAAAa.....",
    "....AaaAAAAAaaA....",
    "...wAadDDDDDdaAw...",
    "..wAaaDDDDDDDaaAw..",
    "..wAaAaDDDDDaAaAw..",
]) + W.GF_N_TOP[5:] + N_BOT_STREAM)
N_HIT = _npad(_chk([    # the snap: the jaws slam shut at the top (no red, fangs together), the head a row lower
    "...................",
    ".......awwwa.......",
    "......aAaaaAa......",
    ".....aAAAAAAAa.....",
    "....AaaAAAAAaaA....",
    "...wAadDDDDDdaAw...",
    "..wAaaDDDDDDDaaAw..",
    "..wAaAaDDDDDaAaAw..",
]) + W.GF_N_TOP[5:] + N_BOT_STREAM)
N_REC = _npad(W.GF_N_TOP[1:] + W.gf_n_bottom('s', 0))   # settling: ears still low, the tail back down

def _o(d): return {k: W.outline(v) for k, v in d.items()}
ATK[MOB]['s'] = _o({'wind': S_WIND, 'wind2': S_WIND2, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC})
ATK[MOB]['n'] = _o({'wind': N_WIND, 'wind2': N_WIND2, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC})
N_STAND_O = W.outline(N_STAND)
