"""Malrec finale art (Art 2 lane, v0.303; owner decided Nov 30): the two demon souls and the watching eye, drawn pixel by pixel.
When Brother Malrec falls, two demon souls tear out of his empty robes and drift to either side of the room, where each wraps
into its boss (the Bellringer, the Drowned Prior). A weird floating eye rises from the robes and watches the fight, then
flees once both are down. The rules and the drawing live in js/malrec_finale.js; this tool writes only the pictures and
the numbers (js/data/malrec_finale_fx.js, MFIN_FX), so they can be re-tuned and written again.
References looked at first (owner rule): "pixel demon soul", "video game floating eye", "pixel floating eyeball". What reads:
the soul = a dark flame-shaped wisp, wide at the head, a wavering tail, two lit eyes and two horn points (a demon, not a
ghost); the eye = a round dirty-white ball with red veins, a big iris that looks at you and a slit pupil, flesh-dark rim,
and a few nerve strands hanging under it (that's what makes a floating eye unsettling instead of cute).
Soul: 9x13, 4 frames (the tail sways, the edge flickers). The body is Malrec's demon red (his palette); each soul is tinted
by its boss: the Bellringer's soul has bronze horn tips and orange-ember eyes (his bell and his eyes), the Prior's has teal
horn tips and pale sea-glass eyes (his water and his eyes), so you can tell which becomes which.
Eye: a 13x11 ball plus 4 rows of nerve strands (3 frames), 13x15 in all (v0.309; was 11x13). The iris and pupil are drawn live (they track the
nearest player) and clipped to the white, and the lid closes over it from the top when it blinks.
Run from the repo root: python3 tools/malrec_finale_draft.py   (writes js/data/malrec_finale_fx.js and a check sheet at
out/malrec_finale/sheet.png, x8, not committed)"""
import json, math, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- the demon soul ----------
# d edge (no black outline: like the player's soul, its darkest red is the edge), r body, R lit body, X hot core (one
# pixel, his ember), q smoke at the tail's end, t tint (horn tips and two rim pixels: the boss's colour), e eyes (the boss's).
SOUL_BASE = {"d": "#3a0e0c", "r": "#5a1418", "R": "#8a1e24", "X": "#ff5a2a", "q": "#2c1420"}
SOUL_TINT = {
    "bell":  {"t": "#907c4c", "e": "#ff9a50"},   # bronze bell, orange-ember eyes (BOSS_FX bellringer_return 'G', 'x')
    "prior": {"t": "#4f8796", "e": "#d8f0e8"},   # teal water, pale eyes (BOSS_FX prior_return 'v', 'j')
}
SOUL_HEAD = [
    "t.......t",
    ".t.....t.",
    ".tdRRRdt.",
    "dRRRRRRRd",
    "dReRRReRd",
    "drRRXRRrd",
    ".drRRRrd.",
    ".ddrRrdd.",
]
SOUL_TAIL = ["drRd", "dRd", "drd", "dd", "q"]   # rows under the head, narrowing; centred, then swayed
SOUL_TAIL_X = [2, 3, 3, 4, 4]                   # left column of each tail row before the sway

def soul_frames():
    frames = []
    for k in range(4):
        rows = [list(r) for r in SOUL_HEAD] + [list("." * 9) for _ in SOUL_TAIL]
        for i, seg in enumerate(SOUL_TAIL):
            sway = round(math.sin(k * math.pi / 2 + i * 0.9) * (0 if i == 0 else 1))
            x0 = SOUL_TAIL_X[i] + sway
            for j, ch in enumerate(seg):
                if 0 <= x0 + j < 9: rows[8 + i][x0 + j] = ch
        # the edge flickers: one rim pixel lit (or tinted) a frame, walking round the head
        flick = [(3, 0, "r"), (5, 8, "t"), (6, 1, "R"), (3, 8, "r")][k]
        rows[flick[0]][flick[1]] = flick[2]
        rows[3][0 if k % 2 else 8] = "t"   # a tinted rim pixel, alternating sides
        frames.append(["".join(r) for r in rows])
    return frames

# ---------- the watching eye ----------
# k outline, f flesh rim (dark), F flesh lit, w white (dirty), W white lit, s white shade, v vein.
# n / N nerve strands (dark / lit). The iris: o dark ring, i iris, y glint, p the slit pupil.
EYE_PAL = {"k": "#0b0a0f", "f": "#3a1418", "F": "#5a2228", "w": "#b8ae90", "W": "#d8d0b4", "s": "#7e7262", "v": "#8a1e24",
           "n": "#3a1418", "N": "#6a2a2e"}
