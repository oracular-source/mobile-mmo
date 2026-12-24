// WIND2 (Art 2, live Dec 24, owner: wind you can see; ?wind2=0 turns it off): now and then a gust crosses the screen from the west and
// everything it reaches answers in turn: grass leans, bushes shiver, the outer leaf clumps of the trees swing and settle, a few leaves
// blow along. In between it's nearly still (one loose leaf now and then). Bushes also jostle when somebody brushes past. Looks only:
// nothing here touches the game's own dice, hitboxes or the sim. Which clumps move: js/data/wind2.js (tools/wind2/sway.py).
// WINDALL (Dec 24, owner: "We need to make sure that all trees get blown by the wind"): every tree and bush on screen answers, in every
// area: firs, pines and dead trees bend from the foot up (WIND2_DATA.bend), and the dead bushes painted in the ground bend too.
// Check: python3 tools/wind2/check.py
'use strict';
const WIND2=typeof location!=='undefined'&&!/[?&]wind2=0/.test(location.search);
// Per area: seconds between gusts, strength (leaves and grass; the trees always take the full swing), leaves per gust.
const WIND_AREA={crossroads:{every:[15,30],k:1,n:26,leaf:'green'},town1:{every:[18,34],k:0.8,n:14,leaf:'green'},
  wolfwood:{every:[17,34],k:0.85,n:26,leaf:'wood'},chapel:{every:[18,36],k:0.75,n:17,leaf:'dry'},graveyard:{every:[24,40],k:0.65,n:11,leaf:'dead'}};
const WIND_V=115,WP=4; // how fast the front travels (game pixels a second); room round a swaying picture (the furthest a tip can swing)
const WIND_SEQ={full:[1,2,3,4,3,2,3,4,5,6,0],bush:[1,2,3,4,2,3,5,6,0],brush:[3,4,6,2,5,6,0]};
const WIND_LEAF={green:[['#9ab868','#5d7b42'],['#b0c878','#6a8550'],['#d0b458','#947a38'],['#c08a48','#82582e']],wood:[['#7d9a58','#4c6838'],['#c08a48','#82582e'],['#a87a44','#6c4a28']],
  dry:[['#c08a48','#82582e'],['#a8946a','#6e6044'],['#8a9c60','#5a6a42']],dead:[['#a87848','#6c4a30'],['#948260','#5e503c']]};
const WIND_TUMBLE=[['aab'],['.a','ab'],['a','a','b'],['ab'],['aa','.b'],['b']]; // a leaf turning over, light side a, dark side b
const windS={A:null,g:null,id:0,next:0,last:0,act:[],lv:[],pics:[],scan:0,bush:null,tg:null,prep:0,loose:0,built:0};
const wRnd=(a,b)=>a+Math.random()*(b-a);
// THE HOOK FOR SOUND: null when no gust is on, else where it is: x = the front (world pixels), pan = -1 left .. 1 right of you,
// near = how strongly it's blowing where you stand right now (0..1: use it as the volume), k = the gust's strength, area = area id.
function windGust(){const g=windS.g;if(!g)return null;const x=g.x0+WIND_V*(time-g.t0);
  return{x:x,pan:Math.max(-1,Math.min(1,(x-player.x)/160)),near:windAt(player.x,player.y)*g.k,k:g.k,area:windS.A&&windS.A.id}}
const windArr=(g,x,y)=>g.t0+(x-g.x0+11*Math.sin(y/31+g.s)+6*Math.sin(y/13+g.s*2))/WIND_V; // when the front (a wavy line) gets here
function windAt(x,y){const g=windS.g;if(!g)return 0;const t=time-windArr(g,x,y);return t<0?0:t<0.25?t*4:t<0.9?1:Math.max(0,1-(t-0.9)/0.9)}
function windStart(k){const S=windS,C=WIND_AREA[S.A&&S.A.id];if(!C)return;S.g={id:++S.id,x0:camX-34,t0:time,k:k||C.k*wRnd(0.85,1.1),s:Math.random()*6,left:C.n,fx:camX-34}}
function windReset(A){const S=windS;S.act.forEach(a=>{windRest(a);a.e.wact=null});S.act.length=0;S.lv.length=0;S.g=null;S.pics.forEach(p=>{p.sway=null});S.pics.length=0; // the swaying pictures of the last area go
  S.A=A;S.bush=S.tg=null;S.next=time+wRnd(6,16);S.loose=time+wRnd(3,8)}

