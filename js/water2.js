// WATER1 (owner, Dec 23: "I also wanted to animate the river eventually"; every pond, creek and pool "by how fast it would flow").
// Draft, off unless the address has ?water2=1. The painted water stays as it is; this lays two loops of see-through pictures on it:
//   the shore: the edge creeps a pixel or two up the mud and slips back, each stretch in its own time (Dungeon 1's d1Lap);
//   the surface: a current in the creek (streaks sliding downstream), a faint drift and the odd ring in still water.
// The creek's current is worked out, not drawn by hand: springs feed it in the marsh meadow, most of the water leaves east out of the
// zone, the rest seeps west into the graveyard's pond (GEO1). So it runs faster where it's narrow, slower along the banks, bends with
// the bends and parts round stones by itself. It's worked out once on one grid for both maps, so it carries on across the border.
// All pictures are made while the area is built and packed on one sheet per loop. A frame of the game only copies the few pieces in view.
'use strict';
const WATER2=!/[?&]water2=0/.test(location.search); // ?water2=0 = the old still water, to compare
// WATER3 (owner, Dec 26: "the water looks like it's falling"): long streaks along the current read as water running down a wall. Flat
// water seen from above shows level lines, whichever way it runs, so the current is short level ripples that ride along on it.
// ?water3=a (or b, calmer) shows it; the web game keeps the streaks, the Godot exporters choose (w2Ripples).
const WATER3=(/[?&]water3=([ab])/.exec(location.search)||[])[1]||'';
const W3={a:{ride:0.8,many:0.046,fast:0.0022,bright:0.3},b:{ride:0.5,many:0.02,fast:0.0014,bright:0.16}}[WATER3]; // ride: how fast they go, of the current; many, fast: how many a wet cell, more where it's quick; bright: how many shine
const W2={
  C:64,         // size of one piece of water picture
  east:320,     // how much water leaves east (px of width x px a second): about 14 px a second mid-stream
  west:95,     // how much seeps west into the graveyard: about 4 px a second
  flow:{n:32,step:0.075}, // the current's loop: 32 pictures, 2.4 s
  // still water. n, step: the loop; reach: how far the edge creeps (px); drift: px a second; rings: how many a loop
  // film: water over the mud, line: the edge's light, rip: ripples on the surface, a: how see-through those are
  kinds:{creek:{n:24,step:0.15,reach:1.1,drift:0,film:'#1d3842',line:'#466e79',line2:'#2d4e59'},
    pond:{n:32,step:0.25,reach:1.2,drift:1.6,rings:3,film:'#1b343f',line:'#456c76',line2:'#2c4c57',rip:'#2b4d5b',rip2:'#40687a'},
    pool:{n:24,step:0.3,reach:0.8,drift:0.7,rings:0,film:'#18303a',line:'#35565f',line2:'#264049',rip:'#25434f',rip2:'#31535f'},
    grave:{n:32,step:0.375,reach:0.9,drift:0.6,rings:1,film:'#101f26',line:'#2d474e',line2:'#1e333b',rip:'#1b323b',rip2:'#29454f'}},
  dark:0.7,     // the graveyard's water: this much of its old light
  edge:14*T,    // the creek carries on this far past the zone's east edge
  gyx:45*T,gyy:5*T, // the crossroads' corner on the graveyard's grid (their `join` lines)
  // Small round stones in the crossroads creek: x, y of the foot, which picture. Ankle high; you wade over them.
  stones:[[523,162,0],[541,152,1],[533,170,2],[655,128,1],[372,196,0],[388,187,2],[196,240,1]]};
if(W3)W2.flow.step=0.1125; // 3.6 s, in step with the creek's shore
const W2_STONES=[ // light from the top left, wet and dark at the waterline, no outline
  ['..hhhb..','.hhHHbb.','hHHbbbbd','bbbbbddd','.wwwwww.'],
  ['..hhb.','.hHbbd','bbbbdd','.wwww.'],
  ['.hb.','hbbd','www.']];
