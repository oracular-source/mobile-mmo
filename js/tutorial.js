// The wizard's tutorial (TU1): what happens when a brand-new character arrives. He meets you at the crossroads campfire, gives
// you the Seeing Stone and walks you into town in real time. Lines and route: js/data/tutorial.js; the talk panel: js/talk.js.
//
// tut.s is the step: '' (not in it), 'hi' (first lines), 'ask' (I know / Show me, second character on), 'skip', 'stone', 'walk',
// 'gems', 'done'. Saved per character (ashfen-tut...), so closing the game picks up at the same step. A step's talk that gets cut
// off (you walk away, or die) starts again at the line you were on when you come back to him.
// Looks only and yours alone: nothing is sent to other players, and no dice are rolled.
//
// THE PILOT (Dec 15): new characters don't get it yet (TUT_LIVE). Open the game with ?tut for a first character's opening or
// ?tut=2 for a second character's (the skip question). Test runs save nothing about the tutorial and give a stone or ring only if you have none.
'use strict';
const TUT_LIVE=false,tutTest=(/[?&]tut(?:=(\d))?/.exec(location.search)||null);
const tut={s:'',i:0,t:0,line:0,farT:0,nagT:0,held:false};
const tutOn=()=>tut.s!==''&&tut.s!=='done';
const tutSave=()=>{if(!tutTest)store.set(KEY('tut'),{s:tut.s})};
function tutGo(s){tut.s=s;tut.i=0;tut.t=0;tut.line=0;tut.farT=0;tutSave()}
// A second character: someone else on this phone has been through it (or is from before there was a tutorial).
const tutSkippable=()=>tutTest?tutTest[1]==='2':Object.keys(CLASSES).some(k=>{if(k===CLS||!progOf(k))return false;const v=store.get(k==='druid'?'ashfen-tut':'ashfen-tut-'+k,null);return !v||v.s==='done'});
// Called as the game starts, before you're placed. True = the tutorial places you itself.
function tutStart(){if(simState.busy)return false;
  if(!tutTest){const v=store.get(KEY('tut'),null);
    if(v){tut.s=v.s;return ['hi','ask','skip','stone'].includes(v.s)&&(tutArrive(),true)} // mid-walk: carry on from where you are
    if(!TUT_LIVE||progOf(CLS)||store.get(SPOTKEY,null))return false}
  tutGo('hi');tutArrive();return true}
function tutArrive(){enterZone('cross');player.x=TUT.you[0]*T;player.y=TUT.you[1]*T;player.dir=1;player.atExit=player.exitGuard=null;
  tut.i=0;tutWiz(TUT.him)}

/* ---------- The wizard himself ---------- */
// At the crossroads he's a visitor (added here, gone once he's through the gate); in town he's the one who lives there.
const tutFind=()=>{const A=curArea();return A&&A.folk&&A.folk.find(n=>n.folk==='wizard')||null};
function tutWiz(at){const A=curArea();let n=tutFind();if(!n){n={folk:'wizard',name:TOWNSFOLK.wizard.name,ph:0,visit:1};(A.folk=A.folk||[]).push(n)}
  n.walk=null;n.x=at[0]*T;n.y=at[1]*T;return n}
function tutLeave(A){if(A&&A.folk)A.folk=A.folk.filter(n=>n.folk!=='wizard')}
const tutRoute=()=>zoneId==='cross'?TUT.cross:zoneId==='town'?TUT.town:null;

/* ---------- Talking ---------- */
function tutTalk(n,lines,then,opts){const from=Math.min(tut.i,lines.length-1),s=tut.s;
  talkOpen(n,lines.slice(from),Object.assign({onDone:(ok,b)=>{if(tut.s!==s)return;if(ok){tut.i=0;then(b)}}},opts));
  tut.base=from}
function tutStone(){if(!wiz.orb){wiz.orb=1;wiz.seen=1;saveWiz()}
  sfx('loot_orb');burst(player.x,player.y-12,RAR.orb,14,true);banner('Seeing Stone','The wizard can reach you now',RAR.orb);
  log('The wizard gives you a Seeing Stone. It sits at the start of your quest line, under your health.',RAR.orb,'main')}
const tutRing=()=>'tring_'+(TUT.ring.int.includes(CLS)?'int':'str');
function tutGiveRing(e){const id=tutRing();if(Object.values(inv.equip).includes(id)||inv.bags.some(b=>b&&b.id===id))return;
  if(!inv.equip.ring){inv.equip.ring=id;inv.ench.ring=e;delete inv.lv.ring;log('You put on the '+enchName(ITEMS[id],e)+'.',RAR.common,'main')}
  else{giveItem(id,1,0,0,true);const b=inv.bags.find(b=>b&&b.id===id);if(b&&e)b.e=e}
  saveInv()}