/* ---- the swaying pictures: made once each, from the picture's own pixels and its movement letters ---- */
const WIND_LET='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef'; // steps of 4: moves 1 px at the peak, 1 px, 2 px, 3 px; the second half (17-32) moves up and down
const windOff=(c,f,sg)=>{const i=c-1,v=WIND2_DATA.frames[f][i%4],a=(i>>2)%4;return sg*(a===0?(v>=2?1:0):a===1?Math.sign(v):a===2?Math.min(v,v===3?2:1):v)};
const WIND_BENT=new Set(typeof WIND2_DATA!=='undefined'?WIND2_DATA.bent:[]);
const windRows=(rows,w,h,f)=>rows.forEach((r,y)=>{let x=0;r.replace(/(\d*)(.)/g,(m,n,ch)=>{for(let k=n?+n:1;k--;x++)if(ch!=='.')f((y+WP)*(w+2*WP)+x+WP,ch);return ''})});
// What a picture is made of, 3 px of room round it: px (colour number per pixel, 0 = nothing), mv (movement letter, 0 = holds still).
function windSrc(e){const P=e.bush||e.tree;if(P.src)return P.src;let w,h,px,mv;
  if(P.t2){const D=TREES2.pics[P.t2],M=WIND2_DATA.maps[P.t2];w=D.w;h=D.h;px=new Uint8Array((w+2*WP)*(h+2*WP));mv=new Uint8Array(px.length);
    const dead=/^dead/.test(P.t2);windRows(D.rows,w,h,(i,ch)=>{if(ch!=='o'||dead)px[i]=ch.charCodeAt(0)});
    if(dead){const W=w+2*WP,q=px.slice(),L=c=>c>=97&&c<=103;for(let i=W;i<px.length-W;i++)if(q[i]===111){let l=0,k=0;for(const d of[1,-1,W,-W,W+1,-W-1,1-W,W-1]){const c=q[i+d];if(L(c))l++;else if(c&&c!==111)k++}px[i]=k>l?1:2}} // its dark edge only runs along part of it, so it moves with the wood (1 bark, 2 leaf)
    windRows(M,w,h,(i,ch)=>{mv[i]=WIND_LET.indexOf(ch)+1});
    return P.src={w:w+2*WP,h:h+2*WP,px:px,mv:mv,dead:dead,bend:WIND_BENT.has(P.t2),t2:P.t2.split('|')[0],shade:P.t2s}}
  if(P.d){w=P.w;h=P.h;px=new Uint32Array((w+2*WP)*(h+2*WP));const d=new Uint32Array(P.d.buffer);for(let y=0;y<h;y++)for(let x=0;x<w;x++)px[(y+WP)*(w+2*WP)+x+WP]=d[y*w+x]}
  else{w=P.c.width;h=P.c.height;px=new Uint32Array((w+2*WP)*(h+2*WP));P.rec.forEach(([x,y,a,b,col])=>{const n=parseInt(col.slice(1),16),v=(255<<24|(n&255)<<16|(n&65280)|n>>16)>>>0;
    for(let j=y;j<y+b;j++)for(let i=x;i<x+a;i++)if(i>=0&&j>=0&&i<w&&j<h)px[(j+WP)*(w+2*WP)+i+WP]=v})}
  // A bush: small clumps about 6 px across, the bottom third holds still, the top ones and the ones at the sides swing.
  let x0=w,x1=0,y0=h,y1=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(px[(y+WP)*(w+2*WP)+x+WP]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
  const seeds=[];for(let y=y0;y<=y1;y+=5)for(let x=x0;x<=x1;x+=6)seeds.push([x+ah(x,y,881)*5,y+ah(x,y,882)*4]);mv=new Uint8Array(px.length);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const i=(y+WP)*(w+2*WP)+x+WP;if(!px[i])continue;let b=null,bd=1e9;for(const s of seeds){const d=(s[0]-x)**2+(s[1]-y)**2*1.4;if(d<bd){bd=d;b=s}}
    const up=(y1-b[1])/(y1-y0+1);if(up>0.36)mv[i]=(up>0.62?9:5)+Math.min(3,Math.floor((b[0]-x0)/(x1-x0+1)*4))}
  return P.src={w:w+2*WP,h:h+2*WP,px:px,mv:mv}}