const W2_COL={h:'#7d7f78',H:'#696b68',b:'#4b5050',d:'#33393a',w:'#1a2529'};
if(CREEK2){W2.west=45;W2.east=275} // a trickle, not half the creek; together what ran under the bridge before, so the water keeps its pace there
const w2Px=(h,a)=>{const v=parseInt(h.slice(1),16);return ((a<<24)|((v&255)<<16)|(v&0xff00)|(v>>16))>>>0}; // colour and see-through (0-255) as one number (little-endian: every phone)
const w2Sm=v=>v*v*(3-2*v);
function w2Noise(x,y,p,s){const u=x/p,v=y/p,i=Math.floor(u),j=Math.floor(v),a=w2Sm(u-i),b=w2Sm(v-j);return (ah(i,j,s)*(1-a)+ah(i+1,j,s)*a)*(1-b)+(ah(i,j+1,s)*(1-a)+ah(i+1,j+1,s)*a)*b}
const w2Creek=(A,x,y)=>A.id==='crossroads'?y>7*T+(x<20*T?2*T:0)&&!(x>34*T&&y>12*T)||(x>40*T&&y<8*T):A.id==='graveyard'&&x>=41*T+8; // which water is the creek (pixels)
const w2Kind=(A,x,y)=>w2Creek(A,x,y)?'creek':A.id==='graveyard'?'grave':A.tint==='earth'?'pool':'pond';
/* ---------- A loop: single pixels noted per picture, then packed on one sheet ---------- */
function w2Loop(n,step){const X=[],F=[],P=[];
  return {put(f,x,y,c){F.push(f);X.push((y+2048)*8192+x+2048);P.push(c)},
    *pack(){const C=W2.C,box=new Map(),N=X.length;
      for(let k=0;k<N;k++){const x=X[k]%8192-2048,y=Math.floor(X[k]/8192)-2048,q=Math.floor(x/C)+','+Math.floor(y/C);let b=box.get(q);if(!b)box.set(q,b={x0:x,y0:y,x1:x,y1:y,k:[]});
        if(x<b.x0)b.x0=x;if(x>b.x1)b.x1=x;if(y<b.y0)b.y0=y;if(y>b.y1)b.y1=y;b.k.push(k);if(k%20000===19999)yield}
      const SW=2048,bits=[];let H=0;box.forEach(b=>{const w=b.x1-b.x0+1,h=b.y1-b.y0+1,cols=Math.min(n,Math.floor(SW/w));bits.push({x:b.x0,y:b.y0,w,h,cols,sy:H,k:b.k});H+=Math.ceil(n/cols)*h});
      if(!H)return null;const cv=document.createElement('canvas');cv.width=SW;cv.height=H;const g=cv.getContext('2d');
      for(const b of bits){const w=b.w*b.cols,h=Math.ceil(n/b.cols)*b.h,im=g.createImageData(w,h),d=new Uint32Array(im.data.buffer);
        for(const k of b.k){const x=X[k]%8192-2048-b.x,y=Math.floor(X[k]/8192)-2048-b.y,f=F[k];d[(Math.floor(f/b.cols)*b.h+y)*w+(f%b.cols)*b.w+x]=P[k]}
        g.putImageData(im,0,b.sy);b.k=null;yield}
      return {im:cv,n,step,bits}}}}
