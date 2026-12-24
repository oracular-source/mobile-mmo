// Your horse (Code M1): bought from the stable master in Town 1 after Malrec, called with a cartoon poof, auto-mount out of fights, a hit knocks you off.
'use strict';
// Rules (owner, Nov 30): the first horse is bought, not given, in Town 1, and only
// once this character has killed Brother Malrec. 1.6x speed (MOUNT_X, js/state.js). No mounted combat: casting or attacking
// gets you off, and so does any hit. Out of a fight for HORSE.autoMount seconds you climb back on by yourself (Settings →
// Game → Auto-mount turns that off). No riding inside a dungeon run (an instance), like the DEV mount's notes said.
// The Mount button (top right, beside DEV) calls or sends away the horse by hand; it never takes an ability slot.
// Numbers: HORSE in js/data/items.js. Saved: horse.own per character (js/state.js, save v13).

const horsePuffs=[]; // poofs where a horse appeared or left: {x, y, t0}
const rideT={idle:0,hold:false,hp:null,zone:null}; // idle: calm seconds so far; hold: you got off by hand, so wait for the next fight
// size: POOF_SIZE for the horse; the first, bigger take (size 1) is saved for bigger mounts later (owner, Nov 30).
// The poof stays where it popped (world spot), so you can ride out of it and leave it behind (owner, Nov 30).
function horsePuff(x,y,size){horsePuffs.push({x:x,y:y,t0:time,s:size||POOF_SIZE});if(horsePuffs.length>8)horsePuffs.shift()}
const malrecDown=()=>!!lootMem.first.malrec; // set the first time his chest opens for this character (js/combat.js malrecChest)
const canRideHere=()=>{const A=curArea();return !(A&&A.instance)};
function horseUp(why){if(horse.on)return;horse.on=true;player.sit=false;rideT.idle=0;horsePuff(player.x,player.y);mountBtnSync();
  if(why==='manual'||why==='buy')log('You whistle, and your horse is there.','#d8c08a')}
function horseOff(why){if(!horse.on)return;horse.on=false;rideT.idle=0;mountBtnSync();
  if(why!=='dead')horsePuff(player.x,player.y);
  if(why==='hit'){floatText(player.x,player.y-30,'Knocked off!','#ffb37a');log('The hit knocks you off your horse!','#ffb37a','fight')}}
// The Mount button: your own horse once you have one, else the DEV mount (DEV only).
function horseToggle(){
  if(!horse.own){if(dev.on)toggleMount();return}
  if(horse.on){horseOff('manual');rideT.hold=true;log('You send your horse off. It comes back after your next fight, or tap Mount.','#9aa');return}
  if(player.dead>0)return;
  if(inCombat()){log("You can't call your horse in a fight.",'#9aa');return}
  if(!canRideHere()){log("Your horse won't follow you down here.",'#9aa');return}
  rideT.hold=false;horseUp('manual')}
// One step (from update(); never in the sim): auto-mount when calm, off when hit, casting, sitting or somewhere it can't go.
function rideTick(dt){
  if(simState.busy&&!simState.film)return; // film: the showcase filmer steps the game by hand and wants the horse
  const hit=rideT.hp!=null&&player.hp<rideT.hp-0.5;rideT.hp=player.hp;
  if(zoneId!==rideT.zone){rideT.zone=zoneId;rideT.idle=0}
  const fight=inCombat();if(fight)rideT.hold=false; // after a fight, auto-mount works again even if you'd sent the horse off
  if(horse.on){
    if(player.dead>0)horseOff('dead');
    else if(hit)horseOff('hit');
    else if(player.sit||player.fd>0||player.cast||!canRideHere())horseOff('quiet');
    return}
  if(!horse.own||!settings.autoMount||rideT.hold||dev.mount){rideT.idle=0;return}
  const calm=!fight&&!hit&&!(player.dead>0)&&!player.sit&&!(player.fd>0)&&!player.cast&&!hidden()&&canRideHere();
  rideT.idle=calm?rideT.idle+dt:0;
  if(rideT.idle>=HORSE.autoMount)horseUp('auto')}
