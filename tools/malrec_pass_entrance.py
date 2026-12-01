"""Brother Malrec pass, entrance (Art 2 lane, v0.285 DRAFT, not wired into the game): what he does when you first walk into range.
Today he just stands there and aggroes. Now the sanctum is dark when you arrive: the candles are out and his lantern burns low.
He kneels at the altar in prayer. When you come within aggro range he notices you, rises to his full height, his ember eyes
and the demon's red glow light up under the hood, the lantern flares, and the candles relight in a ripple from the altar out
toward the door (toward you). About 2.3 s; the game never pauses: he is just untargetable and idle while it plays.
Two takes:
  A (side): he kneels side-on, hood bowed; the head lifts, he rises, eyes ignite.  Uses the game's normal left/right mirroring.
  B (back): he kneels with his back to you, facing the altar (how he'd really be praying: the altar is north of him and you
            come up the carpet from the south); he rises, then turns to face you and the eyes ignite. Needs 3 back-view frames.
Drawn pixel by pixel on the phase 1 body (tools/malrec/base.json): 31x31, facing right, staff column 24, lantern cols 26-30.
The room is the real sanctum rendered by the game (Dungeon 1 floor 2, mobs and you moved out of the shot, the candle lights
switched off and on by this script, and a light added at his lantern), with Malrec drawn over it at true game pixels.
Outputs: tools/malrec/entrance.json, docs/media/clips/v0.288-malrec-entrance-new.gif (take A) and -entrance-b.gif (take B),
x5 nearest-pixel, full colour (255), no dithering, true timings. PNG frames for squint tests in /tmp/malrec_entrance/.
Run from the repo root: python3 tools/malrec_pass_entrance.py   (needs Playwright + /usr/bin/google-chrome, like film.py)"""
import asyncio, base64, io, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = json.load(open(os.path.join(ROOT, 'tools', 'malrec', 'base.json')))
PAL = dict(BASE['palette'])
PAL['n'] = '#3a2a10'          # a guttered lantern: the cage's inside barely lit
STAND, IDLE, IDLE_T = BASE['stand'], BASE['idle'], BASE['idle_t']
W, H = 31, 31
TMP = '/tmp/malrec_entrance'
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')

def grid(rows): return [list(r) for r in rows]
def rows_of(g): return [''.join(r) for r in g]
def blank(): return [['.'] * W for _ in range(H)]

# ---- layers: the staff (with the lantern) and the body (with the hand that grips the staff) ----
def staff_layer(hand_row=None):
    """Crook, chain and lantern exactly as in the stand frame; then a plain shaft down to the foot at row 30."""
    g = blank()
    for r in range(0, 13):
        for c in range(22, 31): g[r][c] = STAND[r][c]
    for r in range(13, 30): g[r][23], g[r][24], g[r][25] = 'k', 's', 'k'
    g[30][24] = 'k'
    return g

def body_side():
    """The stand frame's body (cols 0-22) plus the fist on the shaft (rows 15-17, cols 21-24)."""
    g = blank()
    for r in range(H):
        for c in range(0, 23): g[r][c] = STAND[r][c]
    for r in (15, 16, 17):
        for c in (23, 24): g[r][c] = STAND[r][c]
    return g

