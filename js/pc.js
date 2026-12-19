// The PC layout (UI3, owner approved the picture Dec 13): its own screen for a mouse and keyboard, same panels and numbers as the
// phone. On for anyone with a mouse and a wide window (owner, Dec 16; uiScale in js/render.js, ?pc=0 turns it off). Styles:
// css/pc.css, all under body.pcui, so phones are untouched.
const pcui=()=>document.body.classList.contains('pcui');
// One bar of 8 in the bottom centre with the sword on its left, and Sit and the pet orders on its right. buildControls (js/ui.js)
// makes the buttons as usual and calls this last to move them; Tab does what Back and Next do on a phone.
const PC_BTN={w:58,h:54,g:5,b:10};
function pcLay(){
  if(!pcui())return;
  const {w,h,g,b}=PC_BTN,half=(8*w+7*g)/2,at=(el,x,W)=>{if(!el)return;Object.assign(el.style,{left:'calc(50% '+(x<0?'- '+-x:'+ '+x)+'px)',right:'auto',bottom:b+'px',width:W+'px',height:h+'px'})};
  ctrl.querySelectorAll('.gb[data-slot]').forEach(el=>{const i=+el.dataset.slot;at(el,-half+i*(w+g),w);el.innerHTML=slotHTML(i,true,28);el.style.fontSize='12px'});
  const sw=$('bsword');if(sw){ctrl.appendChild(sw);sw.classList.add('pcsword');at(sw,-half-2*g-50,50)}
  let x=half+2*g;at($('bsit'),x,50);x+=50+g;
  at($('bpetatk'),x,56);at($('bpetback'),x+56+g,64);
  const mb=$('mountbtn');if(mb&&!mb.querySelector('.hk'))mb.insertAdjacentHTML('beforeend','<small class="hk">X</small>'); // UI6: the horse's key, like the spells' (owner, while testing)
  const pp=$('petpick');if(pp){Object.assign(pp.style,{left:'calc(50% + '+(half+2*g)+'px)',right:'auto',bottom:(b+h+g)+'px'})}
}
// Gear on a PC (UI4, then UI6: owner, Dec 19). Hover a piece of gear: its card. What you wear in that slot always shows directly
// UNDER the card you're looking at, same width ("you have so much room underneath what you're already clicked on"). With an item
// clicked, the hovered one goes under that clicked card too, not further out to the side. Right-click or double-click wears it
// (or takes it off; sells it while a shop is open); drag it onto the gear slots to wear it, or off a slot onto the bags.
const itip=document.createElement('div');itip.id='itip';$('view').appendChild(itip);
let tipEl=null,dragSel=null,lastClick=null;
const cellSel=el=>el.dataset.act==='pick'?(inv.bags[+el.dataset.i]?{bag:+el.dataset.i}:null):el.dataset.act==='pickslot'?(inv.equip[el.dataset.slot]?{slot:el.dataset.slot}:null):null;
const selItem=sel=>ITEMS[sel.slot?inv.equip[sel.slot]:inv.bags[sel.bag].id];
const wornFor=sel=>{if(sel.slot)return null;const it=selItem(sel);return it.slot&&inv.equip[it.slot]?it.slot:null};
function cardOf(sel){const was=charSel;charSel=sel;let h='';try{h=detailStrip(nearMerchant())}finally{charSel=was}
  const d=document.createElement('div');d.innerHTML=h;d.querySelectorAll('.acts').forEach(a=>a.remove());return d.innerHTML}
const wornCard=sl=>'<div class="tcard worn"><p class="tlab">You wear</p>'+cardOf({slot:sl})+'</div>';
// Lay the tip out: in the column beside the bags, under the clicked card if there is one, else level with the hovered cell.
function tipPlace(rowTop){
  itip.style.display='block';itip.style.setProperty('--pic',Math.round(2*UIZ)/UIZ);
  const v=$('view').getBoundingClientRect(),c=$('charUI').querySelector('.card').getBoundingClientRect(),d=$('cdet'),open=charSel&&d.offsetWidth;
  const dr=open?d.getBoundingClientRect():null;itip.style.width=(open?dr.width/UIZ:270)+'px';
  const t=itip.getBoundingClientRect(),room=v.bottom-4*UIZ;
  itip.style.left=Math.max(4,((open?dr.left:c.left-8*UIZ-t.width)-v.left)/UIZ)+'px';
  let y=open?dr.bottom+6*UIZ:rowTop;
  if(y+t.height>room)y=open&&dr.top-6*UIZ-t.height>=v.top?dr.top-6*UIZ-t.height:room-t.height; // no room below: above the clicked card, else as low as it fits
  itip.style.top=Math.max(4,(y-v.top)/UIZ)+'px'}