// The poof (owner, Nov 30: "a big white poofy cartoon cloud in front of the horse that covers it completely; as it goes you're
// already on your horse; pretty fast, more fun"). Replaces the low dust puff round the hooves. Drawn after every body, so it
// hides horse and rider; the riding picture swaps at once underneath, and the cloud is already big enough on its very first
// frame to hide that, so the reveal shows you mounted (or on foot, getting off). Same poof both ways, and for other players.
// Timing (HORSE.puff, 0.5 s): pop in 0.08 s (from 80% size, overshoot to 112%, settle), hold to 0.18 s with a wobble, then
// the billows drift apart, shrink and thin away by dropping whole pixels (checker steps), never alpha or blur.
// How it's drawn: a clump of round billows, each a black outline, a lilac-grey underside and a white top shifted up-left, so
// each billow shows a shaded crescent where it meets the next (reads as separate puffs, not a blob). Little outlined puffs
// and three white sparkles flick out. Pixel discs at game resolution; no rng (looks only, the sim never draws it).
const PUFF_COL={k:'#0b0a0f',sh:'#9c94b4',mid:'#cfc9de',hi:'#f6f4fa'};
// billows: [dx, dy, r] from the cloud's middle (about 14 px above the hooves); back ones first, front (lower) ones last
const POOF_B=[[-9,-11,9],[4,-14,10],[14,-9,7],[-19,-1,8],[19,-2,8],[-8,0,11],[8,-1,11],[0,3,12],[-15,9,8],[16,8,8],[-5,11,9],[6,11,9]];
const POOF_BITS=[[-1,-0.5],[1,-0.6],[-1,0.25],[1,0.3],[-0.35,-1],[0.4,1],[0.15,-1]]; // little puffs thrown out (direction)
const POOF_STARS=[[-26,-24],[27,-18],[-3,-34]];
// overall size (owner, Nov 30: "barely cover" horse and rider, right to the edges; 1 = the first, too-big take of ~56x46)
const POOF_SIZE=0.78;
// One poof was up to 10,000 single dots a frame, and calling or sending off the horse dropped his PC from 180 fps to ~100 (owner,
// Dec 16). So each billow goes down in whole rows on a small spare picture, the dropped pixels are rubbed out of the finished clump
// in one go (poofMask), and the screen gets one picture. Same pixels as before.
const [poofC,poofG]=(()=>{const c=document.createElement('canvas');c.width=c.height=128;return [c,c.getContext('2d')]})(),poofMasks=[];
function poofDisc(cx,cy,r,col){const rr=r*r+r*0.8;poofG.fillStyle=col;for(let y=-r;y<=r;y++){const h=Math.min(r,Math.floor(Math.sqrt(rr-y*y)));poofG.fillRect(cx-h,cy+y,2*h+1,1)}}
// The pixels that go, over a bit more than the clump so it can be laid to line up with the world's pixels. 1: every other one; 2: three in four; 3: five in six.
function poofMask(thin){if(poofMasks[thin])return poofMasks[thin];const c=poofMasks[thin]=document.createElement('canvas');c.width=c.height=134;const g=c.getContext('2d');
  for(let y=0;y<2;y++)for(let x=0;x<6;x++)if(thin===1?(x+y)&1:thin===2?x&1||y&1:x%3||y&1)g.fillRect(x,y,1,1); // one 6 x 2 tile, then doubled until it's full
  for(let w=6;w<134;w*=2)g.drawImage(c,0,0,w,2,w,0,w,2);for(let h=2;h<134;h*=2)g.drawImage(c,0,0,134,h,0,h,134,h);return c}
