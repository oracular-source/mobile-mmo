"""Films Brother Malrec's in-game clips (Art 2, v0.303) from the scenes in film.py and writes GIFs cropped at native game
pixels, enlarged x SCALE by whole pixels (nearest), full colour (255, no dithering), at true speed (30 fps).
Run from the repo root: python3 tools/showcase/malrec_gifs.py [scene ...]   (default: every malrec scene below)
Out: docs/media/clips/v0.303-malrec-<name>.gif
v0.319 (one white eye, lantern back in its spot): python3 tools/showcase/malrec_gifs.py eye  -> v0.319-malrec-eye-{idle,swing,entrance,death}.gif
(JOIN: several scenes in one clip, one after another, each with its own crop, all at the clip's scale)."""
import asyncio, base64, io, os, sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'tools/showcase/film.py')).read().split('async def main')[0]
ns = {'__file__': os.path.join(ROOT, 'tools/showcase/film.py')}; exec(src, ns)
SETUP, AREA = ns['SETUP'], ns['AREA']
SCALE = int(os.environ.get('SCALE', 4))  # the heap clip is long: SCALE=3 keeps it small
# scene: (output name, crop w, h in game pixels, crop centre offset from W.focus)
CLIPS = {'malrecwalk': ('idle-walk', 124, 64, (0, 0)), 'malrecswing': ('swing', 90, 64, (0, 0)),
         'malrecbolt': ('ashbolt', 124, 64, (4, 0)), 'malrecrite': ('rite', 100, 64, (0, 0)),
         'candlewake': ('candlewake', 190, 120, (20, 10)), 'malrecheap': ('death-heap', 120, 90, (0, 0))}
JS = '''([setup])=>{const G=__game,P=G.player,W={};simState.busy=true;eval(setup);const dt=1/30,out=[],foc=[];
  const F=()=>{const f=W.focus||P;return [f.x-camX,f.y-camY]};
  for(let i=0;i<(W.pre||0);i++){if(W.god)P.hp=P.maxhp;time+=dt;update(dt)}floats.length=0;
  for(let i=0;i<W.n;i++){if(W.god)P.hp=P.maxhp;if(i===W.at&&W.act)W.act();(W.acts||[]).forEach(([f,fn])=>{if(f===i)fn()});time+=dt;update(dt);render();out.push(document.querySelector('canvas').toDataURL());foc.push(F())}
  return {shots:out,foc:foc,S:S}}'''
CLIPS.update({'malrecswingl': ('swing-left', 90, 64, (0, 0)), 'malrecbolt2': ('ashbolt', 120, 72, (4, -4)),
              'candlewake2': ('candlewake', 120, 72, (10, -4))})
SETUP['malrecbolt2'], AREA['malrecbolt2'] = SETUP['malrecbolt'], AREA['malrecbolt']
SETUP['candlewake2'], AREA['candlewake2'] = SETUP['candlewake'], AREA.get('candlewake', 'dungeon1_f2')
# v0.319 eye clips: a blink and a glance forced at set frames (the game rolls them every 3-6 s), the entrance cropped on
# him (the walk-up skipped), and his death with the eye leaving the hood into the finale's eye (bosses held still).
_blink = "m.eyeS={at:time+99,k:'blink',t0:time,end:time+0.22};"
SETUP['malreceye'] = ns['_mal'] + ("m.state='idle';P.x=m.x+80;P.y=m.y+4;W.focus={x:m.x+30,y:m.y-8};W.acts=[[20,()=>{%s}],[45,()=>{m.eyeS={at:time+99,k:'r',t0:time,end:time+0.7}}],"
    "[70,()=>{m.state='chase';m.threat={p:999,pet:0};m.atk=99}],[100,()=>{%s}]];W.n=135;") % (_blink, _blink)
