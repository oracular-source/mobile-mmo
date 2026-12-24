// Dungeon 1's two minion bosses in 8 directions (PB8, owner passed every move Dec 18-19): the Drowned Prior and the Bellringer.
// Their pictures come from js/data/boss8.js; this picks which frame plays when and draws it. Looks only: no game rule, roll or
// number is read or changed here (swings land on the same tick as before; EATK_T just starts the wind-up earlier; casts keep
// their bars). Every pose is a picture (the engine move, ENG1: pictures carry over to Godot as they are).
'use strict';
// Each view's pictures, built once on first use: {stand, idle[], walk[], slam[], cast[]} plus its box [x0, y0, w, h]
// (x 0 = his middle, y 0 = the row his feet or hem stand on). The left views are their own drawings (relit), never mirrored.
const B8IMG={};
function b8Rows(base,P){const o=base.slice();P.forEach(([y,x,s])=>{o[y]=o[y].slice(0,x)+s+o[y].slice(x+s.length)});return o}
function b8Get(k){if(B8IMG[k])return B8IMG[k];const D=BOSS8[k];if(!D)return null;
  const pal=Object.assign({},PAL,D.pal),I={v:{},f:{},ms:{},hit:D.hit,wind:D.wind||4,cast:D.cast||{},aimUp:D.aimUp||0,tip:D.tip||{}};
  Object.keys(D.ms).forEach(n=>{let t=0;I.ms[n]={end:D.ms[n].map(ms=>(t+=ms/1000)),len:t}});
  Object.keys(D.v).forEach(d=>{const q=D.v[d],v=I.v[d]={box:q.box,stand:mk(q.stand,pal)};['idle','walk','slam','cast'].forEach(n=>{v[n]=q[n].map(P=>mk(b8Rows(q.stand,P),pal))})});
  Object.keys(D.f).forEach(n=>{const q=D.f[n];I.f[n]={box:q.box,a:q.a,f:[q.rows].concat(q.p.map(P=>b8Rows(q.rows,P))).map(r=>mk(r,pal))}});
  return B8IMG[k]=I}
// Which frame of a move this many seconds in (clamped to its last frame); b8Sec(M,a,b): seconds frames a..b-1 take.
function b8At(M,e){for(let i=0;i<M.end.length;i++)if(e<M.end[i])return i;return M.end.length-1}
function b8Sec(M,a,b){return(b>0?M.end[b-1]:0)-(a>0?M.end[a-1]:0)}
// The way he faces, out of 8, kept on him (m._b8): toward whoever he's swinging at or casting on, the way he moves, or you
// once he's chasing and has stopped. mobDir8 (js/render.js) changes band only once clearly over a line, so it never flickers.
function b8View(m,mmv){const V=m._nsv||{vx:0,vy:0},S=m._b8||(m._b8={d:'s'});let tx=null,ty=null;
  if(m.casting){const P=m.casting.foe||player;tx=P.x-m.x;ty=P.y-m.y}
  else if(m.swT>0&&m.swx!==undefined){tx=m.swx;ty=m.swy}
  else if(mmv){tx=V.vx;ty=V.vy}
  else if(m.near>0&&m.aimX!==undefined){tx=m.aimX-m.x;ty=m.aimY-m.y}
  else if(m.state==='chase'){tx=player.x-m.x;ty=player.y-m.y}
  if(tx!==null&&(tx||ty))S.d=mobDir8(S.d,tx,ty);
  return S.d}
// The picture to draw for him now, or null (anything else draws him the old way). Order: his cast (the Prior's Grasp, the
// Bellringer's Toll: a loop while the bar fills, the Bellringer's maul going up in the bar's last moments, then the rest once
// it goes off), the swing (wind-up as his countdown nears the hit, then strike, hit, recover), walking, and otherwise his idle.
// Stunned or mezzed he just stands.
function b8Frame(m,mmv){if(typeof BOSS8==='undefined'||!BOSS8[m.def.img])return null;if(m.def.img==='boss1')return k8Frame(m,mmv);const I=b8Get(m.def.img),d=b8View(m,mmv),v=I.v[d];if(!v)return null;
  const tw=mobT(m.def.img),pick=im=>({im:im,box:v.box}),C=I.cast,M=I.ms.cast;
  if(m.stun>0||m.mez>0)return pick(v.stand);
  if(m.casting&&C.kind&&castKind(m.casting)===C.kind){const t=m.casting.t||0,left=(m.casting.dur||0)-t,U=C.up&&b8Sec(M,C.up[0],C.up[1]);
    if(U&&left<U){const e=(C.up[0]>0?M.end[C.up[0]-1]:0)+U-left;return pick(v.cast[Math.min(C.up[1]-1,b8At(M,e))])} // the maul goes up as the bar ends
    const L=b8Sec(M,C.loop[0],C.loop[1]),e=(C.loop[0]>0?M.end[C.loop[0]-1]:0)+t%L;return pick(v.cast[Math.min(C.loop[1]-1,b8At(M,e))])}
  if(C.kind&&m.cpK===C.kind&&m.cpAt!==undefined){const r=(C.up||C.loop)[1],e=(r>0?M.end[r-1]:0)+(time-m.cpAt);if(e<M.len)return pick(v.cast[b8At(M,e)]);m.cpK=null}
  if(m.swT>0&&m.rendAt==null){const e=I.ms.slam.end[I.wind-1]+((m.swDur||0)-m.swT),i=Math.min(v.slam.length-1,b8At(I.ms.slam,e));return b8Lunge(m,I,d,i,pick(v.slam[i]))} // the strike starts right after the wind-up frames
  if(m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting){const e=tw[0]-m.atk,i=Math.min(I.wind-1,b8At(I.ms.slam,e));return b8Lunge(m,I,d,i,pick(v.slam[i]))} // wind-up: all moving (none held over 0.2 s)
  if(mmv)return pick(v.walk[b8At(I.ms.walk,time%I.ms.walk.len)]);
  const ph=((m.hx||0)*0.37+(m.hy||0)*0.61)%I.ms.idle.len;return pick(v.idle[b8At(I.ms.idle,(time+ph)%I.ms.idle.len)])}
