#!/usr/bin/env python3
"""Every picture of a monster, captured from the web game for Godot: stands, walks and idles in 8 directions, attacks,
casts, moves of its own (howl, wail, getting up), stun and death. One sheet and one timing table per look.

  python3 tools/godot_export_mob.py wolf boar cskel     (types from js/data/mobs.js)
  -> godot/assets/<look>/<look>.png + <look>.json, preview.png     (look = the type's picture, e.g. cskel -> skel)

  python3 tools/godot_export_mob.py rat        -> godot/assets/rat/ (PNGs, rat.json, preview.png)
  python3 tools/godot_export_mob.py rat beetle ironshell wolf
  python3 tools/godot_export_mob.py --pets     -> pet, minion, earth, fire, blade: what the pet classes call up. Those have one
                                                  side picture, left and right (write_pet).

The game runs in headless Chrome and tools/godot_mob_capture.js saves its own pictures pixel for pixel; nothing is redrawn
or scaled. Frames are cut to their drawn pixels and packed; each remembers where it sat, so in Godot (screen/sprite_set.gd)
every frame is one canvas with the same anchor (the pixel on the monster's feet) and a whole monster is one texture.

The json: `rects` name -> [x, y, w, h, left, top] on the sheet and on the canvas; `dirs` the 8 views; `timing` in seconds;
`moves` one-shot moves (views: e/w or all 8); `casts` the pose while a cast bar fills (`hold`) and after it (`release`).
Bites, casts and moves without a view for a direction fall back to the side. Views the game mirrors are saved as pictures.
"""
import base64, functools, hashlib, io, json, os, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8773
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
LOOK_RENAME = {'malrec': 'iris'}      # glossary names in new files; the web keeps its old ids
SHEET_W = 512


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def img(u):
    return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')


def capture(types, code=None):
    from playwright.sync_api import sync_playwright
    chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    pets = code is not None
    code = code or open(os.path.join(ROOT, 'tools', 'godot_mob_capture.js')).read()
    srv = serve()
    errors, out = [], {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
            pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=60000)
            for t in types:
                out[t] = pg.evaluate(code, t if pets else {'dirs': DIRS, 'type': t})
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors)
    return out


def shadow(sr):
    """render.js shadow(x, y, r): rows y-1 and y are x-r..x+r, row y+1 is one shorter each side; black 50%."""
    sh = Image.new('RGBA', (2 * sr + 1, 3), (0, 0, 0, 128))
    sh.putpixel((0, 2), (0, 0, 0, 0))
    sh.putpixel((2 * sr, 2), (0, 0, 0, 0))
    return sh


def pack(pics):
    """name -> picture into one sheet; twins share a place. Tallest first, in rows, 1 px clear between."""
    spots, x, y, row, seen = {}, 0, 0, 0, {}
    for n in sorted(pics, key=lambda n: (-pics[n].height, -pics[n].width, n)):
        im = pics[n]
        key = hashlib.sha1(im.tobytes() + str(im.size).encode()).digest()
        if key in seen:
            spots[n] = spots[seen[key]]
            continue
        seen[key] = n
        if x + im.width > SHEET_W:
            x, y, row = 0, y + row + 1, 0
        spots[n] = (x, y)
        x += im.width + 1
        row = max(row, im.height)
    h = 1 << max(4, (y + row - 1).bit_length())
    sheet = Image.new('RGBA', (SHEET_W, h), (0, 0, 0, 0))
    for n in seen.values():
        sheet.paste(pics[n], spots[n])
    return sheet, spots


