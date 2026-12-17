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
  let x=half+2*g;at($('bsit'),x,50);x+=50+g;at($('bhop'),x,50);x+=50+g;
  at($('bpetatk'),x,56);at($('bpetback'),x+56+g,64);
  const pp=$('petpick');if(pp){Object.assign(pp.style,{left:'calc(50% + '+(half+2*g)+'px)',right:'auto',bottom:(b+h+g)+'px'})}
}
// Hover a piece of gear: its card beside the bags. Shift adds what you're wearing in that slot. Right-click puts it on (or takes it off).
// A click still selects it, and the card with the buttons opens in the same place.
const itip=document.createElement('div');itip.id='itip';$('view').appendChild(itip);
let tipEl=null,tipShift=false;
const cellSel=el=>el.dataset.act==='pick'?(inv.bags[+el.dataset.i]?{bag:+el.dataset.i}:null):el.dataset.act==='pickslot'?(inv.equip[el.dataset.slot]?{slot:el.dataset.slot}:null):null;
function cardOf(sel){const was=charSel;charSel=sel;let h='';try{h=detailStrip(nearMerchant())}finally{charSel=was}
  const d=document.createElement('div');d.innerHTML=h;d.querySelectorAll('.acts').forEach(a=>a.remove());return d.innerHTML}
function tipHide(){tipEl=null;itip.style.display='none';$('cdet').style.visibility=''}
function tipShow(el){
  const sel=cellSel(el);if(!sel||(charSel&&charSel.bag===sel.bag&&charSel.slot===sel.slot)){tipHide();return} // the one you clicked shows its card with the buttons
  tipEl=el;el.removeAttribute('title'); // the browser's own little name tag would sit on top
  const it=ITEMS[sel.slot?inv.equip[sel.slot]:inv.bags[sel.bag].id],worn=!sel.slot&&it.slot&&inv.equip[it.slot];
  let h='<div class="tcard">'+cardOf(sel)+'<p class="tkeys">'+(sel.slot?'Right-click: take off':it.slot?'Right-click: equip'+(worn&&!tipShift?' · Shift: what you wear':''):'Click for options')+'</p></div>';
  if(worn&&tipShift)h+='<div class="tcard worn">'+cardOf({slot:it.slot})+'</div>';
  itip.innerHTML=h;itip.style.display='block';itip.style.setProperty('--pic',Math.round(2*UIZ)/UIZ);
  // The item you clicked keeps its card and buttons; the hovered one opens beside it, to compare (UI4, owner Dec 16).
  const v=$('view').getBoundingClientRect(),c=$('charUI').querySelector('.card').getBoundingClientRect(),r=el.getBoundingClientRect(),t=itip.getBoundingClientRect();
  const k=charSel&&$('cdet').offsetWidth?$('cdet').getBoundingClientRect().left:c.left;itip.style.left=Math.max(4,(k-v.left)/UIZ-t.width/UIZ-6)+'px';
  itip.style.top=Math.max(4,Math.min((v.height-t.height)/UIZ-4,(r.top-v.top)/UIZ))+'px';
}
const tipCell=e=>e.target.closest&&e.target.closest('[data-act=pick],[data-act=pickslot]');
$('cbody').addEventListener('mouseover',e=>{if(!pcui())return;const el=tipCell(e);if(el)tipShow(el);else if(tipEl)tipHide()});
$('charUI').addEventListener('mouseleave',tipHide);
$('charUI').querySelector('.card').addEventListener('mouseleave',tipHide);
$('cbody').addEventListener('click',()=>{if(pcui())tipHide()}); // the clicked card takes over
$('cbody').addEventListener('contextmenu',e=>{if(!pcui())return;e.preventDefault();const el=tipCell(e),sel=el&&cellSel(el);if(!sel)return;
  charSel=sel;renderChar();const b=$('cdet').querySelector(sel.slot?'[data-act=unequip]':'[data-act=equip]');
  if(b)b.click();charSel=null;renderChar();tipHide()});
new MutationObserver(()=>{if(!$('charUI').classList.contains('show'))tipHide()}).observe($('charUI'),{attributes:true,attributeFilter:['class']});
['keydown','keyup'].forEach(k=>window.addEventListener(k,e=>{if(e.key!=='Shift')return;tipShift=k==='keydown';if(tipEl&&tipEl.isConnected)tipShow(tipEl)}));
// Hover a spell, on the bar or on the Spells page: what it does (owner, Dec 16). Same words and numbers as its Details card
// (spellInfo), cut to what you'd check mid-fight; Shift shows all of it. A short wait, so sweeping the mouse across the bar doesn't flash cards.
const stip=document.createElement('div');stip.id='stip';$('view').appendChild(stip);
let stEl=null,stT=0;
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