// A bend: every pixel has its place at the height of the gust (letter = across 0..4, up or down -2..2) and WIND2_DATA.bend says how far
// along that way it is in frame f. Of a conifer's boughs the higher one stays in front; two pixels of dead wood that touched stay joined.
function windBend(s,f,out){const w=s.w,h=s.h,N=w*h,px=s.px,mv=s.mv,B=WIND2_DATA.bend[f],dead=s.dead,DX=new Int8Array(27),DY=new Int8Array(27),RK=new Uint8Array(27);
  for(let c=0;c<27;c++){const q=c?c-1:2,v=q%5-2;DX[c]=B[Math.min(4,q/5|0)];DY[c]=v<0?-B[-v]:B[v];RK[c]=dead?10-Math.abs(DX[c])-Math.abs(DY[c]):1+Math.abs(DX[c])*2+Math.abs(DY[c])}
  const best=new Uint8Array(N),mvd=[],J=[1,w,w+1,w-1];
  for(let i=0;i<N;i++){const c=px[i];if(!c)continue;const m=mv[i],x=DX[m],y=DY[m],j=i+x+y*w,n=RK[m];if(n>best[j]){best[j]=n;out[j]=c}
    if(!dead){if(x||y)mvd.push(i,m);continue}
    for(let k=0;k<4;k++){const q=i+J[k];if(q>=N||!px[q]||mv[q]===m)continue;const M=mv[q],ex=(k===3?-1:k===1?0:1)+DX[M]-x,ey=(k?1:0)+DY[M]-y,L=Math.max(Math.abs(ex),Math.abs(ey));if(L>3)continue;
      for(let t=1;t<L;t++){const z=j+Math.trunc(ex*t/L+(ex>0?0.5:-0.5))+Math.trunc(ey*t/L+(ey>0?0.5:-0.5))*w;if(!best[z]){best[z]=1;out[z]=c}}}}
  for(let q=0;q<mvd.length;q+=2){const i=mvd[q],x=DX[mvd[q+1]],y=DY[mvd[q+1]];if(out[i])continue;let ok=true; // left behind: sky at the edge, a darker needle inside
    for(let k=1;ok&&k<=Math.abs(x);k++)ok=!!px[i-(x>0?k:-k)];for(let k=1;ok&&k<=Math.abs(y);k++)ok=!!px[i-(y>0?k:-k)*w];if(ok)out[i]=px[i]>=97&&px[i]<=103?Math.max(97,px[i]-1):px[i]}}
function windPic(e,f,sg){const P=e.bush||e.tree,k=f*sg;if(!P.sway){P.sway={};windS.pics.push(P)}if(P.sway[k])return P.sway[k];
  windS.built++;const s=windSrc(e),w=s.w,h=s.h,N=w*h,px=s.px,mv=s.mv,out=s.t2?new Uint8Array(N):new Uint32Array(N),best=new Uint8Array(N).fill(9),mvd=[],pale=s.t2&&/^(oak|birch|poplar)/.test(s.t2);
  if(s.bend)windBend(s,f,out);else for(let i=0;i<N;i++){const c=px[i];if(!c)continue;let j=i,n=0;if(mv[i]){const o=windOff(mv[i],f,sg);if(o){n=Math.abs(o);j=mv[i]>16?i+o*w:i+o;mvd.push(i,mv[i]>16?Math.sign(o)*w:Math.sign(o),n)}}
    if(n<best[j]){best[j]=n;out[j]=pale&&n>1&&c>98&&c<103?c+1:c}} // pale: bent right over, a leafy clump shows its lighter side
  // where two clumps meet, the one that moved least is in front
  for(let q=0;q<mvd.length;q+=3){const i=mvd[q],d=mvd[q+1],n=mvd[q+2];if(out[i]||!px[i-d]||n>1&&!px[i-2*d]||n>2&&!px[i-3*d])continue; // left behind: sky at the edge, a darker leaf inside
    const c=px[i];out[i]=s.t2?(c>=97&&c<=103?Math.max(97,c-1):c):((c&0xff000000)|((c&0xfefefe)>>>1)+((c&0xfcfcfc)>>>2))>>>0}
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d'),im=g.createImageData(w,h),d=new Uint32Array(im.data.buffer);
  if(s.t2){ // the edge is worked out again round the new shape, in the leaf's or the bark's own dark (as treeLinePic does)
    if(!s.pal){const T2=TREES2.pal[s.t2],hx=t=>{const n=parseInt(t.slice(1),16);return(255<<24|(n&255)<<16|(n&65280)|n>>16)>>>0};s.pal=new Uint32Array(256);
      for(const c in T2)s.pal[c.charCodeAt(0)]=hx('abcdefg'.indexOf(c)>=0?shiftCol(T2[c],SHADE[s.shade]):T2[c]);
      const p2=c=>shiftCol(T2[c],SHADE[s.shade]);s.leaf=TREELINE?hx(mixHex(p2('b'),p2('c'),0.5)):s.pal[111];s.bark=TREELINE?s.pal[105]:s.pal[111];s.pal[1]=s.bark;s.pal[2]=s.leaf}
    const isL=c=>c>=97&&c<=103;for(let y=0;y<h-3;y++)for(let x=0;x<w;x++){const i=y*w+x,c=out[i];if(c||s.dead){d[i]=c?s.pal[c]:0;continue}
      if(!(x&&out[i-1]||x<w-1&&out[i+1]||y&&out[i-w]||y<h-1&&out[i+w]))continue;let L=0,K=0;
      for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const X=x+a,Y=y+b;if(X<0||Y<0||X>=w||Y>=h)continue;const q=out[Y*w+X];if(q)isL(q)?L++:q>=112||q>=104&&q<=108?K++:0}d[i]=K>L?s.bark:s.leaf}}
  else d.set(out);
  g.putImageData(im,0,0);cv._half=false;return P.sway[k]=Object.assign({},e.tree,{c:cv,rest:e.wact||{base:e.tree,sx:e.sx,sy:e.sy,w:e.w,h:e.h}})}
