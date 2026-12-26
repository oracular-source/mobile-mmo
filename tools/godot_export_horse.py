#!/usr/bin/env python3
"""Horses for Godot: yours in every colour, the ones in the paddock and the stable's stalls, the white poof, and how every
class sits in the saddle. No drawing code is ported: the real game runs in headless Chrome and its own functions
(js/horse2.js, js/render.js drawMounted, js/mount.js horsePuffDraw, js/town3.js) paint every picture.

  python3 tools/godot_export_horse.py                 -> godot/assets/horse/horse.png + horse.json, and every class's rider
  python3 tools/godot_export_horse.py horse           only the horses and the poof
  python3 tools/godot_export_horse.py wizard bard     only those classes' riders
  ... --port 8805

horse.json `sheets` are like fx.json's (godot/screen/fx/fx_sheet.gd). The ones that matter:
  back_<coat>_<view>   your horse under you: standing, then the 6 trot pictures; views e se s n ne, mirrored for w sw nw
  front_<coat>_<view>  what of it passes in front of you (s, se), reins included; rein_e_<k>, rein_ne: only the reins, where
                       k = how much lower than the tallest this class holds its hands (ride.json `hands`)
  pad_<coat>_<state>   a paddock horse; stall_<coat> a head over a stall door
`bob`: how far you rise on each of those 7 pictures. `t`: how long pictures last; `stall`: the stalls' moves [picture, ms].

<class>/ride.json is a hero.json with one clip, `ride` [8 views], split into body and gear the same way (HeroSet.rider in
godot/screen/hero_set.gd reads it): ride.png the body in colour numbers, ride_gear.png every weapon and off hand on one sheet.
Every class is checked against the game's own finished picture, horse, rider, gear and reins together."""
import argparse, base64, json, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
import godot_export_fx as fx
import godot_export_hero as hero

ROOT = area.ROOT
OUT = os.path.join(ROOT, 'godot', 'assets', 'horse')

# The page side of godot_export_fx.py gives shot / rec / pics; ours only lists what to draw.
HEAD = fx.SHEETS[:fx.SHEETS.index('const FAR=')]
HORSES_JS = HEAD + r"""
const flips=(n,w)=>out[n].frames.forEach(f=>{if(f)f.push(w-2*(w>>1)-f[2]-f[0])}); // where it starts when mirrored inside its own w-wide picture
const list=(n,w,L)=>{pics(n,L);flips(n,w)};
const TROT=6,ride=HORSE_ART.ridden;
for(const c of HORSE_COATS){
  for(const st in HORSE_ART[c]){const G=HORSE_ART[c][st];list('pad_'+c+'_'+st,G[0][0].length,G.map((_,i)=>()=>drawHorse(c,[st,i],0,0,1)))}
  const set=c==='chestnut'?'ridden':'ridden_'+c,seven=v=>[[v+'stand',0]].concat([...Array(TROT)].map((_,i)=>[v+'trot',i]));
  for(const v of['e','s','n','se','ne']){const p=v==='e'?'':v+'_';list('back_'+c+'_'+v,ride[p+'stand'][0][0].length,seven(p).map(f=>()=>drawHorse(set,f,0,1,1,'violet')))}}
// Reins and what of the horse passes in front of you: the game's own drawMounted with everything else kept off the canvas.
const REIN=['#1e120a','#d9a77c'],blank=document.createElement('canvas');blank.width=blank.height=32;
const realDraw=drawHorse,realImg=p8Img,keep=[time,horse.coat,RIDE_VIEW.ns,player.x,player.y,player.dir];
const only=(front,fn)=>{const g0=lx;let st='';
  lx={set fillStyle(v){st=v},get fillStyle(){return st},fillRect(x,y,w,h){if(REIN.includes(st)){g0.fillStyle=st;g0.fillRect(x,y,w,h)}},drawImage(){}};
  drawHorse=(set,f,...a)=>{if(front&&f[0].includes('_front_')){const l=lx;lx=g0;realDraw(set,f,...a);lx=l}};
  p8Img=()=>null;try{fn()}finally{drawHorse=realDraw;p8Img=realImg;lx=g0}};
const pim=()=>({c:blank,f:blank,w:15,h:18,by:0,px:new Uint8ClampedArray(15*18*4)});
const seat=(cls,v,front)=>[0,...Array(TROT).keys()].map((i,n)=>()=>{time=100*TROT*HORSE_T.trot/1000+(i+0.5)*HORSE_T.trot/1000;Object.assign(player,{x:0,y:0,dir:1});RIDE_VIEW.ns=v;
  only(front,()=>drawMounted(pim(),n>0,null,cls))});
const hands={};for(const cls in PLAYER15)hands[cls]=Math.max(0,rideInfo(cls).crotch-12);
for(const k of new Set(Object.values(hands)))list('rein_e_'+k,35,seat(Object.keys(hands).find(c=>hands[c]===k),'',false));
list('rein_ne',31,seat('warrior','ne',false));
for(const c of HORSE_COATS){horse.coat=c;for(const v of['s','se'])list('front_'+c+'_'+v,v==='s'?21:31,seat('warrior',v,true))}
[time,horse.coat,RIDE_VIEW.ns,player.x,player.y,player.dir]=keep;
// The poof, with its spot on the ground.
{const t0=time;rec('poof',HORSE.puff,60,t=>{horsePuffs.length=0;time=1000;horsePuffs.push({x:0,y:0,t0:1000-t,s:POOF_SIZE});horsePuffDraw()});horsePuffs.length=0;time=t0}
// The stalls.
const S={},ix=(who,L)=>L.map(([f,ms])=>{const a=S[who]=S[who]||[];if(!a.includes(f))a.push(f);return[a.indexOf(f),ms]});
ix('head',[['rest',0]]);ix('back',[['stand',0]]);
const stall={snort:ix('head',STALL3_SNORT),ear:['L','R'].map(s=>ix('head',STALL3_EAR(s))),backs:STALL3_BACKS.map(b=>ix('back',b)),blow:S.head.indexOf('lift2')};
for(const c of new Set(STABLE_STALLS.map((s,i)=>i===STALL3_BACK?'back':s.coat)))pics('stall_'+c,S[c==='back'?'back':'head'].map(f=>()=>{const im=t3Img(c+'_'+f);lx.drawImage(im.c,im.ox,im.oy)}));
return{sheets:out,coats:HORSE_COATS.map(c=>[c,COAT_NAME[c]]),bob:[0].concat([...Array(TROT).keys()].map(i=>TROT_BY[(i+5)%6])),t:HORSE_T,toss:HORSE_TOSS,step:HORSE_STEP,
  shadow:Object.fromEntries(['','se','s'].map(v=>[v||'e',rideShadow(v)])),stall,hands}}"""

