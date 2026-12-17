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
function malSleeve(s,wx,wy,drop,sx,sy,bk){const m=P=>P.map(([a,b])=>[s*a,b]),
    cl=malPoly(m([[sx-3,sy-2],[wx-1,wy-3],[wx+3,wy],[wx+1,wy+drop],[wx-3,wy+drop+1],[sx,sy+7]]),'B');
  [...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));
  const mo=malPoly(m([[wx-1,wy-2],[wx+3,wy],[wx+1,wy+drop],[wx-2,wy+drop]]),'h'),ed=[...mo.keys()].filter(k=>[1000,-1000,1,-1].some(d=>!mo.has(k+d)));
  mo.forEach((c,k)=>cl.set(k,bk?'b':c));ed.forEach(k=>cl.set(k,bk?'y':'R'));if(!bk)ed.forEach(k=>{if(!cl.has(k+s*1000))cl.set(k,'y')});return malRim(cl)}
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
  MAL_HOOD.forEach((r,y)=>{const i0=r.search(/[^.]/),w=18-i0;for(let x=-w;x<=w;x++){if(Math.abs(x)===w){hood.set(malK(x,top+y+bow),'k');continue}
    const [f,u]=at(x,w),q=f?r[18+u]||'.':'.';let c=x<=-w+2?'C':x>=w-2?'b':'B';if(y<3)c='y';else if(f&&'.k'.indexOf(q)<0)c='GPIV'.indexOf(q)>=0?'h':q;else if(!f&&u===0&&y>4)c='b';hood.set(malK(x,top+y+bow),c)}});
  return th>90?new Map([...hood,...px]):new Map([...px,...hood])}
/* One pose as a picture, kept once made. o: look, eye, br (1: breathing in), step (0, 1, 2: a lifted side of the hem as he
   glides), cr (rows he has sunk: kneeling, dying), up [x, y, cuff length] the upper wrists, low the same for the second pair
   (or null), fold (sleeves folded in front, praying), one (only this side's sleeve bends to up2: the cast-out arm), th and bow (turned away, head hanging: malTurned). */
const MAL_PICS=new Map();
function malPic(o){const key=[o.look|0,o.eye==null?1:o.eye,o.br|0,o.step|0,o.cr|0,o.up||0,o.low||0,o.fold|0,o.one|0,o.up2||0,o.th|0,o.bow|0].join('|');let p=MAL_PICS.get(key);if(p)return p;
  const c=o.cr|0,br=o.br|0,dn=c-br;const th=o.th|0,cs=Math.cos(th*Math.PI/180);let body=th?malTurned(th,o.bow|0):malBody(o.look|0,o.eye==null?1:o.eye);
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
      S.forEach((ch,k)=>{const x=Math.round(k/1000),ok=th===180?Math.abs(x)>9:s<0;if(ok||!px.has(k))over.push([k,ch])});flush()})}
  else if(o.up&&!o.fold)[-1,1].forEach(s=>{const u=o.one===s&&o.up2||o.up;add(malSleeve(s,u[0],u[1]+c,u[2],10,-22+dn),u[1]>-30&&u[0]<17?-1:9)});flush();
  if(o.low)[-1,1].forEach(s=>add(malSleeve(s,o.low[0],o.low[1]+c,o.low[2],9,-20+dn),10));flush();
  if(o.fold){[-1,1].forEach(s=>{const cl=malPoly([[s*13,-21+dn],[s*14,-14+dn],[s*6,-9+dn],[0,-9+dn],[0,-16+dn],[s*7,-17+dn]],'B');[...cl.keys()].filter(k=>!cl.has(k-1)).forEach(k=>cl.set(k,'C'));malRim(cl).forEach((ch,k)=>{if(!th||!px.has(k))px.set(k,ch)})});
    if(!th)for(let y=-16+dn;y<-8+dn;y++){px.set(malK(0,y),'y');px.set(malK(-1,y),'R');px.set(malK(1,y),'R')}}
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
/* His death (owner, Dec 16: "the robes should all go to the ground and fall into a pile, seamlessly. As the robes fall, the
   eye comes out"): one unbroken fall, no kneeling and no hold. Nothing is inside, so it all just drops: the sleeves first,
   then the robe caves in from the top and spreads, and the hood rides down on it, tips over and comes down last on the pile.
   The eye slips out of the hood part way down and stays up where it was (js/malrec_finale.js). malFall(u): the picture at u
   (0 = standing, 1 = the pile). The cloth's rows are never thinned evenly: the top rows go first and the hem stays whole. */
const MALREC_AT={eyeOut:[0,-27],eyeOutT:0.42};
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
  MAL_HOOD.forEach((r,j)=>{const up=MAL_HOOD.length-1-j,sq=Math.round(up*(1-0.2*tip));[...r].forEach((c,i)=>{if(c==='.')return;if('GPIV'.indexOf(c)>=0||c==='k'&&Math.abs(i-18)<3&&j>6)c='h';const x=i-18;put(hx+x-Math.round(sq*lean),hy-sq+Math.round(x*lean*0.35),c)})});
  if(eye>=0){const b=malBody(0,eye),f=1-MAL_H;for(let y=7;y<13;y++)for(let x=-4;x<5;x++){const c=b.get(malK(x,f+y));if(c)put(hx+x,hy-13+y,c)}}
  return malMk(px)}
MOB_DEATH_IMG.malrec=(()=>{const n=19,f=[],t=[];for(let i=0;i<n;i++){f.push(malFall(i/(n-1),i<6?1:i<7?0.5:-1));t.push(i<2?0.09:0.06)} // the eye is gone from the hood the moment it is out
  t[n-1]=0.5;return{t:t,hold:1,fade:0,stay:1,f:f}})();
