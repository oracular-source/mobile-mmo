#!/usr/bin/env python3
"""Map importer for the Godot port (GODOT3): builds Godot's area data from a text map (js/data/maps/<area>.js).

It never re-reads the JavaScript with patterns. It runs the web game's own code in node (the data files, js/area.js
and js/join.js, with small stand-ins for the browser), lets the game's own buildAreaGen read the map exactly as the
game does (things lines, packs and camps, the walk map, the 4 px collision grid of HB1, lights, the start spot) and
stops it right before the first painting step. So a rule changed in the game shows up here the next run.

The fine 1 px collision (HB2) is read off the area's drawn pictures in the browser, so node can't make it. It comes
from tools/godot_export_area.py (headless Chrome, the real game): godot/assets/<area>/hit.png. If that file is there,
it goes into area.json too, and this tool prints how it differs from the 4 px grid.

Run from the repo root:  python3 tools/godot_import_map.py crossroads   [--quiet]
Writes godot/game/areas/generated/<area>/area.json. Re-runnable and deterministic (same map in, same bytes out).
Why JSON and not a .tres: the rules layer runs headless (sim, tests, a server later) and only needs plain data;
JSON diffs cleanly, any tool can read it, and it doesn't tie the map to Resource classes that the data layer
(godot/game/data/) is still settling. A .tres wrapper can come later without changing this file's content.
Needs node (any recent) and Pillow (only for hit.png)."""
import hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMAT = 1
ID_RENAME = {'malrec': 'iris'}   # glossary names, as tools/godot_convert_data.py writes them