// Nothing hovered: if the clicked item is gear and you wear something in its slot, that shows under it.
function tipIdle(){tipEl=null;
  const sl=pcui()&&$('charUI').classList.contains('show')&&charSel&&charSel.bag!=null&&inv.bags[charSel.bag]&&wornFor(charSel);
  if(!sl){itip.style.display='none';return}
  itip.innerHTML=wornCard(sl);tipPlace(0)}
const tipHide=tipIdle;
function tipShow(el){
  const sel=cellSel(el);if(!sel||(charSel&&charSel.bag===sel.bag&&charSel.slot===sel.slot)){tipIdle();return} // the one you clicked shows its card with the buttons
  tipEl=el;el.removeAttribute('title');el.draggable=true; // the browser's own little name tag would sit on top
  const it=selItem(sel),sl=wornFor(sel),shop=!sel.slot&&nearMerchant();
  itip.innerHTML='<div class="tcard">'+cardOf(sel)+'<p class="tkeys">'+(shop?'Right-click: sell':sel.slot?'Right-click: take off · Drag to your bags':it.slot?'Right-click: equip · Drag onto its slot':'Click for options')+'</p></div>'+(sl?wornCard(sl):'');
  tipPlace(el.getBoundingClientRect().top)}
// Run one of the card's own buttons for this item, so the rules (which ring slot, what a shop pays) stay in one place.
function cellAct(sel,want){charSel=sel;renderChar();const b=$('cdet').querySelector('[data-act='+want+']');if(b)b.click();charSel=null;renderChar();tipEl=null;tipIdle();return !!b}
const quickAct=sel=>sel.slot?'unequip':nearMerchant()?'sell':selItem(sel).slot?'equip':null;
const tipCell=e=>e.target.closest&&e.target.closest('[data-act=pick],[data-act=pickslot]');
$('cbody').addEventListener('mouseover',e=>{if(!pcui()||dragSel)return;const el=tipCell(e);if(el)tipShow(el);else if(tipEl)tipIdle()});
$('charUI').addEventListener('mouseleave',()=>tipIdle());
$('charUI').querySelector('.card').addEventListener('mouseleave',()=>tipIdle());
$('cbody').addEventListener('click',e=>{if(!pcui())return;const el=tipCell(e),sel=el&&cellSel(el),now=performance.now();
  if(sel&&lastClick&&now-lastClick.t<350&&lastClick.bag===sel.bag&&lastClick.slot===sel.slot){ // double-click: same as right-click
    e.stopPropagation();e.preventDefault();lastClick=null;const a=quickAct(sel);if(a)cellAct(sel,a);return}
  lastClick=sel?{t:now,bag:sel.bag,slot:sel.slot}:null},true); // capture: before the normal click selects it
