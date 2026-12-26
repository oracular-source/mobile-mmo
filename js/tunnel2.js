// The rat tunnel's love pass (Art 2, Dec 23; only the rat tunnel). TUN1: a burrow dug under a road: packed
// earth with worn runs, pebbles, damp, broken earth-and-rock walls. LIGHT2: daylight only falls in at the sinkhole and dies away
// down the tunnel; deeper in, only things that really glow. PROP1: the cart is a wreck. Pictures: js/data/tunnel2.js
// (tools/tunnel2/draw.py). The map, the walls you bump into and the rat holes stay as they are. The painter's own hash only, never rng().
'use strict';
const TUN2=typeof location==='undefined'||!/[?&]tun1=[AB]\b/.test(location.search); // live (his yes, Dec 24); ?tun1=A|B still shows Art 1's two takes until they go
const tun2On=A=>TUN2&&!!A&&A.id==='rat_tunnel';
// The two shafts stood in the middle of the floor under solid roof: out. A lantern someone dropped as they ran, still burning just
// inside Gnawbone's den on the side you come in from (it never blocks).
const TUN2_DAY={x:128,y:30};       // the foot of the hole, in game pixels
function tun2Lights(A){
  A.tunDay=1;
  A.lights.push({x:TUN2_DAY.x,y:TUN2_DAY.y,r:96,w:0,c:36},{x:TUN2_DAY.x+6,y:92,r:80,w:0,c:12}); // strongest on the slide, thinner across the floor
  A.objs.forEach(o=>{const L=A.lights.find(l=>Math.abs(l.x-o.x*T-8)<1&&(l.y===o.y*T+10||l.y===o.y*T+9));if(!L)return;
    if(o.kind==='ground_lantern')L.r=76;            // the den's main light, from the way in
    if(o.kind==='glow_caps'){L.r=17;L.c=17}})}      // a mushroom lights its own patch, not half the room
// Runs worn into the floor: from the slide to the warren, the pool, the side burrow and the den (tile numbers).
const TUN2_RUNS=[[[8,3],[7.6,6],[7.3,9],[7.4,13],[7.4,16.5],[9,18.6],[12,19.8],[16,20.4],[19,21.6],[19.6,24.5],[21.5,26.3],[24,28.3],[28,29.2],[31.5,30]],
  [[8,5],[11,7],[15,9.4],[19,9.2],[24,8.6],[28,7],[30.5,5.2]],[[21,10],[20.3,13],[18.8,16],[18.4,19.5],[18.8,21.5]],[[25,9.5],[26.5,12.5],[28.5,16],[30.3,20],[30.4,24.5],[31,28]],
  [[10,20],[8.8,22.5],[9.6,25.2],[13,26.6],[18.5,26],[21,26.4]],[[36,29.6],[40,29],[42,30]]];
const tun2Pack=h=>((255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16))>>>0;
const tun2Shade=(c,k)=>{const f=v=>Math.max(0,Math.min(255,Math.round(v*k)));return ((c&0xff000000)|(f((c>>16)&255)<<16)|(f((c>>8)&255)<<8)|f(c&255))>>>0};
/* The floor. Four close earths in soft uneven blobs (never squares), then what happened to it: runs worn smooth and paler by feet and
   claws, crumbs and pebbles kicked to their sides and gathered at the walls, dark damp where water gets in. */
const TUN2_DAMP=[[12.5,18.4,26],[19.4,12.2,22],[7.7,14.4,18],[21.6,9.2,22],[28.4,17.5,16],[30.2,33,30],[39,29.6,20],[13,23.5,78],[24.5,27.2,16],[5.4,7.6,20],[34.6,27.4,18],[30.2,22,12]]; // x, y (tiles), size
/* TUN4 (Art 2, Dec 26; DRAFT, ?tun4=1). Owner, Dec 26 01:42, after the mudslide road went everywhere: "rat tunnels should get a double check
   too". Beside that road the floor read grey and plain. So: the same earths and darkness, a hair warmer (more read as red beside the tan walls), tone broken
   into 2 px crumbs, and the road's slumped folds at the slide's foot, along the walls and in patches. The worn runs stay smooth. */
