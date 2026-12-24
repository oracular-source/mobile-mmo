// Brother Iris's fight (Art 2, Dec 16; the puppet's looks, MALREC7): two coal orbs circle him, he shoots fire from a sleeve and sweeps the room with the orbs; at half health a second pair of sleeves rips out and the room's candles fly to him, and the same two orbs sweep faster and more often (owner, Dec 19: four orbs got messy).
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
  orbit:30,lap:2.6, // his fires at rest (owner, Dec 18: a little faster, was 3.2). orbit 30 (was 27; owner Dec 19: they clipped through his robe): at his sides, where a fire swaps from in front of him to behind, it now clears his hem (21 px) by a pixel or two
  rest:{x:0.2,r:7,cd:1.4}, // MALREC10 (owner Dec 19: "the fireballs don't do anything"): a circling fire that touches you burns, sweep or not, a bit softer than a sweep
  sweep:{pull:1.1,out:5.4,back:4.9,far:88,lap:3.4,lap2:2.7,first:8,every:17,r:10,x:0.55,cd:0.9}, // one pair: in, out across the room, back (lap2: faster on the way back)
  sweep2:{pull:0.9,out:4.0,back:3.6,far:88,lap:2.6,lap2:2.0,first:6,every:13,r:10,x:0.55,cd:0.9}, // owner, Dec 19 02:56: "the 4 balls gets messy ... let's do 2. Make it faster on the later phases": from half health the same pair sweeps the room again, quicker out and back, quicker laps, more often (was 'twin', two pairs)
  lap2p:1.6, // his fires at rest once the lower arms tear out (lap 2.6 before it; MALREC10: was 1.9, he didn't feel it)
  twin:{pull:0.9,dur:11,mid:58,amp:32,beat:5,lap:4.6,lap2:3.8,first:7,every:19}, // two pairs, opposite ways, near and far in turn
  turn:{arms:0.9,lift:1.5,gap:0.18,fly:1.6,orbs:3.3,end:5}, // breaking open at half health, seconds
  candles:{at:[0.44,0.36,0.28,0.2,0.12,0.05],order:[0,3,1,4,2,5],heal:0.025,gap:1.6,run:0.7,up:58,rx:35,ry:10}, // each burns out as his health falls to its mark, its light runs into him and heals him: the last one goes near his death, however long the fight. up, rx, ry: the ring they float in, high over his hood
  // MALREC11 draft (owner, Dec 19 16:06: "instead of attack, it's just like a flow ... spinning out and then in, across the room"):
  // the two fires breathe out across the room and back in, together, on a steady beat; the second half the same beat, quicker.
  // Melee gets the near side while they're out, ranged a breather while they're home. Ring of Fire stays as the rarer big breath.
  // Draft: only with ?malflow (or MFT.flow.on=1) until he OKs it.
  flow:{on:/[?&]malflow=0\b/.test(location.search)?0:1, // live (owner, Dec 19 16:18: "this looks good"); ?malflow=0 = the old circling
    sqF:0.85, // out on a breath the near half of the ring rounds out (0.85 of its width, was ~0.62) so it reaches a caster standing at spell range (80) in front of him as well as to the sides; the far half stays flat (the altar wall is right behind him)
    p1:{home:1.0,out:1.9,hold:2.0,back:1.9,far:84,seq:[44,64,84],lap:3.4,x:0.35,r:10,cd:1.0}, // seconds; about 7 s a breath, ~20 s for close, middle and far. Dec 19 17:38 (owner: "a teeny bit slower ... we move pretty slow"): ~20% slower round (lap 2.8 -> 3.4) and out/back (1.6 -> 1.9); the stops keep their length far 84 (+10 hit) catches a caster at spell range (80) to his sides; 84 x 0.85 = 71 (+10) in front (owner Dec 19 16:18: far enough to threaten a caster, not so far it's harmless)
    p2:{home:0.6,out:1.4,hold:1.5,back:1.4,far:84,seq:[44,64,84],lap:2.7,x:0.35,r:10,cd:1.0}, // about 4.9 s a breath (lap 2.2 -> 2.7, out/back 1.2 -> 1.4)
    every:[22,16]}, // the big Ring of Fire breath: first half / second half
  steer:0, // MALREC10: his swing no longer steers a circling fire onto you (the shot from his cuff is the attack now, and circling fires burn on their own)
  wind:{w:0.75}, // the throw: how wide (radians round his circle) the bulge out to you is
  home:[272,99]}; // the middle of the sanctum: he glides there for the sweep, so it fits the room
const MAL_PAIR2=0; // a second pair of orbs from the lower cuffs at half health (the candle fire flying into them): off since Dec 19 (owner: two orbs only)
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
  log(k==='twin'?'All four fires tear loose from Brother Iris, two one way and two the other!':'Brother Iris draws his fires in, then flings them out across the room. Walk between them!','#ffb060')}
