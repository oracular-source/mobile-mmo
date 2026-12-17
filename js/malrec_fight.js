// Brother Malrec's fight (Art 2, Dec 16): two fires circle him, he snaps one at you and sweeps the room with them; at half health a second pair of arms tears out, the room's candles fly to him, and he adds two fires and a burning gaze.
'use strict';
/* Owner, Dec 16: "It breaks into 4, and then ... it creates 2 more orbs. Maybe he takes the fire from the candles"; single
   candlesticks "floating around him"; the sweep "needs to go faster ... too close, too far, alternating"; below half "he
   starts zapping you with his eye"; candles burn down and heal him a little now and then.
   How it runs. m.mf is his fight clock, kept by malClock every tick on every phone (solo, host and guests' copies), so the
   fires, arms and candles look the same everywhere; every phone checks only its own player against them. The host alone
   decides when a move starts (malThink) and tells the others (netZone 'mz'). The second half needs no message: it starts on
   each phone when his health there passes half, and the candles burn down by that clock.
   Ground spots: a fire has a floor spot (x, y) and a height h; you are hit by where it is on the floor. */
const MFT={ // light balance by feel (owner: "you do a light balance"); his damage numbers are x (8 + 2 x level)
  orbit:27,lap:3.2, // his fires at rest
  sweep:{pull:1.1,out:3.2,far:88,lap:2.8,first:8,every:17,r:10,x:0.55,cd:0.9}, // one pair: in, out across the room, back
  twin:{pull:0.9,dur:11,mid:58,amp:32,beat:5,lap:4,first:7,every:19}, // two pairs, opposite ways, near and far in turn
  turn:{arms:0.9,lift:1.5,gap:0.18,fly:1.6,orbs:3.3,end:5}, // breaking open at half health, seconds
  candles:{first:13,every:8,heal:0.025}, // one burns out and heals him
  gaze:{aim:0.8,lock:0.55,beam:0.4,after:0.35,first:1.5,every:8,len:170,half:7,x:1}, // the eye
  home:[272,99]}; // the middle of the sanctum: he glides there for the sweep, so it fits the room
const malSq=r=>0.3+0.32*malEase((r-27)/40);
function malF(m){return m.mf||(m.mf={t:0,a:[0,0.8],r:[MFT.orbit,31],fire:1,up:1,low:0,h:[[],[],[],[]],p2:-1,mv:null,gz:null,cd:0,side:1,bell:0})}
// The candlesticks of his room (js/area.js 'candlestand'), in the order they fly.
function malCands(m){const A=curArea();return A&&A.id==='dungeon1_f2'?A._malC||(A._malC=A.objs.filter(o=>o.kind==='candlestand')):[]}
function malCandSet(o,up){if(!!o.up===up)return;o.up=up;const A=curArea();A.flames.forEach(f=>{if(f.cand===o)f.hid=up?1:0})}
function malReset(m){malCands(m).forEach(o=>malCandSet(o,false));m.mf=null}
// Which player a gaze is on, on this phone (g: their id, or null alone).
function malWho(g){return g==null||net.state!=='on'||g===(net.role==='host'?'h':net.myId)?player:peers.get(g)||player}
function malTell(m,d){if(net.state==='on'&&net.role==='host')netZone(Object.assign({t:'mz',i:m.nid},d))}
// A move starts (the host's think, or its message on a guest).
function malStart(m,k,g,a){const F=malF(m);if(k==='stop'){F.mv=F.gz=null;return}
  if(k==='lock'){if(F.gz){F.gz.t=Math.max(F.gz.t,MFT.gaze.aim);F.gz.a=a}return}
  if(k==='gaze'){F.gz={t:0,g:g,a:null,x:m.x,y:m.y,was:0};castPlay2(m,'gaze');return}
  F.mv={k:k,t:0};castPlay2(m,'sweep');
  floatText(m.x,m.y-46,k==='twin'?'Four Fires!':'Ring of Fire!','#ffb060',true);
  log(k==='twin'?'All four fires tear loose from Brother Malrec, two one way and two the other!':'Brother Malrec draws his fires in, then flings them out across the room. Walk between them!','#ffb060')}
