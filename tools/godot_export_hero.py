#!/usr/bin/env python3
"""Every player class in every pose for Godot, with its gear as layers (GODOT2 "gear as layers").

No drawing code is ported: the game runs in headless Chrome and its own functions (js/render.js p8Arm, p8Swing, mkRags,
js/anim.js deathImgs) build every picture; this splits each one into layers and packs them.

  python3 tools/godot_export_hero.py            -> all 14 classes: godot/assets/<class>/ hero.json, acts.json, body.png,
                                                   <item>.png, preview.png; then the class picker's sheet
  python3 tools/godot_export_hero.py wizard     one class (or several)
  ... --proof      also rebuilds the finished pictures through the game's own play path (p8Img, p8Pose, playerImg, with
                   gear worn) and compares every pixel
  ... --faces      only the class picker's sheet (godot/assets/icons/classes.png), from the classes already exported

Layers:
  body.png     his body, one byte per pixel: a colour number (0 = nothing). hero.json `palette` turns numbers into colours,
               and `parts` lists the numbers a worn chest, head or legs look repaints. So every outfit is this one sheet
               and a 1-row palette: a look that recolours the body is a body variant, without a sheet per mix.
  <item>.png   one sheet per weapon and shield picture, only the pixels that show past the body in that pose.
A finished frame = the body, then the gear parts in the frame's order ("ow" = off hand, then weapon). Some poses thread one
between the other's outline and its face; that gear then has two parts there ("owo").
The body depends on what his hands hold (nothing, weapon, shield, both), so those are four `modes`. Every frame of every
clip, outfit colour and gear picture is put back together in the page and compared with the game's picture before writing.
A Bard with a lute has two more modes, `l` and `wl`: he holds it while calm (its colours are in his palette, `parts.lute`)
and his rapier hangs at his hip. In a fight it goes on his back and the four usual modes apply.

  acts.json    which clip each ability plays, so ActorView needs no class rules of its own. Found by pressing every button
               in the game (animPlayer), bare and armed, with every level 10+ choice, and noting what it drew:
               acts[ability][choice, "" = none][mode, "*" = all] = {clip} | {cycle: [clips in turn]} |
               {clip, hold: aim / heal / buff / summon} (a cast hold: the frame follows the bar, numbers in `hold`).

Not here because the game draws it live (js/fx.js, js/anim.js): the glow on a staff tip, bolts, rings, sparks, shields of
light, the blade drawn again over a monster in front of him.
"""
import argparse, functools, json, os, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8774
CLASSES = ['druid', 'warrior', 'rogue', 'necro', 'cleric', 'enchanter', 'paladin', 'shadowknight', 'wizard', 'magician', 'ranger', 'monk',
           'shaman', 'bard']
# A class wears everything it can use (GEAR below). The Warrior keeps the first slice's list: what he can find in the crossroads and
# the rat tunnel. Take his line out to give him the bosses' swords too.
ONLY = {'warrior': [['rsword', 'axe', 'gwblade'], ['ishield', 'kite'],
                    ['tunic', 'ringmail', 'gravemail', 'cap', 'coif', 'mosscap', 'gwhelm', 'legs', 'gdbreeches', 'barrowgreaves']]}
# In the page: what this class can use that shows on it. Weapons and off hands with a picture; chest, head and legs with a look.
GEAR = r"""()=>{const mine=s=>Object.keys(ITEMS).filter(i=>ITEMS[i].slot===s&&forMe(i));
return[mine('weapon').filter(i=>WEAPON_LOOKS[ITEMS[i].wt]&&ITEMS[i].look&&CLASS_WEAPON[CLS]),mine('offhand').filter(i=>offLook(CLS,i)),
  ['chest','head','legs'].flatMap(s=>mine(s).filter(i=>slotLook({[s]:i},s)))]}"""


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# Presses every button in the page and notes which drawing it plays (a clip's name here = the move's own name in PLAYER_DIRS).
ACTS = r"""([weapons,offs])=>{const A=PLAYER_DIRS[CLS].arm,real=p8Swing,acts={},used={},say=[],L=PLAYER_DIRS[CLS].L;
const nameOf=(W,G)=>{if(W===A.sw)return'main';if(W===A.cx||W===A.cxe)return'cast';
  for(const g of[A.mv,A.sk,A.ske,A.cs,A.cse].concat(G.set?[G.A.sk]:[]))for(const k in g||{})if(g[k]===W||g[k].no===W)return k;throw new Error('a move with no name')};
const keep=[time,player.lvl,Object.assign({},inv.equip),forkPick];player.lvl=LEVEL_CAP;
for(const m of['','w','o','wo']){if(m.includes('w')&&!weapons.length||m.includes('o')&&!offs.length)continue;
  inv.equip.weapon=m.includes('w')?weapons[0]:null;inv.equip.offhand=m.includes('o')?offs[0]:null;
  for(const f of[null].concat(...MYFORKS.map(f=>f.opts.map(o=>[f.lvl,o.id,f.ab])))){forkPick=f?{[f[0]]:f[1]}:{};applyForks();
    for(const a of AB){if(f&&a.id!==f[2])continue;player.combo=0;const seen=[];let set='',p=null;
      for(let n=0;n<(a.id===C.loadout[0]?4:1);n++){const clips=[],t={x:player.x+20,y:player.y,dead:false,def:{name:'x'}};
        Object.assign(player,{target:t,pose:null,cast:null,sit:false,fd:0,fightT:-99,strumT:0});time+=100;
        p8Swing=(G,W,...q)=>{const c=nameOf(W,G);if(!clips.includes(c))clips.push(c);set=G.set;return real(G,W,...q)};
        if(a.cast>0){player.cast={a,time:a.cast/2,t};p8Pose(null,false);player.cast=null}
        animPlayer(a,t);p=player.pose;const t0=time;for(let e=0.01;e<1.4;e+=0.03){time=t0+e;if(!p8Pose(null,false)&&playerPose(playerImg()))say.push(a.id+' uses an old side picture ('+player.pose.k+')')}
        time=t0;p8Swing=real;for(const k in IMG)if(/^p8/.test(k))delete IMG[k];
        if(clips.length!==1)say.push(a.id+' ['+m+'] plays '+clips.join());seen.push(clips[0])}
      const M=set?m.replace('o','l'):m,uq=[...new Set(seen)],e=uq.length>1?{cycle:uq}:{clip:uq[0]},at=A.cs&&A.cs[uq[0]]&&A.cs[uq[0]].at;
      if(p&&p.k==='cx'&&!at){e.hold=castAimed(a)?'aim':['heal','summon','buff'][castSu(a)]}
      const W=A.sk&&A.sk[uq[0]];if(W&&W.self){e.grow=[];for(let l=a.lvl;l<=LEVEL_CAP;l++){player.lvl=l;const g=growStep(player,a.id);while(e.grow.length<g)e.grow.push(l)}player.lvl=LEVEL_CAP}
      if(a.kind==='detonate')e.face='pet';
      const q=acts[a.id]=acts[a.id]||{},k=f?f[0]+f[1]:'';(q[k]=q[k]||{})[M]=e;(used[M]=used[M]||[]).push(...uq);
      if(CLS==='bard'&&L&&set&&uq[0])(used[M]=used[M]||[]).push(...uq)}}}
// lying in Feign Death: the move ends in it, and getting up has a move of its own (js/anim.js monkRise)
for(const a of AB)if(a.kind==='feign')for(const k of Object.keys(acts[a.id]))for(const m in acts[a.id][k]){const e=acts[a.id][k][m];
  if(A.mv&&A.mv.fd){const f=k&&MYFORKS.find(f=>f.lvl+'a'===k||f.lvl+'b'===k).opts.find(o=>k.endsWith(o.id)).set;e.lie='lying';e.rise=f&&f.standStun?'ps':'fdup';if(f&&f.still)e.still=1;used[m].push('fdup','ps')}else e.lie=e.clip}
for(const a in acts)for(const k in acts[a]){const q=acts[a][k],v=Object.values(q).map(e=>JSON.stringify(e));if(v.every(s=>s===v[0]))acts[a][k]={'*':Object.values(q)[0]}
  if(k&&JSON.stringify(acts[a][k])===JSON.stringify(acts[a]['']))delete acts[a][k]}
[time,player.lvl]=keep;Object.assign(inv.equip,keep[2]);forkPick=keep[3];applyForks();player.pose=null;player.cast=null;player.target=null;
return{used,say:[...new Set(say)],js:{acts,hold:Object.assign({grow:GLOW_GROW,big:[10,20]},CASTD,{frames:CX_HOLD})}}}"""

