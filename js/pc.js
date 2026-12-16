// The PC layout (UI3, owner approved the picture Dec 13): its own screen for a mouse and keyboard, same panels and numbers as the
// phone. Test link only for now: open the game with ?pc (PC_TRY in js/render.js). Styles: css/pc.css, all under body.pcui, so
// phones and the normal PC screen are untouched.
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
  $('cdet').style.visibility='hidden'; // one card at a time
  const v=$('view').getBoundingClientRect(),c=$('charUI').querySelector('.card').getBoundingClientRect(),r=el.getBoundingClientRect(),t=itip.getBoundingClientRect();
  itip.style.left=Math.max(4,(c.left-v.left)/UIZ-t.width/UIZ-6)+'px';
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
if(pcui())buildControls();