SETUP['malreceyeent'] = SETUP['malrecent'].replace('W.focus={x:m.x+8,y:m.y+30};', 'W.focus={x:m.x+4,y:m.y-12};W.pre=40;').replace('W.n=170', 'W.n=150')
SETUP['malreceyedeath'] = ns['_fin'].replace('W.focus={x:m.x,y:m.y+6};', 'W.focus={x:m.x+2,y:m.y-14};') + "W.acts=[[6,()=>killMob(m)],[7,()=>{finale.cd=99;%s}]];W.n=125;" % ns['_hold']
for k in ('malreceye', 'malreceyeent', 'malreceyedeath'): AREA[k] = 'dungeon1_f2'
CLIPS.update({'malreceye': ('eye-idle', 120, 64, (0, 0)), 'malreceyeent': ('eye-entrance', 100, 64, (0, 0)),
              'malreceyedeath': ('eye-death', 100, 72, (0, 0))})
JOIN = {'eye': [('v0.319-malrec-eye-idle', ['malreceye'], 4), ('v0.319-malrec-eye-swing', ['malrecswing', 'malrecswingl'], 5),
                ('v0.319-malrec-eye-entrance', ['malreceyeent'], 5), ('v0.319-malrec-eye-death', ['malreceyedeath'], 5)]}
async def film(scene, save=True):
    name, w, h, (ox, oy) = CLIPS[scene]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=' + AREA.get(scene, 'crypt') + os.environ.get('URLX', ''))
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(1500)
        setup = SETUP[scene].replace('W.focus=m;', 'W.focus={x:m.x,y:m.y-10};')
        if 'W.focus' not in setup: setup += 'W.focus={x:m.x+20,y:m.y-10};'
        r = await pg.evaluate(JS, [setup]); await b.close()
    S = r['S']; frames = []
    fx, fy = r['foc'][0]  # a fixed camera window, from the first frame (camera holds still while simState.busy)
    for s, (cx, cy) in zip(r['shots'], r['foc']):
        im = Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
        x0 = round(cx + ox - w / 2) * S; y0 = round(cy + oy - h / 2) * S
        g = im.crop((x0, y0, x0 + w * S, y0 + h * S)).resize((w, h), Image.NEAREST)
        frames.append(g.resize((w * SCALE, h * SCALE), Image.NEAREST))
    if not save: return frames, errs
    pal = [f.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    out = os.path.join(ROOT, 'docs/media/clips/v0.303-malrec-%s.gif' % name)
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=round(1000 / 30), loop=0, disposal=1)
    print(scene, '->', out, len(frames), 'frames, S', S, 'errors', errs)