// Candlestick j burns out: every phone shows it, the host heals him once its light has reached him (malClock).
function malBurn(m,F,j){if(F.bt[j]==null){F.bt[j]=F.p2;if(!logMute)sfxMove('candle_wake',m)}}
function castPlay2(m){if(!logMute)sfxMove('ash_bolt',m,0.7)}
/* Every tick, before anything can stop him (js/update.js): clocks, fires, candles, and this phone's own player. */
function malClock(m,dt){
  if(!m.mf&&!m.malIn){m.malIn=1;malReset(m)} // a fresh Malrec: every candlestick back on its spot
  const calm=m.state!=='chase'&&m.state!=='drift';
  if(m.mf&&calm&&!m.ent&&m.hp>=m.maxhp*0.99&&(m.mf.p2>=0||m.mf.mv))malReset(m); // the fight was lost: back to how it was
  const F=malF(m),held=m.stun>0||m.mez>0||m.fear>0,EP=MALREC_ENTRANCE.pose;F.t+=dt;malWarm(F);F.cd-=dt;F.ouch=Math.max(-0.5,(F.ouch||0)-dt);if(m.hp<F.hp0&&F.ouch<=-0.5)F.ouch=0.14;F.hp0=m.hp; // every hit makes him wince, so you can see it lands (also while he breaks open)
  
  F.fire+=((m.ent?m.ent.st==='rise'?malEase((m.ent.t-EP.fire[0])/(EP.fire[1]-EP.fire[0])):0:1)-F.fire)*Math.min(1,dt*8);
  if((held||calm)&&F.mv&&!m.mirror){F.mv=null;malTell(m,{k:'stop'});if(held)floatText(m.x,m.y-46,'his fires falter','#cfc8b2')}
  // ---- half health: he breaks open ----
  if(F.p2<0&&!calm&&!m.ent&&m.hp<=m.maxhp*0.5){F.p2=0;F.mv=null;m.casting=null;F.sc=MFT.sweep2.first;if(m.mirror&&F.t<1)MFT.candles.at.forEach((h,k)=>{if(m.hp<m.maxhp*h)F.bt[MFT.candles.order[k]]=-9}); // joined late: those are out already
    
    log('Cloth tears. A second pair of arms claws its way out of Brother Iris\'s robe!','#ff8a5a');shake(3,0.6);if(!logMute)sfxMove('dead_rise',m,0.8)}
  if(F.p2>=0){const was=F.p2,T=MFT.turn,C=malCands(m);F.p2+=dt;
    if(was<T.arms&&F.p2>=T.arms){if(F.o&&!logMute)F.o.forEach(o=>burst(o.x,o.y-o.h,'#ffd070',8)); // the fires flare as they speed up (MALREC10)
      for(let i=0;i<14&&!logMute;i++)parts.push({x:m.x+(i%2?1:-1)*fr(9,14),y:m.y-fr(12,20),vx:(i%2?1:-1)*fr(12,38),vy:-fr(8,34),t:0,life:fr(0.4,0.9),col:['#2a1d22','#43303a','#ff8a3c','#ffd070'][i%4]});shake(3,0.3)}
    C.forEach((o,j)=>{if(!o.up&&F.p2>=T.lift+j*T.gap){malCandSet(o,true);if(j%3===0&&!logMute)sfxMove('candle_wake',{x:o.x*T2+8,y:o.y*T2})}});
    
    const H=MFT.candles;if(!m.mirror&&!calm&&F.p2>T.orbs+1){const k=C.findIndex((o,i)=>F.bt[H.order[i]]==null);if(k>=0&&m.hp<=m.maxhp*H.at[k]&&F.p2-(F.bl||0)>=H.gap){F.bl=F.p2;malBurn(m,F,H.order[k]);malTell(m,{k:'burn',a:H.order[k]})}}
    if(!m.mirror)C.forEach((o,j)=>{const at=F.bt[j]+H.run;if(was<at&&F.p2>=at){const n=Math.round(m.maxhp*H.heal);m.hp=Math.min(m.maxhp,m.hp+n);floatText(m.x,m.y-44,'+'+n,'#ffd27a');log('A candle gutters out, and its light runs into Brother Iris. He heals for '+n+'.','#ffd27a')}})}
  // ---- arms ----
  const pray=m.ent&&m.ent.st==='pray',wantUp=pray?0:m.ent?malEase((m.ent.t-EP.arms[0])/(EP.arms[1]-EP.arms[0])):F.mv&&F.mv.t<malPull(F.mv)?1-malEase(F.mv.t/0.4):1;
  F.up+=(wantUp-F.up)*Math.min(1,dt*14);F.low=F.p2<0?0:F.p2<MFT.turn.arms?0.06*(F.p2>0.3?1:0):Math.min(1,malEase((F.p2-MFT.turn.arms)/0.25));
  // ---- the fires ----
  let r0=MFT.orbit,r1=31,lap=F.p2>=MFT.turn.arms?MFT.lap+(MFT.lap2p-MFT.lap)*malEase((F.p2-MFT.turn.arms)/0.5):MFT.lap,low=0;const mv=F.mv; // the ring speeds up as the arms tear out
  if(mv){mv.t+=dt;const P=malPull(mv),u=mv.t-P,S0=MFT[mv.k],half=mv.k!=='twin'?S0.out:S0.dur*0.5;lap=u<0?1.5:S0.lap+(S0.lap2-S0.lap)*malEase((u-half)/0.8);F.lapN=lap;
    if(mv.k!=='twin'){const S=MFT[mv.k];const o0=MFT.orbit;r0=u<0?o0:u<S.out?o0+(S.far-o0)*malEase(u/S.out):S.far-(S.far-o0)*malEase((u-S.out)/S.back); /* never pulled in inside his robe (it read as the fire going through him) */low=u<0?0:malEase(u/1.2)*malEase((S.out+S.back-u)/1);if(u>S.out+S.back)F.mv=null}
    else{const S=MFT.twin,k=malEase(u/1.2)*malEase((S.dur-u)/1.2),w=Math.sin(2*Math.PI*u/S.beat);r0=u<0?27-8*malEase(mv.t/P):27-8*(1-malEase(u/0.4))+(S.mid-27+S.amp*w)*k;r1=u<0?31-12*malEase(mv.t/P):31-12*(1-malEase(u/0.4))+(S.mid-31-S.amp*w)*k;low=k;if(u>S.dur)F.mv=null}}
  else if(held)lap=9;
  else if(MFT.flow.on&&!m.ent&&!calm&&!(F.p2>=0&&F.p2<MFT.turn.end)){const B=F.p2>=0?MFT.flow.p2:MFT.flow.p1,L=B.home+B.out+B.hold+B.back,u=(F.fl=((F.fl||0)+dt))%L,o0=MFT.orbit,far=B.seq[Math.floor(F.fl/L)%B.seq.length]; // close, middle, far in turn, holding at each (owner Dec 19 16:40: "close, middle, far ... I want them to have to move"; one distance only let you sit in the middle)
    const k=u<B.home?0:u<B.home+B.out?malEase((u-B.home)/B.out):u<B.home+B.out+B.hold?1:1-malEase((u-B.home-B.out-B.hold)/B.back);
    r0=o0+(far-o0)*k;r1=r0;low=Math.min(1,k*1.4);lap=lap+(B.lap-lap)*k;F.flk=k} // both fires together; a little slower round when far out, so they can be dodged
  F.r[0]+=(r0-F.r[0])*(mv?1:Math.min(1,dt*5));F.r[1]+=(r1-F.r[1])*(mv?1:Math.min(1,dt*5));F.drop=low;F.a[0]+=2*Math.PI/lap*dt;F.a[1]-=2*Math.PI/lap*dt;
  // the throw, round 6 (owner, Dec 18 00:25: "as they are going round him, he directs them to you and they hit you and keep
  // moving around him in a circle ... more natural with flow"). The fire never leaves its circle. He picks whichever of his
  // two fires will come round to you soonest, nudges its speed so it passes your side of him right as the hit lands, and as
  // it passes, its circle bulges out through you and straight back in: one smooth swing on its way round.
  const tw=mobT('malrec'),e=(m.swDur||0)-(m.swT||0),sw=m.swT>0,wi=!mv&&m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting,P2=2*Math.PI;
  if(!F.off)F.off=[0,0,0,0];
  if(wi||sw){F.ax=m.aimX;F.ay=m.aimY}
  const R=wi?m.atk+tw[1]:sw&&e<tw[1]?tw[1]-e:0,w=2*Math.PI/lap; // R: seconds until the hit lands
  if(R>0&&MFT.steer){const dx=F.ax-m.x,dy=F.ay-m.y-2;let rt=Math.hypot(dx,dy);for(let k=0;k<2;k++)rt=Math.hypot(dx,dy/malSq(rt)); // how far out the circle must reach
    const tp=Math.atan2(dy/malSq(rt),dx),lo=-0.6*w*R,wrap=x=>{x=((x-lo)%P2+P2)%P2+lo;return x},err=j=>{const sg=j?-1:1;return sg*(tp-(malAng(F,j)+sg*w*R))}; // err: extra turn fire j needs, in its own direction
    if(wi&&!F.wi){const c=[0,1].map(j=>{const x=wrap(err(j));return x<0?-2*x:x});F.me=c[0]<=c[1]?0:1;F.side=F.me?1:-1;F.ek=wrap(err(F.me))}
    let x=err(F.me);x+=P2*Math.round((F.ek-x)/P2);F.ek=x; // keep following you if you move, without jumping a lap
    F.off[F.me]+=(F.me?-1:1)*x*Math.min(1,dt/Math.max(0.06,R));F.rt=rt;F.tp=tp}
  else F.off.forEach((o,j)=>{const n=Math.round(o/P2)*P2;F.off[j]+=(n-o)*Math.min(1,dt*0.8)}); // afterwards it drifts back into step with its twin
  F.wi=wi||sw;F.wu=wi?Math.min(1,(F.wu||0)+dt/0.35):sw?1:Math.max(0,(F.wu||0)-dt/((tw[2]+tw[3])||0.3)); // how far the bulge is open
  if(F.swOn&&!sw)F.lk=0;F.swOn=sw;F.lk=sw?1:0;
  F.lash=sw&&e>=tw[1]&&e<tw[1]+tw[2];if(F.lash&&!F.hitB){F.hitB=1;burst(F.ax,F.ay-8,'#ffd27a',6)}else if(!F.lash)F.hitB=0;
  F.sw=sw?e<tw[1]?0.5*Math.pow(e/tw[1],0.85):e<tw[1]+tw[2]?0.5+0.06*(e-tw[1])/tw[2]:0.56+0.44*malEase((e-tw[1]-tw[2])/tw[3]):0; // 0 to 0.5 out to you, 0.5 to 1 on round and back into the ring
  const n=2;F.o=[];for(let i=0;i<n;i++)F.o.push(malOrb(m,F,i));
  if(!logMute)F.o.forEach((o,i)=>{const h=F.h[i];h.push([o.x,o.y,o.h,F.t]);while(h.length&&F.t-h[0][3]>0.45)h.shift();}); // where each has been (the puppet's coal orbs shed no sparks: the approved look, round 6)
  if(F.p2>=0)malCands(m).forEach((c,j)=>{if(F.dr[j]||!(F.p2-F.bt[j]>0.55))return;const a=malCandA(m,F,j),w=1.25+0.1*(j%3);F.dr[j]={t:F.t,j:j,x0:m.x+MFT.candles.rx*Math.cos(a),y0:m.y+MFT.candles.ry*Math.sin(a),x:m.x+44*w*Math.cos(a),y:m.y+16+20*Math.sin(a)}}); // burnt out: it drops
  // you: only a fire that is out on its sweep burns (the calm ones are just his)
  // you: a fire burns whoever it touches, sweeping or circling (MALREC10; before, only a sweep's did). Not while he rises or hangs held.
  const out=mv&&mv.t>malPull(mv),fo=!out&&MFT.flow.on&&(F.flk||0)>0.25,H=out?MFT.sweep:fo?(F.p2>=0?MFT.flow.p2:MFT.flow.p1):MFT.rest; // out on a breath: a sweep-like burn
  if(!m.ent&&!calm&&F.fire>0.9&&F.cd<=0&&!player.dead&&F.o.some(o=>Math.hypot(player.x-o.x,player.y-o.y)<H.r)){F.cd=H.cd;burst(player.x,player.y-8,'#ff8a3c',10);mobSpellHit(m,(8+2*m.lv)*H.x,out?'Ring of Fire':'Circling fire','#ff8a3c')}
  malBoltsRun(m,F,dt)}
