// Brother Malrec's fight (Art 2, Dec 16): two fires circle him, he snaps one at you and sweeps the room with them; at half health a second pair of arms tears out, the room's candles fly to him, and he adds two fires.
'use strict';
/* Owner, Dec 16: "It breaks into 4, and then ... it creates 2 more orbs. Maybe he takes the fire from the candles"; single
   candlesticks "floating around him"; the sweep "needs to go faster ... too close, too far, alternating"; candles
   burn down and heal him a little now and then. Later that night: no eye laser, he attacks with what he has; the two fires go
   round one more time; fewer candles; you can hit him all through the second half ("I don't like iframes").
   Owner, Dec 17 (round 3): fire that flies "like a meteor", with the coal in it; he controls it: an arm goes up, he brings it
   down and the fire goes, his arms taking turns; from half health the lower arms throw and the upper pair hold the candles
   overhead ("we can obviously go under them"); a candle's flame is drawn into the top of his hood and the dead candle drops;
   the sweep speeds up on its way back; he can be hit the whole time.
   How it runs. m.mf is his fight clock, kept by malClock every tick on every phone (solo, host and guests' copies), so the
   fires, arms and candles look the same everywhere; every phone checks only its own player against them. The host alone
   decides when a move starts (malThink) and tells the others (netZone 'mz'). The second half needs no message: it starts on
   each phone when his health there passes half, and the host says when a candle burns out (by his health, MFT.candles).
   Ground spots: a fire has a floor spot (x, y) and a height h; you are hit by where it is on the floor. */
const MFT={ // light balance by feel (owner: "you do a light balance"); his damage numbers are x (8 + 2 x level)
  orbit:27,lap:3.2, // his fires at rest
  sweep:{pull:1.1,out:4.6,back:4.2,far:88,lap:3.4,lap2:2.7,first:8,every:17,r:10,x:0.55,cd:0.9}, // one pair: in, out across the room, back (lap2: faster on the way back)
  twin:{pull:0.9,dur:11,mid:58,amp:32,beat:5,lap:4.6,lap2:3.8,first:7,every:19}, // two pairs, opposite ways, near and far in turn
  turn:{arms:0.9,lift:1.5,gap:0.18,fly:1.6,orbs:3.3,end:5}, // breaking open at half health, seconds
  candles:{at:[0.44,0.36,0.28,0.2,0.12,0.05],order:[0,3,1,4,2,5],heal:0.025,gap:1.6,run:0.7,up:58,rx:35,ry:10}, // each burns out as his health falls to its mark, its light runs into him and heals him: the last one goes near his death, however long the fight. up, rx, ry: the ring they float in, high over his hood
  wind:{wide:7,min:0.9}, // the throw: how much wider the ring gets as he winds up, px; the least extra turn it makes before he lets go, radians
  home:[272,99]}; // the middle of the sanctum: he glides there for the sweep, so it fits the room
const malSq=r=>0.3+0.32*malEase((r-27)/40);
function malF(m){return m.mf||(m.mf={t:0,a:[0,0.8],r:[MFT.orbit,31],fire:1,up:1,low:0,h:[[],[],[],[]],p2:-1,mv:null,bt:[],dr:[],cd:0,side:1,bell:0})}
// The candlesticks of his room (js/area.js 'candlestand'), in the order they fly.
function malCands(m){const A=curArea();return A&&A.id==='dungeon1_f2'?A._malC||(A._malC=A.objs.filter(o=>o.kind==='candlestand')):[]}
function malCandSet(o,up){if(!!o.up===up)return;o.up=up;const A=curArea();A.flames.forEach(f=>{if(f.cand===o)f.hid=up?1:0})}
function malReset(m){malCands(m).forEach(o=>malCandSet(o,false));m.mf=null}
function malTell(m,d){if(net.state==='on'&&net.role==='host')netZone(Object.assign({t:'mz',i:m.nid},d))}
// A move starts (the host's think, or its message on a guest).
function malStart(m,k,g,a){const F=malF(m);if(k==='stop'){F.mv=null;return}if(k==='burn'){malBurn(m,F,a);return}
  F.mv={k:k,t:0};castPlay2(m);
  floatText(m.x,m.y-46,k==='twin'?'Four Fires!':'Ring of Fire!','#ffb060',true);
  log(k==='twin'?'All four fires tear loose from Brother Malrec, two one way and two the other!':'Brother Malrec draws his fires in, then flings them out across the room. Walk between them!','#ffb060')}