function windMake(e,f,sg){const a=e.wact,o=e.tree;if(a)e.tree=a.base;const p=windPic(e,f,sg);e.tree=o;return p}
// Give a tree or bush another picture. The still world is one cached picture (drawStills, js/render.js), so only this one's box in
// it is painted again, with whatever stands in the same box, in order: no tree ever has to leave the cache.
function windSet(a,f){if(a.f===f)return true;const e=a.e;
  if(f){if(windS.budget<=0&&!(a.P.sway&&a.P.sway[f*a.sg]))return false; // only a few new pictures a frame
    const b0=windS.built,p=windMake(e,f,a.sg);windS.budget-=windS.built-b0;e.tree=p;e.px=a.px-WP;e.py=a.py-WP;e.b=a.bb;if(e.prop){e.sx=e.sy=0;e.w=a.w+2*WP;e.h=a.h+2*WP}}
  else windRest(a);
  a.f=f;windPatch(a);return true}
function windRest(a){const e=a.e;e.tree=a.base;e.px=a.px;e.py=a.py;e.b=a.b;if(e.prop){e.sx=a.sx;e.sy=a.sy;e.w=a.w;e.h=a.h}}
function windPatch(a){const A=windS.A;if(!STILL_CACHE||SC.A!==A||a.e.scG!==SC.gen)return;
  const x0=Math.max(SC.x0,a.px-WP),y0=Math.max(SC.y0,a.py-WP),x1=Math.min(SC.x0+SC.w,a.px+a.w+WP),y1=Math.min(SC.y0+SC.h,a.py+a.h+WP);if(x1<=x0||y1<=y0)return;
  if(!a.nb||a.nbT!==A.tg){a.nb=[];a.nbT=A.tg;const st=++windS.scan;for(let cy=Math.floor(y0/TG);cy<=Math.floor(y1/TG);cy++)for(let cx=Math.floor(x0/TG);cx<=Math.floor(x1/TG);cx++)
      for(const t of A.tg.get(cx*65536+cy)||[])if(t.wsc!==st){t.wsc=st;if(t.b[0]-2*WP<a.px+a.w&&t.b[2]+2*WP>a.px&&t.b[1]-2*WP<a.py+a.h&&t.b[3]+2*WP>a.py)a.nb.push(t)}a.nb.sort((p,q)=>p.y-q.y||p.ti-q.ti)}
  sg.setTransform(1,0,0,1,-SC.x0,-SC.y0);sg.globalAlpha=1;sg.globalCompositeOperation='source-over';sg.imageSmoothingEnabled=false;sg.clearRect(x0,y0,x1-x0,y1-y0);
  for(const t of a.nb){if(t.scG!==SC.gen)continue;const w=t.prop?t.w:t.tree.c.width,h=t.prop?t.h:t.tree.c.height,X=Math.max(x0,t.px),Y=Math.max(y0,t.py),U=Math.min(x1,t.px+w),V=Math.min(y1,t.py+h);
    if(U>X&&V>Y)sg.drawImage(t.tree.c,(t.prop?t.sx:0)+X-t.px,(t.prop?t.sy:0)+Y-t.py,U-X,V-Y,X,Y,U-X,V-Y)}}
function windGo(e,seq,at,step,sg){let a=e.wact;if(a&&a.e!==e)a=null;
  if(!a){a={e:e,P:e.bush||e.tree,base:e.tree,px:e.px,py:e.py,b:e.b,f:0,w:e.prop?e.w:e.tree.c.width,h:e.prop?e.h:e.tree.c.height,sx:e.sx,sy:e.sy,bb:[e.b[0]-WP,e.b[1]-WP,e.b[2]+WP,e.b[3]+WP]};windS.act.push(a);e.wact=a}
  a.seq=seq;a.i=0;a.at=at;a.step=step;a.sg=sg||1;return a}