const TUN4=typeof location!=='undefined'&&/[?&]tun4=1\b/.test(location.search);
function tun4Floor(){
  const O=96*T,p=(q,s)=>g3Noise(O,O,46*T,37*T,q,s),pat=p(28,1205),bend=p(22,1204),mid=p(15,1202),sml=p(5,1203),X=8*T,Y=4.6*T; // the slide's foot
  const clay=c=>{const r=c&255,g=(c>>8)&255,b=(c>>16)&255;return((255<<24)|(Math.round(b*0.97)<<16)|(Math.round(g*1.01)<<8)|Math.min(255,Math.round(r*1.06)))>>>0};
  return (c,px,py,run,wet,e)=>{const x=px+O,y=py+O,d=Math.hypot(px-X,(py-Y)*1.1)/T/5,n=d>=1?0:1-d*d*(3-2*d);let k=1+(ah(x>>1,y>>1,1207)-0.5)*0.14;
    const w=pat(x,y*1.4)+n*0.3+(e<7?0.14:0)-(run?0.3:0)-(wet>0.32?0.25:0)+(sml(x,y)-0.5)*0.2;
    if(w>0.52){const q=(y+(bend(x,y*0.32)-0.5)*46+(mid(x+17,y*0.5)-0.5)*12+(sml(x,y)-0.5)*5)/7,f=q-Math.floor(q);
      if(ah(Math.floor(q),(x+Math.floor(q)*5)/9|0,1208)>0.3){const s=Math.min(1,(w-0.52)*6);k*=f<0.24?1+0.3*s:f>0.8?1-0.32*s:1}}
    return tun2Shade(clay(c),k)}}