# Back view, hand drawn at the same size (22 wide, 30 tall body). What makes it read from behind: the same tall pointed hood
# with its gold tip but no face, the wide mantle with a small gold sigil between the shoulders, the dark bell robe (the red
# vestment only shows at the front) and the gold band and red hem at the bottom. The fist on the staff sits at his right side.
BACK = [
    "..........kk..........",
    ".........kYYk.........",
    ".........kyyk.........",
    "........kLBBbk........",
    "........kLBBbk........",
    ".......kLBBBBbk.......",
    ".......kLBBBBbk.......",
    "......kLBBBBBBbk......",
    "......kLBBBBBBbk......",
    ".....kLBBBBBBBBbk.....",
    ".....kLBBBBBBBBbk.....",
    "...kkLBBBBBBBBBBbkk...",
    "..kLLLLBBBBBBBBBbbbk..",
    ".kLLLLBBBByyyBBBBbbbk.",
    ".kLLBBBBBByYyBBBBBbbk.",
    ".kLBBBBBBBByBBBBBBBbkk",
    ".kLBBBBBBBBBBBBBBBBbbv",
    ".kbBBBBBBBBBBBBBBBBbbk",
    ".kyyyyyyyyyyyyyyyyyyyk",
    "..kbBBBBBBBBBBBBBBBbk.",
    "..kLBBBBbBBBBbBBBBBbk.",
    ".kLBBBBBbBBBBbBBBBBbbk",
    ".kLBBBBBbBBBBbBBBBBbbk",
    ".kLBBBBBbBBBBbBBBBBbbk",
    "kLBBBBBbBBBBBBbBBBBBbk",
    "kLBBBBBbBBBBBBbBBBBBbk",
    "kLBBBBbBBBBBBBBbBBBBbk",
    "kyyyyyyyyyyyyyyyyyyyyk",
    "kbRRRRRRRRRRRRRRRRRRbk",
    ".kbbbbbbbbbbbbbbbbbbk.",
    "..kkkkkkkkkkkkkkkkkk..",
]
assert all(len(r) == 22 for r in BACK) and len(BACK) == 31

def body_back():
    g = blank()
    for r in range(H):
        for c in range(22): g[r][c] = BACK[r][c]
    # the fist wraps the shaft from behind: a sleeve-dark knuckle row over cols 22-24 at rows 15-17
    for r, s in ((15, 'kwwk'), (16, 'vwwk'), (17, 'kkk.')):
        for i, ch in enumerate(s):
            if ch != '.': g[r][21 + i] = ch
    return g

def kneel(body, drop, keep_hand=True):
    """Kneeling: the bell of the robe folds under him. Rows 19-26 (the skirt) are taken out, `drop` of them (8 = full kneel,
    4 = halfway up), evenly; everything above sinks by that much, the hem stays on the floor. The fist slides down the shaft."""
    skirt = list(range(19, 27))
    gone = set(skirt[i] for i in ([1, 3, 5, 7] if drop == 4 else range(8)) [:drop]) if drop else set()
    keep = [r for r in range(H) if r not in gone]
    g = blank()
    for i, r in enumerate(keep):
        g[i + drop] = list(body[r])
    return g

def compose(body, staff):
    g = [list(r) for r in staff]
    for r in range(H):
        for c in range(W):
            if body[r][c] != '.': g[r][c] = body[r][c]
    return g

def setp(g, pts):
    g = [list(r) for r in g]
    for c, r, ch in pts:
        if 0 <= r < H and 0 <= c < W: g[r][c] = ch
    return g

def find(g, ch, cols=range(0, 22)):
    return [(c, r) for r in range(H) for c in cols if g[r][c] == ch]

def face(g, eyes, glow):
    """eyes: 'h' dark, 'o' a dull spark, 'e' lit, 'E' white-hot. glow: 'h' none, 'H' dim, 'x' stirring (never X: a bright
    red bar under the eyes read as a grin in phase 1)."""
    pts = [(c, r, eyes) for c, r in find(g, 'e')] + [(c, r, glow) for c, r in find(g, 'H')]
    return setp(g, pts)

def bow(g, top, by=2):
    """Head bowed in prayer: the hood (rows top..top+10 of a frame whose hood starts at `top`) tips forward. The tip leans
    one pixel toward the altar and the hood sinks `by` rows into the shoulders; the face is turned down, so it's all shadow."""
    out = [list(r) for r in g]
    hood = [(c, r) for r in range(top, top + 11) for c in range(0, 19) if g[r][c] != '.']
    for c, r in hood: out[r][c] = '.'
    for c, r in hood:
        ch = g[r][c]
        if ch in 'eH': ch = 'h'
        lean = 1 if r < top + 6 else 0
        rr, cc = r + by, c + lean
        if rr < H and cc < 22: out[rr][cc] = ch
    # restore the mantle's top row wherever the sunk hood didn't cover it
    for c in range(0, 22):
        if out[top + 11][c] == '.' and g[top + 11][c] != '.': out[top + 11][c] = g[top + 11][c]
    return out