SPLIT = r"""([cls,weapons,offs,worn,used])=>{
const D=PLAYER_DIRS[cls],A=D.arm,DIRS=P8_KEYS,realMk=mk,first=cls==='warrior';
// Fast pictures: the same pixels without making canvases (tens of thousands of them).
const fastMk=(rows,pal)=>{const h=rows.length,w=rows[0].length,px=new Uint8ClampedArray(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const c=rows[j][i];if(c!=='.'&&pal[c])pxPut(px,w,i,j,rgbaOf(pal[c]))}return{c:null,f:null,w,h,px}};
const K=(x,y)=>(x+200)*1000+y+200;
const toMap=(d,w,h,ox,oy)=>{const m=new Map();for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4;if(d[i+3]){if(d[i+3]!==255)throw new Error('see-through pixel');m.set(K(x+ox,y+oy),d[i]<<16|d[i+1]<<8|d[i+2])}}return m};
const canv=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
// The feet pixel (round(x), round(y)) is 0,0. render.js drawSprite / drawPose: column w>>1, bottom row at y+1-1+by.
const p8map=im=>toMap(im.px,im.w,im.h,-(im.w>>1),1-im.h+(im.by||0));
// A weapon with no colours (so no pixels), so the side pictures (sit, death) keep the body that holds one.
ITEMS.__none=Object.assign({},ITEMS[weapons[0]||'rsword']);const realPal=weaponPal;weaponPal=(c,w)=>w==='__none'?{}:realPal(c,w);
const lkOf=(c,h,l)=>({chest:c,head:h,legs:l});
const looks={chest:Object.keys(GEAR_LOOKS[cls].chest),head:Object.keys(GEAR_LOOKS[cls].head),legs:Object.keys(LEG_LOOKS[cls])};
const N=Math.max(looks.chest.length,looks.head.length,looks.legs.length),SETS=[lkOf(0,0,0)];
for(let i=0;i<N;i++)SETS.push(lkOf(looks.chest[i%looks.chest.length],looks.head[i%looks.head.length],looks.legs[i%looks.legs.length]));
// The lute in a Bard's hands is part of the body picture, so its colours are a look like a chest's. SETS[0] holds the plain one.
const lutes=D.L?[...new Set(offs.map(o=>offLook(cls,o)))]:[];if(lutes.length)SETS.forEach(lk=>lk.lute='0');
if(!first)SETS.length=3; // enough to show the gear doesn't change with the look; SINGLE below still paints every look
const SINGLE=[];for(const p of['chest','head','legs'])for(const k of looks[p])SINGLE.push([p,k,Object.assign(lkOf(0,0,0),lutes.length?{lute:'0'}:{},{[p]:k})]);
for(const l of lutes)if(l!=='0')SINGLE.push(['lute',l,Object.assign(lkOf(0,0,0),{lute:l})]);
const olOf=o=>o?offLook(cls,o):'';
// ---- one picture. mode: what the hands hold ('' w o wo); w, o: the item drawn, or '' to leave it out of the same pose.
const standPic=(mode,view,step,w,o,lk)=>{if(mode.includes('l')){const P=Object.assign({},RAG15_COMMON,PLAYER15[cls].c,p8Lute(lk),dressPal(cls,lk));
    return p8map(p8Arm(dress(D.L[view][step],cls,lk),P,view,D.L.arm,cls,'','',w,{s:0,a:1,b:3}[step]))}
  const V=(mode.includes('w')?A.V:D)[view],pal=Object.assign({},RAG15_COMMON,PLAYER15[cls].c,dressPal(cls,lk));
  return p8map(p8Arm(dress(V[step],cls,lk),pal,view,A,cls,w,olOf(o),'',{s:0,a:1,b:3}[step]))};
const swingPic=(mode,W,view,beat,leg,w,o,lk,lv)=>{const G=mode.includes('l')?{cls,set:'L',D:D.L,A:D.L.arm,wid:'',oid:'',ol:'',lute:lk.lute,hip:w,lk}:
    {cls,set:'',D:mode.includes('w')?A.V:D,A,wid:w,oid:o,ol:olOf(o),lk};
  const P=p8Swing(G,W,view,beat,leg,lv);return toMap(P.im.px,P.im.w,P.im.h,-P.ax,1-P.im.h+(P.im.by||0))};
const sideCache={};
const realOff=offAll;
const side=(mode,w,o,lk)=>{const lute=mode.includes('l'),wid=mode.includes('w')?(w||'__none'):'',bare=mode.includes('o')&&!o, // bare: his hand is ready to hold it, but it isn't drawn
    ol=lute?lk.lute:olOf(o)||(bare?'0':''),off=cls==='bard'?(lute?'L':mode.includes('o')?'B':''):PLAYER15[cls].n?'n':'',k=[wid,ITEMS.__none.look,ITEMS.__none.wt,ol,off,bare,lk.chest,lk.head,lk.legs].join('|');
  if(!sideCache[k]){mk=realMk;if(bare)offAll=im=>im;try{sideCache[k]=mkRags(cls,wid,lk,off,ol)}finally{mk=fastMk;offAll=realOff}}return sideCache[k]};
const spr=(im,x,y,dir,sit)=>{const c=dir<0?im.f:im.c,d=canv(c),top=y-im.h+(im.by||0),m=toMap(d,im.w,im.h,x-(im.w>>1),top+(sit?4:0));
  if(sit)for(const k of[...m.keys()])if(k%1000-200>=top+im.h)m.delete(k);return m}; // sitting: the bottom 4 rows are cut off
const lie={},lieAt=im=>{const L=im.h-(im.by||0);return[L-1-Math.round(L*PDEATH.mid)-8,7-(im.w>>1)]}; // from where a bare 15x18 body lies
const sidePic=(what,i,dir,mode,w,o,lk)=>{const im=side(mode,w,o,lk);if(what==='sit')return spr(im,0,1,dir*WALK_FLIP,true);
  if(i<2)return spr(im,-dir,1,dir,i===1);const Z=deathImgs(im),P=i===2?Z.top:Z.ly,d=canv(dir<0?P.f:P.c);
  if(i===2)return toMap(d,P.w,P.h,dir<0?-(P.w-1-P.ax)+1:-P.ax-1,1-P.h);
  // Lying down, the game centres the turned picture, so a longer weapon slides the whole figure a few pixels: kept as a
  // shift per pair of items (lieAt), and the frame itself is stored with his feet always in the same place.
  const[ax,dy]=lieAt(im),dx=ax*dir;if((mode.includes('w')?w:1)&&(mode.includes('o')?o:1)&&(ax||dy))lie[w+'|'+(mode.includes('l')?'l':o)]=[ax,dy];
  return toMap(d,P.w,P.h,(dir<0?-(P.w-1-P.ax):-P.ax)-dx,PDEATH.dy-P.h-(i===3?1:0)-dy)};
// flat on his back in Feign Death (js/anim.js monkLie), by the way he faced; two breaths
const lyingPic=(v,i,mode,w,o,lk)=>{const p=side(mode,w,o,lk).poses.fdl[i],[dir,dy]=P8_LIE[v],d=canv(dir<0?p.im.f:p.im.c);
  return toMap(d,p.im.w,p.im.h,dir<0?-(p.im.w-1-p.ax):-p.ax,1+dy-p.im.h+(p.im.by||0))};
// ---- the clips
const MODES=(first?['','w','o','wo']:['','w','o','wo','l','wl']).filter(m=>used[m]),clips={},jobs=[];
const add=(clip,mode,idx,fn,w)=>jobs.push({clip,mode,idx,fn,w});
for(const m of MODES)DIRS.forEach((v,vi)=>['s','a','b'].forEach((s,i)=>add('stand',m,[vi,i],(w,o,lk)=>standPic(m,v,s,w,o,lk))));
clips.stand={fo:Object.fromEntries(['','w'].map(m=>[m,DIRS.map(v=>{const V=(m?A.V:D)[v];return feetX(V.s)-(V.s[0].length>>1)})]))};
if(D.L)clips.stand.fo.l=DIRS.map(v=>feetX(D.L[v].s)-(D.L[v].s[0].length>>1));
const EXTRA=PLAYER15[cls].tr||{};
const move=(name,m,W,lv,idle)=>{const n=W.v.s.b.length,q={t:W.T||null};if(W.at){q.at=W.at;q.end={t:W.end.T,beats:W.end.b}}
  if(W.turn)q.turn=W.turn;if(W.free)q.free=1;
  // step: pixels he stands back on each beat; hop: seconds in the air; tr: how far back toward where he jumped from; so: pixels short of the enemy
  if(W.step)q.step=W.step;if(W.hop)q.hop=W.hop;if(EXTRA[name])q.tr=EXTRA[name];if(W.so)q.so={f:W.so.f,d:DIRS.map(v=>W.so.d[v]||[0,0])};
  // The same move can be drawn differently bare-handed (the Rogue's knife: three beats bare, five with a dagger): what differs
  // from the first mode it was drawn in goes in clips[c].m[mode].
  if(!clips[name])clips[name]=q;else{const C=clips[name],d={};for(const k of new Set([...Object.keys(q),...Object.keys(C)]))if(k!=='f'&&k!=='m'&&JSON.stringify(q[k])!==JSON.stringify(C[k]))d[k]=q[k]===undefined?null:q[k];
    if(Object.keys(d).length)(C.m=C.m||{})[m]=d}
  DIRS.forEach((v,vi)=>{for(let b=0;b<n;b++)for(let c=0;c<4;c++){const leg=c?c-1:idle?0:(W.v[v].b[b].l||0);add(name,m,[vi,b,c],(w,o,lk)=>swingPic(m,W,v,b,leg,w,o,lk,lv))}})};
// A spell on himself whose light grows with his level (js/anim.js growStep): the smaller two sizes are clips of their own, name@0 and name@1.
const grows=W=>W.self&&Object.values(W.v).some(v=>v.b.some(b=>(b.x||[]).some(t=>t[3]>0)));
for(const m of MODES){const hw=m.includes('w'),ho=m.includes('o'),K=m.includes('l')?D.L.arm:A,on=id=>used[m].includes(id);
  if(on('main'))move('main',m,hw?A.sw:A.mv.main);
  for(const id of Object.keys(K.mv||{}))if(id!=='main'&&on(id)&&!(K.sk||{})[id])move(id,m,K.mv[id]);
  for(const id of Object.keys(K.sk||{})){if(!on(id))continue;let W=!hw&&K.ske&&K.ske[id]||K.sk[id];if(W.no&&!ho)W=W.no;if(!W.T)W=Object.assign({},W,{T:K.sk[id].T});
    if(grows(W)){move(id+'@0',m,W,0);move(id+'@1',m,W,1)}move(id,m,W,W.self?2:0)}
  for(const id of Object.keys(K.cs||{})){const W=!hw&&A.cse&&A.cse[id]||A.cs[id];if(on(id))move(id,m,W,undefined,!W.at&&!W.kn)}
  if(on('cast'))move('cast',m,!hw&&A.cxe||A.cx,undefined,true);
  if(A.mv&&A.mv.sheath&&lutes.length&&m==='wo')move('sheath',m,A.mv.sheath);
  if(on('fd'))DIRS.forEach((v,vi)=>[0,1].forEach(i=>add('lying',m,[vi,i],(w,o,lk)=>lyingPic(v,i,m,w,o,lk))));
  // Sitting cuts his bottom rows by how far the picture reaches below his feet, and a longer weapon reaches further: so
  // (not for the Warrior, whose swords all reach alike) each weapon also gets its own sit and fall, kept in clips[c].fw.
  for(const w of[''].concat(first||!hw?[]:weapons))[1,-1].forEach((d,di)=>{add('sit',m,[di],(q,o,lk)=>sidePic('sit',0,d,m,q,o,lk),w);for(let i=0;i<5;i++)add('dead',m,[di,i],(q,o,lk)=>sidePic('dead',i,d,m,q,o,lk),w)})}
if(jobs.some(j=>j.clip==='lying'))clips.lying={};clips.sit={fo:side('','','',SETS[0]).fo||0};clips.dead={t:PDEATH.t,lie};
// ---- split and prove each frame
const pal=[],sigIx={},body=[],bodyIx={},ixOf={},frames=[],frameIx={},report={frames:0,compared:0,bad:[],orders:{}};
const pics={},wItems=weapons,oItems=[...new Map(offs.map(o=>[offLook(cls,o),o])).values()];
[...wItems,...oItems].forEach(i=>{pics[i]=[];ixOf[i]={}});
const store=(list,ix,m)=>{if(!m.size)return -1;let x0=1e9,y0=1e9;for(const k of m.keys()){x0=Math.min(x0,Math.floor(k/1000)-200);y0=Math.min(y0,k%1000-200)}
  const a=[...m].map(([k,c])=>[Math.floor(k/1000)-200-x0,k%1000-200-y0,c]).sort((p,q)=>p[1]-q[1]||p[0]-q[0]),s=JSON.stringify(a);
  if(ix[s]===undefined){ix[s]=list.length;list.push(a)}return[ix[s],x0,y0]};
mk=fastMk;
try{for(const J of jobs){report.frames++;ITEMS.__none=Object.assign({},ITEMS[J.w||weapons[0]||'rsword']);
  const hw=J.mode.includes('w'),ho=J.mode.includes('o'),ws=hw?(J.w?[J.w]:wItems):[''],os=ho?oItems:[''];
  const B=SETS.map(lk=>J.fn('','',lk)),S=SINGLE.map(q=>J.fn('','',q[2]));
  // body: each pixel's colour number, by its colour in every look
  B.concat(S).forEach(m=>{if(m.size!==B[0].size)throw new Error('a look changes his outline: '+J.clip)});
  const bm=new Map();for(const[k,c]of B[0]){const sig=c+'|'+S.map(m=>m.get(k)).join();if(sigIx[sig]===undefined){sigIx[sig]=pal.length+1;pal.push({base:c,by:SINGLE.map((q,i)=>S[i].get(k)===c?null:[q[0],q[1],S[i].get(k)]).filter(Boolean)})}bm.set(k,sigIx[sig])}
  const diff=ms=>{const o=new Map();ms.forEach((m,i)=>{for(const[k,c]of m)if(B[i].get(k)!==c)o.set(k,c)});return o};
  const Wv={},Ov={},Wd={},Od={},F={};ws.forEach(w=>{Wv[w]=w?SETS.map(lk=>J.fn(w,'',lk)):B;Wd[w]=w?diff(Wv[w]):new Map()});os.forEach(o=>{Ov[o]=o?SETS.map(lk=>J.fn('',o,lk)):B;Od[o]=o?diff(Ov[o]):new Map()});
  const PAIRS=first?SETS:SETS.slice(0,1);ws.forEach(w=>os.forEach(o=>{F[w+'|'+o]=w&&o?PAIRS.map(lk=>J.fn(w,o,lk)):w?Wv[w]:Ov[o]}));
  // a gear pixel the same colour as the body under it still matters where it covers the other hand's gear
  if(hw&&ho)ws.forEach(w=>os.forEach(o=>{const f=F[w+'|'+o][0];for(const k of[...Od[o].keys()])if(!Wd[w].has(k)&&f.get(k)!==Od[o].get(k)&&f.get(k)===Wv[w][0].get(k))Wd[w].set(k,f.get(k));
    for(const k of[...Wd[w].keys()])if(!Od[o].has(k)&&f.get(k)!==Wd[w].get(k)&&f.get(k)===Ov[o][0].get(k))Od[o].set(k,f.get(k))}));
  // the drawing order that gives back every picture: plain, or one hand's gear in two parts round the other's
  const cut=(X,Y,xw)=>{const out={};for(const x in X){const lo=new Map(),hi=new Map();for(const[k,c]of X[x]){let top=false;for(const y in Y){const q=Y[y].get(k);if(q===undefined||q===c)continue;if(F[xw?x+'|'+y:y+'|'+x][0].get(k)===c)top=true}(top?hi:lo).set(k,c)}out[x]=[lo,hi]}return out};
  const whole=X=>Object.fromEntries(Object.keys(X).map(k=>[k,[X[k]]]));
  const tries=hw&&ho?[['ow',whole(Wd),whole(Od)],['wo',whole(Wd),whole(Od)],['owo',whole(Wd),cut(Od,Wd,false)],['wow',cut(Wd,Od,true),whole(Od)]]:[[hw?'w':ho?'o':'',whole(Wd),whole(Od)]];
  let done=null,bad=0;
  for(const[ord,WP,OP]of tries){bad=0;ws.forEach(w=>os.forEach(o=>F[w+'|'+o].forEach((f,i)=>{const m=new Map(B[i]);let wi=0,oi=0;for(const c of ord)for(const[k,v]of(c==='w'?WP[w][wi++]:OP[o][oi++]))m.set(k,v);
      if(m.size!==f.size)bad++;else for(const[k,v]of f)if(m.get(k)!==v){bad++;break}})));
    if(!bad){done=[ord,WP,OP];break}}
  report.compared+=ws.length*os.length*(hw&&ho?PAIRS:SETS).length;if(!done){if(!(J.w===''&&!first&&hw&&(J.clip==='sit'||J.clip==='dead')))report.bad.push([J.clip,J.mode,J.idx,bad]);done=tries[0]}
  const[ord,WP,OP]=done;report.orders[ord]=(report.orders[ord]||0)+1;
  const g={};if(hw)ws.forEach(w=>g[w]=WP[w].map(m=>store(pics[w],ixOf[w],m)));if(ho)os.forEach(o=>g[o]=OP[o].map(m=>store(pics[o],ixOf[o],m)));
  const fr={b:store(body,bodyIx,bm),o:ord,g},s=JSON.stringify(fr);if(frameIx[s]===undefined){frameIx[s]=frames.length;frames.push(fr)}
  let at=J.w?(clips[J.clip].fw=clips[J.clip].fw||{}):(clips[J.clip].f=clips[J.clip].f||{});at=at[J.mode]=at[J.mode]||(J.w?{}:[]);if(J.w)at=at[J.w]=at[J.w]||[];J.idx.slice(0,-1).forEach(i=>{at=at[i]=at[i]||[]});at[J.idx[J.idx.length-1]]=frameIx[s];
}}finally{mk=realMk}
const items={};weapons.forEach(w=>items[w]={slot:'weapon',sheet:w});offs.forEach(o=>items[o]={slot:'offhand',sheet:oItems.find(q=>offLook(cls,q)===offLook(cls,o))});
if(lutes.length)offs.forEach(o=>items[o].lute=offLook(cls,o));
worn.forEach(i=>{const s=ITEMS[i].slot,l=slotLook({[s]:i},s);if(l)items[i]={slot:s,part:String(l)}});
delete ITEMS.__none;weaponPal=realPal;
// Items that look the same share one sheet (two plain bows).
const same={};weapons.forEach(w=>{const k=JSON.stringify([pics[w],frames.map(f=>f.g[w])]);if(!(k in same)){same[k]=w;return}
  items[w].sheet=same[k];delete pics[w];frames.forEach(f=>delete f.g[w]);
  for(const c of['sit','dead'])for(const m in clips[c].fw||{})if(clips[c].fw[m][w]){clips[c].fw[m][same[k]]=clips[c].fw[m][same[k]]||clips[c].fw[m][w];delete clips[c].fw[m][w]}});
return{pal,body,pics,frames,clips,items,report,dirs:DIRS,walk:6}}"""