// His Ash Bolt as a thrown fireball (MALREC10, owner Dec 19: "a cast, a spell, so he can do damage from far away"): when the cast
// bar fills, the shot of his attack leaves the tipped cuff and flies at you, turning after you; it lands (land()) when it reaches you.
// Before it was a thin line that hit at once and didn't read. land: the hit, run only on the phone that cast it.
const MBOLT={spd:150,max:1.2};
function malFling(m,foe,land){const F=malF(m),o=mobBoltFrom(m);(F.bolts||(F.bolts=[])).push({x:o.x,y:o.y,foe:foe,t:0,land:land});if(!logMute)sfxMove('ash_bolt',m,0.5)}
function malBoltsRun(m,F,dt){if(!F.bolts)return;F.bolts=F.bolts.filter(b=>{const f=b.foe,tx=f.x,ty=f.y-8,dx=tx-b.x,dy=ty-b.y,d=Math.hypot(dx,dy),st=MBOLT.spd*dt;b.t+=dt;b.a=Math.atan2(dy,dx);
  if(d<=st+2||b.t>MBOLT.max||m.dead){if(b.land)b.land();return false}b.x+=dx/d*st;b.y+=dy/d*st;return true})}
const T2=16,malPull=mv=>MFT[mv.k].pull;
// Where fire i is now: 0 and 1 are the first pair, 2 and 3 the second, turning the other way and lower.
function malAng(F,i){const p=i>>1;return(i&1?Math.PI-F.a[p]:F.a[p])+(F.off?F.off[i]:0)} // the two fires of a pair go round opposite ways
// The puppet (MALREC7): every orb rides one low ring round his hem (h 9: the draft's ring, under the lower bells; it never
// bulges out at you any more: his basic attack is a fireball from a sleeve). The first two drop out of his top cuffs as his
// fires catch in the entrance; the half-health pair drop out of the lower cuffs. Positions only matter to the game during
// a sweep (the hit test), where none of this applies.
function malOrb(m,F,i){const p=i>>1,a=malAng(F,i),r=F.r[p],h0=9,sn=Math.sin(a);let sq=malSq(r);if(MFT.flow.on&&!F.mv&&sn>0)sq+=(MFT.flow.sqF-sq)*(F.flk||0); // the flow's near half reaches casters in front of him (MALREC11)
  let o={x:m.x+r*Math.cos(a),y:m.y+2+r*sq*sn,h:h0+(8-h0)*F.drop};
  const mix=(u,q)=>({x:o.x+(u.x-o.x)*q,y:o.y+(u.y-o.y)*q,h:o.h+(u.h-o.h)*q}),cuff=(P,s)=>({x:m.x+s*P[0],y:m.y+2,h:2-P[1]}),sd=i&1?1:-1;
  if(!p&&m.ent&&F.fire<0.999)o=mix(cuff(MALREC8.pts.top,sd),1-F.fire); // out of the top cuffs
  if(p&&F.p2<MFT.turn.orbs+0.95)o=mix(cuff(MALREC8.pts.low,sd),1-malEase((F.p2-MFT.turn.orbs-0.5)/0.45)); // out of the lower cuffs
  return o}
