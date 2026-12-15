// The two top frames (UI1, Grave-iron look, owner Dec 14): portraits, badge, cast bar, effect icons and the quest line.
// js/render.js ui() fills the bars; everything here only draws, it changes no game rules.
'use strict';
const POR=15; // game pixels across a portrait, shown at 2x
// The standing picture a monster's portrait is cut from: its 8-direction side stand if it has one, else its own picture.
function porImg(m){const D=DIR_IMG[m.def.img];return D&&D.v.e?D.v.e.stand:IMG[m.def.img]}
function porBox(img,im){const P=PORTRAITS[img];if(P)return P;
  return im.w>im.h*1.15?[im.w-POR,im.h<POR?-Math.floor((POR-im.h)/2):0]:[Math.round((im.w-POR)/2),0]}
function porDraw(id,im,x,y){const c=$(id);if(c._im===im)return;c._im=im;const g=c.getContext('2d');g.clearRect(0,0,POR,POR);if(im)g.drawImage(im.c,-x,-y)}
function setText(id,s){const e=$(id);if(e.textContent!==s)e.textContent=s}
function myFrame(){const im=playerImg();
  // Your head: the body is always 15 wide in the middle of its picture, whatever you hold; its top row is the hair.
  porDraw('ppor',im,(im.w-POR)>>1,Math.max(0,im.h-18));
  setText('pcls',(settings.netName||'').trim()||C.name);
  const d=newLoot?'block':'none';if($('pbag').style.display!==d)$('pbag').style.display=d;
  const m=maxMP(player.lvl)?'':'none';if($('pmpp').style.display!==m){$('pmpp').style.display=m;$('pmp').parentNode.style.display=m}}
// Badge over the portrait's corner: white star = named or rare, red skull = a dungeon boss (the Bellringer and the Prior too).
const BADGES={star:['....k....','...kwk...','...kwk...','kkkwwwkkk','kwwwwwwwk','.kwwwwwk.','.kwwkwwk.','kwwk.kwwk','kkk...kkk'],
  skull:['..kkkkk..','.krrrrrk.','krrrrrrrk','krkkrkkrk','krkkrkkrk','krrrkrrrk','.krrrrrk.','.krkrkrk.','..kkkkk..']};
const isBoss=d=>!!(d.boss||d.end||d.vanish);
function foeFrame(t){const d=t.def,im=porImg(t);
  if(im){const b=porBox(d.img,im);porDraw('tpor',im,b[0],b[1])}
  const k=isBoss(d)?'skull':d.named||d.rare?'star':'',c=$('tbadge');
  if(c.dataset.k!==k){c.dataset.k=k;c.style.display=k?'block':'none';const g=c.getContext('2d');g.clearRect(0,0,9,9);
    if(k)BADGES[k].forEach((r,y)=>{for(let x=0;x<9;x++){if(r[x]==='.')continue;g.fillStyle=r[x]==='k'?'#0b0a0f':r[x]==='w'?'#f4f1e8':'#d8433e';g.fillRect(x,y,1,1)}})}
  setText('tlv','Lv '+t.lv);$('tlv').style.color=con(t.lv);
  // Its cast, or a charge winding up, exactly as long as the health bar. The line is free otherwise, so traits sit there.
  const cs=t.casting&&t.casting.dur?t.casting:t.wind>0?{name:'Charge',t:CHARGE.wind-t.wind,dur:CHARGE.wind}:null;
  $('tcast').style.display=cs?'block':'none';
  if(cs){setText('tcname',cs.name);$('tcfill').style.width=Math.max(0,Math.min(100,100*cs.t/cs.dur))+'%'}
  setText('ttrait',cs?'':[d.undead?'Undead':'',d.armor>=0.5?'Armored':''].filter(Boolean).join(' · '))}
// Someone else's effect on your target (multiplayer), shown dimmed. The host remembers when a guest's effect ends; a guest
// remembers its own (js/net.js). Damage over time is only ever your own here.
function fxTheirs(m,k){if(net.state!=='on'||!(m[k]>0))return false;
  if(m._mine)return m._mine[k]===undefined;
  return !!(m._oth&&m._oth[k]&&Math.abs(time+m[k]-m._oth[k])<0.6)}
// What's on you that hurts: shown before your buffs with a red edge.
function myDebuffs(){const fx=[],add=(k,icon,col,name,v)=>{if(v>0)fx.push({k:'d'+k,icon,col,name,t:v,deb:1})};
  add('stun','star','#ffe08a','Stunned',player.stunT);if(typeof player.held==='number')add('held','hand','#8fb0a8','Held',player.held);
  add('mire','drip','#7fa8b8','Slowed by the water',player.mireT);add('toll','hourglass','#c8b8a0','Slowed by the toll',player.tollT);return fx}
// Effect icons: debuffs first, 16 px, up to two rows; past that a "+N" you tap to see them all (tap again to fold).
const fxTime=s=>s>=60?Math.ceil(s/60)+'m':Math.ceil(s)+'s';
function fxRow(el,items){
  items.sort((a,b)=>(a.deb?a.oth?1:0:2)-(b.deb?b.oth?1:0:2)); // yours, then other players', then buffs
  const per=Math.max(1,Math.floor((el.clientWidth+4)/20)),max=per*2;let more=0;
  if(items.length>max&&!el._all){more=items.length-max+1;items=items.slice(0,max-1)}
  const key=items.map(i=>[i.k,i.icon,i.col,i.stack||'',i.deb?1:0,i.oth?1:0].join('/')).join('|')+'+'+more;
  if(el.dataset.k!==key){el.dataset.k=key;
    el.innerHTML=items.map(i=>'<div class="fx'+(i.deb?' deb':'')+(i.oth?' oth':'')+'" data-n="'+i.name+'">'+iconHTML({icon:i.icon,col:i.col},14)+(i.stack?'<em>'+i.stack+'</em>':'')+'<b class="n"></b></div>').join('')+(more?'<div class="fx fxmore">+'+more+'</div>':'')}
  items.forEach((i,j)=>{const d=el.children[j];if(!d)return;const n=i.t>0?fxTime(i.t):'',nb=d.lastChild;if(nb.textContent!==n)nb.textContent=n;d.classList.toggle('low',i.t>0&&i.t<=3)})}
['buffbar','tfx'].forEach(id=>$(id).addEventListener('click',e=>{const el=$(id);if(e.target.closest('.fxmore'))el._all=true;else if(el._all)el._all=false}));
// One line under your frame: the side task while it's open, then the boss, then where to turn them in.
function questLine(){const q=questCur(),e=$('qline');let s='';
  if(q){const part=q.side&&!questDone(q,'side')?'side':!questDone(q,'boss')?'boss':'',n=part==='side'?quest.s:quest.b;
    s=part?q[part].text+(q[part].n>1?' '+n+'/'+q[part].n:''):"Turn in at the Wizard's Orb"}
  const d=s?'flex':'none';if(e.style.display!==d)e.style.display=d;const t=e.lastChild;if(t.textContent!==s)t.textContent=s}