/* ---- leaves ---- */
function windLeaf(o){if(windS.lv.length>=48)return;const L=WIND_LEAF[o.set];windS.lv.push(Object.assign({t:0,vx:0,vy:0,vz:0,z:0,col:L[Math.floor(Math.random()*L.length)],ph:Math.random()*6,fr:Math.random()*6,a:0,rest:0},o))}
const windWet=(A,x,y)=>{const tx=Math.floor(x/T),ty=Math.floor(y/T);return tx<0||ty<0||tx>=A.w||ty>=A.h||!!A.slow[ty*A.w+tx]};
const windHid=(A,p)=>{for(const t of windS.view)if(t.y>p.y&&p.x>t.b[0]&&p.x<t.b[2]&&p.y-p.z>t.b[1]&&p.y-p.z<t.b[3])return true;return false};
const windDead=e=>/^dead/.test(e.tree.t2||'')||!!(e.bush&&e.bush.dead);
function windCrown(e,n,set){for(let i=0;i<n;i++){const w=e.b[2]-e.b[0],h=e.b[3]-e.b[1],y=e.y+wRnd(3,14);windLeaf({x:e.b[0]+w*wRnd(0.45,0.9),y:y,z:y-(e.b[1]+h*wRnd(0.15,0.5)),set:set,air:1,a:1})}}
function windLeaves(A,dt){const S=windS;for(let i=S.lv.length;i--;){const p=S.lv[i],I=windAt(p.x,p.y);p.t+=dt;
    if(p.air){ // off a crown or a bush: carried on the gust, rocking down
      p.vx+=((I*62+7)-p.vx)*Math.min(1,dt*2.2);p.x+=(p.vx+Math.sin(p.t*3.1+p.ph)*9)*dt;p.z+=(-(15-I*9)+Math.cos(p.t*6.2+p.ph)*7)*dt;p.fr+=dt*(3+I*7);
      if(p.z<9&&p.hid===undefined)p.hid=windHid(A,p)||windWet(A,p.x,p.y);
      if(p.hid)p.a-=dt*2.5;if(p.z<=0){p.z=0;p.air=0;p.vx*=0.4}}
    else{ // on the ground: hops and tumbles while the gust is over it, then lies still and fades
      if(!p.rest)p.a=Math.min(1,p.a+dt*4);
      if(I>0.3&&p.z<=0&&p.t>0.2){p.vz=wRnd(11,24)*(0.5+I*0.5);p.rest=0}p.vz-=75*dt;p.z=Math.min(5,Math.max(0,p.z+p.vz*dt));
      p.vx+=(I*78-p.vx)*Math.min(1,dt*(p.z>0?3:7));p.x+=p.vx*dt;p.y+=p.vx*0.12*Math.sin(p.t*2+p.ph)*dt;if(p.z>0)p.fr+=dt*11;
      if(p.z<=0&&p.vx<4){p.vx=0;p.rest+=dt;if(p.rest>1.6||windWet(A,p.x,p.y))p.a-=dt*0.9}}
    if(p.a<=0&&p.t>0.3||p.x>camX+VW+30)S.lv.splice(i,1)}}
function windLeafDraw(hi){for(const p of windS.lv){if((p.z>6)!==hi)continue;const F=WIND_TUMBLE[Math.floor(p.fr)%6],x=Math.round(p.x),y=Math.round(p.y-p.z);lx.globalAlpha=Math.max(0,Math.min(1,p.a));
    if(!hi&&p.z>1){lx.globalAlpha*=0.3;lx.fillStyle='#000';lx.fillRect(x,Math.round(p.y)+1,2,1);lx.globalAlpha=Math.max(0,Math.min(1,p.a))}
    for(let j=0;j<F.length;j++)for(let i=0;i<F[j].length;i++){const c=F[j][i];if(c!=='.'){lx.fillStyle=p.col[c==='a'?0:1];lx.fillRect(x+i,y+j,1,1)}}}lx.globalAlpha=1}

/* ---- grass: the tufts, reeds and ferns painted in the ground, written down while it was painted (windTuft in js/area.js) ---- */
// Each kind as little rects from the foot (x, y): [dx, dy, w, h, colour]. A leaning one covers the painted one with a bit of the same
// ground from next door, then draws the bent blades: whatever stands higher bends further.
const WIND_TUFT={};
{const g=(D,h)=>[[0,-1,1,2+h,D?'#3a3727':'#33402c'],[1,0,1,2,D?'#34311f':'#2c3a27'],[-1,0,1,2,D?'#34311f':'#2c3a27'],[0,-1-h,1,1,D?'#4c4632':'#46583a']];
 for(const D of[0,1])for(const h of[0,1])WIND_TUFT['g'+D+h]=g(D,h);
 WIND_TUFT.r0=[[0,-2,1,3,'#4d6640'],[0,-2,1,1,'#6f8a5a']];WIND_TUFT.r1=[[0,-2,1,3,'#5e5638'],[0,-2,1,1,'#8a7d52']];WIND_TUFT.r2=WIND_TUFT.r1.concat([[0,-4,1,2,'#3b2a1e']]);
 WIND_TUFT.f=[[0,0,1,4,'#2a3f24'],[-2,1,2,1,'#3d5a32'],[1,1,2,1,'#3d5a32'],[-1,2,1,1,'#3d5a32'],[1,2,1,1,'#3d5a32'],[0,-1,1,1,'#56704a']];
 WIND_TUFT.m=[[0,0,1,3,'#33402c'],[1,1,1,2,'#2c3a27'],[-1,1,1,2,'#2c3a27']]}