/* The host's turn (js/update.js, in the fight): true while he stands still for a move. */
function malThink(m,dt){const F=malF(m);
  if(F.mv){if(zoneId==='d2'){const H=MFT.home,dx=H[0]-m.x,dy=H[1]-m.y,d=Math.hypot(dx,dy),s=Math.min(d,95*dt);if(d>0.5){m.x+=dx/d*s;m.y+=dy/d*s}}return true}
  if(F.p2>=0&&F.p2<MFT.turn.end)return true; // breaking open: he stands there, and you can hit him all the while
  if(m.casting)return false;
  const two=F.p2>=0,S=two?MFT.sweep2:MFT.sweep,near=foeDist(m)<150,FL=MFT.flow.on;F.sc=(F.sc===undefined?S.first:F.sc)-dt;
  if(F.sc<=0&&near&&!(FL&&(F.flk||0)>0.02)){F.sc=FL?MFT.flow.every[two?1:0]:S.every;F.fl=0; // with the flow: only from home, and the breaths start over after it
  const k=two?'sweep2':'sweep';malStart(m,k);malTell(m,{k:k});return true}
  return false}

/* ---------- drawing ---------- */
/* His picture this frame (js/render.js, before any shared attack frame): the puppet's pictures (js/malrec.js, MALREC7).
   Which one, looks only (every rule and timing is the fight's above):
   - breaking open at half health: the threads strain, the lower sleeves rip out, later the new orbs drop out of them;
   - stunned or mezzed: he hangs still;
   - a spell (Ash Bolt, Rite of Mending): the cuff on his target's side tips at them and fire gathers in its mouth;
   - his attack: the same cuff gathers fire over the wind-up, the shot leaves on the swing (malShotAt) and the cuff recoils;
   - Ring of Fire / Four Fires: the spin poses, threads taut, cuffs lifting and swaying with the ring;
   - otherwise his hover (moving too: he glides). Two sleeves, four once they have ripped out.
   The eye follows whoever he fights and never squints (owner, Dec 18). */