def lantern(g, lvl, sink=0):
    """0 = guttered (a coal at the wick), 1 = catching, 2 = normal (as drawn), 3 = flare (tall white flame, cage bars lit)."""
    y = lambda r: r
    if lvl == 0: pts = [(27, 7, 'n'), (28, 7, 'n'), (29, 7, 'n'), (27, 8, 'n'), (28, 8, 'n'), (29, 8, 'n'), (28, 9, 'f'), (27, 9, 'c'), (29, 9, 'c')]
    elif lvl == 1: pts = [(27, 7, 'n'), (28, 7, 'n'), (29, 7, 'n'), (27, 8, 'n'), (28, 8, 'f'), (29, 8, 'n'), (28, 9, 'F'), (27, 9, 'c'), (29, 9, 'c')]
    elif lvl == 3: pts = [(28, 5, 'F'), (27, 6, 'C'), (28, 6, 'W'), (29, 6, 'C'), (27, 7, 'F'), (28, 7, 'W'), (29, 7, 'F'), (27, 8, 'W'), (28, 8, 'W'), (29, 8, 'W'), (28, 9, 'F'), (27, 9, 'C'), (29, 9, 'C'), (27, 10, 'C'), (29, 10, 'C')]
    else: pts = []
    return setp(g, pts)

def breathe(g):
    """Shoulders and hood up a pixel (rows 0-12, body cols only): used as the 'rising to full height' overshoot."""
    out = [list(r) for r in g]
    for r in range(0, 13):
        for c in range(0, 22): out[r][c] = g[r + 1][c]
    return out

# ---- the frames ----
S_STAFF = staff_layer()
SIDE, BACKB = body_side(), body_back()
side_kneel = compose(kneel(SIDE, 8), S_STAFF)       # hood top at row 9 (was 1)
side_half = compose(kneel(SIDE, 4), S_STAFF)
side_stand = compose(SIDE, S_STAFF)
back_kneel = compose(kneel(BACKB, 8), S_STAFF)
back_half = compose(kneel(BACKB, 4), S_STAFF)
back_stand = compose(BACKB, S_STAFF)

def side_bowed(lvl):
    return lantern(bow(face(side_kneel, 'h', 'h'), 8, 2), lvl)
def back_bowed(lvl):
    return lantern(bow(back_kneel, 8, 1), lvl)

# Each frame: (rows, seconds, room stage). Room stage: 0 = candles out; 1 = altar candles; 2 = +the two by the altar ends;
# 3 = +the pair at the room's waist; 4 = +the pair nearest the door (all lit). 'lamp' = the lantern's light radius (game px).
def F(g, t, stage, lamp, label=''): return {'rows': rows_of(g), 't': t, 'stage': stage, 'lamp': lamp, 'label': label}

PRAY_A = [F(side_bowed(0), 0.42, 0, 12, 'praying'), F(side_bowed(1), 0.34, 0, 14, 'praying'),
          F(side_bowed(0), 0.42, 0, 12, 'praying'), F(side_bowed(1), 0.34, 0, 14, 'praying')]
PRAY_B = [F(back_bowed(0), 0.42, 0, 12, 'praying'), F(back_bowed(1), 0.34, 0, 14, 'praying'),
          F(back_bowed(0), 0.42, 0, 12, 'praying'), F(back_bowed(1), 0.34, 0, 14, 'praying')]

def tail():
    """Shared end: he's up, the ripple of candles runs out to the door while he settles into his idle."""
    st = lambda e, gl, lv: lantern(face(side_stand, e, gl), lv)
    return [F(lantern(face(breathe(side_stand), 'E', 'x'), 3), 0.24, 1, 40, 'full height, lantern flares'),
            F(st('E', 'x', 3), 0.20, 2, 34, 'flare'),
            F(st('e', 'x', 2), 0.20, 3, 30, 'settle'),
            F(st('e', 'x', 2), 0.22, 4, 26, 'settle'),
            F(st('e', 'H', 2), 0.30, 4, 24, 'settle')]

ENTER_A = [F(lantern(bow(face(side_kneel, 'h', 'h'), 8, 1), 1), 0.24, 0, 14, 'stirs: head half up'),
           F(lantern(face(side_kneel, 'o', 'h'), 1), 0.32, 0, 15, 'notices: head up, eyes spark'),
           F(lantern(face(side_kneel, 'e', 'H'), 1), 0.20, 0, 17, 'eyes light'),
           F(lantern(face(side_half, 'e', 'H'), 2), 0.14, 0, 20, 'rising')] + tail()