// Candlestick j burns out: every phone shows it, the host heals him once its light has reached him (malClock).
function malBurn(m,F,j){if(F.bt[j]==null){F.bt[j]=F.p2;if(!logMute)sfxMove('candle_wake',m)}}
function castPlay2(m){if(!logMute)sfxMove('ash_bolt',m,0.7)}
/* Every tick, before anything can stop him (js/update.js): clocks, fires, candles, and this phone's own player. */
function malClock(m,dt){
  if(!m.mf&&!m.malIn){m.malIn=1;malReset(m)} // a fresh Malrec: every candlestick back on its spot
  const calm=m.state!=='chase'&&m.state!=='drift';
  if(m.mf&&calm&&!m.ent&&m.hp>=m.maxhp*0.99&&(m.mf.p2>=0||m.mf.mv))malReset(m); // the fight was lost: back to how it was
  const F=malF(m),held=m.stun>0||m.mez>0||m.fear>0,EP=MALREC_ENTRANCE.pose;F.t+=dt;F.cd-=dt;F.ouch=Math.max(-0.5,(F.ouch||0)-dt);if(m.hp<F.hp0&&F.ouch<=-0.5)F.ouch=0.14;F.hp0=m.hp; // every hit makes him wince, so you can see it lands (also while he breaks open)
  
  F.fire+=((m.ent?m.ent.st==='rise'?malEase((m.ent.t-EP.fire[0])/(EP.fire[1]-EP.fire[0])):0:1)-F.fire)*Math.min(1,dt*8);
  if((held||calm)&&F.mv&&!m.mirror){F.mv=null;malTell(m,{k:'stop'});if(held)floatText(m.x,m.y-46,'his fires falter','#cfc8b2')}
  // ---- half health: he breaks open ----
  if(F.p2<0&&!calm&&!m.ent&&m.hp<=m.maxhp*0.5){F.p2=0;F.mv=null;m.casting=null;F.sc=MFT.twin.first;if(m.mirror&&F.t<1)MFT.candles.at.forEach((h,k)=>{if(m.hp<m.maxhp*h)F.bt[MFT.candles.order[k]]=-9}); // joined late: those are out already
    
    log('Cloth tears. A second pair of arms claws its way out of Brother Malrec\'s robe!','#ff8a5a');shake(3,0.6);if(!logMute)sfxMove('dead_rise',m,0.8)}
  if(F.p2>=0){const was=F.p2,T=MFT.turn,C=malCands(m);F.p2+=dt;
    if(was<T.arms&&F.p2>=T.arms){for(let i=0;i<14&&!logMute;i++)parts.push({x:m.x+(i%2?1:-1)*fr(9,14),y:m.y-fr(12,20),vx:(i%2?1:-1)*fr(12,38),vy:-fr(8,34),t:0,life:fr(0.4,0.9),col:['#2a1d22','#43303a','#ff8a3c','#ffd070'][i%4]});shake(3,0.3)}
    C.forEach((o,j)=>{if(!o.up&&F.p2>=T.lift+j*T.gap){malCandSet(o,true);if(j%3===0&&!logMute)sfxMove('candle_wake',{x:o.x*T2+8,y:o.y*T2})}});
    if(was<T.orbs+0.9&&F.p2>=T.orbs+0.9){burst(m.x-23,m.y-12,'#ffd27a',8);burst(m.x+23,m.y-12,'#ffd27a',8)}
    const H=MFT.candles;if(!m.mirror&&!calm&&F.p2>T.orbs+1){const k=C.findIndex((o,i)=>F.bt[H.order[i]]==null);if(k>=0&&m.hp<=m.maxhp*H.at[k]&&F.p2-(F.bl||0)>=H.gap){F.bl=F.p2;malBurn(m,F,H.order[k]);malTell(m,{k:'burn',a:H.order[k]})}}
    if(!m.mirror)C.forEach((o,j)=>{const at=F.bt[j]+H.run;if(was<at&&F.p2>=at){const n=Math.round(m.maxhp*H.heal);m.hp=Math.min(m.maxhp,m.hp+n);floatText(m.x,m.y-44,'+'+n,'#ffd27a');log('A candle gutters out, and its light runs into Brother Malrec. He heals for '+n+'.','#ffd27a')}})}
  // ---- arms ----
  const pray=m.ent&&m.ent.st==='pray',wantUp=pray?0:m.ent?malEase((m.ent.t-EP.arms[0])/(EP.arms[1]-EP.arms[0])):F.mv&&F.mv.t<malPull(F.mv)?1-malEase(F.mv.t/0.4):1;
  F.up+=(wantUp-F.up)*Math.min(1,dt*14);F.low=F.p2<0?0:F.p2<MFT.turn.arms?0.06*(F.p2>0.3?1:0):Math.min(1,malEase((F.p2-MFT.turn.arms)/0.25));
  // ---- the fires ----
  let r0=MFT.orbit,r1=31,lap=MFT.lap,low=0;const mv=F.mv;
  if(mv){mv.t+=dt;const P=malPull(mv),u=mv.t-P,S0=MFT[mv.k],half=mv.k==='sweep'?S0.out:S0.dur*0.5;lap=u<0?1.5:S0.lap+(S0.lap2-S0.lap)*malEase((u-half)/0.8);F.lapN=lap;
    if(mv.k==='sweep'){const S=MFT.sweep;r0=u<0?27-12*malEase(mv.t/P):u<S.out?15+(S.far-15)*malEase(u/S.out):S.far-(S.far-27)*malEase((u-S.out)/S.back);low=u<0?0:malEase(u/1.2)*malEase((S.out+S.back-u)/1);if(u>S.out+S.back)F.mv=null}
    else{const S=MFT.twin,k=malEase(u/1.2)*malEase((S.dur-u)/1.2),w=Math.sin(2*Math.PI*u/S.beat);r0=u<0?27-8*malEase(mv.t/P):27-8*(1-malEase(u/0.4))+(S.mid-27+S.amp*w)*k;r1=u<0?31-12*malEase(mv.t/P):31-12*(1-malEase(u/0.4))+(S.mid-31-S.amp*w)*k;low=k;if(u>S.dur)F.mv=null}}
  else if(held)lap=9;
  F.r[0]+=(r0-F.r[0])*(mv?1:Math.min(1,dt*5));F.r[1]+=(r1-F.r[1])*(mv?1:Math.min(1,dt*5));F.drop=low;F.a[0]+=2*Math.PI/lap*dt;F.a[1]-=2*Math.PI/lap*dt;
  // the throw, round 5 (owner, Dec 18: "he tosses them at you as they revolve around him"; round 4's fire left the ring and
  // hung under his arm first, which looked unnatural). Like a sling: the fire never stops going round. While he winds up it
  // spins faster and a little wider, timed so it reaches the point of its circle where it is heading straight at you, and
  // he lets go there: it flies off along its own path, through you, curves on round and drops back into the ring from behind,
  // going the way the ring goes. The arms take turns.
  const tw=mobT('malrec'),e=(m.swDur||0)-(m.swT||0),sw=m.swT>0,wi=!mv&&m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting;
  if(wi&&!F.wi){F.side=-F.side;F.wk=null}F.wi=wi||sw;if(F.swOn&&!sw){F.lk=0;F.wu=0}F.swOn=sw;F.lk=sw?1:0;if(wi||sw){F.ax=m.aimX;F.ay=m.aimY}
  if(wi){const u=Math.max(0,Math.min(1,1-m.atk/tw[0])),me=F.side<0?0:1,sq=malSq(F.r[0]+MFT.wind.wide),dx=F.ax-m.x,dy=F.ay-m.y-2,
      want=Math.atan2(-dx,dy/sq),now=F.a[0]+me*Math.PI,at=now+2*Math.PI/lap*m.atk,P2=2*Math.PI; // want: where on the ring its path points at you
    let x=((want-at)%P2+P2)%P2;if(x<MFT.wind.min)x+=P2;if(F.wk!=null)x+=P2*Math.round((F.wk-x)/P2);F.wk=Math.max(MFT.wind.min*0.5,x);F.wu=u}
  else if(!sw)F.wu=Math.max(0,(F.wu||0)-dt/0.3); // he stops winding without throwing: it eases back into the ring
  F.lash=sw&&e>=tw[1]&&e<tw[1]+tw[2];if(F.lash&&!F.hitB){F.hitB=1;burst(F.ax,F.ay-8,'#ffd27a',6)}else if(!F.lash)F.hitB=0;
  F.sw=sw?e<tw[1]?0.5*Math.pow(e/tw[1],0.85):e<tw[1]+tw[2]?0.5+0.06*(e-tw[1])/tw[2]:0.56+0.44*malEase((e-tw[1]-tw[2])/tw[3]):0; // 0 to 0.5 out to you, 0.5 to 1 on round and back into the ring
  const n=F.p2>=MFT.turn.orbs?4:2;F.o=[];for(let i=0;i<n;i++)F.o.push(malOrb(m,F,i));
  if(!logMute)F.o.forEach((o,i)=>{const h=F.h[i];h.push([o.x,o.y,o.h,F.t]);while(h.length&&F.t-h[0][3]>0.45)h.shift();const g=h[Math.max(0,h.length-3)],gt=F.t-g[3];if(F.fire>0.6&&gt>0&&Math.random()<dt*(i>1?6:10)*fk){const vx=(o.x-g[0])/gt,vy=(o.y-o.h-g[1]+g[2])/gt;parts.push({x:o.x-vx*0.04+fr(-2,2),y:o.y-o.h-vy*0.04+fr(-2,2),vx:vx*0.2+fr(-5,5),vy:vy*0.2+fr(2,14),t:0,life:fr(0.25,0.6),col:Math.random()<0.5?'#ff8a3c':'#ffd070'})}}); // sparks shed behind them
  if(F.p2>=0)malCands(m).forEach((c,j)=>{if(F.dr[j]||!(F.p2-F.bt[j]>0.55))return;const a=malCandA(m,F,j),w=1.25+0.1*(j%3);F.dr[j]={t:F.t,j:j,x0:m.x+MFT.candles.rx*Math.cos(a),y0:m.y+MFT.candles.ry*Math.sin(a),x:m.x+44*w*Math.cos(a),y:m.y+16+20*Math.sin(a)}}); // burnt out: it drops
  // you: only a fire that is out on its sweep burns (the calm ones are just his)
  if(mv&&mv.t>malPull(mv)&&F.cd<=0&&!player.dead&&F.o.some(o=>Math.hypot(player.x-o.x,player.y-o.y)<MFT.sweep.r)){F.cd=MFT.sweep.cd;burst(player.x,player.y-8,'#ff8a3c',10);mobSpellHit(m,(8+2*m.lv)*MFT.sweep.x,'Ring of Fire','#ff8a3c')}}
