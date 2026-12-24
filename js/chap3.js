// CHAP3 (Art 2, Dec 23; DRAFT, only with ?chap3=1): the Ruined Chapel grounds' floor love pass and its new props (CHAPELPROPS1).
// 1) Floor: the monks' old churchyard paving, broken up under drifted ash. One set of worn, uneven flags lies under the whole
//    yard; how much of it shows is one soft "exposure" field: clear where feet go (gap to door, door to the ring, the gate, the
//    well), islands elsewhere, buried in ash along the walls. The ash itself is a soft relief lit from the top left, so it reads
//    as drifts, not as a flat colour. Outside the wall, Wolfwood's own needles floor carries on over the border and the ash
//    settles on it thicker and thicker toward the wall (the graveyard's lead-in, GRD3, done the same way).
// 2) Props: the three loose bedrolls become a sleeping corner, a ring of kneeling mats, a line of robes and a half-painted eye.
// Everything here is the painter's own hash and noise (never rng), and with the switch off nothing here runs.
'use strict';
const CHAP3=typeof location!=='undefined'&&/[?&]chap3=1\b/.test(location.search);
const chap3On=A=>CHAP3&&A.id==='chapel';
// Where people walk, in tiles: x0,y0,x1,y1, half width in pixels where the stones are swept clear.
const C3_WALK=[[5.5,22,18,22.3,13],[18,22.3,27.5,24.2,15],[27.5,22,27.5,24.5,30],[27.5,24.4,33.4,23,11],[33.4,23,34.5,22,9],[37.6,20.4,44,18.4,9],
  [18,22.3,17,18.4,6],[17,18.4,17.6,13.4,7],[17.6,13.4,17,12,5],[33,16.5,35.2,11.6,7],[33,16.5,33.2,23,8],[29,9.5,33.5,8.5,6],[22.4,12,29,9.5,5],[17.6,13.4,22.4,12,5]];
