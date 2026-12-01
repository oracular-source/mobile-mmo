// Your horse (Code M1): bought from the wizard after Malrec, called with a dust puff, auto-mount out of fights, a hit knocks you off.
'use strict';
// Rules (owner, Nov 30): the first horse is bought, not given, from the wizard in Town 1 (owner, 17:36: no separate seller), and only
// once this character has killed Brother Malrec. 1.6x speed (MOUNT_X, js/state.js). No mounted combat: casting or attacking
// gets you off, and so does any hit. Out of a fight for HORSE.autoMount seconds you climb back on by yourself (Settings →
// Game → Auto-mount turns that off). No riding inside a dungeon run (an instance), like the DEV mount's notes said.
// The Mount button (top right, beside DEV) calls or sends away the horse by hand; it never takes an ability slot.
// Numbers: HORSE in js/data/items.js. Saved: horse.own per character (js/state.js, save v13).

const horsePuffs=[]; // dust puffs where a horse appeared or left: {x, y, t0}
const rideT={idle:0,hold:false,hp:null,zone:null}; // idle: calm seconds so far; hold: you got off by hand, so wait for the next fight
function horsePuff(x,y){horsePuffs.push({x:x,y:y,t0:time});if(horsePuffs.length>8)horsePuffs.shift()}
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
// The dust puff (owner: quick summon, no gallop in): a low cloud bursts out round the hooves and thins away in under half a
// second. Pixel-crisp: whole pixels, three dust colours, and it thins by dropping pixels in a checker pattern, never by
// blurring or see-through blending. Ellipse squashed to the 3/4 view like every ground effect.
const PUFF_COL=['#e4d8bc','#c4b48e','#9a8a6c'];
function horsePuffDraw(){
  for(let i=horsePuffs.length-1;i>=0;i--){const P=horsePuffs[i],p=(time-P.t0)/HORSE.puff;if(p>=1||p<0){horsePuffs.splice(i,1);continue}
    const x0=Math.round(P.x),y0=Math.round(P.y),e=1-(1-p)*(1-p); // eases out: fast burst, slow settle
    // the cloud over the legs: five round billows side by side (the middle ones higher), so it reads as a puff of dust and
    // not a flat patch; it swells a little, lifts, and thins out from the middle of its life
    const thin=p<0.3?0:p<0.55?1:p<0.78?2:3,lift=Math.round(3*e);
    [[-9,3,0],[-5,4,2],[0,5,3],[5,4,2],[9,3,0]].forEach(([bx,br,by])=>{const r=br+Math.round(2*e),cx=x0+Math.round(bx*(1+0.5*e)),cy=y0-2-by-lift;
      for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++){const q=(x*x+y*y)/(r*r);if(q>1)continue;const X=cx+x,Y=cy+y;
        if(thin===1&&(X+Y)%2)continue;if(thin===2&&(X%2||Y%2))continue;if(thin===3&&(X%3||Y%2))continue;
        lx.fillStyle=PUFF_COL[y<-r/3?0:y<r/3?1:2];lx.fillRect(X,Y,1,1)}});
    // clumps thrown out to the sides, falling back a little as they slow
    for(let k=0;k<8;k++){const a=k/8*6.283+0.4,r=6+16*e,cx=Math.round(x0+Math.cos(a)*r*1.1),cy=Math.round(y0-2+Math.sin(a)*r*0.4-6*e*(k%2?1:0.4)+6*p*p),
        s=p<0.4?2:1;if(p>0.75&&k%2)continue;
      lx.fillStyle=PUFF_COL[k%3];lx.fillRect(cx,cy,s,s)}}}

/* ---------- The wizard sells it ---------- */
// Owner (Nov 30, 17:36): keep it simple, the wizard sells the horse ("Horses? Yes, I sell them. Don't ask why."). A card in
// his orb panel (tap him in Town 1, or the orb button): locked until Malrec is dead, then a Buy button; owned, a short note.
function horseCard(){
  if(horse.own)return '<h2>Your horse</h2><p class="hint">Yours. Tap <b>Mount</b> (top right) or stay out of fights for '+HORSE.autoMount+' seconds and you climb on by yourself. A hit, a spell or an attack gets you off.</p>';
  if(!malrecDown())return '<h2>A horse</h2><p class="qsay">"Horses? Yes, I sell them. Not to just anyone, though. Come back once Brother Malrec is dealt with."</p>';
  return '<h2>A horse</h2><p class="qsay">"So you put Malrec down. Fine, then: one horse, '+HORSE.price+' copper. Don\'t ask why a wizard keeps horses."</p>'+
    '<button data-act="horsebuy" class="sellall"'+(inv.copper>=HORSE.price?'':' disabled')+'>Buy horse · '+HORSE.price+' copper</button>'+
    '<p class="hint">You have '+inv.copper+' copper. '+MOUNT_X+'x speed, comes when you call.</p>'}
function horseBuy(){if(horse.own||!malrecDown())return;
  if(inv.copper<HORSE.price){log('The horse costs '+HORSE.price+' copper; you have '+inv.copper+'.','#ff8a80');return}
  inv.copper-=HORSE.price;horse.own=1;saveHorse();saveInv();
  banner('Your first horse','Tap Mount, or stay out of fights for '+HORSE.autoMount+' seconds',RAR.orb);
  log('The wizard: "He\'s yours. Whistle and he\'ll come." You buy your first horse for '+HORSE.price+' copper! Tap Mount (top right) to ride; a hit knocks you off.','#c9a227','main');
  rideT.hold=false;horseUp('buy')}

/* ---------- The Mount button ---------- */
// Beside DEV (top right). Shown once you own a horse (or with DEV on, for the DEV mount); lit while you ride.
function mountBtnSync(){const mb=$('mountbtn');if(!mb)return;const show=!!horse.own||dev.on;mb.style.display=show?'block':'none';
  mb.style.right=dev.on?'58px':'6px';mb.classList.toggle('active',riding())}
(function(){const mb=$('mountbtn');if(!mb)return;mb.addEventListener('click',horseToggle);mountBtnSync();
  setInterval(()=>{const db=$('devbtn');if(db&&mb.style.display!=='none')mb.style.top=getComputedStyle(db).top;mb.classList.toggle('active',riding())},300)})(); // keep it level with DEV (DEV moves with the safe area and layout)