function tun2Px(A,types,at,d32,W,H){const g4=TUN4?tun4Floor():null;
  const base=['#2c2319','#32281d','#382d21','#3e3225'].map(tun2Pack),worn=['#3c3022','#433526','#47392a'].map(tun2Pack),damp=['#1f1912','#241d15','#292118'].map(tun2Pack);
  const big=noiseGrid(W+64,H+64,37,951),mid=noiseGrid(W+64,H+64,13,952),sml=noiseGrid(W+64,H+64,4.5,953),wob=noiseGrid(W+64,H+64,21,954);
  const wall=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(!AREA_TILES[A.rows[y>>4][x>>4]].walk&&A.rows[y>>4][x>>4]!=='~'&&A.rows[y>>4][x>>4]!=='p')wall[y*W+x]=1;
  const dE=g2Dist(wall,W,H,40),dR=new Float32Array(W*H).fill(99);
  for(const L of TUN2_RUNS)for(let s=0;s+1<L.length;s++){const [ax,ay]=L[s],[bx,by]=L[s+1],n=Math.ceil(Math.hypot(bx-ax,by-ay)*4);
    for(let i=0;i<=n;i++){const cx=(ax+(bx-ax)*i/n)*T+8,cy=(ay+(by-ay)*i/n)*T+8;
      for(let y=Math.max(0,cy-18|0);y<Math.min(H,cy+18);y++)for(let x=Math.max(0,cx-20|0);x<Math.min(W,cx+20);x++){const d=Math.hypot(x-cx,(y-cy)*1.15),k=y*W+x;if(d<dR[k])dR[k]=d}}}
  // each rat hole has its own little run, straight out of the mouth
  A.holes.forEach(h=>{for(let i=0;i<22;i++){const cx=h.tx*T+8+(wob(h.tx*T,i+h.ty*T)-0.5)*14*i/22,cy=(h.ty+1)*T+i;for(let y=cy-6|0;y<cy+6;y++)for(let x=cx-7|0;x<cx+7;x++)if(x>=0&&y>=0&&x<W&&y<H){const d=Math.hypot(x-cx,y-cy)+5+i*0.14,k=y*W+x;if(d<dR[k])dR[k]=d}}});
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(wall[i]&&dE[i]===0&&!(dE[Math.min(W*H-1,i+W*9)]>0||dE[Math.max(0,i-W*9)]>0||dE[i+9]>0||dE[Math.max(0,i-9)]>0))continue; // deep in the rock: never seen
    const m=mid(x,y),b=big(x,y),s=sml(x,y);let v=b*0.55+m*0.45+(s-0.5)*0.24;
    let c=base[v<0.38?0:v<0.5?1:v<0.63?2:3];
    const r=dR[i]+(m-0.5)*13+(wob(x+9,y)-0.5)*10+(s-0.5)*7+1,e=dE[Math.max(0,Math.min(H-1,y+((wob(x+30,y+7)-0.5)*16|0)))*W+Math.max(0,Math.min(W-1,x+((wob(x,y+40)-0.5)*16|0)))]; // wall distance, bent so no tile corner shows
    if(r<8&&e>2)c=worn[r<3&&s>0.45?2:r<5.5&&s>0.25?0:1];else if(r<9.5&&s<0.5)c=base[0]; // a run's soft edge, a hair darker just outside
    let w=0;for(const [px,py,pr] of TUN2_DAMP){const dx=x-px*T-8,dy=(y-py*T-8)*1.4;if(Math.abs(dx)<pr*1.5&&Math.abs(dy)<pr*1.5)w=Math.max(w,1.2-Math.hypot(dx,dy)/pr)}
    if(w>0){w+=(m-0.5)*0.8+(s-0.5)*0.3;if(w>0.32)c=damp[w>0.75?0:w>0.5?1:2]}
    if(g4)c=g4(c,x,y,r<8&&e>2,w,e);
    if(e<3+m*7)c=tun2Shade(c,e<1.5+m*3?0.72:0.86);                 // loose dark crumbs drifted at the foot of the walls
    d32[i]=c}
  // scrapes and lumps in the packed earth: short flat dabs, a lit one over a dark one, so the ground has a grain without noise
  for(let gy=0;gy<H/7;gy++)for(let gx=0;gx<W/9;gx++){const q=ah(gx,gy,980);if(q>0.55)continue;const x=gx*9+Math.floor(ah(gx,gy,981)*9),y=gy*7+Math.floor(ah(gx,gy,982)*7),n=2+Math.floor(ah(gx,gy,983)*4);
    if(x+n>=W||y+1>=H||dE[y*W+x]<3)continue;for(let k=0;k<n;k++){const i=y*W+x+k;if(q<0.36)d32[i]=tun2Shade(d32[i],1.2);if((q>0.2||k>0)&&(k<n-1||q>0.3))d32[i+W]=tun2Shade(d32[i+W],0.76)}}
  // crumbs, pebbles and clods: each with a lit top and a dark underside, in little groups
  const put=(x,y,c)=>{if(x>=0&&y>=0&&x<W&&y<H)d32[y*W+x]=c},P1=tun2Pack('#5d5244'),P2=tun2Pack('#494036'),P3=tun2Pack('#19130d'),C1=tun2Pack('#514230'),C2=tun2Pack('#3b2f22');
  for(let gy=0;gy<H/12;gy++)for(let gx=0;gx<W/12;gx++){const q=ah(gx,gy,960),x=gx*12+Math.floor(ah(gx,gy,961)*12),y=gy*12+Math.floor(ah(gx,gy,962)*12);if(x>=W||y>=H)continue;
    const e=dE[y*W+x],r=dR[y*W+x];if(e<2)continue;const near=e<13?0.42:r>9&&r<17?0.32:r<9?0.05:0.13;if(q>near)continue;
    const n=1+Math.floor(ah(gx,gy,963)*4);for(let k=0;k<n;k++){const px=x+Math.floor((ah(gx+k,gy,964)-0.5)*11),py=y+Math.floor((ah(gx,gy+k,965)-0.5)*7),z=ah(gx+k*7,gy,966);
      const st=z<0.35,a=st?P1:C1,b2=st?P2:C2;put(px,py,a);if(z>0.12){put(px+1,py,z>0.6?a:b2)}if(z>0.75){put(px,py-1,a);put(px+2,py,b2)}put(px,py+1,P3);if(z>0.12)put(px+1,py+1,P3)}}
}
/* The walls, on the same drawn edge as before (so you stop where you always did). Where the floor lies below, a broken face of uneven
   height: slabs of earth and rock split off at odd places, each a flat tone with a lit left edge and a dark crack, layers of
   darker soil, crumbs at the foot. Along the sides and the near rim, a rough lip of the same stuff a few pixels wide, then dark. */