# The game's own play path: gear worn, his pose set as animPlayer sets it, the clock put on each beat, and the picture it draws.
PROOF = r"""([eq,clips,grow,legs])=>{const out=[],px=(im,ax)=>{const d=im.c.getContext('2d').getImageData(0,0,im.w,im.h).data,o=[];for(let y=0;y<im.h;y++)for(let x=0;x<im.w;x++){const i=(y*im.w+x)*4;if(d[i+3])o.push([x-ax,y+1-im.h+(im.by||0),d[i]<<16|d[i+1]<<8|d[i+2]])}return o};
const keep=time,E=Object.assign({},inv.equip),lvl=player.lvl,A=PLAYER_DIRS[CLS].arm;player.target=null;player.cast=null;player.sit=false;player.fd=0;
// sitting and falling: the game's own draw calls on an empty canvas, feet at 40,40
const shot=fn=>{const c=document.createElement('canvas');c.width=c.height=80;const g=c.getContext('2d'),old=lx,sh=shadow;lx=g;shadow=()=>{};try{fn()}finally{lx=old;shadow=sh}
  return px({c,w:80,h:80,by:39},40)};
for(const s of['weapon','offhand','chest','head','legs'])inv.equip[s]=eq[s]||null;
for(const calm of eq.offhand&&PLAYER_DIRS[CLS].L?[0,1]:[0]){const mode=(eq.weapon?'w':'')+(calm?'l':eq.offhand?'o':''),at=t=>{time=t;player.fightT=calm?-99:t;player.strumT=calm?t+9:0;player._p8set=calm?'L':'';player._p8st=t;player._p8sh=-9};
  P8_KEYS.forEach((v,vi)=>{at(500);const im=p8Img(v);[im,im.steps[0],im.steps[1]].forEach((q,i)=>out.push({mode,clip:'stand',idx:[vi,i],px:px(q,q.w>>1)}));
    const take=(clip,idx,moving)=>{player.p8v=v;const P=p8Pose(null,moving);out.push({mode,clip,idx,px:P&&px(P.im,P.ax-(P.st||0))})},walk=leg=>{player.walk=leg===2?0.25:leg===3?0.6:0};
    for(const c in clips){const K=Object.assign({},clips[c],clips[c].m&&clips[c].m[mode]),F=K.f[mode];if(!F||c==='stand'||c==='sit'||c==='dead')continue;
      if(c==='lying'){[0,1].forEach(i=>out.push({mode,clip:c,idx:[vi,i],px:shot(()=>drawPose(playerImg().poses.fdl[i],40,41+P8_LIE[v][1],P8_LIE[v][0]))}));continue}
      if(K.at){const a=BASE_AB[c];player.pose=null;walk(0);K.at.forEach((s,b)=>{at(2000);player.cast={a,time:(s+0.001)*a.cast,t:null};take(c,[vi,b,0],false)});player.cast=null;continue}
      if(!K.t){F[vi].forEach((_,b)=>legs.forEach(leg=>{at(3000);walk(leg);player.pose={k:'cx',t0:3000,T:[1],fi:[b],cd:{id:c==='cast'?'':c}};take(c,[vi,b,leg],leg>0)}));player.pose=null;continue}
      const id=c.split('@')[0],sk=A.sk&&A.sk[id],k=sk?'skill':c;if(grow[id])player.lvl=c.endsWith('@0')?1:c.endsWith('@1')?grow[id][0]:LEVEL_CAP;
      let t=0;K.t.forEach((d,b)=>{legs.forEach(leg=>{at(1000+t+d/2);walk(leg);player.pose={k,t0:1000,T:null,ab:sk?id:'',v};if(c==='sheath'){player.pose=null;player._p8sh=time}
        take(c,[K.turn?(vi+K.turn[b])&7:vi,b,leg],leg>0)});t+=d});player.lvl=lvl}
    player.pose=null;player.walk=0});
  [1,-1].forEach((d,di)=>{at(500);const o={x:40,y:40,dir:d};out.push({mode,clip:'sit',idx:[di],px:shot(()=>drawSprite(playerImg(),40,41,d*WALK_FLIP,0,true))});
    let t=0;clips.dead.t.concat(1).forEach((s,b)=>{at(3000+t+s/2);o.deadT=3000;o._dust=3000;out.push({mode,clip:'dead',idx:[di,b],px:shot(()=>deathDraw(o,playerImg()))});t+=s})})}
Object.assign(inv.equip,E);time=keep;player.pose=null;for(const k in IMG)if(/^(p8|rags_)/.test(k))delete IMG[k];return out}"""