function castPlay2(m,k){if(!logMute)sfxMove('ash_bolt',m,k==='gaze'?1.25:0.7)}
/* Every tick, before anything can stop him (js/update.js): clocks, fires, candles, and this phone's own player. */
function malClock(m,dt){
  if(!m.mf&&!m.malIn){m.malIn=1;malReset(m)} // a fresh Malrec: every candlestick back on its spot
  const calm=m.state!=='chase'&&m.state!=='drift';
  if(m.mf&&calm&&!m.ent&&m.hp>=m.maxhp*0.99&&(m.mf.p2>=0||m.mf.mv))malReset(m); // the fight was lost: back to how it was
  const F=malF(m),held=m.stun>0||m.mez>0||m.fear>0;F.t+=dt;F.cd-=dt;
  F.fire+=((m.ent?m.ent.st==='rise'?malEase((m.ent.t-0.9)/0.6):0:1)-F.fire)*Math.min(1,dt*8);
  if((held||calm)&&(F.mv||F.gz)&&!m.mirror){F.mv=F.gz=null;malTell(m,{k:'stop'});if(held)floatText(m.x,m.y-46,'his fires falter','#cfc8b2')}
  // ---- half health: he breaks open ----
  if(F.p2<0&&!calm&&!m.ent&&m.hp<=m.maxhp*0.5){F.p2=0;F.mv=F.gz=null;m.casting=null;F.sc=MFT.twin.first;F.gc=MFT.gaze.first;
    log('Cloth tears. A second pair of arms claws its way out of Brother Malrec\'s robe!','#ff8a5a');shake(3,0.6);if(!logMute)sfxMove('dead_rise',m,0.8)}
  if(F.p2>=0){const was=F.p2,T=MFT.turn,C=malCands(m);F.p2+=dt;
    if(was<T.arms&&F.p2>=T.arms){for(let i=0;i<14&&!logMute;i++)parts.push({x:m.x+(i%2?1:-1)*fr(9,14),y:m.y-fr(12,20),vx:(i%2?1:-1)*fr(12,38),vy:-fr(8,34),t:0,life:fr(0.4,0.9),col:['#2a1d22','#43303a','#ff8a3c','#ffd070'][i%4]});shake(3,0.3)}
    C.forEach((o,j)=>{if(!o.up&&F.p2>=T.lift+j*T.gap){malCandSet(o,true);if(j%3===0&&!logMute)sfxMove('candle_wake',{x:o.x*T2+8,y:o.y*T2})}});
    if(was<T.orbs+0.9&&F.p2>=T.orbs+0.9){burst(m.x-23,m.y-12,'#ffd27a',8);burst(m.x+23,m.y-12,'#ffd27a',8)}
    const H=MFT.candles;for(let j=0;j<C.length;j++){const at=H.first+j*H.every;if(was<at&&F.p2>=at&&!m.mirror&&!calm){const n=Math.round(m.maxhp*H.heal);m.hp=Math.min(m.maxhp,m.hp+n);floatText(m.x,m.y-44,'+'+n,'#ffd27a');log('A candle gutters out, and its light runs into Brother Malrec. He heals for '+n+'.','#ffd27a')}}}
  // ---- arms ----
  const pray=m.ent&&m.ent.st==='pray',wantUp=pray?0:m.ent?malEase((m.ent.t-1)/0.9):F.mv&&F.mv.t<malPull(F.mv)?1-malEase(F.mv.t/0.4):1;
  F.up+=(wantUp-F.up)*Math.min(1,dt*14);F.low=F.p2<0?0:F.p2<MFT.turn.arms?0.06*(F.p2>0.3?1:0):Math.min(1,malEase((F.p2-MFT.turn.arms)/0.25));
  // ---- the fires ----
  let r0=MFT.orbit,r1=31,lap=MFT.lap,low=0;const mv=F.mv;
  if(mv){mv.t+=dt;const P=malPull(mv),u=mv.t-P;lap=u<0?1.5:MFT[mv.k].lap;
    if(mv.k==='sweep'){const S=MFT.sweep;r0=u<0?27-12*malEase(mv.t/P):u<S.out?15+(S.far-15)*malEase(u/S.out):S.far-(S.far-27)*malEase((u-S.out)/S.out);low=u<0?0:malEase(u/1.2)*malEase((S.out*2-u)/1);if(u>S.out*2)F.mv=null}
    else{const S=MFT.twin,k=malEase(u/1.2)*malEase((S.dur-u)/1.2),w=Math.sin(2*Math.PI*u/S.beat);r0=u<0?27-8*malEase(mv.t/P):27-8*(1-malEase(u/0.4))+(S.mid-27+S.amp*w)*k;r1=u<0?31-12*malEase(mv.t/P):31-12*(1-malEase(u/0.4))+(S.mid-31-S.amp*w)*k;low=k;if(u>S.dur)F.mv=null}}
  else if(held)lap=9;
  F.r[0]+=(r0-F.r[0])*(mv?1:Math.min(1,dt*5));F.r[1]+=(r1-F.r[1])*(mv?1:Math.min(1,dt*5));F.drop=low;F.a[0]+=2*Math.PI/lap*dt;F.a[1]-=2*Math.PI/lap*dt;
  // the snap: one fire stops by his sleeve while he winds up, cracks out to you and swings back
  const tw=mobT('malrec'),e=(m.swDur||0)-(m.swT||0),sw=m.swT>0,wi=!mv&&!F.gz&&m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting;
  if(wi&&!F.lk)F.side=m.aimX<m.x?-1:1;F.lk=sw?1:Math.max(0,Math.min(1,(F.lk||0)+(wi?dt/0.3:-dt/0.3)));if(wi||sw){F.ax=m.aimX;F.ay=m.aimY}
  F.lash=sw&&e>=tw[1]&&e<tw[1]+tw[2];if(F.lash&&!F.hitB){F.hitB=1;burst(F.ax,F.ay-8,'#ffd27a',6)}else if(!F.lash)F.hitB=0;
  F.sw=sw?e<tw[1]?e/tw[1]:e<tw[1]+tw[2]?1:1-malEase((e-tw[1]-tw[2])/tw[3]):0;
  const n=F.p2>=MFT.turn.orbs?4:2;F.o=[];for(let i=0;i<n;i++)F.o.push(malOrb(m,F,i));
  if(!logMute)F.o.forEach((o,i)=>{const h=F.h[i];h.push([o.x,o.y,o.h,F.t]);while(h.length&&F.t-h[0][3]>0.45)h.shift()});
  // you: only a fire that is out on its sweep burns (the calm ones are just his)
  if(mv&&mv.t>malPull(mv)&&F.cd<=0&&!player.dead&&F.o.some(o=>Math.hypot(player.x-o.x,player.y-o.y)<MFT.sweep.r)){F.cd=MFT.sweep.cd;burst(player.x,player.y-8,'#ff8a3c',10);mobSpellHit(m,(8+2*m.lv)*MFT.sweep.x,'Ring of Fire','#ff8a3c')}
  // ---- the gaze ----
  const G=F.gz,Z=MFT.gaze;if(G){const w=G.t;G.t+=dt;const P=malWho(G.g);if(G.t<Z.aim||G.a==null)G.a=Math.atan2(P.y-m.y,P.x-m.x);
    if(w<Z.aim&&G.t>=Z.aim&&!m.mirror){malTell(m,{k:'lock',a:G.a});if(!logMute)sfxMove('ash_bolt',m,1.6)}
    const b=G.t-Z.aim-Z.lock;if(b>=0){if(G.end==null)G.end=malReach(m,G.a);const d0=14+(G.end-14)*Math.min(1,Math.max(0,w-Z.aim-Z.lock)/Z.beam),d1=14+(G.end-14)*Math.min(1,b/Z.beam),c=Math.cos(G.a),s=Math.sin(G.a);
      if(b<Z.beam&&!logMute)for(let d=d0;d<d1;d+=5)parts.push({x:m.x+c*d+fr(-2,2),y:m.y+s*d+fr(-1,1),vx:0,vy:-fr(6,16),t:0,life:fr(0.5,1.1),col:['#ff8a3c','#ffd070','#c8301c'][Math.floor(d)%3]});
      const al=(player.x-m.x)*c+(player.y-m.y)*s,pp=Math.abs((player.y-m.y)*c-(player.x-m.x)*s);
      if(!G.hit&&!player.dead&&al>=d0-6&&al<=d1+4&&pp<Z.half){G.hit=1;burst(player.x,player.y-8,'#ff5a2a',12);shake(2,0.2);mobSpellHit(m,(8+2*m.lv)*Z.x,'Burning Gaze','#ff5a2a')}
      if(b>Z.beam+Z.after)F.gz=null}}}
