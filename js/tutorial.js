// The wizard's tutorial (TU1): what happens when a brand-new character arrives. He meets you at the crossroads campfire, gives
// you the Seeing Stone, walks you into town in real time and right up to everyone who lives there. At the gem cutter you put on
// a ring and enchant it twice, by doing it. The first quest comes last. Lines and routes: js/data/tutorial.js; the talk panel: js/talk.js.
//
// tut.s is the step: '' (not in it), 'hi' (first lines), 'ask' (I know / Show me, second character on), 'skip', 'stone',
// 'walk' (he leads the way to stop tut.n), 'stop' (everyone talks there), 'done'. Saved per character (ashfen-tut...), so
// closing the game picks up at the same step. A talk that gets cut off (you walk away, or die) starts again from its first
// line when you come back (owner, Dec 15: like a normal MMO); what you've already done in a lesson skips itself.
// Looks only and yours alone: nothing is sent to other players, and no dice are rolled.
//
// Live for every new character since Dec 15 (owner: "good to ship"); characters from before carry on where they were. Never on
// the headless tools' pages (?debug). Test links: ?tut plays it as a first character, ?tut=2 as a second one (the skip question). They start a fresh character that is never saved (TUT_TEST in js/save.js).
'use strict';
const TUT_LIVE=true;
const tut={s:'',n:0,i:0,t:0,line:0,farT:0,called:{},held:false,led:'',glow:null};
const tutOn=()=>tut.s!==''&&tut.s!=='done';
const tutSave=()=>store.set(KEY('tut'),{s:tut.s,n:tut.n,i:tut.i,c:tut.called});
function tutGo(s,n){tut.s=s;if(n!==undefined)tut.n=n;tut.i=0;tut.farT=0;tut.led='';tutSave()}
const tutStop=()=>TUT.tour[tut.n];
// A second character: someone else on this phone has been through it (or is from before there was a tutorial).
const tutSkippable=()=>TUT_TEST?TUT_TEST[1]==='2':Object.keys(CLASSES).some(k=>{if(k===CLS||!progOf(k))return false;const v=store.get(k==='druid'?'ashfen-tut':'ashfen-tut-'+k,null);return !v||v.s==='done'});
// Called as the game starts, before you're placed. True = the tutorial places you itself.
function tutStart(){if(simState.busy)return false;
  const v=store.get(KEY('tut'),null);
  if(v){tut.s=v.s;tut.called=v.c||{};tut.n=Math.max(0,Math.min(TUT.tour.length-1,v.n|0));tut.i=0;return ['hi','ask','skip','stone'].includes(v.s)&&(tutArrive(),true)} // past that: carry on from where you are
  if(!TUT_TEST&&(!TUT_LIVE||/[?&]debug\b/.test(location.search))||progOf(CLS)||store.get(SPOTKEY,null))return false;
  if(TUT_TEST)log('Test run: a fresh character. Nothing you do here is saved.','#ffd27a','main');
  tutGo('hi',0);tutArrive();return true}
function tutArrive(){enterZone('cross');player.x=TUT.you[0]*T;player.y=TUT.you[1]*T;player.dir=1;player.atExit=player.exitGuard=null;
  tut.i=0;tutWiz(TUT.him)}

/* ---------- The wizard himself ---------- */
// At the crossroads he's a visitor (added here, gone once he's through the gate); in town he's the one who lives there.
const tutSee=k=>{const A=curArea();return A&&A.folk&&A.folk.find(n=>n.folk===k)||null},tutFind=()=>tutSee('wizard');
function tutWiz(at){const A=curArea();let n=tutFind();if(!n){n={folk:'wizard',name:TOWNSFOLK.wizard.name,ph:0,visit:1};(A.folk=A.folk||[]).push(n)}
  n.walk=null;n.x=at[0]*T;n.y=at[1]*T;return n}
function tutLeave(A){if(A&&A.folk)A.folk=A.folk.filter(n=>n.folk!=='wizard')}
const tutEndOf=n=>{const w=TUT.tour[n].way;return w[w.length-1]}; // where he stands at stop n

/* ---------- Talking ---------- */
function tutTalk(n,lines,then,opts){const s=tut.s;tut.i=0;
  talkOpen(n,lines,Object.assign({onDone:(ok,b)=>{if(tut.s!==s)return;if(ok){tut.i=0;then(b)}}},opts));
  if(talk)talk.tut=0} // ours: which of the step's lines it started at
