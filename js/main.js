// Starts the game: the main loop, the start screen and class picker. Loaded last.
'use strict';
/* ---------- Loop ---------- */
let last=0,uiT=0;
// FPS counter (FPS1, owner Dec 15): frames drawn a second, in the minimap's top-left corner (the area's name runs along the bottom). Counted from the real frame clock
// and written only twice a second, and only when the number changes, so it costs nothing itself. Settings → More settings → Display.
const fpsEl=$('fps');let fpsN=0,fpsT=0,fpsTxt='';
function fpsTick(ts){const on=settings.fps&&!FILMING;
  if(!on||document.hidden||ts-last>1000){fpsN=0;fpsT=ts;if(!on&&fpsTxt){fpsTxt='';fpsEl.style.display='none'}return} // off, or back from a locked screen: start counting afresh
  fpsN++;const w=ts-fpsT;if(w<500)return;const f=Math.round(fpsN*1000/w);fpsN=0;fpsT=ts;
  // Beside the buttons when there's no minimap. Its place is read here, since the minimap moves with the frames above it.
  const m=$('mm'),b=$('topbtns'),mm=m.offsetParent!==null,t=f+(mm?'':'!')+'|'+(mm?m.offsetLeft+m.offsetTop:b.offsetLeft+b.offsetTop);if(t===fpsTxt)return;fpsTxt=t;
  fpsEl.textContent=f;fpsEl.className=f<30?'bad':f<45?'low':'';fpsEl.style.display='block';
  fpsEl.style.left=(mm?m.offsetLeft+4:b.offsetLeft-30)+'px';fpsEl.style.top=(mm?m.offsetTop+4:b.offsetTop)+'px'}
// How finely the world is painted (OPT1; WQ in js/render.js). 3 looks smoothest; 2 is about half the work, which matters where the
// browser paints without the graphics card. So once things settle: time a second and a half at 3, the same at 2, and keep 2 only if
// it's clearly faster. A screen that already keeps up shows no difference and stays at 3. Tried again when the window changes size.
const wqt={st:0,t:0,n:0,a:0};
function wqTick(ts){const W=wqt;if(W.st>3||FILMING||/[?&]debug\b/.test(location.search))return;
  if(!running||document.hidden||buildJob||prebuildQ.length||zoomEase||ts-last>400){if(W.st>1)WQ=3;W.st=0;W.t=0;W.n=0;return} // something else is going on: start over
  W.t+=ts-last;W.n++;
  if(W.st===0&&W.t>3000){W.st=1;W.t=W.n=0}
  else if(W.st===1&&W.t>1500){W.a=W.n/W.t;W.st=2;W.t=W.n=0;WQ=2}
  else if(W.st===2&&W.t>300){W.st=3;W.t=W.n=0}
  else if(W.st===3&&W.t>1500){if(W.n/W.t<W.a*1.15)WQ=3;W.st=4}}