/* ---------- The creek's current, once for both maps, on the crossroads' grid ---------- */
let w2Cur=null;
function* w2CurrentGen(){
  const mk=id=>{const rows=cobRows(id,MAPS[id].tiles),A={id,rows,w:rows[0].length,h:rows.length,tint:MAPS[id].tint};A.gr=areaGroundOf(A);A.V=waterField(A,A.gr);return A},X=mk('crossroads'),G=mk('graveyard');let VX=w2East(X,X.V);
  if(CREEK2)X.V=VX=w2South(X,VX);
  const wetT=(A,x,y)=>{const a=Math.floor(x/T),b=Math.floor(y/T);for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)if(a+i>=0&&b+j>=0&&a+i<A.w&&b+j<A.h&&A.gr(a+i,b+j)==='water')return true;return false};
  const V=(x,y)=>{if(x<0){const a=x+W2.gyx,b=y+W2.gyy;return wetT(G,a,b)?G.V(a,b):-1}return x<X.w*T&&!wetT(X,x,w2Down(X,y))?-1:w2Creek(X,x,y)||x>=X.w*T?VX(x,y):-1};
  const S=2,x0=-15*T,y0=4*T,w=(X.w*T+W2.edge-x0)/S,h=(CREEK2?55:15)*T/S,wet=new Uint8Array(w*h),cx=i=>x0+i*S+1,cy=j=>y0+j*S+1;
  for(let j=0;j<h;j++){for(let i=0;i<w;i++){const x=cx(i),y=cy(j);let v=V(x,y)>0.02?1:0;
      if(v)for(const [sx,sy,k] of W2.stones){const r=W2_STONES[k][0].length/2+0.5;if(Math.hypot(x-sx,(y-sy+2)*1.5)<r)v=0}
      wet[j*w+i]=v}if(j%6===5)yield}
  // CREEK2: it comes in at the far east, some soaks away in the graveyard's pond, the rest leaves at the bottom of the map.
  const east=x=>x>X.w*T+W2.edge-T,src=(x,n)=>CREEK2?east(x)?(W2.east+W2.west)/n.a:x<-5*T?-W2.west/n.b:0:x>=7*T&&x<15*T?(W2.east+W2.west)/n.a:x<-5*T?-W2.west/n.b:0; // springs along the marsh meadow; the graveyard's pond soaks it up
  // Pressure on a grid: every wet cell settles to the average of its wet neighbours, plus what wells up in it. First coarse, then fine.
  const solve=function*(w,h,wet,cell,P,om,times){const L=[],n={a:0,b:0};for(let i=0;i<w*h;i++)if(wet[i])L.push(i);
    const at=i=>x0+(i%w+0.5)*cell;L.forEach(i=>{const x=at(i);if(CREEK2?east(x):x>=7*T&&x<15*T)n.a++;else if(x<-5*T)n.b++});
    const Q=new Float64Array(w*h);L.forEach(i=>{Q[i]=src(at(i),n)});
    for(let t=0;t<times;t++){for(const i of L){const x=i%w;if(CREEK2?i>=w*(h-1):x===w-1){P[i]=0;continue}let s=Q[i],m=0;
        if(x>0&&wet[i-1]){s+=P[i-1];m++}if(x<w-1&&wet[i+1]){s+=P[i+1];m++}if(i>=w&&wet[i-w]){s+=P[i-w];m++}if(i+w<w*h&&wet[i+w]){s+=P[i+w];m++}
        if(m)P[i]+=om*(s/m-P[i])}if(t%8===7)yield}};
  const K=4,W=Math.floor(w/K),H=Math.floor(h/K),wc=new Uint8Array(W*H),Pc=new Float64Array(W*H),P=new Float64Array(w*h);
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){let c=0;for(let b=0;b<K;b++)for(let a=0;a<K;a++)c+=wet[(j*K+b)*w+i*K+a];wc[j*W+i]=c>5?1:0}
  yield* solve(W,H,wc,S*K,Pc,1.97,2500);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++)if(wet[j*w+i]){const I=Math.min(W-1,Math.floor(i/K)),J=Math.min(H-1,Math.floor(j/K));let s=0,n=0;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const p=I+a,q=J+b;if(p>=0&&q>=0&&p<W&&q<H&&wc[q*W+p]){const k=1/(0.3+Math.hypot((p+0.5)*K-i,(q+0.5)*K-j));s+=Pc[q*W+p]*k;n+=k}}P[j*w+i]=n?s/n:0}
  yield* solve(w,h,wet,S,P,1.95,500);
  // Speed from the pressure's slope, slowed along the banks (they drag), smoothed a little.
  const dry=wet.map(v=>v?0:1),D=g2Dist(dry,w,h,8),ux=new Float32Array(w*h),uy=new Float32Array(w*h);
  for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const k=j*w+i;if(!wet[k])continue;const f=(a,b)=>wet[a]&&wet[b]?P[a]-P[b]:0,q=(0.35+0.85*w2Sm(Math.min(1,D[k]*S/9)))/(2*S);ux[k]=(f(k-1,k)+f(k,k+1))*q;uy[k]=(f(k-w,k)+f(k,k+w))*q}
  yield;
  const vel=(x,y)=>{const u=(x-x0)/S-0.5,v=(y-y0)/S-0.5,i=Math.floor(u),j=Math.floor(v);if(i<0||j<0||i>=w-1||j>=h-1)return null;const a=u-i,b=v-j,k=j*w+i;let X=0,Y=0,s=0;
    for(const [q,m] of [[k,(1-a)*(1-b)],[k+1,a*(1-b)],[k+w,(1-a)*b],[k+w+1,a*b]])if(wet[q]){X+=ux[q]*m;Y+=uy[q]*m;s+=m}return s<0.3?null:[X/s,Y/s]};
  // Streaks: each is born somewhere in the water, slides along the current as a thin line and thins out again, all inside one loop, so
  // the loop closes without a jump at any speed. Kept as [picture, x, y, tone] on the crossroads' grid; each map takes its own side.
  const N=W2.flow.n,st=W2.flow.step,out=[],sub=3,walk=(x,y,t,dir)=>{const L=[];for(let k=0;k<t*sub;k++){const v=vel(x,y);if(!v)break;x+=v[0]*st/sub*dir;y+=v[1]*st/sub*dir;L.push(x,y)}return L};
  let made=0;
  if(W3)yield* w2Ripples(out,wet,w,h,ux,uy,cx,cy,vel);
  else for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const k=j*w+i;if(!wet[k])continue;const sp=Math.hypot(ux[k],uy[k]);if(sp<1.1)continue;
    const r=ah(i,j,1201);if(r>0.028+0.0022*Math.min(12,sp))continue;
    const life=16+Math.floor(ah(i,j,1202)*13),b0=Math.floor(ah(i,j,1203)*N),kind=ah(i,j,1204),len=Math.min(15,2.5+sp*(0.35+0.6*ah(i,j,1205))),tail=len/sp/st; // px, and how many pictures of travel that is
    const back=walk(cx(i),cy(j),tail,-1),fw=walk(cx(i),cy(j),life,1),path=[];for(let q=back.length-2;q>=0;q-=2)path.push(back[q],back[q+1]);const o=path.length/2;for(const q of fw)path.push(q);
    const tone=kind<0.3?0:kind<0.78?1:kind<0.94?2:3; // a dark trough, soft light, bright, a glint
    for(let f=0;f<life;f++){const e=Math.sin((f+0.5)/life*Math.PI),hd=o+f*sub,tl=Math.round(hd-(tone===3?Math.min(tail,2/sp/st):tail)*sub*Math.min(1,e*1.5));let lx0=1e9,ly0=1e9;
      for(let q=Math.max(0,tl);q<=hd&&q*2<path.length;q++){const x=Math.round(path[q*2]),y=Math.round(path[q*2+1]);if(x===lx0&&y===ly0)continue;lx0=x;ly0=y;
        out.push((b0+f)%N,x,y,tone===0?0:e<0.35?1:tone===2&&(q-tl<sub*2)?1:tone)}}
    if(++made%40===0)yield}
  // Broken water: a light lip on the upstream side of each stone and of the bridge's legs, two lines of ripples trailing off downstream.
  const wake=(x,y,r,far,s)=>{for(const side of [-1,1]){let px=x,py=y+side*r*0.62;const v0=vel(x,y+side*(r*0.62+2))||[1,0],d0=v0[0]>=0?1:-1;px+=d0*r*0.3;
      let last=-1;for(let q=0;q<far*3;q++){const v=vel(px,py);if(!v)break;const m=Math.hypot(v[0],v[1])||1;px+=v[0]/m/3;py+=v[1]/m/3+side*0.075;const i=Math.floor(q/3);if(i===last)continue;last=i;
        for(let f=0;f<N;f++){const z=((i-f+s+side)%8+8)%8;if(z<(i<far*0.5?5:3))out.push(f,Math.round(px),Math.round(py),i<far*0.35&&z<3?2:1)}}}};
  W2.stones.forEach(([x,y,k],n)=>{const r=W2_STONES[k][0].length/2,v=vel(x-r-3,y-1)||vel(x+r+3,y-1)||[1,0],d=v[0]>=0?-1:1,sp=Math.min(1,Math.hypot(v[0],v[1])/8); // d: the upstream side
    wake(x,y-2,r+1,Math.round((5+11*sp)*(W3?0.45:1)),n*3);
    for(let f=0;f<N;f++){const p=Math.sin(f/N*Math.PI*4+n)*0.5+0.5;for(let a=-2;a<=1;a++)if(ah(a,f>>2,1210+n)<0.8)out.push(f,Math.round(x+d*(r+1+(p>0.6?1:0)-(Math.abs(a+0.5)>1?1:0))),y-2+a,p>0.45&&Math.abs(a+0.5)<1?2:1)}});
  for(const y of [10.35*T,11.35*T])wake(CREEK2?25*T-4:27*T+4,y,2,W3?6:13,y);
  w2Cur=out}