IRIS_PAL = {"o": "#480c0c", "i": "#dc3a1c", "y": "#ffc070", "p": "#0b0a0f"}   # v0.309: iris a touch hotter, ring darker (reads stronger)
# v0.309 (owner, Nov 30 19:14: "a teeny bit bigger ... a little more prominent"; first piece of a huge demon): ball 11x9 -> 13x11.
EYE_BALL = [   # v0.309 (owner 19:18: "more veins, I like the veins"): thin 1-px veins branch in from the rim toward the iris, off-symmetry
    # (Dec 6: a darker, busier vein pass was tried and taken back -- the owner meant veins hanging OUT of the eye, see EYE_VEINS.)
    "....kkkkk....",
    "..kkfwWwfkk..",
    ".kfvwWWWwvfk.",
    "kfvwwwwwwvwsk",
    "kfwvvwwwwwvsk",
    "kvwwwwwwwwwsk",
    "kfvwwwwwwvvsk",
    "kfsvwwwwwvsfk",
    ".kfsvwwwssfk.",
    "..kkfsssfkk..",
    "....kkkkk....",
]
# The hanging veins' roots (owner, Dec 6 21:10: "a couple of darker pixels leading up" so they blend into the eye): each
# hanging strand (EYE_VEINS) climbs 2 px into the ball's lower edge in its dark root red ('a', VEIN_PAL), like the darker
# round-2 veins he liked. They lean toward the ball's own veins where one is close (strand 1 joins the left vein at
# (7,3), strand 3 the right one at (7,9)), so they read as one vein running in, not stray dots. (row, col) -> 'a'.
EYE_VEIN_ROOTS = [(9, 5), (8, 4),   # strand 1 (root col 5), up-left into the left vein
                  (9, 6), (8, 7),   # strand 2 (root col 6), up-right
                  (9, 8), (8, 9)]   # strand 3 (root col 8), up-right into the right vein
