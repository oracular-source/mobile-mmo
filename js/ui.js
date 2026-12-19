// On-screen controls and menus: spell pad, side slots, arrange mode, spellbook, settings, character screen.
'use strict';
/* ---------- Input: spell grid and spell pad ---------- */
// Pad: tap the center for slot 1, or flick toward one of the five ring spells (or tap it).
// Ring order is clockwise from straight up, 72 degrees apart.
const SLOT_LABELS={pad:['Tap center','Flick up','Flick up-right','Flick down-right','Flick down-left','Flick up-left','Side bar top','Side bar bottom'],grid:['Top row left (main)','Top row right','Row 2 left','Row 2 right','Row 3 left','Row 3 right','Bottom row left','Bottom row right']};
// Grid button sizes (v0.29.1: owner found the v0.28 size, now Large, too big). Width, height, gap, font size.
// Portrait: Sit's bottom edge, and since v0.252 the spell grid's too. v0.253 (owner): both came down to halfway between
// the old grid bottom (~84 px on Medium) and the old Sit bottom (156 px): chat box bottom + height + 16 px gap.
const SIT_BASE=8+96+16;
const GRID_LIFT=1.6; // v0.41 (owner): spells up a bit more off the bottom edge (was 1)
// UI5 (owner, Dec 19): on an upright phone the sword, Menu and Mount sit under the spell grid, in the empty bottom corner, so
// the right side under the minimap stays open. Sideways, on a PC and with the round pad they stay where they were.
const btnsLow=()=>!LAND&&!pcui()&&settings.scheme==='grid';
const TGT_GAP=16; // v0.41 (owner): clear space between Back/Next and the spells so you don't hit a spell by mistake
const TGT_GAP_LAND=10; // sideways there's less height to spare
// Button size (owner, Dec 14 23:54): Small is what everyone starts on, since most players want their buttons smaller; Medium and
// Large are there for anyone who needs them. One setting sizes every button on the game screen: spells, Back / Next, Sit, pets,
// sword and Menu. Medium is at least 44 x 44 everywhere (a thumb's width); Small goes under on purpose.
const GRID_PX={S:[44,38,5,10],M:[54,50,6,11],L:[62,56,6,12]};
const BTN_PX={S:36,M:44,L:48},SIDE_PX={S:[42,36],M:[44,44],L:[50,46]}; // height of Back / Next, sword and Menu; Sit and the pet buttons
const btnH=()=>BTN_PX[settings.gridSize]||BTN_PX.S;
// Sideways on a phone the 4 rows are squeezed so Back / Next end below the minimap: room for 122 px above them if they stay
// 44 px tall, and 40 px rows only on a very short screen (a browser bar showing).
function gridRowH(H,G,MB){if(!LAND||innerHeight>=600)return H;
  return Math.min(H,Math.max(innerHeight<360?Math.min(40,H):Math.min(44,H),Math.floor((innerHeight-122-MB-btnH()-TGT_GAP_LAND)/4)-G))}
const PAD_PX={S:136,M:160,L:188}, FLICK_PX={short:22,normal:32,long:46};
let gest=null, arranging=false, arrSel=null, arrDrag=null;
const ctrl=$('controls'),ghost=$('ghost');
const slotOf=el=>el.dataset.slot==='c'?0:+el.dataset.slot;
// Spell icons (v0.50, UI breakdown 15, option B): the ability's shape from ICON_SHAPES drawn in its own colour
// with a near-black outline so it reads on the grey buttons. Abilities without an icon yet keep the old colour chip.
const iconCache={};
function iconURL(shape,col){
  const k=shape+col;if(iconCache[k])return iconCache[k];
  const c=[1,3,5].map(i=>parseInt(col.slice(i,i+2),16)),mix=(t,to)=>c.map(v=>Math.round(v+(to-v)*t));
  const tint={'#':c,'+':mix(.55,255),'o':mix(.35,0)};
  const cv=document.createElement('canvas');cv.width=cv.height=14;const x=cv.getContext('2d'),on=new Set();
  ICON_SHAPES[shape].forEach((r,y)=>[...r].forEach((ch,i)=>{if(tint[ch]){x.fillStyle='rgb('+tint[ch]+')';x.fillRect(i+1,y+1,1,1);on.add((i+1)+','+(y+1))}}));
  x.fillStyle='#101012'; // outline: every empty pixel touching the shape
  on.forEach(p=>{const[a,b]=p.split(',').map(Number);[[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dy])=>{if(!on.has((a+dx)+','+(b+dy)))x.fillRect(a+dx,b+dy,1,1)})});
  return iconCache[k]=cv.toDataURL();
}
// px = room for the icon in CSS pixels; snapped so each icon pixel is a whole number of screen pixels (stays crisp).
function iconHTML(a,px){
  if(!a.icon||!ICON_SHAPES[a.icon])return '<span class="ic" style="background:'+a.col+'"></span>';
  const d=(window.devicePixelRatio||1)*UIZ,s=Math.max(14,Math.floor(px*d/14)*14)/d;
  return '<img class="ic sp" src="'+iconURL(a.icon,a.col)+'" style="width:'+s+'px;height:'+s+'px" alt="">';
}
function slotHTML(i,showMana,px){
  const a=ABI[loadout[i]];
  if(!a)return '<span class="nil">empty</span>';
  // The cooldown parts come first so the stylesheet can dim the picture and name while a number is showing (they're drawn on top anyway).
  return '<span class="cd"></span><span class="cdt"></span>'+iconHTML(a,px||18)+'<span class="sn">'+a.short+'</span>'+(showMana&&a.mana?'<small class="nm">'+manaCost(a)+'</small>':'')+(showMana?'<small class="hk">'+slotKeyLabel(i)+'</small>':'');
}
let ctrlEls=[];
function buildControls(){
  ctrl.innerHTML='';
  ctrl.classList.toggle('arrange',arranging);
  const side=settings.left?'left':'right';
  logEl.style.left=settings.left?'auto':'6px';logEl.style.right=settings.left?'6px':'auto';
  if(settings.scheme==='grid'||pcui()){
    // EverQuest-style grid (v0.28): all 8 spells in one 2 x 4 block of square buttons, all the same size, in the thumb corner.
    // v0.29.1 (owner): read like a page, slot 1 (main, what Auto keeps casting) top left, then left to right, top to bottom.
    // The thumb rests a little high on the grid, so the first spells go on top. Arrange still moves anything anywhere.
    // Above it: Back and Next target, which cycle through nearby enemies in opposite directions.
    // v0.33.2 (owner): the grid sits one button higher off the bottom edge (GRID_LIFT buttons; owner may try 1.5).
    const [W,H0,G,FS]=GRID_PX[settings.gridSize]||GRID_PX.S,M=10,MB=LAND?(innerHeight>=600?84:M):SIT_BASE; // owner (Nov 29): the grid's bottom row lines up with the bottom of Sit on the other side (was M+GRID_LIFT rows); sideways on a short phone screen it stays at the edge (no room), on a PC it lines up with Sit's 84 too // sideways (v0.75): no lift, the screen is too short // M = side margin, MB = bottom margin
    const H=gridRowH(H0,G,MB);
    for(let i=0;i<8;i++){
      const row=Math.floor(i/2), onLeft=i%2===0; // row 0 = top
      const fromEdge=(side==='right')===onLeft?1:0; // distance in columns from the screen edge the grid hugs
      const b=document.createElement('div');b.className='gb'+(i===0?' main':'')+(ABI[loadout[i]]?'':' nospell');b.dataset.slot=i;
      b.style.cssText='width:'+W+'px;height:'+H+'px;font-size:'+FS+'px;bottom:'+(MB+(3-row)*(H+G))+'px;'+side+':'+(M+fromEdge*(W+G))+'px';
      b.innerHTML=slotHTML(i,true,Math.min(H-FS-7,W-22));
      b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;castSlot(i);flash(b);if(loadout[i])delete newSpells[loadout[i]];b.classList.remove('newsp')});
      ctrl.appendChild(b);
    }
    const tb=MB+4*(H+G)-G+(LAND?TGT_GAP_LAND:TGT_GAP+G),tw=W,th=btnH();
    [['tgtback','<i class="l"></i>Back',backTarget,settings.left?0:W+G],['nexttgt','Next<i class="r"></i>',nextTarget,settings.left?W+G:0]] /* Back always on the left, Next on the right */.forEach(([id,label,fn,off])=>{
      const t=document.createElement('button');t.id=id;t.className='gtb';t.innerHTML=label;
      t.style.cssText='bottom:'+tb+'px;'+side+':'+(M+off)+'px;width:'+tw+'px;height:'+th+'px;font-size:'+FS+'px';
      t.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;fn();flash(t)});
      ctrl.appendChild(t);
    });
    autoPill(side,0,true);
    document.body.classList.toggle('lowbtns',btnsLow());
    if(btnsLow()){ // under the grid, as wide as it: sword and Menu one spell-button wide each, a bit shorter than before; Mount a slim bar below
      // Owner, Dec 19 02:20: down in the very corner, Mount as a slim bar on top, the bigger sword and Menu right at the bottom edge.
      const tr=$('topbtns'),tg=$('toggles'),low=10,stack=30+G+18; // low: gap to the bottom edge; stack: the row (30) + gap + Mount (18)
      tr.style.cssText='top:auto;bottom:'+low+'px;'+side+':'+M+'px;'+(side==='left'?'right:auto;':'')+'width:'+(2*W+G)+'px;gap:'+G+'px';
      tg.style.cssText='display:'+(swordOpen?'block':'none')+';top:auto;bottom:'+(low+stack+6)+'px;'+side+':'+M+'px'+(side==='left'?';right:auto':'')}
    sideBar(settings.left?'right':'left',true); // only Sit on the far side: room for pet controls later
    if(typeof pcLay==='function')pcLay(); // the PC layout moves them (js/pc.js, loads later)
    ctrlEls=Array.from(ctrl.querySelectorAll('[data-slot]'));markNewSpells();return;
  }else if(settings.scheme==='pad'){
    const P=PAD_PX[settings.padSize]||160,ic=Math.round(P*0.27),cc=Math.round(P*0.34),R=P/2-ic/2-3;
    const pad=document.createElement('div');pad.id='pad';
    pad.style.cssText='width:'+P+'px;height:'+P+'px;bottom:12px;'+side+':12px';
    for(let i=1;i<6;i++){
      const ang=(i-1)*72*Math.PI/180, x=P/2+Math.sin(ang)*R-ic/2, y=P/2-Math.cos(ang)*R-ic/2;
      const d=document.createElement('div');d.className='pi';d.dataset.slot=i;
      d.style.cssText='width:'+ic+'px;height:'+ic+'px;left:'+x+'px;top:'+y+'px';d.innerHTML=slotHTML(i,false);pad.appendChild(d);
    }
    const c=document.createElement('div');c.id='padc';c.dataset.slot='c';
    c.style.cssText='width:'+cc+'px;height:'+cc+'px;left:'+(P-cc)/2+'px;top:'+(P-cc)/2+'px';
    c.innerHTML=slotHTML(0,false);
    pad.appendChild(c);
    pad.addEventListener('pointerdown',padDown);
    pad.addEventListener('pointermove',padMove);
    pad.addEventListener('pointerup',padUp);pad.addEventListener('pointercancel',()=>{gest=null});
    ctrl.appendChild(pad);
    autoPill(side,P+20);
  }
  // The Classic fan layout was removed in v0.29.1 (owner); it's in git history (v0.28.1, js/ui.js) if we ever want it back.
  sideBar(settings.left?'right':'left');
  ctrlEls=Array.from(ctrl.querySelectorAll('[data-slot]'));
  markNewSpells();
}
// A spell you just learned glows gold on the bar (B2, owner Dec 6: teach it when it happens) until you press it or ~12 s pass.
// Kept by id and re-marked on every rebuild, since buildControls redraws the buttons.
const newSpells={};
function markNewSpells(){const now=performance.now();
  for(const id in newSpells){if(newSpells[id]<now){delete newSpells[id];continue}
    const i=loadout.indexOf(id);if(i<0)continue;
    ctrl.querySelectorAll('[data-slot="'+(i===0?'c':i)+'"],[data-slot="'+i+'"]').forEach(el=>el.classList.add('newsp'))}}
function newSpell(id){newSpells[id]=performance.now()+12000;markNewSpells();setTimeout(()=>{delete newSpells[id];ctrl.querySelectorAll('.newsp').forEach(el=>{const sl=el.dataset.slot,j=sl==='c'?0:+sl;if(loadout[j]===id)el.classList.remove('newsp')})},12100)}
// Side column, on the other edge from the spells (left for right-handed players), stacked right
// above the chat box: slot 7, slot 8, then Sit. Shown in both joystick and tap-to-move.
// Kept to 2 spells so the screen never shows more than 8 ability buttons (a design rule).
// Sit lives here (not in a menu) because Necros sit a lot while the pet and DoTs do the work.
function sideBar(side,sitOnly){
  const sz=48,gap=8,base=LAND?84:SIT_BASE; // chat box bottom + height + gap, lifted 44px (v0.27.1 play-test: was too low); sideways (v0.75) just above the chat box
  // v0.30.2 (owner): Sit is a square in the same plain grey style as the spell grid, so both sides match, but smaller
  // (about 80% of a spell button) since the left side has less on it. Pet buttons will use this size later.
  const g=GRID_PX[settings.gridSize]||GRID_PX.S,[W,H]=SIDE_PX[settings.gridSize]||SIDE_PX.S,FS=g[3];
  const sit=document.createElement('button');sit.id='bsit';sit.className='gb';
  sit.style.cssText='width:'+W+'px;height:'+H+'px;bottom:'+base+'px;'+side+':10px;font-size:'+FS+'px;padding:0';
  sit.textContent=player.sit?'Stand':'Sit';
  sit.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();toggleSit()});
  ctrl.appendChild(sit);
  // v0.34 pet orders (owner pick B): Attack and Back off, stacked above Sit at Sit's size. Built for everyone but only
  // shown while a pet is out (render.js), so non-pet classes never see them and nothing else on this side moves.
  const G=g[2],pb0=sitOnly?base+H+(LAND?TGT_GAP_LAND:G+TGT_GAP):base+3*(sz+gap); // v0.41: a clear gap between Sit and the pet buttons // the old pad layout has slots 7-8 above Sit, so go above those
  [['bpetback','Back off',petBackOff,0],['bpetatk','Attack',petAttack,1]].forEach(([id,label,fn,k])=>{
    const b=document.createElement('button');b.id=id;b.className='gb petcmd';b.textContent=label;
    b.style.cssText='display:none;width:'+W+'px;height:'+H+'px;bottom:'+(pb0+k*(H+G))+'px;'+side+':10px;font-size:'+FS+'px;padding:0';
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;fn();flash(b)});
    ctrl.appendChild(b);
  });
  // Pet bar (owner, Nov 29): with two or more pets out, their portraits stack above Attack, with All just above Attack
  // (closest to the thumb). Tap a portrait to pick that pet; Attack and Back off then order only it. All orders every pet.
  // Filled in by petPickDraw (called from render.js ui()); it wraps into a second column if the screen is short (sideways).
  const pp=document.createElement('div');pp.id='petpick';pp.dataset.side=side;pp.dataset.w=W;pp.dataset.h=H;pp.dataset.g=G;
  pp.style.cssText='display:none;bottom:'+(pb0+2*(H+G)+G)+'px;'+side+':10px;gap:'+G+'px;flex-wrap:'+(side==='left'?'wrap':'wrap-reverse');
  ctrl.appendChild(pp);
  if(sitOnly)return;
  [6,7].forEach((i,k)=>{
    const b=document.createElement('div');b.className='fb side'+(loadout[i]?'':' empty');b.dataset.slot=i;
    b.style.cssText='width:'+sz+'px;height:'+sz+'px;bottom:'+(base+(2-k)*(sz+gap))+'px;'+side+':8px';
    b.innerHTML=slotHTML(i,true);
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;castSlot(i);flash(b);if(loadout[i])delete newSpells[loadout[i]];b.classList.remove('newsp')});
    ctrl.appendChild(b);
  });
}
// The sword button (UI1, owner Dec 13-14): "Pick next" = when your target dies, what happens next (taps cycle the same three
// choices as Settings), "Auto" = your main attack keeps casting, and the chat log. They're set between fights and most players
// rarely touch them, so they sit in a small panel behind the sword instead of on the screen.
const NEXT_TGT_ORDER=['off','pick','hit'];
const NEXT_TGT_SAY={off:'do nothing',pick:'select the next monster fighting you (no attack)',hit:'select and attack the next monster fighting you'};
const NEXT_TGT_HINT={off:'Nothing is selected for you.',pick:'Selects the nearest monster already fighting you or your group, but doesn\'t attack it (Auto waits until you tap it or cast). Good for group dungeons.',
  hit:'Selects the nearest monster already fighting you or your group and attacks it.'};
