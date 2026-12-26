// WATER1, the last still water (owner, Dec 23: "water in all areas should drift and flow"): the marsh ground, the rat tunnel's puddles
// and Dungeon 1's thin puddles on sunken slabs. For Godot only (?water4=1, the exporters switch it on); the web game stays as it is.
//   marsh:   the 3 px blue dashes go; shallow seep pools lie between the reeds, breathing at the edge, a bubble now and then
//   tunnel:  the painted puddles stay; their light shifts a pixel, and a drip rings some of them (they lie where the roof drips)
//   Dungeon 1: the painted white dashes go; level ripples open and close over the sunken slab instead
// Small still water barely moves (docs/area-rules.md, water by its kind): no drift, nothing slides. Loops are packed as js/water2.js's are.
'use strict';
const WATER4=/[?&]water4=1/.test(location.search);
const W4={
  marsh:{n:32,step:0.25,many:1,gap:10, // many: how many tiles try for a pool; gap: px kept between two
    dusk:{deep:'#13222b',mid:'#182c36',top:'#1c2b29',edge:'#53787c',film:'#1f3536',rip:'#355a66',rip2:'#5a8791'},
    grave:{deep:'#0f1a20',mid:'#13232a',top:'#172321',edge:'#3d5a5f',film:'#1a2c2b',rip:'#2a454c',rip2:'#45666e'}},
  tun:{n:32,step:0.25,drip:{0:3,2:19,4:11,6:25,8:7}, // which puddles drip, and on which picture
    body:'#17262d',rip:'#20343c',rip2:'#35505a',hi:'#6f8c92'},
  d1:{n:24,step:0.3,rip:'#2f4c55',rip2:'#45686f',film:'#26373e'}};
const w4Skip=(A,x,y)=>[...(A.locks||[]).map(l=>l.room),A.finale].some(R=>R&&x>=R.x0*T&&y>=R.y0*T&&x<(R.x1+1)*T&&y<(R.y1+1)*T); // rooms that flood have their own water (d1Lap)
const w4Thin=(A,x,y)=>{if(!WATER4||w4Skip(A,x,y))return false;(A.thin||(A.thin=new Set())).add(y*A.w*T+x);return true}; // js/area.js d1Px: a wet pixel of a sunken slab
// Level ripples that open and close where they are. inW: is this water; n of them inside the box.
function w4Ripples(l,K,C,box,n,seed,inW,long){const N=K.n;
  for(let k=0;k<n;k++){const x=box[0]+ah(k,seed,1401)*box[2],y=Math.floor(box[1]+ah(k,seed,1402)*box[3]);if(!inW(Math.floor(x),y))continue;
    const life=Math.floor(N*(0.4+0.35*ah(k,seed,1403))),b0=Math.floor(ah(k,seed,1404)*N),full=3+ah(k,seed,1405)*long,hi=ah(k,seed,1406)<0.4;
    for(let f=0;f<life;f++){const e=Math.sin((f+0.5)/life*Math.PI),z=full*e/2;for(let q=Math.round(x-z);q<Math.round(x+z);q++)if(inW(q,y))l.put((b0+f)%N,q,y,w2Px(hi&&e>0.65&&Math.abs(q-x)<z*0.6?C.rip2:C.rip,255))}}}
// A ring from one spot: a bright dot, then a flat ring that opens and breaks up.
function w4Ring(l,N,C,x,y,b0,far,inW){l.put(b0%N,x,y,w2Px(C.hi||C.rip2,255));
  for(let f=1;f<=far;f++){const done=new Set();for(let a=0;a<36;a++){const an=a/36*6.2832,qx=Math.round(x+Math.cos(an)*f*1.25),qy=Math.round(y+Math.sin(an)*f*0.55),id=qx*4096+qy;
    if(done.has(id)||!inW(qx,qy)||ah(a>>2,x+y,1410)>1.15-f/far*0.6)continue;done.add(id);l.put((b0+f)%N,qx,qy,w2Px(f<far*0.6?C.rip2:C.rip,255))}}}
