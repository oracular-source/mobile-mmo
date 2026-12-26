#!/usr/bin/env python3
"""The wind of an area (js/wind.js) for Godot (godot/screen/wind/): every tree and bush in each frame of its sway, the bent grass,
the dead bushes painted in the ground, the leaves. The real game builds the area in headless Chrome and paints every frame itself.

  python3 tools/godot_export_wind.py                 every windy area (crossroads town1 wolfwood chapel graveyard)
  python3 tools/godot_export_wind.py graveyard       one area; run it after tools/godot_export_area.py + godot_pack_atlas.py
Writes godot/assets/<area>/wind.png (one sheet: the area's standing things at rest AND their sway frames, so trees at rest and trees
in the wind share draw calls and things_atlas.png isn't loaded) and wind.json. Pictures are matched to things.json by its `img` name
(made from the pixels), so a moved tree needs no new export; a new picture simply stands still until this is run again."""
import base64, hashlib, io, json, os, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = area.ROOT
area.PORT = 8783
AREAS = ['crossroads', 'town1', 'wolfwood', 'chapel', 'graveyard']

WIND = r"""id=>{
const A=AREAS[id],M=EDGE_STRIP,W=A.w*T,H=A.h*T,C=WIND_AREA[id];
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c},url=c=>c.toDataURL('image/png').split(',')[1];
windReset(A);
// Standing things: each different picture once, at rest and in its frames (1-6; bushes also mirrored, for a brush from the east).
const seen=new Set(),pics=[];
for(const e of A.trees){const w=e.prop?e.w:e.tree.c.width,h=e.prop?e.h:e.tree.c.height;if(!w||!h)continue;
  if(e.px+M>=W+2*M||e.py+M>=H+2*M||e.px+M+w<=0||e.py+M+h<=0)continue; // never on screen (as the area exporter)
  const c=mk(w,h);c.getContext('2d').drawImage(e.tree.c,e.prop?e.sx:0,e.prop?e.sy:0,w,h,0,0,w,h);
  const u=url(c);if(seen.has(u))continue;seen.add(u);const o={rest:u,how:windHow(e)};pics.push(o);if(!o.how)continue;
  o.brush=e.bush||e.tree.shrub?1:0;o.dead=windDead(e)?1:0;const t2=e.tree.t2||'',k=t2.split('|');
  if(o.how===1){const big=t2.indexOf('deadoakbig')<0&&t2.indexOf('deadgiant')<0?+k[1]:3;o.step=0.11+big*(WIND_BENT.has(t2)?0.025:0.015);
    o.sheds=/^(dead|fir|spruce)/.test(k[0])?0:1;o.loose=/^(oak|birch|poplar)/.test(t2)?1:0}
  o.f=[1,2,3,4,5,6].map(f=>url(windMake(e,f,1).c));if(o.brush)o.m=[1,2,3,4,5,6].map(f=>url(windMake(e,f,-1).c))}
// Dead bushes painted in the ground, each frame with the ground under it.
const flats=windFlats(A).filter(q=>q.x>=-M&&q.y>=-M&&q.x<W+M&&q.y<H+M).map(q=>({x:q.x+M-12,y:q.y+M-12,f:[1,2,3,4,5,6].map(f=>url(windFlatPic(q,f)))}));
// Grass: the tufts with a patch of clean ground beside them (windGrass picks it the first time a gust crosses), and their bent pictures.
camX=0;camY=0;windS.g={x0:0,t0:time,k:1,s:0};windGrass(A);windS.g=null;
const kinds=Object.keys(WIND_TUFT),tufts=(A.windT||[]).filter(t=>t[4]).map(t=>[t[0]+M,t[1]+M,kinds.indexOf(t[2]),t[4][0],t[4][1]]);
const bent=kinds.map(k=>{const a=windTuftPic(k,1),b=windTuftPic(k,2);return{top:a.top,h:a.h,f:[url(a.c),url(b.c)]}});
// Leaves: each turn of each colour this area's wind carries (and what a brushed bush drops).
const sets=[...new Set([C.leaf,'green','dead'])],leaves={};
sets.forEach(s=>{leaves[s]=WIND_LEAF[s].map(p=>WIND_TUMBLE.map(F=>{const c=mk(3,3),g=c.getContext('2d');F.forEach((r,j)=>[...r].forEach((ch,i)=>{if(ch!=='.'){g.fillStyle=p[ch==='a'?0:1];g.fillRect(i,j,1,1)}}));return url(c)}))});
return{gust:{every:C.every,k:C.k,n:C.n,leaf:C.leaf},speed:WIND_V,pad:WP,seq:WIND_SEQ,pics,flats,tufts,bent,leaves}}"""


