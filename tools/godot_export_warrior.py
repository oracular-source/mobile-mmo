#!/usr/bin/env python3
"""GODOT1 pilot: the Warrior's 8-direction standing and walking frames, captured from the web game itself.

No drawing code is ported: the game is opened in headless Chrome as a fresh level-1 Warrior with his starting gear,
and the game's own p8Img (js/render.js) builds each direction's pictures; we save those canvases pixel for pixel.

  python3 tools/godot_export_warrior.py            -> godot/assets/warrior/ (PNGs, warrior.json, preview.png)
  python3 tools/godot_export_warrior.py --chrome /usr/bin/google-chrome   (default if it exists)

Re-runnable: it rewrites the whole folder's frames each time.
Every frame is padded onto one canvas size with the same anchor (the pixel that sits on the player's position, his feet),
so Godot can use one offset for every frame. West views are the game's own drawings (the Warrior has all 8), not flips.
"""
import argparse, base64, functools, io, json, os, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'assets', 'warrior')
PORT = 8772
ARMED = {'weapon': 'rsword', 'offhand': 'ishield'}
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# Runs in the page: for each view, the game's own pictures (stand + the two step frames) as PNG data URLs, plus where
# each picture's anchor is. drawSprite (render.js) puts a picture at x=round(px)-(w>>1), y=round(py+1)-h+by, so the pixel
# (w>>1, h-1-by) lands on (round(px), round(py)). The shadow (render.js shadow(x,y,5)) is centred on round(px)+fo.
CAPTURE = r"""(gear)=>{
  if(gear){Object.assign(inv.equip,gear)}
  const out={equip:Object.assign({},inv.equip),lvl:player.lvl,cls:CLS,views:{},errors:[]};
  const png=c=>c.toDataURL('image/png');
  for(const v of %s){
    const im=p8Img(v);if(!im){out.errors.push('no picture for '+v);continue}
    const fr=q=>({png:png(q.c),w:q.w,h:q.h,by:q.by||0,ax:q.w>>1});
    out.views[v]={stand:fr(im),steps:im.steps.map(fr),fo:im.fo||0}}
  // the walk clock, from the game's own code
  out.walkSrc=walkFrame.toString();out.speed=PSPEED;out.speedNow=pSpeed();
  return out}""" % json.dumps(DIRS)


def img(data_url):
    return Image.open(io.BytesIO(base64.b64decode(data_url.split(',', 1)[1]))).convert('RGBA')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chrome', default='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    srv = serve()
    url = 'http://127.0.0.1:%d/' % PORT
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=a.chrome) if a.chrome else p.chromium.launch()
            ctx = b.new_context(viewport={'width': 390, 'height': 844})
            # a fresh save: nothing but the class pick, so he's a brand-new level-1 Warrior in his starting gear
            ctx.add_init_script("try{if(!sessionStorage.getItem('gx')){localStorage.clear();sessionStorage.setItem('gx','1')}"
                                "localStorage.setItem('ashfen-class',JSON.stringify('warrior'))}catch(e){}")
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(url + 'index.html?debug', wait_until='load')
            pg.wait_for_function('window.__game', timeout=20000)
            pg.evaluate('startGame()')
            pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(ROOT, 'out', 'godot_warrior_game.png'))
            res = pg.evaluate(CAPTURE, None)
            pg.evaluate("g=>Object.assign(inv.equip,g)", ARMED)
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(ROOT, 'out', 'godot_warrior_game_armed.png'))
            res_armed = pg.evaluate(CAPTURE, None)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors)
    write(res, OUT, 'fresh level-1 Warrior, starting gear: nothing in his hands (the game gives no starting weapon)')
    write(res_armed, os.path.join(OUT, 'armed'), "his first weapon and shield equipped: Rusty Sword + Dented Shield (rsword, ishield)")


