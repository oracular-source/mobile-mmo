// The Drowned Prior in 8 directions (PB8, owner passed every move Dec 18-19): his pictures from js/data/boss8.js, which move to play when.
// Looks only: no game rule, roll or number is read or changed here (his swing lands on the same tick as before; EATK_T just
// starts the wind-up earlier). Every pose is a picture (the engine move, ENG1: pictures carry over to Godot as they are).
'use strict';
// Each view's pictures, built once on first use: {stand, idle[], walk[], slam[], grasp[]} plus its box [x0, y0, w, h]
// (x 0 = his middle, y 0 = the hem's bottom row). The left views are their own drawings (relit), so nothing is mirrored.
const B8IMG={};
function b8Rows(base,P){const o=base.slice();P.forEach(([y,x,s])=>{o[y]=o[y].slice(0,x)+s+o[y].slice(x+s.length)});return o}
function b8Get(k){if(B8IMG[k])return B8IMG[k];const D=BOSS8[k];if(!D)return null;const pal=Object.assign({},PAL,D.pal),I={v:{},f:{},ms:{},hit:D.hit,gr:D.gr,tip:D.tip||{}};
  Object.keys(D.ms).forEach(n=>{let t=0;I.ms[n]={end:D.ms[n].map(ms=>(t+=ms/1000)),len:t}});
  Object.keys(D.v).forEach(d=>{const q=D.v[d],v=I.v[d]={box:q.box,stand:mk(q.stand,pal)};['idle','walk','slam','grasp'].forEach(n=>{v[n]=q[n].map(P=>mk(b8Rows(q.stand,P),pal))})});
  Object.keys(D.f).forEach(n=>{const q=D.f[n];I.f[n]={box:q.box,f:[q.rows].concat(q.p.map(P=>b8Rows(q.rows,P))).map(r=>mk(r,pal))}});
  return B8IMG[k]=I}
// Which frame of a move this many seconds in (clamped to its last frame).
function b8At(M,e){for(let i=0;i<M.end.length;i++)if(e<M.end[i])return i;return M.end.length-1}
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
// The picture to draw for him now, or null (anything else draws him the old way). Order: the Grasp (held while its bar
// fills, pulsing; then driving it down), the swing (wind-up as his countdown nears the hit, then strike, hit, recover),
// walking, and otherwise his idle loop (water pouring from his hood). Stunned or mezzed he just stands.
function b8Frame(m,mmv){if(typeof BOSS8==='undefined'||!BOSS8[m.def.img])return null;const I=b8Get(m.def.img),d=b8View(m,mmv),v=I.v[d];if(!v)return null;
  const tw=mobT(m.def.img),pick=im=>({im:im,box:v.box});
  if(m.stun>0||m.mez>0)return pick(v.stand);
  if(m.casting&&m.casting.grasp){const L=I.ms.grasp.end[I.gr-1],e=(m.casting.t||0)%L;return pick(v.grasp[Math.min(I.gr-1,b8At(I.ms.grasp,e))])}
  if(m.cpK==='grasp'&&m.cpAt!==undefined){const g0=I.ms.grasp.end[I.gr-1],e=g0+(time-m.cpAt);if(e<I.ms.grasp.len)return pick(v.grasp[b8At(I.ms.grasp,e)]);m.cpK=null}
  if(m.swT>0&&m.rendAt==null){const h0=I.hit>0?I.ms.slam.end[3]:0,e=h0+((m.swDur||0)-m.swT),i=Math.min(v.slam.length-1,b8At(I.ms.slam,e));return b8Lunge(m,I,d,i,pick(v.slam[i]))} // the strike starts on frame 4, the hit is frame 6
  if(m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting){const e=tw[0]-m.atk,i=Math.min(3,b8At(I.ms.slam,e));return b8Lunge(m,I,d,i,pick(v.slam[i]))} // wind-up: frames 0-3, all moving (none held over 0.2 s)
  if(mmv)return pick(v.walk[b8At(I.ms.walk,time%I.ms.walk.len)]);
  const ph=((m.hx||0)*0.37+(m.hy||0)*0.61)%I.ms.idle.len;return pick(v.idle[b8At(I.ms.idle,(time+ph)%I.ms.idle.len)])}