class Sheet:
    """Pictures packed on shelves, the same pixels only once."""
    def __init__(self):
        self.pics, self.spots = {}, {}

    def add(self, im):
        """-> (key, left, top): the picture trimmed, and how much was trimmed off."""
        bb = im.getchannel('A').getbbox() or (0, 0, 1, 1)
        im = im.crop(bb)
        k = hashlib.sha1(im.tobytes() + bytes(str(im.size), 'ascii')).hexdigest()[:12]   # as godot_export_area.py names them
        self.pics[k] = im
        return k, bb[0], bb[1]

    def pack(self, W):
        x = y = 1
        row = 0
        spots = {'white': (0, 0, 1, 1)}
        y += 1
        for k, im in sorted(self.pics.items(), key=lambda q: (-q[1].height, -q[1].width, q[0])):
            if x + im.width + 1 > W:
                x, y, row = 1, y + row + 1, 0
            spots[k] = (x, y, im.width, im.height)
            x += im.width + 1
            row = max(row, im.height)
        out = Image.new('RGBA', (W, (y + row + 4) // 4 * 4), (0, 0, 0, 0))
        for k, im in self.pics.items():
            out.paste(im, spots[k][:2])
        out.putpixel((0, 0), (255, 255, 255, 255))
        self.spots = spots
        return out


def save(id, r):
    out = os.path.join(ROOT, 'godot', 'assets', id)
    S, png = Sheet(), area.b64img
    pics, pad = {}, r['pad']
    for p in r['pics']:
        im = png(p['rest'])
        if not im.getchannel('A').getbbox():
            continue
        k, ox, oy = S.add(im)
        o = {'at': k}
        if p['how']:
            o.update({'seq': 'full' if p['how'] == 1 else 'bush', 'step': p.get('step', 0.1)})
            o.update({n: 1 for n in ('brush', 'dead', 'sheds', 'loose') if p.get(n)})
            for n in ('f', 'm'):
                if n in p:                               # where a frame goes, from the resting picture's corner
                    o[n] = [(q, x - pad - ox, y - pad - oy) for q, x, y in (S.add(png(u)) for u in p[n])]
        pics['things/%s.png' % k] = o
    flats = [{'x': q['x'], 'y': q['y'], 'f': [S.add(png(u)) for u in q['f']]} for q in r['flats']]
    bent = [{'top': b['top'], 'h': b['h'], 'f': [S.add(png(u)) for u in b['f']]} for b in r['bent']]
    leaves = {s: [[S.add(png(u)) for u in c] for c in v] for s, v in r['leaves'].items()}
    area_px = sum((i.width + 1) * (i.height + 1) for i in S.pics.values())
    sheet = S.pack(1024 if area_px < 1024 * 1500 else 2048)
    sheet.save(os.path.join(out, 'wind.png'))
    at = lambda q: [*S.spots[q[0]], q[1], q[2]]            # x, y, w, h in the sheet, then where it goes
    for o in pics.values():
        o['at'] = S.spots[o['at']]
        for n in ('f', 'm'):
            if n in o:
                o[n] = [at(q) for q in o[n]]
    for L in (flats, bent):
        for q in L:
            q['f'] = [at(u) for u in q['f']]
    data = {'made_by': 'tools/godot_export_wind.py', 'gust': r['gust'], 'speed': r['speed'], 'seq': r['seq'], 'pics': pics, 'flats': flats,
            'tufts': r['tufts'], 'bent': bent, 'leaves': {s: [[at(u) for u in c] for c in v] for s, v in leaves.items()}}
    with open(os.path.join(out, 'wind.json'), 'w') as f:
        json.dump(data, f, separators=(',', ':'))
    things = {t['img'] for t in json.load(open(os.path.join(out, 'things.json')))}
    print('%s: sheet %dx%d, %d KB; %d pictures sway, %d stand still; %d tufts, %d flat bushes; things.json pictures not found: %d of %d' % (
        id, *sheet.size, os.path.getsize(os.path.join(out, 'wind.png')) // 1024, sum('f' in o for o in pics.values()),
        sum('f' not in o for o in pics.values()), len(r['tufts']), len(flats), len(things - set(pics)), len(things)))


def main(areas):
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for id in areas:
                pg = b.new_page(viewport={'width': 390, 'height': 844})
                pg.set_default_timeout(300000)
                pg.on('pageerror', lambda e: errors.append(str(e)))
                pg.goto('http://127.0.0.1:%d/index.html?debug&old3=1&road3=1&grass3=1&tun4=1&creek2=1&water4=1&crypt4=1&boar4=1&film&area=%s' % (area.PORT, id), wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                t0 = time.time()
                while not pg.evaluate(area.WAIT_JS, id):
                    if time.time() - t0 > 90:
                        pg.evaluate("id=>{(AREAS[id].joins||[]).forEach(j=>buildArea(j.to))}", id)
                        pg.wait_for_function('id=>(AREAS[id].joins||[]).every(j=>j.on)', arg=id)
                        break
                    time.sleep(0.5)
                time.sleep(1)
                pg.evaluate('simState.busy=true')          # the game stands still while its trees are painted
                r = pg.evaluate(WIND, id)
                pg.close()
                save(id, r)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:] or AREAS)