ENTER_B = [F(lantern(back_kneel, 1), 0.30, 0, 14, 'notices: hood lifts'),
           F(lantern(back_half, 1), 0.14, 0, 16, 'rising'),
           F(lantern(back_stand, 2), 0.20, 0, 20, 'up, back still turned'),
           F(lantern(face(side_stand, 'h', 'h'), 2), 0.14, 0, 20, 'turns: face in shadow'),
           F(lantern(face(side_stand, 'o', 'H'), 2), 0.14, 0, 22, 'eyes spark')] + tail()
IDLE_F = [F(grid(r), t, 4, 24, 'idle') for r, t in zip(IDLE, IDLE_T)]

# ---- the room, from the real game ----
SANCTUM = {'malrec': (264, 74), 'crop': (176, 26, 368, 166),
           'candles': {1: 'altar', 2: [(12, 3), (21, 3)], 3: [(10, 6), (23, 6)], 4: [(12, 9), (21, 9)]}}
ROOM_JS = r'''async (frames)=>{const G=__game,P=G.player;simState.busy=true;const m=G.mobs.find(m=>m.type==='malrec');
  G.mobs.forEach(o=>o.dead=true);P.x=272;P.y=300;P.dir=1;P.tx=null;floats.length=0;
  const A=curArea();A.lmCut=null;A.lmGlow=null;           // live lights only, so candles can be switched
  const near=(o,x,y,d)=>Math.abs(o.x-x)<d&&Math.abs(o.y-y)<d;
  const cand={2:[[12,3],[21,3]],3:[[10,6],[23,6]],4:[[12,9],[21,9]]},T=16;
  const tag=o=>{for(const s of [2,3,4])for(const [cx,cy] of cand[s])if(near(o,cx*T+8,cy*T+10,9))return s;
    if(o.y<=56&&o.y>28&&o.x>238&&o.x<306)return 1;return 0};   // the altar's own two candles (and its glow)
  const L0=A.lights.slice(),F0=A.flames.slice(),LT=L0.map(tag),FT=F0.map(tag);
  const cv=document.querySelector('canvas'),out=[];const dt=1/30;let acc=0;
  for(let i=0;i<20;i++){time+=dt;update(dt)}
  for(const f of frames){
    A.lights=L0.filter((l,i)=>LT[i]<=f.stage||LT[i]===0);A.flames=F0.filter((l,i)=>FT[i]<=f.stage||FT[i]===0);
    A.lights.push({x:m.x+16,y:m.y-22,r:f.lamp,w:Math.round(f.lamp*1.6)});        // his lantern (it hangs to his right at chest height)
    const n=Math.max(1,Math.round(f.t/dt));for(let k=0;k<n;k++){time+=dt;update(dt);P.hp=P.maxhp}
    floats.length=0;render();out.push(cv.toDataURL())}
  return {shots:out,m:[m.x,m.y],nl:L0.length,tags:LT}}'''

async def film(frames):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film&level=15&area=dungeon1_f2')
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(2000)
        res = await pg.evaluate(ROOM_JS, [{'stage': f['stage'], 'lamp': f['lamp'], 't': f['t']} for f in frames])
        await b.close()
        if errs: print('page errors:', errs)
        return res

def native(png_b64, cam):
    """The canvas is drawn at 3 screen pixels per game pixel: take the middle pixel of each 3x3 block, then crop the sanctum."""
    im = Image.open(io.BytesIO(base64.b64decode(png_b64.split(',')[1]))).convert('RGB')
    small = im.resize((im.width // 3, im.height // 3), Image.NEAREST, box=(0, 0, 3 * (im.width // 3), 3 * (im.height // 3)))
    return small

def to_img(rows, shade=0.86):
    """Malrec at true size. He stands in a dark room, so his cloth is shaded a little; the lit things (eyes, demon glow,
    flame, gems, lit cage) stay full bright."""
    lit = set('eEXxfFWYC') | {'n'}
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '.': continue
            h = PAL[ch]; c = [int(h[k:k + 2], 16) for k in (1, 3, 5)]
            if ch not in lit: c = [int(v * shade) for v in c]
            im.putpixel((i, j), (*c, 255))
    return im

def save_gif(frames, times, path, scale=5):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    sheet = Image.new('RGB', (big[0].width, big[0].height * len(big)))
    for i, f in enumerate(big): sheet.paste(f, (0, i * big[0].height))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in big]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[int(round(t * 1000)) for t in times], loop=0, disposal=1)