function malLook(m,P){const n=m.nid||0;return m.state==='chase'?Math.max(-2,Math.min(2,Math.round((P.x-m.x)/13))):Math.round(Math.sin(time*0.7+n)*1.3)}
function malrecFrame(m,moving){if(m.def.img!=='malrec')return null;const F=malF(m),n=m.nid||0,T=MFT.turn;m.pfL=0;
  const P=victim(m)||player,look=malLook(m,P),four=F.p2>=T.arms+0.32,S=four?'4':'2',tw=mobT('malrec'),
    sw=m.swT>0,wi=!F.mv&&m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting;
  let k='idle'+S,i=Math.floor((time+n*0.37)/0.11)%12;
  if(!wi&&!sw)F.csOn=0;
  if(F.p2>=0&&F.p2<T.arms+0.32){ // (the lower cuffs no longer drop a second pair of orbs: owner, Dec 19)
    const u=F.p2;
    if(u<T.arms){k='strain';i=u<0.27?Math.floor(u/0.09):1+Math.floor((u-0.27)/0.09)%2}
    else if(u<T.arms+0.32){k='rip';i=Math.floor((u-T.arms)/0.08)}
    else{k='emerge';i=u<T.orbs+0.5?Math.floor((u-T.orbs-0.2)/0.1):3+Math.floor((u-T.orbs-0.5)/0.09)}}
  else if(m.stun>0||m.mez>0)i=0;
  else if(m.casting){const c=m.casting,f=c.foe||P;F.cs=f.x<m.x?'L':'R';k='cast'+S+F.cs;i=Math.min(5,Math.floor(6*(c.t||0)/(c.dur||1)))}
  else if(wi||sw){if(!F.csOn){F.csOn=1;F.cs=(F.ax!==undefined?F.ax:m.aimX)<m.x?'L':'R'}k='cast'+S+F.cs;const e=(m.swDur||0)-(m.swT||0);
    i=wi?Math.min(5,Math.floor(6*(tw[0]-m.atk)/tw[0])):e<tw[1]?6+Math.floor(4*e/tw[1]):10+Math.floor(2*(e-tw[1])/((tw[2]+tw[3])||0.3))}
  else if(F.mv&&F.drop>=0.25){const L=F.drop<0.75?1:2,c=1.5*(L/2)*Math.cos(F.a[0]),s=Math.sign(c)*Math.round(Math.abs(c)),j=MALREC8.spin.findIndex(q=>q[0]===L&&q[2]===s);if(j>=0){k='spin'+S;i=j}}
  return malSet(m,malPose(k,i,look))}