// The lunge (owner, Dec 19: "the swing isn't hitting the person ... it's completely missing"): the anchor's hit lands a hand
// in front of his belly, but he stops a stride away (def.reach), so the whole Prior surges in on the strike, aimed so the
// flukes land on the near side of whoever he swings at (B8_EDGE px short of their middle, 7 px up from their feet), so he never slides over them, and settles back as he recovers. Drawn only:
// he never moves (rules, reach and the hit tick are unchanged). Capped at B8_LUNGE px so a far-off swing doesn't drag him; only a quarter as far at someone above him (behind his body), or he'd slide right over them.
const B8_LUNGE=12,B8_EDGE=6,B8_ENV=[0,-0.05,-0.12,-0.15,0.7,1,1,0.6,0.3,0.1]; // per slam frame: a little lean back on the wind-up, all the way in on the hit
function b8Lunge(m,I,d,i,F){const t=I.tip[d];if(!t||m.aimX===undefined)return F;const ax=m.aimX-m.x,ay=m.aimY-m.y,u=Math.hypot(ax,ay)||1;let dx=ax-ax/u*B8_EDGE-t[0],dy=ay-7-ay/u*B8_EDGE-t[1];const n=Math.hypot(dx,dy);
  if(n>B8_LUNGE){dx*=B8_LUNGE/n;dy*=B8_LUNGE/n}const k=(B8_ENV[i]||0)*(dy<0?0.25:1);F.dx=Math.round(dx*k);F.dy=Math.round(dy*k);return F}
// Draws him (b8Paint, at the end): a small shadow of his own (the pool is in his pictures), then the frame with its hem on his feet row.
// His standing picture facing you, cut tight: portraits, target ring and name size go by it (IMG.prior).
function b8Portrait(k){const D=BOSS8[k];if(!D)return null;const q=D.v.s,R=q.stand,top=R.findIndex(r=>/[^.]/.test(r)),
    l=Math.min(...R.map(r=>{const i=r.search(/[^.]/);return i<0?1e9:i})),rgt=Math.max(...R.map(r=>{for(let i=r.length-1;i>=0;i--)if(r[i]!=='.')return i;return -1}));
  return mk(R.slice(top).map(r=>r.slice(l,rgt+1)),Object.assign({},PAL,D.pal))}
// Facing-you moves as frame animations where he stood (the 'flip' fx, js/anim.js): wail then vanish (driven off at a quarter
// of his health: the wail is his warning, then he turns to water and is gone), and death (killed for good in Malrec's finale:
// the anchor drops, the robe sinks into an empty sodden heap that lies there a while). Never mirrored (he's right-handed).
function b8Flip(k,moves,hold,fade){const I=b8Get(k);if(!I)return null;const D=BOSS8[k],t=[],f=[];
  moves.forEach(([n,from])=>{const F=I.f[n];D.ms[n].forEach((ms,i)=>{if(i<from)return;t.push(ms/1000);f.push({im:F.f[i],ax:-F.box[0],by:F.box[1]+F.f[i].h-1})})});
  return{t:t,hold:hold||0,fade:fade||0,f:f}}
function b8Life(D){return D.t.reduce((a,b)=>a+b,0)+(D.hold||0)+(D.fade||0)}
if(typeof BOSS8!=='undefined'&&BOSS8.prior){const p=b8Portrait('prior');if(p)IMG.prior=p;
  const W=b8Flip('prior',[['wail',0],['vanish',1]]);W.t[9]=0.11; // the wail runs straight into the vanish (as reviewed)
  MOB_DEATH_IMG.prior_vanish=W;MOB_DEATH_IMG.prior_death=b8Flip('prior',[['death',0]],2.5,1)}
function b8Paint(m,F){const x=Math.round(m.x),y=Math.round(m.y+1)-1;shadow(m.x+(F.dx||0),m.y+(F.dy||0),9);lx.drawImage(F.im.c,x+F.box[0]+(F.dx||0),y+F.box[1]+(F.dy||0));m._nsh=-F.box[1]-2}
// Which way a boss's facing-you animation is drawn: never mirrored for the Prior.
function b8Dir(m){return m&&m.def&&typeof BOSS8!=='undefined'&&BOSS8[m.def.img]?1:(m&&m.dir)||1}