const T2=16,malPull=mv=>MFT[mv.k].pull;
// How far a gaze runs along the floor before a wall stops it.
function malReach(m,a){for(let d=14;d<MFT.gaze.len;d+=4)if(curArea()&&!sightClear(m,{x:m.x+Math.cos(a)*d,y:m.y+Math.sin(a)*d}))return d;return MFT.gaze.len}
// Where fire i is now: 0 and 1 are the first pair, 2 and 3 the second, turning the other way and lower.
function malOrb(m,F,i){const p=i>>1,a=F.a[p]+(i&1)*Math.PI,r=F.r[p],h0=p?13:23;let o={x:m.x+r*Math.cos(a),y:m.y+2+r*malSq(r)*Math.sin(a),h:h0+(8-h0)*F.drop};
  const mix=(u,q)=>({x:o.x+(u.x-o.x)*q,y:o.y+(u.y-o.y)*q,h:o.h+(u.h-o.h)*q});
  if(i===0&&F.lk>0){o=mix({x:m.x+F.side*26,y:m.y+2,h:32},malEase(F.lk));if(F.sw>0)o=mix({x:F.ax,y:F.ay+1,h:9},F.sw)}
  if(p&&F.p2<MFT.turn.orbs+0.9)o=mix({x:m.x+(i===2?-1:1)*25,y:m.y+2,h:9},1-malEase((F.p2-MFT.turn.orbs-0.5)/0.5)); // born at the lower cuffs
  return o}