// The shot of his attack (the draft's cast): it leaves the tipped cuff's mouth as the swing starts and lands on the hit, speeding
// up as it goes. Drawn only (the hit itself is the swing's, as before). Null when no shot is flying.
function malShotAt(m){const F=m.mf,tw=mobT('malrec');if(!F||!(m.swT>0)||!F.cs||F.ax===undefined)return null;const e=(m.swDur||0)-m.swT;if(e>=tw[1])return null;
  const pt=MALREC8.pts[F.cs],x0=m.x+pt[0],y0=m.y+pt[1],x1=F.ax,y1=F.ay-8,u=Math.pow(Math.max(0,e)/tw[1],1.4);
  return{x:x0+(x1-x0)*u,y:y0+(y1-y0)*u,a:Math.atan2(y1-y0,x1-x0)}}
// Where his Ash Bolt leaves from (js/world.js): the mouth of the cuff he tipped at you (the puppet, MALREC7). Others: their chest.
function mobBoltFrom(m){const A=typeof DIR_IMG!=='undefined'&&DIR_IMG[m.def.img],h=A&&A.ho&&m._nsv&&A.ho[m._nsv.d8];if(h)return{x:m.x+h[0],y:m.y+h[1]}; // the ashcaller: from his hand, the way he faces (ASH9)
  if(m.def.img!=='malrec')return{x:m.x,y:m.y-12};const F=m.mf,s=F&&F.cs||(player.x<m.x?'L':'R'),pt=MALREC8.pts[s];return{x:m.x+pt[0],y:m.y+pt[1]}}
// Candle Wake: motes leave a fire of his for the candle, whose flame stretches and splits as the wisp tears free (js/anim.js).
const MALREC_WAKE={m0:0.26,m1:0.62,s0:0.56,s1:0.94};
function malrecWakeDraw(f){const m=f.m;if(!m||m.def.img!=='malrec')return false;const W=MALREC_WAKE,t=f.t,o=mobBoltFrom(m),X=Math.round(f.x),Y=Math.round(f.y);
  if(t>=W.m0&&t<W.m1+0.1){const u0=(t-W.m0)/(W.m1-W.m0);for(let j=0;j<3;j++){const u=u0-j*0.12;if(u<0||u>1)continue;lx.fillStyle=j%2?'#fff0b0':'#ffd070';lx.fillRect(Math.round(o.x+(f.x-o.x)*u),Math.round(o.y+(f.y-6-o.y)*u-Math.sin(u*3.1)*10),1,1)}}
  if(t>=W.s0){const q=Math.min(1,(t-W.s0)/(W.s1-W.s0)),n=Math.max(2,Math.round(2+q*6)),gap=q>0.88?1:0;
    for(let i=0;i<n+gap;i++){if(gap&&i===n-2)continue;lx.fillStyle=q>0.5&&i<n-1?'#fff6d8':(i<n/2?'#fff0b0':'#ffd070');lx.fillRect(X,Y-i,1,1);if(n>3&&i>0&&i<n-2){lx.fillStyle='#ffd070';lx.fillRect(X-1,Y-i,1,1);lx.fillRect(X+1,Y-i,1,1)}}}
  return true}
