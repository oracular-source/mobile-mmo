#!/usr/bin/env python3
"""GODOT1: an 8-direction animal's stand, walk, idle, bite, stun and death frames, captured from the web game for Godot.

Generalised from the wolf pilot (tools/godot_export_wolf.py now calls this). The game runs in headless Chrome and its own
pictures (DIR_IMG[type], MOB_IDLE_IMG[type], MOB_DEATH_IMG[type], IMG[type], js/render.js) are saved pixel for pixel;
nothing is redrawn or scaled.

  python3 tools/godot_export_mob.py rat        -> godot/assets/rat/ (PNGs, rat.json, preview.png)
  python3 tools/godot_export_mob.py rat beetle ironshell wolf

Every frame is padded onto one canvas size with the same anchor (the pixel that sits on the monster's position, its feet),
so Godot uses one offset for everything. Views are only what the game really has (DIR_IMG[type].v, e.g. e, se, ne, s, n);
a missing west view is the game's own mirror of its east one, saved as its own PNG and flagged mirrored_from_east.
Bites have the views in DIR_IMG[type].b (e, s, n; w = e mirrored): the game picks side/front/back (mobFaceDir).
"""
import base64, functools, io, json, os, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8773
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
ORDER = ['wind', 'smear', 'hit', 'rec']


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# In the page: each frame as {png, ax, ay}: (ax, ay) = the frame pixel that lands on (round(x), round(y)).
# drawDirFrame (render.js): left = round(x)-(sw>>1) (+ox), or mirrored left+sw-w-ox; top = round(y+1)-h+by.
# drawPose (death): left = round(x)-ax, or mirrored round(x)-(w-1-ax-(iw-1-2*(iw>>1))); top = round(y+1)-h+by.
# drawSprite (stun/sleep side picture): left = round(x)-(w>>1) both ways; top = round(y+1)-h.
CAPTURE = r"""(arg)=>{
  const k=arg.type,DV=DIR_IMG[k],out={views:{},bites:{},idle:null,stun:null,death:null,errors:[]};if(!DV){out.errors.push('no DIR_IMG.'+k);return out}
  const png=c=>c.toDataURL('image/png');
  const dfr=(im,sw,ox,by,flip)=>({png:png(flip?im.f:im.c),ax:flip?(sw>>1)-sw+im.w+(ox||0):(sw>>1)-(ox||0),ay:im.h-1-(by||0)});
  out.has=Object.keys(DV.v);out.bviews=Object.keys(DV.b);
  for(const d of arg.dirs){const p=dirPick(DV,d);if(!p.v){out.errors.push('no view for '+d);continue}const sw=p.v.stand.w;
    out.views[d]={stand:dfr(p.v.stand,sw,0,0,p.flip),walk:p.v.walk.map(im=>dfr(im,sw,0,0,p.flip)),sw:sw,flip:p.flip}}
  const bv=Object.keys(DV.b);if(bv.indexOf('e')>=0&&bv.indexOf('w')<0)bv.push('w');
  for(const f of bv){const own=!!DV.b[f],d=own?f:'e',B=DV.b[d],sw=DV.v[d]?DV.v[d].stand.w:DV.v.e.stand.w,o={};
    Object.keys(B).forEach(s=>{const F=B[s];if(Array.isArray(F)){out.errors.push('bite '+d+'.'+s+' is a list, skipped');return}o[s]=dfr(F.im,sw,F.ox,F.by,!own)});
    out.bites[f]={frames:o,mirrored_from_east:!own}}
  const I=MOB_IDLE_IMG[k];
  if(I&&I.d8){const sw=DV.v.e.stand.w,ms=[];let p=0;I.end.forEach(e=>{ms.push(+(e-p).toFixed(3));p=e});
    out.idle={e:I.f.map(im=>dfr(im,sw,0,0,false)),w:(I.w||I.f).map(im=>dfr(im,DV.v.w?DV.v.w.stand.w:sw,0,0,!I.w)),own_w:!!I.w,t:ms,len:I.len,carry:!!I.ce}}
  else if(I)out.errors.push('idle loop is the old side-picture kind (not d8), skipped');
  const S=IMG[k];if(S){const sp=im=>({png:png(im),ax:S.w>>1,ay:S.h-1-(S.by||0)});out.stun={e:sp(S.c),w:sp(S.f),w_px:S.w,h_px:S.h}}
  const iw=S?S.w:DV.v.e.stand.w,ks=[k,k+'_2',k+'_3'].filter(v=>MOB_DEATH_IMG[v]);
  if(ks.length){const D=MOB_DEATH_IMG[ks[0]];out.death={variants:ks,t:D.t,hold:D.hold,fade:D.fade,stay:D.stay,
    alpha:D.f.map(p=>p.a===undefined?1:p.a),
    e:D.f.map(p=>({png:png(p.im.c),ax:p.ax,ay:p.im.h-1-(p.by||0)-(p.im.by||0)})),
    w:D.f.map(p=>({png:png(p.im.f),ax:p.im.w-1-p.ax-(iw-1-2*(iw>>1)),ay:p.im.h-1-(p.by||0)-(p.im.by||0)}))}}
  // Moves of its own (castPlay in js/anim.js, drawn by drawPose like the death): Gnawbone's squeal, the Pale Rat's call.
  const K=MOB_CAST_IMG[k]||{};out.casts={};Object.keys(K).forEach(n=>{const Q=(L,fl)=>L.map(p=>fl?
      {png:png(p.im.f),ax:p.im.w-1-p.ax-(iw-1-2*(iw>>1)),ay:p.im.h-1-(p.by||0)-(p.im.by||0)}:{png:png(p.im.c),ax:p.ax,ay:p.im.h-1-(p.by||0)-(p.im.by||0)});
    const C=K[n];if(!C.r.length)return;if(C.h.length)out.errors.push('cast '+n+' has hold frames, only its release is exported');out.casts[n]={t:C.rt,e:Q(C.r,0),w:Q(C.r,1)};
    // The same move seen from other sides, where it has them (DIR_IMG.c, js/render.js dirCast): Ironshell's pull-in.
    arg.dirs.forEach(d=>{const q=DV.c&&DV.c[d]&&DV.c[d][n],L=q&&q.r;if(!L||!L.length)return;const p=dirPick(DV,d);
      out.casts[n][d]=C.r.map((_,j)=>{const F=L[Math.min(L.length-1,Math.floor(j*L.length/C.r.length))];return dfr(F.im,p.v.stand.w,F.ox,F.by,p.flip)})})});
  // Head-on, climbing out of a wall hole (js/anim.js emergeDraw): x = hole middle - width/2, y = the bottom of the picture.
  const TF=IMG[k+'front'];if(TF&&TF.steps)out.climb=[TF,TF.steps[0]].map(im=>png(im.c));
  out.dsr=Math.max(4,Math.round(iw/2.4));
  out.sh=DV.sh||null;out.t=mobT(k);out.pose_t=MOB_POSES[k]?MOB_POSES[k].t:null;out.def=TYPES[k]||null;out.atk=MOBX.atk;out.wk=DV.wk||null;
  return out}"""