const C3_SCORCH=[[22.5,23.9,26],[36.5,21.6,40],[30.2,25.8,13],[14.2,13.6,15],[21.4,8.6,14],[40.6,25.2,16],[41.2,12.9,11]]; // tile x, y, radius in pixels
const c3Pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
function c3Shade(c,k){const f=v=>Math.max(0,Math.min(255,Math.round(v*k)));return (c&0xff000000)|(f((c>>16)&255)<<16)|(f((c>>8)&255)<<8)|f(c&255)}
function c3Mix(a,b,k){const f=s=>Math.round(((a>>s)&255)*(1-k)+((b>>s)&255)*k);return (a&0xff000000)|(f(16)<<16)|(f(8)<<8)|f(0)}
function chap3Px(A,types,at,d32,W,H){
  if(!chap3On(A))return;const ai=types.indexOf('ash'),gi=types.indexOf('gravel'),fi=types.indexOf('flagstone'),yi=types.indexOf('grass');
  const N=W*H,P=c3Pack,wall=new Uint8Array(N),reg=new Uint8Array(N); // reg, for the small things: 1 ash, 2 stone, 3 wall drift, 4 scorch, 5 joint or hollow, 6 ash on the wood's floor
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const n=AREA_TILES[A.rows[ty][tx]].name,ch=tx>=24&&tx<=30&&ty>=13&&ty<=21;
    if(n!=='stone_wall'&&!ch)continue;for(let y=ty*T;y<ty*T+T;y++)for(let x=tx*T;x<tx*T+T;x++)wall[y*W+x]=1}
  const dW=g2Dist(wall,W,H,140),big=noiseGrid(W+64,H*2+64,58,1301),mid=noiseGrid(W+64,H*2+64,20,1302),sml=noiseGrid(W+64,H*2+64,8,1303),jit=noiseGrid(W+64,H*2+64,3,1304),wx=noiseGrid(W+64,H+64,37,1305),wy=noiseGrid(W+64,H+64,46,1306);
  const ASH=['#2c2c2f','#363538','#413f40','#4b4849'].map(P),LIT=P('#5a5656'),PALE=['#4c494a','#575354'].map(P),GRIT=['#3b3832','#454139','#4c473f'].map(P);
  const TONE=[['#5c595e','#4d4a50'],['#56565d','#48484e'],['#5f5b5d','#504c51'],['#54555f','#474851'],['#5a5554','#4c4847']].map(t=>t.map(P)),WORN=['#66636a','#58555b'].map(P),CUT=[['#5e5e69','#4f4f58'],['#595963','#4b4b54'],['#61616c','#51515b']].map(t=>t.map(P));
  const JOINT=P('#212124'),JASH=P('#2b2a2c'),CRK=P('#1f1f22'),SOIL=['#29251f','#2d2822'].map(P),CHAR=['#1b1a1b','#201f20'].map(P),DUST=P('#46464a');
  // stones in uneven courses; the whole lot sags (wx, wy), so no line runs straight for long. The laid flags at the door and round the cloister are bigger and truer.
  const lay=(s,h0,hv,w0,wv)=>{const L=[];for(let y=0,r=0;y<H+96;r++){const h=h0+Math.floor(ah(r,s,1310)*hv),cuts=[];let x=-Math.floor(ah(r,s+1,1311)*w0);while(x<W+96){cuts.push(x);x+=w0+Math.floor(ah(r*7+s,x,1312)*wv)}L.push([y,h,cuts]);y+=h}
    const at=new Int16Array(H+96);L.forEach(([y,h],r)=>{for(let k=y;k<y+h&&k<at.length;k++)at[k]=r});return{L,at}};
  const YARD=lay(3,9,5,12,13),LAID=lay(9,13,4,18,11);
  const walk=(x,y)=>{let b=9;for(const [a0,b0,a1,b1,r] of C3_WALK){const x0=a0*T,y0=b0*T,ux=(a1-a0)*T,uy=(b1-b0)*T,u=Math.max(0,Math.min(1,((x-x0)*ux+(y-y0)*uy)/(ux*ux+uy*uy)));b=Math.min(b,Math.hypot(x-x0-u*ux,(y-y0-u*uy)*1.25)/r)}return b};
  const wk=new Float32Array(((W>>2)+1)*((H>>2)+1)),KW=(W>>2)+1;for(let j=0;j*4<H;j++)for(let i=0;i*4<W;i++)wk[j*KW+i]=walk(i*4+2,j*4+2); // every 4 px is plenty
  // height of the ash: two sizes of drift plus the bank against the walls
  const bank=(x,y)=>Math.max(0,Math.min(1,big(x+17,y+40)*1.6+mid(x+5,y+61)*0.9-0.75)); // heaped in some places, blown bare in others, so no even band runs along the wall
  const hgt=(x,y)=>big(x,y*1.6)*0.9+mid(x+9,y*1.6)*0.55+(x>=0&&y>=0&&x<W&&y<H?Math.max(0,1-dW[y*W+x]/(5+mid(x+40,y)*24))*0.6*bank(x,y):0);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x,t=at[i];
    if(t!==ai&&t!==gi&&t!==fi){if(t!==yi||y>28*T)c3Wood(i,x,y,t);continue}
    const laid=t===fi,j=jit(x,y)-0.5,w=wk[(y>>2)*KW+(x>>2)],d=wall[i]?0:Math.max(0,dW[i]+(sml(x+50,y+9)-0.5)*9),X=x+(laid?0:Math.round((wx(x,y)-0.5)*14)),Y=y+20+(laid?-4:Math.round((wy(x,y)-0.5)*26));
    const S=laid?LAID:YARD,ri=S.at[Math.max(0,Y)],[y0,RH,cuts]=S.L[ri];let ci=0,hi=cuts.length-1;while(ci<hi){const m=(ci+hi+1)>>1;if(cuts[m]<=X)ci=m;else hi=m-1}
    const x0=cuts[ci],SW=(cuts[ci+1]||x0+20)-x0-1,sx=X-x0,sy=Y-y0,id=ri*997+ci+(laid?50000:0),h1=ah(id,3,1320),h2=ah(id,5,1321),h3=ah(id,9,1322);
    // how clear of ash this spot is
    const h=hgt(x,y);
    let e=Math.max(0,1.35-w*0.62)+0.22+(big(x+31,y*1.6)-0.5)*1.35+(mid(x+3,y*1.6+7)-0.5)*1.05+(t===gi?0.3:0)+(laid?0.75:0)+(h1-0.5)*0.35+j*0.16-Math.max(0,1-d/(9+mid(x,y)*13))*0.8;
    const slope=h-hgt(x-2,y-2); // rising toward you from the top left = a lit bank
    let c,g=1;
    const gone=h3>(laid?0.95:w<0.9?0.95:0.88);
    if(e>0.62&&!gone){ // a stone
      const joint=sy===RH-1||sx===SW,corner=(sx===0||sx===SW-1)&&(sy===0||sy===RH-2),B=laid?CUT[Math.floor(h2*3)]:w<0.75&&mid(x,y)>0.35?WORN:TONE[Math.floor(h2*5)];g=2;
      if(joint||corner){c=e<0.85||mid(x+31,y)>0.6?JASH:JOINT;g=5}
      else{c=sy===0?B[0]:sx===0&&sy<RH-3?c3Shade(B[1],1.07):sy===RH-2||sx===SW-1?c3Shade(B[1],0.86):B[1];
        if(sy>1&&sy<RH-3&&sml(x,y*1.5)>0.7)c=c3Shade(c,0.93); // shallow worn hollows, never specks
        const cx=SW*(0.3+ah(id,11,1323)*0.4);
        if(h3<0.13){const z=Math.round(cx+(sy-RH/2)*0.8+(ah(id,sy>>1,1324)-0.5)*3);if(sx===z)c=CRK;else if(sx===z+1)c=c3Shade(B[0],1.04)}  // cracked across
        else if(h3<0.19){const z=Math.round(RH/2+(ah(id,sx>>2,1325)-0.5)*3);if(sy===z)c=CRK;else if(sy===z+1)c=c3Shade(B[0],1.02)}               // split along
        else if(h3<0.27&&SW-sx+RH-sy<8+ah(id,x,1326)*2){c=SW-sx+RH-sy>7?CRK:SOIL[0];g=5}                                                       // a corner gone
        if(h1>0.86){c=c3Shade(c,0.76);if(sy===0)c=CRK;else if(sy===1)c=c3Shade(c,0.88)}                                                         // sunk
        if(e<0.72&&g===2)c=c3Mix(c,ASH[2],0.45)} // ash thinning out over its edge
    }else if(e>0.62){c=SOIL[jit(x+7,y)>0.5?1:0];g=5;if(sy===0||sx===0)c=CRK} // a stone missing: bare soil in its bed
    else{const q=h+j*0.12;c=q<0.5?ASH[0]:q<0.68?ASH[1]:q<0.9?ASH[2]:ASH[3];if(t===gi&&mid(x+60,y*1.6)>0.42)c=GRIT[q<0.6?0:q<0.9?1:2];
      if(slope>0.03+j*0.02&&q>0.55)c=q>0.95?LIT:c3Shade(c,1.12);else if(slope<-0.03+j*0.02)c=c3Shade(c,0.84);
      if(e>0.55)c=c3Shade(c,0.86); // the ash's own little edge where it stops against a stone
      const b=Math.max(0,1-d/(6+mid(x+40,y)*17))*(0.2+0.9*bank(x,y))+j*0.25;if(b>0.42){c=b>0.72?PALE[1]:PALE[0];g=3;if(slope<-0.06)c=c3Shade(c,0.9)}}
    // Scorched ground: a dark burnt heart, ragged, with a ring of pale fine ash
    for(const [a,b,r] of C3_SCORCH){const q=Math.hypot(x-a*T,(y-b*T)*1.45)/r+(mid(x+80,y*1.4)-0.5)*0.55+j*0.18;if(q<0.62){c=g===2||g===5?c3Mix(c,CHAR[1],0.62):CHAR[jit(x,y+9)>0.55?1:0];g=4}else if(q<0.78){c=c3Mix(c,CHAR[1],0.45)}else if(q<0.92&&g!==2&&g!==5)c=c3Mix(c,DUST,0.4)}
    if(d<=5&&y>W*0&&wall[i-W*Math.min(5,y)])c=c3Shade(c,0.8); // the wall's shadow at its foot
    d32[i]=c;reg[i]=g}
  // Outside the wall: ash settling on Wolfwood's floor, thicker toward the wall, gone well before the border rows; colour drains with it.
  function c3Wood(i,x,y,t){if(types[t]==='water')return;const inside=x>11*T&&x<44*T&&y>4*T&&y<28*T;let f=inside?0.35:1-dW[i]/(6*T)+(big(x+20,y*1.6)-0.5)*0.4;if(f<=0)return;if(f>1)f=1;f=f*f*(3-2*f);
    let c=d32[i];const r=c&255,g=(c>>8)&255,b=(c>>16)&255,l=r*0.3+g*0.59+b*0.11,s=0.42*f;
    c=(255<<24)|(Math.round(b+(l-b)*s)<<16)|(Math.round(g+(l-g)*s)<<8)|Math.round(r+(l-r)*s);
    if(!inside){const q=mid(x+70,y*1.6)*0.6+sml(x,y*1.6)*0.25+(jit(x,y)-0.5)*0.2+f*0.34;if(q>0.72){c=c3Mix(c,q>0.84?ASH[3]:ASH[2],q>0.8?0.85:0.55);if(q>0.8)reg[i]=6}}
    d32[i]=c}
  A.c3reg=reg;A.c3W=W}