# Runs inside node. argv: repo root, area id. Prints one JSON object.
HARNESS = r"""
const vm=require('vm'),fs=require('fs'),path=require('path');
const ROOT=process.argv[2],AREA=process.argv[3];
// A browser stand-in: anything the loaded files touch on document/window at load time quietly does nothing.
function black(){const f=function(){};return new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?(()=>0):k==='length'?0:
  k===Symbol.iterator?function*(){}:black(),apply:()=>black(),construct:()=>black(),set:()=>true})}
const sb={console:{log(){},warn(){},error(){},info(){}},document:black(),navigator:{userAgent:'node'},
  location:{search:'?creek2=1&rules=1',hash:'',href:'',pathname:'/'},localStorage:{getItem:()=>null,setItem(){},removeItem(){}},
  performance:{now:()=>0},requestAnimationFrame(){},setTimeout(){},setInterval(){},addEventListener(){},
  Image:function(){return black()},Audio:function(){return black()}};
sb.window=sb;sb.self=sb;vm.createContext(sb);
// The same files, in the same order, as index.html loads them (data, then the parts of the game the area build uses).
const html=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
const KEEP=['js/core.js','js/rng.js','js/save.js','js/map.js','js/path.js','js/world.js','js/critters.js','js/tunnel2.js','js/boarcave4.js','js/town3.js','js/creek2.js','js/area.js','js/chap3.js','js/water2.js','js/water4.js','js/cryptbats.js','js/join.js'];
const files=[];for(const m of html.matchAll(/<script src="([^"?]+)/g))if(m[1].startsWith('js/data/')||KEEP.includes(m[1]))files.push(m[1]);
const loadErr=[];
for(const f of files){try{vm.runInContext(fs.readFileSync(path.join(ROOT,f),'utf8'),sb,{filename:f})}catch(e){loadErr.push(f+': '+String(e))}}
vm.runInContext(`var __A=null;
paintAreaGen=function(A){__A=A;throw {__stop:1}}; // the first painting step: everything before it is the map's data
function __build(id){const g=buildAreaGen(id);try{for(let i=0;i<1e8;i++)if(g.next().done)break}catch(e){if(!e||!e.__stop)throw e}return __A}`,sb);
const out=vm.runInContext(`(()=>{const id=${JSON.stringify(AREA)};if(!MAPS[id])throw new Error('no map '+id);
const A=__build(id),M=MAPS[id];
// Which line made each spawn (spawn / named / rare / pack follower), in file order, as buildAreaGen reads them.
const exitOut=e=>{const o={name:e.name,tx:e.tx,ty:e.ty,to:e.to,at:e.at,land:e.land,rim:e.rim,tiles:[]};
  // What changing areas needs, asked of the game's own functions (js/path.js rimPit, exitTrigger; js/world.js areaSpot).
  if(e.rim){const p=rimPit(A,e);if(!p)throw new Error('exit '+e.name+' is a rim exit with no hole beside it');
    o.pit=OBJECT_HIT[p.kind].map(b=>[p.x*T+b[0],p.y*T+b[1],p.x*T+b[2],p.y*T+b[3]]);
    o.pitC=[p.x*T+p.w*T/2,p.y*T+p.h*T/2];o.pitBox=[p.x*T,p.y*T,(p.x+p.w)*T,(p.y+p.h)*T]}
  else for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++)if(exitTrigger(A,e,x,y))o.tiles.push([x,y]);
  const s=areaSpot(A,e);o.arrive=s?[s.x,s.y]:null;o.join=e.join?e.join.side:'';return o};
const kinds=[];M.things.split('\\n').forEach(line=>{const p=line.split('#')[0].trim().split(/\\s+/);if(!p[0])return;
  if(p[0]==='spawn')kinds.push({k:'spawn',name:p[1]});
  else if(p[0]==='named'){kinds.push({k:'named',name:p[1]});const o=(p.find(s=>s.indexOf('pack=')===0)||'').slice(5);for(let i=0;i<(+o||0);i++)kinds.push({k:'pack',name:'wolf',of:p[1]})}
  else if(p[0]==='rare'&&TYPES[AREA_MOBS[p[1]]])kinds.push({k:'rare',name:p[1]})});
const spawns=A.spawns.map((s,i)=>({line:kinds[i]||{k:'?'},type:s.type,x:s.x,y:s.y,lv:s.lv,group:s.group||null,
  route:s.route||null,lying:s.lying||0,aloof:s.aloof||0,follow:s.follow?A.spawns.indexOf(s.follow):-1,fo:s.fo||null,noRespawn:!!s.noRespawn}));
const types={};A.spawns.forEach(s=>{const t=TYPES[s.type];if(t&&!types[s.type])types[s.type]={name:t.name,lv:t.lv||null,pack:!!t.pack,camp:!!t.camp,
  named:!!t.named,rare:!!t.rare,undead:!!t.undead}});
const hit=Array.from(A.map.hit),wet=Array.from(A.map.wet);
const objs=A.objs.map(o=>({kind:o.kind,x:o.x,y:o.y,w:o.w,h:o.h,blocks:!!o.blocks,ox:o.ox||0,opt:o.opt||'',look:o.look||'',light:o.light||0,
  solid:OBJECT_SOLID[o.kind]||null,hitbox:OBJECT_HIT[o.kind]||null}));
return {loadErr:${JSON.stringify([])},id,name:A.name,w:A.w,h:A.h,T,hitCell:HIT_CELL,hitW:A.map.hitW,
  rows:A.rows0,walk:A.map.orig?Array.from(A.map.orig):[],mapNow:A.map.map(r=>r.slice()),slow:Array.from(A.slow),hit,wet,
  tiles:Object.fromEntries([...new Set(A.rows0.join(''))].sort().map(c=>[c,AREA_TILES[c]])),
  objs,spawns,types,
  named:A.named.map(n=>({name:n.name,type:n.sp.type,x:n.x,y:n.y,spawn:A.spawns.indexOf(n.sp),summon:n.summon||'',key:n.key||''})),
  exits:A.exits.map(exitOut),chests:A.chests.map(c=>({tx:c.tx,ty:c.ty,x:c.x,y:c.y,small:!!c.small})),fogs:A.fogs,
  lights:A.lights.map(l=>({x:l.x,y:l.y,r:l.r,w:l.w||0,c:l.c||0})),
  flames:A.flames.map(f=>({x:f.x,y:f.y,sort_y:f.by,big:f.big?1:0,tiny:f.tiny?1:0,lamp:f.lamp?1:0,camp:f.camp?1:0,kind:f.k||'',look:f.look||''})),
  critters:A.critDefs||[],npcs:(A.folk||[]).map(f=>({kind:f.folk,name:f.name,x:f.x,y:f.y})),holes:A.holes,
  seals:A.seals.map(s=>({x0:s.x0,y0:s.y0,x1:s.x1,y1:s.y1,by:s.by})),locks:(A.locks||[]).map(L=>({x0:L.x0,y0:L.y0,x1:L.x1,y1:L.y1,by:L.by,room:L.room})),
  bars:(A.bars||[]).map(b=>({tx:b.tx,ty:b.ty,id:b.id,from:b.from})),finale:A.finale||null,outStairs:A.outStairs||null,
  start:A.start,meta:{zone:M.zone||null,levels:M.levels||null,tint:M.tint,tintDef:AREA_TINT[M.tint]||null,start:M.start||'',startAt:M.startAt||null,
    rules:M.rules||'',wade:!!M.wade,instance:!!M.instance,enter:M.enter||'',wake:M.wake||'',blend:M.blend||[],
    join:M.join||[],edge:M.edge||[],edgeThin:M.edgeThin||[]}}})()`,sb);
out.loadErr=loadErr;process.stdout.write(JSON.stringify(out));
"""