def rgb(c):
    return (c >> 16 & 255, c >> 8 & 255, c & 255)


def pack(pics, value):
    """Shelf-packs pictures into a power-of-two sheet, 1 px apart. value: colour -> pixel. Returns the sheet and [x, y, w, h] each."""
    size = [(max(p[0] for p in a) + 1, max(p[1] for p in a) + 1) for a in pics]
    W = 64
    while W * W < sum((w + 1) * (h + 1) for w, h in size):
        W *= 2
    order = sorted(range(len(pics)), key=lambda i: (-size[i][1], -size[i][0]))
    spot, x, y, row = {}, 0, 0, 0
    for i in order:
        w, h = size[i]
        if x + w > W:
            x, y, row = 0, y + row + 1, 0
        spot[i] = [x, y, w, h]
        x += w + 1
        row = max(row, h)
    H = 1
    while H < y + row:
        H *= 2
    one = isinstance(value(0), int)
    im = Image.new('L' if one else 'RGBA', (W, H), 0 if one else (0, 0, 0, 0))
    for i, a in enumerate(pics):
        sx, sy = spot[i][:2]
        for px, py, c in a:
            im.putpixel((sx + px, sy + py), value(c))
    return im, [spot[i] for i in range(len(pics))]


class Hero:
    """The exported files put back together, as Godot does it (used by --proof and the preview)."""
    def __init__(self, folder):
        self.js = json.load(open(os.path.join(folder, 'hero.json')))
        self.sheets = {n: Image.open(os.path.join(folder, n + '.png')).copy() for n in ['body'] + list(self.js['sheets'])}
        self.px = {n: im.load() for n, im in self.sheets.items()}

    def pixels(self, eq, clip, idx, mode=None):
        J = self.js
        it = {s: J['items'].get(eq.get(s) or '') for s in ('weapon', 'offhand', 'chest', 'head', 'legs')}
        if mode is None:
            mode = ('w' if it['weapon'] else '') + ('o' if it['offhand'] else '')
        at = J['clips'][clip]['f'][mode]
        fw = J['clips'][clip].get('fw', {}).get(mode, {}).get((it['weapon'] or {}).get('sheet', ''))
        at = fw or at   # this weapon's own sit and fall
        for i in idx:
            at = at[i]
        f = J['frames'][at]
        off = 'l' if 'l' in mode else (it['offhand'] or {}).get('sheet', '')
        lie = J['clips']['dead']['lie'].get((it['weapon'] or {}).get('sheet', '') + '|' + off) if clip == 'dead' and idx[1] > 2 else None
        sx, sy = (lie[0] * (-1 if idx[0] else 1), lie[1]) if lie else (0, 0)
        pal = [None] + [int(c, 16) for c in J['palette']]
        for s in ('chest', 'head', 'legs'):
            if it[s]:
                for n, c in J['parts'][s][it[s]['part']].items():
                    pal[int(n)] = int(c, 16)
        if 'l' in mode:   # the lute in his hands
            for n, c in J['parts']['lute'].get(it['offhand']['lute'], {}).items():
                pal[int(n)] = int(c, 16)
        out = {}

        def put(name, rects, r, look):
            x, y, w, h = rects[r[0]]
            p = self.px[name]
            for j in range(h):
                for i in range(w):
                    v = look(p[x + i, y + j])
                    if v is not None:
                        out[(r[1] + i + sx, r[2] + j + sy)] = v
        put('body', J['body'], f[0], lambda v: pal[v] if v else None)
        n = {'w': 0, 'o': 0}
        for c in f[1]:
            sheet = it['weapon' if c == 'w' else 'offhand']['sheet']
            r = J['sheets'][sheet]['frames'][str(at)][n[c]]
            n[c] += 1
            if r != -1:
                put(sheet, J['sheets'][sheet]['pics'], r, lambda v: (v[0] << 16 | v[1] << 8 | v[2]) if v[3] else None)
        return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('classes', nargs='*', help='default: all 14')
    ap.add_argument('--proof', action='store_true')
    ap.add_argument('--acts', action='store_true', help='only acts.json, the pictures stay')
    ap.add_argument('--faces', action='store_true', help="only the class picker's sheet")
    a = ap.parse_args()
    ok = True
    if not a.faces:
        from playwright.sync_api import sync_playwright
        chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        srv = serve()
        try:
            with sync_playwright() as p:
                for cls in a.classes or CLASSES:
                    b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()   # a fresh one each: it frees the memory
                    ok = export(b, cls, a.proof, a.acts) and ok
                    b.close()
        finally:
            srv.shutdown()
    faces()
    sys.exit(0 if ok else 1)