// Small pixel pictures for the buttons under the minimap, drawn from text like the game's other pictures.
const HUD_ICONS={sword:['........ww','.......www','......www.','.....www..','.g..www...','.ggwww....','..ggw.....','.b.gg.....','b.........'],
  menu:['wwwwwwwww','.........','.........','wwwwwwwww','.........','.........','wwwwwwwww'],
  chat:['.wwwwwwwww.','w.........w','w.wwwwwww.w','w.........w','w.wwwww...w','w.........w','.wwwwwwwww.','..ww.......','..w........'],
  horse:['..............ww..','.............wwww.','............bwwwww','...........bwww.ww','.b.wwwwwwwbwwww...','b.wwwwwwwwwwwww...','b.wwwwwwwwwwww....','b.wwwwwwwwwwww....','..www.ww..wwww....','..ww......ww.ww...','.ww......ww...ww..','.w.......w.....w..']},HUD_COL={w:'#e2dccb',g:'#8d8d96',b:'#9a6a3a'};
const hudIcon=(n,k=2)=>{const g=HUD_ICONS[n],w=g[0].length;return '<svg class="hi" width="'+w*k+'" height="'+g.length*k+'" viewBox="0 0 '+w+' '+g.length+'" shape-rendering="crispEdges" aria-hidden="true">'+
  g.map((r,y)=>[...r].map((c,x)=>HUD_COL[c]?'<path fill="'+HUD_COL[c]+'" d="M'+x+' '+y+'h1v1h-1z"/>':'').join('')).join('')+'</svg>'};
let swordOpen=false;
function toggleSword(open){swordOpen=open===undefined?!swordOpen:open;if(swordOpen&&logPanelOpen)toggleLogPanel(false);
  const t=$('toggles'),b=$('bsword');if(t)t.style.display=swordOpen?'block':'none';if(b){b.classList.toggle('open',swordOpen);b.setAttribute('aria-expanded',swordOpen?'true':'false')}}
// A tap anywhere else folds the panel away; the tap still does its own job (walk, target, cast).
document.addEventListener('pointerdown',e=>{if(swordOpen&&!e.target.closest('#toggles,#bsword'))toggleSword(false)},true);
function autoPill(side,bottom,noNext){
  // Under the minimap, together as wide as it: the sword (opens its panel) and Menu.
  document.documentElement.style.setProperty('--btn',btnH()+'px');const tr=document.createElement('div');tr.id='topbtns';ctrl.appendChild(tr);
  const sw=document.createElement('button');sw.id='bsword';sw.className='hudb';sw.setAttribute('aria-label','Combat and chat log');sw.innerHTML=hudIcon('sword');
  sw.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(!arranging)toggleSword()});
  tr.appendChild(sw);
  // While arranging, Menu reads Done so there's always a way out.
  const m=document.createElement('button');m.id='bmenu';m.setAttribute('aria-label',arranging?'Done':'Menu');m.innerHTML=arranging?'Done':hudIcon('menu');m.className='hudb'+(arranging?' on':'');
  m.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();toggleSword(false);if(arranging)setArranging(false);else openModal('menuUI')});
  tr.appendChild(m);
  // Mount: a slim third button under the two, only once you own a horse (mountBtnSync, js/mount.js). Placeholder look (owner, Dec 15).
  const mt=document.createElement('button');mt.id='mountbtn';mt.className='hudb';mt.style.display='none';mt.setAttribute('aria-label','Mount');mt.innerHTML=hudIcon('horse',1)+'<span>Mount</span>';
  mt.addEventListener('click',()=>{if(!arranging)horseToggle()});tr.appendChild(mt);setTimeout(()=>mountBtnSync(),0); // the other files may still be loading
  const pills=document.createElement('div');pills.id='toggles';ctrl.appendChild(pills);
  const row=(id,label,val,fn)=>{const b=document.createElement('button');b.id=id;pills.appendChild(b);
    const show=()=>{const v=val?val():null;b.className='swrow'+(v&&v!=='Off'?' on':'');b.innerHTML=label+(v?'<b>'+v+'</b>':'');if(v)b.setAttribute('aria-pressed',v!=='Off'?'true':'false')};show();
    // On release, not on press: the panel opens under the thumb that tapped the sword, so a press could fall through to a row.
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation()});b.addEventListener('click',e=>{e.stopPropagation();fn();show()})};
  row('nextpill','Pick next',()=>({off:'Off',pick:'On',hit:'On, and attack'})[settings.nextTgt]||'Off',()=>{
    settings.nextTgt=NEXT_TGT_ORDER[(NEXT_TGT_ORDER.indexOf(settings.nextTgt)+1)%3];saveSettings();log('When your target dies: '+NEXT_TGT_SAY[settings.nextTgt]+'.','#9aa')});
  row('autopill','Auto',()=>settings.autoCast?'On':'Off',()=>{settings.autoCast=!settings.autoCast;saveSettings();log('Auto attack '+(settings.autoCast?'on':'off')+'.','#9aa')});
  row('blog',hudIcon('chat')+'Chat log',null,()=>{toggleSword(false);toggleLogPanel(true)});
  toggleSword(swordOpen);
  if(noNext)return;
  // Next target: thumb-reachable, just above the spells. (Tab on a keyboard does the same.)
  const t=document.createElement('button');t.id='nexttgt';t.textContent='Next ⟳';
  t.style.cssText='position:absolute;bottom:'+bottom+'px;'+side+':16px;height:34px;padding:0 12px;font-size:12px;border-radius:17px;background:rgba(20,18,26,.88);border-color:#7a6a3a';
  t.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;nextTarget();flash(t)});
  ctrl.appendChild(t);
}
// Pet portraits (pet bar): rebuilt only when the set of pets changes; each frame just moves the health bars and the pick.
// A portrait is the pet's own picture, head and shoulders, at a whole-number scale with crisp pixels.
function petPortrait(q,i,W){
  const im=IMG[q.img||'pet']||IMG.pet,b=document.createElement('button');b.className='gb ppet';b.style.cssText='width:'+W+'px;height:'+W+'px';
  const s=Math.max(1,Math.min(3,Math.floor((W-6)/im.w))),rows=Math.min(im.h,Math.floor((W-9)/s)); // crop from the top: head first
  const c=document.createElement('canvas');c.width=im.w;c.height=rows;c.getContext('2d').drawImage(im.c,0,0);
  c.style.cssText='width:'+im.w*s+'px;height:'+rows*s+'px';
  b.appendChild(c);b.insertAdjacentHTML('beforeend','<span class="pn">'+(i+1)+'</span><small class="hk">'+petKeyLabel(i)+'</small><div class="hpb"><i></i></div>');
  b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;petPick(q);
    const pp=$('petpick');if(pp&&q.charm)pp._brk=pp._brk===q?null:q; // a charmed pet's portrait also shows (or hides) Break charm
    flash(b);petPickDraw()});
  return b}
// How far up the pet portraits may stack: just under whatever sits above them on their side of the screen.
function petPickTop(side){let y=0;
  (side==='right'?(btnsLow()?['mm']:['mm','topbtns']):LAND?[]:['pcol']).forEach(id=>{const e=$(id);if(e)y=Math.max(y,e.getBoundingClientRect().bottom/UIZ)});
  return y+6}
function petPickDraw(){
  const pp=$('petpick');if(!pp)return;const all=myPets(),show=(all.length>1||all.some(q=>q.charm))&&!player.dead; // a charmed pet alone shows too (Break charm)
  if(!show){if(pp.style.display!=='none')pp.style.display='none';petPick(petSel);return}
  if(pp.style.display!=='flex')pp.style.display='flex';
  const W=+pp.dataset.w,H=+pp.dataset.h;
  if(!pp._pets||pp._pets.length!==all.length||pp._pets.some((q,i)=>q!==all[i])){
    pp._pets=all.slice();pp.innerHTML='';
    const a=document.createElement('button');a.className='gb pall';a.innerHTML='All<small class="hk">'+petKeyLabel(PETKEYS_N-1)+'</small>';a.style.cssText='width:'+W+'px;height:'+H+'px';
    a.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;petPick(null);flash(a);petPickDraw()});
    pp.appendChild(a);all.forEach((q,i)=>pp.appendChild(petPortrait(q,i,W)));
    // Break charm (owner, Dec 6): shown above the portraits after tapping the charmed pet's portrait. The game keeps running.
    const k=document.createElement('button');k.className='gb pbrk';k.textContent='Break charm';k.style.cssText='width:'+W+'px;height:'+H+'px;display:none';
    k.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(arranging)return;flash(k);breakCharm(pp._brk);pp._brk=null;petPickDraw()});
    pp.appendChild(k);
    // Short screen: the portraits wrap into more columns. With no room for two rows above Attack (sideways, under the minimap),
    // they go beside Attack and Back off instead.
    const side=pp.dataset.side,G=+pp.dataset.g,top=petPickTop(side),low=$('bpetback');
    let room=pp.getBoundingClientRect().bottom/UIZ-top;
    if(LAND&&room<2*W+G&&low){pp.style.bottom=low.style.bottom;pp.style[side]=(10+W+G)+'px';room=pp.getBoundingClientRect().bottom/UIZ-top}
    pp.style.maxHeight=Math.max(W,Math.floor(room))+'px'}
  petsOrdered(); // drops a pick whose pet is gone
  if(pp._brk&&(all.indexOf(pp._brk)<0||!pp._brk.charm))pp._brk=null;const kb=pp.querySelector('.pbrk');if(kb){const v=pp._brk?'':'none';if(kb.style.display!==v)kb.style.display=v}
  pp.firstChild.style.display=all.length>1?'':'none'; // All only means something with two or more pets
  pp.firstChild.classList.toggle('picked',!petSel);
  [...pp.querySelectorAll('.ppet')].forEach((b,i)=>{const q=pp._pets[i];b.classList.toggle('picked',petSel===q);
    const w=q.charm?100*q.charmT/q.charmMax:100*q.hp/q.maxhp,col=q.charm?(q.charmT<5?'#ff4d4d':'#ff9de2'):q.life&&q.life<5?'#ff4d4d':'#7fd1a0',bar=b.querySelector('i');
    bar.style.width=Math.max(0,Math.min(100,w))+'%';bar.style.background=col;b.classList.toggle('held',!!q.hold)})}
function flash(el){if(!el)return;el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),160)}
function padDown(e){
  e.preventDefault();if(gest)return;
  try{e.currentTarget.setPointerCapture(e.pointerId)}catch(_){}
  const el=e.target.closest('[data-slot]');
  gest={id:e.pointerId,sx:e.clientX,sy:e.clientY,fired:false,moved:false,slot:el?slotOf(el):0};
}
function padMove(e){
  if(!gest||e.pointerId!==gest.id||gest.fired)return;
  const dx=e.clientX-gest.sx,dy=e.clientY-gest.sy,d=Math.hypot(dx,dy);
  if(d>12)gest.moved=true;
  if(d>=(FLICK_PX[settings.flick]||32)){
    gest.fired=true;
    // Pick the ring spell whose direction is closest to the flick (five 72-degree sectors).
    let deg=Math.atan2(dx,-dy)*180/Math.PI;if(deg<0)deg+=360;
    const slot=1+Math.round(deg/72)%5;
    castSlot(slot);flash(ctrl.querySelector('.pi[data-slot="'+slot+'"]'));
  }
}
function padUp(e){
  if(!gest||e.pointerId!==gest.id)return;
  if(!gest.fired&&!gest.moved){castSlot(gest.slot);flash(ctrl.querySelector('[data-slot="'+(gest.slot===0?'c':gest.slot)+'"]'))}
  gest=null;
}