/* ---------- Marsh: shallow pools between the reeds ---------- */
function* w4Marsh(A,g){
  const gy=A.id==='graveyard',K=W4.marsh,C=gy?K.grave:K.dusk,W=A.w*T,H=A.h*T,gr=areaGroundOf(A),l=w2Loop(K.n,K.step),done=[];
  const im=g.getImageData(0,0,W,H),p=new Uint32Array(im.data.buffer),wetGround=(x,y)=>{if(x<0||y<0||x>=W||y>=H)return false;const c=p[y*W+x],r=c&255,q=c>>8&255,b=c>>16&255;return b>r+2&&q>b&&q<64&&q>38}; // marsh ground, not a reed, grass, mud or a shadow
  yield;
  for(let ty=1;ty<A.h-1;ty++)for(let tx=1;tx<A.w-1;tx++){if(gr(tx,ty)!=='marsh'||ah(tx,ty,1420)>K.many)continue;
    if(gy?tx>=43:tx<5)continue; // the columns both maps share stay as they are, so the border matches
    const cx=Math.round(tx*T+ah(tx,ty,1421)*T),cy=Math.round(ty*T+ah(tx,ty,1422)*T),rx=4+ah(tx,ty,1423)*6,ry=2+rx*0.22+ah(tx,ty,1424),bx=(ah(tx,ty,1425)-0.5)*rx*1.5,by=(ah(tx,ty,1426)-0.5)*ry*1.4;
    if(done.some(([x,y,r])=>Math.hypot(x-cx,(y-cy)*1.7)<r+rx+K.gap))continue;
    // the shape: two flat ovals run together, with an uneven edge. s > 0 = water, in px from the edge
    const S=(x,y)=>{const o=(a,b,r,q)=>(1-Math.hypot((x-a)/r,(y-b)/q))*q,m=Math.max(o(cx,cy,rx,ry),o(cx+bx,cy+by,rx*0.68,ry*0.72));return m+(w2Noise(x,y,5,1427)-0.5)*1.5};
    const R=Math.ceil(rx*1.6)+3,Q=Math.ceil(ry*2)+3;let all=0,ok=0;
    for(let y=cy-Q;y<=cy+Q;y++)for(let x=cx-R;x<=cx+R;x++)if(S(x,y)>-1.5){all++;if(wetGround(x,y))ok++}
    if(all<40||ok<all*0.84)continue;done.push([cx,cy,rx]);
    const on=new Set();for(let y=cy-Q;y<=cy+Q;y++)for(let x=cx-R;x<=cx+R;x++)if(S(x,y)>0&&wetGround(x,y))on.add(y*W+x); // reeds stay standing in it
    const inW=(x,y)=>on.has(y*W+x);
    for(let y=cy-Q;y<=cy+Q;y++)for(let x=cx-R;x<=cx+R;x++){const s=S(x,y);
      if(!inW(x,y))continue;const far=S(x,y-1)<=0,near=S(x,y+1)<=0;let c=s>1.7?C.deep:C.mid;if(far)c=C.top;else if(near&&ah(x>>2,y,1428)<0.55)c=C.edge;g.fillStyle=c;g.fillRect(x,y,1,1)}
    // the edge breathes under a pixel, each side in its own time
    for(let y=cy-Q;y<=cy+Q;y++)for(let x=cx-R;x<=cx+R;x++){const s=S(x,y);if(s>0||s<-1.1||!wetGround(x,y))continue;const ph=w2Noise(x,y,12,1429)*8+tx;
      for(let f=0;f<K.n;f++)if(0.15+0.75*Math.sin(f/K.n*6.2832+ph)>-s)l.put(f,x,y,w2Px(C.film,215))}
    const deep=(x,y)=>inW(x,y)&&S(x,y)>0.6;
    w4Ripples(l,K,C,[cx-R,cy-Q,2*R,2*Q],16,tx*64+ty,deep,5);
    if(ah(tx,ty,1430)<0.45){const x=Math.round(cx+(ah(tx,ty,1431)-0.5)*rx),y=cy,b0=Math.floor(ah(tx,ty,1432)*K.n);if(deep(x,y)&&deep(x+1,y)){ // a bubble of marsh gas: it swells, sits, pops
      for(let f=0;f<5;f++)l.put((b0+f)%K.n,x,y,w2Px(f<2?C.rip:C.rip2,255));l.put((b0+4)%K.n,x+1,y,w2Px(C.rip,255));w4Ring(l,K.n,C,x,y,b0+5,4,deep)}}
    yield}
  A.pools=done.length;return l}