const tutLine=()=>tut.s==='stop'&&talk&&talk.tut!==undefined?tutStop().lines[talk.tut+talk.i]||null:null; // the tour line on screen
function tutSay(n){ // open (or pick up again) the talk this step is on
  if(tut.s==='hi')tutTalk(n,TUT.hi,()=>{tutGo(tutSkippable()?'ask':'stone');tutSay(n)});
  else if(tut.s==='ask')tutTalk(n,[TUT.ask],b=>{tutGo(b===0?'skip':'stone');tutSay(n)},{buttons:TUT.askBtn});
  else if(tut.s==='skip')tutTalk(n,TUT.skip,()=>{tutGifts();wiz.gift=wiz.gemTip=1;saveWiz();folkWalk(n,TUT.cross.slice(1).concat(TUT.alone),0,()=>tutLeave(AREAS.crossroads));tutEnd()});
  else if(tut.s==='stone'){tutGifts();tutTalk(n,TUT.stone,()=>{tut.t=0;tut.line=0;tut.through=0;tutGo('walk',0)})}
  else if(tut.s==='stop')tutTalk(n,tutStop().lines.map(l=>({who:l.who&&tutSee(l.who)||n,text:l.open&&charSel&&charSel.slot==='ring'?l.open:l.text,wait:!!l.do,act:l.act})),()=>{
    if(tut.n<TUT.tour.length-1)tutGo('walk',tut.n+1);
    else{wiz.gift=1;saveWiz();folkWalk(n,TUT.home);tutEnd()}})}
function tutEnd(){tutGo('done');tutGlow(null);tutMark(null);questMark();
  if(TUT_TEST)log('That was the tutorial. To play your own characters, open the game without ?tut.','#ffd27a','main')}

/* ---------- What he gives you ---------- */
function tutStone(){if(!wiz.orb){wiz.orb=1;wiz.seen=1;saveWiz()}
  sfx('loot_orb');burst(player.x,player.y-12,RAR.orb,14,true);banner('Seeing Stone','The wizard can reach you now',RAR.orb,true);
  log('The wizard gives you a Seeing Stone. It sits at the start of your quest line, under your health.',RAR.orb,'main')}
const tutRing=()=>'tring_'+(TUT.ring.int.includes(CLS)?'int':'str');
const tutBagRing=()=>inv.bags.findIndex(b=>b&&b.id===tutRing()),tutWorn=()=>inv.equip.ring===tutRing();
function tutGifts(){if(tut.held)return;tut.held=true;tutStone(); // the stone once, as he says it; with it the ring if you skipped the tour
  if(tut.s==='skip'&&!tutWorn()&&tutBagRing()<0){const id=tutRing();
    if(!inv.equip.ring){inv.equip.ring=id;inv.ench.ring=2;delete inv.lv.ring;log('You put on the '+enchName(ITEMS[id],2)+'.',RAR.common,'main')}
    else if(giveItem(id,1,0,0,true)){const b=inv.bags[tutBagRing()];if(b)b.e=2}
    saveInv()}}
// The ring and the orbs he's handed over so far. Checked all through the gem cutter's lesson, so selling, breaking down or
// losing one can't leave you stuck: you get another.
function tutHand(l){const L=tutStop().lines,at=L.indexOf(l),past=g=>at>=L.findIndex(q=>q.give===g);
  if(!tutStop().teach||at<0)return;
  if(past('ring')&&!tutWorn()&&tutBagRing()<0&&tutRoom(tutRing())){inv.bags.some((b,i)=>b===null&&(inv.bags[i]={id:tutRing(),n:1}));newLoot=true;saveInv();tutShow();
    if(!tut.ring){tut.ring=1;banner(ITEMS[tutRing()].name,'A ring from the wizard, in your bags',RAR.common);sfx('loot_orb');burst(player.x,player.y-12,RAR.common,10,true)}}
  const need=past('orbs')?2-(tutWorn()&&inv.ench.ring||0)-bagCount('orb1'):0;
  if(need>0&&tutRoom('orb1')){giveItem('orb1',need,0,0,false,true);saveInv();tutShow();
    if(!tut.orbs){tut.orbs=1;sfx('loot_orb');if(!$('charUI').classList.contains('show'))banner('2 Enchant Orbs','In your bags',RAR.orb)}}}
const tutRoom=id=>inv.bags.includes(null)||id==='orb1'&&bagCount(id)>0;
const tutShow=()=>{if($('charUI').classList.contains('show'))renderChar()};
const tutFree=()=>tut.s==='stop'&&!!tutStop().teach; // those two enchants cost no coin, and work wherever you stand by the stall

