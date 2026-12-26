#!/usr/bin/env python3
"""What lives and moves in an area besides monsters, for Godot (godot/screen/fx/life): the animals and where they hide, drips,
falling dirt, chimneys, sparks, dust. The real game builds the area in headless Chrome and this reads its lists.

  python3 tools/godot_export_life.py crossroads rat_tunnel ...
Writes godot/assets/<area>/life.json, water.png (how deep the drawn water is, 1 px per game px; only where there is some) and
nav.png (1 px per 4 px cell, only where rabbits or deer live: 28 x (r + 3d), r for a rabbit and d for a deer: 0 = can't stand there or would pass
through a trunk, 1 = open ground, 2 = partly behind leaves, js/critters2.js fur2Cell). An area without life.json is still.
Positions are in ground.png pixels, like meta.json."""
import base64, io, json, os, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = area.ROOT
area.PORT = int(os.environ.get('PORT', 8778))

LIFE = r"""id=>{
const A=AREAS[id],M=EDGE_STRIP,W=A.w*T,H=A.h*T,AT=AREA_TINT[A.tint],P=o=>({x:o.x+M,y:o.y+M});
const png=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),d=g.createImageData(w,h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const v=fn(x,y),i=(y*w+x)*4;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}g.putImageData(d,0,0);return c.toDataURL('image/png').split(',')[1]};
A.crit=null;areaCritters(A);
// Animals. A rabbit's or deer's hiding spots: every place it is wholly covered (js/critters.js furScout), thinned to one per 12 px.
const spots=(c)=>{const q={kind:c.kind,hx:c.x,hy:c.y,x:c.x,y:c.y};furReady(A,q,true);const out=[];
  q.spots.sort((a,b)=>a.y-b.y||a.x-b.x).forEach(s=>{const d=Math.hypot(s.x-c.x,s.y-c.y);if(d<20||d>210)return;if(out.every(o=>Math.hypot(o[0]-s.x-M,o[1]-s.y-M)>=12))out.push([s.x+M,s.y+M])});return out};
const one=(c,B)=>{const o={kind:c.kind,...P(c),n:c.n||1};if(c.high)o.high=1;if(c.rock)o.rock=1;if(c.tied)o.tied=1;if(c.kind==='crow'&&SONG_ON&&SONG_AREAS.has(B.id))o.song=1;return o};
const critters=(A.critDefs||[]).map(c=>{const o=one(c,A);if(c.kind==='rabbit'||c.kind==='deer')o.spots=spots(c);return o});
// The neighbours' animals past a joined border keep to their spots (js/join.js joinCritters, critPast).
const past=[];(A.joins||[]).forEach(j=>{const B=AREAS[j.to];(B.critDefs||[]).forEach(c=>{const x=c.x-j.dx*T,y=c.y-j.dy*T;
  if(x<-M||y<-M||x>W+M||y>H+M||x>=0&&x<W&&y>=0&&y<H)return;past.push(one(Object.assign({},c,{x,y}),B))})});
const out={under:A.tint==='earth'||A.tint==='vault'?A.tint:'',dark:[...AT.col.split(',').map(Number),1-AT.amb],critters,past,
  drips:A.waterSpots.map(w=>[w.x+M,w.y+M]),chimneys:A.chimneys.map(c=>[c.x+M,c.y+M]),
  fires:A.flames.filter(f=>f.camp&&!f.hid).map(f=>[f.x+M,f.y+M]),
  holes:A.objs.filter(o=>o.kind==='sinkhole').map(o=>[o.x*T+o.w*T/2+M,o.y*T+o.h*T/2+M]),
  // The boar cave: loose earth trickles down the face of a pillar (js/world.js, tint burrow). [x, y, how far to either side]
  pillars:A.tint==='burrow'?A.objs.filter(o=>o.kind==='earth_pillar').map(o=>[(o.x+o.w/2)*T+M,(o.y+o.h)*T-11+M,o.w*T/2-4]):[],
  // The Ring of Ash's embers, the bell tower (js/world.js riteEmbers, js/area.js bellPic)
  rings:A.objs.filter(o=>o.kind==='ash_circle').map(o=>[o.x*T+(o.w||3)*T/2+M,o.y*T+(o.h||3)*T/2+2+M]),
  bells:A.objs.filter(o=>o.kind==='bell_tower').map(o=>{const e=A.trees.find(t=>t.obj===o);return{x:o.x*T+(o.ox||0)+17+M,y:o.y*T-34+23+M,at:[(o.x+(o.w||1)/2)*T+M,(o.y+(o.h||1)/2)*T+M],sort:e.y+M}}),
  mouths:A.objs.filter(o=>o.kind==='crypt_mouth').map(o=>[o.x*T+o.w*T/2+M,(o.y+o.h)*T-8+M]),
  pots:A.objs.filter(o=>o.kind==='campfire'&&o.opt==='pot').map(o=>[o.x*T+8+M,o.y*T-9+M]),
  foxfire:(A.fox||[]).map(f=>[f.x+M,f.y+M,f.ph]),dirt:[],
  // the horses looking out of the stable's stalls: where the picture goes, and the building it is drawn with (things.json)
  stalls:(A.stalls||[]).map((s,i)=>{const e=A.trees.find(t=>t.obj===s.obj);return{x:s.sx+M,y:s.wt+6+M,look:i%STABLE_STALLS.length===STALL3_BACK?'back':s.coat,on:[e.px+M,e.y+M]}}),
  water:[AP.water,AP.waterHi],flood:[AP.flood[1],AP.floodHi],glint:AP.glint};
// Wall faces crumbs can fall from (js/world.js: open floor right under an earth wall or a rat hole).
if(A.tint==='earth')for(let y=1;y<A.h;y++)for(let x=0;x<A.w;x++){const up=A.rows[y-1][x];if((up==='E'||up==='h')&&!blocked(x*T+8,y*T+4))out.dirt.push([x*T+8+M,y*T+4+M])}
const pics={};
if(A.wetV&&A.rows.some(r=>r.includes('~')))pics.water=png(W,H,(x,y)=>{const t=A.rows[y>>4][x>>4],v=A.wetV(x,y);return t==='~'?Math.max(0,Math.min(255,Math.round(v*255))):0});
if(critters.some(c=>c.spots)){const N={};for(const k of ['rabbit','deer']){fur2K=k;const a=N[k]=new Uint8Array(W/FUR_C*H/FUR_C);
  if(critters.some(c=>c.kind===k))for(let y=0,i=0;y<H/FUR_C;y++)for(let x=0;x<W/FUR_C;x++,i++)a[i]=!furOpen(A,x,y)?0:fur2Cell(A,x,y)===3?2:1}
  pics.nav=png(W/FUR_C,H/FUR_C,(x,y)=>28*(N.rabbit[y*W/FUR_C+x]+3*N.deer[y*W/FUR_C+x]))}
return{out,pics}}"""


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
                r = pg.evaluate(LIFE, id)
                pg.close()
                out = os.path.join(ROOT, 'godot', 'assets', id)
                os.makedirs(out, exist_ok=True)
                for n in ('water', 'nav'):
                    f = os.path.join(out, n + '.png')
                    if n in r['pics']:
                        Image.open(io.BytesIO(base64.b64decode(r['pics'][n]))).convert('L').save(f, optimize=True)
                    elif os.path.exists(f):
                        os.remove(f)
                with open(os.path.join(out, 'life.json'), 'w') as f:
                    json.dump({'made_by': 'tools/godot_export_life.py', **r['out']}, f, separators=(',', ':'))
                o = r['out']
                print(id, {k: len(v) for k, v in o.items() if isinstance(v, list)}, [len(c['spots']) for c in o['critters'] if 'spots' in c], sorted(r['pics']))
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:] or ['crossroads', 'rat_tunnel', 'graveyard', 'crypt', 'wolfwood', 'boar_cave', 'chapel', 'town1', 'dungeon1', 'dungeon1_f2'])
