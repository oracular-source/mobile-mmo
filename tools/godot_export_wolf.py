#!/usr/bin/env python3
"""GODOT1 pilot (throwaway): the blight wolf's 8-direction stand, walk, bite and death frames, captured from the web game.

Same approach as tools/godot_export_warrior.py: the game runs in headless Chrome and its own pictures (DIR_IMG.wolf,
MOB_DEATH_IMG.wolf, js/render.js) are saved pixel for pixel; nothing is redrawn.

  python3 tools/godot_export_wolf.py   -> godot/assets/wolf/ (PNGs, wolf.json, preview.png)

Every frame is padded onto one canvas size with the same anchor (the pixel that sits on the wolf's position, its feet),
so Godot uses one offset for everything. The wolf is drawn in 5 views (e, se, ne, s, n); west views are the game's own
mirror of the east ones, saved as their own PNGs. Bites have 4 views (e, s, n, w = e mirrored): the game picks
side/front/back (mobFaceDir), so diagonal directions bite with the side picture.
"""
import base64, functools, io, json, os, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'assets', 'wolf')
PORT = 8773
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
BITE_VIEW = {'s': 's', 'se': 'e', 'e': 'e', 'ne': 'e', 'n': 'n', 'nw': 'w', 'w': 'w', 'sw': 'w'}  # mobFaceDir at 45 deg = side


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# In the page: each frame as {png, ax, ay}: (ax, ay) = the frame pixel that lands on (round(x), round(y)).
# drawDirFrame (render.js): left = round(x)-(sw>>1) (+ox), or mirrored left+sw-w-ox; top = round(y+1)-h+by.
# drawPose (death): left = round(x)-ax, or mirrored round(x)-(w-1-ax-(iw-1-2*(iw>>1))); top = round(y+1)-h+by.
CAPTURE = r"""(arg)=>{
  const DV=DIR_IMG.wolf,out={views:{},bites:{},death:null,errors:[]};if(!DV){out.errors.push('no DIR_IMG.wolf');return out}
  const png=c=>c.toDataURL('image/png');
  const dfr=(im,sw,ox,by,flip)=>({png:png(flip?im.f:im.c),ax:flip?(sw>>1)-sw+im.w+(ox||0):(sw>>1)-(ox||0),ay:im.h-1-(by||0)});
  for(const d of arg.dirs){const p=dirPick(DV,d),sw=p.v.stand.w;
    out.views[d]={stand:dfr(p.v.stand,sw,0,0,p.flip),walk:p.v.walk.map(im=>dfr(im,sw,0,0,p.flip)),sw:sw,flip:p.flip}}
  for(const f of ['e','s','n','w']){const d=f==='w'?'e':f,B=DV.b[d],sw=DV.v[d].stand.w,o={};
    Object.keys(B).forEach(s=>{const F=B[s];if(Array.isArray(F))return;o[s]=dfr(F.im,sw,F.ox,F.by,f==='w')});out.bites[f]=o}
  const iw=IMG.wolf.w,ks=['wolf','wolf_2','wolf_3'].filter(k=>MOB_DEATH_IMG[k]);
  if(ks.length){const D=MOB_DEATH_IMG[ks[0]];out.death={variants:ks,t:D.t,hold:D.hold,fade:D.fade,stay:D.stay,
    e:D.f.map(p=>({png:png(p.im.c),ax:p.ax,ay:p.im.h-1-(p.by||0)})),
    w:D.f.map(p=>({png:png(p.im.f),ax:p.im.w-1-p.ax-(iw-1-2*(iw>>1)),ay:p.im.h-1-(p.by||0)}))}}
  out.sh=DV.sh||null;out.t=mobT('wolf');out.def=TYPES.wolf||null;out.atk=MOBX.atk;out.aggro=AGGRO;
  out.idle=!!(MOB_IDLE_IMG.wolf);return out}"""


def img(u):
    return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')


def main():
    from playwright.sync_api import sync_playwright
    chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    srv = serve()
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
            pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=20000)
            res = pg.evaluate(CAPTURE, {'dirs': DIRS})
            b.close()
    finally:
        srv.shutdown()
    if errors or res['errors']:
        print('problems:', errors, res['errors'])
    write(res)