// The small things, in clusters with plain ground between: dead grass where the paving ends and in empty beds, chips of stone,
// charred sticks and the last embers by the scorched ground, pale flakes on the drifts.
function chap3Detail(A,R){
  const reg=A.c3reg;if(!reg)return;const W=A.c3W,H=reg.length/W,rg=(x,y)=>x<0||y<0||x>=W||y>=H?0:reg[y*W+x];
  const tuft=(x,y,k)=>{const hi=k<0.5,L=k<0.3?'#6e6446':'#5c543b';R(x-1,y+1,3,1,'#232220');R(x,y-(hi?2:1),1,hi?3:2,'#4a4431');R(x-1,y-1,1,2,'#403a2c');R(x+1,y,1,1,'#403a2c');R(x,y-(hi?3:2),1,1,L);if(hi)R(x+2,y-1,1,2,'#4a4431')};
  const CS=26;
  for(let cy=0;cy*CS<H;cy++)for(let cx=0;cx*CS<W;cx++)for(let s=0;s<2;s++){
    const r0=ah(cx,cy,1340+s),ox=cx*CS+Math.floor(ah(cx,cy,1342+s)*CS),oy=cy*CS+Math.floor(ah(cx,cy,1344+s)*CS),here=rg(ox,oy);if(!here)continue;
    let edge=0;if(here===1||here===3||here===5)for(let k=2;k<=8&&!edge;k+=2)if(rg(ox+k,oy)===2||rg(ox-k,oy)===2||rg(ox,oy+k)===2||rg(ox,oy-k)===2)edge=1;
    const put=(n,rad,f)=>{for(let k=0;k<n;k++){const a=ah(cx*7+k,cy*5+s,1346)*6.283,d=Math.sqrt(ah(cx+k,cy*3+s,1347))*rad;f(Math.round(ox+Math.cos(a)*d*1.5),Math.round(oy+Math.sin(a)*d*0.8),k)}};
    const soft=g=>g===1||g===3||g===5||g===6;
    if((edge||here===5||here===3)&&r0<0.6)put(3+Math.floor(ah(cx,cy,1348)*4),6,(x,y,k)=>{if(soft(rg(x,y)))tuft(x,y,ah(x,y,1349))}); // dead grass
    else if(edge&&r0<0.72)put(3,6,(x,y,k)=>{if(rg(x,y)!==1&&rg(x,y)!==5)return;R(x,y+1,k?2:3,1,'#1f1f22');R(x,y,k?2:3,1,k?'#48464a':'#525055');if(!k)R(x,y-1,2,1,'#5b595d')}); // chips knocked off the paving
    else if(here===4&&r0<0.8)put(3,7,(x,y,k)=>{if(rg(x,y)!==4)return;if(k===0&&s===0)R(x,y,1,1,'#a8502a');else{R(x,y,3,1,'#131213');R(x+1,y-1,2,1,'#3a3636')}}); // charred ends, one ember
    else if((here===1||here===3)&&r0>0.8)put(4,7,(x,y,k)=>{const g=rg(x,y);if(g===1||g===3)R(x,y,k%2?2:1,1,k?'#4a484a':'#565356')})} // pale flakes
  A.c3reg=null}