// WATER3's current: a ripple is a level line that opens, rides downstream and closes, all inside one loop. A wide one sags a pixel
// in the middle, has a dark trough under it, and often a shorter one follows two rows below, so they sit in small broken patches.
function* w2Ripples(out,wet,w,h,ux,uy,cx,cy,vel){const N=W2.flow.n,st=W2.flow.step;let made=0;
  for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const k=j*w+i;if(!wet[k])continue;const sp=Math.hypot(ux[k],uy[k]);if(sp<0.4)continue;
    const patch=w2Noise(cx(i),cy(j),19,1301);if(ah(i,j,1302)>(W3.many+W3.fast*Math.min(12,sp))*w2Sm(Math.min(1,Math.max(0,(patch-0.22)*1.9))))continue;
    const life=15+Math.floor(ah(i,j,1303)*14),b0=Math.floor(ah(i,j,1304)*N),full=3+ah(i,j,1305)*(4+Math.min(4,sp*0.35)),hi=ah(i,j,1306)<W3.bright,two=ah(i,j,1307)<0.45,side=ah(i,j,1308)<0.5?-1:1;
    let x=cx(i),y=cy(j);
    for(let f=0;f<life;f++){const v=vel(x,y);if(!v)break;x+=v[0]*st*W3.ride;y+=v[1]*st*W3.ride;
      const e=Math.sin((f+0.5)/life*Math.PI),p=(b0+f)%N,line=(mx,my,len,tone,deep)=>{const a=Math.round(mx-len/2),b=Math.round(mx+len/2),n=b-a;
        for(let q=a;q<b;q++){const m=q-a,end=m===0||m===n-1,yy=Math.round(my)+(n>=6&&m>0&&m<n-1&&!(m===1&&n>8)?1:0);if(!vel(q,yy))continue;
          if(deep&&!end)out.push(p,q,yy+1,0);out.push(p,q,yy,end||e<0.45?1:tone===3&&Math.abs(m-n/2)>1.2?2:tone)}};
      if(two&&e>0.5)line(x+side*full*0.4,y+3,full*0.55*e,1,false);
      line(x,y,Math.max(1,full*e),hi?(e>0.85&&full>6?3:2):1,full>4.5)}
    if(++made%40===0)yield}}