def export(b, cls, prove, only_acts=False):
    out, errors = os.path.join(ROOT, 'godot', 'assets', cls), []
    os.makedirs(out, exist_ok=True)
    pg = b.new_page()
    pg.set_default_timeout(1800000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('%s'))}catch(e){}" % cls)
    pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
    pg.wait_for_function('window.__game')
    pg.evaluate('startGame()')
    weapons, offs, worn = ONLY.get(cls) or pg.evaluate(GEAR)
    acts = pg.evaluate(ACTS, [weapons, offs])
    print('== %s: weapons %s; off hand %s' % (cls, ' '.join(weapons) or 'none', ' '.join(offs) or 'none'))
    if acts['say']:
        print('  LOOK:', acts['say'])
    with open(os.path.join(out, 'acts.json'), 'w') as f:
        json.dump(acts['js'], f, separators=(',', ':'))
    if only_acts:
        pg.close()
        return not acts['say']
    R = pg.evaluate(SPLIT, [cls, weapons, offs, worn, acts['used']])
    rep = R['report']
    print('split: %d frames, %d distinct, %d pictures compared, %d frames wrong; orders %s; %d colours' % (
        rep['frames'], len(R['frames']), rep['compared'], len(rep['bad']), rep['orders'], len(R['pal'])), flush=True)
    if rep['bad']:
        print('WRONG:', rep['bad'][:20])
    write(R, out)
    ok = not rep['bad'] and not acts['say']
    if prove:
        grow = {i: e['grow'] for i, q in acts['js']['acts'].items() for m in q.values() for e in m.values() if e.get('grow')}
        ok = proof(pg, Hero(out), outfits(cls, weapons, offs, worn, R['items']), grow) and ok
    pg.close()
    if errors:
        print('page errors:', errors[:5])
    preview(Hero(out), out, cls)
    size = sum(os.path.getsize(os.path.join(out, n)) for n in os.listdir(out) if n.endswith(('.json', '.png')) and n != 'preview.png')
    print('%s: %.2f MB' % (cls, size / 1e6), flush=True)
    return ok