def build(take, pray, enter):
    seq = pray + enter + IDLE_F + IDLE_F + [dict(IDLE_F[0], t=0.6)]
    res = asyncio.run(film(seq))
    mx, my = res['m']
    print(take, 'lights tagged by stage:', res['tags'])
    x0, y0, x1, y1 = SANCTUM['crop']
    out = []
    for f, shot in zip(seq, res['shots']):
        bg = native(shot, None)
        # where the world origin sits in the canvas: the camera keeps you centred (render.js): camX = x - VW/2, camY = y - 9 - VH/2
        vw, vh = bg.width, bg.height
        camx, camy = round(272 - vw / 2), round(300 - 9 - vh / 2)
        room = bg.crop((x0 - camx, y0 - camy, x1 - camx, y1 - camy))
        im = to_img(f['rows'])
        # body middle (col 11) on his x, feet (row 30) on his y, like drawSprite does for every mob
        room.paste(im, (int(mx) - x0 - 11, int(my) - y0 - 30), im)
        out.append(room)
    return seq, out

def main():
    os.makedirs(TMP, exist_ok=True); os.makedirs(CLIPS, exist_ok=True)
    data = {'note': __doc__.split('\n')[0], 'size': [W, H], 'faces': 'right (mirror for left); back-view frames are never mirrored',
            'palette_add': {'n': PAL['n']}, 'takes': {}}
    for take, pray, enter, name in (('A', PRAY_A, ENTER_A, 'v0.288-malrec-entrance-new.gif'), ('B', PRAY_B, ENTER_B, 'v0.288-malrec-entrance-b.gif')):
        seq, frames = build(take, pray, enter)
        save_gif(frames, [f['t'] for f in seq], os.path.join(CLIPS, name))
        for i, (f, im) in enumerate(zip(seq, frames)):
            im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(f'{TMP}/{take}{i:02d}.png')
        # a sprite strip of the take's frames on a mid grey, x6, for squint tests
        strip = Image.new('RGB', (W * len(pray[:2] + enter) + 4 * len(pray[:2] + enter), H), (92, 88, 98))
        for i, f in enumerate(pray[:2] + enter):
            im = to_img(f['rows'], 1); strip.paste(im, (i * (W + 4), 0), im)
        strip.resize((strip.width * 6, strip.height * 6), Image.NEAREST).save(f'{TMP}/{take}_strip.png')
        data['takes'][take] = {'praying_loop': pray[:2], 'entrance': enter,
                               'entrance_seconds': round(sum(f['t'] for f in enter), 2), 'then': 'idle loop from base.json',
                               'clip': 'docs/media/clips/' + name}
    data['room_fx'] = {
        'before': 'Sanctum candles (the six floor candles and the two on the altar) start unlit; his lantern burns low (light radius 12-14, warmth = 1.6 x radius, at his x+16, feet y-22). The deacons stand as they are.',
        'trigger': 'first time you come within his aggro range (70): he is untargetable and does not move while it plays; his group (the deacons) wakes with him at the end.',
        'ripple': 'stage 1 the altar candles, 2 the pair at the altar ends (12,3)/(21,3), 3 the pair at (10,6)/(23,6), 4 the pair nearest the door (12,9)/(21,9); one stage per frame from the lantern flare, ~0.16 s apart, so it runs out toward you.',
        'lantern_light': 'radius per frame in each frame\'s "lamp" (flares to 40, settles to 24 and stays as his glow).',
        'once': 'plays once per run; if you die and come back he is already standing (candles lit).'}
    json.dump(data, open(os.path.join(ROOT, 'tools', 'malrec', 'entrance.json'), 'w'), indent=1)
    print('wrote tools/malrec/entrance.json and 2 gifs; A', data['takes']['A']['entrance_seconds'], 's, B', data['takes']['B']['entrance_seconds'], 's')

if __name__ == '__main__':
    main()