function poofThin(x0,y0,thin){if(!thin)return;const m=(v,n)=>((v%n)+n)%n;poofG.globalCompositeOperation='destination-out';poofG.drawImage(poofMask(thin),-m(x0-64,6),-m(y0-64,2));poofG.globalCompositeOperation='source-over'}
function horsePuffDraw(){
  for(let i=horsePuffs.length-1;i>=0;i--){const P=horsePuffs[i],tt=time-P.t0,p=tt/HORSE.puff;if(p>=1||p<0){horsePuffs.splice(i,1);continue}
    const x0=Math.round(P.x),y0=Math.round(P.y)-13;
    // size: pop (0.08 s) 1 -> 1.12, settle back to 1 (never smaller while covering: no sneak peeks, owner Nov 30), settle to 1 by 0.14 s; break-up after 0.18 s: billows fly apart and shrink
    const sc=P.s*(tt<0.08?1+0.12*(tt/0.08):tt<0.14?1.12-0.12*((tt-0.08)/0.06):1);
    const bt=Math.max(0,(tt-0.18)/(HORSE.puff-0.18)),be=1-(1-bt)*(1-bt); // 0..1 through the break-up, eased out
    const thin=bt<0.35?0:bt<0.6?1:bt<0.82?2:3,wob=tt<0.18?Math.round(Math.sin(tt*60)):0;
    poofG.clearRect(0,0,128,128); // the world spot x0, y0 is its middle (64, 64)
    const B=POOF_B.map(([dx,dy,r],k)=>{const sp=1+0.6*be,r2=Math.max(1,Math.round(r*sc*(1-0.6*be)+(k%2?wob:-wob)*(bt?0:1)));
      return [64+Math.round(dx*sc*sp),64+Math.round(dy*sc*sp-8*be),r2]});
    B.forEach(([cx,cy,r])=>poofDisc(cx,cy,r+1,PUFF_COL.k)); // one black outline round the whole clump
    B.forEach(([cx,cy,r])=>{poofDisc(cx,cy,r,PUFF_COL.sh); // each billow: shade, then its lit top up-left over it
      if(r>2)poofDisc(cx-1,cy-1,r-1,PUFF_COL.mid);if(r>4)poofDisc(cx-2,cy-2,r-3,PUFF_COL.hi)});
    poofThin(x0,y0,thin);lx.drawImage(poofC,x0-64,y0-64);
    // little outlined puffs flicking out, 0.03-0.4 s
    if(tt>0.03&&tt<0.4){poofG.clearRect(0,0,128,128);const q=(tt-0.03)/0.37,d=P.s*(26+22*(1-(1-q)*(1-q))),r=q<0.6?2:1;
      POOF_BITS.forEach(([ux,uy],k)=>{const cx=64+Math.round(ux*d*(1+0.1*(k%3))),cy=64+Math.round(uy*d*0.75);
        poofDisc(cx,cy,r+1,PUFF_COL.k);poofDisc(cx,cy,r,PUFF_COL.hi)});poofThin(x0,y0,q>0.8?1:0);lx.drawImage(poofC,x0-64,y0-64)}
    // three sparkles: a white plus that grows then shrinks, 0.05-0.35 s
    if(tt>0.05&&tt<0.35){const q=(tt-0.05)/0.3,a=q<0.5?1+Math.round(q*4):Math.round((1-q)*4);lx.fillStyle=PUFF_COL.hi;
      POOF_STARS.forEach(([sx,sy])=>{const X=x0+Math.round(sx*P.s),Y=y0+Math.round(sy*P.s);lx.fillRect(X,Y-a,1,2*a+1);lx.fillRect(X-a,Y,2*a+1,1)})}}}

/* ---------- The stable master sells it ---------- */
// Owner (Nov 30): the first horse is bought in Town 1, once Malrec is dead, for HORSE.price. Sold by the wizard until SB1
// (owner, Dec 14 19:05: "the wizard already does a lot"): now the stable master by the paddock sells it. Tap him and his
// panel opens over the running game: locked until Malrec is dead, then a Buy button; once owned, a short how-to.
// What he says goes in the talk panel (js/talk.js), matched to where you are; the window holds only the facts and the button
// (owner, Dec 15: nobody says two things at once).
const stableSay=()=>horse.own?pick(["Settled in fine. Whistle and she comes.","Mind the back end of that one. She kicks."]):
  malrecDown()?"So Iris's done for. Right, then: one horse. Not cheap. Worth every coin.":
  "Save up enough coin and one of these fine steeds could be yours. Not while Brother Iris's about, mind. No horse of mine goes out on those roads till he's dealt with.";