# Goes into godot_export_hero.py's SPLIT in place of its own list of poses: one pose, sitting on the horse, in 8 views.
RIDE = r"""
jobs.length=0;for(const c in clips)delete clips[c];Object.assign(clips,{ride:{},sit:{},dead:{}});
const RC=128,rg=(()=>{const c=document.createElement('canvas');c.width=c.height=RC;return c.getContext('2d',{willReadFrequently:true})})();rg.imageSmoothingEnabled=false;
const ridePic=(v,mode,w,o,lk)=>{const s=[lx,drawHorse,rideBit,drawRein,p8Img],d=v.includes('w')?-1:1,ns=v==='e'||v==='w'?'':v.replace('w','e');
  const pim=side(mode,w,o,lk);let own=null;if(v.length===2){mk=realMk;const real=p8map;try{own=standImg(mode,v,w,o,lk)}finally{mk=fastMk}}
  rg.clearRect(0,0,RC,RC);lx=rg;drawHorse=()=>{};rideBit=()=>null;drawRein=()=>{};p8Img=()=>own;
  try{drawMounted(pim,false,{x:64,y:64,dir:d,coat:'chestnut',saddle:'violet',rv:{ns}},cls)}finally{[lx,drawHorse,rideBit,drawRein,p8Img]=s}
  return toMap(rg.getImageData(0,0,RC,RC).data,RC,RC,-64,-64)};
const standImg=(mode,view,w,o,lk)=>{if(mode.includes('l'))return p8Arm(dress(D.L[view].s,cls,lk),Object.assign({},RAG15_COMMON,PLAYER15[cls].c,p8Lute(lk),dressPal(cls,lk)),view,D.L.arm,cls,'','',w,0);
  const V=(mode.includes('w')?A.V:D)[view];return p8Arm(dress(V.s,cls,lk),Object.assign({},RAG15_COMMON,PLAYER15[cls].c,dressPal(cls,lk)),view,A,cls,w,olOf(o),'',0)};
for(const m of MODES)DIRS.forEach((v,vi)=>add('ride',m,[vi],(w,o,lk)=>ridePic(v,m,w,o,lk)));
"""
MARK = '// ---- split and prove each frame'