def save(frames, out):
    pal = [f.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=round(1000 / 30), loop=0, disposal=1)
    print('->', out, len(frames), 'frames', os.path.getsize(out) // 1024, 'KB')
# v0.322 (death order takes a/b, the walking lantern sway, the eye-first entrance): URLX=&mdeath=a for take a
JOIN['v325'] = [('v0.325-malrec-entrance', ['malreceyeent'], 5)]
JOIN['v324'] = [('v0.324-malrec-entrance', ['malreceyeent'], 5), ('v0.324-malrec-death', ['malreceyedeath'], 5)]
JOIN['v322'] = [('v0.322-malrec-lantern-walk', ['malrecwalk'], 4), ('v0.322-malrec-entrance', ['malreceyeent'], 5)]

# v0.336 (card 0e: floating staff + raised empty sleeve, the finale eye summoning left and right, lantern on the floor while he prays)
JOIN['v332'] = [('v0.336-malrec-staff-walk', ['malrecwalk'], 4), ('v0.336-malrec-staff-swing', ['malrecswing', 'malrecswingl'], 5),
                ('v0.336-malrec-staff-cast', ['malrecbolt2'], 4), ('v0.336-malrec-entrance', ['malreceyeent'], 5),
                ('v0.336-malrec-death-eye', ['malreceyedeath'], 5)]
# round 2 (owner Dec 6 night: arms down, body still in the swing/casts, eye follows the staff, staff lies on the floor while he prays)
JOIN['v338'] = [('v0.341-malrec-staff-walk', ['malrecwalk'], 4), ('v0.341-malrec-staff-swing', ['malrecswing', 'malrecswingl'], 5),
                ('v0.341-malrec-staff-cast', ['malrecbolt2'], 4), ('v0.341-malrec-entrance', ['malreceyeent'], 5)]
JOIN['v338d'] = [('v0.341-malrec-death-eye', ['malreceyedeath'], 5)]
# round 3 (owner Dec 6 late: floating swing over the top, cast arm wiggle, staff swings up slowly with the light, eye veins hang below it)
JOIN['r3'] = [('v0.346-malrec-swing', ['malrecswing', 'malrecswingl'], 5), ('v0.346-malrec-cast', ['malrecbolt2'], 4),
              ('v0.346-malrec-entrance', ['malreceyeent'], 5)]
JOIN['r3d'] = [('v0.346-malrec-death-eye', ['malreceyedeath'], 5)]
# round 4 (owner Dec 6, 21:10: slower swing that never reads upside down, casting tell takes, finale eye ends on you, vein roots).
# The cast takes each need their own URL: URLX=&mcast=a python3 tools/showcase/malrec_gifs.py r4a (b, c likewise)
JOIN['r4'] = [('v0.351-malrec-swing', ['malrecswing', 'malrecswingl'], 5)]
for _t in 'abc': JOIN['r4' + _t] = [('v0.351-malrec-cast-' + _t, ['malrecbolt2', 'malrecrite'], 4)]
SETUP['malreceyedeathlong'] = SETUP['malreceyedeath'].replace('W.n=125', 'W.n=270'); AREA['malreceyedeathlong'] = 'dungeon1_f2'
CLIPS['malreceyedeathlong'] = ('eye-death-long', 100, 72, (0, 0))  # long enough to see the eye settle on you and hold
JOIN['r4d'] = [('v0.351-malrec-death-eye', ['malreceyedeathlong'], 5)]
# round 5 (owner Dec 7): crook lands on you at his real reach, big vestment sleeve lift + squint + lantern glow, softer vein roots
JOIN['r5'] = [('v0.354-malrec-swing', ['malrecswing', 'malrecswingl'], 5), ('v0.354-malrec-cast', ['malrecbolt2', 'malrecrite'], 4),
              ('v0.354-malrec-death-eye', ['malreceyedeathlong'], 5)]
# the lifted vestment sleeves reach further out than the old framing: wider takes of the two casts
for _k, _w in (('malrecbolt2', 140), ('malrecrite', 120)):
    SETUP[_k + 'w'], AREA[_k + 'w'] = SETUP[_k], AREA[_k]; CLIPS[_k + 'w'] = (CLIPS[_k][0] + '-wide', _w, CLIPS[_k][2] + 8, (CLIPS[_k][3][0] - 6, CLIPS[_k][3][1]))
JOIN['r5c'] = [('v0.354-malrec-cast', ['malrecbolt2w', 'malrecritew'], 4)]
JOIN['r6'] = [('v0.356-malrec-cast', ['malrecbolt2w', 'malrecritew'], 4)]  # Dec 7 01:17: sleeves raised only a bit
JOIN['r7'] = [('v0.359-malrec-cast', ['malrecbolt2w', 'malrecritew'], 4)]  # Dec 7 01:34: sleeves grow from the shoulders, gold hem moves with the cuff
JOIN['r8'] = [('v0.364-malrec-cast', ['malrecbolt2w', 'malrecritew'], 4)]  # Dec 11: sleeves 3 px shorter
args = sys.argv[1:] or list(CLIPS)
for sc in args:
    if sc in JOIN:
        for out, scenes, sc_ in JOIN[sc]:
            SCALE = sc_; fr = []
            for s_ in scenes:
                f, e = asyncio.run(film(s_, False)); fr += f; print(s_, 'errors', e)
            save(fr, os.path.join(ROOT, 'docs/media/clips/%s.gif' % out))
    else: asyncio.run(film(sc))