function* tun2Walls(A,g,M,W,H){
  const img=g.createImageData(W,H),d32=new Uint32Array(img.data.buffer),E=['#120d09','#1b140e','#271d14','#35281b','#443423','#54412c','#665037'].map(tun2Pack),deep=tun2Pack(AP.earth),deep2=tun2Pack('#14100c');
  const N1=noiseGrid(W+64,H+64,11,971),N2=noiseGrid(W+64,H+64,4,972),N3=noiseGrid(W+64,H+64,26,973);
  const wall=(x,y)=>x<0||y<0||x>=W||y>=H?1:M[y*W+x];
  const fl=new Uint8Array(W*H);for(let i=0;i<W*H;i++)fl[i]=M[i]?0:1;const dF=g2Dist(fl,W,H,14);
  const down=new Uint8Array(W*H);for(let x=0;x<W;x++){let n=99;for(let y=H-1;y>=0;y--){const i=y*W+x;if(!M[i])n=0;else n=Math.min(99,n+1);down[i]=n}}
  for(let y=0;y<H;y++){for(let x=0;x<W;x++){const i=y*W+x;
    if(!M[i]){ // the floor right under a face lies in its shadow
      const s=ah(x,y,974);if(wall(x,y-1)&&y>0)d32[i]=E[1];else if((wall(x,y-2)||wall(x,y-3))&&s<0.6)d32[i]=E[2];continue}
    const k=down[i],n1=N1(x,y),n2=N2(x,y),hgt=10+Math.round(n1*5); // the face is at least as tall as it was, and ragged on top
    if(k<=hgt){
      const f=y+k; // the row of its foot, so a slab leans with the wall
      const sl=x+(f-y)*0.35*(N3(x,f)>0.5?1:-1)+N1(x+40,f)*9,id=Math.floor(sl/8),jt=Math.floor(ah(id,f>>4,975)*4),u=sl-id*8-jt*0.5,z=ah(id,f>>5,976);
      let t=z<0.25?3:z<0.75?4:5;
      const lay=7+Math.round((n2-0.5)*3)+(id%2);              // a darker layer of soil, broken from slab to slab
      if(k===lay||k===lay-1&&n1>0.5)t-=1;else if(k<lay-1)t-=1;
      if(u<1)t+=1;else if(u>6.4)t-=2;                          // each slab's lit side, the crack after it
      if(k>=hgt-1)t=n2>0.35?6:5;else if(k===hgt-2)t+=1;       // the worn top edge catches the light
      if(k<=2)t=Math.min(t,k===1?1:2);
      if(n2>0.8)t-=1;
      d32[i]=E[Math.max(0,Math.min(6,t))];continue}
    const e=dF[i],lip=3.5+n1*5; // the sides and the near rim
    if(e<lip){const north=y>0&&!wall(x,y-1)||y>1&&!wall(x,y-2);let t=north?5:e<1.5?3:e<lip*0.55?2+(n2>0.55):1+(n2>0.6);
      if(north&&n2<0.3)t=4;if(ah(x>>1,y>>1,977)<0.05)t+=1;d32[i]=E[Math.max(0,t)];continue}
    d32[i]=n1>0.8&&n2>0.6?deep2:deep}yield}
  yield* putOverGen(g,img)}