/* ---------- Teach by doing (owner, Dec 15) ---------- */
// Has the line on screen been done?
const tutBank=()=>tutOn()&&tut.s==='stop'&&!!tutStop().bank; // the bank opens wherever you stand by them
const tutDone=d=>d==='shut'?!$('charUI').classList.contains('show'):d==='bags'?tutWorn()||$('charUI').classList.contains('show'):d==='equip'?tutWorn():tutWorn()&&(inv.ench.ring||0)>=(d==='ench1'?1:2);
// What to tap next: it pulses until you do. Works out the way from wherever you are, so a wrong tap or a closed window only moves the glow.
function tutTarget(d){const ui=$('charUI'),q=s=>ui.querySelector(s);
  if(d==='shut')return q('.chead [data-close]');
  if(!ui.classList.contains('show'))return $('pframe');
  if(charTab!=='char')return q('#ctabs [data-tab="char"]');
  if(!tutWorn()){const i=tutBagRing();return charSel&&charSel.bag===i?q('[data-act="equip"]'):q('[data-act="pick"][data-i="'+i+'"]')}
  return charSel&&charSel.slot==='ring'?q('[data-act="enchant"]'):q('[data-slot="ring"]')}
function tutGlow(e){if(tut.glow===e)return;if(tut.glow)tut.glow.classList.remove('tutglow');tut.glow=e;
  if(e){e.classList.add('tutglow');if(e.closest('#cbox'))e.scrollIntoView({block:'nearest'})}}

/* ---------- Every tick (js/update.js) ---------- */
function tutTick(dt){if(!tutOn())return;if(player.dead>0){tutGlow(null);return}
  const n=tutFind();
  if(talk&&talk.tut!==undefined&&talk.tut+talk.i>tut.i)tut.i=talk.tut+talk.i; // how far he's got
  if(tut.s==='skip'&&tut.i>=1)tutGifts();
  if(['hi','ask','skip','stone'].includes(tut.s)){ // the crossroads scene
    if(zoneId==='cross'){const w=n||tutWiz(TUT.him);tutMark(w);if(!talk&&dist(player,w)<60)tutSay(w)}else tutMark(null);
    return}
  tut.t+=dt;
  if(zoneId==='town')tutLeave(AREAS.crossroads);
  const w=tut.s==='walk'?tutLead(n):zoneId==='town'?tutHost(n):null;
  tutMark(w);tutLost(dt,w)}
// The walk: he leads, and stops to wait when you fall behind. At the crossroads he walks through the gate and waits just
// inside; go into town ahead of him and he's already there.
function tutLead(w){const town=zoneId==='town',R=town?tutStop().way:zoneId==='cross'&&tut.n===0?TUT.cross:null;tutGlow(null);if(!R)return null;
  if(!town&&!w&&!tut.through)w=tutWiz(R[tutNearI(R,player)]);
  if(!w)return null;
  if(!w.walk&&tut.led!==zoneId){tut.led=zoneId; // sets off; after a break he starts from the stop before
    if(town)tutWiz(tut.n?tut.here===tut.n-1?[w.x/T,w.y/T]:tutEndOf(tut.n-1):R[0]);
    const i=town?(tut.n?0:1):tutNearI(R,w)+1;
    folkWalk(w,R.slice(i),PSPEED,()=>{if(town){tut.here=tut.n;tutGo('stop')}else tut.through=1})} // he stands just inside the gate until you're over the line too
  if(w.walk){const d=dist(player,w);w.walk.hold=d>(w.walk.hold?TUT.go:TUT.wait)}
  const L=tut.n===0&&TUT.walk[tut.line];if(L&&tut.t>=L.at&&!talk){tut.line++;talkOpen(w,L.text,{auto:TUT.walkRead})}
  return w}
// At a stop: they talk once you're there, and a line that teaches something waits until you've done it.
function tutHost(w){if(!w)return null;
  if(tut.here!==tut.n){tut.here=tut.n;tutWiz(tutEndOf(tut.n))} // the game was closed here: he's still at the same stop
  if(!talk&&dist(player,w)<60&&(tutStop().teach||tutStop().bank||!talkWin()))tutSay(w);
  const l=tutLine();
  if(l){tutHand(l);
    if(l.give==='close'&&tut.shut!==l){tut.shut=l;const c=$('charUI');if(c.classList.contains('show'))c.querySelector('[data-close]').click()}
    if(l.give==='bank'&&tut.shown!==l){tut.shown=l;charTab='bank';charSel=null;openModal('charUI')} // pops open by itself for a quick look
    if(l.bag&&tut.bagT!==l){tut.bagT=l;newLoot=true}
    if(l.do&&tutDone(l.do)){const nx=tutStop().lines[talk.tut+talk.i+1];if(nx&&nx.open&&charSel&&charSel.slot==='ring')talk.lines[talk.i+1].text=nx.open;talkNext();return w}
    // Right after Equip the ring's card is open with Enchant on it: say just that (the line before this one is a plain tap).
    const nx=tutStop().lines[talk.tut+talk.i+1];if(nx&&nx.open)talk.lines[talk.i+1].text=$('charUI').classList.contains('show')&&charSel&&charSel.slot==='ring'?nx.open:nx.text}
  tutGlow(l&&l.do?tutTarget(l.do):l&&l.bag?$('pframe'):null);
  return w}