const T2=16,malPull=mv=>MFT[mv.k].pull;
// Where fire i is now: 0 and 1 are the first pair, 2 and 3 the second, turning the other way and lower.
function malOrb(m,F,i){const p=i>>1,a=F.a[p]+(i&1)*Math.PI,r=F.r[p],h0=p?13:23;let o={x:m.x+r*Math.cos(a),y:m.y+2+r*malSq(r)*Math.sin(a),h:h0+(8-h0)*F.drop};
  const mix=(u,q)=>({x:o.x+(u.x-o.x)*q,y:o.y+(u.y-o.y)*q,h:o.h+(u.h-o.h)*q});
  const me=F.side<0?0:1;if(i===me&&(F.sw>0||F.wu>0)){const W=MFT.wind,ring=(a,rr)=>({x:m.x+rr*Math.cos(a),y:m.y+2+rr*malSq(rr)*Math.sin(a),h:o.h}),
      tan=(a,rr)=>{const x=-Math.sin(a),y=malSq(rr)*Math.cos(a),l=Math.hypot(x,y)||1;return{x:x/l,y:y/l}}; // pair 0 turns this way round
    if(F.sw>0&&F.rel){const R=F.rel,T={x:F.ax,y:F.ay+1,h:9},d=Math.hypot(T.x-R.x,T.y-R.y)||1,b=Math.min(30,d*0.6),O=o,tO=tan(a,r),
        bz=(A,B,C,D,u)=>{const v=1-u,k=[v*v*v,3*v*v*u,3*v*u*u,u*u*u];return{x:k[0]*A.x+k[1]*B.x+k[2]*C.x+k[3]*D.x,y:k[0]*A.y+k[1]*B.y+k[2]*C.y+k[3]*D.y,h:k[0]*A.h+k[1]*B.h+k[2]*C.h+k[3]*D.h}};
      if(F.sw<=0.5){const u=Math.min(1,F.sw*2),C1={x:R.x+R.tx*b,y:R.y+R.ty*b,h:R.h},C2={x:T.x-(T.x-R.x)/d*b*0.4,y:T.y-(T.y-R.y)/d*b*0.4,h:T.h+3};o=bz(R,C1,C2,T,u)} // off along its circle's path, straight on through you
      else{const u=(Math.min(1,F.sw)-0.5)*2,fx=(T.x-R.x)/d,fy=(T.y-R.y)/d,C1={x:T.x+fx*b*0.7,y:T.y+fy*b*0.7,h:T.h+4},C2={x:O.x-tO.x*b,y:O.y-tO.y*b,h:O.h};o=bz(T,C1,C2,O,u)}} // on past you, curving round, and into the ring from behind
    else if(F.wu>0){const z=F.wu,k=z*z,rr=r+W.wide*malEase(Math.min(1,z*1.6)),th=a+(F.wk||0)*k;o=ring(th,rr);o.h=h0+(8-h0)*F.drop;const t=tan(th,rr);F.rel={x:o.x,y:o.y,h:o.h,tx:t.x,ty:t.y};F.th=th}} // winding up: faster and faster round its circle
  if(p&&F.p2<MFT.turn.orbs+0.9)o=mix({x:m.x+(i===2?-1:1)*25,y:m.y+2,h:9},1-malEase((F.p2-MFT.turn.orbs-0.5)/0.5)); // born at the lower cuffs
  return o}