# Dec 7 (owner: the dark-to-white step was a little harsh): the upper root pixel (row 8) is the ball's own vein red 'v',
# an in-between colour, so each root goes hanging strand -> dark 'a' -> vein red -> white.
for _j, _c in EYE_VEIN_ROOTS: EYE_BALL[_j] = EYE_BALL[_j][:_c] + ("v" if _j == 8 else "a") + EYE_BALL[_j][_c + 1:]
# The iris, 5 wide x 7 tall (v0.309, was 3x5): a pointed cat-eye lens with a dark ring at its widest, a glint, the slit pupil running top to bottom,
# centred on the ball's middle (col 6, row 5) plus where it's looking. Drawn only over the white (w W s v).
EYE_IRIS = [
    "..o..",
    ".ipi.",
    "oypio",
    "oipio",
    "oipio",
    ".ipi.",
    "..o..",
]
# The veins hanging out of it (owner, Dec 6: "not veins on the eyeball, but veins coming out of the eye ... maybe those are
# dripping blood out of the veins"): a few torn 1-px strands hang from under the ball, uneven lengths, a little wavy.
# Each strand: its root column (on the ball's bottom outline, cols 4-8), then the column of each pixel below, top to
# bottom (its length is how many). The lower half sways a pixel left and right, each strand a beat apart (VEIN_SWAY,
# one step per frame at tfps). a root (dark, where it tears out of the rim), b vein, c wet highlight (picked out by
# VEIN_WET so it reads over the dark red altar cloth). The blood drips from the tips (NUMS eye.drip).
EYE_VEINS = [
    (5, [5, 4, 4, 4]),            # short, bends left
    (6, [6, 6, 7, 7, 6, 6]),      # the long one in the middle
    (8, [8, 9, 9]),               # a stub off to the right
]
VEIN_WET = {(1, 2), (0, 1)}       # (strand, pixel) that get the wet highlight
VEIN_SWAY = [0, 1, 0, -1]         # px the lower half moves, frame by frame (each strand starts a frame later)
VEIN_PAL = {"a": "#3a0e10", "b": "#8a1e24", "c": "#c03a34"}
def eye_veins():
    """Sway frames (row 0 sits on the ball's bottom outline) and, per frame, each strand's tip [x, y] in the frame."""
    W, H = len(EYE_BALL[0]), 1 + max(len(p) for _, p in EYE_VEINS)
    frames, tips = [], []
    for f in range(len(VEIN_SWAY)):
        rows = [["."] * W for _ in range(H)]; tf = []
        for k, (root, path) in enumerate(EYE_VEINS):
            sw = VEIN_SWAY[(f + k) % len(VEIN_SWAY)]
            rows[0][root] = "a"
            for j, x in enumerate(path):
                xx = x + (sw if j >= len(path) // 2 else 0)
                rows[j + 1][xx] = "c" if (k, j) in VEIN_WET else "b"
            tf.append([xx, len(path)])
        frames.append(["".join(r) for r in rows]); tips.append(tf)
    return frames, tips
EYE_LID = {"lid": "#4a1a1e", "edge": "#0b0a0f"}   # blink: the lid (flesh) comes down over the white, a dark lash line under it

# ---------- timings and colours for js/malrec_finale.js (seconds / pixels) ----------
NUMS = {
    # (owner, Nov 30 18:34: many animations feel too fast, so the finale takes its time: ~3 s to the bosses, slower eye)
    # the souls: out of the robes, the drift, the wrap into the boss, the boss solid over the dark shape
    "soul": {"out": 0.2, "fly": 0.9, "wrap": 2.1, "solid": 3.0, "end": 3.4, "lag": {"bell": 0.0, "prior": 0.12},
             "rise": 8, "arc": 14, "trail": 0.5, "light": 16},
    # the dark shape a soul wraps into: fill, ember rim and its hot front edge, and how much of the rim takes the boss's tint
    "shape": {"fill": "#14060a", "rim": "#8a1e24", "hot": "#ff5a2a", "tintShare": 0.25},
    # the eye: rises from the robes, hangs over the fight, blinks, glances, flees
    "eye": {"start": 1.0, "rise": 2.0, "hover": 22, "drift": 0.6, "bob": 1.5, "bobHz": 0.7, "blink": [2.5, 6.0],
            "blinkDur": 0.18, "double": 0.25, "glance": 0.15, "look": [2, 1], "flee": {"stare": 0.8, "shake": 0.4, "zip": 1.2, "dist": 150},
            "abort": 0.4, "smoke": 0.12,
            # the drip (owner, Dec 6: "maybe dripping a little bit ... don't go overboard"; then "dripping blood out of the
            # veins"): now and then (every s, random in the range) a drop forms at the tip of one hanging vein (picked at
            # random), swells (form s), stretches a pixel (stretch s), lets go and falls dist px, fading (fall s).
            # col the drop, hi its wet top pixel.
            "drip": {"every": [2.5, 5.0], "form": 0.6, "stretch": 0.35, "fall": 0.5, "dist": 7,
                     "col": "#8a1e24", "hi": "#c03a34"}},
    "lines": {},   # the eye's lines (later: talks to players), by cue: 'rise', 'boss' (one of the two falls), 'flee'
}

def write_js():
    data = {"soul": {"f": soul_frames(), "base": SOUL_BASE, "tint": SOUL_TINT, "fps": 8},
            "eye": {"ball": EYE_BALL, "pal": dict(EYE_PAL, **VEIN_PAL), "iris": EYE_IRIS, "irisPal": IRIS_PAL,
                    "tendrils": eye_veins()[0], "tips": eye_veins()[1], "tfps": 2, "lid": EYE_LID},
            "n": NUMS}
    out = os.path.join(ROOT, "js", "data", "malrec_finale_fx.js")
    with open(out, "w") as fh:
        fh.write("// Malrec's finale (Art 2, v0.303): the two demon souls and the watching eye, as pixel grids, plus their timings\n")
        fh.write("// (numbers only; js/malrec_finale.js draws them). Written by tools/malrec_finale_draft.py: re-tune there and run it again.\n")
        fh.write("'use strict';\n")
        fh.write("const MFIN_FX=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n")
    print("wrote", out)

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def sheet():
    S = 8
    sf = soul_frames()
    W, H = 9 * 4 * 2 + 13 * 4 + 20, 18
    img = Image.new("RGB", (W * S, H * S), hexrgb("#1a1620"))
    def put(rows, pal, ox, oy):
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != "." and ch in pal:
                    for a in range(S):
                        for b in range(S): img.putpixel(((ox + x) * S + a, (oy + y) * S + b), hexrgb(pal[ch]))
    x = 1
    for kind in ("bell", "prior"):
        pal = dict(SOUL_BASE); pal.update(SOUL_TINT[kind])
        for f in sf: put(f, pal, x, 1); x += 9
        x += 1
    for k, look in enumerate([(0, 0), (-2, 0), (2, 1), (0, -1)]):
        vf = eye_veins()[0]
        rows = [list(r) for r in EYE_BALL] + [list(r) for r in vf[k % len(vf)][1:]]
        BW, BH, IW, IH = len(EYE_BALL[0]), len(EYE_BALL), len(EYE_IRIS[0]), len(EYE_IRIS)
        cx, cy = BW // 2 + look[0] - IW // 2, BH // 2 + look[1] - IH // 2
        for j, r in enumerate(EYE_IRIS):
            for i, ch in enumerate(r):
                yy, xx = cy + j, cx + i
                if ch != "." and 0 <= yy < BH and 0 <= xx < BW and rows[yy][xx] in "wWsv": rows[yy][xx] = ch
        pal = dict(EYE_PAL); pal.update(VEIN_PAL); pal.update(IRIS_PAL)
        put(["".join(r) for r in rows], pal, x, 1); x += 14
    d = os.path.join(ROOT, "out", "malrec_finale"); os.makedirs(d, exist_ok=True)
    img.save(os.path.join(d, "sheet.png")); print("sheet", os.path.join(d, "sheet.png"))

if __name__ == "__main__":
    write_js(); sheet()