const tutNearI=(R,p)=>{let b=0,bd=1e9;R.forEach((q,i)=>{const d=Math.hypot(q[0]*T-p.x,q[1]*T-p.y);if(d<bd){bd=d;b=i}});return Math.min(b,R.length-2)};
// Wandered off: he calls you back through the stone, once at the crossroads and once in town (owner, Dec 15: never repeat
// himself; the line is still in the chat, and the quest line says what to do). Tapping the stone asks him again.
function tutLost(dt,w){if(net.state==='on'&&net.role==='guest')return; // playing with a friend: he doesn't nag
  const off=w?dist(player,w)>TUT.far:!(tut.through&&zoneId==='cross'&&player.y>30*T);
  tut.farT=off?tut.farT+dt:0;const at=zoneId==='town'?'town':'out';
  if(tut.farT>TUT.farT&&!tut.called[at]&&!talk&&!inCombat()){tut.called[at]=1;tutSave();tutCall()}}
function tutCall(){talkOpen(wizWho0(),zoneId==='town'?TUT.lostTown:TUT.lost,{auto:TUT.walkRead+1})}
const wizWho0=()=>({folk:'wizard',name:TOWNSFOLK.wizard.name}); // a voice from afar
// Tapping him, the stone, or the one he's introducing, while he's showing you round. True = handled here.
function tutTap(n){if(!talk){if(tut.s==='walk')talkOpen(n,TUT.nag,{auto:2});else tutSay(n)}}
function tutFolk(n){if(n.folk==='wizard'){tutTap(n);return true}
  if(tut.s==='stop'&&tutStop().lines.some(l=>l.who===n.folk)){const w=tutFind();if(w)tutTap(w);return true}
  // Nobody else talks during the intro (owner, Dec 15): whoever has a window still opens it, without their line, and never over a talk.
  if(zoneId!=='town'&&zoneId!=='cross')return false;
  const win={stable:'stableUI',bank:'charUI',gems:'charUI',marrow:'charUI'}[n.folk];
  if(win&&!talk){if(win==='charUI'){charTab=n.folk==='bank'?'bank':'char';charSel=null}openModal(win)}
  return true}
function tutStoneTap(){const w=tutFind();if(w&&dist(player,w)<TUT.far)tutTap(w);else if(!talk)tutCall()}
// Where he is on the minimap and the map (an arrow on the rim when he's off it). When he's in the other area, the gate is the place to go.
function tutMark(w){if(typeof mapMarks==='undefined')return;let m=mapMarks.find(q=>q.tut);
  const at=!tutOn()?null:w?{area:zoneId,x:Math.floor(w.x/T),y:Math.floor(w.y/T)}:['hi','ask','skip','stone'].includes(tut.s)?{area:'cross',x:23,y:27}:{area:'cross',x:25,y:40};
  if(!at){if(m)mapMarks.splice(mapMarks.indexOf(m),1);return}
  if(!m)mapMarks.push(m={tut:1,label:'The wizard',col:'#c9b6ff'});Object.assign(m,at)}
// The quest line under your frame says what he wants of you; his real quests start when the tour is over.
const tutGoal=()=>tut.s==='walk'?'Follow the wizard':tut.s==='stop'?tutStop().goal:'Talk to the wizard';

/* ---------- Level 10: the stone calls (scene 9) ---------- */
// Never opens on its own, you may be mid-fight: one chime, and the stone pulses until you tap it. wiz.ten: 1 = calling, 2 = heard.
const tenDue=()=>wiz.ten===1&&!!wiz.orb;
function tutTen(){if(simState.busy||!wiz.orb||wiz.ten)return;wiz.ten=1;saveWiz();sfx('loot_orb')}
function tutTenTalk(){wiz.ten=2;saveWiz();talkOpen(wizWho0(),TUT.ten)}