const WT_OFF=[[-6,0],[6,0],[0,-6],[0,6],[-5,-5],[5,5]];
function windTuft(A,k,x,y,same){let m=0;WT_OFF.forEach(([a,b],i)=>{if(same(x+a-2,y+b-3)&&same(x+a+2,y+b-3)&&same(x+a-2,y+b+2)&&same(x+a+2,y+b+2))m|=1<<i});if(m)(A.windT=A.windT||[]).push([x,y,k,m])}
const windTP={};
function windTuftPic(k,l){const q=k+l;if(windTP[q])return windTP[q];const R=WIND_TUFT[k],c=document.createElement('canvas');c.width=9;c.height=9;const g=c.getContext('2d');let foot=0,top=0;
  R.forEach(r=>{foot=Math.max(foot,r[1]+r[3]-1);top=Math.min(top,r[1])});
  R.forEach(r=>{g.fillStyle=r[4];for(let j=0;j<r[3];j++){const up=foot-(r[1]+j);g.fillRect(4+r[0]+Math.min(l,Math.round(up*l/(foot-top)*1.1)),4+r[1]+j,r[2],1)}});return windTP[q]={c:c,top:top,h:foot-top}}
function windGrass(A){const S=windS,g=S.g;if(!A.windT||!g)return;
  if(!S.tg){S.tg=new Map();const put=new Set(A.windT.map(t=>(t[0]>>2)+','+(t[1]>>2)));for(const t of A.windT){ // pick each one's patch of clean ground once
      t[4]=WT_OFF.find(([a,b],i)=>t[3]>>i&1&&![-3,0,3].some(d=>[-2,1].some(e=>put.has((t[0]+a+d>>2)+','+(t[1]+b+e>>2)))))||null;if(!t[4])continue;
      const k=(t[0]>>6)*4096+(t[1]>>6);let c=S.tg.get(k);if(!c)S.tg.set(k,c=[]);c.push(t)}}
  let n=0;const x=g.x0+WIND_V*(time-g.t0),a=Math.max(camX,x-1.5*WIND_V-20),b=Math.min(camX+VW,x+20);
  for(let cx=Math.floor(a)>>6;cx<=Math.floor(b)>>6;cx++)for(let cy=Math.floor(camY)>>6;cy<=Math.floor(camY+VH)>>6;cy++)for(const t of S.tg.get(cx*4096+cy)||[]){
    const u=(time-windArr(g,t[0],t[1]))/0.13;if(u<0||u>=10||n>=90)continue;const l=(g.k<0.7?[1,1,0,1,1,0,1,0,0,0]:[1,2,2,1,2,2,1,1,0,1])[Math.floor(u)];if(!l)continue;n++;
    const P=windTuftPic(t[2],l),o=t[4];lx.drawImage(A.world,t[0]+o[0]-2,t[1]+o[1]+P.top,5,P.h,t[0]-2,t[1]+P.top,5,P.h);lx.drawImage(P.c,t[0]-4,t[1]-4)}
  S.nGrass=n}

/* ---- brushing past a bush ---- */
const windWas=new WeakMap();
function windBrush(A){const S=windS;if(!S.bush){S.bush=new Map();for(const e of A.trees)if(e.bush||e.tree.shrub){const h=e.b[3]-e.b[1];e.wbx=[e.b[0]-3,e.b[1]+h*0.4,e.b[2]+3,e.b[3]+4];
      for(let cx=Math.floor(e.wbx[0]/48);cx<=Math.floor(e.wbx[2]/48);cx++)for(let cy=Math.floor(e.wbx[1]/48);cy<=Math.floor(e.wbx[3]/48);cy++){const k=cx*4096+cy;let c=S.bush.get(k);if(!c)S.bush.set(k,c=[]);c.push(e)}}}
  const one=m=>{if(!m||m.dead===true||m.dead>0||m.x<camX-20||m.x>camX+VW+20||m.y<camY-20||m.y>camY+VH+30)return;const c=S.bush.get(Math.floor(m.x/48)*4096+Math.floor(m.y/48));
    let w=windWas.get(m);if(!w)windWas.set(m,w=[m.x,m.y]);const dx=m.x-w[0],go=Math.abs(dx)+Math.abs(m.y-w[1])>0.15;w[0]=m.x;w[1]=m.y;if(!c)return;
    for(const e of c){const b=e.wbx;if(m.x<b[0]||m.x>b[2]||m.y<b[1]||m.y>b[3])continue;const fresh=!(time-e.wbr<0.6);if(!go&&fresh)continue;e.wbr=time;if(!fresh)continue; // once a brush: not again until it's been left alone a moment
      windGo(e,WIND_SEQ.brush,time,0.075,(dx||b[0]+b[2]-2*m.x)<0?-1:1);const n=2+(Math.random()<0.4?1:0);
      for(let i=0;i<n;i++)windLeaf({x:Math.max(e.b[0]+2,Math.min(e.b[2]-2,m.x+wRnd(-4,4))),y:e.b[3]+wRnd(1,4),z:wRnd(9,14),vx:wRnd(-10,10)+Math.sign(dx)*12,set:windDead(e)?'dead':'green',air:1,a:1})}};
  one(player);one(pet);one(pet2);for(let i=0;i<mobs.length;i++)one(mobs[i]);if(net.state==='on')peersHere().forEach(one)}

