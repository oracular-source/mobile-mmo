// Starts the game: the main loop, the start screen and class picker. Loaded last.
'use strict';
/* ---------- Loop ---------- */
let last=0,uiT=0;
// FPS counter (FPS1, owner Dec 15): frames drawn a second, in the minimap's top-left corner (the area's name runs along the bottom). Counted from the real frame clock
// and written only twice a second, and only when the number changes, so it costs nothing itself. Settings → More settings → Display.
const fpsEl=$('fps');let fpsN=0,fpsT=0,fpsTxt='';
fpsEl.addEventListener('click',()=>perfCopy()); // with a mouse: click the number to copy the speed report (css/corner.css keeps a thumb from doing it)
// FPS3 (owner, Dec 18: "I can't copy the report on mobile"): on a phone, hold your thumb on the number for half a second. A quick
// tap still opens the map as before (the number sits on the minimap's corner), so it can't happen by accident.
let fpsHold=0; // when the press on the number began (0 = none). Copying waits for the lift: a phone only lets a page share or copy then.
mmEl.addEventListener('pointerdown',e=>{fpsHold=0;if(fpsEl.style.display==='none'||!fpsEl.offsetWidth)return;
  const r=fpsEl.getBoundingClientRect();if(e.clientX<r.left-6||e.clientX>r.right+6||e.clientY<r.top-6||e.clientY>r.bottom+6)return;
  fpsHold=performance.now();setTimeout(()=>{if(fpsHold&&performance.now()-fpsHold>=480)try{floatText(player.x,player.y-26,'Let go to copy the FPS report','#d8d4ca')}catch(_){}},500)},true);
mmEl.addEventListener('pointerup',e=>{const t=fpsHold;fpsHold=0;if(!t||performance.now()-t<500)return;mmPress=null;perfCopy()},true); // held: copy, and don't open the map
mmEl.addEventListener('pointercancel',()=>{fpsHold=0},true);
function fpsTick(ts){const on=settings.fps&&!FILMING;
  if(!on||document.hidden||ts-last>1000){fpsN=0;fpsT=ts;if(!on&&fpsTxt){fpsTxt='';fpsEl.style.display='none'}return} // off, or back from a locked screen: start counting afresh
  fpsN++;const w=ts-fpsT;if(w<500)return;const f=Math.round(fpsN*1000/w);fpsN=0;fpsT=ts;
  // Beside the buttons when there's no minimap. Its place is read here, since the minimap moves with the frames above it.
  const m=$('mm'),b=$('topbtns'),mm=m.offsetParent!==null,t=f+(mm?'':'!')+'|'+(mm?m.offsetLeft+m.offsetTop:b.offsetLeft+b.offsetTop);if(t===fpsTxt)return;fpsTxt=t;
  fpsEl.textContent=f;fpsEl.className=f<30?'bad':f<45?'low':'';fpsEl.style.display='block';
  fpsEl.style.left=(mm?m.offsetLeft+4:b.offsetLeft-30)+'px';fpsEl.style.top=(mm?m.offsetTop+4:b.offsetTop)+'px'}
function loop(ts){
  fpsTick(ts);perfFrame(ts,ts-last);const dt=Math.min(0.05,(ts-last)/1000||0);last=ts;fk=dt>0?Math.min(1,dt*60):1;
  // Each part runs inside crashGuard (js/crash.js): an error is reported and the next frame still comes (it used to freeze the game).
  requestAnimationFrame(loop);
  if(running&&!document.hidden&&!simState.busy){time+=dt;perfClk=performance.now();crashGuard(()=>{botTick();update(dt)},'update');perfAdd(0)} // the sim runs its own fixed steps
  if(running&&!document.hidden){perfClk=performance.now();crashGuard(buildTick,'build');perfAdd(1)} // areas next door, a few ms a frame (js/area.js, Build in slices)
  if(running&&!document.hidden&&!simState.busy)crashGuard(()=>spotTick(dt),'spot'); // resume where you left off (below)
  perfClk=performance.now();crashGuard(()=>netTick(dt),'net');perfAdd(2); // multiplayer: keeps talking even while a window is open (js/net.js)
  crashGuard(render,'render');perfAdd(6);uiT+=dt;if(uiT>0.1){crashGuard(()=>{ui();pauseWatch();talkWatch()},'ui');uiT=0;perfAdd(7)}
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
  const dl=$('delchar');delArmed=false;dl.classList.remove('armed');dl.style.display=pg?'':'none';dl.textContent='Delete this '+c.name;
}
/* ---------- Delete a character (DEL1, owner Dec 20: "I want to restart on some characters") ----------
   Each class has one character; deleting it wipes only that class's own saves (its level, bags, gear, loadout, quests, soul,
   spot, map, horse, tutorial), so its next Play starts fresh at level 1. The shared bank and settings stay. Two taps, since it
   can't be undone. Deleting the character you're playing reloads with saving held off, so nothing writes it back. */
