// Touch and keyboard: three movement modes (tap to walk, joystick, hold to walk), pinch zoom, tapping enemies.
'use strict';
/* ---------- Input: movement ---------- */
// settings.move picks ONE way to walk (v0.35.1, kept separate so they can't trip each other):
//  'tap'  tap the ground to walk there; dragging does nothing
//  'joy'  drag anywhere for an invisible joystick; tapping the ground does nothing
//  'hold' press and hold, you walk toward your finger; a quick tap does nothing
// In every mode a tap on an enemy, NPC or summon spot still works.
const joy={id:null,sx:0,sy:0,cx:0,cy:0,dx:0,dy:0,t0:0,active:false};
const HOLD_MS=180; // hold-to-move: a press longer than this walks instead of tapping
const keys={};
// Walking by keyboard: WASD or the arrow keys (the walk animation and multiplayer use this too, so arrows count the same).
const keyMove=()=>!!(keys.w||keys.a||keys.s||keys.d||keys.arrowup||keys.arrowdown||keys.arrowleft||keys.arrowright);
// Extra fingers while the joystick is held: a quick tap with a second finger
// targets an enemy (it never walks, so it can't fight the joystick).
const taps={};
let pinch=null; // two fingers on the map: spreading zooms in, squeezing zooms out (zoomPinch, js/render.js)
const fingers={}; // where each finger on the map is right now
function fingerDist(){const k=Object.keys(fingers);if(k.length<2)return 0;const a=fingers[k[0]],b=fingers[k[1]];return Math.hypot(a.x-b.x,a.y-b.y)}
// A finger tap also sends a 'click' a moment later, to whatever is there by then: a window that just opened under your finger got
// pressed (sideways, the gem cutter's window jumped to the Bank tab). Pointer events do all the work here, so no click is wanted.
cv.addEventListener('touchend',e=>{if(e.cancelable)e.preventDefault()},{passive:false});
cv.addEventListener('pointerdown',e=>{
  e.preventDefault();
  fingers[e.pointerId]={x:e.clientX,y:e.clientY};
  // PLAY2 (owner, Dec 17: clicking an enemy while moving missed). The enemy under the press is picked when the press lands, not
  // when it lifts: by then the world has scrolled and the hand has moved. A mouse targets it right away (with a little more room
  // round each monster) and the rest of that press does nothing, so it never walks you off. A finger remembers it for the tap.
  const hit=player.dead?null:mobAtScreen(e.clientX,e.clientY,e.pointerType==='mouse'?1.3:1);
  if(hit&&e.pointerType==='mouse'&&joy.id===null){joy.id=e.pointerId;joy.sx=joy.cx=e.clientX;joy.sy=joy.cy=e.clientY;joy.dx=joy.dy=0;joy.active=false;joy.noTap=true;joy.hit=null;joy.hold=true;
    pickMob(hit);try{cv.setPointerCapture(e.pointerId)}catch(_){}return}
  if(joy.id!==null){taps[e.pointerId]={x:e.clientX,y:e.clientY,t0:performance.now(),hit};
    try{cv.setPointerCapture(e.pointerId)}catch(_){}return}
  joy.id=e.pointerId;joy.sx=joy.cx=e.clientX;joy.sy=joy.cy=e.clientY;joy.dx=0;joy.dy=0;joy.active=false;joy.noTap=false;joy.hold=false;joy.hit=hit;joy.t0=performance.now();
  try{cv.setPointerCapture(e.pointerId)}catch(_){}
});
cv.addEventListener('pointermove',e=>{
  if(fingers[e.pointerId])fingers[e.pointerId]={x:e.clientX,y:e.clientY};
  // Pinch: starts when a second finger moves more than a tap would. The joystick lets go while pinching.
  const tp=taps[e.pointerId];
  if(tp&&!pinch&&Math.hypot(e.clientX-tp.x,e.clientY-tp.y)>=20&&Object.keys(fingers).length>=2){pinch=zoomPinch(fingerDist());joy.active=false;joy.dx=joy.dy=0;}
  if(pinch){zoomPinchMove(pinch,fingerDist());return}
  if(e.pointerId!==joy.id||joy.hold)return; // joy.hold: a mouse press that picked an enemy doesn't steer
  joy.cx=e.clientX;joy.cy=e.clientY;
  const dx=e.clientX-joy.sx,dy=e.clientY-joy.sy;
  if(!joy.active&&Math.hypot(dx,dy)>(joy.hit?24:12)){ // a finger that landed on an enemy gets more slop before it steers (PLAY2)
    if(settings.move==='tap'){joy.noTap=true;return} // tap mode: a drag isn't a tap and doesn't steer
    joy.active=true;player.tx=null;player.sit=false;}
  if(settings.move==='tap')return;
  joy.dx=dx;joy.dy=dy;
});
function endJoy(e){
  delete fingers[e.pointerId];
  if(pinch){delete taps[e.pointerId];if(e.pointerId===joy.id){joy.id=null;joy.active=false}
    if(Object.keys(fingers).length<2){zoomPinchEnd(pinch);pinch=null; // pinch over; a joystick finger still down starts steering fresh from where it is
      const f=fingers[joy.id];if(f){joy.sx=joy.cx=f.x;joy.sy=joy.cy=f.y;joy.active=false;joy.dx=joy.dy=0;joy.noTap=true}}
    return} // a pinch never walks or targets
  const tp=taps[e.pointerId];
  if(tp){delete taps[e.pointerId];
    if(performance.now()-tp.t0<400&&Math.hypot(e.clientX-tp.x,e.clientY-tp.y)<20){if(liveHit(tp.hit))pickMob(tp.hit);else tapWorld(tp.x,tp.y,true)}return}
  if(e.pointerId!==joy.id)return;
  const quick=performance.now()-joy.t0<HOLD_MS,wasTap=!joy.active&&!joy.noTap&&(settings.move!=='hold'||quick);joy.id=null;joy.active=false;
  if(joy.hold){joy.hold=false;return} // a mouse press on an enemy: already targeted when it went down
  // A finger that landed on an enemy and didn't start steering picks it, even if it slid a little (up to 24 px) on the way.
  const hit=joy.hit;joy.hit=null;
  if(liveHit(hit)&&!joy.active&&(wasTap||(joy.noTap&&Math.hypot(e.clientX-joy.sx,e.clientY-joy.sy)<24))){pickMob(hit);return}
  if(wasTap)tapWorld(joy.sx,joy.sy);
}
cv.addEventListener('pointerup',endJoy);cv.addEventListener('pointercancel',e=>{delete taps[e.pointerId];delete fingers[e.pointerId];if(pinch&&Object.keys(fingers).length<2){zoomPinchEnd(pinch);pinch=null}if(e.pointerId===joy.id){joy.id=null;joy.active=false}});
// Screen to world, with the camera as it is right now. r.width: the canvas is stretched while the zoom glides.
function screenWorld(clientX,clientY){const r=cv.getBoundingClientRect(),px=cv.width/r.width/S;return[camX+(clientX-r.left)*px,camY+(clientY-r.top)*px]}
// The enemy (or your own charmed pet) under a spot, nearest first. room: 1 = a finger's reach as always, more for a mouse.
function mobAt(wx,wy,room){let best=null,bd=1e9;room=room||1;
  mobs.forEach(m=>{if(m.dead||unseen(m))return;const img=IMG[m.def.img];const d=Math.hypot(wx-m.x,wy-(m.y-img.h/2));if(d<Math.max(12,img.h*0.8)*room&&d<bd){bd=d;best=m}});
  [pet,pet2].forEach(q=>{if(!q||!q.charm||q.charm.mirror)return;const img=IMG[q.img]||IMG.pet,d=Math.hypot(wx-q.x,wy-(q.y-img.h/2));if(d<Math.max(12,img.h*0.8)*room&&d<bd){bd=d;best=q.charm}});
  return best?{m:best,d:bd}:null}