/* The host's turn (js/update.js, in the fight): true while he stands still for a move. */
function malThink(m,dt){const F=malF(m);
  if(F.mv){if(zoneId==='d2'){const H=MFT.home,dx=H[0]-m.x,dy=H[1]-m.y,d=Math.hypot(dx,dy),s=Math.min(d,95*dt);if(d>0.5){m.x+=dx/d*s;m.y+=dy/d*s}}return true}
  if(F.p2>=0&&F.p2<MFT.turn.end)return true; // breaking open: he stands there, and you can hit him all the while
  if(m.casting)return false;
  const two=F.p2>=0,S=two?MFT.twin:MFT.sweep,near=foeDist(m)<150;F.sc=(F.sc===undefined?S.first:F.sc)-dt;
  if(F.sc<=0&&near){F.sc=S.every;const k=two?'twin':'sweep';malStart(m,k);malTell(m,{k:k});return true}
  return false}

/* ---------- drawing ---------- */
// His picture this frame (js/render.js, before any shared attack frame).
function malrecFrame(m,moving){if(m.def.img!=='malrec')return null;const F=malF(m),n=m.nid||0;m.pfL=0;const d=m.dir<0?-1:1,
    P=victim(m)||player,fight=m.state==='chase',look=fight?Math.max(-1,Math.min(1,Math.round((P.x-m.x)/26)))*d:Math.round(Math.sin(time*0.7+n)*1.3),
    br=moving?0:Math.sin(time*2.4+n)>0.2?1:0,step=moving?1+Math.floor((m.walk||0)*4)%2:0,q=v=>Math.round(v*6)/6,u=q(F.up),L=(a,b)=>Math.round(a+(b-a)*u);
  const two=F.low>=1&&F.p2>MFT.turn.arms+0.4,tens=m.casting?1:0,sway=Math.sin(time*1.7+n)>0?1:0,up=[L(13,21)+tens,L(-24,-35)-br-tens,L(9,13)],low=F.low>0?[Math.round(9+14*q(F.low)),-13+(br?1:0),Math.round(5+6*F.low)]:null,A=[null,null,null,null];
  // Every arm for itself. k 0 / 1: his left or right as drawn. The upper pair throws and steers until he breaks open; then the lower pair does, and the upper pair holds up the candles, one hand a little higher in turn.
  const base=two?2:0,set=(k,v)=>{A[base+k]=v},P0=two?MAL_LO:MAL_UP,mine=w=>(w*d<0?0:1);
  if(two){A[0]=[19,-44+(sway?2:0)-br,11];A[1]=[19,-42-(sway?2:0)-br,11];
    const bj=malCands(m).findIndex((o,j)=>F.p2-F.bt[j]<0.75);if(bj>=0)A[mine(Math.cos(malCandA(m,F,bj)))]=[17,-49,10]} // reaching for the one whose flame he takes
  const lerpW=(a,b,z)=>a.map((v,k)=>Math.round(v+(b[k]-v)*z)),Z=z=>Math.round(Math.max(0,Math.min(1,z))*4)/4; // in quarter steps, so the arms flow without a picture per frame
  if(F.mv&&F.mv.t>malPull(F.mv)-0.12){const u=F.mv.t-malPull(F.mv);[-1,1].forEach((w,k)=>{ // steering: each arm leads its own fire, rising as it passes behind him, lowering as it comes round the front
      const z=u<0.18?1:Math.sin(F.a[0]+(k?0:Math.PI));set(mine(w),lerpW(P0.high,P0.down,Z((z+1)/2)))})}
  else if(F.mv&&two)A[2]=A[3]=P0.tuck; // drawing the fires in
  if(!F.mv&&(F.wu>0.05||F.sw>0)){const e=(m.swDur||0)-(m.swT||0),sw=m.swT>0,tw=mobT('malrec'); // winding: the arm circles with its fire (up as it passes behind him, down round the front); then it flings across at you
    set(mine(F.side),sw?lerpW(P0.high,P0.across,Z(e/tw[1])):lerpW(P0.half,lerpW(P0.high,P0.down,Z((Math.sin(F.th||0)+1)/2)),Z(F.wu*2)))}
  const eye=F.ouch>0?0.5:malBlink(m);
  return m.malP=malPic({look:look*2,ly:fight?P.y>m.y-6?1:-1:0,eye:eye,br:br,step:step,up:up,low:low,A:A})}