// Past the zone's east edge the picture is the last two tiles, back and forth, following the bend (closeEdgeGen): the same rule for its water.
function w2East(A,V){const W=A.w*T,R=(edgeRoads(A)[3]||[]).find(r=>r.kind==='water');
  return (x,y)=>{if(x<W)return V(x,y);if(!R)return -1;const d=Math.floor(x-W),j=Math.round(y-roadBend(R,d));return j<R.a-12||j>=R.b+12?-1:V(W-1-(d%64<32?d%32:31-d%32),j)}}
// CREEK2: the arm to the graveyard's pond is a leak, so its banks close in (tiles alone can't draw a run thinner than one tile).
if(CREEK2){const of=waterField;waterField=(A,g)=>{const V=of(A,g);return A.id!=='graveyard'?V:(x,y)=>{const v=V(x,y);
  return v<0||x<40*T||x>=45*T||y<12*T?v:v-0.24*w2Sm(Math.min(1,Math.max(0,(45*T-x)/(2.2*T))))*w2Sm(Math.min(1,Math.max(0,(x-40*T)/T)))}}}
if(CREEK2){const old=drawBridge;drawBridge=(R,bx,by,t,b,l,r)=>bx>8*T?old(R,bx,by,t,b,l,r):b&&r&&creek2Bridge(R,bx-16,by-16)}
// CREEK2: the same past the south edge, where the creek leaves: the last two tiles, back and forth.
const w2Down=(A,y)=>{const H=A.h*T,d=Math.floor(y-H);return y<H?y:H-1-(d%64<32?d%32:31-d%32)},w2South=(A,V)=>(x,y)=>V(x,w2Down(A,y));
/* ---------- One area ---------- */
function* w2Gen(A){
  if(!WATER2||!readsPixels()||d1On(A))return;
  const gr=areaGroundOf(A),seen=new Uint8Array(A.w*A.h),bodies=[];
  for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){if(seen[y*A.w+x]||gr(x,y)!=='water')continue;const b=[x,y,x,y],Q=[[x,y]];seen[y*A.w+x]=1;
    while(Q.length){const [a,c]=Q.pop();b[0]=Math.min(b[0],a);b[1]=Math.min(b[1],c);b[2]=Math.max(b[2],a);b[3]=Math.max(b[3],c);
      for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const p=a+i,q=c+j;if(p>=0&&q>=0&&p<A.w&&q<A.h&&!seen[q*A.w+p]&&gr(p,q)==='water'){seen[q*A.w+p]=1;Q.push([p,q])}}}
    bodies.push(b)}
  if(!bodies.length)return;
  const g=A.world.getContext('2d'),W=A.w*T,H=A.h*T,cross=A.id==='crossroads',gy=A.id==='graveyard',V=CREEK2&&cross?w2South(A,w2East(A,A.wetV)):w2East(A,A.wetV),L={},ox=gy?-W2.gyx:0,oy=gy?-W2.gyy:0; // ox, oy: this map's corner on the shared grid
  const loop=(k,K)=>L[k]||(L[k]=w2Loop(K.n,K.step));A.w2=[];
  if(cross)W2.stones.forEach(([x,y,k])=>W2_STONES[k].forEach((r,j)=>{for(let i=0;i<r.length;i++)if(r[i]!=='.'){g.fillStyle=W2_COL[r[i]];g.fillRect(x-(r.length>>1)+i,y+j-W2_STONES[k].length+1,1,1)}}));
  const MUD=new Set([AP.mud,AP.mudDk,'#2c2820','#2a231b','#241e17'].map(h=>w2Px(h,255)));
  for(const b of bodies){const X0=Math.max(0,b[0]*T-8),Y0=Math.max(0,b[1]*T-8),X1=Math.min(W,(b[2]+1)*T+8),Y1=Math.min(H,(b[3]+1)*T+8),out=cross&&b[2]===A.w-1?W2.edge:0,w=X1-X0+out,down=CREEK2&&cross&&b[3]===A.h-1?W2.edge:0,h=Y1-Y0+(down||(out?3*T:0)),win=X1-X0;
    // What's drawn there now: the water itself (so nothing goes over reeds, lily pads, the bridge, a fallen fence) and bare mud.
    const im=g.getImageData(X0,Y0,win,h),p=new Uint32Array(im.data.buffer),cl=new Uint8Array(w*h),cls=c=>{const r=c&255,gg=c>>8&255,bb=c>>16&255;return MUD.has(c)?2:bb>=r*1.5&&gg>=r&&bb>=gg&&bb<80?1:0};
    for(let y=0;y<h;y++)for(let x=0;x<win;x++)cl[y*w+x]=cls(p[y*win+x]);
    if(out){const e=A.world.edgeRight,ei=new Uint32Array(e.getContext('2d').getImageData(e.width-out,Y0,out,h).data.buffer);for(let y=0;y<h;y++)for(let d=0;d<out;d++){const c=ei[y*out+out-1-d],r=c&255,bb=c>>16&255;cl[y*w+win+d]=bb>=r*1.4&&bb>18?1:0}}
    if(down){const e=A.world.edgeBot,ew=Math.min(win,e.width-X0),eh=Math.min(down,e.height),ei=new Uint32Array(e.getContext('2d').getImageData(X0,0,ew,eh).data.buffer);
      for(let y=0;y<eh;y++)for(let x=0;x<ew;x++){const c=ei[y*ew+x],r=c&255,bb=c>>16&255;cl[(H-Y0+y)*w+x]=bb>=r*1.4&&bb>18?1:0}}
    yield;
    if(gy){for(let i=0;i<p.length;i++)if(cl[i]===1){const x=X0+i%win,t=Math.min(1,Math.max(0,(45*T-x)/(6*T))),k=1-(1-W2.dark)*w2Sm(t),c=p[i];p[i]=((255<<24)|((c>>16&255)*k<<16)|((c>>8&255)*k<<8)|((c&255)*k))>>>0} // heavier and darker the deeper into the graveyard
      g.putImageData(im,X0,Y0);yield}
    const wat=new Uint8Array(w*h),land=new Uint8Array(w*h);for(let y=0;y<h;y++){for(let x=0;x<w;x++){const i=y*w+x,v=V(x+X0,y+Y0)>=0;wat[i]=v?1:0;land[i]=v?0:1}if(y%16===15)yield}
    const dI=g2Dist(land,w,h,8),dU=g2Dist(wat,w,h,8);yield;
    // The shore
    for(let y=0;y<h;y++){for(let x=0;x<w;x++){const i=y*w+x,s=wat[i]?-dI[i]+0.5:dU[i]-0.5;if(s<-1.9||s>2.4||!cl[i])continue;
        const gx=x+X0,yy=y+Y0,sx=gx+ox,sy=yy+oy,kn=w2Kind(A,gx,yy),K=W2.kinds[kn],l=loop('s'+kn,K),dim=x>=win?1-0.45*Math.min(1,(x-win)/130):yy>=H?1-0.45*Math.min(1,(yy-H)/130):1;
        const ph=w2Noise(sx,sy,30,1220)*9+w2Noise(sx+11,sy,11,1221)*2,rg=(w2Noise(sx,sy,4,1222)-0.5)*0.9,on=w2Noise(sx,sy,9,1223)<0.54&&ah(sx>>1,sy>>1,1223)<0.8,hi=ah(sx>>2,sy>>1,1224)<0.35,FI=w2Px(K.film,255*dim),LI=w2Px(hi?K.line:K.line2,225*dim);
        for(let f=0;f<K.n;f++){const e=0.3+K.reach*Math.sin(f/K.n*6.2832+ph)+rg;
          if(Math.abs(s-e)<0.55&&on)l.put(f,gx,yy,LI);else if(s<e&&s>0)l.put(f,gx,yy,FI)}}if(y%8===7)yield}
    // Still water: thin ripples that open and close where they are while drifting a few pixels, and a ring now and then.
    const inW=(x,y)=>x>=X0&&y>=Y0&&x<X0+w&&y<Y0+h&&cl[(y-Y0)*w+x-X0]===1&&dI[(y-Y0)*w+x-X0]>2;
    const cells=(b[2]-b[0]+1)*(b[3]-b[1]+1);
    for(let n=0;n<cells*1.1;n++){const x=X0+ah(n,b[0],1230)*win,y=Math.floor(Y0+ah(n,b[0],1231)*h),kn=w2Kind(A,x,y),K=W2.kinds[kn];if(!K.rip||!inW(Math.floor(x),y))continue;
      const l=loop('s'+kn,K),life=Math.floor(K.n*(0.45+0.4*ah(n,b[0],1232))),b0=Math.floor(ah(n,b[0],1233)*K.n),full=3+ah(n,b[0],1234)*7,hi=ah(n,b[0],1235)<0.3;
      for(let f=0;f<life;f++){const e=Math.sin((f+0.5)/life*Math.PI),m=x+(f-life/2)*K.step*K.drift,z=full*e/2;for(let q=Math.round(m-z);q<Math.round(m+z);q++)if(inW(q,y))l.put((b0+f)%K.n,q,y,w2Px(hi&&e>0.6&&Math.abs(q-m)<z*0.6?K.rip2:K.rip,235))}}
    for(let n=0,k=0;n<40;n++){const x=Math.round(X0+ah(n,b[1],1240)*win),y=Math.round(Y0+ah(n,b[1],1241)*h),kn=w2Kind(A,x,y),K=W2.kinds[kn];if(!K.rings||k>=K.rings||!inW(x-6,y)||!inW(x+6,y)||!inW(x,y-3)||!inW(x,y+3))continue;
      const l=loop('s'+kn,K),b0=Math.floor((k+0.6*ah(n,b[1],1242))/K.rings*K.n);k++;
      for(let f=0;f<9;f++){const r=1+f*0.95,seg=f>5?0.55:f>3?0.8:1,done=new Set();for(let a=0;a<40;a++){const an=a/40*6.2832,qx=Math.round(x+Math.cos(an)*r),qy=Math.round(y+Math.sin(an)*r*0.5),id=qx*4096+qy;if(done.has(id)||!inW(qx,qy)||ah(a>>2,n,1243)>seg)continue;done.add(id);l.put((b0+f)%K.n,qx,qy,w2Px(f<5?K.rip2:K.rip,235))}}}
    // The current: this map's side of the border (the crossroads draws the shared columns), only where creek water shows.
    if(cross&&out||gy&&b[2]===A.w-1){if(!w2Cur)yield* w2CurrentGen();const l=loop('flow',W2.flow),
        TN=[w2Px('#0e1d27',200),w2Px('#2c5163',230),w2Px('#4a7887',240),w2Px('#94b5b6',240)],q=w2Cur;
      for(let k=0;k<q.length;k+=4){const x=q[k+1]-ox,y=q[k+2]-oy,i=(y-Y0)*w+x-X0;if(x<X0||y<Y0||x>=X0+w||y>=Y0+h||cl[i]!==1||(gy&&x>=W2.gyx))continue;
        let c=TN[q[k+3]];if(gy||x>=W||y>=H){const d=gy?1-0.25*Math.min(1,(45*T-x)/(6*T)):x<W?1-0.45*Math.min(1,(y-H)/130):1-0.45*Math.min(1,(x-W)/130);c=((c&0xff000000)|((c>>16&255)*d<<16)|((c>>8&255)*d<<8)|((c&255)*d))>>>0}
        l.put(q[k],x,y,c);if(k%40000===0)yield}}
    yield}
  for(const k in L){const s=yield* L[k].pack();if(s)A.w2.push(s)}}
// The painted light dashes on the old water stand still, so they're left out when this is on (js/area.js), and so are the live
// rings that opened at random anywhere: not on running water, and the ponds have their own.
const w2Spots=(A,l)=>WATER2&&A.w2&&A.w2.length&&A.tint!=='earth'?[]:l;
// Every frame, on the ground, under everyone: the pieces in view of area A (x0..y1 on A's own grid). js/render.js, js/join.js.
function w2Draw(A,x0,y0,x1,y1){if(!A||!A.w2)return;
  for(const s of A.w2){const f=Math.floor(time/s.step)%s.n;
    for(const b of s.bits)if(b.x<x1&&b.y<y1&&b.x+b.w>x0&&b.y+b.h>y0)lx.drawImage(s.im,(f%b.cols)*b.w,b.sy+Math.floor(f/b.cols)*b.h,b.w,b.h,b.x,b.y,b.w,b.h)}}
