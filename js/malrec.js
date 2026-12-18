// Brother Malrec's body (Art 2, Dec 16): a tall hollow robe with one eye, great empty sleeves (a second pair below half health), built pixel by pixel from the approved draft; his death.
'use strict';
/* Owner, Dec 16: "we just gave Malrec a stick": the staff and lantern are gone, he is bigger, his sleeves lift and fires spin
   round him; at half health "it breaks into 4" arms. The look is tools/malrec_looks.py (same rows, same colours), built here
   instead of stored, because his sleeves move freely: every pose is the one body plus sleeves put where they need to be.
   Pictures are made the first time a pose is needed and kept (malPic). Looks only: the fight itself is js/malrec_fight.js. */
const MAL_PAL={k:'#0b0a0f',h:'#0e0a0c',B:'#2a1d22',b:'#160e12',C:'#43303a',R:'#8a1e24',r:'#5a1418',Y:'#f0d070',y:'#c9a227',o:'#7a5a1a',X:'#ff5a2a',
  f:'#ff8a3c',F:'#ffd070',W:'#fff6d8',x:'#8a2414',w:'#cfc0b0',v:'#8a7a70',P:'#fff6e4',G:'#e8e0cc',V:'#b02a28',I:'#8a1e24'};
/* The hood (owner, Dec 17: "a big hood ... 1-for-1 almost the eye"): 25 wide, its opening just big enough for the eye. The eye
   in it is the very same one that comes out when he dies (MFIN_FX.eye: 13 x 11, veins and all), in lighter tones because he
   stands in the dark. Dec 17 evening: "the eye is too big, keep the size but make the hood cover it a little": the opening is
   now smaller than the eye and sits a little low, so the brim hides its top and the sides tuck under the cloth. Built here row by row: MAL_HW = half the hood's width at each row, the eye's middle on row MAL_EY. */
const MAL_HW=[0,1,2,4,5,7,8,9,10,11,11,12,12,12,12,12,12,11,11],MAL_EY=11,MAL_HUP=4, // MAL_HUP: rows the hood stands above where the old one began
  MAL_EKEY={w:'1',W:'2',s:'3',v:'4',f:'5',F:'6',a:'7',k:'5'},MAL_IKEY={o:'8',i:'9',y:'0',p:'k'},MAL_EYEC='0123456789';
Object.assign(MAL_PAL,{1:'#e6dcc0',2:'#fff6e0',3:'#b5a78e',4:'#b8483c',5:'#4a181c',6:'#74303a',7:'#5a1418',8:'#4a0a0c',9:'#f0481e',0:'#ffd080'});
// The eye's pixels round its middle: x -6..6, y -5..5. lx, ly: where it looks. lid: 1 open, 0.5 half, 0 shut.
function malEye(lx,ly,lid){const E=MFIN_FX.eye,B=E.ball,I=E.iris,o=new Map(),W=B[0].length,H=B.length;
  B.forEach((r,y)=>[...r].forEach((c,x)=>{if(c!=='.')o.set(malK(x-6,y-5),MAL_EKEY[c])}));
  I.forEach((r,y)=>[...r].forEach((c,x)=>{if(c==='.')return;const X=lx+x-2,Y=ly+y-3,k=malK(X,Y);if('1234'.indexOf(o.get(k)||'.')>=0)o.set(k,MAL_IKEY[c])}));
  if(lid<1){const n=lid>0?5:H-2;for(let y=1;y<=n;y++)for(let x=0;x<W;x++){const k=malK(x-6,y-5);if(o.has(k)&&B[y][x]!=='k')o.set(k,y===n?'b':y%4===2?'r':'5')}}
  return o}
const MAL_HOOD=MAL_HW.map((w,y)=>{let r='';for(let x=-18;x<=18;x++){const a=Math.abs(x),dy=y-MAL_EY,q=Math.hypot(a/6.7,(dy-0.7)/4.9);
  r+=a>w?'.':a===w||!y?'k':y<3||a===w-1?(y===1?'Y':'y'):q<0.93?'h':q<1.08?'r':x<-w+4?'C':x>w-4?'b':'B'}return r});