// The lurch (owner, Dec 19: "the swing isn't hitting the person ... it's completely missing"): the weapon's hit lands close in
// front of him, but he stops a stride away (def.reach), so the whole boss surges in on the strike, aimed so the anchor's flukes
// (the maul's head) land on the near side of whoever he swings at (B8_EDGE px short of their middle, aimUp px up from their
// feet), so he never slides over them, and settles back as he recovers. Drawn only: he never moves (rules, reach and the hit
// tick are unchanged). Capped at B8_LUNGE px; only a quarter as far at someone above him (behind his body), or he'd cover them.
const B8_LUNGE=17,B8_EDGE=6; // 12 before RING1: they stop 5 px further off now, so the strike surges 5 px further in
function b8Env(I,i,n){if(i<I.wind)return -0.15*i/Math.max(1,I.wind-1);if(i<=I.hit)return Math.min(1,(i-I.wind+1)/Math.max(1,I.hit-I.wind));return Math.max(0,1-(i-I.hit)/(n-I.hit))} // a little lean back, all the way in on the hit, back out
function b8Lunge(m,I,d,i,F){const t=I.tip[d];if(!t||m.aimX===undefined)return F;const ax=m.aimX-m.x,ay=m.aimY-m.y,u=Math.hypot(ax,ay)||1;let dx=ax-ax/u*B8_EDGE-t[0],dy=ay-I.aimUp-ay/u*B8_EDGE-t[1];const n=Math.hypot(dx,dy);
  if(n>B8_LUNGE){dx*=B8_LUNGE/n;dy*=B8_LUNGE/n}const k=b8Env(I,i,I.v[d].slam.length)*(ay<0?0.25:1);F.dx=Math.round(dx*k);F.dy=Math.round(dy*k);return F}
// Draws him: a small shadow of his own (the Prior's pool is in his pictures), then the frame with its bottom row on his feet row.
function b8Paint(m,F){const x=Math.round(m.x),y=Math.round(m.y+1)-1;shadow(m.x+(F.dx||0),m.y+(F.dy||0),9);lx.drawImage(F.im.c,x+F.box[0]+(F.dx||0),y+F.box[1]+(F.dy||0));m._nsh=-F.box[1]-2}
// Which way a boss's facing-you animation is drawn: never mirrored for these two (right-handed).
function b8Dir(m){return m&&m.def&&typeof BOSS8!=='undefined'&&BOSS8[m.def.img]?1:(m&&m.dir)||1}
// His standing picture facing you, cut tight: portraits, target ring and name size go by it (IMG.prior, IMG.bellringer).
function b8Portrait(k){const D=BOSS8[k];if(!D)return null;const q=D.v.s,R=q.stand,top=R.findIndex(r=>/[^.]/.test(r)),
    l=Math.min(...R.map(r=>{const i=r.search(/[^.]/);return i<0?1e9:i})),rgt=Math.max(...R.map(r=>{for(let i=r.length-1;i>=0;i--)if(r[i]!=='.')return i;return -1}));
  return mk(R.slice(top).map(r=>r.slice(l,rgt+1)),Object.assign({},PAL,D.pal))}
// Facing-you moves as frame animations where he stood (the 'flip' fx, js/anim.js), each frame with its own see-through (a:
// the Bellringer's bell fading out): wail then vanish (driven off at a quarter of his health: the wail is his warning, then
// he's gone), and death (killed for good in Malrec's finale: his empty robe left on the floor a while).
function b8Flip(k,moves,hold,fade){const I=b8Get(k);if(!I)return null;const D=BOSS8[k],t=[],f=[];
  moves.forEach(([n,from])=>{const F=I.f[n];D.ms[n].forEach((ms,i)=>{if(i<from)return;t.push(ms/1000);f.push({im:F.f[i],ax:-F.box[0],by:F.box[1]+F.f[i].h-1,a:F.a?F.a[i]:1})})});
  return{t:t,hold:hold||0,fade:fade||0,f:f}}
if(typeof BOSS8!=='undefined')Object.keys(BOSS8).forEach(k=>{if(k==='boss1')return;/* the King: js/king8.js */const p=b8Portrait(k);if(p)IMG[k]=p;
  const W=k==='prior'?b8Flip(k,[['wail',0],['vanish',1]]):b8Flip(k,[['wail',0],['vanish',0]]);if(k==='prior')W.t[9]=0.11; // the Prior's wail runs straight into the vanish (as reviewed)
  MOB_DEATH_IMG[k+'_vanish']=W;
  // The Bellringer's fallen bell stays where it landed, solid (owner, Dec 19 22:31: "you cannot walk through the bell
  // ringer's bell when he's dead ... you have to go around it, collision, the whole 9 yards"): bellSolid in js/anim.js.
  // The Prior's robe still lies 2.5 s and fades.
  const Dd=k==='bellringer'?b8Flip(k,[['death',0]]):b8Flip(k,[['death',0]],2.5,1);if(k==='bellringer')Dd.stay=1;MOB_DEATH_IMG[k+'_death']=Dd});
