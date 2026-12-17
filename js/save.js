// Saved data on the phone: one safe wrapper around browser storage, a save version number, and upgrade steps for old saves.
'use strict';
/* ---------- Safe storage ----------
   Phones can block storage (private browsing), run out of room, or hold a half-written value.
   None of that may crash the game: every read falls back to a default, and every write also
   goes to an in-memory copy so progress still works for this session if the phone refuses it. */
const memStore={};
// The tutorial's test links (?tut, ?tut=2; js/tutorial.js): a brand-new character that only lives in memory. Saved characters
// can't be seen or changed from there; only your settings are read, and the class you pick and the DEV switch still stick.
const TUT_TEST=/[?&]tut(?:=(\d))?(?:&|$)/.exec(typeof location==='undefined'?'':location.search),TUT_READ=['ashfen-settings','ashfen-class','ashfen-dev'],TUT_WRITE=['ashfen-class','ashfen-dev'];
const store={
  raw(k){if(k in memStore)return memStore[k];if(TUT_TEST&&!TUT_READ.includes(k))return null;try{return localStorage.getItem(k)}catch(e){return null}},
  get(k,d){try{const v=JSON.parse(this.raw(k)||'null');return v==null?d:v}catch(e){return d}},
  set(k,v){let s;try{s=JSON.stringify(v)}catch(e){return}memStore[k]=s;if(TUT_TEST&&!TUT_WRITE.includes(k))return;try{localStorage.setItem(k,s)}catch(e){}},
  del(k){delete memStore[k];if(TUT_TEST&&!TUT_WRITE.includes(k))return;try{localStorage.removeItem(k)}catch(e){}},
  // Every saved key for this game (names start with "ashfen-").
  keys(){let ks=Object.keys(memStore);if(!TUT_TEST)try{ks=ks.concat(Object.keys(localStorage))}catch(e){}return ks.filter((k,i)=>k.indexOf('ashfen-')===0&&ks.indexOf(k)===i)}
};

/* ---------- Save version and upgrades ----------
   The whole save carries one number. When a future release changes how something is saved,
   bump SAVE_VERSION and add a step below that turns the old shape into the new one, so
   players keep their characters instead of losing them. Steps run in order, oldest first. */