const MAL_H=38,malK=(x,y)=>x*1000+y,malEase=u=>u<0?0:u>1?1:u*u*(3-2*u);
function malRim(px){const o=new Map(px);px.forEach((c,k)=>[1000,-1000,1,-1].forEach(d=>{if(!o.has(k+d))o.set(k+d,'k')}));return o}
// A filled shape from its corners (the sleeves).
function malPoly(P,c){const o=new Map(),xs=P.map(p=>p[0]),ys=P.map(p=>p[1]);
  for(let y=Math.floor(Math.min(...ys));y<=Math.max(...ys);y++)for(let x=Math.floor(Math.min(...xs));x<=Math.max(...xs);x++){let i=false;
    P.forEach(([x1,y1],j)=>{const [x2,y2]=P[(j+1)%P.length];if((y1>y)!==(y2>y)&&x<(x2-x1)*(y-y1)/(y2-y1)+x1)i=!i});if(i)o.set(malK(x,y),c)}
  return o}
// One great empty sleeve, shoulder to cuff: soot outside, the cuff's mouth black with a red lining and a gold edge.
function malSleeve(s,wx,wy,drop,sx,sy,bk){const m=P=>P.map(([a,b])=>[s*a,b]),
    lift=Math.max(0,sy-wy),mx=Math.round((sx+wx)/2),my=Math.round(Math.max(sy+6,(sy+wy)/2+3+lift*0.1)), // a raised arm: the cloth sags a little under the forearm (owner, Dec 17: fuller, then "look natural": a bell sleeve, narrow at the shoulder, widest at the cuff, a soft sag, no flag)
    cl=malPoly(m([[sx-3,sy-2],[wx-2,wy-3],[wx+3,wy-1],[wx+2,wy+drop],[wx-3,wy+drop]].concat(lift>6?[[mx,my]]:[]).concat([[sx,sy+6]])),'B');
  [...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));
  const mo=malPoly(m([[wx-1,wy-2],[wx+3,wy],[wx+1,wy+drop],[wx-2,wy+drop]]),'h'),ed=[...mo.keys()].filter(k=>[1000,-1000,1,-1].some(d=>!mo.has(k+d)));
  mo.forEach((c,k)=>cl.set(k,bk?'b':c));ed.forEach(k=>cl.set(k,bk?'y':'R'));if(!bk)ed.forEach(k=>{if(!cl.has(k+s*1000))cl.set(k,'y')});return malRim(cl)}
// The robe, shoulders and hood. look: how far the pupil is off centre; eye: 1 open, 0.5 half shut, 0 shut, -1 gone (an empty hood).
function malBody(look,eye,ly){let px=new Map();const top=1-MAL_H;
  for(let y=13;y<MAL_H;y++){const t=y-18,w=y<18?[6,9,11,12,13][y-13]:t===0?13:Math.round(10+t*0.42),fold=Math.round(2+Math.max(0,t)*0.5);
    for(let x=-w;x<=w;x++){const a=Math.abs(x),e=w-a;let c;
      if(y<18){c=x<-w+4&&e>0?'C':x>w-3?'b':'B';if(y>14)c=a===y-12?'y':a<y-12?'R':c}
      else if(t===0||y===MAL_H-4)c='y';else if(y>MAL_H-4)c=y===MAL_H-3&&e>0?'R':'b';
      else if(a>fold+1)c=x<0&&e<3?'C':e<2||(a===fold+3&&t>4)?'b':'B';else if(a===fold+1)c='y';else c=(a===3||a===6)&&t>3?'r':'R';
      if(x===0&&y>14&&y<MAL_H-3)c=y%6===3?'X':'Y';px.set(malK(x,top+y),c)}}
  px=malRim(px);
  malHoodPx(look,eye,ly).forEach((c,k)=>px.set(k,c));return px}