// On the floor under everyone: the fires' shadows and the burnt-out candles lying there (js/render.js, with his shadow).
function malFloor(m){const F=m.mf;if(!F)return;if(F.fire>0.5&&F.o)F.o.forEach(o=>shadow(o.x,o.y,3));if(F.p2>=0)F.dr.forEach(d=>{if(d)malCandFall(d,F.t-d.t)})}
// Over the dark (js/anim.js fxDrawLit): his fires and the floating candles. Anything behind him is hidden by his body.
function malDrawLit(){mobs.forEach(m=>{if(m.dead||m.def.img!=='malrec'||!m.mf)return;const F=m.mf,T=MFT.turn,
    px=(x,y,w,h,c,back)=>{if(back){for(let i=0;i<w;i++)for(let j=0;j<h;j++)if(!malCovers(m,x+i,y+j)){lx.fillStyle=c;lx.fillRect(x+i,y+j,1,1)}}else{lx.fillStyle=c;lx.fillRect(x,y,w,h)}};
  const items=[];
  if(F.p2>=T.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)items.push({y:C.y,f:()=>{const X=Math.round(C.x),Y=Math.round(C.y-C.h),bk=C.y<m.y&&C.h<40&&Math.abs(C.x-m.x)<44,fl=Math.floor(time*7+j)%2;
      if(malCandNew())malCandPic('up',X,Y,0,bk&&((x,y)=>malCovers(m,x,y)));else{px(X-1,Y-9,3,10,'#0b0a0f',bk);px(X-2,Y,5,3,'#0b0a0f',bk);px(X,Y-8,1,8,'#e8e0c8',bk);px(X-1,Y+1,3,1,'#c9a227',bk)}
      px(X,Y-11,1,2,'#ffd070',bk);px(X+(fl?0:0),Y-12-(fl||C.hot?1:0),1,1,'#fff6d8',bk);if(C.hot){px(X-1,Y-13,3,3,'#fff6d8',bk);px(X,Y-15,1,2,'#ffd070',bk)}
      if(C.v!=null)for(let q=0;q<16;q++){const z=malEase((C.v-q*0.018)/0.42);if(z>0&&z<1){const ex=m.x,ey=m.y-39,w=Math.max(1,Math.round((1-q/16)*3*(1-z*0.5)));lx.fillStyle=q<3?'#fff6d8':q<9?'#ffd070':'#ff8a3c';lx.fillRect(Math.round(X+(ex-X)*z-w/2),Math.round(Y-11+(ey-Y+11)*z-9*Math.sin(z*Math.PI)),w,w)}} // its flame drawn out in one thread, into the top of his hood
      if(MAL_PAIR2&&F.p2>T.orbs&&F.p2<T.orbs+1)for(let q=0;q<5;q++){const z=malEase((F.p2-T.orbs-q*0.08)/0.6),tx=m.x+(j%2?25:-25);if(z>0&&z<1){lx.fillStyle=q%2?'#fff6d8':'#ff8a3c';lx.fillRect(Math.round(X+(tx-X)*z),Math.round(Y-10+(m.y-7-Y+10)*z-6*Math.sin(z*Math.PI)),2,1)}}}})}); // and into the two new fires
  // the coal orbs (pictures, js/malrec.js): full size, or growing as they drop out of a cuff; one behind him is hidden by his body
  if(F.fire>0.05&&F.o)F.o.forEach((o,i)=>{if(i>1&&F.p2<T.orbs+0.5)return;const rad=i<2?(m.ent&&F.fire<0.999?Math.round(3+4*F.fire):7):Math.round(3+4*malEase((F.p2-T.orbs-0.5)/0.45)),
    bk=o.y<m.y+2&&Math.abs(o.x-m.x)<48; /* behind = the back half of his ring (its middle is m.y+2), so the swap happens at his sides, clear of the robe */items.push({y:o.y,f:()=>malPaintIm(m,malOrbIm(rad,Math.floor(time*9)+i*21),o.x,o.y-o.h,bk)})});
  (F.bolts||[]).forEach(b=>items.push({y:9e9,f:()=>malPaintIm(m,malShotIm(b.a||0,Math.floor(time*14)),b.x,b.y,false)})); // his thrown Ash Bolts
  const sh=malShotAt(m);if(sh)items.push({y:9e9,f:()=>malPaintIm(m,malShotIm(sh.a,Math.floor(time*14)),sh.x,sh.y,false)}); // his attack's fireball, over everything
  items.sort((a,b)=>a.y-b.y).forEach(q=>q.f());
  if(F.lash)for(let a=0;a<8;a++){lx.fillStyle='#ffd070';lx.fillRect(Math.round(F.ax+9*Math.cos(a*0.785)),Math.round(F.ay-8+7*Math.sin(a*0.785)),1,1)}})}