// Wrists [x, y, cuff length]: half raised; high and down for steering; back: held out to the side with the fire under it; across: swept
// in front of him at you; tuck: drawing the fires in.
// Owner, Dec 17 23:50: the moves were too big; these are about halfway between round 3's and round 4's.
const MAL_UP={half:[20,-38,12],high:[20,-39,11],down:[24,-27,10],back:[25,-33,11],across:[16,-28,10]},MAL_LO={half:[24,-18,11],high:[25,-22,10],down:[25,-14,8],back:[26,-17,9],across:[18,-13,8],tuck:[18,-13,8]};
// He never blinks: he just stares (owner, Dec 17 18:40). Kept as a hook in case that changes.
function malBlink(m){return 1}
// Where his Ash Bolt leaves from (js/world.js): the fire nearest you. Others: their chest.
function mobBoltFrom(m){if(m.def.img!=='malrec')return{x:m.x,y:m.y-12};const O=m.mf&&m.mf.o;if(!O||!O.length)return{x:m.x,y:m.y-28};
  const o=O.reduce((a,b)=>dist(a,player)<dist(b,player)?a:b);return{x:o.x,y:o.y-o.h}}
// Candle Wake: motes leave a fire of his for the candle, whose flame stretches and splits as the wisp tears free (js/anim.js).
const MALREC_WAKE={m0:0.26,m1:0.62,s0:0.56,s1:0.94};
function malrecWakeDraw(f){const m=f.m;if(!m||m.def.img!=='malrec')return false;const W=MALREC_WAKE,t=f.t,o=mobBoltFrom(m),X=Math.round(f.x),Y=Math.round(f.y);
  if(t>=W.m0&&t<W.m1+0.1){const u0=(t-W.m0)/(W.m1-W.m0);for(let j=0;j<3;j++){const u=u0-j*0.12;if(u<0||u>1)continue;lx.fillStyle=j%2?'#fff0b0':'#ffd070';lx.fillRect(Math.round(o.x+(f.x-o.x)*u),Math.round(o.y+(f.y-6-o.y)*u-Math.sin(u*3.1)*10),1,1)}}
  if(t>=W.s0){const q=Math.min(1,(t-W.s0)/(W.s1-W.s0)),n=Math.max(2,Math.round(2+q*6)),gap=q>0.88?1:0;
    for(let i=0;i<n+gap;i++){if(gap&&i===n-2)continue;lx.fillStyle=q>0.5&&i<n-1?'#fff6d8':(i<n/2?'#fff0b0':'#ffd070');lx.fillRect(X,Y-i,1,1);if(n>3&&i>0&&i<n-2){lx.fillStyle='#ffd070';lx.fillRect(X-1,Y-i,1,1);lx.fillRect(X+1,Y-i,1,1)}}}
  return true}