// Pictures laid into the ground once the walls stand: the mudslide with the hole above it, roots, puddles where it drips, bedded stones.
const TUN2_PUD=[[0,12.6,18.6],[1,19.3,12.3],[1,7.9,14.2],[3,7.1,15],[2,21.7,9.4],[1,28.4,17.6],[0,30,33.1],[3,31.3,32.5],[1,39,29.7],[3,5.4,7.8]];
const TUN2_ROOT=[[0,11,6],[4,6.6,4.6],[1,22.5,7],[3,25.4,5.9],[0,15.6,18],[2,12.6,18],[3,31.4,26.1],[1,35.4,26.3],[4,38.2,26.2],[2,28.6,3.6],[4,19.3,18.5],[1,17.5,8.6],[0,40.8,27.4],[2,7.4,9.4],[4,14.2,9.2]];
function tun2Dress(A,R,wall){
  TUN2_PUD.forEach(([k,x,y])=>drawPic(R,TUNNEL2['puddle'+k],Math.round(x*T)+8,Math.round(y*T)+8));
  // A root starts at the foot of the wall nearest its spot, if there is one within a tile and a half.
  TUN2_ROOT.forEach(([k,x,y])=>{let X=Math.round(x*T);A.holes.forEach(h=>{const q=X-h.tx*T-8;if(Math.abs(q)<17&&Math.abs(y-h.ty)<2.5)X+=(q<0?-1:1)*(17-Math.abs(q))}); // never across a rat hole
    for(let d=0;d<26;d++)for(const s of [1,-1]){const Y=Math.round(y*T)+d*s;if(wall(X,Y)&&wall(X,Y-8)&&!wall(X,Y+1)&&!wall(X,Y+9)){drawPic(R,TUNNEL2['root'+k],X,Y);return}}});
  drawPic(R,TUNNEL2.lost,10*T-2,6*T+1);drawPic(R,TUNNEL2.sack,11*T+2,7*T+8); // thrown clear of the cart: flat, you walk over them
  drawPic(R,TUNNEL2.ramp,7*T,T)}
// Things: the wreck, the bone heap, the earth thrown out of the burrows. True when it drew the thing.
function tun2Obj(R,o,X,Y){
  if(o.kind==='cart'){drawPic(R,TUNNEL2.cart,X,Y);return true}
  if(o.kind==='gnaw_pile'){drawPic(R,TUNNEL2.heap,X,Y);return true}
  // the gnawed bones as they were, with their black outline turned to dark earth
  if((o.kind==='gnawed_bones'||o.kind==='stalagmite')&&!tun2In){tun2In=1;drawObj({fillRect(){}},(x,y,w,h,c)=>R(x,y,w,h,c===AP.out?'#1a140e':c),o);tun2In=0;return true}
  return false}
function tun2Mound(R,bx,by,tx,ty){drawPic(R,TUNNEL2['mound'+(tx>>1)%3],bx,by)}
/* The daylight itself, live: one soft wedge from the hole down the slide, widening and fading as it goes, three paler streaks in it,
   breathing very slowly, with dust hanging in it. Worked out once as a small picture. */
let tun2Wedge=null,tun2In=0;
function tun2Day(A){
  const X=TUN2_DAY.x-52,Y=4,w=120,h=112;if(X>camX+VW||Y>camY+VH||X+w<camX||Y+h<camY)return;
  if(!tun2Wedge){const c=document.createElement('canvas');c.width=w;c.height=h;const q=c.getContext('2d'),im=q.createImageData(w,h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const t=y/h,cx=52+t*13,half=12+t*31,u=(x-cx)/half;if(Math.abs(u)>=1)continue;
      const st=Math.max(0,Math.sin(u*7.5+1.1))*0.5+0.5,a=(1-u*u)*Math.pow(1-t,1.25)*Math.min(1,y/7)*(0.35+0.65*st),p=(y*w+x)*4;im.data[p]=196;im.data[p+1]=212;im.data[p+2]=214;im.data[p+3]=Math.round(a*82)}
    q.putImageData(im,0,0);tun2Wedge=c}
  lx.globalCompositeOperation='screen';lx.globalAlpha=0.88+0.12*Math.sin(time*0.45);lx.drawImage(tun2Wedge,X,Y);
  for(let i=0;i<11;i++){const ph=(time*0.035+i*0.091)%1,y=14+ph*82,hw=9+ph*20,x=TUN2_DAY.x+ph*10+((ah(i,2,980)*2-1)*hw)+Math.sin(time*0.5+i*2)*2.5;
    lx.globalAlpha=0.7*Math.sin(ph*Math.PI)*(1-ph*0.6)*(0.55+0.45*Math.sin(time*1.7+i*1.9));lx.fillStyle='#e6ece4';lx.fillRect(Math.round(x),Math.round(y),1,1)}
  lx.globalCompositeOperation='source-over';lx.globalAlpha=1}