// Hood and eye alone (drawn again over the sleeves, so a raised arm never cuts into the hood). eye -1: an empty hood.
function malHoodPx(look,eye,ly){const o=new Map(),top=1-MAL_H-MAL_HUP;MAL_HOOD.forEach((r,y)=>[...r].forEach((c,i)=>{if(c!=='.')o.set(malK(i-18,top+y),c)}));
  if(eye>=0)malEye(look,ly|0,eye).forEach((c,k)=>{const K=k+top+MAL_EY;if(o.get(K)==='h')o.set(K,c)});return o} // only inside the opening: the hood covers the rest
/* Him turned by th degrees (0 = facing you, 90 = side on, 180 = his back), for his entrance (owner, Dec 16: he kneels with
   his back to you, gets up, opens his arms, then turns). The robe and hood are round: every pixel is the spot on the cloth
   that faces you at that angle, so the red front, the gold and the hood's opening travel round him by themselves. His back is
   plain soot with one narrow red strip. No eye here: it opens once he faces you. bow: rows his head hangs. */
const malW=y=>y<18?[6,9,11,12,13][y-13]:y===18?13:Math.round(10+(y-18)*0.42);
function malTurned(th,bow){const R=th*Math.PI/180,top=1-MAL_H,at=(x,w)=>{const b=Math.asin(Math.max(-1,Math.min(1,x/(w+0.4))))-R;return[Math.cos(b)>0.02,Math.round(w*Math.sin(b))]};let px=new Map(),hood=new Map();
  for(let y=13;y<MAL_H;y++){const t=y-18,w=malW(y),fold=Math.round(2+Math.max(0,t)*0.5);
    for(let x=-w;x<=w;x++){const e=w-Math.abs(x),[f,u]=at(x,w),a=Math.abs(u);let c=x<-w+4&&e>0?'C':x>w-3?'b':'B';
      if(y<18){if(f&&y>14){if(a===y-12)c='y';else if(a<y-12)c='R'}else if(!f&&y>13)c=a===2?'y':a<2?'r':c}
      else if(t===0||y===MAL_H-4)c='y';else if(y>MAL_H-4)c=y===MAL_H-3&&e>0?'R':'b';
      else if(f){if(a===fold+1)c='y';else if(a<=fold)c=(a===3||a===6)&&t>3?'r':'R'}
      else{const n=1+(t>9?1:0);if(a===n+1)c='y';else if(a<=n)c='r';else if(t>3&&(a===n+5||a===n+9))c='b'}
      if(f&&u===0&&y>14&&y<MAL_H-3)c=y%6===3?'X':'Y';px.set(malK(x,top+y),c)}}
  px=malRim(px);
  MAL_HOOD.forEach((r,y)=>{const i0=r.search(/[^.]/),w=18-i0;const Y=top+y-MAL_HUP+bow;for(let x=-w;x<=w;x++){if(Math.abs(x)===w){hood.set(malK(x,Y),'k');continue}
    const [f,u]=at(x,w),q=f?r[18+u]||'.':'.';let c=x<=-w+2?'C':x>=w-2?'b':'B';if(y<3)c='y';else if(f&&'.k'.indexOf(q)<0)c=q;else if(!f&&u===0&&y>4)c='b';hood.set(malK(x,Y),c)}});
  return th>90?new Map([...hood,...px]):new Map([...px,...hood])}
/* One pose as a picture, kept once made. o: look, eye, br (1: breathing in), step (0, 1, 2: a lifted side of the hem as he
   glides), cr (rows he has sunk: kneeling, dying), up [x, y, cuff length] the upper wrists, low the same for the second pair
   (or null), fold (sleeves folded in front, praying), A (a wrist of its own for each arm: [upper left, upper right, lower left, lower right], null = as up / low), ly (the eye looks down or up), th and bow (turned away, head hanging: malTurned). */