/* The host's turn (js/update.js, in the fight): true while he stands still for a move. */
function malThink(m,dt){const F=malF(m);
  if(F.mv){if(zoneId==='d2'){const H=MFT.home,dx=H[0]-m.x,dy=H[1]-m.y,d=Math.hypot(dx,dy),s=Math.min(d,95*dt);if(d>0.5){m.x+=dx/d*s;m.y+=dy/d*s}}return true}
  if(F.gz||F.p2>=0&&F.p2<MFT.turn.end)return true;
  if(m.casting)return false;
  const two=F.p2>=0,S=two?MFT.twin:MFT.sweep,near=foeDist(m)<150;F.sc=(F.sc===undefined?S.first:F.sc)-dt;if(two)F.gc-=dt;
  if(F.sc<=0&&near){F.sc=S.every;const k=two?'twin':'sweep';malStart(m,k);malTell(m,{k:k});return true}
  if(two&&F.gc<=0&&near){F.gc=MFT.gaze.every;const v=net.state==='on'?castFoe(m):player,g=net.state==='on'?(v===player?'h':v.id):null;malStart(m,'gaze',g);malTell(m,{k:'gaze',g:g});return true}
  return false}

/* ---------- drawing ---------- */
// His picture this frame (js/render.js, before any shared attack frame).
function malrecFrame(m,moving){if(m.def.img!=='malrec')return null;const F=malF(m),n=m.nid||0;m.pfL=0;const d=m.dir<0?-1:1,
    P=F.gz?malWho(F.gz.g):victim(m)||player,fight=m.state==='chase',look=fight?Math.max(-1,Math.min(1,Math.round((P.x-m.x)/26)))*d:Math.round(Math.sin(time*0.7+n)*1.3),
    br=moving?0:Math.sin(time*2.4+n)>0.2?1:0,step=moving?1+Math.floor((m.walk||0)*4)%2:0,q=v=>Math.round(v*6)/6,u=q(F.up),L=(a,b)=>Math.round(a+(b-a)*u);
  const tens=m.casting||F.gz?1:0,up=[L(13,21)+tens,L(-24,-35)-br-tens,L(9,13)],low=F.low>0?[Math.round(9+14*q(F.low)),-13+(br?1:0),Math.round(5+6*F.low)]:null;
  let one=0,up2=0;if(F.lk>0.5||F.sw>0){one=F.side*d;up2=F.sw>0.4?[25,-22,10]:[23,-38,11]}
  const eye=F.gz?1:fight||m.casting?malBlink(m,0.5):malBlink(m,1);
  return m.malP=malPic({look:look,eye:eye,br:br,step:step,up:up,low:low,one:one,up2:up2})}