function tutGifts(){if(tut.held)return;tut.held=true;tutStone();if(tut.s==='skip')tutGiveRing(2)} // once, as he says it
function tutSay(n){ // open (or pick up again) the talk this step is on
  if(tut.s==='hi')tutTalk(n,TUT.hi,()=>{tutGo(tutSkippable()?'ask':'stone');tutSay(n)});
  else if(tut.s==='ask')tutTalk(n,[TUT.ask],b=>{tutGo(b===0?'skip':'stone');tutSay(n)},{buttons:TUT.askBtn});
  else if(tut.s==='skip')tutTalk(n,TUT.skip,()=>{tutGifts();if(!tutTest){wiz.gift=1;saveWiz()}folkWalk(n,TUT.cross.slice(1).concat(TUT.alone),0,()=>tutLeave(AREAS.crossroads));tutEnd()});
  else if(tut.s==='stone'){tutGifts();tutTalk(n,TUT.stone,()=>tutGo('walk'))}
  else if(tut.s==='gems')tutTalk(n,TUT.gems,()=>{tutEnd();folkWalk(n,TUT.home);
    log('That is as far as the wizard\'s tour goes for now. The gem cutter, the smith, the bank and the rest come next.','#ffd27a','main')})}
function tutEnd(){tut.s='done';tutSave();tutMark(null);questMark()}

/* ---------- Every tick (js/update.js) ---------- */
function tutTick(dt){if(!tutOn()||player.dead>0)return;
  const n=tutFind(),R=tutRoute();
  if(talk&&tut.base!==undefined&&talk.lines[0].who===n)tut.i=Math.max(tut.i,tut.base+talk.i); // where to pick up if it's cut off
  if(tut.s==='skip'&&tut.i>=1)tutGifts();
  if(tut.s!=='walk'&&tut.s!=='gems'){ // the crossroads scene
    if(zoneId==='cross'){const w=n||tutWiz(TUT.him);tutMark(w);if(!talk&&dist(player,w)<60)tutSay(w)}
    return}
  // The walk. He leads; you fall behind, he stops and waits. You go into town ahead of him and he's just inside the gate.
  tut.t+=dt;
  if(zoneId==='town')tutLeave(AREAS.crossroads);
  if(R&&tut.s==='walk'){let w=n;
    if(zoneId==='cross'&&!w&&!tut.through)w=tutWiz(tutNear(R));
    if(w&&!w.walk&&tut.led!==zoneId){tut.led=zoneId;
      const i=zoneId==='town'?0:tutNearI(R,w);tutWiz(zoneId==='town'?R[0]:[w.x/T,w.y/T]);
      folkWalk(w,R.slice(i+1),PSPEED,()=>{if(zoneId==='town')tutGo('gems');else tut.through=1})} // he stands just inside the gate until you're over the line too
    if(w&&w.walk){const d=dist(player,w);w.walk.hold=d>(w.walk.hold?TUT.go:TUT.wait)}
    const L=TUT.walk[tut.line];if(L&&tut.t>=L.at&&w&&!talk){tut.line++;talkOpen(w,L.text,{auto:TUT.walkRead})}}
  const w=tutFind();tutMark(w);
  if(tut.s==='gems'){if(w&&!talk&&dist(player,w)<60)tutSay(w);else if(w&&zoneId==='town')return tutLost(dt,w)}
  else tutLost(dt,w)}
const tutNearI=(R,p)=>{let b=0,bd=1e9;R.forEach((q,i)=>{const d=Math.hypot(q[0]*T-p.x,q[1]*T-p.y);if(d<bd){bd=d;b=i}});return Math.min(b,R.length-2)};
const tutNear=R=>R[tutNearI(R,player)];
// Wandered off: he calls you back through the stone, now and then.
function tutLost(dt,w){const off=w?dist(player,w)>TUT.far:!(tut.through&&zoneId==='cross'&&player.y>30*T);
  tut.farT=off?tut.farT+dt:0;tut.nagT-=dt;
  if(tut.farT>TUT.farT&&tut.nagT<=0&&!talk&&!inCombat()){tut.nagT=25;tutCall()}}
function tutCall(){talkOpen({folk:'wizard',name:TOWNSFOLK.wizard.name},TUT.lost,{auto:TUT.walkRead+1})}
// Tapping him, or the stone, while he's showing you round.
function tutTap(n){if(!talk)tut.s==='walk'?talkOpen(n,TUT.walk[0].text,{auto:TUT.walkRead}):tutSay(n)}
function tutStoneTap(){const w=tutFind();if(w&&dist(player,w)<TUT.far)tutTap(w);else tutCall()}
// Where he is on the minimap and the map (an arrow on the rim when he's off it). With him through the gate, the gate is the place to go.
function tutMark(w){if(typeof mapMarks==='undefined')return;let m=mapMarks.find(q=>q.tut);
  const at=w?{area:zoneId,x:Math.floor(w.x/T),y:Math.floor(w.y/T)}:tutOn()?tut.s==='walk'&&!tut.through||tut.s==='hi'||tut.s==='ask'||tut.s==='stone'?{area:'cross',x:25,y:29}:{area:'cross',x:25,y:40}:null;
  if(!at){if(m)mapMarks.splice(mapMarks.indexOf(m),1);return}
  if(!m)mapMarks.push(m={tut:1,label:'The wizard',col:'#c9b6ff'});Object.assign(m,at)}
// The quest line under your frame says what he wants of you; his real quests start when the tour is over.
const tutGoal=()=>tut.s==='walk'?'Follow the wizard':tut.s==='gems'?'See the gem cutter':'Talk to the wizard';
