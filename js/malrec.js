// Brother Malrec's body (Art 2, Dec 16): a tall hollow robe with one eye, great empty sleeves (a second pair below half health), built pixel by pixel from the approved draft; his death.
'use strict';
/* Owner, Dec 16: "we just gave Malrec a stick": the staff and lantern are gone, he is bigger, his sleeves lift and fires spin
   round him; at half health "it breaks into 4" arms. The look is tools/malrec_looks.py (same rows, same colours), built here
   instead of stored, because his sleeves move freely: every pose is the one body plus sleeves put where they need to be.
   Pictures are made the first time a pose is needed and kept (malPic). Looks only: the fight itself is js/malrec_fight.js. */
const MAL_PAL={k:'#0b0a0f',h:'#0e0a0c',B:'#2a1d22',b:'#160e12',C:'#43303a',R:'#8a1e24',r:'#5a1418',Y:'#f0d070',y:'#c9a227',o:'#7a5a1a',X:'#ff5a2a',
  f:'#ff8a3c',F:'#ffd070',W:'#fff6d8',x:'#8a2414',w:'#cfc0b0',v:'#8a7a70',P:'#fff6e4',G:'#e8e0cc',V:'#b02a28',I:'#8a1e24'};
const MAL_HOOD=['..................k','.................kYk','................kyYyk','...............kyBBByk','..............kyCBBBByk','.............kyCBBBBBByk','.............kyCrrrrrByk',
  '............kyCrGPPPGrByk','............kyBVPPIPPVByk','............kyrGPIPIPGryk','............kyrGPIPIPGryk','............kyBVPPIPPVByk','............kyBrGPPPGrByk','.............kyyrrrrryyk'];
const MAL_H=38,malK=(x,y)=>x*1000+y,malEase=u=>u<0?0:u>1?1:u*u*(3-2*u);
function malRim(px){const o=new Map(px);px.forEach((c,k)=>[1000,-1000,1,-1].forEach(d=>{if(!o.has(k+d))o.set(k+d,'k')}));return o}
// A filled shape from its corners (the sleeves).
function malPoly(P,c){const o=new Map(),xs=P.map(p=>p[0]),ys=P.map(p=>p[1]);
  for(let y=Math.floor(Math.min(...ys));y<=Math.max(...ys);y++)for(let x=Math.floor(Math.min(...xs));x<=Math.max(...xs);x++){let i=false;
    P.forEach(([x1,y1],j)=>{const [x2,y2]=P[(j+1)%P.length];if((y1>y)!==(y2>y)&&x<(x2-x1)*(y-y1)/(y2-y1)+x1)i=!i});if(i)o.set(malK(x,y),c)}
  return o}
// One great empty sleeve, shoulder to cuff: soot outside, the cuff's mouth black with a red lining and a gold edge.
function malSleeve(s,wx,wy,drop,sx,sy){const m=P=>P.map(([a,b])=>[s*a,b]),
    cl=malPoly(m([[sx-3,sy-2],[wx-1,wy-3],[wx+3,wy],[wx+1,wy+drop],[wx-3,wy+drop+1],[sx,sy+7]]),'B');
  [...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));
  const mo=malPoly(m([[wx-1,wy-2],[wx+3,wy],[wx+1,wy+drop],[wx-2,wy+drop]]),'h'),ed=[...mo.keys()].filter(k=>[1000,-1000,1,-1].some(d=>!mo.has(k+d)));
  mo.forEach((c,k)=>cl.set(k,c));ed.forEach(k=>cl.set(k,'R'));ed.forEach(k=>{if(!cl.has(k+s*1000))cl.set(k,'y')});return malRim(cl)}