/* A fireball that flies like a meteor (owner, Dec 17: the last one was "too blobby", flames going every way; "it's moving in one
   direction, the flames will be tailing off"). What real ones do: the air it rams makes the FRONT edge the hottest and
   roundest, everything else is stripped straight back, and the tail narrows to points. So: one path, the line it just flew
   (leaning up a little when it hardly moves, as any flame does). Five flat colours, each a teardrop inside the next, all
   touching at the front. The edges are tongues that grow as they slide back and end in a sharp tip, never a wave or a blob.
   A dark cracked coal sits in the head (owner's pick, take B), lopsided and tumbling so it never looks like a second eye.
   Dec 17 evening: "a little too much like meteors ... moving a little too fast": the tail is half as long and the licks
   slower and shorter, so it reads as a ball of fire, and the fires themselves go round slower.
   R: the head's size; len: longest tail, px; lean: how fast still fire climbs, px/s; tongue: length of one lick; back: how fast licks slide back. */
const MAL_FIRE={R:5.6,len:19,lean:30,tongue:5.5,back:34,cols:['#8a1c10','#e2481a','#ff8a3c','#ffd070','#fff8de'],w:[0.7,-0.2,-1.2,-2,-2.9],l:[1,0.86,0.64,0.44,0.24]},
  MAL_COAL=[['.99..','9999.','9c999','.9c9.','.99..'],['.999.','99c9.','9999c','99c9.','.9...'],['..99.','.9999','9c99.','99c99','.99..'],['.9c9.','99999','.9c99','9999.','..99.']],
  MFG={n:128,g:new Uint8Array(128*128)}; // the little board one fire is painted on before it goes on the screen