# The game's own finished picture: you, on your horse, wearing `eq`.
PROOF = r"""([eq,coat])=>{const E=Object.assign({},inv.equip),keep=[lx,time,horse.coat,RIDE_VIEW.ns,player.x,player.y,player.dir,player.fightT],out=[],N=128;
const c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;
for(const s of['weapon','offhand','chest','head','legs'])inv.equip[s]=eq[s]||null;horse.coat=coat;Object.assign(player,{x:64,y:64});
for(const calm of eq.offhand&&PLAYER_DIRS[CLS].L?[0,1]:[0])P8_KEYS.forEach((v,vi)=>{const n=(vi*3+1)%7;time=100*HORSE_T.trot*6/1000+(Math.max(0,n-1)+0.5)*HORSE_T.trot/1000;
  player.fightT=calm?-99:time;player.dir=v.includes('w')?-1:1;RIDE_VIEW.ns=v==='e'||v==='w'?'':v.replace('w','e');lx=g;g.clearRect(0,0,N,N);drawMounted(playerImg(),n>0);
  const d=g.getImageData(0,0,N,N).data,px=[];for(let i=0;i<N*N;i++)if(d[i*4+3])px.push([i%N-64,Math.floor(i/N)-64,d[i*4]<<16|d[i*4+1]<<8|d[i*4+2]]);
  out.push({mode:(eq.weapon?'w':'')+(calm?'l':eq.offhand?'o':''),v,vi,n,px})});
Object.assign(inv.equip,E);[lx,time,horse.coat,RIDE_VIEW.ns,player.x,player.y,player.dir,player.fightT]=keep;for(const k in IMG)if(/^(p8|rags_)/.test(k))delete IMG[k];return out}"""


def horses(pg):
    R = pg.evaluate(HORSES_JS)
    pics, ix, js = [], {}, {}
    for name, s in R['sheets'].items():
        fr = []
        for f in s['frames']:
            if f is None:
                fr.append(0)
                continue
            w, h, ox, oy, d, *mx = f
            if (w, h, d) not in ix:
                ix[(w, h, d)] = len(pics)
                pics.append(Image.frombytes('RGBA', (w, h), base64.b64decode(d)))
            fr.append((ix[(w, h, d)], ox, oy, *mx))
        js[name] = {'fps': s['fps'], 'frames': fr}
    W, H, spot = fx.shelf([p.size for p in pics], 0)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, p in enumerate(pics):
        im.paste(p, spot[i])
    for s in js.values():
        s['frames'] = [0 if f == 0 else [*spot[f[0]], *pics[f[0]].size, *f[1:]] for f in s['frames']]
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, 'horse.png'), optimize=True)
    with open(os.path.join(OUT, 'horse.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_horse.py', **{k: v for k, v in R.items() if k not in ('sheets', 'hands')}, 'sheets': js}, f, separators=(',', ':'))
    print('horse.png %dx%d, %d pictures, %d bytes' % (W, H, len(pics), os.path.getsize(os.path.join(OUT, 'horse.png'))))


def rider(pg, cls):
    assert hero.SPLIT.count(MARK) == 1
    weapons, offs, worn = pg.evaluate(hero.GEAR) if cls not in hero.ONLY else hero.ONLY[cls]
    folder = os.path.join(ROOT, 'godot', 'assets', cls)
    H = json.load(open(os.path.join(folder, 'hero.json')))
    used = {m: [] for m in H['clips']['stand']['f']}
    R = pg.evaluate(hero.SPLIT.replace(MARK, RIDE + MARK), [cls, weapons, offs, worn, used])
    rep = R['report']
    print('%s: %d pictures of the rider compared, wrong: %s' % (cls, rep['compared'], rep['bad'] or 'none'), flush=True)
    parts = {'chest': {}, 'head': {}, 'legs': {}, 'lute': {}}
    for i, q in enumerate(R['pal']):
        for slot, look, c in q['by']:
            parts[slot].setdefault(look, {})[str(i + 1)] = '%06x' % c
    im, rects = hero.pack(R['body'], lambda v: v)
    im.save(os.path.join(folder, 'ride.png'), optimize=True)
    # one gear sheet for all of them
    names, flat, start = list(R['pics']), [], {}
    for n in names:
        start[n] = len(flat)
        flat += R['pics'][n]
    sheets = {}
    if flat:
        g, gr = hero.pack(flat, lambda c: hero.rgb(c) + (255,))
        g.save(os.path.join(folder, 'ride_gear.png'), optimize=True)
        for n in names:
            sheets[n] = {'png': 'ride_gear', 'pics': gr[start[n]:start[n] + len(R['pics'][n])],
                         'frames': {str(i): f['g'][n] for i, f in enumerate(R['frames']) if n in f['g']}}
    same = {i: q for i, q in R['items'].items()}
    differ = [i for i in same if H['items'].get(i) != same[i]]
    if differ:
        print('  LOOK: items unlike hero.json (export that class again?):', differ)
    J = {'made_by': 'tools/godot_export_horse.py', 'height': H['height'], 'hands': pg.evaluate('c=>Math.max(0,rideInfo(c).crotch-12)', cls),
         'palette': ['%06x' % q['base'] for q in R['pal']], 'parts': parts, 'items': R['items'], 'clips': {'ride': R['clips']['ride']},
         'frames': [[f['b'], f['o']] for f in R['frames']], 'body': rects, 'sheets': sheets}
    with open(os.path.join(folder, 'ride.json'), 'w') as f:
        json.dump(J, f, separators=(',', ':'))
    size = sum(os.path.getsize(os.path.join(folder, n)) for n in os.listdir(folder) if n in ('ride.json', 'ride.png', 'ride_gear.png'))
    bad = prove(pg, cls, folder, hero.outfits('' if cls != 'warrior' else cls, weapons, offs, worn, R['items']))
    print('  %d bytes, %d colours; %d finished pictures unlike the game' % (size, len(R['pal']), bad), flush=True)
    return not rep['bad'] and not bad