const SAVE_VERSION=20;
const SAVE_STEPS={
  // 0 → 1 (v0.14.1): saves from before version numbers. Shapes are unchanged; just clear out
  // any value that can't be read (half-written or corrupted) so it can't cause trouble later.
  1(){store.keys().forEach(k=>{if(k==='ashfen-backup')return;const r=store.raw(k);if(r==null)return;try{JSON.parse(r)}catch(e){store.del(k)}})},
  // 1 → 2 (v0.97): bags and gear gain optional wear (inv.wear, b.w) and a new per-character loot memory (first kills, pink dry
  // counts). Both default to nothing, so old saves need no change: every item starts in perfect condition.
  2(){},
  // 2 → 3 (v0.100): worn gear gains optional enchant steps (inv.ench, b.e). Defaults to none, so old saves need no change.
  3(){},
  // 3 → 4 (v0.119, Items lane): the greatsword and axe are gone (owner, Nov 27: one weapon type per class). Items that were cut become
  // the sword of the same step, worn or in bags, keeping their wear and enchant: the greatswords fold into the sword ladder.
  4(){const swap={greatsword:'axe',b1great:'b1blade',malblade:'malaxe'};
    store.keys().forEach(k=>{if(k.indexOf('ashfen-inv')!==0)return;const v=store.get(k,null);if(!v||!v.bags)return;
      v.bags.forEach(b=>{if(b&&swap[b.id])b.id=swap[b.id]});Object.keys(v.equip||{}).forEach(sl=>{if(swap[v.equip[sl]])v.equip[sl]=swap[v.equip[sl]]});store.set(k,v)})},
  // 4 → 5 (v0.158, Town 1): a new shared bank ('ashfen-bank'). It starts empty, so old saves need no change.
  5(){},
  // 5 → 6 (v0.214, item levels): worn gear gains inv.lv, bag and bank items b.l (the level of what dropped it). Items with no level
  // keep their full stats, so old saves need no change: nothing you already own gets weaker.
  6(){},
  // 6 → 7 (Journal collection log): the per-character loot memory gains got (named and rare items you've found). It starts empty
  // and the Journal also counts what you already own, so old saves need no change.
  7(){},
  // 7 → 8 (the Wizard's Orb): orb dust stops taking a bag square and becomes a counter (inv.dust), like copper. Every dust stack
  // in a character's bags moves into that character's counter. The bank is shared, so dust kept there goes to the character
  // played last (or, if that one has no save yet, the first character found). New per-character key 'wiz' starts empty.
  8(){const invKeys=store.keys().filter(k=>k==='ashfen-inv'||k.indexOf('ashfen-inv-')===0);
    invKeys.forEach(k=>{const v=store.get(k,null);if(!v||!v.bags)return;let n=0;
      v.bags.forEach((b,i)=>{if(b&&b.id==='dust'){n+=b.n|0;v.bags[i]=null}});v.dust=(v.dust|0)+n;store.set(k,v)});
    const bk=store.get('ashfen-bank',null);if(!bk||!bk.slots)return;let n=0;
    bk.slots.forEach((b,i)=>{if(b&&b.id==='dust'){n+=b.n|0;bk.slots[i]=null}});if(!n)return;store.set('ashfen-bank',bk);
    const c=store.get('ashfen-class','druid'),last=c==='druid'?'ashfen-inv':'ashfen-inv-'+c;
    const k=store.raw(last)!=null?last:(invKeys[0]||last);const v=store.get(k,null)||{v:1,bags:[],equip:{},copper:0};
    v.dust=(v.dust|0)+n;store.set(k,v)},
  // 8 → 9 (v0.241): the quest line adds its own key (ashfen-quest...), which starts empty. Nothing to move.
  9(){},
  // 9 → 10 (resume where you left off): each character gains its own 'spot' key (area and position when you last played).
  // It starts empty, so the first session after this update starts in Town 1 as before. Nothing to move.
  10(){},
  // 10 → 11 (death souls, owner Nov 29): gear wear and repairs are gone; a death now leaves your soul holding some XP (new
  // per-character key 'soul', starts empty). Clear the old wear out of every character's worn gear (inv.wear) and every bag
  // and bank item (b.w), so nothing is left that could ever count as worn or broken.
  11(){const strip=b=>{if(b&&b.w!=null)delete b.w};
    store.keys().forEach(k=>{if(k!=='ashfen-inv'&&k.indexOf('ashfen-inv-')!==0)return;const v=store.get(k,null);if(!v)return;
      delete v.wear;(v.bags||[]).forEach(strip);store.set(k,v)});
    const bk=store.get('ashfen-bank',null);if(bk&&bk.slots){bk.slots.forEach(strip);store.set('ashfen-bank',bk)}},
  // 11 → 12 (keep every soul, owner Nov 29 late): a character's 'soul' key held one soul {z, x, y, xp}; now it holds
  // {list: [souls], told} so dying again adds a soul instead of replacing it. An old soul becomes the first in the list, and
  // since that player has already died with a soul, the one-time "You lost your soul" line counts as seen (told: 1).
  12(){store.keys().forEach(k=>{if(k!=='ashfen-soul'&&k.indexOf('ashfen-soul-')!==0)return;const v=store.get(k,null);
    if(!v||Array.isArray(v.list))return;
    if(typeof v.z==='string'&&isFinite(v.x)&&isFinite(v.y)&&v.xp>0)store.set(k,{list:[{z:v.z,x:+v.x,y:+v.y,xp:v.xp|0}],told:1});else store.del(k)})},
  // 12 → 13 (Code M1, the first horse): each character gains its own 'horse' key ({own: 1} once bought from the wizard).
  // It starts empty: nobody owns a horse yet (the DEV mount was never saved). Nothing to move.
  13(){},
  // 13 → 14 (owner, Dec 6): the "1st hit" setting (tapCast: tapping an enemy also cast your main attack) is replaced by
  // "When my target dies" (nextTgt: 'off' | 'pick' | 'hit'). Players who had it on wanted the swing to start by itself, so
  // they get 'hit' (select the next monster fighting you and attack it); "Target only" players get 'pick' (select, no swing).
  14(){const v=store.get('ashfen-settings',null);if(!v||typeof v!=='object'||!('tapCast' in v))return;
    if(v.nextTgt==null)v.nextTgt=v.tapCast===false||v.tapCast==='false'?'pick':'hit';delete v.tapCast;store.set('ashfen-settings',v)},
  // 14 → 15 (owner, Dec 11): the Necromancer's Feign Death (id 'feign') became Grave Shroud (id 'shroud'). Put it back in the
  // same bar slot so his bar doesn't shuffle (no other class used the id 'feign').
  15(){const v=store.get('ashfen-loadout-necro',null);if(Array.isArray(v)){const i=v.indexOf('feign');if(i>=0){v[i]='shroud';store.set('ashfen-loadout-necro',v)}}
    // same push: the Shadow Knight's Feign Death ('sfeign') became Blood Draw ('bdraw')
    const k=store.get('ashfen-loadout-shadowknight',null);if(Array.isArray(k)){const j=k.indexOf('sfeign');if(j>=0){k[j]='bdraw';store.set('ashfen-loadout-shadowknight',k)}}},
  // 15 → 16 (owner, Dec 13): Greyfang's Tooth is a necklace now, not a ring. A worn one moves to the neck slot (with its
  // enchant and item level); if a necklace is already worn there, it goes into the first free bag square instead.
  16(){store.keys().filter(k=>/^ashfen-inv(-|$)/.test(k)).forEach(k=>{const v=store.get(k,null);if(!v||!v.equip||v.equip.ring!=='fangring')return;
    const ench=v.ench||{},lv=v.lv||{};delete v.equip.ring;
    if(!v.equip.neck){v.equip.neck='fangring';if(ench.ring!=null)ench.neck=ench.ring;if(lv.ring!=null)lv.neck=lv.ring}
    else{const b=v.bags||[];let i=b.findIndex(x=>!x);const o={id:'fangring',n:1};if(lv.ring)o.l=lv.ring;if(i<0){v.over=v.over||[];v.over.push(o)}else b[i]=o}
    delete ench.ring;delete lv.ring;store.set(k,v)})},
  // 16 → 17 (EL1, owner Dec 14): new characters used to start with gaps in the spell bar (buttons 1 and 3). Close them once:
  // the spells keep their order and slide together. After this, learned spells always take the first free slot.
  17(){store.keys().filter(k=>/^ashfen-loadout(-|$)/.test(k)).forEach(k=>{const v=store.get(k,null);if(!Array.isArray(v))return;
    const o=v.filter(Boolean);while(o.length<v.length)o.push(null);store.set(k,o)})},
  // 17 → 18 (owner, Dec 14): buttons start on Small now. Medium was only ever the old default for nearly everyone, and it had just
  // grown, so it becomes Small once; Large stays Large. Pick a size again any time in Settings.
  18(){const v=store.get('ashfen-settings',null);if(v&&v.gridSize==='M'){v.gridSize='S';store.set('ashfen-settings',v)}},
  // 18 → 19 (ED1, Dec 15): Town 1's map lost its top 10 rows (it now starts right behind the gate). Where you were standing in town
  // and the parts of its map you've seen move up with it (42 tiles a row, 4 tiles a character: 105 characters).
  19(){store.keys().forEach(k=>{const v=store.get(k,null);if(!v||typeof v!=='object')return;
    if(/^ashfen-spot(-|$)/.test(k)&&v.z==='town'&&typeof v.y==='number'){if(v.y<176){delete v.x;delete v.y}else v.y-=160;store.set(k,v)}
    if(/^ashfen-explored(-|$)/.test(k)&&typeof v.town==='string'){v.town=v.town.slice(105);store.set(k,v)}})},
  // 19 → 20 (PACE2, owner Dec 17): XP numbers are much smaller now and levels need far fewer kills. Every character keeps its level
  // and how far along it is: the bar, and the XP in any soul on the ground, shrink by old need / new need at that level. The two
  // tables are written out here on purpose: they are what was true on the day, whatever the game's numbers become later.
  20(){const was=[0,8,41,56,63,64,65,66,67,68,69,76,81,82,83,84],now=[0,8,11,14,17,20,23,26,29,32,35,38,41,44,47,50];
    const ratio=L=>{L=Math.max(1,Math.min(15,L|0));return now[L]*Math.round(10*Math.pow(1.08,L-1))/(was[L]*(L*L*4+6))};
    const lvOf={};
    store.keys().forEach(k=>{const c=k==='ashfen-druid'?'druid':k.indexOf('ashfen-prog-')===0?k.slice(12):'';if(!c)return;
      const v=store.get(k,null);if(!v||!v.lvl)return;lvOf[c]=v.lvl;if(v.xp>0){v.xp=Math.floor(v.xp*ratio(v.lvl));store.set(k,v)}});
    store.keys().forEach(k=>{const c=k==='ashfen-soul'?'druid':k.indexOf('ashfen-soul-')===0?k.slice(12):'';if(!c)return;
      const v=store.get(k,null);if(!v||!Array.isArray(v.list)||!v.list.length)return;
      v.list.forEach(s=>{if(s.xp>0)s.xp=Math.max(1,Math.round(s.xp*ratio(lvOf[c]||6)))});store.set(k,v)})}
};
(function upgradeSave(){
  const keys=store.keys();
  // No saves at all yet: a fresh player starts on the current version.
  if(!keys.length){store.set('ashfen-save-version',SAVE_VERSION);return}
  let v=store.get('ashfen-save-version',0)|0;
  // A newer save than this game understands (e.g. an old copy of the game cached on the home screen):
  // read what we can, but never rewrite it with an older version.
  if(v>=SAVE_VERSION)return;
  // Keep one copy of the save from just before upgrading, in case a step goes wrong.
  const copy={};keys.forEach(k=>{if(k!=='ashfen-backup')copy[k]=store.raw(k)});
  store.set('ashfen-backup',{from:v,at:new Date().toISOString(),data:copy});
  while(v<SAVE_VERSION){v++;try{SAVE_STEPS[v]()}catch(e){/* a failed step never stops the game */}store.set('ashfen-save-version',v)}
})();