function malFlame(m,o,h,i,small){const C=MAL_FIRE,N=MFG.n,G=MFG.g,t=Math.floor(time*18)/18+i*1.7,bk=o.y<m.y&&Math.abs(o.x-m.x)<48,hx=o.x,hy=o.y-o.h,ox=Math.round(hx)-(N>>1),oy=Math.round(hy)-(N>>1),k=small?0.55:1,now=h.length?h[h.length-1][3]:0;
  // the path behind it, a step every half pixel: [x, y, sideways x, sideways y]
  const P=[];let px=hx,py=hy,L=0;const Lm=C.len*k;for(let j=h.length-1;j>=0&&L<Lm;j--){const q=h[j],X=q[0],Y=q[1]-q[2]-(now-q[3])*C.lean,d=Math.hypot(X-px,Y-py);if(d<0.01)continue;
    const n=Math.ceil(d*2);for(let z=1;z<=n&&L<Lm;z++){L+=d/n;P.push([px+(X-px)*z/n,py+(Y-py)*z/n,-(Y-py)/d,(X-px)/d,L])}px=X;py=Y}
  let x0=N,x1=0,y0=N,y1=0;G.fill(0);const dot=(x,y,c)=>{x=Math.round(x)-ox;y=Math.round(y)-oy;if(x<0||y<0||x>=N||y>=N)return;G[y*N+x]=c;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y};
  const f=P.length?P[Math.min(6,P.length-1)]:[0,0,1,0],bx=f[3],by=-f[2]; // straight back from the head
  for(let c=0;c<5;c++){const r=(C.R+C.w[c])*k,off=(C.R+C.w[0])*k-r,Lc=L*C.l[c],cx=hx-bx*off,cy=hy-by*off; // every layer's head touches the front edge
    for(let y=-Math.ceil(r);y<=r;y++)for(let x=-Math.ceil(r);x<=r;x++)if(x*x+y*y<=r*r)dot(cx+x,cy+y,c+1);
    for(const q of P){const s=q[4];if(s>Lc)break;const u=s/Lc,base=r*Math.pow(1-u,0.85);
      for(const sd of [-1,1]){const z=(s-t*C.back)/C.tongue+(sd>0?0.5:0)+c*0.2,w=base*(s<r*0.7?1:0.5+0.62*(z-Math.floor(z)));for(let d=0;d<=w;d+=0.5)dot(q[0]+q[2]*sd*d,q[1]+q[3]*sd*d,c+1)}}}
  if(!small){const K=MAL_COAL[(Math.floor(time*7)+i)&3];K.forEach((r,y)=>[...r].forEach((c,x)=>{if(c!=='.')dot(hx+bx*0.8+x-2,hy+by*0.8+y-2,c==='c'?3:9)}))}
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;){const c=G[y*N+x];if(!c||bk&&malCovers(m,x+ox,y+oy)){x++;continue}let e=x+1;while(e<=x1&&G[y*N+e]===c&&!(bk&&malCovers(m,e+ox,y+oy)))e++;lx.fillStyle=c===9?'#2a1014':C.cols[c-1];lx.fillRect(x+ox,y+oy,e-x,1);x=e}}
// On the floor under everyone: the fires' shadows and the burnt-out candles lying there (js/render.js, with his shadow).
function malFloor(m){const F=m.mf;if(!F)return;if(F.fire>0.5&&F.o)F.o.forEach(o=>shadow(o.x,o.y,3));if(F.p2>=0)F.dr.forEach(d=>{if(d)malCandFall(d,F.t-d.t)})}
// Over the dark (js/anim.js fxDrawLit): his fires and the floating candles. Anything behind him is hidden by his body.
function malDrawLit(){mobs.forEach(m=>{if(m.dead||m.def.img!=='malrec'||!m.mf)return;const F=m.mf,T=MFT.turn,
    px=(x,y,w,h,c,back)=>{if(back){for(let i=0;i<w;i++)for(let j=0;j<h;j++)if(!malCovers(m,x+i,y+j)){lx.fillStyle=c;lx.fillRect(x+i,y+j,1,1)}}else{lx.fillStyle=c;lx.fillRect(x,y,w,h)}};
  const items=[];
  if(F.p2>=T.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)items.push({y:C.y,f:()=>{const X=Math.round(C.x),Y=Math.round(C.y-C.h),bk=C.y<m.y&&C.h<40&&Math.abs(C.x-m.x)<44,fl=Math.floor(time*7+j)%2;
      px(X-1,Y-9,3,10,'#0b0a0f',bk);px(X-2,Y,5,3,'#0b0a0f',bk);px(X,Y-8,1,8,'#e8e0c8',bk);px(X-1,Y+1,3,1,'#c9a227',bk);
      px(X,Y-11,1,2,'#ffd070',bk);px(X+(fl?0:0),Y-12-(fl||C.hot?1:0),1,1,'#fff6d8',bk);if(C.hot){px(X-1,Y-13,3,3,'#fff6d8',bk);px(X,Y-15,1,2,'#ffd070',bk)}
      if(C.v!=null)for(let q=0;q<16;q++){const z=malEase((C.v-q*0.018)/0.42);if(z>0&&z<1){const ex=m.x,ey=m.y-39,w=Math.max(1,Math.round((1-q/16)*3*(1-z*0.5)));lx.fillStyle=q<3?'#fff6d8':q<9?'#ffd070':'#ff8a3c';lx.fillRect(Math.round(X+(ex-X)*z-w/2),Math.round(Y-11+(ey-Y+11)*z-9*Math.sin(z*Math.PI)),w,w)}} // its flame drawn out in one thread, into the top of his hood
      if(F.p2>T.orbs&&F.p2<T.orbs+1)for(let q=0;q<5;q++){const z=malEase((F.p2-T.orbs-q*0.08)/0.6),tx=m.x+(j%2?25:-25);if(z>0&&z<1){lx.fillStyle=q%2?'#fff6d8':'#ff8a3c';lx.fillRect(Math.round(X+(tx-X)*z),Math.round(Y-10+(m.y-7-Y+10)*z-6*Math.sin(z*Math.PI)),2,1)}}}})}); // and into the two new fires
  if(F.fire>0.05&&F.o)F.o.forEach((o,i)=>{if(i>1&&F.p2<T.orbs+0.5)return;items.push({y:o.y,f:()=>malFlame(m,o,F.h[i],i,F.fire<0.6||i>1&&F.p2<T.orbs+0.75)})});
  items.sort((a,b)=>a.y-b.y).forEach(q=>q.f());
  if(F.lash)for(let a=0;a<8;a++){lx.fillStyle='#ffd070';lx.fillRect(Math.round(F.ax+9*Math.cos(a*0.785)),Math.round(F.ay-8+7*Math.sin(a*0.785)),1,1)}})}
