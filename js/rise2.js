// The dead getting up, real frames (Art 2, Dec 23; owner's cards of Dec 14). Pictures: js/data/rise2.js (tools/rise2/draw.py).
// Looks only: who wakes, when, and the 0.9 s it takes (LIE.up, js/world.js lieUp) stay as they are. Off unless switched on:
//   ?rise2=1     the corpse climbs out of the open grave; the skeletons put themselves back together out of a clear heap
//   ?bonefall2=1 DRAFT: a crypt skeleton's death made of the same pieces
//   ?drown=A|B   DRAFT for filming: the cistern's wet corpse as a drowned monk (A) or villager (B), one view, no walk
const RISE2=/[?&]rise2=1/.test(location.search),BONEFALL2=/[?&]bonefall2=1/.test(location.search),DROWN2=(/[?&]drown=([AB])/.exec(location.search)||[])[1];
const RISE2_IMG={};
// One set of frames, made into pictures the first time it's needed: {f:[{im,ax,gy}], ms:[...]}.
function rise2Set(k,v,part){const id=k+v+(part||'');if(RISE2_IMG[id])return RISE2_IMG[id];const D=RISE2_DATA[k],S=part?D[v][part]:D[v],one=q=>({im:mk(q.rows,D.pal),ax:q.ax,gy:q.gy});
  return RISE2_IMG[id]=S.rows?one(S):{f:S.f.map(one),ms:S.ms}}
function rise2Pic(p,m){lx.drawImage(p.im.c,Math.round(m.x)-p.ax,Math.round(m.y)-p.gy);m._nsh=Math.max(4,p.gy)}
function rise2At(S,ms,loop){if(loop)ms%=S.ms.reduce((a,b)=>a+b,0);let i=0;while(i<S.ms.length-1&&ms>=S.ms[i]){ms-=S.ms[i];i++}return i}
// Draws a waiting or rising monster; false = not one of ours, today's lieDraw does it (js/render.js).
function rise2Draw(m){
  const k=m.def.img,up=m.getUp>0,ms=(1-Math.max(0,m.getUp||0)/LIE.up)*LIE.up*1000,v=m.dir<0?'sw':'se';
  if(DROWN2&&k==='dead'&&zoneId==='d2'){const d=DROWN2==='A'?'monk':'vill';if(m.lying)return false;
    if(up){const S=rise2Set(d,'up');rise2Pic(S.f[rise2At(S,ms)],m);return true}
    const S=rise2Set(d,'idle');shadow(m.x,m.y,5);rise2Pic(S.f[rise2At(S,time*1000,true)],m);return true}
  if(!RISE2||!(m.lying||up))return false;
  if(k==='skel'){if(m.lying){rise2Pic(rise2Set(k,v,'heap'),m);return true}
    const S=rise2Set(k,v);if(ms>250)shadow(m.x,m.y,Math.min(5,Math.round(ms/100)));rise2Pic(S.f[rise2At(S,ms)],m);return true}
  if(k==='dead'&&up&&graveAt(m)){const S=rise2Set('corpse',v),i=rise2At(S,ms),n=S.f.length;if(i>=n-4)shadow(m.x,m.y-[4,1,0,0][i-n+4],5);rise2Pic(S.f[i],m);return true}
  return false}
// The skeleton's death from the same pieces, as an ordinary drawn death ('flip', js/anim.js); true = taken.
function rise2Fall(m){if(!BONEFALL2||m.def.img!=='skel')return false;const S=rise2Set('skel',m.dir<0?'sw':'se','fall');
  const D={t:S.ms.map(q=>q/1000),hold:2.4,fade:0.5,f:S.f.map(p=>({im:p.im,ax:p.ax,by:p.im.h-p.gy-1}))};
  fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:1,sr:5,sy:m.y,lie:'floor',t:0,life:deathLife(D),type:m.type,z:zoneId});
  soon.push({t:0.5,f:()=>fxBits(m.x,m.y-1,['#6e6458','#8a7f70','#5a5248'],6,16,3,0.8)});return true}