def write(res, OUT, what):
    if res['errors']:
        print('problems:', res['errors'])
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):  # re-runnable: old frames out
        if f.endswith('.png') and ('_stand_' in f or '_walk_' in f or f in ('shadow.png', 'preview.png')):
            os.remove(os.path.join(OUT, f))

    # one canvas for every frame: anchor at the same pixel everywhere
    frames = {}  # dir -> list of (kind, image, ax, ay)
    for d in DIRS:
        V = res['views'][d]
        L = []
        for kind, q in [('stand', V['stand'])] + [('step', s) for s in V['steps']]:
            L.append((kind, img(q['png']), q['ax'], q['h'] - 1 - q['by']))
        frames[d] = L
    left = max(ax for L in frames.values() for _, _, ax, _ in L)
    right = max(im.width - 1 - ax for L in frames.values() for _, im, ax, _ in L)
    up = max(ay for L in frames.values() for _, _, _, ay in L)
    down = max(im.height - 1 - ay for L in frames.values() for _, im, _, ay in L)
    W, H = left + right + 1, up + down + 1
    anchor = [left, up]

    def pad(im, ax, ay):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c.paste(im, (left - ax, up - ay))
        return c

    js = {'dirs': {}}
    saved = {}
    for d in DIRS:
        stand, a_, b_ = frames[d]
        S, A, B = pad(*stand[1:]), pad(*a_[1:]), pad(*b_[1:])
        files = {'stand': ['%s_stand_0.png' % d], 'walk': ['%s_walk_%d.png' % (d, i) for i in range(4)]}
        # the game's walk: floor(walk*6)%4 -> stand, step a, stand, step b (render.js walkFrame)
        for f, im in [(files['stand'][0], S), (files['walk'][0], S), (files['walk'][1], A), (files['walk'][2], S), (files['walk'][3], B)]:
            im.save(os.path.join(OUT, f))
        saved[d] = [S, S, A, S, B]
        fo = res['views'][d]['fo']
        js['dirs'][d] = dict(files, anchor=anchor, shadow_offset=[fo - 5, -1])

    # the shadow: render.js shadow(x,y,5): black at 50%, rows y-1 and y 11 wide (x-5..x+5), row y+1 9 wide
    sh = Image.new('RGBA', (11, 3), (0, 0, 0, 0))
    for y in range(3):
        for x in range(11):
            if y < 2 or 1 <= x <= 9:
                sh.putpixel((x, y), (0, 0, 0, 128))
    sh.save(os.path.join(OUT, 'shadow.png'))

    js.update({
        'frame_size': [W, H],
        'anchor_note': 'anchor [x,y] = the pixel of every frame that sits on the player position (round(x), round(y)): his feet. '
                       'Same for every frame and direction. In Godot: Sprite2D centered=false, offset = -anchor.',
        'walk_frame_s': 1 / 6,
        'walk_note': 'walk = 4 frames of 1/6 s each (stand, left step, stand, right step), a 2/3 s loop; the walk clock runs '
                     'only while moving (player.walk += dt in moveToward) and is NOT reset on stopping, so the next walk '
                     'picks up mid-cycle. Standing = the single stand frame (no idle animation, no bob).',
        'stand_frame_s': None,
        'speed_px_per_s': res['speed'],
        'speed_note': 'PSPEED = 34 game px/s on foot (js/state.js); buffs, mount, slows multiply it (pSpeed).',
        'dir_rule': {
            'order_from_east_clockwise_y_down': ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne'],
            'how': 'Each drawn frame: d = position change since last frame; v = v*0.7 + d*0.3 (smoothed per frame, so tap-to-walk '
                   'tile steps do not flicker). If moving and |v| > 0.15 px/frame: index = round(atan2(vy, vx) / 45deg) mod 8 '
                   '(y down, so +y is south). 8 equal 45-degree sectors centred on each direction; no hysteresis beyond the '
                   'smoothing. A jump over 8 px in one frame (teleport, zone change) resets v and keeps the facing.',
            'standing': 'Standing keeps the last facing; if an attack turned him left/right (player.dir) against a side-ish '
                        'facing, it flips to the mirror (e<->w, se<->sw, ne<->nw). Fresh spawn faces se (sw if dir<0).',
        },
        'shadow': {'file': 'shadow.png', 'size': [11, 3], 'color': 'black at 50% alpha',
                   'placement': 'drawn under the sprite; shadow.png top-left = player position + dirs[d].shadow_offset '
                                '(centre column is the feet column, fo, measured from the standing picture)'},
        'gear': res['equip'], 'set': what, 'level': res['lvl'],
        'notes': ['Captured from the web game (js/render.js p8Img), not redrawn. West views are the game\'s own drawings.',
                  'The game draws the sprite at y+1 and the anchor maths already includes it (feet pixel on round(y)).',
                  'Walk frames 0 and 2 are the stand picture; repeated as files so Godot plays a plain 4-frame loop.',
                  'Attacks, casts, sitting and riding are not in this export.'],
    })
    with open(os.path.join(OUT, 'warrior.json'), 'w') as f:
        json.dump(js, f, indent=1)

    # preview: rows = directions, columns = stand + 4 walk frames, 4x nearest, on a ground colour with the shadow
    Z, gap = 4, 2
    pv = Image.new('RGBA', ((W + gap) * 5 * Z, (H + gap) * 8 * Z), (58, 64, 44, 255))
    for r, d in enumerate(DIRS):
        for c, im in enumerate(saved[d]):
            cell = Image.new('RGBA', (W, H), (58, 64, 44, 255))
            o = js['dirs'][d]['shadow_offset']
            cell.alpha_composite(sh, (anchor[0] + o[0], anchor[1] + o[1]))
            cell.alpha_composite(im)
            pv.paste(cell.resize((W * Z, H * Z), Image.NEAREST), (c * (W + gap) * Z, r * (H + gap) * Z))
    pv.save(os.path.join(OUT, 'preview.png'))
    print('wrote', OUT, 'frame', W, 'x', H, 'anchor', anchor, 'gear', res['equip'])


if __name__ == '__main__':
    main()