/* ---------- Arrange mode: drag spells on the pad or buttons to swap them ---------- */
function swapSlots(a,b){if(a===b)return;if((a===0&&!loadout[b])||(b===0&&!loadout[a])){log('Your main slot needs a spell.','#ff6b6b');buildControls();return}const t=loadout[a];loadout[a]=loadout[b];loadout[b]=t;saveLoadout();buildControls();}
ctrl.addEventListener('pointerdown',e=>{
  if(!arranging||e.target.closest('button'))return; // buttons (Done, toggles, Next, Sit) still work while arranging
  e.stopPropagation();e.preventDefault();
  const el=e.target.closest('[data-slot]');if(!el)return;
  arrDrag={slot:slotOf(el),sx:e.clientX,sy:e.clientY,id:e.pointerId,moved:false};
},true);
window.addEventListener('pointermove',e=>{
  if(!arrDrag||e.pointerId!==arrDrag.id)return;
  if(!arrDrag.moved&&Math.hypot(e.clientX-arrDrag.sx,e.clientY-arrDrag.sy)>8){
    arrDrag.moved=true;const a=ABI[loadout[arrDrag.slot]];
    ghost.innerHTML=a?'<div class="pi" style="position:static;width:46px;height:46px">'+iconHTML(a,24)+'<span>'+a.short+'</span></div>':'<div class="pi" style="position:static;width:46px;height:46px">empty</div>';ghost.style.display='block';
  }
  if(arrDrag.moved){const r=$('view').getBoundingClientRect();ghost.style.left=(e.clientX-r.left-23)+'px';ghost.style.top=(e.clientY-r.top-23)+'px'}
});
window.addEventListener('pointerup',e=>{
  if(!arrDrag||e.pointerId!==arrDrag.id)return;
  ghost.style.display='none';
  if(arrDrag.moved){
    const el=document.elementFromPoint(e.clientX,e.clientY),t=el&&el.closest('#controls [data-slot]');
    if(t)swapSlots(arrDrag.slot,slotOf(t));arrSel=null;
  }else if(arrSel===null){arrSel=arrDrag.slot;const el=ctrl.querySelector('[data-slot="'+(arrSel===0?'c':arrSel)+'"]');if(el)el.classList.add('sel')}
  else{swapSlots(arrSel,arrDrag.slot);arrSel=null}
  arrDrag=null;
});
function setArranging(on){
  arranging=on;arrSel=null;running=!pausing(); // never pause (v0.56): arranging keeps the world running
  if(on)log('Arrange: drag a spell onto another to swap, or tap two spells. Tap Done when finished.','#ffd27a');
  buildControls();
}

/* ---------- Spellbook (drag and drop loadout) ---------- */
let selected=null,drag=null;
function chipHTML(a){ // the cooldown and the rest are on its card (Details): one short line each keeps more spells in view
  return iconHTML(a,28)+'<span><b>'+a.name+(a.fork?': '+a.fork:'')+'</b><small>'+a.tag+' · '+(a.mana?manaCost(a)+' mana':'no cost')+' · '+(a.cast?a.cast+'s cast':'instant')+'</small></span>'}
// Spells page (UI2, owner Dec 13): tap a spell, then tap a slot, or drag it across. The list scrolls on one side; on the other is
// a small copy of your real bar, on the same side as your spell hand, so a slot is always in view while you pick.
function renderBook(){
  const book=$('book'),slots=$('slots'),pad=settings.scheme==='pad',sel=selected&&ABI[selected];
  $('paneSpells').classList.toggle('lefty',!!settings.left);$('paneSpells').classList.toggle('picking',!!sel);
  $('sphint').textContent=sel?'Now tap a slot for '+sel.name+'.':'Tap a spell, then tap a slot. Or drag it across.';
  book.innerHTML='';slots.innerHTML='';const wide=LAND&&innerHeight<600;slots.className=pad?'pad'+(wide?' wide':''):'';
  // Only spells you've learned are listed (owner, Nov 29: no peeking at future spells).
  AB.filter(a=>player.lvl>=a.lvl).forEach(a=>{const c=document.createElement('div');c.className='chip'+(selected===a.id?' sel':'')+(loadout.indexOf(a.id)>=0?' onbar':'');c.dataset.id=a.id;
    c.innerHTML=chipHTML(a)+(selected===a.id?'<button class="cinfo">Details</button>':'');book.appendChild(c)});
  const labels=SLOT_LABELS[settings.scheme];
  loadout.forEach((id,i)=>{const s=document.createElement('div');s.className='slot';s.dataset.i=i;s.title=labels[i];
    if(pad){ // the spell pad's ring, same places as on screen; its two side slots sit underneath, or beside it on a phone held sideways
      const P=140,D=i===0?48:i<6?38:46,t=(i-1)*72*Math.PI/180,R=i===0?0:P/2-D/2;
      s.style.cssText='width:'+D+'px;height:'+D+'px;'+(i<6?'left:'+Math.round(P/2+Math.sin(t)*R-D/2)+'px;top:'+Math.round(P/2-Math.cos(t)*R-D/2)+'px':wide?'left:'+(P+8)+'px;top:'+(i===6?20:74)+'px':'left:'+(i===6?20:74)+'px;top:'+(P+8)+'px')}
    const a=ABI[id];s.innerHTML=a?'<div class="chip'+(selected===id?' sel':'')+'" data-id="'+id+'" data-from="'+i+'">'+miniHTML(a)+'<small class="hk">'+slotKeyLabel(i)+'</small></div>':'';slots.appendChild(s)});
}
const miniHTML=a=>iconHTML(a,20)+'<span>'+a.short+'</span>';
function assign(id,i){
  const j=loadout.indexOf(id);
  if(j===i)return;
  if(j===0&&!loadout[i]){log('Your main slot needs a spell.','#ff6b6b');return}
  if(j>=0)loadout[j]=loadout[i]; else {/* spell not loaded: replace */}
  loadout[i]=id;saveLoadout();buildControls();
}
$('paneSpells').addEventListener('click',e=>{if(e.target.closest('.cinfo')&&selected)openSpellCard(selected)}); // card 8e: exactly what it does
$('paneSpells').addEventListener('pointerdown',e=>{
  if(drag||e.target.closest('.cinfo'))return;
  const chip=e.target.closest('.chip');
  if(chip){e.preventDefault();drag={id:chip.dataset.id,sx:e.clientX,sy:e.clientY,moved:false,pid:e.pointerId,el:chip};return}
  const slot=e.target.closest('.slot');
  if(slot&&selected){assign(selected,+slot.dataset.i);selected=null;renderBook()}
});
window.addEventListener('pointermove',e=>{
  if(!drag||e.pointerId!==drag.pid)return;
  // A thumb sliding up or down the list scrolls it; sliding sideways (toward the bar) picks the spell up. A mouse drags any way.
  const dx=Math.abs(e.clientX-drag.sx),dy=Math.abs(e.clientY-drag.sy);
  if(!drag.moved&&Math.hypot(dx,dy)>8&&(e.pointerType==='mouse'||dx>dy||drag.el.closest('.slot'))){drag.moved=true;ghost.innerHTML='<div class="chip">'+miniHTML(ABI[drag.id])+'</div>';ghost.style.display='block'}
  if(drag.moved){const r=$('view').getBoundingClientRect();ghost.style.left=(e.clientX-r.left-25)+'px';ghost.style.top=(e.clientY-r.top-21)+'px';
    document.querySelectorAll('.slot').forEach(s=>s.classList.remove('over'));
    const el=document.elementFromPoint(e.clientX,e.clientY),s=el&&el.closest('.slot');if(s)s.classList.add('over')}
});
window.addEventListener('pointerup',e=>{
  if(!drag||e.pointerId!==drag.pid)return;
  ghost.style.display='none';document.querySelectorAll('.slot').forEach(s=>s.classList.remove('over'));
  if(drag.moved){const el=document.elementFromPoint(e.clientX,e.clientY),s=el&&el.closest('.slot');if(s){assign(drag.id,+s.dataset.i);selected=null}}
  else{
    const inSlot=drag.el.closest('.slot');
    if(inSlot&&selected){assign(selected,+inSlot.dataset.i);selected=null}
    else selected=(selected===drag.id?null:drag.id); // a picked spell shows a Details button (the spell card)
  }
  drag=null;renderBook();
});
// The list started scrolling (or the system took the touch): that wasn't a drag or a tap.
window.addEventListener('pointercancel',e=>{if(!drag||e.pointerId!==drag.pid)return;drag=null;ghost.style.display='none';document.querySelectorAll('.slot').forEach(s=>s.classList.remove('over'))});
document.addEventListener('touchmove',e=>{if(drag&&drag.moved&&e.cancelable)e.preventDefault()},{passive:false}); // once picked up, the list holds still

/* ---------- Settings ---------- */
/* Spell keys (PC, owner Nov 29): click a row, press any key (hold Shift for a Shift combo) and that key casts the slot. */
let keyBindSlot=null,keyBindMsg=''; // which row is waiting for a key press (js/input.js sends it to bindSpellKey)
function spellKeysHTML(){
  return '<h3 class="skh">Spell keys</h3><div class="skeys">'+Array.from({length:NSLOTS},(_,i)=>{const a=ABI[loadout[i]],w=keyBindSlot===i;
    return '<button class="skrow'+(w?' wait':'')+'" data-sk="'+i+'"><span>'+(i+1)+'. '+(a?a.name:'<i>empty</i>')+'</span><b>'+(w?'Press a key…':slotKeyLabel(i,true))+'</b></button>'}).join('')+
    '</div><p class="hint" id="skmsg">'+(keyBindMsg||'Click a spell, then press any key. Hold Shift for a Shift combo (Shift+Q is not Q).')+'</p>'+
    '<button class="go" id="skreset" style="margin:0 0 6px">Reset to 1 – 8</button>'+petKeysHTML();
}
// Pet keys (pet bar, owner Nov 29): pets 1-5 and All, rebound the same way; a key is unique across both lists (a clash swaps).
// While waiting, keyBindSlot holds 'p0'…'p5' for a pet row (a number for a spell row).
function petKeysHTML(){
  return '<h3 class="skh">Pet keys</h3><div class="skeys">'+Array.from({length:PETKEYS_N},(_,i)=>{const w=keyBindSlot==='p'+i;
    return '<button class="skrow'+(w?' wait':'')+'" data-pk="'+i+'"><span>'+(i<PETKEYS_N-1?'Pet '+(i+1):'All pets')+'</span><b>'+(w?'Press a key…':petKeyLabel(i,true))+'</b></button>'}).join('')+
    '</div><p class="hint">With two or more pets out: press once to pick that pet (or All), again to send it at your target.</p>'+
    '<button class="go" id="pkreset" style="margin:0 0 6px">Reset to Shift+1 – Shift+6</button>';
}
const keyRow=id=>typeof id==='string'?{list:settings.petKeys,i:+id.slice(1),name:i=>i<PETKEYS_N-1?'pet '+(i+1):'All pets',lbl:petKeyLabel}:{list:settings.spellKeys,i:id,name:i=>'slot '+(i+1),lbl:slotKeyLabel};
function bindSpellKey(e){
  const i=keyBindSlot;if(i===null||MOD_KEY.test(e.code)||!e.code)return; // Shift on its own: keep waiting for the key
  if(e.code==='Escape'){keyBindSlot=null;keyBindMsg='No change.';renderSettings();return}
  const code=keyCode(e.code),why=KEY_RESERVED[code];
  if(why){keyBindMsg=keyName(code)+' is used for '+why+'. Pick another key (Esc to cancel).';renderSettings();return}
  // Spell and pet rows share one pool of keys: whichever row already had this key gets this row's old key (a swap).
  const me=keyRow(i),nb={code,shift:e.shiftKey},old=me.list[me.i],same=b=>b&&b.code===code&&!!b.shift===nb.shift&&!!b.alt===!!nb.alt;if(e.altKey)nb.alt=true;
  let other=null;[...Array(NSLOTS).keys(),...Array.from({length:PETKEYS_N},(_,j)=>'p'+j)].forEach(id=>{if(id===i||other)return;const r=keyRow(id);if(same(r.list[r.i]))other=r});
  me.list[me.i]=nb;const nm=r=>r.name(r.i).replace(/^./,c=>c.toUpperCase());
  if(other){other.list[other.i]=old;keyBindMsg='Swapped: '+nm(me)+' is now '+me.lbl(me.i,true)+', '+other.name(other.i)+' is now '+other.lbl(other.i,true)+'.'}
  else keyBindMsg=nm(me)+' is now '+me.lbl(me.i,true)+'.';
  keyBindSlot=null;saveSettings();renderSettings();buildControls();
}
// Zoom: three quick picks and a slider, one notch per whole step (js/render.js). The world glides behind the menu as you slide.
// zoomRow() keeps the row right when you pinch or use the wheel with Settings open.
function zoomRowHTML(){const [lo,hi]=zoomSteps(),n=zoomNormal(),at=zoomWant(),picks=[[n,'Normal'],[hi,'Close']];if(lo<n)picks.unshift([lo,'Far']); // same order as the slider
  return '<div class="srow stack" id="zoomrow"><div class="slbl">Zoom ('+(document.body.classList.contains('mouse')?'or mouse wheel':'or pinch')+')</div><div class="seg">'+
    picks.map(([z,l])=>'<button data-zoom="'+z+'" class="'+(z===at?'active':'')+'">'+l+'</button>').join('')+'</div>'+
    '<div class="zoomsl"><span>Far</span><input type="range" class="vol" id="zoomsl" aria-label="Zoom" min="'+lo+'" max="'+hi+'" step="1" value="'+at+'"><span>Close</span></div></div>'}