window.addEventListener('resize',()=>{wqt.st=0;wqt.t=0;wqt.n=0;WQ=3});
function loop(ts){
  fpsTick(ts);wqTick(ts);const dt=Math.min(0.05,(ts-last)/1000||0);last=ts;fk=dt>0?Math.min(1,dt*60):1;
  // Each part runs inside crashGuard (js/crash.js): an error is reported and the next frame still comes (it used to freeze the game).
  requestAnimationFrame(loop);
  if(running&&!document.hidden&&!simState.busy){time+=dt;crashGuard(()=>{botTick();update(dt)},'update')} // the sim runs its own fixed steps
  if(running&&!document.hidden)crashGuard(buildTick,'build'); // areas next door, a few ms a frame (js/area.js, Build in slices)
  if(running&&!document.hidden&&!simState.busy)crashGuard(()=>spotTick(dt),'spot'); // resume where you left off (below)
  crashGuard(()=>netTick(dt),'net'); // multiplayer: keeps talking even while a window is open (js/net.js)
  crashGuard(render,'render');uiT+=dt;if(uiT>0.1){crashGuard(()=>{ui();pauseWatch();talkWatch()},'ui');uiT=0}
}
resize();buildControls();
// Test hook for automated checks: only when the page is opened with ?debug in the address.
if(location.search.indexOf('debug')>=0)window.__game={enterZone:enterZone,player:player,mobs:mobs,inv:inv,tileAt:tileAt,DOOR:DOOR,checkPortals:checkPortals,CLS:CLS,giveItem:giveItem,getPet:()=>pet,devAct:devAct,cast:cast,ABI:ABI,loadout:()=>loadout,runSim:runSim,runPace:runPace,runClimb:runClimb,simTable:simTable,simSummary:simSummary,seedRng:seedRng,zone:()=>zoneId,arenaMob:arenaMob,update:update,grounds:grounds,getDecoy:()=>decoy,runForkSim:runForkSim,forkTable:forkTable,getPet2:()=>pet2,forks:()=>forkPick,forkDue:forkDue,nearFire:nearFire,traps:traps,net:net,netHost:netHost,netJoin:netJoin,netSay:netSay,netClose:netClose,getRemote:()=>peers,partyN:n=>{if(n)partyN=n;return partyN},spellInfo:spellInfo,forkSide:forkSide,FORKS:()=>MYFORKS,BASE_AB:BASE_AB,AB:AB,CLASS:()=>C,openSpellCard:openSpellCard};
// Start screen (v0.38, UI breakdown 11, owner picked A). Tapping a class only shows it; Play does the work.
// Switching class still saves the choice and reloads (each class keeps its own level, bags and loadout), and a
// one-time flag in sessionStorage starts the game straight after the reload so it doesn't take a second Play.
let pickCls=CLS,started=false;
function progOf(k){const pg=store.get(k==='druid'?'ashfen-druid':'ashfen-prog-'+k,null);return pg&&pg.v===2?pg:null}
function renderPick(){
  $('clspick').innerHTML=Object.keys(CLASSES).map(k=>{const c=CLASSES[k],pg=progOf(k);
    return '<button data-cls="'+k+'" class="'+(k===pickCls?'sel':'')+'"'+(c.name.length>10&&c.name.indexOf(' ')<0?' style="font-size:10px"':'')+'>'+c.name+'<small>'+(pg?'Lv '+pg.lvl:c.role)+'</small></button>'}).join('');
  const c=CLASSES[pickCls],pg=progOf(pickCls);
  $('clsname').textContent=c.name+(pg?' · Lv '+pg.lvl:'');$('clstag').textContent=c.role+' · Solo: '+c.solo;$('clsdesc').textContent=c.blurb||c.desc;
  const cv=$('clscv'),im=mkRags(pickCls)||IMG.druid,x=cv.getContext('2d');cv.width=im.w;cv.height=im.h;x.imageSmoothingEnabled=false;x.drawImage(im.c,0,0);
  $('start').textContent=started&&pickCls===CLS?'Back to game':'Play '+c.name;
}
function openIntro(){pickCls=CLS;$('introx').style.display=started?'':'none';renderPick();$('intro').classList.add('show');running=false}
/* ---------- Resume where you left off (owner, Nov 29) ----------
   Each character remembers the area and spot it was in (its own key, 'ashfen-spot[-class]'), and the next session starts
   there instead of by Town 1's hearth. Saved on every change of area, every few seconds while you move, and when the
   page goes to the background (phones kill hidden tabs without warning, so pagehide/visibilitychange, not unload).
   Safe spots only: inside a dungeon (any instance) it saves the dungeon's door outside; in a fight or dead it saves just the
   area, so you come back at its normal way in. A spot that's no longer open ground (the map changed) also falls back to
   the way in. URL flags win: ?area=, ?level= and ?film start where they always did. The testing grounds, the old frozen
   crypt and the sim never touch it, so tests and the sim baseline are unchanged. */
const SPOTKEY=KEY('spot');
let spotT=0,spotZ=null,spotLast='',spotHold=false,spotDoor={}; // spotHold: DEV Wipe sets it so a reload can't write the spot back
// The way out of an instance: follow its exits floor by floor until one leads to an ordinary area ({z, from} = come out by
// the door that leads in). Found once per instance.
function instanceDoor(k){if(k in spotDoor)return spotDoor[k];let out=null;const seen={},q=[k];seen[k]=1;
  while(q.length&&!out){const c=q.shift(),M=MAPS[c],A=M&&buildArea(c);if(!A)continue;
    for(const e of A.exits){const t=e.to,TM=MAPS[t];if(!TM||seen[t]||!ZONE_OF[t])continue;if(!TM.instance){out={z:ZONE_OF[t],from:c};break}seen[t]=1;q.push(t)}}
  return spotDoor[k]=out}
function spotNow(){if(!started||simState.busy)return null;const k=AREA_OF[zoneId],A=k&&curArea();if(!A)return null; // arena, Old Zone: keep the last spot
  if(A.instance)return instanceDoor(k);
  if(player.dead>0||inCombat())return {z:zoneId};
  return {z:zoneId,x:Math.round(player.x),y:Math.round(player.y)}}