function malBlink(m,x){const t=(time+(m.nid||0)*1.7)%4.3;return x===1&&t<0.2?(t<0.06||t>0.14?0.5:0):1}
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
const MAL_BALL=['..kkkkk..','.kkFFFkk.','kkFWWWFkk','kFWWWWWFk','kFWWWWFfk','kfFWWFFfk','kkfFFffkk','.kkfffkk.','..kkkkk..'],MAL_TAIL=['#8a2414','#8a2414','#ff8a3c','#ff8a3c','#ff8a3c','#ffd070','#ffd070','#ffd070'];
// On the floor under everyone: the fires' shadows and the line his gaze will burn (js/render.js, with his shadow).
function malFloor(m){const F=m.mf;if(!F)return;if(F.fire>0.5&&F.o)F.o.forEach(o=>shadow(o.x,o.y,3));
  const G=F.gz,Z=MFT.gaze;if(!G||G.a==null||G.t>Z.aim+Z.lock+Z.beam)return;const lock=G.t>=Z.aim,c=Math.cos(G.a),s=Math.sin(G.a),E=malReach(m,G.a),on=!lock||Math.floor(G.t*16)%2;
  for(let d=14;d<E;d+=lock?1:3){lx.fillStyle=lock?(on?'#ffd070':'#ff5a2a'):'#b02a28';lx.fillRect(Math.round(m.x+c*d),Math.round(m.y+s*d),lock?2:1,1)}}
// Over the dark (js/anim.js fxDrawLit): his fires, the floating candles and the beam. Anything behind him is hidden by his body.
function malDrawLit(){mobs.forEach(m=>{if(m.dead||m.def.img!=='malrec'||!m.mf)return;const F=m.mf,T=MFT.turn,
    px=(x,y,w,h,c,back)=>{if(back){for(let i=0;i<w;i++)for(let j=0;j<h;j++)if(!malCovers(m,x+i,y+j)){lx.fillStyle=c;lx.fillRect(x+i,y+j,1,1)}}else{lx.fillStyle=c;lx.fillRect(x,y,w,h)}};
  const items=[];
  if(F.p2>=T.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)items.push({y:C.y,f:()=>{const X=Math.round(C.x),Y=Math.round(C.y-C.h),bk=C.y<m.y&&Math.abs(C.x-m.x)<44,fl=Math.floor(time*7+j)%2;
      px(X-1,Y-9,3,10,'#0b0a0f',bk);px(X-2,Y,5,3,'#0b0a0f',bk);px(X,Y-8,1,8,'#e8e0c8',bk);px(X-1,Y+1,3,1,'#c9a227',bk);
      px(X,Y-11,1,2,'#ffd070',bk);px(X+(fl?0:0),Y-12-(fl||C.hot?1:0),1,1,'#fff6d8',bk);if(C.hot){px(X-1,Y-13,3,3,'#fff6d8',bk);px(X,Y-15,1,2,'#ffd070',bk)}
      if(C.v!=null)for(let q=0;q<7;q++){const z=malEase((C.v-q*0.07)/0.6);if(z>0&&z<1){lx.fillStyle=q%2?'#fff6d8':'#ffd070';lx.fillRect(Math.round(X+(m.x-X)*z),Math.round(Y-10+(m.y-18-Y+10)*z-8*Math.sin(z*Math.PI)),1,1)}} // its light running into him
      if(F.p2>T.orbs&&F.p2<T.orbs+1)for(let q=0;q<5;q++){const z=malEase((F.p2-T.orbs-q*0.08)/0.6),tx=m.x+(j%2?25:-25);if(z>0&&z<1){lx.fillStyle=q%2?'#fff6d8':'#ff8a3c';lx.fillRect(Math.round(X+(tx-X)*z),Math.round(Y-10+(m.y-7-Y+10)*z-6*Math.sin(z*Math.PI)),2,1)}}}})}); // and into the two new fires
  if(F.fire>0.05&&F.o)F.o.forEach((o,i)=>{if(i>1&&F.p2<T.orbs+0.5)return;items.push({y:o.y,f:()=>{const h=F.h[i],n=h.length;
      for(let j=1;j<n&&F.fire>0.6;j++){const a=h[j-1],b=h[j],col=MAL_TAIL[Math.min(7,j*8/n|0)],w=1+(j>n*0.4)+(j>n*0.75),bk=b[1]<m.y&&Math.abs(b[0]-m.x)<32,L=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-b[2]-a[1]+a[2])));
        for(let k=0;k<L;k++){const q=k/L;px(Math.round(a[0]+(b[0]-a[0])*q),Math.round(a[1]-a[2]+(b[1]-b[2]-a[1]+a[2])*q)-(w>>1),1,w,col,bk)}}
      const sm=F.fire<0.6||i>1&&F.p2<T.orbs+0.75,X=Math.round(o.x)-4,Y=Math.round(o.y-o.h)-4,bk=o.y<m.y&&Math.abs(o.x-m.x)<32;
      MAL_BALL.forEach((r,y)=>{for(let x=0;x<9;x++){const c=r[x];if(c==='.'||sm&&(c==='k'||Math.hypot(x-4,y-4)>2))continue;px(X+x,Y+y,1,1,MAL_PAL[c],bk)}})}})});
  items.sort((a,b)=>a.y-b.y).forEach(q=>q.f());
  if(F.lash)for(let a=0;a<8;a++){lx.fillStyle='#ffd070';lx.fillRect(Math.round(F.ax+9*Math.cos(a*0.785)),Math.round(F.ay-8+7*Math.sin(a*0.785)),1,1)}
  const G=F.gz,Z=MFT.gaze;if(G&&G.a!=null){const im=m.malP&&m.malP.im,ex=Math.round(m.x),ey=Math.round(m.y)+1-(im?im.h:38)+(F.up>0.5?14:10),b=G.t-Z.aim-Z.lock;
    if(b<0){const p=G.t/(Z.aim+Z.lock),R=Math.round(2+4*(1-p));for(let k=0;k<6;k++){const a=k*1.047+time*5;lx.fillStyle=k%2?'#ff5a2a':'#ffd070';lx.fillRect(Math.round(ex+Math.cos(a)*(R+3)),Math.round(ey+Math.sin(a)*(R+2)),1,1)}if(G.t>=Z.aim){lx.fillStyle='#fff6d8';lx.fillRect(ex-1,ey-1,3,3)}}
    else if(b<Z.beam){const d=14+((G.end||Z.len)-14)*b/Z.beam,x=m.x+Math.cos(G.a)*d,y=m.y+Math.sin(G.a)*d,L=Math.ceil(Math.hypot(x-ex,y-ey));
      [['#c8301c',5],['#ff8a3c',3],['#fff6d8',1]].forEach(([c,w])=>{lx.fillStyle=c;for(let k=0;k<=L;k++)lx.fillRect(Math.round(ex+(x-ex)*k/L)-(w>>1),Math.round(ey+(y-ey)*k/L)-(w>>1),w,w)})}}})}