function zoomRow(){const r=$('zoomrow');if(!r)return;const at=zoomWant();$('zoomsl').value=at;r.querySelectorAll('[data-zoom]').forEach(b=>b.classList.toggle('active',+b.dataset.zoom===at))}
document.addEventListener('input',e=>{if(e.target.id==='zoomsl')zoomTo(+e.target.value)});
let moreSet=false; // "More settings" unfolded? Folds again when you leave Settings for the Menu
function renderSettings(){
  const box=$('setbox');
  // UI2 (owner, Dec 13): the five everyday rows first, then Help and Change class, then "More settings" with everything else in
  // its groups. Rows that only matter for one choice (grid size, pad rows, drag stick) show only when that choice is picked.
  const vol=(label,key)=>'<div class="srow stack"><div class="slbl">'+label+' <b data-volv="'+key+'">'+settings[key]+'%</b></div><input type="range" class="vol" min="0" max="100" step="5" data-vol="'+key+'" value="'+settings[key]+'"></div>';
  // Short choices sit beside their label; long ones go on their own line.
  // A setting that isn't saved yet shows its first choice.
  const now=(key,opts)=>String(settings[key]===undefined?opts[0][0]:settings[key]);
  const seg=(label,key,opts)=>'<div class="srow'+(opts.length>2||opts.some(o=>o[1].length>8)?' stack':'')+'"><div class="slbl">'+label+'</div><div class="seg">'+opts.map(o=>'<button data-k="'+key+'" data-v="'+o[0]+'" class="'+(now(key,opts)===String(o[0])?'active':'')+'">'+o[1]+'</button>').join('')+'</div></div>';
  const grp=t=>'<h2 class="sgrp">'+t+'</h2>';
  const more=()=>
    grp('Controls')+
    seg('Layout','scheme',[['grid','Grid'],['pad','Spell pad']])+
    (settings.scheme==='pad'?
      seg('Pad size','padSize',[['S','Small'],['M','Medium'],['L','Large']])+
      seg('Flick distance','flick',[['short','Short'],['normal','Normal'],['long','Long']]):'')+
    seg('Movement','move',[['tap','Tap to walk'],['joy','Joystick'],['hold','Hold to walk']])+
    (settings.move==='joy'?seg('Drag stick','showJoy',[['false','Hidden'],['true','Visible']]):'')+
    (horse.own||dev.on?seg('Auto-mount (out of fights)','autoMount',[['true','On'],['false','Off']]):'')+ // M1: climb on your horse by yourself after a few calm seconds
    grp('Combat')+
    seg('When my target dies','nextTgt',[['off','Do nothing'],['pick','Select next'],['hit','Select + attack']])+ // owner (Dec 6): replaced "1st hit"; only monsters already fighting you or your group, never a new pull
    '<p class="hint">'+NEXT_TGT_HINT[settings.nextTgt]+'</p>'+
    seg('Auto on rooted mobs','autoRoot',[['true','Hit them'],['false','Wait']])+ // owner (Nov 29): a hit can break a root (1 in 4), so players pick; sleeping mobs always wait
    seg('Mez','mezPick',[['target','My target'],['near','Nearest add']])+ // owner (Dec 6): Mesmerize/Lullaby on your target by default; Nearest add sends it to the closest extra coming at you
    seg('Pick up','pickUp',[['all','Everything'],['nojunk','No junk'],['nowhite','No junk or whites']])+
    grp('Sound')+
    // Separate sliders (owner, Nov 30: a real slider; Desk Z1: one per kind, so a player can keep only monster sounds on, as he
    // does in RuneScape). Other players got their own (Dec 13 23:44), music too (MUS1).
    vol('Music volume','musVol')+vol('Your sounds (hits, spells, loot)','sfxVol')+vol('Monster sounds','mobVol')+vol('Other players','othVol')+vol('Ambience (water, fire, critters)','ambVol')+vol('Town voices','talkVol')+
    grp('Display')+
    seg('Minimap','minimap',[['true','On'],['false','Off']])+
    seg('Detail','res',[['full','Full'],['mid','Balanced'],['low','Light']])+'<p class="hint">Lower detail draws fewer pixels: faster on phones, and you see a little more of the world (pinch to zoom back in).</p>'+
    seg('FPS counter','fps',[['true','On'],['false','Off']])+ // frames a second, in the minimap's corner (js/main.js fpsTick; owner, Dec 15)
    seg('Map pins','pins',[['S','Small'],['M','Medium'],['L','Large']])+
    seg('Buffs and debuffs','fxRows',[[1,'One row'],[2,'Two rows']])+ // rows of icons under the top frames (js/frames.js)
    // PC check (Nov 29): the controls for a computer, only shown when there's a mouse (body.mouse, js/render.js).
    (document.body.classList.contains('mouse')?grp('Keyboard &amp; mouse')+'<ul class="keys">'+
      [['W A S D / arrows','walk'],['Spell keys','cast the spell in that slot (1 – 8 unless changed below)'],['Pet keys','pick a pet, press again to send it (Shift+1 – 5, All Shift+6 unless changed below)'],['Tab / Shift+Tab','next / previous target'],
       ['Click','target an enemy, talk, use (like a tap)'],['Click and drag','steer (Movement: Joystick or Hold)'],
       ['Mouse wheel','zoom in and out']].concat(pcui()?[['Hover','a spell or an item: what it does, with what you wear underneath. Hold Shift on a spell for more'],['Right-click or double-click','put an item on, or take it off (sell it at a shop)'],['Drag','an item onto its slot to wear it, or off a slot back to your bags']]:[],[['C'+(pcui()?' or B':''),'character and bags'],['M','map'],['X','call your horse, or send it off'],['Z','sit / stand'],['Esc','close a window, or drop your target']])
      .map(([k,v])=>'<li><b>'+k+'</b> '+v+'</li>').join('')+'</ul><p class="hint">Want to click the ground to walk? Set Movement to Tap to walk.</p>'+spellKeysHTML():'')+
    // Testing and developer rows only with ?dev (owner, Dec 13).
    (dev.on?grp('Testing')+
      (typeof TEST_JUMP!=='undefined'&&TEST_JUMP.on?seg('Teammate jump','teamJump',[['true','On'],['false','Off']])+'<p class="hint">When a player with you dies and wakes at the safe spot, a button lets you jump to them. Comes out before release.</p>':'')+
      '<div class="srow"><div class="slbl">Developer tools</div><div class="seg"><button id="devoff">Off</button><button id="devon" class="active">On</button></div></div>':'')+
    grp('Problems')+
    // v0.73: copy saved crash reports to send to Claude (js/crash.js).
    '<button class="go" id="crashbtn">Copy crash report'+(crashList().length?' ('+crashList().length+' saved)':' (none)')+'</button><button class="go" id="perfbtn">Copy FPS report</button>';
  box.innerHTML=
    seg('Sound','sound',[['true','On'],['false','Mute']])+vol('Master volume','allVol')+seg('Music (being tested)','music',[['true','On'],['false','Off']])+ // owner, Dec 15: one slider for everything; each kind has its own under More settings
    zoomRowHTML()+
    (pcui()?'<div class="srow stack"><div class="slbl">UI size <b id="uisv">'+(settings.uiSize||100)+'%</b></div><input type="range" class="vol" id="uisl" aria-label="UI size" min="70" max="140" step="5" value="'+(settings.uiSize||100)+'"></div>':
    seg('Hand','left',[['false','Right'],['true','Left']])+
    seg('Button size','gridSize',[['S','Small'],['M','Medium'],['L','Large']]))+
    seg('Auto (keep casting)','autoCast',[['true','On'],['false','Off']])+
    seg('Enemy names','mobNames',[['true','On'],['false','Off']])+
    grp('Game')+
    '<div class="two"><button class="go" id="sethelp">Help</button><button class="go" id="chgcls">Change class</button></div>'+
    '<button class="go" id="moreset" aria-expanded="'+moreSet+'"><i>'+(moreSet?'▾':'▸')+'</i>More settings</button>'+(moreSet?more():'');
}
// UI size (PC layout): the number follows the slider, the screen changes when you let go (it would slide away from under the mouse).
$('setbox').addEventListener('input',e=>{if(e.target.id==='uisl')$('uisv').textContent=e.target.value+'%'});
$('setbox').addEventListener('change',e=>{if(e.target.id!=='uisl')return;settings.uiSize=+e.target.value;saveSettings();resize()});
$('setbox').addEventListener('click',e=>{
  if(e.target.id==='devon'||e.target.id==='devoff'){const on=e.target.id==='devon';if(on!==dev.on){store.set('ashfen-dev',on);location.reload()}return}
  {const z=e.target.closest('button[data-zoom]');if(z){zoomTo(+z.dataset.zoom);return}}
  if(e.target.id==='sethelp'){setMenuTab('help');return}
  if(e.target.closest('#moreset')){moreSet=!moreSet;keyBindSlot=null;renderSettings(); // unfolded: bring the new rows up into view
    if(moreSet){const b=$('menuUI').querySelector('.mbody');b.scrollTop+=$('moreset').getBoundingClientRect().top-b.getBoundingClientRect().top}return}
  if(e.target.id==='chgcls'){$('menuUI').classList.remove('show');openIntro();return}
  if(e.target.id==='crashbtn'){crashCopy();return}if(e.target.id==='perfbtn'){perfCopy();return}
  {const r=e.target.closest('button[data-sk]');if(r){const i=+r.dataset.sk;keyBindSlot=keyBindSlot===i?null:i;
    keyBindMsg=keyBindSlot===null?'No change.':'Press a key for slot '+(i+1)+' (hold Shift or Alt for a combo). Esc cancels.';renderSettings();return}}
  {const r=e.target.closest('button[data-pk]');if(r){const id='p'+r.dataset.pk,i=+r.dataset.pk;keyBindSlot=keyBindSlot===id?null:id;
    keyBindMsg=keyBindSlot===null?'No change.':'Press a key for '+(i<PETKEYS_N-1?'pet '+(i+1):'All pets')+' (hold Shift or Alt for a combo). Esc cancels.';renderSettings();return}}
  if(e.target.id==='pkreset'){settings.petKeys=DEF_PETKEYS();settings.spellKeys.forEach((b,j)=>{if(b&&b.shift&&/^Digit[1-6]$/.test(b.code)){const d=DEF_SPELLKEYS()[j];settings.spellKeys[j]=settings.spellKeys.some(o=>o&&o.code===d.code&&!o.shift)?null:d}}); /* a spell on Shift+1-6 goes back to its own default key (or none if that's taken) */keyBindSlot=null;keyBindMsg='Pet keys are back to Shift+1 – Shift+6.';saveSettings();renderSettings();buildControls();return}
  if(e.target.id==='skreset'){settings.spellKeys=DEF_SPELLKEYS();settings.petKeys.forEach((b,j)=>{if(b&&!b.shift&&/^Digit[1-8]$/.test(b.code))settings.petKeys[j]=DEF_PETKEYS()[j]}); /* a pet key on a plain 1-8 goes back to its Shift default */keyBindSlot=null;keyBindMsg='Spell keys are back to 1 – 8.';saveSettings();renderSettings();buildControls();return}
  const b=e.target.closest('button[data-k]');if(!b)return;
  let v=b.dataset.v;if(v==='true')v=true;else if(v==='false')v=false;else if(/^\d+$/.test(v))v=+v;
  settings[b.dataset.k]=v;saveSettings();renderSettings();buildControls();if(b.dataset.k==='res')resize();
});

/* ---------- Skill choices (Menu → Spells, second tab): skill tree forks (v0.38) ---------- */
// Each fork shows its ability and the two versions side by side. A new fork is picked for free wherever you are
// ("pick your new toy" at the ding); after that, swapping only works by a campfire (owner, Nov 19, until Town 1).
function renderForks(){
  const box=$('forkbox'),due=forkDue(),fire=nearFire();
  if(!MYFORKS.length){box.innerHTML='<p class="hint">No skill choices for this class yet.</p>';return}
  if(!MYFORKS.some(f=>player.lvl>=BASE_AB[f.ab].lvl)){box.innerHTML='<p class="hint">Skill choices open up from level '+MYFORKS[0].lvl+'.</p>';return}
  box.innerHTML=(due?'<p class="forknew">New at level '+due.lvl+': pick one version of '+BASE_AB[due.ab].name+'.</p>':
      '<p class="hint">'+(fire?'You are by a campfire: tap the other version to swap.':'To change a choice, stand by any campfire.')+'</p>')+
    MYFORKS.filter(f=>player.lvl>=BASE_AB[f.ab].lvl).map(f=>{const lock=player.lvl<f.lvl,pick=forkPick[f.lvl]; // a choice for a spell you haven't learned yet stays hidden (owner, Nov 29)
      return '<h2>Level '+f.lvl+' · '+BASE_AB[f.ab].name+' <span class="finfo" data-ab="'+f.ab+'">details</span></h2><div class="forkrow">'+f.opts.map(o=>
        '<button class="fork'+(pick===o.id?' on':'')+(lock?' lock':'')+'" data-l="'+f.lvl+'" data-o="'+o.id+'"><b>'+o.name+'</b><span>'+o.desc+'</span><span class="finfo" data-l="'+f.lvl+'" data-o="'+o.id+'">details</span></button>').join('')+'</div>'+
        (lock?'<p class="hint">Unlocks at level '+f.lvl+'.</p>':'');}).join('');
}
$('forkbox').addEventListener('click',e=>{
  const fi=e.target.closest('.finfo');if(fi){e.stopPropagation();if(fi.dataset.ab)openSpellCard(fi.dataset.ab);else openSpellCard(null,{lvl:+fi.dataset.l,o:fi.dataset.o});return} // card 8e: details, without picking
  const b=e.target.closest('button.fork');if(!b)return;
  const L=+b.dataset.l,o=b.dataset.o,f=MYFORKS.find(f=>f.lvl===L);if(!f)return;
  if(player.lvl<L){log('That choice unlocks at level '+L+'.','#9aa');return}
  if(forkPick[L]===o)return;
  if(forkPick[L]&&!nearFire()){log('Swap your choice at any campfire.','#ffb347');floatText(player.x,player.y-24,'Swap at a campfire','#ffb347');renderForks();return}
  const first=!forkPick[L];forkPick[L]=o;saveForks();applyForks();buildControls();
  const nm=f.opts.find(x=>x.id===o).name;
  log((first?'You learn ':'You swap to ')+nm+' ('+BASE_AB[f.ab].name+').','#7dffa6');
  if(first)banner(nm,BASE_AB[f.ab].name+' changes');
  renderForks();
});
// Never pause (v0.56): a waiting skill choice no longer opens anything. Menu, its Spells button and the Skill choices tab pulse
// gold (in pauseWatch, below) until you pick; opening the Menu then lands on Skill choices.

/* ---------- Spell detail card (card 8e) ----------
   Pick a spell in Menu → Spells and tap Details, or "details" on a skill choice, to see exactly what it does at your level with your gear.
   All numbers come from spellInfo (js/spellinfo.js), which uses the fight code's own formulas. An overlay over the menu:
   the game keeps running (never pause). Close with ✕ or by tapping outside the card. */
const scEsc=t=>String(t).replace(/&/g,'&amp;').replace(/</g,'&lt;');
function spellCardBody(a,L,title){
  const I=spellInfo(a,{L:L}),rows=I.rows.map(r=>'<tr><th>'+scEsc(r[0])+'</th><td>'+scEsc(r[1])+'</td></tr>').join('');
  return '<p class="scwhat">'+scEsc(I.what)+'</p><table class="scrows">'+rows+'</table>'+
    (I.rules.length+I.common.length?'<h2>Rules</h2><ul class="scrules">'+I.rules.concat(I.common).map(t=>'<li>'+scEsc(t)+'</li>').join('')+'</ul>':'')}