def outfits(cls, weapons, offs, worn, items):
    """What --proof puts on: nothing, each item alone, and mixes: the real play path against the files just written."""
    if cls == 'warrior':
        full = {'chest': 'gravemail', 'head': 'gwhelm', 'legs': 'barrowgreaves'}
        return [{}] + [{'weapon': i} for i in weapons] + [{'offhand': i} for i in offs] + [
            {'weapon': 'rsword', 'offhand': 'ishield'}, dict(full), dict(full, weapon='gwblade', offhand='kite'),
            {'weapon': 'axe', 'offhand': 'kite', 'chest': 'gravemail'}, {'weapon': 'gwblade', 'head': 'gwhelm', 'chest': 'tunic'},
            {'offhand': 'ishield', 'legs': 'barrowgreaves', 'head': 'cap'}]
    looks = {s: [i for i in worn if items.get(i, {}).get('slot') == s] for s in ('chest', 'head', 'legs')}
    pick = lambda a, n: a[n % len(a)] if a else None
    # one of each picture, then mixes going through every item once, so every weapon, off hand and look is seen worn with others
    seen, W, O = set(), [], []
    for i in weapons + offs:
        k = items[i]['sheet'], items[i].get('lute')
        if k not in seen:
            seen.add(k)
            (W if i in weapons else O).append(i)
    out = [{}] + [{'weapon': i} for i in W[:1]] + [{'offhand': i} for i in O[:1]]
    for n in range(max(len(W), len(O), *map(len, looks.values()))):
        eq = {'weapon': pick(W, n), 'offhand': pick(O, n), **{s: pick(v, n) for s, v in looks.items()}}
        out.append({k: v for k, v in eq.items() if v})
    return out