// Where candlestick j is in the second half (null: still standing in its place, or burnt out). hot: burning out right now.
function malCandAt(m,F,o,j){const T=MFT.turn,n=malCands(m).length,u=(F.p2-T.lift-j*T.gap)/T.fly;if(u<=0)return null;
  const H=MFT.candles,at=H.first+((j*3)%n)*H.every,v=F.p2-at;if(v>0.7)return null;
  const q=malEase(u),a=F.t*0.7+j*2*Math.PI/n,w=F.mv?1.1:1,X=o.x*T2+8,Y=o.y*T2+10,rx=m.x+38*w*Math.cos(a),ry=m.y+3+19*w*Math.sin(a),h=12+1.5*Math.sin(F.t*2+j);
  return{x:X+(rx-X)*q,y:Y+(ry-Y)*q,h:6+(h-6)*q+21*Math.sin(Math.PI*Math.max(0,Math.min(1,u))),hot:v>-0.4,v:v>-0.1?v+0.1:null}}
// Light from his fires and floating candles (js/malrec_entrance.js malrecEntLights).
function malLights(){const L=[];mobs.forEach(m=>{const F=m.mf;if(m.dead||m.def.img!=='malrec'||!F)return;
  if(F.o&&F.fire>0.3)F.o.forEach(o=>L.push({x:o.x,y:o.y-o.h*0.6,r:30*F.fire,w:26}));
  if(F.p2>=MFT.turn.lift)malCands(m).forEach((o,j)=>{const C=malCandAt(m,F,o,j);if(C)L.push({x:C.x,y:C.y-C.h-8,r:C.hot?38:20,w:14})})});return L}
// He dies: what held the candles lets go, and each flies back to its own place and burns on there (the finale needs the light).
function malCandBack(f){if(f.t<0||f.z!==zoneId)return;const q=malEase(f.t/0.9),o=f.o,X=o.x*T2+8,Y=o.y*T2+13,x=Math.round(f.x+(X-f.x)*q),y=Math.round(f.y-10+(Y-f.y+10)*q-24*Math.sin(Math.PI*q));
  if(q>=1){if(o.up){malCandSet(o,false);burst(X,Y-20,'#ffd27a',5)}return}
  lx.fillStyle='#0b0a0f';lx.fillRect(x-1,y-9,3,10);lx.fillStyle='#e8e0c8';lx.fillRect(x,y-8,1,8);lx.fillStyle='#ffd070';lx.fillRect(x,y-11,1,2)}