// Where candlestick j is in the second half (null: still standing in its place, or burnt out). hot: burning out right now.
const malCandA=(m,F,j)=>F.t*0.6+j*2*Math.PI/Math.max(1,malCands(m).length);
function malCandAt(m,F,o,j){const T=MFT.turn,K=MFT.candles,u=(F.p2-T.lift-j*T.gap)/T.fly;if(u<=0)return null;
  const at=F.bt[j],v=at==null?-9:F.p2-at;if(v>0.55)return null; // it flares, its flame runs out of it, and it drops (malCandFall)
  const q=malEase(u),a=malCandA(m,F,j),X=o.x*T2+8,Y=o.y*T2+10,rx=m.x+K.rx*Math.cos(a),ry=m.y+K.ry*Math.sin(a),h=K.up+1.5*Math.sin(F.t*2+j);
  return{x:X+(rx-X)*q,y:Y+(ry-Y)*q,h:6+(h-6)*q+10*Math.sin(Math.PI*Math.max(0,Math.min(1,u))),hot:v>=0&&v<0.2,v:v>=0?v:null}}
// A burnt-out candle: tumbles down from over his head, bounces once and lies on the floor, dead, a thread of smoke off its wick.
function malCandFall(d,t){const H=MFT.candles.up,T0=0.42,T1=0.2,u=Math.min(1,t/T0),x=d.x0+(d.x-d.x0)*u,y=d.y0+(d.y-d.y0)*u,h=t<T0?H*(1-u*u):t<T0+T1?5*Math.sin((t-T0)/T1*Math.PI):0,X=Math.round(x),Y=Math.round(y-h),side=d.x<d.x0?-1:1,lie=t>T0||Math.floor(t*14)%2;
  if(h>2)shadow(x,y,2);
  if(lie){lx.fillStyle='#0b0a0f';lx.fillRect(X-5,Y-2,11,3);lx.fillStyle='#cfc6ae';lx.fillRect(X-4+(side>0?2:0),Y-1,7,1);lx.fillStyle='#7a5a1a';lx.fillRect(side>0?X-4:X+3,Y-2,2,3)}
  else{lx.fillStyle='#0b0a0f';lx.fillRect(X-1,Y-9,3,10);lx.fillStyle='#cfc6ae';lx.fillRect(X,Y-8,1,7);lx.fillStyle='#7a5a1a';lx.fillRect(X-1,Y-1,3,1)}
  if(t>T0&&t<T0+3&&!logMute){lx.fillStyle='#6a6470';for(let q=0;q<3;q++){const z=(t*0.9+q/3)%1;lx.globalAlpha=0.6*(1-z);lx.fillRect(X+side*5+Math.round(1.5*Math.sin(z*6+q)),Y-2-Math.round(z*11),1,1)}lx.globalAlpha=1}}
// Light from his fires and floating candles (js/malrec_entrance.js malrecEntLights).
function malLights(){const L=[];mobs.forEach(m=>{const F=m.mf;if(m.dead||m.def.img!=='malrec'||!F)return;
  if(F.o&&F.fire>0.3)F.o.forEach(o=>L.push({x:o.x,y:o.y-o.h*0.6,r:30*F.fire,w:26}));
  if(F.p2>=MFT.turn.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)L.push({x:C.x,y:C.y-C.h-8,r:C.hot?38:20,w:14})})});return L}
// He dies: what held the candles lets go, and each flies back to its own place and burns on there (the finale needs the light).
function malCandBack(f){if(f.t<0||f.z!==zoneId)return;const q=malEase(f.t/0.9),o=f.o,X=o.x*T2+8,Y=o.y*T2+13,x=Math.round(f.x+(X-f.x)*q),y=Math.round(f.y-10+(Y-f.y+10)*q-24*Math.sin(Math.PI*q));
  if(q>=1){if(o.up){malCandSet(o,false);burst(X,Y-20,'#ffd27a',5)}return}
  lx.fillStyle='#0b0a0f';lx.fillRect(x-1,y-9,3,10);lx.fillStyle='#e8e0c8';lx.fillRect(x,y-8,1,8);lx.fillStyle='#ffd070';lx.fillRect(x,y-11,1,2)}