def proof(pg, H, eqs, grow):
    n = bad = 0
    for i, eq in enumerate(eqs):
        # every way his legs can stand for the first outfits; after that standing still and one step
        for r in pg.evaluate(PROOF, [eq, H.js['clips'], grow, [0, 1, 2, 3] if i < 4 else [0, 2]]):
            n += 1
            want = {(x, y): c for x, y, c in r['px']} if r['px'] else None
            if want != H.pixels(eq, r['clip'], r['idx'], r['mode']):
                bad += 1
                if bad <= 10:
                    print('  differs:', eq, r['mode'], r['clip'], r['idx'], 'no picture' if want is None else '')
    print('proof: %d finished pictures from the game\'s own play path, %d outfits: %d differ' % (n, len(eqs), bad))
    return bad == 0


def faces():
    """The class picker's sheet: each exported class standing with its first weapon, turned a little toward you."""
    ims = {}
    for cls in CLASSES:
        d = os.path.join(ROOT, 'godot', 'assets', cls)
        if not os.path.exists(os.path.join(d, 'hero.json')):
            continue
        H = Hero(d)
        eq = {'weapon': next((i for i, q in H.js['items'].items() if q['slot'] == 'weapon'), None)}
        px = H.pixels(eq, 'stand', [1, 0])
        x0, y0 = min(x for x, _ in px), min(y for _, y in px)
        im = Image.new('RGBA', (max(x for x, _ in px) - x0 + 1, max(y for _, y in px) - y0 + 1), (0, 0, 0, 0))
        for (x, y), c in px.items():
            im.putpixel((x - x0, y - y0), rgb(c) + (255,))
        ims[cls] = im, [-x0, -y0]
    if not ims:
        return
    sheet = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
    js, x, y = {}, 0, 0
    for cls, (im, feet) in ims.items():
        if x + im.width > 256:
            x, y = 0, y + 32
        sheet.paste(im, (x, y))
        js[cls] = [x, y, im.width, im.height] + feet
        x += im.width + 1
    d = os.path.join(ROOT, 'godot', 'assets', 'icons')
    sheet.save(os.path.join(d, 'classes.png'), optimize=True)
    with open(os.path.join(d, 'classes.json'), 'w') as f:
        json.dump(js, f)
    print('faces: %d classes, icons/classes.png' % len(js))