// id: an ability of yours (as it is now, picked choice included). side {lvl,o}: one side of a skill choice instead.
function openSpellCard(id,side){
  let el=$('spellUI');
  if(!el){el=document.createElement('div');el.id='spellUI';el.className='modal';$('view').appendChild(el);
    el.addEventListener('click',e=>{if(e.target===el||e.target.closest('.mx'))el.classList.remove('show')})}
  let a,f=null,o=null,L=player.lvl,head;
  if(side){f=MYFORKS.find(x=>x.lvl===side.lvl);o=f&&f.opts.find(x=>x.id===side.o);if(!o)return;a=forkSide(f,o);L=Math.max(L,f.lvl,a.lvl)}
  else{a=ABI[id];if(!a)return;L=Math.max(L,a.lvl)}
  const lockTxt=L>player.lvl?'Unlocks at level '+L+': numbers shown for level '+L+'.':'Numbers for level '+L+(Object.keys(inv.equip).length?' with your gear.':' (no gear on).');
  head='<div class="mhead"><h1>'+iconHTML(a,20)+' '+scEsc(side?o.name:a.name)+'</h1><button class="mx" aria-label="Close">✕</button></div>'+
    '<div class="sctag">'+scEsc(a.tag)+' · learned at level '+a.lvl+(side?' · level '+f.lvl+' choice for '+scEsc(BASE_AB[f.ab].name):a.fork?' · your choice: '+scEsc(a.fork):'')+'</div>';
  let body=spellCardBody(a,L);
  if(side){const d=forkDiff(f,o,{L:L});body='<p class="scwhat">'+scEsc(o.desc)+'</p>'+(d.length?'<h2>Changes from '+scEsc(BASE_AB[f.ab].name)+'</h2><table class="scrows">'+d.map(r=>'<tr><th>'+scEsc(r[0])+'</th><td>'+scEsc(r[1])+'</td></tr>').join('')+'</table>':'')+body}
  else{const fs=MYFORKS.filter(x=>x.ab===a.id);
    if(fs.length)body+=fs.map(x=>{const LL=Math.max(L,x.lvl);return '<h2>Level '+x.lvl+' choice</h2>'+x.opts.map(q=>{const d=forkDiff(x,q,{L:LL});
      return '<div class="scfork'+(forkPick[x.lvl]===q.id&&player.lvl>=x.lvl?' on':'')+'"><b>'+scEsc(q.name)+(forkPick[x.lvl]===q.id&&player.lvl>=x.lvl?' (yours)':'')+'</b> '+scEsc(q.desc)+
        (d.length?'<table class="scrows">'+d.map(r=>'<tr><th>'+scEsc(r[0])+'</th><td>'+scEsc(r[1])+'</td></tr>').join('')+'</table>':'')+'</div>'}).join('')}).join('')}
  el.innerHTML='<div class="card spellcard">'+head+body+'<p class="hint">'+lockTxt+'</p></div>';
  el.classList.add('show');el.querySelector('.card').scrollTop=0}
/* ---------- Modals and utility buttons ---------- */
let running=false;
// Never pause (v0.56, owner picked A): only the DEV panel and the start screen stop the world. Every other window
// sits over a light cover with the world running behind it.
const pausing=()=>!!document.querySelector('#devUI.show,#intro.show');
let hpSeen=0;
// Runs with the HUD (10 times a second): measures the top frames so windows open below them, flashes an open
// window's edge red when you lose health, pulses Menu + Skills for a waiting skill choice, and cancels stale prompts.
function pauseWatch(){
  const h=$('hud');if(h)document.documentElement.style.setProperty('--hudH',Math.round(h.getBoundingClientRect().height)+'px');
  const open=document.querySelector('.modal.show:not(#devUI):not(#intro) .card');
  if(open&&player.hp<hpSeen){open.classList.add('hurt');clearTimeout(pauseWatch.t);pauseWatch.t=setTimeout(()=>open.classList.remove('hurt'),350)}
  hpSeen=player.hp;
  const due=!!forkDue()&&!simState.busy,bm=$('bmenu');
  if(bm)bm.classList.toggle('due',due&&!arranging);
  document.querySelectorAll('#menuUI [data-tab="skills"],#menuUI .mtile[data-go="spells"]').forEach(b=>b.classList.toggle('due',due&&menuTab!=='skills'));
  promptWatch();
}
// The Wizard's Orb glows when it has something for you: a first-time tip you haven't read, or dust enough for an orb.
// The orb flashes only for the quest line: to turn in, to read, or the very first time you get it. Not for dust (Dec 14), so a
// flash always means the same thing.
const orbGlow=()=>!!wiz.orb&&(!wiz.seen||questReady()||tenDue());
/* ---------- Menu pages (UI2, owner Dec 13) ----------
   The Menu always opens on 4 big buttons (Spells, Bags & Gear, Map & Quests, Settings) with Group as a slim row below.
   Bags, map and quests are their own windows; opened from here they get a Back arrow that returns to the Menu. */
Object.assign(ICON_SHAPES,{ // drawn for the Menu, same 12x12 format as the spell icons
  m_book:['............','.####..####.','#++++##++++#','#+oo+##+oo+#','#++++##++++#','#+oo+##+oo+#','#++++##++++#','#+oo+##+oo+#','#++++##++++#','#####++#####','.oooo##oooo.','............'],
  m_bag:['....####....','...#....#...','..########..','..#++++++#..','.##########.','.#+######o#.','.#+##++##o#.','.#+##++##o#.','.#+######o#.','.##ooooooo#.','..########..','............'],
  m_map:['.##......##.','#++##..##++#','#+++####+++#','#++++##++o+#','#+o++##+o++#','#++o+##o+++#','#+++o##++++#','#++++oo++++#','#++++##++++#','.##++##++##.','...##..##...','............'],
  m_gear:['.....##.....','.##.####.##.','.##########.','..###++###..','.###+..+###.','###+....+###','###+....+###','.###+..+###.','..###++###..','.##########.','.##.####.##.','.....##.....'],
  m_scroll:['..########..','.#+++++++##.','.#+++++++#o.','..#+oooo+#..','..#++++++#..','..#+oooo+#..','..#++++++#..','..#+ooo++#..','..#++++++#..','.##+++++++#.','.o#+++++++#.','..########..']});
let menuTab='home';
const MENU_PAGES={home:['Menu'],spells:['Spells','home'],skills:['Spells','home'],maps:['Map & Quests','home'],group:['Group','home'],settings:['Settings','home'],help:['Help','settings']}; // title, where Back goes
const menuTile=(go,icon,col,label,sub,off)=>'<button class="mtile" data-go="'+go+'"'+(off?' disabled':'')+'>'+iconHTML({icon,col},42)+'<span>'+label+(sub?'<small>'+scEsc(sub)+'</small>':'')+'</span></button>';
function renderMenuHome(){
  const n=net.state==='on'?'Playing together ('+(peers.size+1)+')':net.state==='off'?'Play with others':'Connecting…';
  $('paneHome').innerHTML='<div class="mtiles">'+menuTile('spells','m_book','#9a8f78','Spells')+menuTile('bags','m_bag','#8f6c48','Bags &amp; Gear')+menuTile('maps','m_map','#a08f66','Map &amp; Quests')+menuTile('settings','m_gear','#85858f','Settings')+'</div>'+
    '<button class="mslim" data-go="group"><span>Group</span><small>'+n+'</small></button>'}
function renderMenuMaps(){const map=!!MM_ZONES[zoneId]; // the quest button says what you're on, in the quest line's own words (js/frames.js)
  $('paneMaps').innerHTML='<div class="mtiles">'+menuTile('map','m_map','#a08f66','Map',map?zoneName(zoneId):'No map here',!map)+menuTile('quests','m_scroll','#a89a7c','Quests',wiz.orb?$('qline').lastChild.textContent:"The wizard in town gives you one",!wiz.orb)+'</div>'}
function setMenuTab(t){if(!MENU_PAGES[t])t='home';menuTab=t;
  const sp=t==='spells'||t==='skills',show=(id,on)=>{$(id).style.display=on?'':'none'};
  $('menuUI').dataset.page=t;$('mtitle').textContent=MENU_PAGES[t][0];show('mback',t!=='home');
  show('sptabs',sp);document.querySelectorAll('#sptabs button').forEach(b=>b.classList.toggle('active',b.dataset.tab===t));
  ['home','spells','skills','maps','group','settings','help'].forEach(p=>show('pane'+p[0].toUpperCase()+p.slice(1),p===t));
  selected=null;if(t==='home')moreSet=false;if(t!=='settings'){keyBindSlot=null;keyBindMsg=''} // leaving Settings: stop waiting for a key
  ({home:renderMenuHome,spells:renderBook,skills:renderForks,maps:renderMenuMaps,settings:renderSettings,group:renderGroup}[t]||(()=>{}))();
  $('menuUI').querySelector('.mbody').scrollTop=0}
// Open one of the other windows from the Menu, with a Back arrow in its header (openModal takes the arrow off again).
function menuOpen(id,open,page){open();const h=$(id).querySelector('.mhead,.chead'),b=document.createElement('button');
  b.className='mback out';b.setAttribute('aria-label','Back');b.addEventListener('click',()=>{openModal('menuUI');setMenuTab(page)});h.prepend(b)}
function menuGo(g){
  if(g==='bags')menuOpen('charUI',()=>{charTab='char';charSel=null;openModal('charUI')},'home');
  else if(g==='map')menuOpen('mapUI',openMapScreen,'maps');
  else if(g==='quests')menuOpen('orbUI',orbOpen,'maps');
  else setMenuTab(g)}
// One window at a time (the frames stay tappable above windows now, so tapping yours while the Menu is open swaps).
function openModal(id){if(arranging)setArranging(false);document.querySelectorAll('.modal.show').forEach(m=>{if(m.id!==id&&m.id!=='intro')m.classList.remove('show')});
  document.querySelectorAll('.mback.out').forEach(b=>b.remove());
  $(id).classList.add('show');running=!pausing();if(id==='charUI'){newLoot=false;$('cbox').scrollTop=0;renderChar()}if(id==='orbUI')renderOrb();if(id==='stableUI')renderStable();
  if(id==='menuUI')setMenuTab(forkDue()?'skills':'home');talkWatch()} // a waiting skill choice: open straight onto it; an open talk moves above the window (js/talk.js)
document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>{$(b.dataset.close).classList.remove('show');running=!pausing();selected=null;talkWatch()}));
document.querySelectorAll('#sptabs button').forEach(b=>b.addEventListener('click',()=>setMenuTab(b.dataset.tab)));
['paneHome','paneMaps'].forEach(id=>$(id).addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(b)menuGo(b.dataset.go)}));
$('mback').addEventListener('click',()=>setMenuTab(MENU_PAGES[menuTab][1]));
$('barr').addEventListener('click',()=>{$('menuUI').classList.remove('show');setArranging(true)});

/* ---------- Gear & bags, Bank and Journal (UI2 item 5; one window like EverQuest, owner Dec 15) ----------
   Fills the screen under the top frames, so your health stays in sight (the game never pauses). Styles: css/bags.css.
   Tap a bag square or a worn slot to select it; its card opens at the foot of the sheet with the comparison and the actions.
   Nothing happens on the first tap, so a stray thumb never strips your weapon. */
// Tap a buff or debuff icon to see its name for a moment (never pauses; doesn't open the character screen).
{const tip=document.createElement('div');tip.id='fxtip';$('view').appendChild(tip);let tt=0;
  const show=e=>{const f=e.target.closest&&e.target.closest('.fx');if(!f)return;e.stopPropagation();const r=f.getBoundingClientRect(),v=$('view').getBoundingClientRect();
    tip.textContent=f.dataset.n;tip.style.display='block';tip.style.left=Math.max(2,Math.min(v.width-tip.offsetWidth-2,r.left-v.left))+'px';tip.style.top=(r.bottom-v.top+3)+'px';clearTimeout(tt);tt=setTimeout(()=>tip.style.display='none',1500)};
  ['buffbar','tfx'].forEach(id=>{$(id).addEventListener('pointerdown',show);$(id).addEventListener('click',e=>{if(e.target.closest('.fx'))e.stopPropagation()})})}
$('partyrow').addEventListener('click',e=>{e.stopPropagation();const jb=e.target.closest('.pjump');if(jb){netJump(jb.dataset.id);return}const el=e.target.closest('.prow'),p=el&&peers.get(el.dataset.id);if(!p)return;if(peerHere(p))allyToggle(p.id);else log(p.name+(p.dead?' is down.':' is not in this area.'),'#9aa')}); // multiplayer: pick a player for heals
$('pframe').addEventListener('click',()=>{charTab='char';charSel=null;openModal('charUI')});
let charTab='char',charSel=null,jSel=null; // charTab: 'char' is Gear & bags, then 'bank', 'journal'. charSel: {bag:i} or {slot:'head'}; jSel: the Journal item card open ({mob,id})
const DOLL_L=['head','neck','chest','hands','legs','feet'],DOLL_R=['weapon','offhand','ring']; // armour two wide left of your picture, what you hold on its right
const nearMerchant=()=>{if(nearFolk('marrow'))return true;const m=npcs.find(n=>n.kind==='peddler');return m&&dist(m,player)<52};
// Who does what (v0.158, Town 1): each service works only at the right townsperson since the gate opened (v0.168).
// Campfires keep resting and fork swaps (the hearth is one).
const canEnchant=()=>nearFolk('gems')||tutFree();  // enchant, move enchants, dust into orbs
// The blacksmith (SMITH1): near his anvil, blues and pinks smelt for extra dust plus copper. White and green he won't take.
const canSmith=()=>nearFolk('smith');
const smithFor=b=>{const it=b&&ITEMS[b.id],d=it&&it.slot&&LOOT.smithDust[it.rar];
  return d&&canSmith()?{d:d+Math.floor((b.e||0)*LOOT.dustPerOrb/2),c:it.value*LOOT.smithCopper[it.rar]}:null}; // enchants give their half orb back too
const smeltable=b=>b&&ITEMS[b.id].slot&&LOOT.smithDust[ITEMS[b.id].rar]&&!wiz.keep[b.id]&&!b.e; // "Smelt all" skips starred and enchanted gear
function smithWork(){const A=curArea(),n=A&&A.folk&&A.folk.find(f=>f.folk==='smith');
  if(typeof ambOne==='function')ambOne('amb_tw_anvil');sfx('loot_dust');
  if(n){burst(n.x+6,n.y-6,'#ffb347',10,true);burst(n.x+6,n.y-6,'#ffe08a',6,true)}}
const enchCost=e=>tutFree()?0:LOOT.enchFee[e]; // the two in the tutorial are on the wizard: a new character has no coin
const canBuyOrb=()=>nearFolk('gems')||nearFolk('marrow');
const atBank=()=>nearFolk('bank')||tutBank();
// Item pictures (IC1, js/data/item_icons.js): painted once at 16x16, then shown at a whole-number size so the pixels stay crisp.
const ITEM_PIC={},BADGE_PIC={};
function gridPic(rows,col){const c=document.createElement('canvas');c.width=rows[0].length;c.height=rows.length;const g=c.getContext('2d');
  rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){g.fillStyle=col(r[x]);g.fillRect(x,y,1,1)}});return c.toDataURL()}