const MAL_PICS=new Map();
function malPic(o){const key=[o.look|0,o.eye==null?1:o.eye,o.br|0,o.step|0,o.cr|0,o.up||0,o.low||0,o.fold|0,(o.A||[]).map(a=>a||'-').join(';'),o.ly|0,o.th|0,o.bow|0].join('|');let p=MAL_PICS.get(key);if(p)return p;
  const c=o.cr|0,br=o.br|0,dn=c-br;const th=o.th|0,cs=Math.cos(th*Math.PI/180);let body=th?malTurned(th,o.bow|0):malBody(o.look|0,o.eye==null?1:o.eye,o.ly);const A=o.A||[];
  {const b=new Map();body.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y>=-5)b.set(k,ch)}); // the hem stays on the floor; sinking eats the rows above it
    body.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y<-5&&y+dn<-5+(br&&!c?1:0))b.set(malK(x,y+dn),ch)});
    if(br>c)for(let x=-20;x<21;x++){const ch=body.get(malK(x,-6));if(ch)b.set(malK(x,-6),ch)} // breathing in: one more row
    if(o.step){const s=o.step===1?-1:1,L=[];b.forEach((ch,k)=>{const x=Math.round(k/1000),y=k-x*1000;if(y>=-2&&x*s>5)L.push([k,x,y,ch])});L.forEach(q=>b.delete(q[0]));L.forEach(q=>{if(q[2]>-2)b.set(malK(q[1],q[2]-1),q[3])})}
    body=b}
  const px=new Map(),over=[];body.forEach((ch,k)=>px.set(k,ch));
  // A sleeve goes behind his middle and over the outside of his robe, so the gold front always shows.
  const add=(S,keep)=>S.forEach((ch,k)=>{const x=Math.round(k/1000);if(Math.abs(x)>keep||!px.has(k))over.push([k,ch])});
  const flush=()=>{over.forEach(q=>px.set(q[0],q[1]));over.length=0};
  // Turning: his arms come in as he goes side on, the far one behind his robe, the near one in front of it.
  if(o.up&&!o.fold&&th){const n=v=>Math.max(3,Math.round(v*Math.abs(cs))),sg=s=>(s*cs<0?-1:1);[1,-1].forEach(s=>{const S=malSleeve(sg(s),n(o.up[0]),o.up[1]+c,o.up[2],n(10),-22+dn,th>90);
      S.forEach((ch,k)=>{const x=Math.round(k/1000),ok=th===180?Math.abs(x)>12:s<0;if(ok||!px.has(k))over.push([k,ch])});flush()})}
  else if(o.up&&!o.fold)[-1,1].forEach(s=>{const u=A[s<0?0:1]||o.up;add(malSleeve(s,u[0],u[1]+c,u[2],10,-22+dn),u[1]>-30&&u[0]<17?-1:9)});flush();
  if(o.low)[-1,1].forEach(s=>{const u=A[s<0?2:3]||o.low;add(malSleeve(s,u[0],Math.min(u[1]+c,-u[2]-1),u[2],9,-20+dn),10)});flush();
  if(!th&&!o.fold)malHoodPx(o.look|0,o.eye==null?1:o.eye,o.ly).forEach((ch,k)=>px.set(k+dn,ch));
  if(o.fold){[-1,1].forEach(s=>{const cl=malPoly([[s*13,-21+dn],[s*14,-14+dn],[s*6,-9+dn],[0,-9+dn],[0,-16+dn],[s*7,-17+dn]],'B');[...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));malRim(cl).forEach((ch,k)=>{if(!th||!px.has(k))px.set(k,ch)})});
    if(!th)for(let y=-16+dn;y<-8+dn;y++){px.set(malK(0,y),'y');px.set(malK(-1,y),'R');px.set(malK(1,y),'R')}}
  p=malMk(px);if(MAL_PICS.size>500)MAL_PICS.clear();MAL_PICS.set(key,p);return p}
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
/* His death (owner, Dec 16: "the robes should all go to the ground and fall into a pile, seamlessly. As the robes fall, the
   eye comes out"): one unbroken fall, no kneeling and no hold. Nothing is inside, so it all just drops: the sleeves first,
   then the robe caves in from the top and spreads, and the hood rides down on it, tips over and comes down last on the pile.
   The eye slips out of the hood part way down and stays up where it was (js/malrec_finale.js). malFall(u): the picture at u
   (0 = standing, 1 = the pile). The cloth's rows are never thinned evenly: the top rows go first and the hem stays whole. */