function horseCard(){const num=n=>n.toLocaleString('en-US'),row=(a,b,c)=>'<div class="qrow"><span>'+a+'</span><span'+(c?' class="'+c+'"':'')+'>'+b+'</span></div>';
  if(horse.own)return '<h2>Your horse</h2>'+row('Speed',MOUNT_X+'x')+'<p class="hint">Tap <b>Mount</b> (top right) or stay out of fights for '+HORSE.autoMount+' seconds and you climb on by yourself. A hit, a spell or an attack gets you off.</p>'+coatRow();
  const dead=malrecDown(),short=HORSE.price-inv.copper;
  return '<h2>A horse</h2>'+row('Speed',MOUNT_X+'x, comes when you call')+row('Price',num(HORSE.price)+' copper','cop')+
    row('You have',num(inv.copper)+' copper'+(short>0?' · '+num(short)+' to go':''),short>0?'need':'ok')+row('Brother Iris',dead?'Dead':'Must be killed first',dead?'ok':'need')+coatRow()+
    '<button data-act="horsebuy" class="sellall"'+(dead&&short<=0?'':' disabled')+'>Buy horse</button>'}
// Which horse: a small picture of each colour, tap one (owner, Dec 24). Free to change here whenever you like; it's looks only.
const COAT_NAME={chestnut:'Chestnut',bay:'Bay',grey:'Grey',black:'Black'};
const coatRow=()=>'<h2>'+(horse.own?'Which one today?':'Pick one')+'</h2><div class="coats">'+HORSE_COATS.map(c=>'<button data-act="coat" data-coat="'+c+'" class="coat'+(horse.coat===c?' on':'')+'"><img alt="" src="'+horseImg(c==='chestnut'?'ridden':'ridden_'+c,'stand',0,horse.saddle).c.toDataURL()+'"><span>'+COAT_NAME[c]+'</span></button>').join('')+'</div>';
function horseCoat(c){if(!HORSE_COATS.includes(c)||horse.coat===c)return;horse.coat=c;saveHorse();if(horse.on)horsePuff(player.x,player.y)}
function renderStable(){$('stablebox').innerHTML=horseCard()}
function horseBuy(){if(horse.own||!malrecDown())return;
  if(inv.copper<HORSE.price){log('The horse costs '+HORSE.price+' copper; you have '+inv.copper+'.','#ff8a80');return}
  inv.copper-=HORSE.price;horse.own=1;saveHorse();saveInv();
  banner('Your first horse','Tap Mount, or stay out of fights for '+HORSE.autoMount+' seconds',RAR.orb);
  log('You buy your first horse for '+HORSE.price+' copper! Tap Mount (top right) to ride; a hit knocks you off.','#c9a227','main');
  rideT.hold=false;horseUp('buy');
  const n=(curArea().folk||[]).find(q=>q.folk==='stable');if(n)talkOpen(n,"She's yours. Whistle and she'll come.",{win:'stableUI'})}
(function(){const sb=$('stablebox');if(!sb)return;sb.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;
  if(el.dataset.act==='coat'){horseCoat(el.dataset.coat);renderStable();return}
  if(el.dataset.act==='horsebuy'){horseBuy();renderStable()}})})();

/* ---------- The Mount button ---------- */
// The slim button under the sword and Menu (made in js/ui.js autoPill, rebuilt with the other buttons). Shown once you own a
// horse (or with DEV on, for the DEV mount); lit while you ride. --mrow: the room it takes, for what sits below it.
const mountRow=()=>{const mb=$('mountbtn');return mb&&mb.style.display!=='none'?btnH()/2+6:0};
function mountBtnSync(){const mb=$('mountbtn');if(!mb)return;mb.style.display=horse.own||dev.on?'':'none';mb.classList.toggle('open',riding());
  document.documentElement.style.setProperty('--mrow',mountRow()+'px')}
setInterval(mountBtnSync,300);