function itemPic(id){const I=ITEM_ICONS[id]||ITEM_ICONS[ITEMS[id].pic];if(!I)return '<span class="noic">'+ITEMS[id].name+'</span>'; // a new item without a picture yet
  return '<img class="iic" alt="" draggable="false" src="'+(ITEM_PIC[id]||(ITEM_PIC[id]=gridPic(I[0].split('|'),c=>I[1][c]||ITEM_ICON_PAL[c])))+'">'}
// Better, worse or the same as what you wear, as a small mark on the square. Uses the game's own idea of an upgrade for your
// class (gearScore, js/sim.js), with enchants counted like the card's comparison does. Nothing on gear your class can't use.
const BADGE={up:['..kkk..','.kkgkk.','kkgggkk','kgggggk','kkkkkkk'],down:['kkkkkkk','kgggggk','kkgggkk','.kkgkk.','..kkk..'],same:['kkkkkkk','kgggggk','kkkkkkk','kgggggk','kkkkkkk']};
const BADGE_COL={up:'#5fdf6f',down:'#f0564a',same:'#a19d93'};
const wearScore=(id,e,l)=>gearScore(id,l)*enchMul(e);
function wearCmp(b){const sl=ITEMS[b.id].slot;if(!sl||!forMe(b.id))return '';
  const d=wearScore(b.id,b.e,b.l)-wearScore(inv.equip[sl],inv.ench[sl],inv.lv[sl]);return d>0.05?'up':d<-0.05?'down':'same'}
const badgePic=k=>k?'<img class="cmp" alt="'+k+'" draggable="false" src="'+(BADGE_PIC[k]||(BADGE_PIC[k]=gridPic(BADGE[k],c=>c==='k'?'#0b0a0f':BADGE_COL[k])))+'">':'';
// Item level in the square's top-left corner (PT3.12, owner Dec 13): readable at a glance, not only in the item card.
const ilvCorner=l=>l?'<i class="ilv">'+Math.min(ILV.cap,l)+'</i>':'';
$('ctabs').addEventListener('click',e=>{const b=e.target.closest('button[data-tab]');if(!b)return;charTab=b.dataset.tab;charSel=null;jSel=null;$('cbox').scrollTop=0;renderChar()});
// One square: the picture, the rarity as its border, item level top left, better/worse top right, star bottom left, count or +N bottom right.
function itemCell(b,act,i,sel,cmp){const it=b&&ITEMS[b.id];
  return '<div class="bc8'+(sel?' sel':'')+(it?' full':'')+'"'+(act?' data-act="'+act+'" data-i="'+i+'"':'')+(it?' title="'+enchName(it,b.e)+'" style="border-color:'+RAR[it.rar]+'"':'')+'>'+
    (it?itemPic(b.id)+(it.slot?ilvCorner(b.l):'')+(cmp?badgePic(wearCmp(b)):'')+(it.slot&&wiz.keep[b.id]?'<i class="star">★</i>':'')+(b.n>1?'<small>'+b.n+'</small>':b.e?'<small class="'+enchCls(b.e)+'">+'+b.e+'</small>':''):'')+'</div>'}
function slotCell(sl){const id=inv.equip[sl],it=id&&ITEMS[id],e=inv.ench[sl],sel=charSel&&charSel.slot===sl;
  return '<div class="dslot'+(sel?' sel':'')+(it?' full':'')+'" data-act="pickslot" data-slot="'+sl+'"'+(it?' title="'+enchName(it,e)+'" style="border-color:'+RAR[it.rar]+'"':'')+'>'+
    (it?itemPic(id)+ilvCorner(inv.lv[sl])+(wiz.keep[id]?'<i class="star">★</i>':'')+(e?'<small class="'+enchCls(e)+'">+'+e+'</small>':''):'<span class="q">'+SLOTS.find(x=>x[0]===sl)[1]+'</span>')+'</div>'}
// Coin, orbs and dust on one line, and the orb buttons when they can be used (make: anywhere; buy: the gem cutter or Marrow).
const purse=()=>{const orbs=bagCount('orb1'),show=orbs||inv.dust||canBuyOrb()||wiz.orb;
  return '<span class="cop">'+inv.copper+' copper</span>'+(show?'<span>Orbs '+orbs+' · Dust '+inv.dust+'/'+LOOT.dustPerOrb+'</span>':'')};
const orbRow=()=>{const h=(inv.dust>=LOOT.dustPerOrb?'<button data-act="makeorb">Make orb · '+LOOT.dustPerOrb+' dust</button>':'')+(canBuyOrb()?'<button data-act="buyorb">Buy orb · '+LOOT.orbPrice+' copper</button>':'');
  return h?'<div class="orbrow">'+h+'</div>':''};
// Tapping a townsperson (v0.158): walk up if they're far, then they say a line and open what they do.
function folkTap(n){if(Math.hypot(player.x-n.x,player.y-n.y)<FOLK_REACH){folkOpen(n);return}
  const g=walkGoal(player,n.x,n.y+10);player.tx=g.x;player.ty=g.y;player.tapGoal=g;player.stuckT=0;player.sit=false;player.folkGoal={n:n,area:curArea()}}
function folkOpen(n){const d=TOWNSFOLK[n.folk];player.dir=n.x>player.x?1:-1;
  if(tutOn()&&tutFolk(n))return
  if(n.folk==='wizard'&&(!wiz.orb||!wiz.gift)){wizardGift(n);return}
  // Everyone talks in the panel (TU1a, js/talk.js); bubbles are for guards and chatter. Whoever has a window opens it with the same
  // tap, the line sitting above it. wizard: the quest line in his orb (v0.241). stable: your first horse (SB1, js/mount.js).
  // Old Wick and the gravedigger only talk; the smith opens your bags to smelt blues and pinks (SMITH1).
  const win={wizard:'orbUI',stable:'stableUI',bank:'charUI',gems:'charUI',marrow:'charUI',smith:'charUI'}[n.folk];
  const say=n.folk==='wizard'?questNews():n.folk==='stable'?stableSay():n.folk==='gems'&&wiz.orb&&!wiz.gemTip?"The wizard sent you? Tap a piece you're wearing and I'll show you.":n.folk==='smith'&&inv.bags.some(smeltable)?"Good iron in those bags. Blues and pinks, I'll smelt them and pay you for it.":null; // before the window opens: the orb marks its quest as heard
  if(win){if(win==='charUI'){charTab=n.folk==='bank'?'bank':'char';charSel=null}openModal(win)}
  // The gem cutter walks you through your first enchant (the hint on the character screen does the rest).
  talkOpen(n,say||pick(d.lines),{win:win})}
function renderChar(){
  $('charUI').dataset.tab=charTab;document.querySelectorAll('#ctabs button').forEach(b=>b.classList.toggle('active',b.dataset.tab===charTab));
  // On a big desktop screen the window is enlarged by a fraction, so the pictures take the nearest size that is still whole pixels.
  $('charUI').style.setProperty('--pic',Math.round(2*UIZ)/UIZ);
  const L=player.lvl,near=nearMerchant();let h='';
  if(charTab==='bank'){
    // The bank (v0.158, Town 1): one shared vault for every character on this phone, opened at the banker. Tap a bag
    // item to put it in, tap a vault item to take it out. Copper stays on you.
    const here=atBank();
    h+='<div class="bhead"><span>Bank '+bank.slots.filter(Boolean).length+'/'+bank.slots.length+'</span><span class="q">'+(here?'Tap to move items':'Visit the banker in Town 1')+'</span></div>';
    h+='<div class="bag8">'+bank.slots.map((b,i)=>itemCell(b,here&&b&&'bankout',i)).join('')+'</div>';
    h+='<div class="bhead"><span>Your bags</span></div><div class="bag8">'+inv.bags.map((b,i)=>itemCell(b,here&&b&&'bankin',i)).join('')+'</div>';
  }
  else if(charTab==='char'){
    // Gear and bags in one window, like EverQuest (owner, Dec 15): what you look like in the middle with your gear around it,
    // your numbers under that, then your bags. Sideways and on a computer the two halves sit side by side (css/bags.css).
    const row=(n,v)=>'<div><span>'+n+'</span><span>'+v+'</span></div>';
    h+='<div class="gearcol"><div class="doll"><div class="dcol two">'+DOLL_L.map(slotCell).join('')+'</div><div class="dfig"><canvas id="dollcv" width="15" height="18"></canvas><span>'+C.name+' · Lv '+L+'</span></div><div class="dcol">'+DOLL_R.map(slotCell).join('')+'</div></div>';
    h+='<div class="dstats">'+row('HP',maxHP(L))+(C.mana?row('Mana',maxMP(L)):'')+STAT_KEYS.map(k=>row(k[1],r1(stat(k[0])))).join('')+row('Crit',r1(critChance()*100)+'%')+'</div></div><div class="bagcol">';
    // Gem cutter's first-enchant walk-through (owner, Nov 29): shown at the gem cutter until your first enchant or "Got it".
    if(canEnchant()&&wiz.orb&&!wiz.gemTip&&!tutOn())h+='<div class="gemtip">Your first enchant<br>1. Tap a piece of gear you are wearing (the squares around your picture).<br>2. Tap Enchant to +1 below. It costs 1 Enchant Orb and '+LOOT.enchFee[0]+' copper, and it never fails.<br>Each step makes the item '+Math.round(LOOT.enchStep*100)+'% stronger, up to +'+LOOT.enchMax+'.<button data-act="gemtip">Got it</button></div>';
    h+='<div class="bag8">'+inv.bags.map((b,i)=>itemCell(b,'pick',i,charSel&&charSel.bag===i,true)).join('')+'</div>';
    if(inv.over.length)h+='<div class="bwait">'+inv.over.length+' more waiting: free a square</div>';
    h+='<div class="bfoot"><span>Bags '+inv.bags.filter(Boolean).length+'/'+inv.bags.length+'</span>'+purse()+(canEnchant()||!bagCount('orb1')?'':'<span class="q">Enchant at the gem cutter</span>')+'</div>';
    // Marrow buys all junk in one tap (junk rarity only; keys, orbs and gear never count).
    if(near){const c=junkWorth();h+='<button data-act="selljunk" class="sellall"'+(c?'':' disabled')+'>'+(c?'Sell all junk · <span class="cop">'+c+' copper</span>':'No junk to sell')+'</button>'}
    // At the smith (SMITH1): one button smelts every blue and pink in the bags (starred and enchanted ones stay).
    if(canSmith()){let k=0,d=0,c=0;inv.bags.forEach(b=>{if(smeltable(b)){const sm=smithFor(b);k++;d+=sm.d;c+=sm.c}});
      h+='<button data-act="smelt" class="sellall"'+(k?'':' disabled')+'>'+(k?'Smelt blues and pinks ('+k+') · '+d+' dust + <span class="cop">'+c+' copper</span>':'No blues or pinks to smelt')+'</button>'}
    // Break down from the bags (UI4): turn it on, then click gear. Off again when the window closes. Blues, pinks, enchanted and starred gear are never taken this way.
    if(wiz.orb)h+='<div class="dustrow"><button data-act="dustmode" class="'+(dustMode?'on':'')+'">'+(dustMode?'Click gear to break down · Done':'Break down gear…')+'</button><button data-act="dustauto">Auto: '+AUTO_OPTS[wiz.auto][0].toLowerCase()+'</button></div>';
    h+=orbRow()+'</div>';
  }else{
    // Collection log (owner backlog, like OSRS): named, bosses and rares grouped by area, each with every item it can drop for
    // your class by its real name (owner, Nov 29: so you can hunt a boss for a drop), slain or not. Found ones are in their
    // rarity colour with a tick, the rest dimmer. Tap a name to open its card under the row (read-only: nothing to equip).
    const all=Object.keys(TYPES).filter(k=>TYPES[k].named||TYPES[k].rare);
    let found=0,total=0;all.forEach(k=>dropsOf(k).forEach(id=>{total++;if(gotItem(id))found++}));
    h+='<div class="jsum q">Named and rares: '+all.filter(k=>kills[TYPES[k].name]).length+'/'+all.length+' slain · items found '+found+'/'+total+'</div>';
    JOURNAL_AREAS.forEach(area=>{const list=all.filter(k=>journalArea(k)===area);if(!list.length)return;
      h+='<h2>'+area+'</h2>';
      list.forEach(k=>{const t=TYPES[k],kk=kills[t.name],tag=t.boss||t.end?'boss':t.named?'named':'rare',ds=dropsOf(k);
        h+='<div class="jrow jmob"><span>'+cap(t.name)+' <small class="q">'+tag+'</small></span><span class="q">'+(kk?'×'+kk.count+' · first '+kk.first:'Not yet slain')+'</span></div>';
        h+='<div class="jdrops">'+(ds.length?ds.map(id=>{const it=ITEMS[id],g=gotItem(id),sel=jSel&&jSel.mob===k&&jSel.id===id;
          return '<span class="jit'+(g?' got':'')+(sel?' sel':'')+'" data-act="jitem" data-mob="'+k+'" data-id="'+id+'" style="color:'+RAR[it.rar]+'">'+it.name+(g?' <b>✓</b>':'')+'</span>'}).join(''):'<span class="q">Nothing for your class.</span>')+'</div>';
        if(jSel&&jSel.mob===k&&ds.indexOf(jSel.id)>=0)h+='<div class="idet jcard">'+journalCard(jSel.id,k)+'</div>'});
    });
    h+='<h2>Creatures</h2>';
    const rest=Object.keys(kills).filter(n=>!kills[n].named).sort((a,b)=>kills[b].count-kills[a].count);
    if(!rest.length)h+='<div class="jrow"><span class="q">Nothing slain yet.</span></div>';
    rest.forEach(n=>{h+='<div class="jrow"><span>'+cap(n.replace(/^an? /,''))+'</span><span class="q">×'+kills[n].count+'</span></div>'});
  }
  $('cbox').innerHTML=h;
  const d=charTab==='char'?detailStrip(near):'';$('cdet').innerHTML=d;$('cdet').style.display=d?'':'none';
  if(d){const s=$('cbox').querySelector('.bag8 .sel');if(s)s.scrollIntoView({block:'nearest'})} // the card takes room: keep the tapped square in sight
  const cv=$('dollcv');if(cv){const x=cv.getContext('2d');x.imageSmoothingEnabled=false;const im=playerImg();cv.width=im.w;cv.height=im.h;x.drawImage(im.c,0,0);const k=Math.max(1,Math.floor(Math.min((cv.parentNode.clientWidth-10)/im.w,(cv.parentNode.clientHeight-34)/im.h)*UIZ))/UIZ;cv.style.width=im.w*k+'px';cv.style.height=im.h*k+'px'} // drawn at 1x, shown at a whole number of screen pixels
}
/* ---------- The Wizard's Orb (owner, Nov 29) ----------
   The wizard's gift, carried like a key (no bag square). Tapping it in the top bar opens this panel over the running game:
   a first-time tip, dust and Make orb (anywhere), auto-disenchant for gear as it's picked up, and an empty Quest card
   that the wizard's quest talk-through fills in later. */