def img(u):
    return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')


def capture(types):
    from playwright.sync_api import sync_playwright
    chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    srv = serve()
    errors, out = [], {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
            pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=20000)
            for t in types:
                out[t] = pg.evaluate(CAPTURE, {'dirs': DIRS, 'type': t})
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors)
    return out


def bite_view(d, have):
    """mobFaceDir: |dy| > 1.2|dx| -> s/n, else e/w; at 45 deg that is the side. Falls back to the side if s/n has no bite."""
    v = d if d in ('s', 'n') else ('w' if 'w' in d else 'e')
    return v if v in have else ('w' if 'w' in d else 'e')


def write(t, res, label=None):
    label = label or t
    OUT = os.path.join(ROOT, 'godot', 'assets', t)
    if res['errors']:
        print(t, 'problems:', res['errors'])
    if not res['views']:
        raise SystemExit('%s: nothing captured' % t)
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.png'):  # the .import files stay, so a re-export keeps Godot's ids
            os.remove(os.path.join(OUT, f))
    F = []
    for d in DIRS:
        V = res['views'][d]
        F.append(('%s_stand_0' % d, V['stand']))
        F += [('%s_walk_%d' % (d, i), q) for i, q in enumerate(V['walk'])]
    for f, B in res['bites'].items():
        F += [('bite_%s_%s' % (f, s), q) for s, q in B['frames'].items()]
    I = res['idle']
    if I:
        for side in ('e', 'w'):
            F += [('idle_%s_%d' % (side, i), q) for i, q in enumerate(I[side])]
    S = res['stun']
    if S:
        F += [('stun_e', S['e']), ('stun_w', S['w'])]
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

    # Moves and the climb keep their own canvas and anchor, so a tall move never changes the body's anchor (SpriteSet's height).
    moves = {}
    for n, C in sorted(res['casts'].items()):
        fr = {'%s_%d' % (s, i): (img(q['png']), q['ax'], q['ay']) for s in DIRS if s in C for i, q in enumerate(C[s])}
        l = max(a for _, a, _ in fr.values()); r = max(im.width - 1 - a for im, a, _ in fr.values())
        u = max(a for _, _, a in fr.values()); dn = max(im.height - 1 - a for im, _, a in fr.values())
        for kf, (im, ax, ay) in fr.items():
            c = Image.new('RGBA', (l + r + 1, u + dn + 1), (0, 0, 0, 0))
            c.paste(im, (l - ax, u - ay))
            c.save(os.path.join(OUT, 'move_%s_%s.png' % (n, kf)))
        moves[n] = {**{s: ['move_%s_%s_%d.png' % (n, s, i) for i in range(len(C[s]))] for s in ('e', 'w', 'se', 's', 'sw', 'nw', 'n', 'ne') if s in C},
                    'frame_s': C['t'], 'frame_size': [l + r + 1, u + dn + 1], 'anchor': [l, u]}
    climb = None
    if res.get('climb'):
        for i, u8 in enumerate(res['climb']):
            im = img(u8)
            im.save(os.path.join(OUT, 'climb_%d.png' % i))
        climb = {'frames': ['climb_%d.png' % i for i in range(len(res['climb']))], 'frame_s': 0.09, 'frame_size': list(im.size),
                 'note': 'Head-on, coming out of a wall hole: left = round(hole middle - width/2), top = round(y - height) (js/anim.js emergeDraw).'}

    # shadow(x,y,r): rows y-1,y: x-r..x+r; row y+1: x-r+1..x+r-1; black 50%. Sized per view unless DIR_IMG has sh:
    # r = max(3, round(stand width / 2.6)) (render.js), so side views get a long shadow, front/back a short one.
    def shadow(sr):
        sh = Image.new('RGBA', (2 * sr + 1, 3), (0, 0, 0, 0))
        for y in range(3):
            for x in range(2 * sr + 1):
                if y < 2 or 1 <= x <= 2 * sr - 1:
                    sh.putpixel((x, y), (0, 0, 0, 128))
        sh.save(os.path.join(OUT, 'shadow_r%d.png' % sr))
        return sh
    SR = {d: res['sh'] or max(3, int(res['views'][d]['sw'] / 2.6 + 0.5)) for d in DIRS}
    BSR = {f: res['sh'] or max(3, int(res['views'][f]['sw'] / 2.6 + 0.5)) for f in res['bites']}
    SH = {r: shadow(r) for r in set(SR.values()) | set(BSR.values()) | ({res['dsr']} if D else set())}

    t = res['t']
    dfn = res['def'] or {}
    lv = 10
    bites = list(res['bites'])
    js = {'dirs': {}}
    for d in DIRS:
        bv = bite_view(d, bites)
        js['dirs'][d] = {'stand': ['%s_stand_0.png' % d],
                         'walk': ['%s_walk_%d.png' % (d, i) for i in range(len(res['views'][d]['walk']))],
                         'bite': ['bite_%s_%s.png' % (bv, s) for s in ORDER if s in res['bites'][bv]['frames']],
                         'bite_view': bv, 'mirrored_from_east': res['views'][d]['flip'],
                         'anchor': anchor, 'shadow': 'shadow_r%d.png' % SR[d], 'shadow_offset': [-SR[d], -1]}
        if I and d in ('e', 'w'):
            js['dirs'][d]['idle'] = ['idle_%s_%d.png' % (d, i) for i in range(len(I[d]))]
    walk_s = [1 / 6] * 4 if not res['wk'] else None
    js.update({
        'type': t,
        'name': dfn.get('name'),
        'views_drawn': res['has'],
        'bite_views_drawn': res['bviews'],
        'views_note': 'views_drawn = the views the game really has; every other direction is a mirror (mirrored_from_east). '
                      'Bites: %s drawn, west = east mirrored; diagonals bite with the side picture.' % res['bviews'],
        'frame_size': [W, H],
        'anchor': anchor,
        'anchor_note': 'anchor [x,y] = frame pixel on the monster position (round(x), round(y)), its feet; same for every frame. '
                       'Godot: Sprite2D centered=false, offset = -anchor.',
        'timing': {
            'note': 'THE one timing table for this monster (seconds). bite = EATK_T (js/anim.js), what the web game plays.',
            'walk_frame_s': walk_s,
            'idle_frame_s': I['t'] if I else None,
            'bite': {s: t[i] for i, s in enumerate(ORDER)},
            'bite_old_pose_t': dict(zip(ORDER, res['pose_t'])) if res['pose_t'] else None,
            'dead_frame_s': D['t'] if D else None, 'dead_hold_s': D['hold'] if D else None, 'dead_fade_s': D['fade'] if D else None,
            'swing_interval_s': res['atk'],
        },
        'dead': {'e': ['dead_e_%d.png' % i for i in range(len(D['e']))], 'w': ['dead_w_%d.png' % i for i in range(len(D['w']))],
                 'frame_s': D['t'], 'hold_s': D['hold'], 'fade_s': D['fade'], 'frame_alpha': D['alpha'],
                 'shadow': 'shadow_r%d.png' % res['dsr'], 'shadow_offset': [-res['dsr'], -1],
                 'note': 'Death faces only left/right (m.dir), not 8 ways. The body lies on the floor layer, holds, then fades; '
                         'its shadow (sized off the old side picture) stays under it at the same alpha. '
                         'Variants in game: %s (only the first exported).' % D['variants']} if D else None,
        'walk_frame_s': 1 / 6,
        'walk_note': '4 frames of 1/6 s (floor(walk*6)%4), walk clock runs only while moving. Frame 0 = the stand picture.',
        'idle_loop': bool(I),
        'idle': {'e': ['idle_e_%d.png' % i for i in range(len(I['e']))], 'w': ['idle_w_%d.png' % i for i in range(len(I['w']))],
                 'frame_s': I['t'], 'loop_s': I['len'], 'w_mirrored_from_east': not I['own_w'],
                 'note': 'Plays instead of the stand picture only while it stands still facing e or w (not diagonals, s or n), '
                         'not attacking, stunned or casting. Each monster starts at its own phase (from its spawn spot). '
                         'Not exported: the "strolling" mix (idle top + walking legs, idleCarry) used while it wanders out '
                         'of a fight%s.' % ('' if I['carry'] else ' (none for this monster)')} if I else None,
        'stun': {'e': 'stun_e.png', 'w': 'stun_w.png', 'size_px': [S['w_px'], S['h_px']],
                 'note': 'Stunned or mezzed (and casting, for casters) the game drops the 8-way views and shows its old one-view side '
                         'picture (IMG[type], js/data/sprites.js / render.js), facing m.dir. Same anchor.'} if S else None,
        'hurt': None,
        'hurt_note': 'The web game has no hurt picture for this monster (no flinch or flash; a hit shows only the number).',
        'bite': {'order': ORDER, 'wind_s': t[0], 'smear_s': t[1], 'hit_s': t[2], 'rec_s': t[3],
                 'note': 'Wind-up shows for the last wind_s before the bite lands (m.atk < t0); the damage tick starts the swing: '
                         'smear, hit, rec. Lunge: the bite frames slide toward the target def.lunge px (x0.5 smear, x1 hit, '
                         'x0.35 rec; y x0.7) - NOT baked into the PNGs.',
                 'lunge_px': dfn.get('lunge'),
                 'shadow_by_view': {f: 'shadow_r%d.png' % r for f, r in BSR.items()}},
        'speed_px_per_s': dfn.get('spd'),
        'speed_note': 'def.spd (js/data/mobs.js); going home after a leash runs at 1.6x.',
        'attack': {'range_px': dfn.get('reach'), 'swing_interval_s': res['atk'],
                   'damage_at_level_10': round(dfn['dmg'] + dfn['dmgl'] * lv, 1) if dfn else None,
                   'damage_note': '(dmg + dmgl*lv) x random 0.7..1.25, before armour. Interval MOBX.atk = 2 s (slows stretch it).'},
        'hp_at_level_10': dfn['hp'] + dfn['hpl'] * lv if dfn else None,
        'level_range': dfn.get('lv'),
        'aggro_radius_px': dfn.get('aggro'),
        'aggro_note': 'base notice range; x (1 + 0.10 x (mob lv - your lv)) clamped 0.8..1.25.' +
                      (' Packs: groupmates within 70 px join.' if dfn.get('pack') else '') +
                      (' Flees at %s of health.' % dfn['flee'] if dfn.get('flee') else ''),
        'dir_rule': {
            'moving': 'mobDir8 on smoothed velocity: angle a = atan2(|vy|,|vx|); <22.5 deg side (e/w), <67.5 diagonal, else n/s; '
                      'stays in its band until 6 deg past the edge (no flicker).',
            'standing_in_fight': 'faces the target with mobFaceDir: |dy| > 1.2|dx| -> s/n, else e/w.',
            'bite': 'mobFaceDir toward the target (e, w, s or n only).',
            'chasing_but_stopped': 'side-on (e or w by m.dir); otherwise keeps last view.'},
        'shadow_note': 'per direction: dirs[d].shadow top-left = monster position + shadow_offset, under the sprite, black 50%. '
                       'While biting the game sizes it off the bite view (bite.shadow_by_view).',
        'notes': ['Captured from the web game (DIR_IMG / MOB_IDLE_IMG / MOB_DEATH_IMG / IMG) by tools/godot_export_mob.py, not redrawn.'],
    })
    if moves:
        js['moves'] = moves
        js['moves_note'] = 'One-shot moves (castPlay): played once over the stand, by m.dir (e, w) unless it has its own picture for the view, each with its own frame_size and anchor.'
    if climb:
        js['climb'] = climb
    with open(os.path.join(OUT, label + '.json'), 'w') as f:
        json.dump(js, f, indent=1)

    # preview: rows = 8 directions (stand + walk + its bite), then idle e/w, then stun e/w + death e/w; 4x nearest on ground colour
    Z, gap, G = 4, 2, (58, 64, 44, 255)
    rows = [[d + '_stand_0'] + ['%s_walk_%d' % (d, i) for i in range(4)] +
            ['bite_%s_%s' % (bite_view(d, bites), s) for s in ORDER] for d in DIRS]
    if I:
        rows.append(['idle_e_%d' % i for i in range(len(I['e']))])
        rows.append(['idle_w_%d' % i for i in range(len(I['w']))])
    if D:
        rows.append((['stun_e', 'stun_w'] if S else []) + ['dead_e_%d' % i for i in range(len(D['e']))])
        rows.append(['dead_w_%d' % i for i in range(len(D['w']))])
    cols = max(len(r) for r in rows)
    pv = Image.new('RGBA', ((W + gap) * cols * Z, (H + gap) * len(rows) * Z), G)
    for r, R in enumerate(rows):
        for c, n in enumerate(R):
            if n not in padded:
                continue
            cell = Image.new('RGBA', (W, H), G)
            r_ = SR[DIRS[r]] if r < len(DIRS) else (res['dsr'] if n.startswith('dead') else SR['e'])
            cell.alpha_composite(SH[r_] if r_ in SH else shadow(r_), (anchor[0] - r_, anchor[1] - 1))
            cell.alpha_composite(padded[n])
            pv.paste(cell.resize((W * Z, H * Z), Image.NEAREST), (c * (W + gap) * Z, r * (H + gap) * Z))
    pv.save(os.path.join(OUT, 'preview.png'))
    print('wrote', OUT, 'frame', W, 'x', H, 'anchor', anchor, 'frames', len(padded),
          'views', res['has'], 'bites', res['bviews'], 'idle', bool(I), 'death', bool(D))


def main(types):
    if not types:
        raise SystemExit('usage: godot_export_mob.py <type> [<type> ...]   (e.g. rat beetle ironshell wolf)')
    res = capture(types)
    for t in types:
        write(t, res[t])


if __name__ == '__main__':
    main(sys.argv[1:])