// At the press: only an enemy counts, and not one with a townsperson or another player nearer (those keep their own taps).
function mobAtScreen(cx,cy,room){const[wx,wy]=screenWorld(cx,cy),h=mobAt(wx,wy,room);if(!h)return null;
  const pa=peerAt(wx,wy,11);if(pa&&pa.d<h.d)return null;
  const A=curArea();if(A&&A.folk&&A.folk.some(n=>Math.hypot(wx-n.x,wy-(n.y-9))<12))return null;
  return h.m}
const liveHit=m=>!!m&&!m.dead&&!player.dead&&!unseen(m)&&(mobs.includes(m)||!!charmOf(m));
function pickMob(m){switchTarget(m);if(!charmOf(m))player.held=null}
function tapWorld(clientX,clientY,targetOnly){
  if(player.dead)return;
  const[wx,wy]=screenWorld(clientX,clientY);
  if(zoneId==='over')for(const n of npcs){if(Math.hypot(wx-n.x,wy-(n.y-8))<13){if(n.kind==='peddler'&&nearMerchant()){say(n,'Let us see what you have found.',true);charTab='char';charSel=null;openModal('charUI')}else say(n,pick(LINES[n.kind]),true);return}}
  if(zoneId==='over'&&Math.hypot(wx-SIGN.x,wy-(SIGN.y-11))<11){say(SIGN,SIGN.text,true);return}
  {const A=curArea(),f=A&&A.folk&&A.folk.find(n=>Math.hypot(wx-n.x,wy-(n.y-9))<12);if(f){folkTap(f);return}} // townsfolk (v0.158): talk, then their service
  const h=mobAt(wx,wy),best=h&&h.m,bd=h?h.d:1e9;
  // Another player (multiplayer): tapping them picks them for your heals (tap again to heal yourself). Your enemy target stays.
  // Your charmed pet can be picked too (owner, Dec 6), so an attack on it breaks the charm (breakCharm). A tap only targets it.
  {const pa=peerAt(wx,wy,11);if(pa&&pa.d<bd){allyToggle(pa.p.id);return}}
  if(best&&charmOf(best)){switchTarget(best);return}
  if(best){switchTarget(best);player.held=null;return} // a tap only targets (Dec 6: "1st hit" is gone); Auto then swings if it's on, even at a target picked for you
  if(!targetOnly&&tapSummon(wx,wy))return; // the throne or bone pile, when you're standing at it
  if(targetOnly)return; // second finger missed: don't walk, the joystick is steering
  if(settings.move!=='tap')return; // only tap-to-walk walks on a ground tap
  // Find the way round trees and walls (js/path.js). tapGoal marks this walk as yours, so it paths; anything else that
  // sets tx (the sim's bots) keeps walking straight, and the sims stay the same.
  const g=walkGoal(player,wx,wy);g.raw=[wx,wy];player.tx=g.x;player.ty=g.y;player.tapGoal=g;player.stuckT=0;player.sit=false;
}
// Keyboard (PC): WASD or arrows walk (update.js reads keys), the spell keys cast (1-8 unless rebound in Settings →
// Keyboard & mouse), Tab / Shift+Tab pick targets, Esc closes the open window (or drops your target), C opens your
// character and bags, M the map.
// Keys a spell can't take: walking, targeting and windows (Shift doesn't free them up, Shift+Tab and Shift+W are in use),
// plus the browser's own reload / fullscreen / dev tools keys.
const KEY_RESERVED={KeyW:'walking',KeyA:'walking',KeyS:'walking',KeyD:'walking',ArrowUp:'walking',ArrowDown:'walking',ArrowLeft:'walking',ArrowRight:'walking',
  Tab:'targeting',Escape:'closing windows',KeyC:'your character window',KeyM:'the map',KeyZ:'sitting',Space:'hopping',KeyH:'your horse',F5:'the browser',F11:'the browser',F12:'the browser'};