class Rider(hero.Hero):
    def __init__(self, folder):
        self.js = json.load(open(os.path.join(folder, 'ride.json')))
        self.js['clips']['dead'] = {'lie': {}}
        body, gear = Image.open(os.path.join(folder, 'ride.png')).copy(), os.path.join(folder, 'ride_gear.png')
        self.sheets = {'body': body, **{n: Image.open(gear).copy() for n in list(self.js['sheets'])[:1]}}
        g = next((im for n, im in self.sheets.items() if n != 'body'), None)
        self.px = {'body': body.load(), **{n: g.load() for n in self.js['sheets']}}


def prove(pg, cls, folder, eqs):
    """Horse, rider, gear and reins put together from the files, as actor_view.gd does it, against the game's own picture."""
    A, S = json.load(open(os.path.join(OUT, 'horse.json'))), Image.open(os.path.join(OUT, 'horse.png'))
    R, bad = Rider(folder), 0
    coats = [c for c, _ in A['coats']]

    def put(px, name, i, flip):
        f = A['sheets'][name]['frames'][i]
        if f:
            x, y, w, h, ox, oy, fx_ = f
            for (n, c) in enumerate(S.crop((x, y, x + w, y + h)).get_flattened_data()):
                if c[3]:
                    a, b = n % w, n // w
                    px[(fx_ + w - 1 - a if flip else ox + a, oy + b)] = c[0] << 16 | c[1] << 8 | c[2]
    for k, eq in enumerate(eqs):
        coat = coats[k % 4]
        for r in pg.evaluate(PROOF, [eq, coat]):
            v, flip = r['v'].replace('w', 'e') if r['v'] != 'w' else 'e', 'w' in r['v']
            px = {}
            put(px, 'back_%s_%s' % (coat, v), r['n'], flip)
            for (x, y), c in R.pixels(eq, 'ride', [r['vi']], r['mode']).items():
                px[(x, y + A['bob'][r['n']])] = c
            front = {'s': 'front_%s_s' % coat, 'se': 'front_%s_se' % coat, 'e': 'rein_e_%d' % R.js['hands'], 'ne': 'rein_ne'}.get(v)
            if front:
                put(px, front, r['n'], flip)
            want = {(x, y): c for x, y, c in r['px']}
            if px != want:
                bad += 1
                if bad <= 6:
                    d = [q for q in set(px) | set(want) if px.get(q) != want.get(q)]
                    print('  differs:', eq, r['mode'], r['v'], r['n'], len(d), 'pixels', [(q, hex(px.get(q, 0)), hex(want.get(q, 0))) for q in sorted(d)[:4]])
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', nargs='*', help='horse, or class names; default: everything')
    ap.add_argument('--port', type=int, default=8805)
    a = ap.parse_args()
    area.PORT = a.port
    srv, errors, ok = area.serve(), [], True
    try:
        with sync_playwright() as p:
            for what in a.what or ['horse'] + hero.CLASSES:
                b = p.chromium.launch(executable_path=area.CHROME)
                pg = b.new_page()
                pg.set_default_timeout(600000)
                pg.on('pageerror', lambda e: errors.append(str(e)))
                if what != 'horse':
                    pg.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('%s'))}catch(e){}" % what)
                pg.goto('http://127.0.0.1:%d/index.html?debug' % a.port, wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                if what == 'horse':
                    horses(pg)
                else:
                    ok = rider(pg, what) and ok
                b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
    sys.exit(0 if ok and not errors else 1)


if __name__ == '__main__':
    main()