const C3_OWN={ash:1,gravel:1,flagstone:1}; // these grounds have their own small things here, so the old even sprinkle is skipped
const chap3Skip=(A,n)=>chap3On(A)&&C3_OWN[n]===1;
/* ---------- CHAPELPROPS1: what the cult leaves lying about (pictures: js/data/chap3props.js, from tools/chap3/draw.py) ----------
   Owner, Dec 20: "the cots outside are just random places at the chapel ... Maybe there's another way to like add some more flavor."
   The three loose bedrolls go; the ones round the two campfires stay. The map file is untouched: the lines are swapped here. */
const C3_GONE=/^obj bedroll (19 20|41 14|29 9)\b.*$/gm;
const C3_THINGS=`
obj sleep_rolls 28 4 half
obj torn_canvas 28 4 half
obj canvas_pole 28 5 0
obj canvas_pole 31 5 1
obj painted_eye 25 3
obj paint_bucket 26 4
obj prayer_ring 18 17
obj robe_line 38 13
obj line_pole 38 14 0
obj line_pole 42 14 1
`;
const chap3Things=(id,s)=>CHAP3&&id==='chapel'?s.replace(C3_GONE,'')+C3_THINGS:s;
// Footprints: mats, rolls and the paint lie flat and you walk over them; the canvas and the robes hang from their poles, so only
// the poles (and the bucket) stop you, and the cloth fades like a tree while you're behind or under it.
if(CHAP3){const O=(k,w,h,b)=>{AREA_OBJS[k]={w,h,blocks:b,light:0}};
  O('sleep_rolls',3,2,false);O('torn_canvas',3,2,false);O('canvas_pole',1,1,true);O('painted_eye',2,1,false);O('paint_bucket',1,1,true);O('prayer_ring',5,4,false);O('robe_line',5,2,false);O('line_pole',1,1,true);
  HB_STAND.add('torn_canvas').add('robe_line');HB_POST.add('canvas_pole').add('line_pole')}
const C3_POLE={canvas_pole:[28.5,4],line_pole:[38,13]}; // a pole is drawn in its cloth's own grid, so the two always meet
function chap3Obj(R,o,X,Y){if(!CHAP3||typeof CHAP3PROPS==='undefined')return false;const at=C3_POLE[o.kind],P=CHAP3PROPS[o.kind+(at?o.opt:'')];if(!P)return false;
  drawPic(R,P,at?at[0]*T:X,at?at[1]*T:Y);return true}
const chap3Bare=(A,tx,ty)=>!!A&&chap3On(A)&&ty===3&&(tx===25||tx===26); // they scraped the ivy off the wall where the eye goes