// The robe, shoulders and hood. look: how far the pupil is off centre; eye: 1 open, 0.5 half shut, 0 shut, -1 gone (an empty hood).
function malBody(look,eye){let px=new Map();const top=1-MAL_H;
  for(let y=13;y<MAL_H;y++){const t=y-18,w=y<18?[6,9,11,12,13][y-13]:t===0?13:Math.round(10+t*0.42),fold=Math.round(2+Math.max(0,t)*0.5);
    for(let x=-w;x<=w;x++){const a=Math.abs(x),e=w-a;let c;
      if(y<18){c=x<-w+4&&e>0?'C':x>w-3?'b':'B';if(y>14)c=a===y-12?'y':a<y-12?'R':c}
      else if(t===0||y===MAL_H-4)c='y';else if(y>MAL_H-4)c=y===MAL_H-3&&e>0?'R':'b';
      else if(a>fold+1)c=x<0&&e<3?'C':e<2||(a===fold+3&&t>4)?'b':'B';else if(a===fold+1)c='y';else c=(a===3||a===6)&&t>3?'r':'R';
      if(x===0&&y>14&&y<MAL_H-3)c=y%6===3?'X':'Y';px.set(malK(x,top+y),c)}}
  px=malRim(px);
  MAL_HOOD.forEach((r,y)=>[...r].forEach((c,i)=>{if(c!=='.')px.set(malK(i-18,top+y),c)}));
  const put=(x,y,c)=>px.set(malK(x,top+y),c);
  for(let y=8;y<12;y++)for(let x=-4;x<5;x++)if(px.get(malK(x,top+y))==='I')put(x,y,'P');
  [[0,8],[0,11],[-1,9],[1,9],[-1,10],[1,10]].forEach(([x,y])=>put(x+look,y,'I'));put(look,9,'k');put(look,10,'k');
  if(eye<1)for(let y=7;y<13;y++)for(let x=-4;x<5;x++){const c=px.get(malK(x,top+y));if('GPIVk'.indexOf(c)<0||Math.abs(x)>3&&c==='k')continue;
    if(eye<0)put(x,y,'h');else if(eye===0)put(x,y,y===10&&Math.abs(x)<4?'x':'r');else if(y<9||y>11)put(x,y,'r')}
  return px}
/* One pose as a picture, kept once made. o: look, eye, br (1: breathing in), step (0, 1, 2: a lifted side of the hem as he
   glides), cr (rows he has sunk: kneeling, dying), up [x, y, cuff length] the upper wrists, low the same for the second pair
   (or null), fold (sleeves folded in front, praying), one (only this side's sleeve bends to up2: the cast-out arm). */
const MAL_PICS=new Map();
function malPic(o){const key=[o.look|0,o.eye==null?1:o.eye,o.br|0,o.step|0,o.cr|0,o.up||0,o.low||0,o.fold|0,o.one|0,o.up2||0].join('|');let p=MAL_PICS.get(key);if(p)return p;
  const c=o.cr|0,br=o.br|0,dn=c-br;let body=malBody(o.look|0,o.eye==null?1:o.eye);
  {const b=new Map();body.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y>=-5)b.set(k,ch)}); // the hem stays on the floor; sinking eats the rows above it
    body.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y<-5&&y+dn<-5+(br&&!c?1:0))b.set(malK(x,y+dn),ch)});
    if(br>c)for(let x=-20;x<21;x++){const ch=body.get(malK(x,-6));if(ch)b.set(malK(x,-6),ch)} // breathing in: one more row
    if(o.step){const s=o.step===1?-1:1,L=[];b.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y>=-2&&x*s>5)L.push([k,x,y,ch])});L.forEach(q=>b.delete(q[0]));L.forEach(q=>{if(q[2]>-2)b.set(malK(q[1],q[2]-1),q[3])})}
    body=b}
  const px=new Map(),over=[];body.forEach((ch,k)=>px.set(k,ch));
  // A sleeve goes behind his middle and over the outside of his robe, so the gold front always shows.
  const add=(S,keep)=>S.forEach((ch,k)=>{const x=Math.round(k/1000);if(Math.abs(x)>keep||!px.has(k))over.push([k,ch])});
  const flush=()=>{over.forEach(q=>px.set(q[0],q[1]));over.length=0};
  if(o.up&&!o.fold)[-1,1].forEach(s=>{const u=o.one===s&&o.up2||o.up;add(malSleeve(s,u[0],u[1]+c,u[2],10,-22+dn),u[1]>-30&&u[0]<17?-1:9)});flush();
  if(o.low)[-1,1].forEach(s=>add(malSleeve(s,o.low[0],o.low[1]+c,o.low[2],9,-20+dn),10));flush();
  if(o.fold){[-1,1].forEach(s=>{const cl=malPoly([[s*13,-21+dn],[s*14,-14+dn],[s*6,-9+dn],[0,-9+dn],[0,-16+dn],[s*7,-17+dn]],'B');[...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));malRim(cl).forEach((ch,k)=>px.set(k,ch))});
    for(let y=-16+dn;y<-8+dn;y++){px.set(malK(0,y),'y');px.set(malK(-1,y),'R');px.set(malK(1,y),'R')}}
  p=malMk(px);if(MAL_PICS.size>400)MAL_PICS.clear();MAL_PICS.set(key,p);return p}