let dustMode=false;new MutationObserver(()=>{if(!$('charUI').classList.contains('show'))dustMode=false}).observe($('charUI'),{attributes:true,attributeFilter:['class']});
const AUTO_OPTS=[['Off','Keep everything you pick up.'],['White','White gear breaks into dust.'],['Up to green','White and green gear break into dust.'],['Up to blue','White, green and blue gear break into dust.']];
function renderOrb(){
  if(!wiz.seen){wiz.seen=1;saveWiz()} // opening it once reads the first-time tip (the flash stops)
  const orbs=bagCount('orb1'),d=inv.dust,ready=d>=LOOT.dustPerOrb;let h='';
  if(!wiz.gemTip)h+='<div class="gemtip"><b>First time?</b><br>Take your Enchant Orb to the gem cutter in Town 1 and tap them. They will walk you through your first enchant.</div>';
  h+='<h2>Orbs and dust</h2><div class="orbline"><span style="color:'+RAR.orb+'">Orbs '+orbs+' · Dust '+d+'/'+LOOT.dustPerOrb+'</span></div>';
  h+='<button data-act="makeorb" class="sellall"'+(ready?'':' disabled')+'>Make orb · '+LOOT.dustPerOrb+' dust</button>';
  h+='<p class="hint">Break down gear you don\'t need (tap it in your bags) to get dust. Enchanting itself happens at the gem cutter.</p>';
  h+='<h2>Auto-disenchant</h2><div class="autorow">'+AUTO_OPTS.map((o,i)=>'<button data-act="auto" data-v="'+i+'" class="'+(wiz.auto===i?'on':'')+'">'+o[0]+'</button>').join('')+'</div>';
  h+='<p class="hint">'+AUTO_OPTS[wiz.auto][1]+(wiz.auto?' Only gear as you pick it up. Never what you wear, starred (★) items, pinks or enchanted items.':'')+'</p>';
  $('orbbox').innerHTML=questCard()+h} // the quest comes first (v0.241, js/quest.js); the horse card moved to the stable master (SB1, js/mount.js)
$('orbbox').addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const act=el.dataset.act;
  if(act==='makeorb')makeOrb();
  else if(act==='qturn')questTurnIn(el.dataset.v);
  else if(act==='auto'){wiz.auto=+el.dataset.v;saveWiz();log('Auto-disenchant: '+AUTO_OPTS[wiz.auto][0].toLowerCase()+'.',RAR.orb)}
  renderOrb();if($('charUI').classList.contains('show'))renderChar()});
// Bag helpers for enchanting (v0.100).
const bagCount=id=>inv.bags.reduce((t,b)=>t+(b&&b.id===id?b.n:0),0);
function takeItem(id,n){inv.bags.forEach((b,i)=>{if(n>0&&b&&b.id===id){const k=Math.min(n,b.n);b.n-=k;n-=k;if(!b.n)inv.bags[i]=null}})}
const gearItem=(id,e,l)=>{const g={id:id,n:1};if(e)g.e=e;if(l)g.l=l;return g}; // enchant and item level travel with the item
// Wear the bag item at bi; whatever was in that slot goes into the same bag square.
function equipBag(bi){const b=inv.bags[bi],sl=ITEMS[b.id].slot,old=inv.equip[sl];
  const prev=old?gearItem(old,inv.ench[sl],inv.lv[sl]):null;inv.equip[sl]=b.id;if(b.l)inv.lv[sl]=b.l;else delete inv.lv[sl];
  if(b.e)inv.ench[sl]=b.e;else delete inv.ench[sl];inv.bags[bi]=prev}
const dustFor=b=>(LOOT.dust[ITEMS[b.id].rar]||1)+Math.floor((b.e||0)*LOOT.dustPerOrb/2); // half an orb back for every enchant step
function addDust(n){inv.dust+=n;return true} // a counter since save v8: never needs a bag square
// Make orb (Wizard's Orb, owner Nov 29): 40 dust into an orb anywhere, no longer only at the gem cutter.
function makeOrb(){if(inv.dust<LOOT.dustPerOrb){log('You need '+LOOT.dustPerOrb+' dust.','#ff8a80');return}
  if(!giveItem('orb1',1,0,0,false,true))return;sfx('loot_orb');inv.dust-=LOOT.dustPerOrb;burst(player.x,player.y-10,RAR.orb,12,true);saveInv()}
// The wizard's first talk (owner, Nov 29): one Enchant Orb and the Wizard's Orb, and off to the gem cutter. Older characters
// get the same the next time they talk to him. Bags full: the Wizard's Orb still comes; the Enchant Orb waits for the next talk.
function wizardGift(n){const first=!wiz.orb;wiz.orb=1;
  if(first){banner('Seeing Stone','Tap it at the top to open it',RAR.orb,true);log('The wizard gives you a Seeing Stone. Tap it at the top of the screen to open it.',RAR.orb,'main')} // first, so its banner leads
  if(giveItem('orb1',1,0,0,false,true)){sfx('loot_orb');wiz.gift=1;talkOpen(n,first?"Take this Seeing Stone: it will call you when I need you. And this Enchant Orb: show it to the gem cutter.":"Here's that Enchant Orb. The gem cutter will show you what to do.")}
  else talkOpen(n,"Take this Seeing Stone: it will call you when I need you. Make room in your bags and I'll give you something else.");
  saveWiz();saveInv()}
// A Journal item card: the same lines as a bag item's card (name, slot, rarity, stats, its pink trick), read-only. Gear takes
// the level of the mob that drops it (item levels, v0.214), so stats are shown at that level, with what they grow to.
function journalCard(id,type){
  const it=ITEMS[id],lv=TYPES[type].lv?TYPES[type].lv[1]:0,sl=it.slot&&SLOTS.find(x=>x[0]===it.slot);
  let h='<b style="color:'+RAR[it.rar]+'">'+it.name+'</b>'+(gotItem(id)?' <span class="up">✓ found</span>':' <span class="q">· not found yet</span>')+
    '<br><span class="q">'+(sl?sl[1]+' · ':'')+it.rar+lvTag(lv)+' · from '+cap(TYPES[type].name)+'</span>';
  if(it.slot){h+='<br>'+(itemStats(it,0,lv)||'No stats')+trickLine(it);
    if(lv&&lv<ILV.cap)h+='<br><span class="q">Stats grow with item level (the level of the mob that dropped it). At Lv '+ILV.cap+': '+(itemStats(it,0,ILV.cap)||'no stats')+'</span>'}
  else if(it.desc)h+='<br>'+it.desc;
  return h+'<div class="acts"><button data-act="jclose">Close</button></div>';
}
// The card at the foot of the sheet: what's selected, its stats, how it compares to what you wear, and what you can do with it.
// Equip leads; Break down and Destroy sit apart on the far right in a warning red, so a thumb going for Equip never hits them.
const cardHead=(id,e,n,sub)=>itemPic(id)+'<div class="ihead"><span class="'+enchCls(e)+'" style="color:'+RAR[ITEMS[id].rar]+'">'+enchName(ITEMS[id],e)+(n>1?' ×'+n:'')+'</span><span class="q">'+sub+'</span></div>';
function detailStrip(near){
  if(!charSel)return '';
  if(charSel.slot){const sl=charSel.slot,id=inv.equip[sl],it=id&&ITEMS[id],nm=SLOTS.find(x=>x[0]===sl)[1];
    if(!it)return '<span class="q">'+nm+' is empty. Equip something from your bags.</span>';
    const e=inv.ench[sl]||0;
    // Enchant button: one orb plus a copper fee that grows with each step; only at the gem cutter.
    const eb=e>=LOOT.enchMax?'<button disabled>+'+LOOT.enchMax+' (max)</button>':canEnchant()?'<button data-act="enchant" class="main">Enchant to +'+(e+1)+'<small>1 orb'+(enchCost(e)?' + '+enchCost(e)+' copper':', no charge')+'</small></button>':'';
    return '<div class="itop">'+cardHead(id,e,1,nm+' · '+it.rar+lvTag(inv.lv[sl])+' · worn')+'</div><div class="ibody">'+(itemStats(it,e,inv.lv[sl])||'No stats')+
      (e?' <span class="q">(+'+r1(e*LOOT.enchStep*100)+'%)</span>':'')+trickLine(it)+(!canEnchant()&&e<LOOT.enchMax&&bagCount('orb1')?'<br><span class="q">Enchant it at the gem cutter in Town 1.</span>':'')+
      '</div><div class="acts">'+eb+'<button data-act="unequip">Take off</button>'+starBtn(id)+'</div>'}
  const b=inv.bags[charSel.bag];if(!b)return '';
  const it=ITEMS[b.id],be=b.e||0;let move='',h='<div class="itop">'+cardHead(b.id,be,b.n,(it.slot?SLOTS.find(x=>x[0]===it.slot)[1]+' · '+it.rar+lvTag(b.l):(it.desc||'Junk'))+' · sells for '+it.value*b.n+' copper')+'</div>';
  if(it.slot){h+='<div class="ibody">'+(itemStats(it,be,b.l)||'No stats');const cur=inv.equip[it.slot]&&ITEMS[inv.equip[it.slot]],ce=inv.ench[it.slot]||0,cl=inv.lv[it.slot];
    const diffs=STAT_KEYS.map(k=>{const d=r1((it[k[0]]||0)*enchMul(be)*ilvMul(b.l)-(cur&&cur[k[0]]||0)*enchMul(ce)*ilvMul(cl));return d?'<span class="'+(d>0?'up':'down')+'">'+k[1]+' '+(d>0?'+':'')+d+'</span>':''}).filter(Boolean);
    h+='<div class="ivs">'+badgePic(wearCmp(b))+'<span><span class="q">vs '+(cur?enchName(cur,ce)+lvTag(cl):'nothing worn')+':</span> '+(diffs.join(' · ')||'<span class="q">same</span>')+'</span></div>'+trickLine(it).replace('<br>','')+(trickLine(it)?'<br>':'');
    // Moving an enchant (v0.100): so a new drop never feels like losing your +4. The worn item's steps go onto this one as you equip it.
    if(cur&&ce>be&&canEnchant())move='<button data-act="moveench">Equip with +'+ce+'<small>'+LOOT.moveFee*(ce-be)+' copper</small></button>';
    else if(cur&&ce>be)h+='<span class="q">At the gem cutter you can move your +'+ce+' onto this.</span>';
    if(wiz.keep[b.id])h+='<div class="q">★ Starred: kept safe from selling, breaking down and auto-disenchant.</div>';
    h+='</div>'}
  // Gear breaks down into orb dust (enchanted gear gives some of its orbs back); junk and keys can still be destroyed.
  // Starred kinds (Wizard's Orb, owner Nov 29) can't be sold or broken down until unstarred, so a stray tap never loses them.
  const dz=it.slot?dustFor(b):0,kept=it.slot&&wiz.keep[b.id],sm=smithFor(b);
  return h+'<div class="acts">'+(it.slot?'<button data-act="equip" class="main">Equip</button>':'')+move+(near&&!kept?'<button data-act="sell">Sell</button>':'')+(it.slot?starBtn(b.id)+(kept?'':sm?'<button data-act="breakdown" class="warn">Smelt<small>'+sm.d+' dust + '+sm.c+' copper</small></button>':'<button data-act="breakdown" class="warn">Break down<small>'+dz+' dust</small></button>'):'<button data-act="destroy" class="warn">Destroy</button>')+'</div>';
}
const junkWorth=()=>inv.bags.reduce((t,b)=>t+(b&&ITEMS[b.id].rar==='junk'?ITEMS[b.id].value*b.n:0),0); // what "Sell all junk" pays
// Star an item kind: every item of that kind is kept (auto-disenchant skips it; no Sell or Break down until unstarred).
const starBtn=id=>'<button data-act="star" data-id="'+id+'">'+(wiz.keep[id]?'★ Unstar':'☆ Star')+'</button>';
$('cbody').addEventListener('click',e=>{
  const el=e.target.closest('[data-act]');if(!el)return;const act=el.dataset.act;const bi=charSel&&charSel.bag!=null?charSel.bag:null;
  if(act==='bankin'||act==='bankout'){const i=+el.dataset.i,from=act==='bankin'?inv.bags:bank.slots,to=act==='bankin'?bank.slots:inv.bags,b=from[i];
    if(!b||!atBank()){}else{const st=ITEMS[b.id].slot?-1:to.findIndex(x=>x&&x.id===b.id&&!x.e&&!x.w),j=st>=0?st:to.indexOf(null); // stack plain things
      if(j<0)log(act==='bankin'?'The bank is full.':'Your bags are full.','#ff8a80');else{if(st>=0)to[j].n+=b.n;else to[j]=b;from[i]=null;saveBank()}}}
  else if(act==='jitem'){const k=el.dataset.mob,id=el.dataset.id;jSel=jSel&&jSel.mob===k&&jSel.id===id?null:{mob:k,id:id}}
  else if(act==='jclose')jSel=null;
  else if(act==='dustmode'){dustMode=!dustMode;charSel=null}
  else if(act==='dustauto'){wiz.auto=(wiz.auto+1)%AUTO_OPTS.length;saveWiz();log('Auto-disenchant: '+AUTO_OPTS[wiz.auto][0].toLowerCase()+'. '+AUTO_OPTS[wiz.auto][1],RAR.orb)}
  else if(act==='pick'&&dustMode){const i=+el.dataset.i,b=inv.bags[i],it=b&&ITEMS[b.id];if(!it)return;
    if(!it.slot||wiz.keep[b.id]||b.e||it.rar==='named'||it.rar==='rare'){log(it.slot?'That one is kept safe: tap Done, then pick it to break it down.':'Only gear breaks down into dust.','#9aa');return}
    const d=dustFor(b);inv.bags[i]=null;if(!addDust(d)){inv.bags[i]=b;log('No room for the dust.','#ff8a80')}else log('You break down the '+it.name+' into '+d+' orb dust.',RAR.orb,'loot')}
  else if(act==='pick'){const i=+el.dataset.i;charSel=inv.bags[i]&&!(charSel&&charSel.bag===i)?{bag:i}:null}
  else if(act==='pickslot'){const sl=el.dataset.slot;charSel=charSel&&charSel.slot===sl?null:{slot:sl}}
  else if(act==='unequip'&&charSel&&charSel.slot){const sl=charSel.slot,id=inv.equip[sl];if(!id)return;const i=inv.bags.indexOf(null);if(i<0){log('Your bags are full.','#ff8a80');return}
    inv.bags[i]=gearItem(id,inv.ench[sl],inv.lv[sl]);delete inv.equip[sl];delete inv.ench[sl];delete inv.lv[sl];log('You remove the '+ITEMS[id].name+'.','#9aa');charSel={bag:i}}
  else if(act==='equip'&&bi!==null){const it=ITEMS[inv.bags[bi].id];equipBag(bi);log('You equip the '+it.name+'.',RAR[it.rar]);charSel=inv.bags[bi]?{bag:bi}:{slot:it.slot}}
  else if(act==='moveench'&&bi!==null){const b=inv.bags[bi],it=ITEMS[b.id],sl=it.slot,ce=inv.ench[sl]||0,be=b.e||0,fee=LOOT.moveFee*(ce-be);
    if(!canEnchant())log('Move enchants at the gem cutter in Town 1.','#9aa');else if(inv.copper<fee)log('Moving the enchant costs '+fee+' copper; you have '+inv.copper+'.','#ff8a80');
    else{inv.copper-=fee;inv.ench[sl]=be;b.e=ce;if(!b.e)delete b.e;equipBag(bi);/* swap the steps, then wear the new item: the old one keeps the new one's old steps */
      log('Your +'+ce+' moves onto the '+it.name+' ('+fee+' copper).',RAR.orb,'main');burst(player.x,player.y-10,RAR.orb,14,true);charSel={slot:sl}}}
  else if(act==='enchant'&&charSel&&charSel.slot){const sl=charSel.slot,id=inv.equip[sl],e=inv.ench[sl]||0,fee=enchCost(e);
    if(!id||e>=LOOT.enchMax){}else if(!canEnchant())log('Enchant at the gem cutter in Town 1.','#9aa');else if(!bagCount('orb1'))log('You need an Enchant Orb.','#ff8a80');
    else if(inv.copper<fee)log('This step costs '+fee+' copper; you have '+inv.copper+'.','#ff8a80');
    else{takeItem('orb1',1);inv.copper-=fee;inv.ench[sl]=e+1;const nm=enchName(ITEMS[id],e+1);
      if(!wiz.gemTip){wiz.gemTip=1;saveWiz()} // the first-enchant walk-through is done
      log('The orb sinks into your gear: '+nm+'.',RAR.orb,'main');banner('Enchanted',nm,RAR.orb);burst(player.x,player.y-10,RAR.orb,e+1>=5?30:e+1>=3?22:16,true)}}
  else if(act==='breakdown'&&bi!==null&&!wiz.keep[inv.bags[bi].id]&&smithFor(inv.bags[bi])){const b=inv.bags[bi],it=ITEMS[b.id],sm=smithFor(b);inv.bags[bi]=null;
    addDust(sm.d);inv.copper+=sm.c;smithWork();log('The smith smelts the '+enchName(it,b.e)+': '+sm.d+' orb dust and '+sm.c+' copper.',RAR.orb,'loot');charSel=null}
  else if(act==='smelt'){let d=0,c=0,k=0;inv.bags.forEach((b,i)=>{if(smeltable(b)&&canSmith()){const sm=smithFor(b);d+=sm.d;c+=sm.c;k++;inv.bags[i]=null}});charSel=null;
    if(k){addDust(d);inv.copper+=c;smithWork();log('The smith smelts '+k+' piece'+(k>1?'s':'')+': '+d+' orb dust and '+c+' copper.',RAR.orb,'loot')}else log('Nothing for the smith: he takes blues and pinks (not starred or enchanted ones).','#9aa')}
  else if(act==='breakdown'&&bi!==null&&!wiz.keep[inv.bags[bi].id]){const b=inv.bags[bi],it=ITEMS[b.id],d=dustFor(b);inv.bags[bi]=null;
    if(!addDust(d)){inv.bags[bi]=b;log('No room for the dust.','#ff8a80')}else{log('You break down the '+enchName(it,b.e)+' into '+d+' orb dust.',RAR.orb,'loot');charSel=null}}
  else if(act==='makeorb')makeOrb();
  else if(act==='gemtip'){wiz.gemTip=1;saveWiz()}
  else if(act==='star'){const id=el.dataset.id;if(!ITEMS[id])return;if(wiz.keep[id])delete wiz.keep[id];else wiz.keep[id]=1;saveWiz();
    log(wiz.keep[id]?'★ Starred: every '+ITEMS[id].name+' is kept.':ITEMS[id].name+' unstarred.','#ffd27a')}
  else if(act==='buyorb'){if(!canBuyOrb())log('Buy orbs from the gem cutter or Marrow in Town 1.','#9aa');else if(inv.copper<LOOT.orbPrice)log('An orb costs '+LOOT.orbPrice+' copper; you have '+inv.copper+'.','#ff8a80');
    else if(giveItem('orb1',1,0,0,false,true)){sfx('coins');inv.copper-=LOOT.orbPrice;log('You buy an Enchant Orb for '+LOOT.orbPrice+' copper.','#c9a227','loot')}}
  else if(act==='sell'&&bi!==null&&!(ITEMS[inv.bags[bi].id].slot&&wiz.keep[inv.bags[bi].id])){const b=inv.bags[bi],it=ITEMS[b.id],c=it.value*b.n;inv.copper+=c;if(c>0)sfx('coins');inv.bags[bi]=null;charSel=null;log('Marrow pays you '+c+' copper for the '+it.name+(b.n>1?' ×'+b.n:'')+'.','#c9a227')}
  else if(act==='selljunk'){let c=0;inv.bags.forEach((b,i)=>{if(b&&ITEMS[b.id].rar==='junk'){c+=ITEMS[b.id].value*b.n;inv.bags[i]=null}});charSel=null;
    log(c?'Marrow pays you '+c+' copper for your junk.':'You have no junk to sell.','#c9a227','loot');inv.copper+=c;if(c>0)sfx('coins')}
  else if(act==='destroy'&&bi!==null){log('You destroy the '+ITEMS[inv.bags[bi].id].name+'.','#9aa');inv.bags[bi]=null;charSel=null}
  player.hp=Math.min(player.hp,maxHP(player.lvl));player.mp=Math.min(player.mp,maxMP(player.lvl));
  saveInv();renderChar();
});