const MOD_KEY=/^(Shift|Control|Alt|Meta|OS|CapsLock|NumLock|Fn)/; // pressed alone these wait for the real key
const keyCode=c=>{const m=/^Numpad(\d)$/.exec(c);return m?'Digit'+m[1]:c}; // number pad digits count as the top-row digits (as before)
const KEY_NAMES={Space:'Space',Backquote:'`',Minus:'-',Equal:'=',BracketLeft:'[',BracketRight:']',Backslash:'\\',Semicolon:';',Quote:"'",
  Comma:',',Period:'.',Slash:'/',Enter:'Enter',Backspace:'Bksp',Delete:'Del',Insert:'Ins',Home:'Home',End:'End',PageUp:'PgUp',PageDown:'PgDn'};
const keyName=c=>KEY_NAMES[c]||c.replace(/^(Key|Digit)/,'').replace(/^Numpad/,'Num').slice(0,5);
// The label on a spell button (short: ⇧Q) and in the Settings list (long: Shift+Q).
// Alt combos (PT3.15, owner Dec 13: wanted Ctrl+1/2 for pets; browsers keep Ctrl+1-8 for tabs, so Alt is offered instead).
const modLabel=(b,long)=>(b.alt?(long?'Alt+':'⌥'):'')+(b.shift?(long?'Shift+':'⇧'):'');
function slotKeyLabel(i,long){const b=settings.spellKeys[i];if(!b)return '';return modLabel(b,long)+keyName(b.code)}
function petKeyLabel(i,long){const b=settings.petKeys[i];if(!b)return '';return modLabel(b,long)+keyName(b.code)}
const petForKey=e=>settings.petKeys.findIndex(b=>b&&b.code===keyCode(e.code)&&!!b.shift===e.shiftKey&&!!b.alt===e.altKey);
// A pet key (pet bar): the first press picks that pet (or All), like tapping its portrait; pressing it again while it's
// already picked sends Attack at your target. With one pet out there's nothing to pick, so Pet 1 or All attacks at once.
function petKey(i){const all=myPets();if(!all.length||player.dead)return;
  const want=i===PETKEYS_N-1?null:all[i];if(i<PETKEYS_N-1&&!want)return; // no pet in that place
  const now=all.length>1?petSel:want; // one pet: it's always the picked one
  if(now===want)petAttack();else{petPick(want);petPickDraw()}}
