// The talk panel (TU1a): one small panel at the top of the screen that every speaker uses. It never pauses the game and is
// not a window: you keep walking, fighting and casting, and only a tap on the panel itself is taken. Guests and hosts each
// see only their own.
//
// talkOpen(speaker, lines, opts)   opens it (a panel already open closes first)
//   speaker  a townsperson from curArea().folk (folk, name, x, y): closes when you walk off (TALK_FAR) or change area.
//            Without x and y ({folk:'wizard',name:'The wizard'}) it's a voice from afar, like the Seeing Stone: it stays open
//            wherever you go. Either way your death closes it.
//   lines    a text, or a list of texts and/or {text, who, auto, wait}:
//              who   another speaker for this line (the gem cutter answering the wizard)
//              auto  seconds until it goes on by itself (a tap still works)
//              act   true = something they do, not say ("The gem cutter eyes you up and down."): in italics, no voice
//              wait  true = a tap does nothing; your code calls talkNext() once the player has done the thing
//   opts     auto     the same seconds for every line
//            buttons  ['I know','Show me']: shown on the last line instead of "Tap to go on"
//            win      the id of the window this speaker opened ('charUI'): closing it closes the talk too
//            onDone(finished, pick)   once, after it closes. finished = read to the end (false: walked off, died, replaced);
//                                     pick = which button, 0 or 1. It may call talkOpen again.
// With any window open (bags, the orb, the map) the panel sits right above it and the window makes room, so both can be read and
// tapped; a tap on the panel there goes on as always, and the window takes its room back after the last line.
// talkNext()  goes to the next line, or closes after the last.   talkClose()  closes now.   talk  the open talk, or null.
// Example: talkOpen(wiz,['Are you familiar with how things work around here?'],{buttons:['I know','Show me'],onDone:(ok,b)=>{...}});
'use strict';
let talkCard=null; // the window card pushed down to make room for the panel (a full-height window on an upright phone)
const TALK_FAR=80; // game pixels, 5 tiles: walk this far from everyone in the talk and it closes (owner, Dec 15: "like a normal MMO"; was 10 tiles)
let talk=null; // {lines, i, opts, area, until, narrow}
const talkEl=(()=>{const e=document.createElement('div');e.id='talk';
  e.innerHTML='<canvas width="15" height="15"></canvas><div class="tkbody"><b></b><p></p><div class="tkgo">Tap to go on</div><div class="tkbtns"></div></div>';
  $('view').appendChild(e);return e})();
function talkOpen(speaker,lines,opts){talkClose();
  talk={lines:[].concat(lines).map(l=>Object.assign({who:speaker},typeof l==='string'?{text:l}:l)),i:0,opts:opts||{},area:curArea()};
  talkShow()}
function talkNext(){if(!talk)return;if(talk.i<talk.lines.length-1){talk.i++;talkShow()}else talkEnd(true)}
function talkClose(){talkEnd(false)}
const talkWin=()=>document.querySelector('.modal.show:not(#devUI):not(#intro)');
function talkEnd(finished,pick){const t=talk;if(!t)return;talk=null;sfxTalkStop();talkEl.style.display='none';talkPlace();if(t.opts.onDone)t.opts.onDone(finished,pick)}
function talkShow(){const t=talk,l=t.lines[t.i],w=l.who,q=s=>talkEl.querySelector(s),auto=l.auto||t.opts.auto,
    btns=t.i===t.lines.length-1&&t.opts.buttons||[];
  // The speaker's standing picture, 15 x 15 game pixels from the top of the head. Bodies are 18 tall with the feet on the
  // last row, 15 wide from column 2 (past any spare columns). One that needs its own cut gets por:[x,y] in townsfolk.js.
  const d=TOWNSFOLK[w.folk],g=q('canvas').getContext('2d');g.clearRect(0,0,15,15);
  if(d){const im=folkFrames(w.folk)[d.seq[0][0]],p=d.por||[2+(d.ox||0),im.height-18];g.drawImage(im,-p[0],-p[1])}
  q('b').textContent=w.name;q('p').textContent=l.text;q('p').style.fontStyle=l.act?'italic':'';
  q('.tkgo').style.display=auto||l.wait||btns.length||t.opts.win&&t.i===t.lines.length-1?'none':''; // a last line over its own window: the window is what's next
  q('.tkbtns').innerHTML='';btns.forEach(s=>{const b=document.createElement('button');b.textContent=s;q('.tkbtns').appendChild(b)});
  t.until=auto?time+auto:0;t.narrow=false;talkEl.style.display='flex';talkPlace();
  // The chat log keeps every line, once: opening a talk again doesn't post what's already in there (owner, Dec 15).
  const said=l.act?l.text:w.name+' says, "'+l.text+'"';if(!logHist.some(h=>h.msg===said))log(said,'#d8c8ff');
  if(l.act)sfxTalkStop();else sfxTalk(w,l.text); // sound: a short mumble in their own voice (TALK_VOICE in js/data/sounds.js)
}
// Runs with the HUD, 10 times a second: closes the panel when it should go, moves a timed line on, keeps it in place.
function talkWatch(){if(!talk)return;const w=talk.lines[talk.i].who,win=talk.opts.win;
  if(player.dead>0||win&&!$(win).classList.contains('show')||w.x!==undefined&&(curArea()!==talk.area||!talk.lines.some(l=>l.who.x!==undefined&&Math.hypot(l.who.x-player.x,l.who.y-player.y)<=TALK_FAR))){talkClose();return} // anyone in the talk counts: the wizard brings you to someone, and either may be a step further off
  if(talk.until&&time>=talk.until){talkNext();return}
  talkPlace()}