function nextTarget(){
  const list=mobs.filter(m=>!m.dead&&!unseen(m)&&dist(m,player)<130).sort((a,b)=>dist(a,player)-dist(b,player));
  if(!list.length){log('No targets nearby.','#9aa');return}
  const i=list.indexOf(player.target);switchTarget(list[(i+1)%list.length]);
}
// Back is Next in reverse (v0.29.1, owner): both walk the same nearest-first list, so you can step either way and never get lost.
function backTarget(){
  const list=mobs.filter(m=>!m.dead&&!unseen(m)&&dist(m,player)<130).sort((a,b)=>dist(a,player)-dist(b,player));
  if(!list.length){log('No targets nearby.','#9aa');return}
  const i=list.indexOf(player.target);switchTarget(list[i<0?list.length-1:(i-1+list.length)%list.length]);
}
// Tab on a keyboard (owner, Dec 10: "make it so you can tab target on the computer"). The phone's Next/Back reach 130 px,
// about a phone screen; a computer shows far more, so Tab reaches anything on screen you can see (line of sight). It steps to the
// nearest mob you haven't tabbed to yet, so moving mobs can't bounce it between the same two; once you've been round them
// all (or after a pause) it starts again from the nearest. Shift+Tab goes back to the one before.
let tabSeen=[],tabAt=0;
function tabTarget(back){
  const onScreen=m=>Math.abs(m.x-player.x)<=Math.max(130,VW/2)&&Math.abs(m.y-player.y)<=Math.max(130,VH/2);
  const list=mobs.filter(m=>!m.dead&&!unseen(m)&&!charmOf(m)&&onScreen(m)&&sightClear(player,m)).sort((a,b)=>dist(a,player)-dist(b,player));
  if(!list.length){log('No targets in sight.','#9aa');return}
  if(time-tabAt>4)tabSeen=[];tabAt=time;
  tabSeen=tabSeen.filter(m=>list.includes(m));
  if(player.target&&list.includes(player.target)&&!tabSeen.includes(player.target))tabSeen.push(player.target);
  if(back){if(tabSeen.length>1){tabSeen.pop();player.target=tabSeen[tabSeen.length-1]}else backTarget();return}
  let m=list.find(x=>!tabSeen.includes(x));
  if(!m){tabSeen=player.target?[player.target]:[];m=list.find(x=>x!==player.target)||list[0]}
  tabSeen.push(m);switchTarget(m)}
function switchTarget(m){if(!m||m===player.target||unseen(m))return;
player.target=m}
function toggleSit(){if(player.dead)return;player.sit=!player.sit;if(player.sit){player.tx=null;player.cast=null;log('You sit down.','#9aa')}else log('You stand up.','#9aa')}

/* ---------- Log panel (v0.30.1) ----------
   The full chat history (last 150 lines) with All / Fight / Loot filters. It does NOT pause the game: you can keep moving
   while you read. Opened from the sword's panel, closed with its X. Scrolled up, it holds still and counts what's new. */
let logFilter='all';
const logOk=l=>logFilter==='all'||l.kind===logFilter;
const logLine=l=>'<div style="color:'+l.col+'">'+l.msg+'</div>';
function renderLogPanel(){
  document.querySelectorAll('#logtabs button').forEach(b=>b.classList.toggle('active',b.dataset.f===logFilter));
  const box=$('loglist'),shown=logHist.filter(logOk);
  box.innerHTML=shown.length?shown.map(logLine).join(''):'<div style="color:#9aa">Nothing here yet.</div>';
  box.dataset.empty=shown.length?'0':'1';
  box.scrollTop=box.scrollHeight;logNew=0;logJump();
}
let logNew=0;
function logJump(){const b=$('logjump');b.style.display=logNew?'block':'none';b.textContent=logNew+' new message'+(logNew>1?'s':'')+' ▼'}
function logPanelAdd(l){
  if(!logOk(l))return;const box=$('loglist');
  const atEnd=box.scrollHeight-box.scrollTop-box.clientHeight<24; // only follow new lines if you haven't scrolled up to read
  if(box.dataset.empty!=='0'){box.innerHTML='';box.dataset.empty='0'}
  box.insertAdjacentHTML('beforeend',logLine(l));
  // Dropping the oldest line would slide everything up under your eyes, so move the scroll by the same amount.
  while(box.childElementCount>150){const h=box.firstChild.offsetHeight,t=box.scrollTop;box.firstChild.remove();if(!atEnd)box.scrollTop=t-h}
  if(atEnd)box.scrollTop=box.scrollHeight;else{logNew++;logJump()}
}
function toggleLogPanel(open){
  logPanelOpen=open===undefined?!logPanelOpen:open;
  $('logpanel').style.display=logPanelOpen?'flex':'none';
  if(logPanelOpen)renderLogPanel();
}
$('logtabs').addEventListener('pointerdown',e=>{const b=e.target.closest('button[data-f]');if(!b)return;e.preventDefault();logFilter=b.dataset.f;renderLogPanel()});
$('logclose').addEventListener('click',()=>toggleLogPanel(false));
$('logjump').addEventListener('click',()=>{const b=$('loglist');b.scrollTop=b.scrollHeight;logNew=0;logJump()});
$('loglist').addEventListener('scroll',()=>{const b=$('loglist');if(logNew&&b.scrollHeight-b.scrollTop-b.clientHeight<24){logNew=0;logJump()}});

// Death panel (v0.37): Respawn gets you up at the area's start (half health and mana, as before).
// Malrec's chest (v0.97): three items, take one. Each shows its slot, stats and how it compares to what you wear.
function renderChestPick(){const c=run.chest;if(!c||!c.offer)return;
  $('plist').innerHTML=c.offer.map((id,i)=>{const it=ITEMS[id],cur=inv.equip[it.slot]&&ITEMS[inv.equip[it.slot]];
    const cl=inv.lv[it.slot],diffs=STAT_KEYS.map(k=>{const d=r1((it[k[0]]||0)*ilvMul(c.lv||15)-(cur&&cur[k[0]]||0)*ilvMul(cl));return d?'<span class="'+(d>0?'up':'down')+'">'+k[1]+' '+(d>0?'+':'')+d+'</span>':''}).filter(Boolean);
    return '<button data-i="'+i+'"><b style="color:'+RAR[it.rar]+'">'+it.name+'</b><br><span class="q">'+SLOTS.find(x=>x[0]===it.slot)[1]+' · '+it.rar+'</span> · '+(itemStats(it)||'No stats')+trickLine(it)+
      '<br><span class="q">vs '+(cur?cur.name:'nothing worn')+':</span> '+(diffs.join(' · ')||'<span class="q">same</span>')+'</button>'}).join('')}
$('plist').addEventListener('click',e=>{const b=e.target.closest('button[data-i]'),c=run.chest;if(!b||!c||!c.offer||c.taken)return;
  const id=c.offer[+b.dataset.i];if(!giveItem(id,1,0,c.lv||15,true))return;c.taken=true;lootPillar(c.x,c.y,[id]);sfxLoot([id]);saveInv();$('pickUI').style.display='none'});
$('drespawn').addEventListener('click',()=>{if(player.dead>0)respawnPlayer()});
// Volume sliders (v0.287): move = new level right away; let go = a sample of that kind of sound so you hear the level.
document.addEventListener('input',e=>{const r=e.target.closest&&e.target.closest('input[data-vol]');if(!r)return;const k=r.dataset.vol;
  settings[k]=+r.value;if(k==='allVol')sfxBoostSet();const l=document.querySelector('[data-volv="'+k+'"]');if(l)l.textContent=r.value+'%'});
document.addEventListener('change',e=>{const r=e.target.closest&&e.target.closest('input[data-vol]');if(!r)return;saveSettings();
  if(r.dataset.vol==='musVol')musHear();else if(r.dataset.vol==='othVol')sfx('hit_blade',{other:true});else if(r.dataset.vol==='talkVol')sfxTalk({folk:'digger'},'A line to hear');else if(r.dataset.vol==='mobVol')sfx('notice_wolf',{cat:'mob'});else if(r.dataset.vol==='ambVol'){if(typeof ambCritter==='function')ambCritter('crow',player.x+20,player.y)}else sfx('hit_blade')});