function saveSpot(){if(spotHold)return;const s=spotNow();if(!s)return;const j=JSON.stringify(s);if(j===spotLast)return;spotLast=j;store.set(SPOTKEY,s)}
function spotTick(dt){if(!started)return;spotT+=dt;if(zoneId!==spotZ){spotZ=zoneId;spotT=0;saveSpot();return}if(spotT>=3){spotT=0;saveSpot()}}
document.addEventListener('visibilitychange',()=>{if(document.hidden)saveSpot()});
window.addEventListener('pagehide',saveSpot);
// Where this session starts. Returns false when there's no usable saved spot (then Town 1 by the hearth, as before).
function resumeSpot(){const s=store.get(SPOTKEY,null);if(!s||typeof s.z!=='string')return false;const k=AREA_OF[s.z];
  if(!k||!MAPS[k]||MAPS[k].instance)return false;
  try{if(s.from&&MAPS[s.from])enterZone(s.z,s.from);else enterZone(s.z)}catch(e){return false}
  const A=curArea();if(!A)return false;
  if(typeof s.x==='number'&&typeof s.y==='number'){const tx=Math.floor(s.x/T),ty=Math.floor(s.y/T);
    // Same test the movement code uses (blocked() and deep water, js/fx.js moveToward), so any spot you could stand on counts;
    // never on a doorway though: it would fire at once.
    const ok=s.x>=4&&s.y>=8&&s.x<=WW-4&&s.y<=WH-2&&!blocked(s.x,s.y)&&tileAt(s.x-4,s.y)!==2&&tileAt(s.x+4,s.y)!==2&&tileAt(s.x,s.y-4)!==2&&!A.exits.some(e=>exitTrigger(A,e,tx,ty));
    if(ok){player.x=s.x;player.y=s.y;player.atExit=null;player.exitGuard=null;player.onTile=tileAt(player.x,player.y);
      if(pet){pet.x=player.x-10;pet.y=player.y+4}if(pet2){pet2.x=player.x+10;pet2.y=player.y+4}arriveSafe()}} // nothing jumps you here either
  log('You pick up where you left off.','#9aa');return true}
function startGame(){$('intro').classList.remove('show');running=true;if(started)return; // Change class → same class just resumes where you were
  started=true;log('Welcome, '+C.name+'.','#7dffa6');if(player.lvl>1)log('Progress restored: level '+player.lvl+'.','#9aa');
  const q=location.search,ua=/[?&]area=/.test(q);
  if(!ua&&!/[?&](level=|film\b)/.test(q)&&tutStart()){spotZ=zoneId;spotT=0;return} // a brand-new character: the wizard meets you (js/tutorial.js)
  if(ua||/[?&](level=|film\b)/.test(q)||!resumeSpot())enterZone(ZONE_OF[(q.match(/[?&]area=(\w+)/)||[])[1]]||'town'); // URL flags win; no saved spot: Town 1 by the hearth (v0.168)
  spotZ=zoneId;spotT=0;saveSpot()} // a waiting skill choice shows as a pulsing Menu (pauseWatch), never a window
(function(){
  renderPick();
  // What's new (owner, Dec 13): the newest 4 days of js/data/changes.js; the full list is changelog.html
  if(typeof CHANGES!=='undefined'){const esc=t=>t.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
    $('wnlist').innerHTML='<p class="wnall wntop"><a href="changelog.html" target="_blank" rel="noopener">All updates →</a></p>'+CHANGES.slice(0,4).map(d=>'<h3>'+esc(d.date)+'</h3><ul>'+d.items.map(i=>'<li>'+esc(i)+'</li>').join('')+'</ul>').join('')+'<p class="wnall"><a href="changelog.html" target="_blank" rel="noopener">All updates →</a></p>'}
  $('clspick').addEventListener('click',e=>{const b=e.target.closest('button[data-cls]');if(!b)return;pickCls=b.dataset.cls;renderPick()});
  $('introx').addEventListener('click',()=>{$('intro').classList.remove('show');running=true});
  if(!C.mana)document.querySelector('.bar.mp').style.display='none';
})();
// The game starts where this character left off (Resume, above), else in Town 1 by the hearth (v0.168); ?area=<map> starts in that area.
$('start').addEventListener('click',()=>{
  if(pickCls!==CLS){store.set('ashfen-class',pickCls);try{sessionStorage.setItem('ashfen-go','1')}catch(e){}location.reload();return}
  startGame()});
// After a class switch reload, go straight in.
(function(){let go=false;try{go=sessionStorage.getItem('ashfen-go')==='1';sessionStorage.removeItem('ashfen-go')}catch(e){}if(go)startGame()})();
requestAnimationFrame(t=>{last=t;loop(t)});