$('cbody').addEventListener('click',()=>{if(pcui()){tipEl=null;setTimeout(tipIdle,0)}}); // the clicked card takes over; what you wear goes under it
$('cbody').addEventListener('contextmenu',e=>{if(!pcui())return;e.preventDefault();const el=tipCell(e),sel=el&&cellSel(el);if(!sel)return;const a=quickAct(sel);if(a)cellAct(sel,a)});
// Drag: from the bags onto a gear slot wears it; from a slot onto the bags takes it off.
$('cbody').addEventListener('dragstart',e=>{if(!pcui())return;const el=tipCell(e),sel=el&&cellSel(el);if(!sel){e.preventDefault();return}
  dragSel=sel;e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain','gear')}catch(_){};itip.style.display='none'});
const dropOk=e=>{if(!dragSel)return false;const el=tipCell(e);if(!el)return false;return dragSel.slot?el.dataset.act==='pick':el.dataset.act==='pickslot'&&!!selItem(dragSel).slot};
$('cbody').addEventListener('dragover',e=>{if(dropOk(e)){e.preventDefault();e.dataTransfer.dropEffect='move'}});
$('cbody').addEventListener('drop',e=>{if(!dropOk(e))return;e.preventDefault();const sel=dragSel;dragSel=null;cellAct(sel,sel.slot?'unequip':'equip')});
window.addEventListener('dragend',()=>{dragSel=null});
new MutationObserver(()=>{if(!tipEl&&!dragSel)tipIdle()}).observe($('cdet'),{childList:true,subtree:true}); // a new pick, an equip: the compare under it follows
new MutationObserver(()=>{if(!$('charUI').classList.contains('show'))itip.style.display='none'}).observe($('charUI'),{attributes:true,attributeFilter:['class']});
// Hover a spell, on the bar or on the Spells page: what it does (owner, Dec 16). Same words and numbers as its Details card
// (spellInfo), cut to what you'd check mid-fight; Shift shows all of it. A short wait, so sweeping the mouse across the bar doesn't flash cards.
const stip=document.createElement('div');stip.id='stip';$('view').appendChild(stip);
let stEl=null,stT=0,tipShift=false;
['keydown','keyup'].forEach(k=>window.addEventListener(k,e=>{if(e.key==='Shift')tipShift=k==='keydown'}));
function spellTipHide(){stEl=null;clearTimeout(stT);stip.style.display='none'}
const SPELL_MORE=/^(Stacking|Crit|Crit heal|Power)$/; // rows kept for Shift
const brief=t=>t.replace(/ \([^)]*\)/g,'').replace(/, ≈[^,]* with crits/,'').replace(/ mana$/,'');
const spellOf=el=>ABI[el.dataset.slot!==undefined?loadout[+el.dataset.slot]:el.dataset.id];
function spellTipShow(){
  const el=stEl,a=el&&el.isConnected&&spellOf(el);if(!a||drag||arranging){spellTipHide();return}
  const I=spellInfo(a,{L:Math.max(player.lvl,a.lvl)}),rules=I.rules.concat(I.common),rows=tipShift?I.rows:I.rows.filter(r=>!SPELL_MORE.test(r[0])).map(r=>[r[0],brief(r[1])]);
  stip.innerHTML='<div class="tcard"><div class="sthead">'+iconHTML(a,24)+'<div><span class="stname">'+scEsc(a.name)+'</span><span class="q">'+scEsc(a.tag)+(a.fork?' · '+scEsc(a.fork):'')+'</span></div></div>'+
    '<p>'+scEsc(I.what)+'</p><table>'+rows.map(r=>'<tr><th>'+scEsc(r[0])+'</th><td>'+scEsc(r[1])+'</td></tr>').join('')+'</table>'+
    (tipShift?'<ul>'+rules.map(t=>'<li>'+scEsc(t)+'</li>').join('')+'</ul>':'<p class="tkeys">Shift: more</p>')+'</div>';
  stip.style.display='block';
  // On the bar: above the button. On the Spells page: beside the window, so the list stays readable.
  const v=$('view').getBoundingClientRect(),r=el.getBoundingClientRect(),t=stip.getBoundingClientRect(),bar=el.dataset.slot!==undefined,c=bar?null:el.closest('.card').getBoundingClientRect();
  const x=bar?r.left+r.width/2-t.width/2:c.right+8*UIZ+t.width<v.right?c.right+8*UIZ:c.left-8*UIZ-t.width,y=bar?r.top-t.height-8*UIZ:r.top;
  stip.style.left=Math.max(4,Math.min(v.width-t.width-4,x-v.left))/UIZ+'px';
  stip.style.top=Math.max(4,Math.min(v.height-t.height-4,y-v.top))/UIZ+'px';
}
$('view').addEventListener('mouseover',e=>{if(!pcui())return;
  let el=e.target.closest&&e.target.closest('#controls .gb[data-slot],#paneSpells .chip[data-id]');if(el&&!spellOf(el))el=null;
  if(el===stEl)return;const was=stip.style.display==='block';spellTipHide();
  if(el){stEl=el;el.removeAttribute('title');stT=setTimeout(spellTipShow,was?0:180)}});
$('view').addEventListener('mouseleave',spellTipHide);
$('view').addEventListener('pointerdown',spellTipHide,true);
['keydown','keyup'].forEach(k=>window.addEventListener(k,e=>{if(e.key==='Shift'&&stip.style.display==='block')spellTipShow()})); // after tipShift is set, above
if(pcui())buildControls();