// D1PASS (?d1props=1): the same candles as pictures (js/data/d1p_walls.js): 'up' floating on its pan, 'dead' on the floor. back: hidden behind him.
const malCandNew=()=>D1PROPS_ON&&!!D1SET.cstick_up;
function malCandPic(k,X,Y,flip,back){const t=D1SET['cstick_'+k];t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++){if(r[x]==='.')continue;const px=flip?X-t.ox-x:X+t.ox+x,py=Y+t.oy+y;if(back&&back(px,py))continue;lx.fillStyle=t.pal[r[x]];lx.fillRect(px,py,1,1)}})}
// Where candlestick j is in the second half (null: still standing in its place, or burnt out). hot: burning out right now.
const malCandA=(m,F,j)=>F.t*0.6+j*2*Math.PI/Math.max(1,malCands(m).length);
function malCandAt(m,F,o,j){const T=MFT.turn,K=MFT.candles,u=(F.p2-T.lift-j*T.gap)/T.fly;if(u<=0)return null;
  const at=F.bt[j],v=at==null?-9:F.p2-at;if(v>0.55)return null; // it flares, its flame runs out of it, and it drops (malCandFall)
  const q=malEase(u),a=malCandA(m,F,j),X=o.x*T2+8,Y=o.y*T2+10,rx=m.x+K.rx*Math.cos(a),ry=m.y+K.ry*Math.sin(a),h=K.up+1.5*Math.sin(F.t*2+j);
  return{x:X+(rx-X)*q,y:Y+(ry-Y)*q,h:6+(h-6)*q+10*Math.sin(Math.PI*Math.max(0,Math.min(1,u))),hot:v>=0&&v<0.2,v:v>=0?v:null}}
// A burnt-out candle: tumbles down from over his head, bounces once and lies on the floor, dead, a thread of smoke off its wick.
function malCandFall(d,t){const H=MFT.candles.up,T0=0.42,T1=0.2,u=Math.min(1,t/T0),x=d.x0+(d.x-d.x0)*u,y=d.y0+(d.y-d.y0)*u,h=t<T0?H*(1-u*u):t<T0+T1?5*Math.sin((t-T0)/T1*Math.PI):0,X=Math.round(x),Y=Math.round(y-h),side=d.x<d.x0?-1:1,lie=t>T0||Math.floor(t*14)%2;
  if(h>2)shadow(x,y,2);
  if(malCandNew())malCandPic(lie?'dead':'up',X,Y,lie&&side<0);
  else if(lie){lx.fillStyle='#0b0a0f';lx.fillRect(X-5,Y-2,11,3);lx.fillStyle='#cfc6ae';lx.fillRect(X-4+(side>0?2:0),Y-1,7,1);lx.fillStyle='#7a5a1a';lx.fillRect(side>0?X-4:X+3,Y-2,2,3)}
  else{lx.fillStyle='#0b0a0f';lx.fillRect(X-1,Y-9,3,10);lx.fillStyle='#cfc6ae';lx.fillRect(X,Y-8,1,7);lx.fillStyle='#7a5a1a';lx.fillRect(X-1,Y-1,3,1)}
  if(t>T0&&t<T0+3&&!logMute){lx.fillStyle='#6a6470';for(let q=0;q<3;q++){const z=(t*0.9+q/3)%1;lx.globalAlpha=0.6*(1-z);lx.fillRect(X+side*5+Math.round(1.5*Math.sin(z*6+q)),Y-2-Math.round(z*11),1,1)}lx.globalAlpha=1}}
// Light from his fires and floating candles (js/malrec_entrance.js malrecEntLights).
function malLights(){const L=[];mobs.forEach(m=>{const F=m.mf;if(m.dead||m.def.img!=='malrec'||!F)return;
  if(F.o&&F.fire>0.3)F.o.forEach(o=>L.push({x:o.x,y:o.y-o.h*0.6,r:30*F.fire,w:26}));const sh=malShotAt(m);if(sh)L.push({x:sh.x,y:sh.y,r:22,w:20});
  if(F.p2>=MFT.turn.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)L.push({x:C.x,y:C.y-C.h-8,r:C.hot?38:20,w:14})})});return L}
// He dies: what held the candles lets go, and each flies back to its own place and burns on there (the finale needs the light).
function malCandBack(f){if(f.t<0||f.z!==zoneId)return;const q=malEase(f.t/0.9),o=f.o,X=o.x*T2+8,Y=o.y*T2+13,x=Math.round(f.x+(X-f.x)*q),y=Math.round(f.y-10+(Y-f.y+10)*q-24*Math.sin(Math.PI*q));
  if(q>=1){if(o.up){malCandSet(o,false);burst(X,Y-20,'#ffd27a',5)}return}
  if(malCandNew())malCandPic('up',x,y);else{lx.fillStyle='#0b0a0f';lx.fillRect(x-1,y-9,3,10);lx.fillStyle='#e8e0c8';lx.fillRect(x,y-8,1,8)}lx.fillStyle='#ffd070';lx.fillRect(x,y-11,1,2)}
