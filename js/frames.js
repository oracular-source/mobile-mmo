// The two top frames (UI1, Grave-iron look, owner Dec 14): portraits, badge, cast bar, effect icons and the quest line.
// js/render.js ui() fills the bars; everything here only draws, it changes no game rules.
'use strict';
const POR=12; // game pixels across a close portrait, shown at 3x (a wider one is 18 at 2x: js/data/portraits.js)
// The standing picture a monster's portrait is cut from: its 8-direction side stand if it has one, else its own picture
// (por: a two-legged monster keeps its three-quarter face, the one the owner cropped).
function porImg(m){const D=DIR_IMG[m.def.img];return D&&D.v.e&&!D.por?D.v.e.stand:IMG[m.def.img]}
function porBox(img,im){const P=PORTRAITS[img];if(P)return P;
  return im.w>im.h*1.15?[im.w-POR,im.h<POR?-Math.floor((POR-im.h)/2):0]:[Math.round((im.w-POR)/2),0]}
function porDraw(id,im,x,y,n){n=n||POR;const c=$(id),k=x+','+y+','+n;if(c._im===im&&c._k===k)return;c._im=im;c._k=k;
  c.width=c.height=n;if(im)c.getContext('2d').drawImage(im.c,-x,-y)} // setting the size also clears it
function setText(id,s){const e=$(id);if(e.textContent!==s)e.textContent=s}
// Your portrait wears your armour but leaves out the weapon and shield, which would cover the face.
function myFace(){if(dev.skin||dev.old)return playerImg();const lk=gearLk(inv.equip),k='face_'+CLS+'|'+lk.chest+lk.head+lk.legs;
  return IMG[k]||(IMG[k]=mkRags(CLS,'',lk,offKey(CLS,'',false),'')||IMG.druid)}
function myFrame(){const im=myFace();
  // The body is always in the middle of its picture, 18 tall from the feet up.
  const b=CLASS_PORTRAITS[CLS]||[0,1,POR];porDraw('ppor',im,((im.w-POR)>>1)+b[0],Math.max(0,im.h-18)+b[1],b[2]);
  setText('pcls',(settings.netName||'').trim()||C.name);
  const d=newLoot?'block':'none';if($('pbag').style.display!==d)$('pbag').style.display=d;
  const m=maxMP(player.lvl)?'':'none';if($('pmpp').style.display!==m){$('pmpp').style.display=m;$('pmp').parentNode.style.display=m}}
// Badge over the portrait's corner: white star = named or rare, red skull = a dungeon boss (the Bellringer and the Prior too).
const BADGES={star:['....k....','...kwk...','...kwk...','kkkwwwkkk','kwwwwwwwk','.kwwwwwk.','.kwwkwwk.','kwwk.kwwk','kkk...kkk'],
  skull:['..kkkkk..','.krrrrrk.','krrrrrrrk','krkkrkkrk','krkkrkkrk','krrrkrrrk','.krrrrrk.','.krkrkrk.','..kkkkk..']};
const isBoss=d=>!!(d.boss||d.end||d.vanish);
// The name without its "a" or "the"; a long one shrinks a little to fit instead of being cut off.
function foeName(n){const e=$('tname');if(e._n===n&&e._w===e.clientWidth)return;e._n=n;e.textContent=n;e.style.fontSize='';
  for(let f=13;e.scrollWidth>e.clientWidth&&f>10;){f-=0.5;e.style.fontSize=f+'px'}e._w=e.clientWidth}