const slotForKey=e=>settings.spellKeys.findIndex(b=>b&&b.code===keyCode(e.code)&&!!b.shift===e.shiftKey&&!!b.alt===e.altKey);
const typing=e=>{const t=e.target;return t&&(/INPUT|TEXTAREA|SELECT/.test(t.tagName)||t.isContentEditable)};
function escKey(){
  const open=[...document.querySelectorAll('.modal.show')].filter(m=>m.id!=='intro'||$('introx').style.display!=='none');
  if(open.length){const m=open[open.length-1],x=m.querySelector('[data-close],.mx');if(x)x.click();else{m.classList.remove('show');running=!pausing()}return}
  if(swordOpen){toggleSword(false);return}
  if($('logpanel').style.display==='flex'){$('logclose').click();return}
  if(arranging){setArranging(false);return}
  if(player.target)player.target=null;
}
window.addEventListener('keydown',e=>{if(typing(e)){if(e.key==='Escape')e.target.blur();
    if(e.key==='Tab'&&e.target.id==='netmsg'){e.preventDefault();e.target.blur();tabTarget(e.shiftKey)} // Tab leaves the chat box and targets, like other MMOs
    return} // typing a chat line or a code isn't moving or casting (Esc leaves the box)
  if(e.ctrlKey||e.metaKey)return; // browser shortcuts (Ctrl+R, Ctrl+1 for tabs) stay the browser's
  if(e.altKey&&keyBindSlot===null&&slotForKey(e)<0&&petForKey(e)<0)return; // Alt only for keys bound with Alt; other Alt combos stay the browser's
  if(keyBindSlot!==null){ // Settings is waiting for a new spell key: this press is the answer, not a cast (js/ui.js)
    if($('menuUI').classList.contains('show')){e.preventDefault();if(!e.repeat)bindSpellKey(e);return}
    keyBindSlot=null;} // the menu closed while waiting: back to normal
  keys[e.key.toLowerCase()]=true;
  if(e.key==='Escape'){escKey();return}
  if(e.repeat)return; // holding a key down doesn't machine-gun casts or windows
  {const si=slotForKey(e);if(si>=0&&si<NSLOTS){e.preventDefault();castSlot(si);return}}
  {const pi=petForKey(e);if(pi>=0){e.preventDefault();petKey(pi);return}} // pet keys (pet bar): pick a pet, again to send it // a bound key only casts (no browser quick-find on ' or /)
  if(e.key==='Tab'){e.preventDefault();tabTarget(e.shiftKey)} // PC tab-targeting (owner, Dec 10): js/ui.js tabTarget
  const k=e.key.toLowerCase();
  if(k==='c'||(k==='b'&&pcui())){if($('charUI').classList.contains('show'))escKey();else{charTab='char';charSel=null;openModal('charUI')}}
  if(e.code==='Space'){e.preventDefault();if(running)hop()} // a hop (UI4, owner Dec 16); H has the horse
  if(k==='h'&&!e.shiftKey)horseToggle();
  if(k==='z'&&!e.shiftKey)toggleSit(); // owner (Nov 29): Z sits and stands, like the Sit button
  if(k==='m'&&MM_ZONES[zoneId]){if($('mapUI').classList.contains('show'))escKey();else openMapScreen()}
});
window.addEventListener('keyup',e=>{if(e.code==='Space'&&!typing(e)&&slotForKey(e)<0)e.preventDefault();keys[e.key.toLowerCase()]=false}); // Space would press the last button you clicked again
// Switching windows (Alt+Tab) while holding W would leave you walking forever: let go of every key.
window.addEventListener('blur',()=>{for(const k in keys)keys[k]=false});
// Mouse wheel zooms the world, like a pinch on the phone. Trackpads send many tiny steps, so add them up to a notch.
{let acc=0;cv.addEventListener('wheel',e=>{e.preventDefault();acc+=e.deltaMode?e.deltaY*40:e.deltaY;
  if(Math.abs(acc)>=60){zoomStep(acc<0?1:-1);acc=0}},{passive:false})}