/* ---- who answers a gust, and their pictures made ahead of it ---- */
// 0 nothing to bend (walls, posts, a sawn stump), 1 a tree, 2 a bush
const windHow=e=>{const t=e.wact?e.wact.base:e.tree;return t.t2?(WIND2_DATA.maps[t.t2]?1:0):e.bush||t.shrub?2:0};
// From 8 seconds before a gust and while it crosses: a picture or two a frame, the west side first, so nothing waits when the front gets there.
function windPrep(ms){const S=windS;if(S.prV!==S.view){S.prV=S.view;S.prL=S.view.filter(windHow).sort((a,b)=>a.b[0]-b.b[0]);S.prI=0}
  for(let n=0;S.prI<S.prL.length&&n<40;n++){const e=S.prL[S.prI],P=e.bush||(e.wact?e.wact.base:e.tree),f=[1,2,3,4,5,6].find(f=>!(P.sway&&P.sway[f]));if(!f){S.prI++;continue}
    windMake(e,f,1);S.budget--;if(performance.now()-ms>0.8)break}}

/* ---- dead bushes: painted flat in the ground (you walk over them), so like the grass a bent one is laid over the painted one ---- */
function windFlats(A){const L=[],add=(B,dx,dy,ok)=>B.rows.forEach((r,ty)=>{for(let tx=0;tx<r.length;tx++)if(AREA_TILES[r[tx]]&&AREA_TILES[r[tx]].name==='dead_bush'&&ok(tx*T+8-dx,ty*T+13-dy))L.push({B:B,bx:tx*T,by:ty*T,x:tx*T-dx,y:ty*T-dy,s:Math.random()*0.15,pic:{}})});
  add(A,0,0,(x,y)=>!(A.joins||[]).some(j=>j.on&&joinTheirs(j,x,y)));(A.joins||[]).forEach(j=>{if(j.on&&AREAS[j.to].world)add(AREAS[j.to],j.dx*T,j.dy*T,(x,y)=>joinTheirs(j,x,y))});
  const has=new Set(A.trees.filter(e=>e.bush&&e.bush.dead).map(e=>Math.round((e.b[0]+e.b[2])/32)+','+Math.round(e.b[3]/16)));return has.size?L.filter(q=>!has.has(Math.round((q.x+8)/16)+','+Math.round((q.y+13)/16))):L}
function windFlatPic(q,f){if(q.pic[f])return q.pic[f];const W=40,H=36,ox=12,oy=12,A=q.B; // 40x36 round the tile
  if(!q.src){const px=new Uint32Array(W*H),mv=new Uint8Array(W*H);let y0=H,y1=0;
    drawBush((x,y,w,h,col)=>{const n=parseInt(col.slice(1),16),v=(255<<24|(n&255)<<16|(n&65280)|n>>16)>>>0;for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){const X=i-q.bx+ox,Y=j-q.by+oy;if(X<WP||Y<WP||X>=W-WP||Y>=H-WP)continue;px[Y*W+X]=v;y0=Math.min(y0,Y);y1=Math.max(y1,Y)}},q.bx,q.by,true,ah(q.bx/T,q.by/T,5),A.id);
    for(let i=0;i<W*H;i++)if(px[i]){const u=(y1-(i/W|0))/Math.max(1,y1-y0);mv[i]=Math.round(3*Math.pow(u,1.2))*5+3} // bends from the foot like the dead trees
    // the ground under it: each of its pixels takes the nearest bare one beside it
    const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
    for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(px[y*W+x])for(let d=1;d<W;d++){const X=x+d<W&&!px[y*W+x+d]?x+d:x-d>=0&&!px[y*W+x-d]?x-d:-1;if(X<0)continue;g.drawImage(A.world,q.bx-ox+X,q.by-oy+y,1,1,x,y,1,1);break}
    q.src={w:W,h:H,px:px,mv:mv,dead:true,g:c}}
  const out=new Uint32Array(W*H);windBend(q.src,f,out);const c=document.createElement('canvas'),b=document.createElement('canvas');c.width=b.width=W;c.height=b.height=H;
  const g=c.getContext('2d'),im=g.createImageData(W,H);new Uint32Array(im.data.buffer).set(out);b.getContext('2d').putImageData(im,0,0);g.drawImage(q.src.g,0,0);g.drawImage(b,0,0);windS.built++;return q.pic[f]=c}