def run_game_build(area):
    r = subprocess.run(['node', '-', ROOT, area], input=HARNESS, capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        sys.exit('node failed:\n' + r.stderr[-3000:])
    return json.loads(r.stdout)


def rows01(flat, w):
    return [''.join('1' if v else '0' for v in flat[i:i + w]) for i in range(0, len(flat), w)]


def rle_rows(rows):
    """Each row as run lengths, starting with an open run (possibly 0): '0001100' -> [3, 2, 2]."""
    out = []
    for row in rows:
        runs, cur, n = [], '0', 0
        for c in row:
            if c == cur: n += 1
            else: runs.append(n); cur, n = c, 1
        runs.append(n)
        out.append(runs)
    return out


def load_fine_hit(area, w_px, h_px):
    p = os.path.join(ROOT, 'godot', 'assets', area, 'hit.png')
    if not os.path.exists(p):
        return None, None
    from PIL import Image
    im = Image.open(p).convert('L')
    if im.size != (w_px, h_px):
        sys.exit('hit.png is %sx%s, the map is %sx%s px: re-export with tools/godot_export_area.py %s' % (im.size + (w_px, h_px, area)))
    d = im.tobytes()
    rows = [''.join('1' if d[y * w_px + x] < 128 else '0' for x in range(w_px)) for y in range(h_px)]
    return rows, hashlib.sha1(open(p, 'rb').read()).hexdigest()[:12]


def compare(fine, coarse, cell, R, area_rows, objs, T):
    """How the browser's 1 px grid (fine) differs from the 4 px grid this tool builds from the text (coarse)."""
    H, W = len(fine), len(fine[0])
    more = less = 0               # pixels solid only in fine / only in coarse
    by = {}                       # what stands on the tile where they differ
    obj_at = {}
    for o in objs:
        for y in range(o['y'], o['y'] + o['h']):
            for x in range(o['x'], o['x'] + o['w']):
                obj_at[(x, y)] = o['kind']
    for y in range(H):
        cr = coarse[y // cell]
        fr = fine[y]
        for x in range(W):
            f, c = fr[x] == '1', cr[x // cell] == '1'
            if f == c: continue
            tx, ty = x // T, y // T
            what = obj_at.get((tx, ty)) or R['tiles'][area_rows[ty][tx]]['name']
            k = (what, 'fine only' if f else 'text only')
            by[k] = by.get(k, 0) + 1
            if f: more += 1
            else: less += 1
    return more, less, sorted(by.items(), key=lambda kv: -kv[1])


def main(area, quiet=False):
    R = run_game_build(area)
    if R['loadErr']:
        print('warnings while loading the game files in node:', *R['loadErr'], sep='\n  ')
    T, w, h, C = R['T'], R['w'], R['h'], R['hitCell']
    HW = R['hitW']
    coarse = rows01(R['hit'], HW)
    fine, fine_sha = load_fine_hit(area, w * T, h * T)

    # Spawns grouped into camps: a group (pack, camp, named group) is one camp; a spawn on its own is a camp of one.
    spawns, camps, cidx = [], [], {}
    for i, s in enumerate(R['spawns']):
        line = s['line']
        e = {'i': i, 'kind': line['k'], 'map_name': line.get('name', ''), 'type': ID_RENAME.get(s['type'], s['type']), 'x': s['x'], 'y': s['y'],
             'tile': [s['x'] // T, s['y'] // T], 'lv': s['lv'], 'group': s['group']}
        for k in ('route', 'lying', 'aloof', 'fo'):
            if s[k]: e[k] = s[k]
        if s['follow'] >= 0: e['follow'] = s['follow']
        if s['noRespawn']: e['no_respawn'] = True
        spawns.append(e)
        key = s['group'] or ('solo%d' % i)
        if key not in cidx:
            cidx[key] = len(camps)
            camps.append({'id': key, 'members': []})
        camps[cidx[key]]['members'].append(i)
    for c in camps:
        ms = [spawns[i] for i in c['members']]
        c['types'] = sorted(set(m['type'] for m in ms))
        c['count'] = len(ms)
        c['lv'] = [min(m['lv'][0] for m in ms), max(m['lv'][1] for m in ms)]
        c['x'] = round(sum(m['x'] for m in ms) / len(ms), 2)
        c['y'] = round(sum(m['y'] for m in ms) / len(ms), 2)

    objects = []
    for o in R['objs']:
        X, Y = o['x'] * T + o['ox'], o['y'] * T
        e = {'kind': o['kind'], 'tile': [o['x'], o['y']], 'size': [o['w'], o['h']], 'blocks': o['blocks']}
        if o['ox']: e['ox'] = o['ox']
        if o['opt']: e['opt'] = o['opt']
        if o['look']: e['look'] = o['look']
        if o['light']: e['light_tiles'] = o['light']
        if o['blocks']:
            m = o['solid']
            e['footprint'] = [[x, y] for y in range(o['y'], o['y'] + o['h']) for x in range(o['x'], o['x'] + o['w'])
                              if not m or m[y - o['y']][x - o['x']] == '#']
            boxes = o['hitbox'] or [[x * T, y * T, x * T + T, y * T + T] for y in range(o['h']) for x in range(o['w'])
                                    if not m or m[y][x] == '#']
            e['hitbox_px'] = [[X + b[0], Y + b[1], X + b[2], Y + b[3]] for b in boxes]
        objects.append(e)

    md = R['meta']
    join = [{'side': j[0], 'map': j[1], 'dx': j[2], 'dy': j[3], **({'from': j[4]} if len(j) > 4 else {}),
             **({'to': j[5]} if len(j) > 5 else {})} for j in md['join']]
    data = {
        'format': FORMAT,
        'source': 'js/data/maps/%s.js' % area,
        'made_by': 'tools/godot_import_map.py (the game\'s own buildAreaGen in node, up to its first painting step)',
        'units': 'px = game pixels in map space (0,0 = the map\'s top-left corner, no edge margin); tiles = 16 px',
        'id': area, 'name': R['name'], 'tile_px': T, 'size_tiles': [w, h], 'size_px': [w * T, h * T],
        'zone': md['zone'], 'levels': md['levels'], 'tint': md['tint'], 'tint_def': md['tintDef'], 'blend': md['blend'],
        'rules': md['rules'], 'wade': md['wade'], 'instance': md['instance'], 'enter': md['enter'], 'wake': md['wake'],
        'start_exit': md['start'], 'start_at_tile': md['startAt'], 'start_px': [R['start']['x'], R['start']['y']],
        'tiles': R['rows'],
        'legend': {c: {'name': t['name'], 'walk': t['walk'], 'tags': t['tags']} for c, t in R['tiles'].items()},
        'walk_note': 'per tile, as built: 0 open, 2 water, 3 scenery, 5 building/solid object (before seals, bars and joins change any)',
        'walk': [''.join(str(v) for v in R['walk'][i:i + w]) for i in range(0, w * h, w)],
        'slow': rows01(R['slow'], w),
        'collision': {
            'note': 'rows of "0" open / "1" solid. coarse: built from the text (TILE_HIT, OBJECT_HIT, OBJECT_SOLID, HB1 reach rule). '
                    'fine: what the game\'s blocked() reads after HB2 (read off the drawings in the browser), run lengths per row '
                    'starting with an open run; null until tools/godot_export_area.py has made hit.png. Use fine when present.',
            'coarse': {'cell_px': C, 'w': HW, 'h': len(coarse), 'rows': coarse},
            'wet': {'cell_px': C, 'rows': rows01(R['wet'], HW)},
            'fine': None if fine is None else {'cell_px': 1, 'w': w * T, 'h': h * T, 'from': 'godot/assets/%s/hit.png' % area,
                                               'sha1': fine_sha, 'rle': rle_rows(fine)},
        },
        'objects': objects,
        'mob_types': {ID_RENAME.get(k, k): v for k, v in R['types'].items()},
        'spawns': spawns,
        'camps': camps,
        'named': [{**n, 'type': ID_RENAME.get(n['type'], n['type'])} for n in R['named']],
        'exits': [{'name': e['name'], 'tile': [e['tx'], e['ty']], 'to': e['to'], **({'at': e['at']} if e['at'] else {}),
                   **({'land_tile': e['land']} if e['land'] else {}), **({'rim': True, 'pit_px': e['pit'], 'pit_center': e['pitC'], 'pit_box_px': e['pitBox']} if e['rim'] else {}),
                   'trigger_tiles': e['tiles'], 'arrive_px': e['arrive'], **({'joined': e['join']} if e['join'] else {})} for e in R['exits']],
        'exits_note': 'trigger_tiles: every tile where the game\'s exitTrigger is true (joined border: the whole gap). A rim exit has none: you '
                      'walk into its hole (pit_px = the hole\'s hitbox rectangles, pit_center = where a push aims, pit_box_px = where a tap '
                      'counts; js/path.js rimStep). arrive_px: where you step out when you arrive BY this exit (areaSpot, no walking '
                      'direction). land_tile: leaving by this exit puts you there on the other map instead (tiles, times 16).',
        'join': join, 'edge': md['edge'], 'edge_thin': md['edgeThin'],
        'chests': R['chests'], 'fogs_px': R['fogs'], 'lights_px': R['lights'], 'flames_px': R['flames'],
        'flames_note': 'This area\'s own lights and flames (the neighbours\' come from their own files). A flame\'s sort_y here is '
                       'its object\'s foot; the game moves it onto the thing it burns on once the pictures exist (flameLines), '
                       'so the screen takes sort_y and hidden from the export (godot/assets/<area>/meta.json).',
        'critters_px': R['critters'], 'npcs_px': R['npcs'], 'rat_holes': R['holes'],
        'seals': R['seals'], 'lockins': R['locks'], 'bars': R['bars'], 'finale': R['finale'], 'out_stairs': R['outStairs'],
    }
    out_dir = os.path.join(ROOT, 'godot', 'game', 'areas', 'generated', area)
    os.makedirs(out_dir, exist_ok=True)
    # One line per top-level key and per grid row: deterministic, and a map edit shows up as a small diff.
    parts = []
    for k, v in data.items():
        if k in ('tiles', 'walk', 'slow'):
            s = '[\n' + ',\n'.join('  ' + json.dumps(r) for r in v) + '\n ]'
        elif k == 'collision':
            def grid(g, key):
                return '[\n' + ',\n'.join('   ' + json.dumps(r, separators=(',', ':')) for r in g[key]) + '\n  ]'
            sub = ['  "note": ' + json.dumps(v['note']),
                   '  "coarse": {' + ', '.join('"%s": %s' % (a, json.dumps(v['coarse'][a])) for a in ('cell_px', 'w', 'h')) + ', "rows": ' + grid(v['coarse'], 'rows') + '}',
                   '  "wet": {"cell_px": %d, "rows": %s}' % (v['wet']['cell_px'], grid(v['wet'], 'rows'))]
            if v['fine'] is None: sub.append('  "fine": null')
            else:
                f = v['fine']
                sub.append('  "fine": {' + ', '.join('"%s": %s' % (a, json.dumps(f[a])) for a in ('cell_px', 'w', 'h', 'from', 'sha1')) + ', "rle": ' + grid(f, 'rle') + '}')
            s = '{\n' + ',\n'.join(sub) + '\n }'
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            s = '[\n' + ',\n'.join('  ' + json.dumps(r, separators=(',', ':')) for r in v) + '\n ]'
        else:
            s = json.dumps(v, separators=(',', ':'))
        parts.append(' %s: %s' % (json.dumps(k), s))
    path = os.path.join(out_dir, 'area.json')
    with open(path, 'w') as f:
        f.write('{\n' + ',\n'.join(parts) + '\n}\n')

    solid = sum(r.count('1') for r in coarse)
    print('%s: %dx%d tiles, %d objects, %d spawns in %d camps, %d named, %d exits, %d joins, %d lights, %d flames, %d critters'
          % (area, w, h, len(objects), len(spawns), len(camps), len(R['named']), len(R['exits']), len(join), len(R['lights']),
             len(R['flames']), len(R['critters'])))
    print('collision (text, %d px cells): %d solid of %d' % (C, solid, HW * len(coarse)))
    if fine is None:
        print('no godot/assets/%s/hit.png: fine collision left out (run tools/godot_export_area.py %s first)' % (area, area))
    else:
        more, less, by = compare(fine, coarse, C, R, R['rows'], R['objs'], T)
        tot = w * T * h * T
        print('vs hit.png (1 px, from the browser): %d px solid only in hit.png, %d px solid only in the text grid (%.2f%% of %d px differ)'
              % (more, less, 100.0 * (more + less) / tot, tot))
        if not quiet:
            for (what, side), n in by[:14]:
                print('   %-14s %-10s %6d px' % (what, side, n))
    print('wrote', os.path.relpath(path, ROOT))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    main(args[0] if args else 'crossroads', quiet='--quiet' in sys.argv)