/* ---------- Rat tunnel ---------- */
function* w4Tunnel(){const K=W4.tun,l=w2Loop(K.n,K.step);
  TUN2_PUD.forEach(([k,tx,ty],n)=>{const P=TUNNEL2['puddle'+k],X=Math.round(tx*T)+8+P.ox,Y=Math.round(ty*T)+8+P.oy,wat=new Set(),glint=[];
    const cells=w4Cells(P);cells.forEach(([x,y,c])=>{if(c===K.body||c===K.rip||c==='#0f181c'||c===K.hi)wat.add((Y+y)*4096+X+x);if(c===K.hi)glint.push([X+x,Y+y])});
    const inW=(x,y)=>wat.has(y*4096+x);
    // its light slides a pixel over and back, once a loop
    glint.sort((a,b)=>a[0]-b[0]);if(glint.length){const a=glint[0],b=glint[glint.length-1];for(let f=0;f<K.n;f++){const s=Math.sin((f/K.n+n*0.37)*6.2832);
      if(s>0.35){l.put(f,a[0],a[1],w2Px(K.rip2,255));if(inW(b[0]+1,b[1]))l.put(f,b[0]+1,b[1],w2Px(K.hi,255))}else if(s<-0.6)l.put(f,b[0],b[1],w2Px(K.rip2,255))}}
    w4Ripples(l,K,K,[X,Y,P.w,P.h],Math.ceil(P.w*P.h/45),n+7,inW,4);
    if(K.drip[n]!==undefined){const L=[...wat].map(v=>[v%4096,v>>12]).filter(([x,y])=>inW(x-3,y)&&inW(x+3,y)&&inW(x,y-1)&&inW(x,y+1)),q=L[Math.floor(ah(n,3,1440)*L.length)];if(q)w4Ring(l,K.n,K,q[0],q[1],K.drip[n],6,inW)}});
  return l}
// A picture's cells as [x, y, colour]: drawn through the game's own drawPic, so its packing stays in one place.
function w4Cells(P){const o=[];drawPic((x,y,w,h,c)=>{for(let j=0;j<h;j++)for(let i=0;i<w;i++)o.push([x+i-P.ox,y+j-P.oy,c])},P,0,0);return o}
/* ---------- Dungeon 1: sunken slabs ---------- */
function* w4Slabs(A,g){const K=W4.d1,l=w2Loop(K.n,K.step),W=A.w*T,H=A.h*T,p=new Uint32Array(g.getImageData(0,0,W,H).data.buffer);
  const wat=new Set([...A.thin].filter(i=>{const c=p[i],r=c&255,q=c>>8&255,b=c>>16&255;return b>r*1.3&&q>r*1.1&&b<90})),seen=new Set(); // not where a prop or shadow lies on it
  for(const i0 of wat){if(seen.has(i0))continue;const Q=[i0],S=[];seen.add(i0);while(Q.length){const i=Q.pop();S.push(i);for(const j of [i-1,i+1,i-W,i+W])if(wat.has(j)&&!seen.has(j)){seen.add(j);Q.push(j)}}
    if(S.length<30)continue;const xs=S.map(i=>i%W),ys=S.map(i=>Math.floor(i/W)),x0=Math.min(...xs),y0=Math.min(...ys),w=Math.max(...xs)-x0+1,h=Math.max(...ys)-y0+1,own=new Set(S),inW=(x,y)=>own.has(y*W+x)&&own.has((y-1)*W+x);
    w4Ripples(l,K,K,[x0,y0,w,h],Math.round(S.length/22),x0,inW,6);
    // the ragged dry side of the slab: the thin edge comes and goes by a pixel
    for(const i of S)for(const j of [i-1,i+1]){const c=p[j],r=c&255,b=c>>16&255;if(own.has(j)||j%W<x0||j%W>=x0+w||b>r*1.3||r<24)continue;const ph=w2Noise(j%W,Math.floor(j/W),6,1450)*7;for(let f=0;f<K.n;f++)if(Math.sin(f/K.n*6.2832+ph)>0.2)l.put(f,j%W,Math.floor(j/W),w2Px(K.film,220))}
    yield}
  return l}
if(WATER4){const old=w2Gen;w2Gen=function*(A){yield* old(A);if(!readsPixels())return;const g=A.world.getContext('2d');let l=null;
  if(A.id==='crossroads'||A.id==='graveyard')l=yield* w4Marsh(A,g);else if(tun2On(A))l=yield* w4Tunnel();else if(d1On(A)&&A.thin)l=yield* w4Slabs(A,g);
  if(l){const s=yield* l.pack();if(s)(A.w2||(A.w2=[])).push(s)}}}