const MALREC_AT={eyeOut:[0,-29],eyeOutT:0.42};
function malFall(u,eye){const px=new Map(),put=(x,y,c)=>{if(y<=0)px.set(malK(x,y),c)},E=(a,b)=>malEase((u-a)/(b-a)),lay=M=>M.forEach((c,k)=>{const x=Math.round(k/1000),y=k-x*1000;put(x,y,c)});
  const body=malBody(0,-1),cave=E(0.12,0.95),slump=E(0.55,1),rows=25,h=Math.round(rows-(rows-9)*cave),top=-h; // his robe, shoulders to hem: how many rows are still up
  const arm=(wx,wy,drop,sx,sy,f,gx)=>[-1,1].forEach(s=>{const q=f*f;lay(malSleeve(s,Math.round(wx+(gx-wx)*f),Math.round(Math.min(-6,wy+(-6-wy)*q)),Math.round(drop+(4-drop)*f),sx,Math.round(Math.min(-7,sy*(h+1)/(rows+1)))))});
  arm(23,-13,11,9,-20,Math.min(1,u/0.5),18);arm(23,-36,13,10,-22,Math.min(1,u/0.72),17);
  const robe=new Map();for(let i=0;i<h;i++){const y=-i,v=i/(h-1||1),src=i<4?-i:-Math.round(4+(rows-5-4)*Math.pow((i-4)/Math.max(1,h-5),1-0.35*cave)), // the hem keeps its rows, the middle folds away
      w0=malW(MAL_H-1+src),lump=cave*(1.6*Math.sin(i*1.9+u*4)+(v>0.5?2:0)),w=Math.round(w0+cave*(6*(1-v*0.5))+lump),sw=Math.round(cave*2.2*Math.sin(i*0.9+u*5)*v);
    for(let x=-w;x<=w;x++){let c=body.get(malK(Math.round(x*w0/w),src))||'B';if(c==='k')c='b';if(cave>0.25&&(Math.abs(x)+i*3+9)%11===0&&'BR'.indexOf(c)>=0)c=c==='B'?'b':'r';const far=Math.abs(x)/w,dy=Math.round(slump*(1.5*Math.sin((x+sw)*0.33+1)-1.1)); // the cloth settles in folds: lower at its ends, the hem no longer straight
      if(slump>0.1&&i>2&&i>h*(1-0.55*slump*far*far*far)+slump*1.2*Math.sin(x*0.45))continue;if(y+dy<=0)robe.set(malK(x+sw,y+dy),c)}} // creases
  lay(malRim(robe));
  // the hood: rides the caving robe, then tips to his right and settles on the pile
  const tip=E(0.6,1),hx=Math.round(-9*tip),hy=Math.round(top+1+tip*6),lean=tip*0.4;
  MAL_HOOD.forEach((r,j)=>{const up=MAL_HOOD.length-1-j,sq=Math.round(up*(1-0.2*tip));[...r].forEach((c,i)=>{if(c==='.')return;const x=i-18;put(hx+x-Math.round(sq*lean),hy-sq+Math.round(x*lean*0.35),c)})});
  if(eye>=0)malEye(0,1,eye).forEach((c,k)=>{const x=Math.round(k/1000);put(hx+x,hy-(MAL_HOOD.length-1-MAL_EY)+k-x*1000,c)});
  return malMk(px)}
MOB_DEATH_IMG.malrec=(()=>{const n=19,f=[],t=[];for(let i=0;i<n;i++){f.push(malFall(i/(n-1),i<6?1:i<7?0.5:-1));t.push(i<2?0.09:0.06)} // the eye is gone from the hood the moment it is out
  t[n-1]=0.5;return{t:t,hold:1,fade:0,stay:1,f:f}})();