// Where it goes, measured every time, so it follows the top frames whatever size they are. Upright: from the left edge to the
// minimap, under your frame with its effects and quest line, the target's, and the buttons below them. Sideways and on a PC:
// right under the two frames, as wide as both. Its sizes grow with the frames (the text half as fast, so it still fits).
// With a window open it goes inside that window's layer, on top of the card, and css/game.css lays both out.
// Your own cast bar, the queued spell, banners and yes/no prompts move down under it while it's open.
const TALK_PUSH=['castbar','qchip','banner','promptUI'];
function talkPlace(){let dy=0,push=null;
  const w=talk&&talkWin(),home=w||$('view');
  if(talkEl.parentNode!==home){document.querySelectorAll('.modal.talking').forEach(m=>m.classList.remove('talking'));home.insertBefore(talkEl,w?w.firstChild:null);if(w)w.classList.add('talking')}
  if(talk){const v=$('view').getBoundingClientRect(),R=id=>{const e=$(id);if(!e||e.style.visibility==='hidden')return null;const r=e.getBoundingClientRect();
      return r.width?{l:(r.left-v.left)/UIZ,r:(r.right-v.left)/UIZ,t:(r.top-v.top)/UIZ,b:(r.bottom-v.top)/UIZ}:null}, // /UIZ: from screen size to the size before the desktop zoom
      hud=R('hud'),mm=R('mm'),mb=R('mountbtn'),fr=R('pframe'),k=(fr.b-fr.t)/44,px=(n,v)=>{v=Math.round(v*10)/10+'px';if(talkEl.style.getPropertyValue(n)!==v)talkEl.style.setProperty(n,v)};
    px('--por',15*Math.max(2,Math.round(44*k/15)));   // whole-number zoom: 3x beside today's 44 px frames
    px('--txt',(parseFloat(getComputedStyle(logEl).fontSize)+2.5)*(1+k)/2); // a size up from the chat log
    // The bags and the Menu are pinned to the screen's edge: the panel sits on top of them, or beside them when there's no room above.
    const card=w&&w.querySelector('.card'),pin=!!card&&getComputedStyle(card).position==='absolute';talkEl.classList.toggle('pin',pin);
    if(pin){const c=card.getBoundingClientRect(),cl=(c.left-v.left)/UIZ,cr=(c.right-v.left)/UIZ,ct=(c.top-v.top)/UIZ-(card===talkCard?parseFloat(card.style.marginTop)||0:0),up=ct-fr.b>110,
        over=!up&&cl<150,wd=up?Math.min(400,cr-cl):over?cr-cl-(LAND?62:0):Math.min(300,cl-12); // over: no room above or beside, so the window moves down under it; sideways there's no height to spare, so the panel covers its tabs instead
      px('--pl',up?(cl+cr-wd)/2:over?cl:cl-6-wd);px('--pw',wd);
      const st=talkEl.style,pt=up?'auto':ct.toFixed(1)+'px',pb=up?(v.height/UIZ-ct+6).toFixed(1)+'px':'auto';
      if(st.getPropertyValue('--pt')!==pt){st.setProperty('--pt',pt)}if(st.getPropertyValue('--pb')!==pb)st.setProperty('--pb',pb);
      if(over&&!LAND){push=card;const m=Math.round(talkEl.getBoundingClientRect().height/UIZ+6)+'px';if(card.style.marginTop!==m)card.style.marginTop=m}}
    if(!w){
    const l=hud.l,r=LAND?hud.r:Math.min(mm?mm.l-6:hud.r,talk.narrow&&mb?mb.l-6:1e9);
    const top=Math.max(...(btnsLow()?['pcol','tcol']:['pcol','tcol','topbtns']).map(R).filter(q=>q&&q.l<r&&q.r>l).map(q=>q.b))+6;
    px('left',l);px('top',top);px('width',r-l);
    const me=R('talk');
    if(!talk.narrow&&!LAND&&mb&&me.b>mb.t-4&&r>mb.l-6&&mb.b>top){talk.narrow=true;talkPlace();return} // a long line would touch the Mount button
    dy=pcui()?0:Math.max(0,Math.round(me.b+6-parseFloat(getComputedStyle($('castbar')).top)))}}
  if(talkCard&&talkCard!==push)talkCard.style.marginTop='';talkCard=push;
  TALK_PUSH.forEach(id=>{const s=dy&&!(LAND&&id==='banner')?dy+'px':'';if($(id).style.marginTop!==s)$(id).style.marginTop=s})}
// Taps: pointer events, not click, so a second finger works while your thumb steers.
{let dn=null;
  talkEl.addEventListener('pointerdown',e=>{e.preventDefault();dn=e.target});
  talkEl.addEventListener('pointerup',e=>{const was=dn;dn=null;if(!talk||!was)return;
    const b=was.closest('.tkbtns button');if(b){talkEnd(true,[...b.parentNode.children].indexOf(b));return}
    if(talk.i===talk.lines.length-1&&talk.opts.buttons||talk.lines[talk.i].wait)return; // waiting for a button, or for you to do it
    talkNext()});
  talkEl.addEventListener('touchend',e=>{if(e.cancelable)e.preventDefault()},{passive:false}); // no late click on what's under it (js/input.js)
  talkEl.addEventListener('pointercancel',()=>dn=null)}