// What a monster is winding up: a spell, or the boar's charge.
const castOf=m=>m.casting&&m.casting.dur?m.casting:m.wind>0?{name:'Charge',t:CHARGE.wind-m.wind,dur:CHARGE.wind}:null;
// Only what can reach you from a distance gets a bar over the monster (owner, Dec 14): bolts, throws, Toll, Grasp, a charge.
// A heal doesn't; it still fills the bar in the target frame. (A guest's copy has no heal flag, so its name is checked too.)
const castFar=m=>{const c=castOf(m);return c&&!c.heal&&!(m.def.heal&&m.def.heal.name===c.name)?c:null};
function foeFrame(t){const d=t.def,im=porImg(t);
  if(im){const b=porBox(d.img,im);porDraw('tpor',im,b[0],b[1],b[2])}
  const k=isBoss(d)?'skull':d.named||d.rare?'star':'',c=$('tbadge');
  if(c.dataset.k!==k){c.dataset.k=k;c.style.display=k?'block':'none';const g=c.getContext('2d');g.clearRect(0,0,9,9);
    if(k)BADGES[k].forEach((r,y)=>{for(let x=0;x<9;x++){if(r[x]==='.')continue;g.fillStyle=r[x]==='k'?'#0b0a0f':r[x]==='w'?'#f4f1e8':'#d8433e';g.fillRect(x,y,1,1)}})}
  foeName(cap(d.name.replace(/^(an?|the) /i,'')));
  setText('tlv','Lv '+t.lv);$('tlv').style.color=con(t.lv);
  // Its cast, or a charge winding up, exactly as long as the health bar. The line is free otherwise, so traits sit there.
  const cs=castOf(t);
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
// Effect icons: debuffs first, 18 px, one row, so the quest line never moves; past that a "+N" you tap to see them all (tap again to fold).
// Settings can show two rows before the "+N" (owner, Dec 14: one row for everyone, two "for the sweats").
const fxTime=s=>s>=60?Math.ceil(s/60)+'m':Math.ceil(s)+'s';
function fxRow(el,items){
  items.sort((a,b)=>(a.deb?a.oth?1:0:2)-(b.deb?b.oth?1:0:2)); // yours, then other players', then buffs
  const per=Math.max(1,Math.floor((el.clientWidth+4)/22)),max=per*(+settings.fxRows===2?2:1);let more=0;
  if(items.length>max&&!el._all){more=items.length-max+1;items=items.slice(0,max-1)}
  const key=items.map(i=>[i.k,i.icon,i.col,i.stack||'',i.deb?1:0,i.oth?1:0].join('/')).join('|')+'+'+more;
  if(el.dataset.k!==key){el.dataset.k=key;
    el.innerHTML=items.map(i=>'<div class="fx'+(i.deb?' deb':'')+(i.oth?' oth':'')+'" data-n="'+i.name+'">'+iconHTML({icon:i.icon,col:i.col},14)+(i.stack?'<em>'+i.stack+'</em>':'')+'<b class="n"></b></div>').join('')+(more?'<div class="fx fxmore">+'+more+'</div>':'')}
  items.forEach((i,j)=>{const d=el.children[j];if(!d)return;const n=i.t>0?fxTime(i.t):'',nb=d.lastChild;if(nb.textContent!==n)nb.textContent=n;d.classList.toggle('low',i.t>0&&i.t<=3)})}
['buffbar','tfx'].forEach(id=>$(id).addEventListener('click',e=>{const el=$(id);if(e.target.closest('.fxmore'))el._all=true;else if(el._all)el._all=false}));
// The Seeing Stone's picture (ORB1, js/data/seeing_stone.js): four drawn frames side by side in one strip, so CSS only steps from
// one to the next (.stone, css/game.css): at rest, lit, lit with rays, and the same with a light outline (the tutorial's "tap this").
(function(){const S=SEEING_STONE,EYE=S.rest.map((r,y)=>/e/.test(r)?y:-1).filter(y=>y>=0),up=(rows,n)=>rows.map(r=>[...r].map(c=>{for(let i=0;i<n;i++)c=S.up[c]||c;return c}));
  const rays=G=>{S.rays.forEach(([x,y])=>{G[y][x]='r'});return G},ring=rays(up(S.rest,2));
  S.rest.forEach((r,y)=>[...r].forEach((c,x)=>{if(c==='k')ring[y][x]='r'}));
  const fr=[up(S.rest,0),up(S.rest,1),rays(up(S.rest,2)),ring];
  // The same four frames with the eye turned (n: -1, 0, 1) or lidded (lid: 1 squint, 2 shut, 3 half shut); they follow the big orb's plan
  // (orbLook, orbLid). EYE: the three rows the eye is on (PLAY2, Dec 17: it was one row low, so looking round shifted a lid row and left
  // a stray pixel on the left, and the top of the eye never closed).
  const pics={},pic=k=>pics[k]||(pics[k]=(()=>{const [n,lid]=k.split(',').map(Number),A=fr.map(f=>f.map(r=>r.slice()));
    A.forEach((f,i)=>EYE.forEach((y,r)=>{const R=S.rest[y],a=R.search(/[eWp]/),b=R.length-1-[...R].reverse().join('').search(/[eWp]/),p=R.search(/[Wp]/),pe=R.lastIndexOf('p'),src=f[y].slice(),white=src[a];
      if(lid===2||lid===1&&r!==1||lid===3&&r===0){for(let x=a;x<=b;x++)f[y][x]=lid===2&&r===1?'k':src[a-1];return}
      for(let x=p;x<=pe;x++)f[y][x]=white;for(let x=p;x<=pe;x++)if(x+n>=a&&x+n<=b)f[y][x+n]=src[x]}));
    return 'url('+gridPic(S.rest.map((_,y)=>A.map(f=>f[y].join('')).join('')),c=>S.pal[c])+')'})()),show=k=>document.documentElement.style.setProperty('--stone',pic(k));
  let was='0,0';show(was);setInterval(()=>{if(document.hidden||typeof orbLook!=='function'||typeof time==='undefined')return; /* CRASH9: this timer starts before js/render.js declares time */const n=Math.sign(orbLook()),k=n+','+orbLid();if(k!==was){was=k;show(k)}},50)})();
// One stone pixel in page pixels, 2 (and 3 for the big one) rounded so it's a whole number of screen pixels. z = screen pixels per page pixel.
function stoneSize(z){const s=document.documentElement.style;[2,3].forEach(n=>s.setProperty('--st'+n,Math.round(n*z)/z+'px'))}
// The quest orb (owner, Dec 14): one line under your frame that starts with the wizard's orb. What's ready to turn in comes
// first, then the side task while it's open, then the boss. Tap it to open the wizard's panel (tap again to close it).
let qFlip=0; // tap the words for the other quest (UI4); the stone opens the wizard's panel
// PLAY3.3 (owner, Dec 18: flash it when something new comes up): a short bright flash, its own drawn frames, when news lands
// (the line turns teal, or the eye pops over your head). The slow pulse carries on after it while there's news.
let qNews=false,qFlashT=0;
function stoneFlash(){const e=$('qline');if(!e)return;e.classList.remove('flash');void e.offsetWidth;e.classList.add('flash');
  clearTimeout(qFlashT);qFlashT=setTimeout(()=>e.classList.remove('flash'),1700)}
function questLine(){const q=questCur(),e=$('qline');let s='';const open=part=>!!q[part]&&!quest[part==='side'?'sIn':'bIn'];
  if(tutOn()){if(wiz.orb&&!['hi','ask'].includes(tut.s))s=tutGoal()}
  else if(wiz.orb){const L=q?['side','boss'].filter(open).sort((a,b)=>questDone(q,b)-questDone(q,a)):[],now=L.length?L[qFlip%L.length]:null,ready=now&&questDone(q,now)?now:null,part=ready?null:now;
    if(tenDue())s='The wizard calls';else if(!wiz.seen)s='Tap the Seeing Stone';else if(ready)s='Turn in: '+q[ready].text.replace(/^Kill (\d+ |the )?/,'');else if(q&&!quest.seen)s='New quest: '+q.name;
    else if(part){const n=part==='side'?quest.s:quest.b;s=q[part].text+(q[part].n>1?' '+n+'/'+q[part].n:'')}else s='Seeing Stone'}
  const d=s?'flex':'none';if(e.style.display!==d)e.style.display=d;const news=!!s&&orbGlow();if(news&&!qNews)stoneFlash();qNews=news;e.classList.toggle('due',orbGlow());e.classList.toggle('call',tenDue());const t=e.lastChild;if(t.textContent!==s)t.textContent=s}
$('qline').addEventListener('click',e=>{e.stopPropagation();if(arranging)return;if(tutOn()){tutStoneTap();return}if(tenDue()){tutTenTalk();return}
  const q=questCur();if(e.target.tagName==='SPAN'&&q&&quest.seen&&wiz.seen&&q.boss&&q.side&&!quest.bIn&&!quest.sIn){qFlip^=1;questLine();return}
  const o=$('orbUI');if(o.classList.contains('show'))o.querySelector('[data-close]').click();else orbOpen()});
// A monster's spell over its own head (owner, Dec 14): the same orange bar as the target frame, the spell's name inside, a
// little space above the monster's name. Bosses, named and rares get a bigger one that stays at the edge of the screen when
// they're off it, so a spell is never missed (it replaces the big purple bar mid-screen). td = text and bar size, in pixels.
const CAST_NEAR=260; // game pixels
function castOver(m,c,named,td){const d=m.def,big=isBoss(d)||d.named||d.rare,w=(big?100:66)*td,h=(big?14:10)*td,
    top=(m.y-(m._nsh||IMG[d.img].h)-camY)*S,label=named&&!FILMING&&settings.mobNames!==false;
  let x=(m.x-camX)*S,y=(label?top-6*S-12*td:top-6*td)-h;
  if(big&&m.state==='chase'&&dist(m,player)<CAST_NEAR){ // only one that's fighting nearby; clear of the minimap and the spell buttons
    const r=k=>{const e=$(k);return e&&e.offsetParent!==null?e.getBoundingClientRect():null},v=$('view').getBoundingClientRect().top,a=r('mm'),b=r('nexttgt');
    const lo=(LAND||!a?camSafe.wantTop:a.bottom-v)*dpr+6*td,hi=(LAND||!b?camSafe.wantBot:b.top-v)*dpr-h-6*td;
    if(x<w/2||x>cv.width-w/2)y=Math.max(lo,Math.min(hi,y));else y=Math.max((camSafe.wantTop+4)*dpr,y);
    x=Math.max(w/2+6*td,Math.min(cv.width-w/2-6*td,x))}
  x=Math.round(x-w/2);y=Math.round(y);const p=Math.max(0,Math.min(1,c.t/c.dur));
  cx.fillStyle='#0b0a0f';cx.fillRect(x-2*td,y-2*td,w+4*td,h+4*td);cx.fillStyle='#45454c';cx.fillRect(x-td,y-td,w+2*td,h+2*td);
  cx.fillStyle='#09090c';cx.fillRect(x,y,w,h);cx.fillStyle='#c4621e';cx.fillRect(x,y,w*p,h);cx.fillStyle='#ee8a3a';cx.fillRect(x,y,w*p,Math.round(h/2));
  let fs=(big?10:8)*td;const f=()=>{cx.font='700 '+fs.toFixed(1)+'px system-ui,-apple-system,Roboto,sans-serif'};f();
  const tw=cx.measureText(c.name||'').width;if(tw>w-6*td){fs*=(w-6*td)/tw;f()} // a long name shrinks to fit
  cx.lineWidth=2.5*td;cx.lineJoin='round';cx.strokeStyle='#000';cx.strokeText(c.name||'',x+w/2,y+h/2+td*0.5);cx.fillStyle='#fff';cx.fillText(c.name||'',x+w/2,y+h/2+td*0.5)}