def write(R, out):
    parts = {'chest': {}, 'head': {}, 'legs': {}}
    if any(q.get('lute') for q in R['items'].values()):
        parts['lute'] = {}
    for i, q in enumerate(R['pal']):
        for slot, look, c in q['by']:
            parts[slot].setdefault(look, {})[str(i + 1)] = '%06x' % c
    im, rects = pack(R['body'], lambda v: v)
    im.save(os.path.join(out, 'body.png'), optimize=True)
    sheets, sizes = {}, {'body': im.size}
    for name, pics in R['pics'].items():
        s, r = pack(pics, lambda c: rgb(c) + (255,))
        s.save(os.path.join(out, name + '.png'), optimize=True)
        sizes[name] = s.size
        sheets[name] = {'pics': r, 'frames': {str(i): f['g'][name] for i, f in enumerate(R['frames']) if name in f['g']}}
    js = {
        'made_by': 'tools/godot_export_hero.py',
        'note': 'clips[c].f[mode][...] = a frame number. stand: [dir][0 stand, 1 left step, 2 right step]; moves: [dir][beat][0 standing '
                'still, 1-3 walking (leg 0 stand, 1 left, 2 right)]; sit: [0 right, 1 left]; dead: [0 right, 1 left][beat]. '
                'dead.lie[weapon sheet|off-hand sheet] = [x, y] the whole figure slides on the lying beats (3, 4), x mirrored facing left. '
                'frames[n] = [[body picture, x, y], order]; x, y = its top-left from the feet pixel. Gear: sheets[name].frames[n] = its '
                'parts there ([picture, x, y] or -1), in the order the letters come (w weapon, o off hand).',
        'dirs': R['dirs'], 'walk_fps': R['walk'], 'height': 18,
        'palette': ['%06x' % q['base'] for q in R['pal']], 'parts': parts, 'items': R['items'],
        'clips': R['clips'], 'frames': [[f['b'], f['o']] for f in R['frames']], 'body': rects, 'sheets': sheets,
    }
    with open(os.path.join(out, 'hero.json'), 'w') as f:
        json.dump(js, f, separators=(',', ':'))
    for n, s in sizes.items():
        print('  %-8s %dx%d, %d pictures, %d bytes' % (n, *s, len(R['body'] if n == 'body' else R['pics'][n]), os.path.getsize(os.path.join(out, n + '.png'))))
    print('  hero.json', os.path.getsize(os.path.join(out, 'hero.json')), 'bytes')


def preview_any(H, out):
    """Every clip of a class: bare, then with a weapon and off hand and the first looks; a few directions each."""
    C, Z, G = 48, 3, (58, 64, 44)
    it = H.js['items']
    first = lambda s, n=0: ([i for i, q in it.items() if q['slot'] == s][n:] or [None])[0]
    rows = []
    for eq in [{}, {'weapon': first('weapon', 1), 'offhand': first('offhand'), 'chest': first('chest'), 'head': first('head'), 'legs': first('legs')}]:
        for mode in sorted(H.js['clips']['stand']['f']):
            if ('w' in mode) != bool(eq.get('weapon')) or ('o' in mode or 'l' in mode) != bool(eq.get('offhand')):
                continue
            rows.append([(eq, mode, 'stand', [d, 0]) for d in range(8)] + [(eq, mode, 'sit', [d]) for d in (0, 1)] + [(eq, mode, 'dead', [d, b]) for d in (0, 1) for b in range(5)])
            for c, q in H.js['clips'].items():
                if c in ('stand', 'sit', 'dead') or mode not in q['f']:
                    continue
                n = len(q['f'][mode][0])
                rows.append([(eq, mode, c, [d, b] if c == 'lying' else [d, b, 0]) for d in (0, 2, 5, 6) for b in range(n)][:24])
    im = Image.new('RGB', (C * 24, C * len(rows)), G)
    for r, row in enumerate(rows):
        for c, (eq, mode, clip, idx) in enumerate(row):
            for (x, y), v in H.pixels(eq, clip, idx, mode).items():
                X, Y = c * C + C // 2 + x, r * C + 34 + y
                if 0 <= X < im.width and 0 <= Y < im.height:
                    im.putpixel((X, Y), rgb(v))
    im.resize((im.width * Z, im.height * Z), Image.NEAREST).save(os.path.join(out, 'preview.png'), optimize=True)


def preview(H, out, cls):
    """Contact sheet: clips down, frames across, for three outfits; 3x on a ground colour."""
    if cls != 'warrior':
        return preview_any(H, out)
    full = {'weapon': 'gwblade', 'offhand': 'kite', 'chest': 'gravemail', 'head': 'gwhelm', 'legs': 'barrowgreaves'}
    C, Z, G = 40, 3, (58, 64, 44)
    rows = []
    for eq in [{}, {'weapon': 'rsword', 'offhand': 'ishield'}, full]:
        rows.append([(eq, 'stand', [d, 0]) for d in range(8)] + [(eq, 'sit', [d]) for d in (0, 1)] + [(eq, 'dead', [d, b]) for d in (0, 1) for b in range(5)])
        for c in (['main'] if eq else ['p1', 'p2']) + ['bash', 'ham', 'cleave', 'throw']:
            n = len(H.js['clips'][c]['t'])
            rows.append([(eq, c, [d, b, 0]) for d in ((0, 1, 2, 4, 6, 7) if n < 4 else (0, 2, 4, 6, 7)) for b in range(n)])
        rows.append([(eq, 'bandage', [d, b, 0]) for d in (1, 5) for b in range(10)])
    im = Image.new('RGB', (C * 20, C * len(rows)), G)
    for r, row in enumerate(rows):
        for c, (eq, clip, idx) in enumerate(row[:20]):
            for (x, y), v in H.pixels(eq, clip, idx).items():
                X, Y = c * C + C // 2 + x, r * C + 28 + y
                if 0 <= X < im.width and 0 <= Y < im.height:
                    im.putpixel((X, Y), rgb(v))
    im.resize((im.width * Z, im.height * Z), Image.NEAREST).save(os.path.join(out, 'preview.png'))


if __name__ == '__main__':
    main()