let delArmed=false;
const CHAR_KEYS=['explored','forks','horse','inv','loadout','loot','quest','soul','spot','tut','wiz']; // every KEY('...') in js/
function charKeys(k){const own=n=>k==='druid'?'ashfen-'+n:'ashfen-'+n+'-'+k,L=CHAR_KEYS.map(own);L.push(k==='druid'?'ashfen-druid':'ashfen-prog-'+k);
  if(k!=='druid')store.keys().forEach(x=>{if(x.indexOf('ashfen-')===0&&x.slice(-k.length-1)==='-'+k&&L.indexOf(x)<0)L.push(x)}); // anything else saved per class
  return L}
function deleteChar(k){charKeys(k).forEach(x=>store.del(x));
  if(k===CLS){spotHold=true;if(typeof MM!=='undefined')MM.dirty=false;location.reload();return}
  renderPick()}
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
  // FFX1 (owner, Dec 15): his Firefox drew without the graphics card and the game lagged until he switched it on. Say so, once.
  // "Type performance in the search box" instead of a menu path: Firefox has moved that setting between versions.
  if((softCanvas||/[?&]gpunote/.test(location.search))&&!store.get('ashfen-gpunote')){
    $('gpunote').firstElementChild.textContent=/Firefox/.test(navigator.userAgent)?
      "The game may run slowly: Firefox isn't using your graphics card. Open Firefox Settings and type performance in the search box. Turn on hardware acceleration (untick the recommended settings first if you see that box), then restart Firefox. Or play in Chrome.":
      "The game may run slowly: this browser isn't using your graphics card. Turn on hardware acceleration in its settings and restart it, or try another browser.";
    $('gpunote').style.display='';$('gpux').addEventListener('click',()=>{store.set('ashfen-gpunote','1');$('gpunote').style.display='none'})}
  $('clspick').addEventListener('click',e=>{const b=e.target.closest('button[data-cls]');if(!b)return;pickCls=b.dataset.cls;renderPick()});
  $('delchar').addEventListener('click',()=>{const c=CLASSES[pickCls],pg=progOf(pickCls);if(!pg)return;
    if(!delArmed){delArmed=true;$('delchar').classList.add('armed');$('delchar').textContent='Tap again to delete your level '+pg.lvl+' '+c.name+' for good';return}
    deleteChar(pickCls)});
  $('introx').addEventListener('click',()=>{$('intro').classList.remove('show');running=true});
  if(!C.mana)document.querySelector('.bar.mp').style.display='none';
})();
// The game starts where this character left off (Resume, above), else in Town 1 by the hearth (v0.168); ?area=<map> starts in that area.
const pressPlay=()=>{
  if(musAsk(pressPlay))return; // first time on this device: music on or off? (js/music.js)
  if(pickCls!==CLS){store.set('ashfen-class',pickCls);try{sessionStorage.setItem('ashfen-go','1')}catch(e){}location.reload();return}
  startGame()};
$('start').addEventListener('click',()=>pressPlay());
// After a class switch reload, go straight in.
(function(){let go=false;try{go=sessionStorage.getItem('ashfen-go')==='1';sessionStorage.removeItem('ashfen-go')}catch(e){}if(go)startGame()})();
requestAnimationFrame(t=>{last=t;loop(t)});
// LOAD1: every file ran, all the way to this last line. The small script at the top of index.html checks for it.
if(window.__boot)__boot.ready=true;$('start').disabled=false;

// UPD1 (owner, Dec 18: new versions took a while to reach his phone). The page itself can be kept for up to ten minutes by the
// phone (GitHub Pages), so a new version only shows up once that runs out. On the start screen we ask the site for the newest
// page, skipping every cache; if its version is newer, an Update button appears. Updating loads the page by a fresh address, so
// the phone has to fetch it, and the new page's ?v= tags bring the new game files with it. Start screen only (owner, Dec 18).
const VER_NOW=((document.body.innerHTML.match(/Prototype v([\d.]+)/)||[])[1])||'';
function updateNow(){const q=location.search.replace(/[?&]u=\d+/,'').replace(/^&/,'?');location.replace(location.pathname+(q?q+'&':'?')+'u='+Date.now())}
function updateCheck(){if(/[?&](debug|film)\b/.test(location.search)||typeof fetch!=='function')return;
  fetch('index.html?nc='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{const v=((t.match(/Prototype v([\d.]+)/)||[])[1])||'';
    const b=$('updnew');if(!b||!v||v===VER_NOW)return;b.textContent='Update to v'+v;b.style.display='';b.onclick=updateNow}).catch(()=>{})}
updateCheck();document.addEventListener('visibilitychange',()=>{if(!document.hidden)updateCheck()});