def write(t, res):
    look = LOOK_RENAME.get(res['look'], res['look'])
    out = os.path.join(ROOT, 'godot', 'assets', look)
    if res['errors']:
        print(t, 'problems:', res['errors'])
    os.makedirs(out, exist_ok=True)
    keep = {look + '.png', 'preview.png'}
    for f in os.listdir(out):             # old loose frames go; a sheet's .import stays, so a re-export keeps its id
        if f.endswith('.png') and f not in keep or f.endswith('.png.import') and f[:-7] not in keep:
            os.remove(os.path.join(out, f))

    # Cut every frame to its pixels; ax, ay move with it. An empty frame (a corpse still under the floor) keeps one clear pixel.
    ims = {}
    for n, q in res['frames'].items():
        im = img(q['png'])
        bb = im.getchannel('A').getbbox()
        ims[n] = (im.crop(bb), q['ax'] - bb[0], q['ay'] - bb[1]) if bb else (Image.new('RGBA', (1, 1)), 0, 0)
    climb = res.get('climb') or []
    body = {n: v for n, v in ims.items() if n not in climb}
    left = max(ax for _, ax, _ in body.values())
    up = max(ay for _, _, ay in body.values())
    W = left + max(im.width - ax for im, ax, _ in body.values())
    H = up + max(im.height - ay for im, _, ay in body.values())
    srs = {d['sr'] for d in res['dirs'].values()} | {d['bite_sr'] for d in res['dirs'].values()} | {(res.get('dead') or {}).get('sr') or 3}
    pics = {n: v[0] for n, v in ims.items()}
    pics.update({'shadow_r%d' % r: shadow(r) for r in srs})
    sheet, spots = pack(pics)
    sheet.save(os.path.join(out, look + '.png'), optimize=True)
    rects = {}
    for n in sorted(pics):
        x, y = spots[n]
        im = pics[n]
        at = (left - ims[n][1], up - ims[n][2]) if n in body else (0, 0)
        if n in climb:                    # the climb is placed by its picture's top-left: keep the game's own size
            q = img(res['frames'][n]['png'])
            at = (-(ims[n][1]), -(ims[n][2]))
            rects[n] = [x, y, im.width, im.height, at[0], at[1], q.width, q.height]
            continue
        rects[n] = [x, y, im.width, im.height, at[0], at[1]]

    T, dfn = res['t'], res['def']
    js = {'type': t, 'look': look, 'name': dfn['name'], 'made_by': 'tools/godot_export_mob.py from js/ (DIR_IMG, MOB_IDLE_IMG, MOB_DEATH_IMG ... and films of code-drawn looks)',
          'sheet': look + '.png', 'canvas': [W, H], 'anchor': [left, up], 'width': res['w_px'], 'height': res['h_px'],
          'floats': bool(dfn.get('float')),
          'keeps_views': res['keep'],
          'keeps_views_note': 'true: stunned or casting it stays in its 8-way views; false: it shows its old side picture (stun)',
          'timing': {'note': 'THE one timing table for this look, in seconds. wind = the last beats before the hit lands (m.atk counts down through it), swing = from the hit tick on.',
                     'wind_s': [round(x, 4) for x in T['wind']], 'swing_s': [round(x, 4) for x in T['swing']],
                     'walk_s': T.get('walk') or [1 / 6] * 4, 'idle_s': T.get('idle')},
          'lunge_px': res.get('lunge_px', dfn.get('lunge') or 0), 'lunge': res['lunge'],
          'dirs': {}, 'moves': {}, 'casts': {}}
    for d in DIRS:
        q = res['dirs'][d]
        js['dirs'][d] = {'stand': q['stand'], 'walk': q['walk'], 'idle': q.get('idle') or [], 'wind': q['wind'], 'swing': q['swing'],
                         'bite_view': q['bite_view'], 'shadow_r': q['sr'], 'bite_shadow_r': q['bite_sr'], 'mirrored': q['flip']}
    if res.get('stun'):
        js['stun'] = res['stun']
    for n, m in sorted(res['moves'].items()):
        js['moves'][n] = {'frame_s': m['t'], 'views': m['views'], **({'alpha': m['alpha']} if m.get('alpha') else {})}
    for n, c in sorted(res['casts'].items()):
        js['casts'][n] = {k: c[k] for k in ('hold', 'release', 'release_s', 'loop', 'up', 'hold_s') if c.get(k)}
    if res.get('bolt_from'):
        js['bolt_from'] = res['bolt_from']
    if res.get('lying'):
        js['lying'] = res['lying']
    if climb:
        js['climb'] = {'frames': climb, 'frame_s': 0.09,
                       'note': 'Head-on, coming out of a wall hole: left = round(hole middle - width/2), top = round(y - height) (js/anim.js emergeDraw).'}
    D = res.get('dead')
    if D:
        js['dead'] = {'e': D['e'], 'w': D['w'], 'frame_s': D['t'], 'hold_s': D['hold'], 'fade_s': D['fade'], 'stay': bool(D.get('stay')),
                      'shadow_r': D['sr'], **({'alpha': D['alpha']} if any(a != 1 for a in D.get('alpha') or []) else {})}
    js['rects'] = rects
    with open(os.path.join(out, look + '.json'), 'w') as f:     # one line per frame and per view, so a re-export diffs small
        big = {'dirs', 'moves', 'casts', 'rects'}
        parts = []
        for k, v in js.items():
            if k in big:
                parts.append(' %s: {\n%s\n }' % (json.dumps(k), ',\n'.join('  %s: %s' % (json.dumps(a), json.dumps(b, separators=(',', ':'))) for a, b in v.items())) if v else ' %s: {}' % json.dumps(k))
            else:
                parts.append(' %s: %s' % (json.dumps(k), json.dumps(v)))
        f.write('{\n' + ',\n'.join(parts) + '\n}\n')
    preview(out, js, pics, rects)
    print('%s -> %s: %d frames, sheet %dx%d %d KB, canvas %dx%d, moves %s, casts %s' % (t, look, len(rects), sheet.width, sheet.height,
          os.path.getsize(os.path.join(out, look + '.png')) // 1024, W, H, sorted(js['moves']), sorted(js['casts'])))


def preview(out, js, pics, rects):
    """Rows: the 8 views (stand, walk, wind, swing), then idles, casts, moves, death; 3x, on ground colour. For looking at only."""
    Z, (W, H), G = 3, js['canvas'], (58, 64, 44, 255)
    rows = [js['dirs'][d]['stand'] + js['dirs'][d]['walk'][:4] + js['dirs'][d]['wind'][-2:] + js['dirs'][d]['swing'] for d in DIRS]
    rows += [js['dirs'][d]['idle'] for d in DIRS if js['dirs'][d]['idle']]
    for c in js['casts'].values():
        rows += [c.get('hold', {}).get(d, []) + c['release'][d] for d in DIRS]
    rows += [v for m in js['moves'].values() for v in m['views'].values()]
    if js.get('dead'):
        rows += [js['dead']['e'], js['dead']['w']]
    rows = [r[:24] for r in rows]
    pv = Image.new('RGBA', (max(len(r) for r in rows) * (W + 2), len(rows) * (H + 2)), G)
    for y, r in enumerate(rows):
        for x, n in enumerate(r):
            pv.alpha_composite(pics[n], (max(0, x * (W + 2) + rects[n][4]), max(0, y * (H + 2) + rects[n][5])))
    Z = min(Z, max(1, 3000 // max(pv.size)))
    pv.resize((pv.width * Z, pv.height * Z), Image.NEAREST).save(os.path.join(out, 'preview.png'))


# js/render.js, the pet's lines in the entity loop: standing = its picture; walking = its two step pictures, or (elementals)
# the picture one pixel lower on every other beat; the sword floats 4 px up and bobs, walking or not, with a small shadow.
PET = r"""(k)=>{const im=IMG[k],png=c=>c.toDataURL('image/png');if(!im)return null;
  return{w:im.w,h:im.h,by:im.by||0,e:[im,...(im.steps||[])].map(q=>png(q.c)),w_:[im,...(im.steps||[])].map(q=>png(q.f)),swing:SWING}}"""
PETS = ['pet', 'minion', 'earth', 'fire', 'blade']


def write_pet(k, R):
    OUT = os.path.join(ROOT, 'godot', 'assets', k)
    os.makedirs(OUT, exist_ok=True)
    floats = k == 'blade'
    W, H = R['w'], R['h'] + 2                       # a row above and below for the bob
    anchor = [W >> 1, H - 1 + 4 if floats else H - 2]  # the pixel on its position: x - (w >> 1), top = y + 1 - h
    js, sets = {'dirs': {}}, {}
    for side, urls in (('e', R['e']), ('w', R['w_'])):
        ims = [img(u) for u in urls]

        def put(name, im, dy):
            c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            c.paste(im, (0, 1 + dy))
            c.save(os.path.join(OUT, name + '.png'))
            return name + '.png'
        stand = put(side + '_stand_0', ims[0], 0)
        if floats:
            up, down = put(side + '_up', ims[0], -1), put(side + '_down', ims[0], 1)
            sets[side] = [stand, down, stand, up, stand]
            walk = []
        elif len(ims) > 2:
            walk = [stand, put(side + '_step_0', ims[1], 0), stand, put(side + '_step_1', ims[2], 0)]
        else:
            walk = [stand, put(side + '_down', ims[0], 1)] * 2
        sr = 2 if floats else max(4, int(W / 2.4 + 0.5))
        js['dirs'][side] = {'stand': [stand], 'walk': walk, 'bite': [], 'anchor': anchor, 'shadow': 'shadow_r%d.png' % sr, 'shadow_offset': [-sr, -1]}
    sh = Image.new('RGBA', (2 * sr + 1, 3), (0, 0, 0, 0))
    for y in range(3):
        for x in range(2 * sr + 1):
            if y < 2 or 1 <= x <= 2 * sr - 1:
                sh.putpixel((x, y), (0, 0, 0, 128))
    sh.save(os.path.join(OUT, 'shadow_r%d.png' % sr))
    js.update({'type': k, 'frame_size': [W, H], 'anchor': anchor, 'walk_frame_s': 1 / 6,
               'views_note': 'One side picture, left and right by the pet\'s dir; no bite, stun or death pictures in the web game.',
               'lunge': {'px': 4, 's': R['swing'], 'out': 0.25,
                         'note': 'A hit slides it px toward its target and back over s seconds, out for the first `out` of it, y x0.7 (js/anim.js petOff).'}})
    if floats:                                       # round(sin(3t)) changes at sin = 0.5
        import math
        a, b = math.asin(0.5) / 3, (math.pi - math.asin(0.5)) / 3
        js['idle'] = {'e': sets['e'], 'w': sets['w'], 'frame_s': [a, b - a, 2 * a, b - a, a]}
    with open(os.path.join(OUT, k + '.json'), 'w') as f:
        json.dump(js, f, indent=1)
    print('wrote', OUT, 'frame', W, 'x', H, 'steps' if len(R['e']) > 2 else 'floats' if floats else 'bobs')


def main(types):
    if types == ['--pets']:
        for t, res in capture(PETS, PET).items():
            write_pet(t, res)
        return
    if not types:
        raise SystemExit('usage: godot_export_mob.py <type> [<type> ...]   (e.g. rat wolf cskel zealot)')
    res = capture(types)
    for t in types:
        write(t, res[t])


if __name__ == '__main__':
    main(sys.argv[1:])