function windFlat(A){const S=windS,g=S.g;S.nFlat=0;if(!g&&S.next-time>3){return}
  if(S.flT!==A.trees){S.flT=A.trees;S.fl=windFlats(A)}
  for(const q of S.fl){if(q.x<camX-24||q.x>camX+VW+12||q.y<camY-24||q.y>camY+VH+12)continue;
    if(S.budget>0){const f=[1,2,3,4,5,6].find(f=>!q.pic[f]);if(f){windFlatPic(q,f);S.budget--}}
    if(!g)continue;const u=Math.floor((time-windArr(g,q.x+8,q.y+13)-q.s)/0.1),f=u<0?0:WIND_SEQ.full[u];if(!f||!q.pic[f])continue;
    S.nFlat++;q.wg=g.id;lx.drawImage(q.pic[f],q.x-12,q.y-12)}}

/* ---- once a frame, from renderFrame (js/render.js): layer 0 with the ground, layer 1 over everyone ---- */
function windDraw(A,layer){const S=windS;if(layer){if(S.A===A)windLeafDraw(true);return}
  const C=WIND_AREA[A.id];if(S.A!==A)windReset(A);if(!C)return;
  const dt=Math.max(0,Math.min(0.1,time-S.last));S.last=time;S.budget=3;S.frame=(S.frame||0)+1;const ms=performance.now();
  if(S.view===undefined||S.L!==A.trees||S.frame%8===0||S.vx!==Math.floor(camX/16)){S.view=treesInView(A).slice();S.L=A.trees;S.vx=Math.floor(camX/16);
    for(const e of S.view)if(e.tree.rest&&!(e.wact&&e.wact.e===e)){const r=e.tree.rest;e.tree=r.base;e.px+=WP;e.py+=WP;e.b=[e.b[0]+WP,e.b[1]+WP,e.b[2]-WP,e.b[3]-WP];e.wact=null;if(e.prop){e.sx=r.sx;e.sy=r.sy;e.w=r.w;e.h=r.h}SC.L=null}} // copied over a border (js/join.js) in the middle of a sway
  if(!S.g&&time>=S.next)windStart();
  if(dt>0&&(S.g||S.next-time<8))windPrep(ms);
  const g=S.g;if(g){const x=g.x0+WIND_V*(time-g.t0);
    for(const e of S.view){if(e.wg===g.id||(e.b[0]>x+30))continue;e.wg=g.id;const how=windHow(e);if(!how)continue;
      let at=windArr(g,(e.b[0]+e.b[2])/2,e.y)+wRnd(-0.05,0.1);if(at<time-1.2)continue;at=Math.max(at,time-0.05); // walked into view well behind the front: it's over there
      if(how===2)windGo(e,WIND_SEQ.bush,at,0.1,1);
      else{const k=e.tree.t2.split('|'),big=e.tree.t2.indexOf('deadoakbig')<0&&e.tree.t2.indexOf('deadgiant')<0?+k[1]:3;windGo(e,WIND_SEQ.full,at,0.11+big*(WIND_BENT.has(e.tree.t2)?0.025:0.015),1); // big trees swing slower
        if(!/^(dead|fir|spruce)/.test(k[0])&&Math.random()<0.4)S.lvQ=(S.lvQ||[]).concat([[at+0.3,e]])}}
    (S.lvQ||[]).forEach(q=>{if(time>=q[0]){windCrown(q[1],1+(Math.random()<0.3?1:0),C.leaf);q[1]=null}});S.lvQ=(S.lvQ||[]).filter(q=>q[1]);
    // leaves lying about, picked up as the front reaches them, spread along its way
    while(g.left>0&&x>g.fx){g.fx+=(VW+30)/C.n*wRnd(0.6,1.4);g.left--;const X=x+wRnd(0,16),Y=camY+wRnd(0.1,0.95)*VH;if(!windWet(A,X,Y)&&!blocked(X,Y))windLeaf({x:X,y:Y,set:C.leaf})}
    if(x>camX+VW+210){S.g=null;S.next=time+wRnd(C.every[0],C.every[1])}}
  else if(time>S.loose){S.loose=time+wRnd(6,13);const L=S.view.filter(e=>/^(oak|birch|poplar)/.test(e.tree.t2||'')&&e.b[0]>camX&&e.b[1]>camY-20);if(L.length)windCrown(L[Math.floor(Math.random()*L.length)],1,C.leaf)} // between gusts: one loose leaf
  windBrush(A);
  for(let i=S.act.length;i--;){const a=S.act[i];if(time<a.at)continue;const f=a.seq[a.i];if(f===undefined||!windSet(a,f)){if(f===undefined){S.act.splice(i,1);a.e.wact=null}continue}
    a.i++;a.at=Math.max(a.at+a.step*(a.i>a.seq.length-3?1.5:1),time-0.05)}
  windLeaves(A,dt);windGrass(A);windFlat(A);windLeafDraw(false);S.ms=performance.now()-ms}