def write(res):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.png'):
            os.remove(os.path.join(OUT, f))
    # every frame: (name, image, ax, ay)
    F = []
    for d in DIRS:
        V = res['views'][d]
        F.append(('%s_stand_0' % d, V['stand']))
        F += [('%s_walk_%d' % (d, i), q) for i, q in enumerate(V['walk'])]
    for f, B in res['bites'].items():
        F += [('bite_%s_%s' % (f, s), q) for s, q in B.items()]
    D = res['death']
    if D:
        for side in ('e', 'w'):
            F += [('dead_%s_%d' % (side, i), q) for i, q in enumerate(D[side])]
    ims = {n: (img(q['png']), q['ax'], q['ay']) for n, q in F}
    left = max(ax for _, ax, _ in ims.values())
    right = max(im.width - 1 - ax for im, ax, _ in ims.values())
    up = max(ay for _, _, ay in ims.values())
    down = max(im.height - 1 - ay for im, _, ay in ims.values())
    W, H = left + right + 1, up + down + 1
    anchor = [left, up]
    padded = {}
    for n, (im, ax, ay) in ims.items():
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c.paste(im, (left - ax, up - ay))
        c.save(os.path.join(OUT, n + '.png'))
        padded[n] = c

    # shadow(x,y,r): rows y-1,y: x-r..x+r; row y+1: x-r+1..x+r-1; black 50%. No DIR_IMG sh for the wolf, so the game sizes
    # it per view: r = max(3, round(stand width / 2.6)) (render.js), so side views get a long shadow, front/back a short one.
    def shadow(sr):
        sh = Image.new('RGBA', (2 * sr + 1, 3), (0, 0, 0, 0))
        for y in range(3):
            for x in range(2 * sr + 1):
                if y < 2 or 1 <= x <= 2 * sr - 1:
                    sh.putpixel((x, y), (0, 0, 0, 128))
        sh.save(os.path.join(OUT, 'shadow_r%d.png' % sr))
        return sh
    SR = {d: res['sh'] or max(3, int(res['views'][d]['sw'] / 2.6 + 0.5)) for d in DIRS}
    SH = {r: shadow(r) for r in set(SR.values())}

    order = ['wind', 'smear', 'hit', 'rec']
    t = res['t']
    dfn = res['def'] or {}
    lv = 10
    js = {'dirs': {}}
    for d in DIRS:
        bv = BITE_VIEW[d]
        js['dirs'][d] = {'stand': ['%s_stand_0.png' % d],
                         'walk': ['%s_walk_%d.png' % (d, i) for i in range(len(res['views'][d]['walk']))],
                         'bite': ['bite_%s_%s.png' % (bv, s) for s in order if s in res['bites'][bv]],
                         'bite_view': bv, 'mirrored_from_east': res['views'][d]['flip'],
                         'anchor': anchor, 'shadow': 'shadow_r%d.png' % SR[d], 'shadow_offset': [-SR[d], -1]}
    js.update({
        'frame_size': [W, H],
        'anchor_note': 'anchor [x,y] = frame pixel on the wolf position (round(x), round(y)), its feet; same for every frame. '
                       'Godot: Sprite2D centered=false, offset = -anchor.',
        'dead': {'e': ['dead_e_%d.png' % i for i in range(len(D['e']))], 'w': ['dead_w_%d.png' % i for i in range(len(D['w']))],
                 'frame_s': D['t'], 'hold_s': D['hold'], 'fade_s': D['fade'],
                 'note': 'Death faces only left/right (m.dir), not 8 ways. The body lies on the floor layer, holds, then fades. '
                         'Variants in game: %s (only the first exported).' % D['variants']} if D else None,
        'walk_frame_s': 1 / 6,
        'walk_note': '4 frames of 1/6 s (floor(walk*6)%4), walk clock runs only while moving. Frame 0 = the stand picture.',
        'idle_loop': res['idle'],
        'bite': {'order': order, 'wind_s': t[0], 'smear_s': t[1], 'hit_s': t[2], 'rec_s': t[3],
                 'note': 'Wind-up shows for the last wind_s before the bite lands (m.atk < t0); the damage tick starts the swing: '
                         'smear, hit, rec. Lunge: the bite frames slide toward the target def.lunge px (x0.5 smear, x1 hit, '
                         'x0.35 rec; y x0.7) - NOT baked into the PNGs.',
                 'lunge_px': dfn.get('lunge')},
        'speed_px_per_s': dfn.get('spd'),
        'speed_note': 'def.spd (js/data/mobs.js); going home after a leash runs at 1.6x.',
        'attack': {'range_px': dfn.get('reach'), 'swing_interval_s': res['atk'],
                   'damage_at_level_10': round(dfn['dmg'] + dfn['dmgl'] * lv, 1) if dfn else None,
                   'damage_note': '(dmg + dmgl*lv) x random 0.7..1.25, before armour. Interval MOBX.atk = 2 s (slows stretch it).'},
        'hp_at_level_10': dfn['hp'] + dfn['hpl'] * lv if dfn else None,
        'level_range': dfn.get('lv'),
        'aggro_radius_px': dfn.get('aggro'),
        'aggro_note': 'base notice range; x (1 + 0.10 x (mob lv - your lv)) clamped 0.8..1.25. Packs: groupmates within 70 px join. '
                      'Flees at %s of health.' % dfn.get('flee'),
        'dir_rule': {
            'moving': 'mobDir8 on smoothed velocity: angle a = atan2(|vy|,|vx|); <22.5 deg side (e/w), <67.5 diagonal, else n/s; '
                      'stays in its band until 6 deg past the edge (no flicker).',
            'standing_in_fight': 'faces the target with mobFaceDir: |dy| > 1.2|dx| -> s/n, else e/w.',
            'bite': 'mobFaceDir toward the target (e, w, s or n only).',
            'chasing_but_stopped': 'side-on (e or w by m.dir); otherwise keeps last view.'},
        'shadow_note': 'per direction: dirs[d].shadow top-left = wolf position + shadow_offset, under the sprite, black 50%. '
                       'While biting the game sizes it off the bite view (side r=12, front/back r=5).',
        'notes': ['Captured from the web game (DIR_IMG.wolf / MOB_DEATH_IMG.wolf), not redrawn. Pilot only, numbers approximate.',
                  'Stuns/sleep use the old side picture (js/data/sprites.js wolf); not exported.'],
    })
    with open(os.path.join(OUT, 'wolf.json'), 'w') as f:
        json.dump(js, f, indent=1)

    # preview: rows = 8 directions (stand + walk + its bite), last row = death e then w; 4x nearest on ground colour
    Z, gap, G = 4, 2, (58, 64, 44, 255)
    rows = [[d + '_stand_0'] + ['%s_walk_%d' % (d, i) for i in range(4)] + ['bite_%s_%s' % (BITE_VIEW[d], s) for s in order] for d in DIRS]
    if D:
        rows.append(['dead_e_%d' % i for i in range(len(D['e']))] + ['dead_w_%d' % i for i in range(len(D['w']))])
    cols = max(len(r) for r in rows)
    pv = Image.new('RGBA', ((W + gap) * cols * Z, (H + gap) * len(rows) * Z), G)
    for r, R in enumerate(rows):
        for c, n in enumerate(R):
            if n not in padded:
                continue
            cell = Image.new('RGBA', (W, H), G)
            if not n.startswith('dead'):
                r_ = SR[DIRS[r]]
                cell.alpha_composite(SH[r_], (anchor[0] - r_, anchor[1] - 1))
            cell.alpha_composite(padded[n])
            pv.paste(cell.resize((W * Z, H * Z), Image.NEAREST), (c * (W + gap) * Z, r * (H + gap) * Z))
    pv.save(os.path.join(OUT, 'preview.png'))
    print('wrote', OUT, 'frame', W, 'x', H, 'anchor', anchor, 'frames', len(padded))


if __name__ == '__main__':
    main()