// Pixels to a picture: ax = his middle column, by = rows below the floor line (none).
function malMk(px){let x1=0,y0=0;px.forEach((c,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y>0)return;x1=Math.max(x1,Math.abs(x));y0=Math.min(y0,y)});
  const rows=[];for(let y=y0;y<=0;y++){let r='';for(let x=-x1;x<=x1;x++)r+=px.get(malK(x,y))||'.';rows.push(r)}
  return{im:mk(rows,MAL_PAL),ax:x1,by:0}}
// Is this spot in the world covered by his body this frame? (Fires and candles passing behind him are hidden there.)
function malCovers(m,x,y){const p=m.malP;if(!p)return false;const im=p.im,d=m.dir<0?-1:1,i=p.ax+(Math.round(x)-Math.round(m.x))*d,j=Math.round(y)-(Math.round(m.y)+1-im.h);
  return i>=0&&j>=0&&i<im.w&&j<im.h&&im.px[(j*im.w+i)*4+3]>0}
/* ---------- wiring into the shared paths ---------- */
IMG.malrec=(()=>{const a=malPic({up:[20,-33,13]}),b=malPic({up:[20,-33,13],step:1});return Object.assign({},a.im,{steps:[b.im,b.im]})})(); // the DEV gallery, his portrait and his size
MOB_POSE_IMG.malrec={t:MOB_POSES.malrec.t};MOB_CAST_IMG.malrec={};['bolt','heal','wake','wakeheal','sweep','zap'].forEach(k=>MOB_CAST_IMG.malrec[k]={h:[],r:[],rt:[]}); // the names only (sounds and multiplayer tells): malrecFrame draws the poses
// His death: staggers as his sleeves fall, sinks to his knees, the eye bursts out of the hood (js/malrec_finale.js), the
// four-sleeved robe kneels empty while the souls tear out of it, then folds flat and lies there through the finale.
const MALREC_AT={eyeOut:[0,-15],eyeOutT:0.75};
MOB_DEATH_IMG.malrec=(()=>{const f=(cr,u,l,eye)=>malPic({cr:cr,eye:eye,up:u,low:l}),
  heap=malMk(malRim((()=>{const o=new Map(),R=['..........CBBBB.............................','.......CCBBBBBBB.....yy....................','.....CCBBhhhhhBBB..CCBByyy.................','....CBBhhhhhhhhBByCBBBBBBByyCC..............','..yyBBBhhhhhhhhBByRRRRBBBBBBBBCCC...........','.yRhhBBBhhhhhhBByRRrRRRyBBbBBBBBBCCCyyy.....','yRhhhBBBByyyyyyYXYYRRrRRRyBBBbBBBBBBBRRhhy..','yRhhhbBBBBBBbbyRRRRrRRRRRRyybbBBBBbbBRhhhRy.','.yyybbbbbbbbbyyyyyyyyyyyyyyyyyybbbbbbbyyyy..'];
    R.forEach((r,y)=>[...r].forEach((c,x)=>{if(c!=='.')o.set(malK(x-21,y-R.length),c)}));return o})()));
  return{t:[0.12,0.12,0.10,0.12,0.09,0.10,0.10,0.80,0.14,0.14,0.5],hold:1,fade:0,stay:1,f:[
    f(0,[22,-36,13],[24,-15,11],1),f(1,[22,-30,12],[23,-13,10],1),f(3,[20,-25,11],[20,-11,9],1),f(5,[18,-22,10],[17,-11,8],1),f(8,[16,-21,9],[15,-11,7],1),f(10,[15,-21,9],[14,-11,6],1),f(11,[15,-21,9],[14,-11,6],1),
    f(12,[15,-21,9],[14,-11,6],-1),f(17,[16,-19,7],null,-1),f(22,null,null,-1),heap]}})();
