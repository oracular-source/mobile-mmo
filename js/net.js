// Multiplayer (owner, Nov 27): up to 8 phones (v0.186; was 4), phone to phone; built by player id so a real server can take over later (v0.157).
'use strict';
/* ---------- The shape of it (built to grow into an MMO) ----------
   Everyone is a PLAYER with an id: the host is 'h', guests are 'g1', 'g2'... (the host hands them out). Nothing in the game
   talks about "the partner": threat, targets, heals, buffs and kills all work per id, for any number of players.
   STAR: guests only link to the host. The host passes player-to-player messages on (moves, chat, heals, buffs), stamping
   who each came from, so a guest can't pretend to be someone else.
   AUTHORITY: the host's phone runs the monsters of its area for everyone (the "Authority" section below). It is the stand-in
   for a real server: when step 4 comes (Nakama), the server takes that job and speaks the same messages, so the rest of the
   game barely changes. Guests show copies ("mirrors") and send what their player did.
   INTEREST: the host sends each guest only what's near them often (monsters within SHARE.near or fighting: 10 a second;
   the rest once a second), so data per player stays flat as the world fills up.
   Phone hosting tops out at NET.max players: the host's phone runs every monster and sends to each guest itself.
   Transport: WebRTC through PeerJS (MIT; loaded from unpkg only when you tap Host or Join, so solo play and the checks never
   touch the network). PeerJS's free public server only introduces the phones; game data goes straight between them.
   ?net=local swaps PeerJS for a BroadcastChannel between tabs of one browser: the headless tests use it. */
const NET={
  lib:'https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js',
  idPrefix:'ashfen-hollow-v1-', // on the public server, so make it ours
  max:8,           // players in one game, host included (owner Nov 28: 8 is plenty; measured safe for a phone host, board card)
  rate:0.1,        // seconds between position updates (10 a second)
  quiet:8,         // seconds without a word before a player shows as "not responding"
  letters:'ABCDEFGHJKMNPQRSTUVWXYZ', // no I, L or O: easy to read out loud
  timeout:20,      // seconds to wait for the phones to link up before giving up with a clear message
  // Coming back (v0.165): a locked phone or a dropped line isn't the end. A guest keeps knocking on the same code every
  // retry seconds for up to rejoin seconds; a host keeps its code and reopens it. A player silent for drop seconds is let go,
  // so their spot is free when they come back.
  retry:5,rejoin:180,drop:30,
  // STUN servers tell each phone its public address so they can find a route to each other (free, public).
  ice:[{urls:'stun:stun.l.google.com:19302'},{urls:'stun:stun1.l.google.com:19302'},{urls:'stun:stun.cloudflare.com:3478'}],
  // A relay (TURN) server (v0.181): when two phones can't reach each other directly (the same home Wi-Fi is the usual case:
  // the router won't pass traffic back in to itself), the game data goes through the relay instead. Default: Metered's free
  // Open Relay, which hands out logins from a public shared secret (no account; about 20 GB a month shared, and a guest
  // uses roughly 30 MB an hour, only while relayed). Anyone can put their own relay in Menu → Group → Own relay.
  relay:{host:'staticauth.openrelay.metered.ca',secret:'openrelayprojectsecret',hours:24}
};
const net={role:null,state:'off',code:'',err:'',step:'',stepT:0,myId:'',links:new Map(),seq:0,host:null,peer:null,chan:null,lid:'',
  sendT:0,heardT:0,quiet:false,knock:false,shared:false,was:'',lostT:0,retryT:0,reopenT:0};
// Everyone else in the game, by id. x, y ease toward tx, ty so movement looks smooth at 10 updates a second.
const peers=new Map();
// This build's version, read from net.js's own cache tag, so phones on different versions get told to reload.
const GAME_V=((document.currentScript&&document.currentScript.src||'').match(/v=([\d.]+)/)||[])[1]||'?';
// An area's name from its zone id, even for an area you haven't been to yet (it may not be built here).
function zoneName(z){const k=AREA_OF[z];return k&&MAPS[k]?MAPS[k].name:null}
const netLocal=/[?&]net=local/.test(location.search);
function netName(){return (settings.netName||C.name).slice(0,14)}
const netRand=n=>{let s='';for(let i=0;i<n;i++)s+=NET.letters[Math.floor(Math.random()*NET.letters.length)];return s}; // not rng(): never touch the game's dice
function netCode(){return netRand(4)}
function netStatus(){renderGroup()}
const nowS=()=>performance.now()/1000;
// Which part of connecting we're on, shown on screen and in the Log, so a stuck join says where it stuck (v0.138).
function netStep(t){net.step=t;net.stepT=nowS();log('Group: '+t,'#7fa8c0');netStatus()}
function netWatch(){const t0=nowS(),role=net.role;
  setTimeout(()=>{if(net.state==='on'||net.state==='off'||net.role!==role||nowS()-t0<NET.timeout-0.5)return;
    if(net.role==='host'&&net.state==='waiting'&&!net.knock)return; // a host just waiting for someone is fine
    netFail('Could not link the phones (stuck at: '+net.step+'). Try with one phone on mobile data, then send Claude this message (the relay may be down or blocked).')},NET.timeout*1000)}
function netLib(){return new Promise((ok,bad)=>{if(window.Peer)return ok();
  const s=document.createElement('script');s.src=NET.lib;s.onload=()=>window.Peer?ok():bad(new Error('PeerJS missing'));s.onerror=()=>bad(new Error('Could not load the connection library. Check your internet.'));document.head.appendChild(s)})}
function netFail(msg){net.err=msg;netClose(true);log('Group: '+msg,'#ff8a80')}

/* ---------- Relay (TURN) ---------- */
// The servers a phone may use to reach the others: the STUN ones (find your public address) plus a relay. Built once per
// Host / Join. Own relay (settings.netRelay): "turn:host:port user password" for your own TURN server, or an https link
// that returns {iceServers:[...]} (a Metered app link, for example). If the relay can't be set up, play goes on without it.
function netIce(){const own=(settings.netRelay||'').trim();net.ice=NET.ice.slice();net.relay='';
  if(own){if(/^https:\/\//i.test(own))return fetch(own).then(r=>r.json()).then(j=>{const l=Array.isArray(j)?j:j&&j.iceServers;if(Array.isArray(l)&&l.length){net.ice=net.ice.concat(l);net.relay='own'}}).catch(()=>{log('Group: could not reach your own relay link; trying without it.','#ffd27a')});
    const p=own.split(/\s+/);if(/^turns?:/i.test(p[0])){net.ice.push({urls:p[0],username:p[1]||'',credential:p[2]||''});net.relay='own'}return Promise.resolve()}
  // Open Relay's shared-secret logins (the standard TURN REST scheme): name = expiry time, password = HMAC-SHA1 of it.
  if(!(window.crypto&&crypto.subtle))return Promise.resolve();const R=NET.relay,user=Math.floor(Date.now()/1000+R.hours*3600)+':ashfen',enc=new TextEncoder();
  return crypto.subtle.importKey('raw',enc.encode(R.secret),{name:'HMAC',hash:'SHA-1'},false,['sign']).then(k=>crypto.subtle.sign('HMAC',k,enc.encode(user))).then(sig=>{
    const pass=btoa(String.fromCharCode.apply(null,new Uint8Array(sig)));
    net.ice.push({urls:['turn:'+R.host+':80','turn:'+R.host+':80?transport=tcp','turn:'+R.host+':443','turns:'+R.host+':443?transport=tcp'],username:user,credential:pass});net.relay='open'}).catch(()=>{})}
// How a link is going: straight phone to phone, or through the relay. Read from the connection's own report.
function netRoute(c,set){const pc=c&&c.peerConnection;if(!pc||!pc.getStats)return;
  pc.getStats().then(st=>{let pair=null;st.forEach(r=>{if(r.type==='transport'&&r.selectedCandidatePairId)pair=st.get(r.selectedCandidatePairId)});
    if(!pair)st.forEach(r=>{if(r.type==='candidate-pair'&&r.state==='succeeded'&&(r.nominated||r.selected)&&!pair)pair=r});
    const lc=pair&&st.get(pair.localCandidateId),rc=pair&&st.get(pair.remoteCandidateId);if(!lc)return;
    set(lc.candidateType==='relay'||(rc&&rc.candidateType==='relay')?'relay':'direct');netStatus()}).catch(()=>{})}

/* ---------- Transport: host and join ---------- */
// A link is one guest as the host sees it (or the host as a guest sees it): an id and a way to send.
// was: the id a returning guest had before (their old link is let go first, so they don't count twice). If the game is full,
// the longest-silent player who's gone quiet makes room (most likely the one coming back on a new line).
function hostRoom(was){if(was&&net.links.has(was))hostDrop(was,false);if(net.links.size<NET.max-1)return true;
  let worst=null;net.links.forEach(L=>{const q=nowS()-(L.heardT||0);if(q>NET.quiet&&(!worst||q>worst.q))worst={id:L.id,q:q}});
  if(worst){hostDrop(worst.id,false);return true}return false}
function hostAddLink(send,close){if(net.links.size>=NET.max-1)return null;const id='g'+(++net.seq),L={id:id,send:send,close:close};net.links.set(id,L);return L}
function netHost(){if(net.state!=='off')return;net.role='host';net.myId='h';net.code=netCode();net.err='';net.state='opening';netStatus();
  if(netLocal){netLocalOpen();return}
  netLib().then(netIce).then(hostPeer).catch(e=>netFail(e.message))}
// The host's line to the matchmaker under its code. Also used to reopen the same code after a locked phone (v0.165).
function hostPeer(){const back=net.state==='on'||net.state==='waiting';
    if(!back)netStep('reaching the matchmaker…');
    try{if(net.peer)net.peer.destroy()}catch(e){}
    const p=new Peer(NET.idPrefix+net.code.toLowerCase(),{config:{iceServers:net.ice||NET.ice}});net.peer=p;
    p.on('open',()=>{net.reopenT=0;if(net.state==='on'){if(back)log('Group: your game is open again (code '+net.code+').','#9fd8ff');return}
      net.state='waiting';net.step='waiting for players';netStatus();log('Group: hosting. Your code is '+net.code+'.','#9fd8ff')});
    p.on('connection',c=>{const was=c.metadata&&typeof c.metadata.was==='string'?c.metadata.was:'';
      if(!hostRoom(was)){c.on('open',()=>{c.send({t:'full'});setTimeout(()=>c.close(),300)});return}
      net.knock=true;if(net.state!=='on')netStep('a player found you; linking the phones…');
      c.on('iceStateChanged',st=>{if(net.state!=='on'&&net.state!=='off')netStep('phone to phone: '+iceWord(st))});
      c.on('open',()=>{const L=hostAddLink(d=>c.send(d),()=>c.close());if(!L){c.send({t:'full'});return}setTimeout(()=>netRoute(c,r=>{L.route=r;const p=peers.get(L.id);if(p)p.route=r}),1500);
        c.on('data',d=>hostIn(L,d));c.on('close',()=>hostDrop(L.id,false));c.on('error',()=>hostDrop(L.id,false));hostWelcome(L)});
      if(net.state!=='on')netWatch()});
    // Already hosting (back from a locked phone): the matchmaker may still hold the old line under this code for a while,
    // so keep trying to reopen it instead of giving up. Players still linked keep playing meanwhile.
    p.on('error',e=>{if(net.peer!==p)return;if(net.state==='on'||net.state==='waiting'){hostReopenLater();return}
      netFail(e.type==='unavailable-id'?'That code is taken. Tap Host again for a new one.':'Connection error ('+(e.type||e.message)+').')});
    p.on('disconnected',()=>{if(net.peer!==p)return;if(net.state==='waiting'||net.state==='on')try{p.reconnect()}catch(e){hostReopenLater()}}) // lost the introducer: keep the code open for late joiners
}
function hostReopenLater(){if(!net.reopenT)net.reopenT=nowS();if(nowS()-net.reopenT>NET.rejoin){log('Group: could not reopen your code. Players still linked can keep playing; Leave and Host again for new ones.','#ffd27a');net.reopenT=0;return}
  setTimeout(()=>{if(net.role==='host'&&(net.state==='on'||net.state==='waiting')&&(!net.peer||net.peer.destroyed||net.peer.disconnected))hostPeer()},NET.retry*1000)}
function netJoin(code){if(net.state!=='off')return;code=(code||'').toUpperCase().replace(/[^A-Z]/g,'');
  if(code.length!==4){net.err='Type the 4-letter code from the host.';netStatus();return}
  net.role='guest';net.code=code;net.err='';net.was='';net.state='opening';netStatus();
  if(netLocal){netLocalOpen();return}
  netWatch();netStep('loading the connection library…');
  netLib().then(netIce).then(guestPeer).catch(e=>netFail(e.message))}
// One try at reaching the host. While coming back (state 'rejoin') a failure just waits for the next try.
function guestPeer(){const code=net.code,back=net.state==='rejoin';
    if(!back)netStep('reaching the matchmaker…');
    try{if(net.peer)net.peer.destroy()}catch(e){}
    const p=new Peer({config:{iceServers:net.ice||NET.ice}});net.peer=p;
    p.on('open',()=>{if(net.peer!==p)return;if(!back){net.state='joining';netStep('found the matchmaker; asking for game '+code+'…')}
      const c=p.connect(NET.idPrefix+code.toLowerCase(),{reliable:true,serialization:'json',metadata:{was:net.was||''}});
      const H={id:'h',send:d=>c.send(d),close:()=>c.close(),c:c};net.host=H;
      c.on('iceStateChanged',st=>{if(net.state!=='on'&&net.state!=='off'&&net.state!=='rejoin')netStep('phone to phone: '+iceWord(st))});
      c.on('open',()=>setTimeout(()=>netRoute(c,r=>{net.route=r}),1500));
      c.on('data',d=>{if(net.host===H)guestIn(d)});c.on('close',()=>{if(net.host===H)netLost()});c.on('error',()=>{if(net.host===H)netLost()})});
    p.on('error',e=>{if(net.peer!==p)return;if(net.state==='rejoin'){try{p.destroy()}catch(x){}return} // the next try comes round by itself
      netFail(e.type==='peer-unavailable'?'No game with code '+code+'. Check the code, and that the host is still on Host.':'Connection error ('+(e.type||e.message)+').')})}
const iceWord=st=>({checking:'trying routes…',connected:'linked, opening…',completed:'linked, opening…',failed:'no route found (even through the relay)',disconnected:'line dropped',closed:'closed'}[st]||st);
// Test transport: one BroadcastChannel per code; every tab has a random id (lid) and messages carry who they're for.
function netLocalOpen(){const ch=new BroadcastChannel('ashfen-net-'+net.code);net.chan=ch;net.lid=netRand(8);const byLid=new Map();
  ch.onmessage=e=>{const x=e.data;if(!x)return;
    if(net.role==='host'){
      if(x.k==='knock'){if(!hostRoom(x.was||'')){ch.postMessage({to:x.lid,d:{t:'full'}});return}const L=hostAddLink(d=>ch.postMessage({to:x.lid,d:d}),()=>{});if(!L){ch.postMessage({to:x.lid,d:{t:'full'}});return}byLid.set(x.lid,L);hostWelcome(L);return}
      if(x.to==='h'){const L=byLid.get(x.from);if(L)hostIn(L,x.d)}return}
    if(x.to===net.lid)guestIn(x.d)};
  if(net.role==='host'){net.state='waiting';log('Group: hosting. Your code is '+net.code+'.','#9fd8ff')}
  else{if(net.state!=='rejoin')net.state='joining';net.host={id:'h',send:d=>ch.postMessage({to:'h',from:net.lid,d:d}),close:()=>ch.close()};ch.postMessage({k:'knock',lid:net.lid,was:net.was||''})}
  netStatus()}
// Host: a guest is in. Give them their id, then say hello so they know who you are.
function hostWelcome(L){L.heardT=nowS();try{L.send({t:'welcome',id:L.id,f:'h'})}catch(e){}
  if(net.state!=='on')netOpened();else{netHello(L.id);netSendState()}}
function netOpened(){if(net.state==='rejoin'){log('Group: back in the game.','#9fd8ff');banner('Reconnected','Playing together again')}net.lostT=0;net.state='on';net.step='';net.knock=false;net.heardT=nowS();net.quiet=false;net.err='';netHello();netSendState();netStatus()}
function netHello(to){const d={t:'hi',name:netName(),cls:CLS,v:GAME_V};if(to)netTo(to,d);else netSend(d);if(soul.list.length)netSoul(to)} // then your souls, if you have any out
/* ---------- Routing ---------- */
// netSend: to everyone (a guest sends to the host, which passes it on when it's for everyone). netTo: to one player.
function netSend(d){if(net.state!=='on'&&d.t!=='hi'&&d.t!=='bye')return;d.f=net.myId;
  if(net.role==='host')net.links.forEach(L=>{try{L.send(d)}catch(e){}});else if(net.host)try{net.host.send(d)}catch(e){}}
function netTo(id,d){if(net.state!=='on'&&d.t!=='hi')return;d.f=net.myId;d.to=id;
  if(net.role==='host'){const L=net.links.get(id);if(L)try{L.send(d)}catch(e){}}else if(net.host)try{net.host.send(d)}catch(e){}}
// Host: to every guest standing in this area (the ones its monsters matter to).
function netZone(d,except){if(net.role!=='host')return;d.f='h';peers.forEach(p=>{if(p.id!==except&&p.z===zoneId){const L=net.links.get(p.id);if(L)try{L.send(d)}catch(e){}}})}
const RELAY={sh:1,bd:1,s:1,c:1,say:1,hi:1,pa:1,soul:1,rs:1}; // rs: someone woke at the safe spot (teammate jump, below) // player-to-player messages the host passes on to everyone else
// Host: a message from a guest. Stamp who sent it, pass it on if it's for someone else, then handle it.
function hostIn(L,d){if(!d||!d.t)return;d.f=L.id;L.heardT=nowS();const p=peers.get(L.id);if(p){p.heardT=L.heardT;if(p.quiet){p.quiet=false;netStatus()}}
  if(d.t==='bye'){hostDrop(L.id,!d.away);return} // away: their page went to sleep (they may come back)
  if(d.to&&d.to!=='h'){const T=net.links.get(d.to);if(T)try{T.send(d)}catch(e){}return}
  if(RELAY[d.t])net.links.forEach(o=>{if(o!==L)try{o.send(d)}catch(e){}});
  netMsg(d)}
// Guest: a message from the host (its own, or passed on from another guest).
function guestIn(d){if(!d||!d.t)return;net.heardT=nowS();if(net.quiet){net.quiet=false;netStatus()}
  if(d.t==='welcome'){net.myId=d.id;netOpened();return}
  if(d.t==='full'){netFail('That game is full ('+NET.max+' players).');return}
  if(d.to&&d.to!==net.myId)return;
  const p=peers.get(d.f);if(p)p.heardT=net.heardT;
  if(d.t==='bye'&&d.f==='h'){if(d.away){netLost();return}netClose(true);log('Group: the host left the game.','#9fd8ff');return} // away: the host's page went to sleep; wait for them
  if(d.t==='gone'){peerGone(d.id,d.why==='lost'?'lost the connection':'left the game');return}
  netMsg(d)}
// Host: a guest left (bye) or their line dropped. Everyone else hears about it.
function hostDrop(id,bye){const L=net.links.get(id);if(!L)return;net.links.delete(id);try{L.close()}catch(e){}
  netSend({t:'gone',id:id,why:bye?'bye':'lost'});peerGone(id,bye?'left the game':'lost the connection')}
// Leave on purpose (bye tells everyone right away) or after a failure.
function netClose(quietly){if(net.state==='on'&&!quietly)netSend({t:'bye'});
  net.links.forEach(L=>{try{L.close()}catch(e){}});try{if(net.host)net.host.close()}catch(e){}try{if(net.peer)net.peer.destroy()}catch(e){}try{if(net.chan)net.chan.close()}catch(e){}
  const had=peers.size>0;net.links.clear();net.host=null;net.peer=null;net.chan=null;net.state='off';net.role=null;net.myId='';net.step='';net.knock=false;net.was='';net.lostT=0;net.reopenT=0;net.route='';player.follow=null;F.goal=null;
  if(had&&!quietly)log('Group: you left the game.','#9fd8ff');peers.clear();player.allyId=null;netStatus()}
// Guest: the line to the host dropped (their phone locked, a tunnel, a lost signal). Don't give up: keep the code and knock
// again every few seconds (v0.165). The others drop out of sight until you're back; your id is sent along so the host lets
// your old line go.
function netLost(){if(net.state==='off'||net.role!=='guest')return;
  if(net.state!=='on'&&net.state!=='rejoin'){net.err='';netClose(true);log('Group: lost the connection to the host. Host or join again to reconnect.','#ff8a80');return}
  if(net.state==='rejoin')return;
  if(net.myId)net.was=net.myId;const H=net.host;net.host=null;try{if(H)H.close()}catch(e){}try{if(net.chan)net.chan.close()}catch(e){}net.chan=null;
  net.state='rejoin';net.lostT=nowS();net.retryT=0;net.quiet=false;
  peers.forEach((p,id)=>{if(id!=='h')peers.delete(id)});const h=peers.get('h');if(h)h.quiet=true;player.allyId=null;
  log('Group: lost the host. Trying to reconnect (up to '+Math.round(NET.rejoin/60)+' min)…','#ffd27a');netStatus()}
// Guest, every frame while coming back: knock again every NET.retry seconds, give up after NET.rejoin.
function rejoinTick(){if(net.state!=='rejoin')return;const t=nowS();
  if(t-net.lostT>NET.rejoin){net.err='The host did not come back. Join again when they are back on Host.';netClose(true);log('Group: '+net.err,'#ff8a80');return}
  if(document.hidden||t<net.retryT)return;net.retryT=t+NET.retry;
  if(netLocal){try{if(net.chan)net.chan.close()}catch(e){}netLocalOpen();return}
  if(window.Peer)guestPeer()}

/* ---------- Players ---------- */
const peersHere=()=>{const o=[];if(net.state!=='on')return o;peers.forEach(p=>{if(p.z===zoneId&&!p.dead)o.push(p)});return o};
const peerHere=p=>!!(p&&p.net&&net.state==='on'&&peers.get(p.id)===p&&p.z===zoneId&&!p.dead);
function peerGone(id,why){const p=peers.get(id);if(!p)return;if(net.role==='host'){netAllyDown(id);charmFreeAll(id)}peers.delete(id);if(player.allyId===id)player.allyId=null;
  log('Group: '+p.name+' '+why+'.','#9fd8ff');netStatus()}
// Fill in a player from a hello or a state update.
function peerUpsert(d){const id=d.f;if(!id||id===net.myId)return null;const cls=CLASSES[d.cls]?d.cls:'druid';let p=peers.get(id);const known=!!p;
  if(!p){p={id:id,net:1,name:'',cls:cls,x:0,y:0,tx:0,ty:0,dir:1,walk:0,heardT:nowS()};peers.set(id,p)}
  p.name=String(d.name||'Player').slice(0,14);p.cls=cls;
  if(d.t!=='s')return p;
  const zoneChanged=p.z!==d.z,wasHere=p.z===zoneId;
  if(known&&zoneChanged&&p.z){log('Group: '+p.name+(d.z===zoneId?' is here with you.':' went to '+(zoneName(d.z)||'another area')+'.'),'#9fd8ff');netStatus()}
  if(net.role==='host'&&wasHere&&zoneChanged)netAllyDown(id); // left your area: your monsters forget them
  p.z=d.z;p.tx=d.x;p.ty=d.y;if(zoneChanged||Math.hypot(p.x-d.x,p.y-d.y)>48){p.x=d.x;p.y=d.y} // a jump (new area, a blink): snap instead of sliding
  if(d.dead&&!p.dead&&net.role==='host')netAllyDown(id);
  if(!d.dead)p.deadT=null;else if(!p.dead)p.deadT=known&&wasHere&&!zoneChanged?time:-99; // when they fell (js/anim.js deathDraw): seen falling here, else already lying // down: monsters on them go home (unless someone else is fighting them)
  {const mt=!!d.mt;if(known&&!zoneChanged&&d.z===zoneId&&mt!==!!p.mt)horsePuff(d.x,d.y);p.mt=mt;if(mt){p.coat=String(d.hc||'chestnut');p.saddle=String(d.hs||'violet')}} // on their horse (M1): drawn mounted, the same poof when it comes or goes
  p.hid=!!d.hid;p.fd=+d.fd||0;p.fdStill=p.fd===2; // a Monk lying in Feign Death (2: Still Water, perfectly still; js/anim.js monkLie)
  p.dir=d.d<0?-1:1;p.moving=!!d.m;p.sit=!!d.sit;p.dead=!!d.dead;p.hp=d.hp;p.mhp=d.mhp||1;if(p.lv&&d.lv>p.lv&&typeof confetti==='function')confetti(p.id);p.lv=d.lv;p.w=d.w&&ITEMS[d.w]?d.w:'';p.cast=d.c&&typeof d.c==='object'?d.c:null;
  if(p.cast){const t0=time-Math.max(0,+p.cast.e||0);if(p.castT0==null||Math.abs(p.castT0-t0)>0.25)p.castT0=t0}else p.castT0=null; // when their cast started (their cast hold's raise and wobble, js/anim.js)
  // MP1 (owner, Dec 15): the shields you can see on them, the songs they play, and their poisons on the monsters you share.
  p.bu=+d.bu||0;p.songs=Array.isArray(d.so)?d.so.slice(0,2).filter(k=>{const a=clsAb(cls,k);return a&&a.kind==='song'}):[];
  p.dots=(Array.isArray(d.dt)?d.dt.slice(0,DOTS_OUT):[]).filter(q=>Array.isArray(q)&&+q[2]>0).map(q=>Object.assign({nid:q[0],k:id+q[1],end:time+Math.min(120,+q[2])},dotLook(cls,String(q[1]))));
  p.ch=d.ch&&ITEMS[d.ch]?d.ch:'';p.hd=d.hd&&ITEMS[d.hd]?d.hd:'';p.oh=d.oh&&ITEMS[d.oh]?d.oh:'';p.lg=d.lg&&ITEMS[d.lg]?d.lg:''; // their chest, head, legs and off-hand looks
  const pl=Array.isArray(d.pt)?d.pt.slice(0,2):[];p.pets=pl.map((q,i)=>{const o=(p.pets&&p.pets[i]&&p.pets[i].img===q[0])?p.pets[i]:{rpet:1,img:IMG[q[0]]?q[0]:'pet',x:q[1],y:q[2],walk:0};
    o.tx=q[1];o.ty=q[2];if(!(o.swT>0))o.dir=q[3]<0?-1:1;o.hp=q[4];o.maxhp=q[5]||1;o.charm=q[6]?1:0;o.pid=p.id;if(zoneChanged||Math.hypot(o.x-q[1],o.y-q[2])>48){o.x=q[1];o.y=q[2]}return o});
  // Their ground circles, totem, traps and Phantasm copy (Dec 10): drawn on your phone, looks only (the hits stay theirs).
  const okN=v=>typeof v==='number'&&isFinite(v);
  const old=p.grounds||[],dec0=p.dec,since=id=>p.pose&&p.pose.ab===id&&time-p.pose.t0<0.8?p.pose.t0:-99; // since: when they cast it, or long ago if you only just met
  p.grounds=(Array.isArray(d.gr)?d.gr.slice(0,3):[]).filter(g=>Array.isArray(g)&&okN(g[0])&&okN(g[1])).map(g=>({x:g[0],y:g[1],r:Math.min(80,Math.max(4,+g[2]||16)),col:typeof g[3]==='string'?g[3].slice(0,9):'#cfc8b2',totem:!!g[4],t:+g[5]||9,hp:g[6],age:g[7],w:g}));
  if(p8Own(p.cls,'consec'))p.grounds.forEach(g=>{if(!okN(g.hp)||!okN(g.age))return;const w=old.find(o=>o.holy&&o.x===g.x&&o.y===g.y&&o.t>=g.t-0.5); // Consecrate: the light runs out from their mace as it did on their phone (js/anim.js holyOpen)
    if(w)g.holy=w.holy;else if(p.z===zoneId)holyOpen(g,Math.max(0,Math.min(1,g.hp)),p,g.age)});
  // Their Flame Wall (g[6], g[7]: which way it runs, how big it burns): the same fire as on their phone, kept while it burns (js/anim.js).
  p.grounds.forEach(g=>{const q=g.w;delete g.w;if(!okN(q[6])||!p8Own(p.cls,'fwall'))return;const o=old.find(o=>o.fire&&o.x===g.x&&o.y===g.y&&g.t<=o.t+0.3);
    if(o)g.fire=o.fire;else fireWall(g,Math.cos(q[6]),Math.sin(q[6]),Math.max(0,Math.min(1,+q[7]||0)),since('fwall'))});
  p.traps=(Array.isArray(d.tr)?d.tr.slice(0,2):[]).filter(q=>Array.isArray(q)&&okN(q[0])&&okN(q[1])).map(q=>({x:q[0],y:q[1]}));
  p.dec=Array.isArray(d.dc)&&okN(d.dc[0])&&okN(d.dc[1])?{pdec:1,p:p,x:d.dc[0],y:d.dc[1],dir:d.dc[2]<0?-1:1}:null;if(p.dec)p.dec.t0=dec0&&dec0.x===p.dec.x&&dec0.y===p.dec.y&&dec0.t0>-99?dec0.t0:since('phantasm'); // t0: it slides out of them (js/anim.js ghostDraw)
  return p}
// A player's picture: their class's rags look with their weapon and gear looks (same pictures as yours, built once and kept).
function peerImg(r){const it=r.w&&ITEMS[r.w],wid=it&&WEAPON_LOOKS[it.wt]&&it.look&&CLASS_WEAPON[r.cls]?r.w:'',
    eq={chest:r.ch,head:r.hd,legs:r.lg},lk=gearLk(eq),ol=offLook(r.cls,r.oh),off=offKey(r.cls,r.oh,time-(r.fightT==null?-99:r.fightT)<4&&!(r.strumT>time)),
    k='rags_'+r.cls+'|'+wid+'|'+lk.chest+lk.head+lk.legs+'|'+off+ol;
  if(!IMG[k])IMG[k]=mkRags(r.cls,wid,lk,off,ol)||IMG.druid;return IMG[k]}

/* ---------- What teammates see of you (MP1, owner Dec 15) ---------- */
const clsAb=(cls,id)=>CLASSES[cls]&&CLASSES[cls].abilities.find(a=>a.id===id)||null; // another class's ability
// A poison's icon on the target frame, from its owner's class; the few that aren't abilities have their own.
const DOT_LOOK={bleed:['dagger','#ff8a80','Bleed'],burn:['flame','#ff9a4a','Burn'],bomb:['flame','#ff9a4a','Living Bomb']};
function dotLook(cls,id){const a=clsAb(cls,id),q=DOT_LOOK[id];return a?{icon:a.icon||'drip',col:a.col,name:a.name}:q?{icon:q[0],col:q[1],name:q[2]}:{icon:'drip',col:'#9be37a',name:'Poison'}}
const DOTS_OUT=16,NO_DOTS=[];
// Your poisons on shared monsters: [monster, poison, seconds left]. Looks only: the ticks stay on your phone, as before.
function dotsOut(){if(!net.shared)return undefined;const o=[];for(const m of mobs){if(m.dead||m.nid==null||!m.dots.length)continue;
    for(const d of m.dots){if(o.length>=DOTS_OUT)return o;if(!o.some(q=>q[0]===m.nid&&q[1]===d.id))o.push([m.nid,d.id,Math.ceil(d.t)])}}return o.length?o:undefined}
// Teammates' poisons on this monster.
function theirDots(m){if(net.state!=='on'||!net.shared||m.nid==null)return NO_DOTS;let o=NO_DOTS;
  peers.forEach(p=>{if(p.z===zoneId&&p.dots)p.dots.forEach(d=>{if(d.nid===m.nid&&d.end>time)o=o.concat(d)})});return o}
// Songs help the Bard's group (owner, Dec 15): everyone within heal range gets `team` of it (js/data/classes.js: half).
// Mending heals with each pulse (netTeamHeal); Travel and Chant count while he plays. Your own song wins, they never add up.
function teamSongs(){const o=[];if(net.state!=='on'||simState.busy)return o;
  peersHere().forEach(p=>(p.songs||[]).forEach(k=>{const a=clsAb(p.cls,k);if(a&&a.team&&dist(player,p)<=SHARE.healRange&&!o.some(q=>q.id===a.id))o.push(a)}));return o}
function teamSong(kind){let x=0;if(net.state==='on')teamSongs().forEach(a=>{if(a.song===kind)x=Math.max(x,a.team)});return x}
// A small heal for every teammate `near` says yes to (Song of Mending, Consecrate).
function netTeamHeal(name,h,near){if(net.state!=='on'||simState.busy)return;h=Math.max(1,Math.round(h));
  peersHere().forEach(p=>{if(!near(p))return;netTo(p.id,{t:'hl',h:h,n:name,q:1});if(p.hp<p.mhp)floatText(p.x,p.y-22,'+'+h,'#7dffa6',0,'small')})}
// Blood Draw: where the enemies it hit stood (8 at most), so the others see the blood fly into you (js/anim.js bloodDraw). z: how big it looks.
function netBlood(hits,z){if(net.state==='on'&&!simState.busy)netSend({t:'bd',h:hits.slice(0,8),hz:Math.round(z*100)/100})}
// Someone's heal number, for the others (who: the healed player's id).
function netShowHeal(who,h){if(net.state==='on'&&!simState.busy&&h>0)netSend({t:'sh',i:who,h:Math.round(h)})}

/* ---------- Messages ---------- */
// What you look like right now. Short keys: this goes out 10 times a second.
function netSendState(){const p=player,moving=p.tx!==null||joy.active||(settings.move==='hold'&&joy.id!==null)||keyMove();
  const w=inv.equip.weapon;
  netSend({t:'s',z:zoneId,x:Math.round(p.x*10)/10,y:Math.round(p.y*10)/10,d:p.dir,m:moving&&!p.sit?1:0,sit:p.sit?1:0,mt:riding()?1:0,hc:riding()?horse.coat:undefined,hs:riding()&&horse.saddle!=='violet'?horse.saddle:undefined,dead:p.dead>0?1:0,hid:hidden()||p.fd>0?1:0,fd:p.fd>0?(p.fdStill?2:1):0,
    hp:Math.round(p.hp),mhp:Math.round(maxHP(p.lvl)),lv:p.lvl,cls:CLS,w:w&&ITEMS[w]?w:'',name:netName(),ch:inv.equip.chest||'',hd:inv.equip.head||'',oh:inv.equip.offhand||'',lg:inv.equip.legs||'',
    pt:[pet,pet2].filter(q=>q&&q.hp>0).map(q=>[q.img||'pet',Math.round(q.x),Math.round(q.y),q.dir<0?-1:1,Math.round(q.hp),Math.round(q.maxhp),q.charm?1:0]),
    gr:grounds.map(g=>[Math.round(g.x),Math.round(g.y),Math.round(g.r),g.col,g.totem?1:0,Math.round(g.t*10)/10].concat(g.holy?[Math.round(g.holy.p*100)/100,Math.round((time-g.holy.t0)*100)/100]:g.fire?[Math.round(g.fire.a*100)/100,Math.round(g.fire.p*100)/100]:[])), // your ground circles and totem (owner, Dec 10: teammates couldn't see them)
    tr:traps.map(q=>[Math.round(q.x),Math.round(q.y)]),dc:decoy?[Math.round(decoy.x),Math.round(decoy.y),decoy.dir<0?-1:1]:0, // your Spike Traps and Phantasm copy, looks only
    bu:buffMask()||undefined,so:p.songs&&p.songs.length?p.songs:undefined,dt:dotsOut(), // shields that show, songs playing, your poisons (MP1)
    c:p.cast&&(!p.cast.a.melee||dullCast(CLS,p.cast.a.id))?{n:p.cast.a.name,id:p.cast.a.id,col:p.cast.a.col,p:Math.min(1,p.cast.time/p.cast.a.cast),e:Math.round(p.cast.time*100)/100,ai:castAimed(p.cast.a)?1:0,su:castSu(p.cast.a),L:p.cast.a.cast,tx:p.cast.a.tgt&&p.cast.t&&p.cast.t!==p?Math.round(p.cast.t.x):undefined,ty:p.cast.a.tgt&&p.cast.t&&p.cast.t!==p?Math.round(p.cast.t.y):undefined}:0})} // tx, ty: where their target is, so an 8-direction cast aims at it on your screen too; e, ai, su, L: seconds in, aimed (offensive) or not, su 1 summon wave, 2 buff hold (older versions ignore it), and the whole cast time, for the cast hold others see
function netMsg(d){
  if(d.t==='hi'){const first=!peers.get(d.f),p=peerUpsert(d);if(!p)return;
    if(first){log('Group: '+p.name+' ('+(CLASSES[d.cls]?CLASSES[d.cls].name:d.cls)+') joined. Say hi from Menu → Group.','#9fd8ff');banner('Playing together',p.name+' is here');if(soul.list.length)netSoul(d.f)} // a newcomer sees your souls too
    if(d.v!==GAME_V)log('Group: '+p.name+' is on v'+d.v+', you are on v'+GAME_V+'. Both reload the page so you match.','#ffd27a');netStatus();return}
  if(d.t==='s'){peerUpsert(d);return}
  if(authIn(d)||mirrorIn(d)||partyIn(d))return;
  const p=peers.get(d.f);if(!p)return;
  if(d.t==='c'){if(peerHere(p))peerMove(p,d);return}
  if(d.t==='sh'){const q=d.i===net.myId?null:peers.get(d.i),h=Math.max(0,Math.min(99999,Math.round(+d.h||0)));if(q&&h&&peerHere(q))floatText(q.x,q.y-22,'+'+h,'#7dffa6',0,'small');return} // a teammate was healed
  if(d.t==='bd'){if(peerHere(p)&&Array.isArray(d.h))bloodDraw(p,d.h.slice(0,8).filter(q=>Array.isArray(q)&&isFinite(+q[0])&&isFinite(+q[1])).map(q=>[+q[0],+q[1]]),+d.hz||0);return} // their Blood Draw: the streams fly into them
  if(d.t==='soul'){soulIn(p,d);return}
  if(d.t==='rs'){p.dead=false;p.deadT=null;jumpIn(p,d);return} // they woke (their next update says so too)
  if(d.t==='pa'){const o=p.pets&&p.pets[d.i|0];if(o&&peerHere(p)){const t={x:+d.x||0,y:+d.y||0};petLunge(o,t);burst(t.x,t.y-6,d.c||'#cfc8b2',3)}return} // their pet's swing
  if(d.t==='say'&&typeof d.text==='string'){const t=d.text.slice(0,120);if(peerHere(p))say(p,t,true);else log(p.name+' says, "'+t+'"','#d8c8ff')}}
// Called when you cast anything (js/combat.js applyAbilityCore): the others see the move as you do (v0.172): your attack or
// cast pose, the weapon aura on a basic attack, the swing arc or thrust of an ability, a spell's beam to its target and a
// burst where it lands. Only what the move looks like goes out (who it hit and for how much is the monster's business).
// Short keys: main attacks go out every swing.
function netCast(a,t){if(net.state!=='on'||simState.busy||!a)return;
  const main=a===ABI[loadout[0]],phys=!!((a.melee||a.shot)&&(a.tgt||a.kind==='cleave')),tg=t&&!t.dead&&t!==player?t:null;
  const d={t:'c',id:a.id,n:a.name,col:a.col,mn:main?1:0,ph:phys?1:0,ins:a.cast>0?0:1,ml:a.melee?1:0};if(skillMove(a)!==a.id)d.mv=skillMove(a); // mv: an upgrade's own move
  if(!phys&&!a.melee){d.ai=castAimed(a)?1:0;d.gt=Math.round(glowLv(a)*100)/100;if(isSpellBolt(a))d.bo=1;if(castSu(a))d.su=castSu(a)} // the cast hold others see: aimed or raised high, its length, a bolt; gt: its size at your level, so they see your spells grow
  if(a.kind==='detonate'&&pet){d.px=Math.round(pet.x);d.py=Math.round(pet.y)} // the blast is on the pet
  if(a.kind==='cleave')d.cr=Math.round(a.radius||16);if(a.id==='nova')d.hz=Math.round(hitSize(a,spellMult())*100)/100; // hz: how big it looks (js/anim.js hitSize)
  if(tg){d.tx=Math.round(tg.x);d.ty=Math.round(tg.y);if(a.beam||a.shot)d.bm=a.beam||'#9fd0d0'}
  if(phys&&main)d.au=weaponShown()?1:0;
  if(a.id==='stab')d.ds=1; // the Rogue's double stab: the others see both daggers too
  if(a.shot)d.sh=1; // a ranged shot (a bare Ranger's thrown rock is not a punch)
  const mm=monkMove(a,(playerImg()||{}).poses);if(mm){d.mm=mm;if(mm==='fd'&&a.standStun)d.fr=1} // the Monk's move for this ability (js/anim.js), so the others see the same one
  netSend(d)}
// A teammate's shot (MP1, owner Dec 15): an arrow with a bow, else the thrown rocks.
function peerShot(p,d,A,tx,ty){const it=p.w&&ITEMS[p.w],bow=!!(it&&it.wt==='bow'),
    m=mobs.filter(m=>!m.dead&&Math.abs(m.x-tx)<14&&Math.abs(m.y-ty)<14).sort((a,b)=>Math.hypot(a.x-tx,a.y-ty)-Math.hypot(b.x-tx,b.y-ty))[0];
  if(A.kind==='ground'){if(bow){if(p8Own(p.cls,A.id))arrowVolley(tx,ty,A.radius||22,A.dur?A.dur[0]:4,null,p)}else rockVolley(tx,ty,A.radius||22,p)}
  else if(bow)arrowFly(m||{x:tx,y:ty},A.kind==='snare'?d.bm:null,p);
  else if(m){if(A.kind==='snare')ensnareToss(m,p);else rockToss(m,p)}}
// Another player's move, drawn on your phone (the same pose timings and looks as yours, js/anim.js).
function peerMove(p,d){const main=!!d.mn,phys=!!d.ph;if(phys){p.fightT=time;p.strumT=0} // a Bard's lute goes on his back while he fights (before his picture is picked)
  if(d.id&&!phys)sfxCastOther(d.id,p.x,p.y); // sound (js/audio.js): their spell's release, faint and muffled
  const im=peerImg(p),P=im&&im.poses;
  let k=null;if(P){if(phys)k=!main&&P.skill?'skill':P.main?'main':null;else if(P.cast||p8Casts(p.cls,d.id))k='cast';if(phys&&d.ds&&P.dbl)k='dbl';
    if(phys)k=punchPose(p,k,main,p.cls,p.oh,P,!!d.sh); // bare hands: the same punch cycle and uppercut as yours (js/anim.js), counted per player
    if(d.mm&&P[d.mm]){k=d.mm;if(k==='fd')p.fdRise=!!d.fr}} // a Monk's own move (js/anim.js monkMove)
  const own=!phys&&d.ins&&spellMove(p.cls,d.mv||d.id);
  if(own&&d.id==='stance')stompDust(p,p.cls);if(own&&SELF_LIFE[d.id])selfSpell(p,d.id,0,{x:p.x,y:p.y},1); // their Blink, Mana Shield, Grave Shroud, Bone Shield (js/anim.js)
  if(own&&d.id==='nova')iceRing(p.x,p.y,+d.cr||34,own[0],+d.hz||0);
  if(own)selfFx(p,d.id,p.pets&&p.pets[0]); // Burnout's embers, Elemental Link's chain (js/anim.js)
  if(own){p.pose={k:'skill',t0:time,T:own,ab:d.mv||d.id,rel:own[0]};songHold(p,p.cls,d.mv||d.id,own);spellLight(p,castHoldPose(null,true,!!d.ai,+d.gt||0,d.col||'#cfc8b2',!!d.bo,+d.su||0).cd)} // a spell with its own drawn move
  else if(k==='cast'&&dullCast(p.cls,d.id))p.pose=dullPose(p.cls,d.id); // Bandage: he stands up
  else if(k==='cast'&&(P.cx||p8Casts(p.cls,d.id)))p.pose=castHoldPose(null,!!d.ins,!!d.ai,+d.gt||0,d.col||'#cfc8b2',!!d.bo,+d.su||0),p.pose.cd.id=d.id; // their cast hold (js/anim.js)
  else if(k)p.pose={k:k,t0:time,ab:phys&&(d.mv||d.id)||''}; // ab: their skill's own 8-direction move
  const tx=+d.tx,ty=+d.ty,hasT=isFinite(tx)&&isFinite(ty)&&d.tx!=null;
  if(hasT&&(k!=='cast'||Math.abs(tx-p.x)>CAST_SLACK)){p.dir=tx<p.x?-1:1;if(p.pose)p.pose.at=[tx,ty]} // face what they hit (at: the 8-direction swing turns toward it, js/render.js p8Pose)
  if(own&&d.px!=null&&isFinite(+d.px)&&isFinite(+d.py))p.pose.at=[+d.px,+d.py]; // Detonate points at their pet
  const A=clsAb(p.cls,d.id),shot=!!(A&&(A.shot||A.bow)&&hasT);if(shot)peerShot(p,d,A,tx,ty);
  if(main&&phys){if(WEAPON_GLOW&&d.au&&p.cls!=='bard'){const cw=CLASS_WEAPON[p.cls];p.aura={t0:time,col:cw&&cw[1]||'#ffd27a'}}return} // basic attack: pose and aura only, no words
  if(d.bm&&hasT&&!shot){ // a spell flies as a bolt from their staff head to the monster nearest where it was aimed (js/anim.js spellBolt)
    const near=!phys&&!d.ml?mobs.filter(m=>!m.dead&&Math.abs(m.x-tx)<12&&Math.abs(m.y-ty)<12).sort((a,b)=>Math.hypot(a.x-tx,a.y-ty)-Math.hypot(b.x-tx,b.y-ty))[0]:null;
    if(d.id==='throw'){const m=mobs.filter(m=>!m.dead&&Math.abs(m.x-tx)<14&&Math.abs(m.y-ty)<14)[0];if(m)stoneToss(m,p)}
    else if(d.id==='knife'&&p8Own(p.cls,'knife')){const m=mobs.filter(m=>!m.dead&&Math.abs(m.x-tx)<14&&Math.abs(m.y-ty)<14)[0];if(m)knifeToss(m,p)}
    else if(!phys&&!d.ml&&(boltNew=spellBolt(p,near||{x:tx,y:ty},d.bm,d.gt!=null?+d.gt||0:1)))burst(tx,ty-6,d.bm,6);else{beams.push({x1:p.x,y1:p.y-8,x2:tx,y2:ty-6,t:0,col:d.bm});burst(tx,ty-6,d.bm,6)}boltHold()}
  if(phys&&p8Own(p.cls,d.mv||d.id)){} // a skill with its own drawing: no stock arc or thrust
  else if(d.ml&&d.cr){fxo.push({k:'parc',x:p.x,y:p.y-7,dir:p.dir,r:Math.min(13,d.cr*0.6),t:0,life:0.2})}
  else if(d.ml&&hasT&&!shot){const dx=tx-p.x,dy=ty-p.y,q=Math.hypot(dx,dy)||1;fxo.push({k:'pthrust',x:p.x+dx/q*6,y:p.y-8+dy/q*2,ux:dx/q,uy:dy/q,t:0,life:0.16})} // no hit sparks (owner, Nov 28)
  if(!phys&&k==='cast'&&d.ins&&!P.cx&&!p8Casts(p.cls,d.id))p.flash={t0:time,col:d.col||'#cfc8b2'}; // robe casters glow through their cast hold instead (render.js)
  // Sparks where you'd see them on the caster's own phone: on the monster for a root, fear, slow or sleep; on the pet for Detonate.
  if(d.px!=null&&isFinite(+d.px)&&isFinite(+d.py))burst(+d.px,+d.py-6,'#ff9a4a',22,true);
  else if(own&&(d.id==='stance'||SELF_LIFE[d.id])){} // dust, or the spell's own small effect, no sparks
  else if(own&&(d.id==='fwall'||d.id==='phantasm')){} // the flames and the sliding double come instead (js/anim.js)
  else if(!d.ml&&!d.bm&&!(own&&(d.id==='consec'||d.id==='bdraw'||p8Self(p.cls,d.id)))){if(hasT)burst(tx,ty-6,d.col||'#cfc8b2',8,true);else burst(p.x,p.y-10,d.col||'#cfc8b2',6,true)}
  if(A&&hasT&&(A.kind==='taunt'||A.kind==='mark'))floatText(tx,ty-26,A.kind==='taunt'?'TAUNT':'MARKED','#ffb37a');
  if(A&&A.kind==='song'&&(p.songs||[]).indexOf(A.id)<0)[0,1].forEach(i=>songNote(A,false,i*0.22,p)); // a new song: two notes
  if(!main)floatText(p.x,p.y-24,d.n,d.col||'#cfc8b2',false,'word')} // a caster's main attack shows no name, like a sword swing (owner, Dec 15)
// The pose frame to draw for another player right now, or null (their cast holds the cast pose, like yours).
function peerPose(p,img){const P=img&&img.poses;if(!P)return null;
  if(p.cast&&P.cx)return P.cx[castHoldFrame(time-(p.castT0==null?time:p.castT0),+p.cast.L||(+p.cast.p>0.05?(+p.cast.e||0)/p.cast.p:2),!!p.cast.ai,+p.cast.su||0)]; // their cast hold (L missing from an older version: worked out from e and p)
  if(p.cast&&P.cast)return P.cast[1];
  const q=p.pose;if(!q||!P[q.k])return null;
  if(q.fi){const f=cxFrame(p,P);if(!f)p.pose=null;return f} // the cast hold's release
  const T=atkT(p.cls,q.k)||poseT(p.cls,q.k)||PPOSE[q.k];let e=time-q.t0,i=0; // poses with more frames (the double stab) carry their own timings
  if(e<0){p.pose=null;return null}
  while(i<T.length&&e>=T[i]){e-=T[i];i++}
  if(i>=T.length||!P[q.k][i]){p.pose=null;return null}
  return P[q.k][i]}
// Your pet hit something (js/combat.js): the others see it lunge (v0.200). Looks only; the hit itself goes as a normal hit.
function netPetHit(i,t,col){if(net.state!=='on'||simState.busy||!t)return;netSend({t:'pa',i:i,x:Math.round(t.x),y:Math.round(t.y),c:col})}
function netSay(text){text=(text||'').trim().slice(0,120);if(!text||net.state!=='on')return;netSend({t:'say',text:text});
  for(let i=bubbles.length-1;i>=0;i--)if(bubbles[i].o===player)bubbles.splice(i,1);
  bubbles.push({o:player,text:text,t:0});log('You say, "'+text+'"','#d8c8ff')}

/* ---------- Every frame (js/main.js) ---------- */
let netTickT=0;
function netTick(dt){
  // Back from a frozen page (locked screen): nobody counts as silent for the time we weren't looking.
  {const t=nowS();if(t-netTickT>3){net.heardT=t;net.links.forEach(L=>{L.heardT=t});peers.forEach(p=>{p.heardT=t})}netTickT=t}
  rejoinTick();followTick(dt);jumpTick();
  if(net.role==='guest'&&net.state==='on'&&nowS()-net.heardT>NET.drop)netLost(); // the host went silent and the line never said so
  if(net.role==='host'&&net.state==='on'){const t=nowS();net.links.forEach(L=>{if(t-(L.heardT||t)>NET.drop)hostDrop(L.id,false)})} // silent too long: let them go (they can come back)
  netShareCheck();
  if(net.role==='host'&&net.shared)hostParty();
  if(net.role==='host'&&net.state==='on'&&running&&!document.hidden)pastSend(dt); // guests next door, past a joined border (js/past.js)
  if(player.allyId&&!peerHere(peers.get(player.allyId)))player.allyId=null;
  if(net.state==='on'&&net.shared&&running&&!document.hidden){if(net.role==='host'){authSendMobs(dt);authSendFloor(dt)}else{mirrorSync(dt);floorTick(dt)}}
  // Host down while others fight on: once nobody's left standing in the finale or a locked room, it resets for the next try.
  if(net.role==='host'&&net.shared&&player.dead&&!peersHere().length){if(finale.on)finaleAbort();resetLocks()}
  if(net.state==='on'){net.sendT-=dt;if(net.sendT<=0){net.sendT=NET.rate;netSendState()}
    const t=nowS();peers.forEach(p=>{const q=t-(p.heardT||t)>NET.quiet;if(q!==!!p.quiet){p.quiet=q;if(q)log('Group: '+p.name+' is not responding (screen off, or the connection dropped?).','#ffd27a');netStatus()}})}
  const k=Math.min(1,dt*12);
  peers.forEach(r=>{r.x+=(r.tx-r.x)*k;r.y+=(r.ty-r.y)*k;if(r.moving)r.walk+=dt*1.4;else r.walk=0;
    (r.pets||[]).forEach(o=>{const dx=o.tx-o.x,dy=o.ty-o.y;if(Math.abs(dx)+Math.abs(dy)>0.3)o.walk+=dt*1.4;o.x+=dx*k;o.y+=dy*k})})}

/* ---------- Menu → Group ---------- */
function renderGroup(){const box=$('groupbox');if(!box)return;
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
  const err=net.err?'<p class="neterr">'+esc(net.err)+'</p>':'';
  let h='';
  if(net.state==='off'){
    h='<p class="hint">Play with up to '+(NET.max-1)+' others on their phones. In the same area you fight the same monsters (tuned for the group) and everyone gets the XP. Tap a player, or their row under your health, and your heals go to them.</p>'+
      '<label class="netl">Your name<input id="netname" maxlength="14" value="'+esc(settings.netName||'')+'" placeholder="'+esc(C.name)+'"></label>'+
      '<button class="go" id="nethost">Host a game</button>'+
      '<label class="netl">Or join with a code<input id="netcode" maxlength="4" autocapitalize="characters" autocomplete="off" placeholder="ABCD"></label>'+
      '<button class="go" id="netjoin">Join</button>'+err+
      '<details class="netadv"><summary>Own relay (optional)</summary><p class="hint">Phones that can\'t reach each other directly (the same Wi-Fi, strict networks) go through a free public relay. To use your own relay server instead, paste "turn:address:port user password", or a link that gives relay logins.</p>'+
      '<input id="netrelay" autocomplete="off" placeholder="turn:example.com:3478 user pass" value="'+esc(settings.netRelay||'')+'"></details>';
  }else if(net.state==='rejoin'){const left=Math.max(0,Math.ceil(NET.rejoin-(nowS()-net.lostT)));
    h='<p>Lost the host. Reconnecting to <b>'+esc(net.code)+'</b>…</p><p class="hint">Trying every '+NET.retry+' seconds for '+Math.ceil(left/60)+' more min. If the host\'s phone locked, they just open the game again.</p>'+err+'<button class="go" id="netleave">Stop trying</button>';
  }else if(net.state==='opening'||net.state==='joining'){
    h='<p>'+(net.role==='host'?'Setting up your game…':'Looking for game <b>'+esc(net.code)+'</b>…')+'</p>'+(net.step?'<p class="hint">Step: '+esc(net.step)+'</p>':'')+err+'<button class="go" id="netleave">Cancel</button>';
  }else if(net.state==='waiting'){
    h='<p>Your code:</p><p class="netcode">'+esc(net.code)+'</p><p class="hint">Tell the others. They open the game, go to Menu → Group, type the code and tap Join. Keep this screen on until someone shows up.</p>'+(net.knock?'<p class="hint">Step: '+esc(net.step)+'</p>':'')+err+'<button class="go" id="netleave">Cancel</button>';
  }else{const rows=[];peers.forEach(p=>{const A=p.z?zoneName(p.z):null;
      const fl=player.follow===p.id;
      rows.push('<p><b>'+esc(p.name)+'</b> · '+esc(CLASSES[p.cls].name)+(p.lv?' · Lv '+p.lv:'')+(p.id==='h'?' · host':'')+(net.role==='host'&&p.route?' · '+(p.route==='relay'?'via relay':'direct'):'')+'<br><span class="hint">'+(p.quiet?'Not responding…':p.z===zoneId?'Here with you.':A?'In '+esc(A)+'.':'Somewhere else.')+'</span>'+
        '<button class="netfol'+(fl?' on':'')+'" data-fol="'+esc(p.id)+'">'+(fl?'Stop following':'Follow')+'</button>'+
        (jumpFor(p.id)?'<button class="netfol netjump" data-jump="'+esc(p.id)+'">Go to '+esc(p.name)+'</button>':'')+'</p>')}); // teammate jump (testing): while the offer lasts
    const n=peers.size+1;
    const rt=net.role==='guest'?net.route:null;
    h='<p>Playing together ('+n+' of '+NET.max+')</p>'+rows.join('')+(rt?'<p class="hint">Linked '+(rt==='relay'?'through the relay (works on any network; a little slower)':'directly, phone to phone')+'.</p>':'')+
      (net.role==='host'?'<p class="hint">You are hosting. Code <b>'+esc(net.code)+'</b>'+(n<NET.max?': more can join with it.':' (full).')+'</p>':'')+
      '<p class="hint">Follow walks you after them, through doorways and across areas. Moving yourself stops it.</p>'+
      '<div class="netsay"><input id="netmsg" maxlength="120" placeholder="Say something" autocomplete="off"><button id="netsend">Say</button></div>'+
      '<button class="go" id="netleave">Leave</button>';}
  box.innerHTML=h}
(function(){const box=$('groupbox');if(!box)return;
  const saveName=()=>{const i=$('netname');if(!i)return;settings.netName=i.value.trim().slice(0,14);const r=$('netrelay');if(r)settings.netRelay=r.value.trim().slice(0,300);store.set('ashfen-settings',settings)};
  box.addEventListener('click',e=>{const id=e.target.id,fol=e.target.dataset&&e.target.dataset.fol,jp=e.target.dataset&&e.target.dataset.jump;
    if(fol){netFollow(fol);return}
    if(jp){netJump(jp);return}
    if(id==='nethost'){saveName();netHost()}
    else if(id==='netjoin'){saveName();netJoin(($('netcode')||{}).value)}
    else if(id==='netleave')netClose(false);
    else if(id==='netsend'){const i=$('netmsg');netSay(i.value);i.value=''}});
  box.addEventListener('keydown',e=>{if(e.key!=='Enter')return;if(e.target.id==='netmsg'){netSay(e.target.value);e.target.value='';e.target.blur()}else if(e.target.id==='netcode'){saveName();netJoin(e.target.value)}});
  // The page going away (tab closed, or the phone putting it to sleep): tell everyone, but as "away", so they wait for you
  // to come back instead of ending the game. Leave (the button) is the only real goodbye.
  window.addEventListener('pagehide',()=>{if(net.state==='on')netSend({t:'bye',away:1})});
  // Back from a locked screen: a host reopens its code if the matchmaker line died; a guest that hasn't heard from the
  // host in a while starts knocking again straight away instead of waiting for the old line to time out.
  document.addEventListener('visibilitychange',()=>{if(document.hidden)return;
    if(net.role==='host'&&(net.state==='on'||net.state==='waiting')&&!netLocal&&net.peer&&(net.peer.destroyed||net.peer.disconnected)){try{net.peer.reconnect()}catch(e){hostPeer()}}
    // A short lock often leaves the line alive: give it 3 seconds to speak before calling it lost.
    if(net.role==='guest'&&net.state==='on')setTimeout(()=>{if(net.role==='guest'&&net.state==='on'&&nowS()-net.heardT>NET.quiet)netLost()},3000);
    if(net.state==='rejoin')net.retryT=0})

})();

/* ---------- Follow (v0.165) ----------
   EverQuest's /follow: you walk after another player. In the same area you trail them (close out of a fight, a loose leash
   inside one so a healer stays in reach without chasing every step). When they're in another area, you walk to the doorway
   that leads toward them (area by area, using the maps' exits) and through it. Your own joystick, a tap, or a key stops it.
   Works on any player by id, host or guest. */
const FOLLOW={near:22,go:34,fightNear:60,fightGo:100,repath:0.4};
const F={goal:null,t:0,z:'',seen:null,told:''};
// Which areas link to which, read once from the map files (also areas you haven't been to and aren't built yet).
let exitLinks=null;
function exitGraph(){if(exitLinks)return exitLinks;exitLinks={};
  Object.keys(MAPS).forEach(k=>{const l=exitLinks[k]=[];String(MAPS[k].things||'').split('\n').forEach(line=>{const p=line.split('#')[0].trim().split(/\s+/);if(p[0]!=='exit')return;
    const to=(p.find(s=>s.indexOf('to=')===0)||'').slice(3);if(MAPS[to]&&ZONE_OF[to]&&l.indexOf(to)<0)l.push(to)})});return exitLinks}
// The next area on the shortest walk from one area to another (breadth-first over the exits), or null if there's no way.
function nextArea(from,to){if(from===to)return null;const g=exitGraph(),prev={[from]:null},q=[from];
  while(q.length){const k=q.shift();if(k===to)break;(g[k]||[]).forEach(n=>{if(!(n in prev)){prev[n]=k;q.push(n)}})}
  if(!(to in prev))return null;let k=to;while(prev[k]!==from)k=prev[k];return k}
function netFollow(id){if(player.follow===id){netUnfollow('');return}const p=peers.get(id);if(!p)return;
  player.follow=id;F.goal=null;F.t=0;F.z=zoneId;F.seen=p.z===zoneId?{x:p.x,y:p.y}:null;F.told='';
  log('You follow '+p.name+'. Move yourself to stop.','#9fd8ff');floatText(player.x,player.y-28,'Following '+p.name,'#9fd8ff');netStatus()}
function netUnfollow(why){if(!player.follow)return;const p=peers.get(player.follow);player.follow=null;
  if(F.goal&&player.tapGoal===F.goal){player.tx=null;player.tapGoal=null}F.goal=null;
  log('You stop following'+(p?' '+p.name:'')+(why?' ('+why+')':'')+'.','#9fd8ff');netStatus()}
function followWalk(x,y){const g=walkGoal(player,x,y);player.tx=g.x;player.ty=g.y;player.tapGoal=g;player.stuckT=0;player.sit=false;F.goal=g;F.t=FOLLOW.repath}
function followTick(dt){if(!player.follow)return;
  if(net.state==='rejoin')return; // wait: the line to the host is coming back
  const p=peers.get(player.follow);if(net.state!=='on'||!p){netUnfollow('they left');return}
  // You took the wheel: the joystick, a key, or a tap of your own (a walk goal that isn't ours).
  if(joy.active||(settings.move==='hold'&&joy.id!==null)||keyMove()||(player.tapGoal&&player.tapGoal!==F.goal)){netUnfollow('');return}
  if(F.z!==zoneId){F.z=zoneId;if(F.goal&&player.tapGoal===F.goal)player.tapGoal=null;F.goal=null;F.t=0} // just came through a doorway
  if(player.dead||player.cast||player.stunT>0||player.held>0||simState.busy)return;
  F.t-=dt;const walking=F.goal&&player.tapGoal===F.goal&&player.tx!==null;
  if(p.z===zoneId){F.seen={x:p.x,y:p.y};F.told='';if(p.dead)return;
    const d=dist(player,p),fight=inCombat(),near=fight?FOLLOW.fightNear:FOLLOW.near,go=fight?FOLLOW.fightGo:FOLLOW.go;
    if(walking){if(d<near){player.tx=null;player.tapGoal=null;F.goal=null}else if(F.t<=0)followWalk(p.x,p.y);return}
    if(d>=go)followWalk(p.x,p.y);return}
  // They're in another area: head for the doorway toward them.
  const A=curArea(),toK=p.z&&AREA_OF[p.z];if(!A||!toK)return;
  const hop=nextArea(A.id,toK),exs=hop?A.exits.filter(e=>e.to===hop):[];
  if(!exs.length){if(F.told!==p.z){F.told=p.z;log('Group: no way to '+p.name+' from here'+(zoneName(p.z)?' ('+zoneName(p.z)+')':'')+'.','#ffd27a')}return}
  if(walking&&F.t>0)return;
  const from=F.seen||player;let ex=exs[0],bd=Infinity;exs.forEach(e=>{const q=Math.hypot(e.tx*T+8-from.x,e.ty*T+8-from.y);if(q<bd){bd=q;ex=e}});
  const gx=ex.tx*T+8,gy=ex.ty*T+8;
  // Close to the doorway: step straight onto it. The path map keeps all but one doorway tile shut (so taps don't walk you
  // out by accident), so a wide doorway's other tile is only reachable this last step (v0.181: Town 1's two-tile gate).
  if(Math.hypot(player.x-gx,player.y-gy)<T*1.6){const g={x:gx,y:gy,W:null};player.tx=gx;player.ty=gy;player.tapGoal=g;player.stuckT=0;player.sit=false;F.goal=g;F.t=FOLLOW.repath;return}
  followWalk(gx,gy)}

/* ==========================================================================================================
   AUTHORITY: the host's phone runs its area's monsters for everyone. This is the part a real server replaces.
   Monsters are shared in any area the host is in, dungeon floors included (v0.163: an instance belongs to the host's group,
   and its doors, floods and finale follow the host's floor). Guests in another area each fight their own copies until a
   server runs every area.
   ========================================================================================================== */
const SHARE={knock:0.6,near:350,fast:0.1,slow:1,roster:1,threat:0.2,healRange:110,keep:0.8,
  fx:['root','snare','stun','mez','fear','aslow','lost','discord','chill','crack','mark']}; // effects a guest can put on a monster
const mirrors=new Map(); // guest: the host's monsters by id
let authMobT=0,authRosterT=0,mirrorThreatT=0;
const shareArea=()=>!(simState.busy||zoneId==='arena'||zoneId==='dun'); // everywhere but the testing grounds and the frozen Old Zone
// Host: shared while any guest stands in your area. Guest: shared while the host stands in yours.
function netShared(){if(net.state!=='on'||!shareArea())return false;
  if(net.role==='host'){for(const p of peers.values())if(p.z===zoneId)return true;return false}
  const h=peers.get('h');return !!(h&&h.z===zoneId)}
const netGuestMirror=()=>net.role==='guest'&&net.shared;
// Threat per player: m.threat.p (you, the host), m.threat.pet, and m.threat.a[id] for each other player (plus m.ab[id], taunt bonus).
function topAlly(m){const a=m.threat.a;if(!a)return null;let best=null;for(const id in a){const v=a[id];if(!(v>0))continue;const p=peers.get(id);if(!p||p.dead||p.z!==zoneId)continue;if(!best||v>best.v)best={id:id,v:v}}return best}
function allyOn(m){return net.role==='host'&&net.shared&&!!topAlly(m)} // someone else is in this monster's fight
function mobOnAlly(m){if(m.mirror)return m.tg!==net.myId;const t=net.role==='host'&&net.shared&&topAlly(m);return !!t&&t.v>m.threat.p&&t.v>m.threat.pet}
// Who a monster goes for (combat.js victim calls this once anyone else is involved).
function netVictim(m){
  if(m.mirror){if(m.tg===net.myId)return pet&&m.threat.pet>m.threat.p?pet:player;const p=peers.get(m.tg);return peerHere(p)?p:player}
  if(decoy&&dist(m,decoy)<110)return victimSolo(m);
  const t=topAlly(m);if(!(t&&t.v>m.threat.p&&t.v>m.threat.pet))return victimSolo(m);
  // PT1.3 (owner, Dec 11): a guest's pet holding the monster: chase and swing at the pet, not its owner (the guest's phone
  // applies the hit to its pet as before).
  const p=peers.get(t.id),pp=p&&m.apet&&m.apet[t.id]&&p.pets&&p.pets.find(o=>o&&o.hp>0);return pp||p}
// MP1.1 (owner's friend, Dec 10): another player's Phantasm copy draws nearby monsters on the host too (it already showed).
function peerDecoyNear(m){if(net.role!=='host'||!net.shared||m.mirror)return null;
  for(const p of peers.values())if(p.dec&&p.z===zoneId&&!p.dead&&dist(m,p.dec)<XR.decoy)return p.dec;return null}
function allyEngage(m,id){m.threat.a=m.threat.a||{};m.threat.a[id]=Math.max(1,m.threat.a[id]||0);m.allyHad=1}
// A boss's adds in a group (owner playtest, Dec 6: Gnawbone's rats all ran to the dead host while his wife fought him). A fresh
// add has no threat, and no threat means "go for the host" (victimSolo). So it takes over the boss's threat (whoever he's
// fighting), or else goes for the nearest living player; dead players are never picked. Host only; solo it does nothing.
function addAggro(a,boss){if(!(net.role==='host'&&net.shared)||a.dead)return;
  const b=boss&&!boss.dead&&boss.threat,me=player.dead?0:1;a.threat={p:0,pet:0};a.allyHad=0;
  if(b&&((me&&(b.p>0||b.pet>0))||topAlly(boss))){if(me){a.threat.p=b.p;a.threat.pet=b.pet}
    if(b.a){a.threat.a=Object.assign({},b.a);a.allyHad=1}if(a.threat.p>0||a.threat.pet>0||topAlly(a))return}
  let best=null,bd=1e9;[player].concat(peersHere()).forEach(p=>{if(!p||p.dead)return;const d=Math.hypot(p.x-a.x,p.y-a.y);if(d<bd){bd=d;best=p}});
  if(!best){a.state='return';return}if(best===player)a.threat.p=1;else allyEngage(a,best.id)}
function netMob(id){for(let i=0;i<mobs.length;i++)if(mobs[i].nid===id)return mobs[i];return null}
// Rescale a monster for the group size, keeping its health percentage. One already in a fight keeps its numbers until it
// walks home (update.js calls this again then).
function mobScale(m){if((m.gn||1)===partyN||m.dead)return;if(m.state==='chase')return;
  const base=m.def.base||m.def,def=groupDef(base,partyN),pct=m.maxhp>0?m.hp/m.maxhp:1;
  m.def=def;m.maxhp=Math.round((def.hp+def.hpl*m.lv)*(m.hpX||1));/* hpX: a frail boss add keeps its share */m.hp=Math.min(m.maxhp,Math.round(pct*m.maxhp));m.gn=partyN}
// Host: the group size in your area follows who's here (you plus each guest in it), up to NET.max.
function hostParty(){let n=1;peers.forEach(p=>{if(p.z===zoneId)n++});n=Math.min(NET.max,n);if(n===partyN)return;
  partyN=n;mobs.forEach(mobScale);log('Group: monsters here are tuned for '+n+' players.','#9fd8ff')}
function netShareCheck(){const sh=netShared();if(sh!==!!net.shared)netShareChange(sh)}
function netShareChange(on){net.shared=on;
  if(net.role==='host'){if(on){authMobT=0;authRosterT=0;hostParty()}
    else{charmFreeAll(null);partyN=1;mobs.forEach(mobScale);mobs.forEach(m=>{if(m.dead||!m.threat)return;m.threat.a=null;m.ab=null;if(m.state==='chase'&&m.threat.p<=0&&m.threat.pet<=0)m.state='return'});
      log('Group: monsters here are back to solo strength.','#9fd8ff')}return}
  // Guest: swap your own monsters for the host's (or back).
  const h=peers.get('h'),who=h?h.name:'the host';
  if(pet&&pet.charm&&pet.charm.mirror)releaseCharm(true);charmIds.clear(); // a charmed shared monster goes back to the host
  // ED1 (js/past.js): walked over a joined border, the monsters you saw from the other side are already here: the host's copies, or your own.
  const kept=mobs.filter(m=>!m.dead&&(on?m.mirror&&mirrors.get(m.nid)===m:!m.mirror)),own=!on&&kept.length>0&&kept.length===mobs.filter(m=>!m.dead).length;
  mobs.length=0;mirrors.clear();if(on)kept.forEach(m=>{mirrors.set(m.nid,m);mobs.push(m)});player.target=null;if(pet)pet.target=null;if(pet2)pet2.target=null;grounds.length=0;traps.length=0;
  if(on){spawns.forEach(sp=>{sp.mob=null});floorG.on=false;log('Group: you fight '+who+"'s monsters here now.",'#9fd8ff')}
  else if(curArea()&&curArea().instance){partyN=1;floorG.on=false;if(net.state==='on')log('Group: '+who+' left this floor. Follow them, or walk out.','#9fd8ff')} // a dungeon run is the host's: no fresh monsters for you
  else{partyN=1;if(own)kept.forEach(m=>{mobs.push(m);mobScale(m)});else spawns.forEach(sp=>{sp.mob=null;if(sp.gone){sp.timer=Infinity;return}sp.timer=0;spawn(sp)});const A=curArea();if(!own&&A&&A.rare){A.rare.sp.mob=null;if(A.rare.sp.up)spawn(A.rare.sp)}
    arriveSafe();if(net.state==='on')log('Group: '+who+' is not in this area. You have your own monsters again.','#9fd8ff')}}
/* Host → guests */
const ST_CODE={idle:0,chase:1,return:2,drift:3},ST_NAME=['idle','chase','return','drift'];
const nr1=v=>Math.round((v||0)*10)/10;
const targetId=v=>!v?0:v.net?v.id:(v.rpet||v.pdec)?(v.pid||(v.p&&v.p.id)||'h'):'h'; // a guest's pet or Phantasm copy counts as that guest // a monster's target as an id: a player, or 'h' for the host and the host's pets
// One monster as sent to guests (mirrorApply reads it). Last two: the Skeleton King's head-off clock (js/world.js kingHeadStart): 0 = head on; lying: face down in the cistern (js/world.js lieUp)
const authEntry=m=>[m.nid,m.type,m.lv,m.gn||1,nr1(m.x),nr1(m.y),Math.ceil(m.hp),Math.round(m.maxhp),ST_CODE[m.state]||0,m.dir<0?-1:1,m.state==='chase'?targetId(victim(m)):0,m.near>0?1:0,
        nr1(m.root),nr1(m.snare),nr1(m.stun),nr1(m.mez),nr1(m.fear),nr1(m.aslow),m.chill||0,nr1(m.mark),
        m.casting&&m.casting.dur?[String(m.casting.name||'').slice(0,20),nr1(m.casting.t),nr1(m.casting.dur)]:0,
        m.kh?Math.max(0.1,nr1(m.kh.e)):0,m.lying?1:0,nr1(m.discord),nr1(m.crack)];
// Each guest in your area gets its own snapshot: monsters near them or fighting, 10 a second; the rest once a second.
function authSendMobs(dt){authMobT-=dt;authRosterT-=dt;if(authMobT>0)return;authMobT=SHARE.fast;const roster=authRosterT<=0;if(roster)authRosterT=SHARE.roster;
  const live=mobs.filter(m=>!m.dead&&m.nid!=null);
  peers.forEach(p=>{if(p.z!==zoneId||!net.links.get(p.id))return;const l=[];
    live.forEach(m=>{const ns=m._ns||(m._ns={}),near=m.state==='chase'||dist(m,p)<SHARE.near;if(time-(ns[p.id]||-9)<(near?SHARE.fast:SHARE.slow)-0.01)return;ns[p.id]=time;
      l.push(authEntry(m))});
    if(l.length)netTo(p.id,{t:'m',l:l});if(roster)netTo(p.id,{t:'mr',l:live.map(m=>m.nid)})})}
// Called from killMob (combat.js): everyone in the area gets the kill (their own XP and loot).
function netKill(m,how){if(m.vanSent)return; // a vanish was sent the moment it started (world.js vanishMob)
  if(net.role==='host'&&net.shared&&m.nid!=null)netZone({t:'k',i:m.nid,v:how==='vanish'?1:0})}
// A monster swings: the player it hit takes it on their phone ('mh'); the rest just see the swing ('sw').
function netSwing(m,v){if(net.role!=='host'||!net.shared||m.nid==null)return;const g=targetId(v);
  const to=v&&(v.net?v.id:v.rpet?v.pid:null); // a guest's pet: its owner's phone takes the hit (on the pet)
  if(to)netTo(to,{t:'mh',i:m.nid});netZone({t:'sw',i:m.nid,g:g},to)}
// A monster starts its wind-up (v0.262 enemy attack timing): guests near it get the countdown so their copy shows the
// wind-up frame before the strike ('sw'/'mh'). Sent once per swing, the tick the countdown drops into the wind-up.
function windLead(m){const P=typeof MOB_POSES!=='undefined'&&MOB_POSES[m.def.img];return P?mobT(m.def.img)[0]:0.3} // drawn frames: their wind-up; others lean back for 0.3 s (anim.js mobAnim)
function netWindup(m,a0,v){if(net.role!=='host'||!net.shared||m.nid==null||!(m.atk>0))return;const W=windLead(m);if(!(a0>=W&&m.atk<W))return;
  const d={t:'wu',i:m.nid,a:Math.round(m.atk*100)/100,x:Math.round(v.x),y:Math.round(v.y),f:'h'};
  peers.forEach(p=>{if(p.z!==zoneId||dist(m,p)>=SHARE.near)return;const L=net.links.get(p.id);if(L)try{L.send(d)}catch(e){}})}
// A monster's special tell (v0.270): moves on their own timers that the normal wind-up ('wu') misses: the boar lowering
// its head before its charge, Greyfang's howl, and every drawn move (castPlay: Gnawbone's squeal, chants, spell releases,
// Ember Brand, flares, the Toll...). Guests near it play the same pose on their copy; the rush itself follows from the moves.
function netTell(m,k){if(net.role!=='host'||!net.shared||m.mirror||m.nid==null)return;const d={t:'cp',i:m.nid,k:k,f:'h'};
  peers.forEach(p=>{if(p.z!==zoneId||dist(m,p)>=SHARE.near)return;const L=net.links.get(p.id);if(L)try{L.send(d)}catch(e){}})}
const TELL_SAY={squeal:['SQUEAL!','#ffb37a'],chant:['chants','#e0c3ff'],birth:['a wisp is born','#ffd27a']}; // the words that float over it with the move
// Who a caster aims at: whoever it's fighting (a player object), or you.
function castFoe(m){if(net.state==='on'){const v=victim(m);if(v&&v.net&&allyOn(m))return v}return player}
// The spell landed on another player: their phone takes the hit with their own dodges and shields.
function netSpellAlly(m,foe,base,label,col,king){if(!net.shared||m.nid==null||!foe||!foe.net)return;
  netTo(foe.id,{t:'sp',i:m.nid,b:Math.round(base*100)/100,n:String(label).slice(0,24),c:col,k:king?1:0})}
// A ground ring was laid (under anyone): every phone in the area draws it and checks its own player's feet.
function netHazard(h){if(net.role!=='host'||!net.shared||!h.m||h.m.nid==null)return;
  netZone({t:'hz',i:h.m.nid,x:Math.round(h.x),y:Math.round(h.y),r:h.r,d:h.dur,mu:h.mult||0,n:h.label||''})}
// A player went down or left the area: monsters forget them, and go home unless someone else is fighting them.
function netAllyDown(id){mobs.forEach(m=>{if(m.dead||!m.threat||!m.threat.a)return;delete m.threat.a[id];if(m.ab)delete m.ab[id];
  if(m.state==='chase'&&m.threat.p<=0&&m.threat.pet<=0&&!topAlly(m))m.state='return'})}
// Host: how far the nearest player is from a monster (you, unless you're down and someone else is here).
function foeDist(m){let d=player.dead&&peersHere().length?Infinity:dist(m,player);if(net.state==='on')peersHere().forEach(p=>{const q=dist(m,p);if(q<d)d=q});return d}
/* The floor's state (v0.163): a dungeon floor's seals, doors, flood and finale, sent to guests when it changes (and every
   few seconds for anyone just arriving). Small: on/off per seal and door, and the flooded tiles as runs. */
let floorSent='',floorT=0;
const floorG={on:false,pr:0}; // guest: the host's finale (on, and the Prior's id so his water drags you to him)
function floorState(A){const runs=[];let st=-1;for(let i=0;i<=A.slow.length;i++){const v=i<A.slow.length&&A.slow[i];if(v&&st<0)st=i;else if(!v&&st>=0){runs.push(st,i-st);st=-1}}
  const pr=finale.on?finale.mobs.find(o=>o.def.grasp&&!o.dead):null;
  return {s:A.seals.map(sl=>sl.open?1:0),l:(A.locks||[]).map(L=>L.shut?1:0),w:runs,dr:A.drained?1:0,f:finale.on&&finale.A===A?1:0,pr:pr&&pr.nid||0}}
function authSendFloor(dt){const A=curArea();if(!A||!A.instance)return;floorT-=dt;const st=floorState(A),j=JSON.stringify(st);
  if(j===floorSent&&floorT>0)return;floorSent=j;floorT=3;st.t='fs';st.z=zoneId;netZone(st)}
// Guest: lay the host's floor over yours (doors, gates, water), repainting only when the water changed.
function floorApply(d){const A=curArea();if(!netGuestMirror()||!A||d.z!==zoneId)return;let path=false;
  (d.s||[]).forEach((o,i)=>{const sl=A.seals[i];if(!sl||!!sl.open===!!o)return;sl.open=!!o;for(let y=sl.y0;y<=sl.y1;y++)for(let x=sl.x0;x<=sl.x1;x++)A.map[y][x]=o?0:5;path=true;
    if(o){const cx=(sl.x0+sl.x1+1)*T/2,cy=sl.y0*T+12;burst(cx,cy,'#8a8690',16,true);floatText(cx,cy-16,'The way on','#f0c890',true)}});
  (d.l||[]).forEach((o,i)=>{const L=A.locks&&A.locks[i];if(!L||!!L.shut===!!o)return;L.shut=!!o;setDoor(A,L,o?5:0);
    if(o){const dx=(L.x0+L.x1+1)*T/2,dy=L.y0*T+8;burst(dx,dy,'#8a8690',14,true);floatText(dx,dy-14,'SLAM','#f0c890',true);log('A portcullis slams down! Water wells up through the floor.','#9fd8c0')}});
  const want=new Uint8Array(A.slow.length),w=d.w||[];for(let i=0;i+1<w.length;i+=2)for(let k=w[i];k<w[i]+w[i+1]&&k<want.length;k++)want[k]=1;
  let wet=false;for(let i=0;i<want.length;i++)if(!!A.slow[i]!==!!want[i]){wet=true;break}
  if(wet||!!A.drained!==!!d.dr){A.drained=!!d.dr;const R0=A.rows0||A.rows;
    A.rows=R0.map((r,y)=>{let o='';for(let x=0;x<A.w;x++){const c=r[x];o+=want[y*A.w+x]?'z':(A.drained&&c==='z'?'Z':c)}return o});
    for(let i=0;i<want.length;i++)A.slow[i]=want[i];repaintArea(A);if(!A.slow.some(v=>v))slowArea=null}
  if(path)pathReset();if(!!d.f!==floorG.on)finGuest(!!d.f,A);floorG.on=!!d.f;floorG.pr=d.pr||0} // finGuest: the watching eye over the host's finale (js/malrec_finale.js)
// Guest, every frame: in the host's finale, the black water drags you toward the Prior too.
function floorTick(dt){if(!floorG.on||!netGuestMirror()||player.dead||player.stunT>0)return;const pr=mirrors.get(floorG.pr);
  if(pr&&!pr.dead&&inWater(player)&&dist(pr,player)>20)moveToward(player,pr.x,pr.y,FINALE.drag,dt)}
/* Guests → host: what their players did to the monsters */
function authIn(d){if(net.role!=='host'||!net.shared)return false;const id=d.f,p=peers.get(id);
  if(d.t==='h'){const m=netMob(d.i);if(m&&!m.dead&&p&&p.z===zoneId&&typeof d.d==='number'){m._af=id;const k0=floats.length;hitMob(m,Math.max(1,Math.min(99999,Math.round(d.d))),d.k||'direct',d.n||'',d.s?'allypet':'ally');if(!d.s&&d.k!=='dot')boltCatchAlly(p,m,k0)}return true} // their spell's number waits for its bolt (js/anim.js)
  if(d.t==='fx'){(d.l||[]).forEach(f=>{const m=netMob(f[0]);if(!m||m.dead)return;const k=f[1],v=+f[2]||0;
    if(k==='aslowX'){m.aslowX=v;return}if(k==='brk'){interruptCast(m);if(v>1)m.bolt=Math.max(m.bolt||0,v);return} // their Freeze (interrupt:1) or Garrote (v: its next spell waits this long) broke its cast
    if(SHARE.fx.indexOf(k)<0)return;
    if(v>(m[k]||0))(m._oth=m._oth||{})[k]=time+v; /* theirs: dimmed on your target frame (js/frames.js) */m[k]=Math.max(m[k]||0,v);if(k==='mez'){m.stun=0;m.mezDeep=0}if(k==='chill')m.chillT=8;if(k==='crack'||k==='lost')return;
    if(m.state!=='chase'&&k!=='mez')engage(m,false,id)});return true}
  if(d.t==='th'){(d.l||[]).forEach(f=>{const m=netMob(f[0]);if(!m||m.dead)return;const v=Math.max(0,+f[1]||0);
    if(v===0){if(m.threat.a)delete m.threat.a[id];if(m.ab)delete m.ab[id];if(m.state==='chase'&&m.threat.p<=0&&m.threat.pet<=0&&!topAlly(m)&&!(m.lost>0))m.state='return';return}
    m.threat.a=m.threat.a||{};m.threat.a[id]=v+((m.ab&&m.ab[id])||0);m.apet=m.apet||{};m.apet[id]=f[2]?1:0;m.allyHad=1;if(m.state!=='chase')engage(m,false,id)});return true}
  if(d.t==='kb'){const m=netMob(d.i),x=+d.x,y=+d.y;if(!m||m.dead||m.def.boss||!p||p.z!==zoneId||!isFinite(x)||!isFinite(y))return true;
    if(Math.hypot(m.x-x,m.y-y)<=80&&!blocked(x,y)){m.x=x;m.y=y;m._ns={};burst(x,y-6,'#ffd27a',6)}return true} // a guest's knockback lands here too
  if(d.t==='sm'){const A=curArea(),n=A&&p&&p.z===zoneId&&A.named.find(o=>o.key&&o.sp.type===d.k); // a guest laid a paw or a crown shard (js/world.js doSummon)
    if(n&&!summonUp(n))summonNamed(n,id);else netTo(id,{t:'sx',k:d.k});return true} // already up (or they've left): they get the key back
  if(d.t==='cm'){charmTaken(d.i,id);return true}
  if(d.t==='cx'){charmBack(d,id);return true}
  if(d.t==='cd'){const c=hostCharmed.get(d.i);if(c&&c.by===id){hostCharmed.delete(d.i);const m=c.m;m.dead=true;if(m.sp){m.sp.mob=null;m.sp.timer=m.sp.noRespawn?Infinity:respawnTime(m)}}return true} // their charmed pet was slain: it respawns as usual
  if(d.t==='tn'){const m=netMob(d.i);if(!m||m.dead)return true;m.threat.a=m.threat.a||{};m.ab=m.ab||{};
    let top=Math.max(m.threat.p,m.threat.pet);for(const k in m.threat.a)if(k!==id)top=Math.max(top,m.threat.a[k]);top+=40;
    const cur=m.threat.a[id]||0;if(cur<top){m.ab[id]=(m.ab[id]||0)+top-cur;m.threat.a[id]=top}engage(m,false,id);return true}
  return false}

/* ==========================================================================================================
   MIRROR: a guest shows the host's monsters and sends what its player did to them.
   ========================================================================================================== */
function mirrorObj(e){const T0=TYPES[e[1]];if(!T0)return null;const def=groupDef(T0,e[3]);
  const m={nid:e[0],mirror:1,sp:{},type:e[1],def:def,gn:e[3],lv:e[2],maxhp:e[7],hp:e[6],x:e[4],y:e[5],hx:e[4],hy:e[5],tx:e[4],ty:e[5],wx:e[4],wy:e[5],
    state:'idle',dots:[],atk:1,dir:e[9],dead:false,walk:0,pdmg:0,odmg:0,threat:{p:0,pet:0},root:0,snare:0,_h:{},_last:{},_mine:{},_ts:0,_hitT:-9};return m}
function mirrorMake(e){const m=mirrorObj(e);if(m){mirrors.set(m.nid,m);mobs.push(m)}return m}
function mirrorApply(e){if(!netGuestMirror()||charmIds.has(e[0]))return;let m=mirrors.get(e[0]);if(m&&m.dead)return;
  if(!m){m=mirrorMake(e);if(!m)return}
  if(m.gn!==e[3]){m.gn=e[3];m.def=groupDef(TYPES[m.type],e[3])}
  m.lv=e[2];m.maxhp=e[7];m.hp=time-m._hitT<0.4?Math.min(m.hp,e[6]):e[6];
  if(!(time-(m._kbT||-9)<SHARE.knock)){m.tx=e[4];m.ty=e[5];m.wx=e[4];m.wy=e[5];if(Math.hypot(m.x-e[4],m.y-e[5])>48){m.x=e[4];m.y=e[5]}} // just knocked back: hold where you pushed it until the host has heard
  const st=ST_NAME[e[8]]||'idle';if(m.state==='chase'&&st!=='chase'){m.threat.p=0;m.threat.pet=0}m.state=st;
  m.dir=e[9];m.tg=e[10]||0;m.near=e[11]?0.3:0;
  // Effects: the host's word, except one you just put on (it may not have reached the host yet).
  const H={root:e[12],snare:e[13],stun:e[14],mez:e[15],fear:e[16],aslow:e[17],chill:e[18],mark:e[19]}; // lost, discord, crack: only ever set by you here
  for(const k in H){m._h[k]=H[k];if((m[k]||0)>(m._last[k]||0)+0.3)continue; /* put on since the last frame: mirrorSync hasn't sent it yet, so don't wipe it (Dec 15: a guest's stuns, roots and sleeps were lost when an update landed right after the tap) */
    if(!(time-(m._mine[k]||-9)<SHARE.keep)){m[k]=H[k];if(!(H[k]>0))delete m._mine[k]}m._last[k]=m[k]||0}
  m._o={discord:+e[23]||0,crack:+e[24]||0}; // someone's Discord and Sunder, for the target frame only (what they do stays on the phone that put them on)
  const cs=e[20];m.casting=Array.isArray(cs)?{name:String(cs[0]),t:+cs[1]||0,dur:+cs[2]||1,shown:1}:null; // the host's cast bar (display only here)
  if(m.casting&&m._gspots&&m.casting.name==='Grasp of the Deep'){m.casting.spots=m._gspots;m.casting.grasp=1}
  const kh=+e[21]||0;if(kh>0){if(!m.kh)m.kh={e:kh,bats:[]};else if(Math.abs(m.kh.e-kh)>0.5)m.kh.e=kh}else if(m.kh)m.kh=null;
  if(e[22]===1){if(!m.lying&&(!m._lyS||m.def.flit))m.lying=1}else if(m.lying){m.lying=0;lieRiseFx(m)} // face down until the host says it got up: your copy rises the same way
  m._lyS=1} // the Skeleton King's head: the host's clock (your copy runs it between updates) // the ripples on the ground
// Every guest frame (update.js): the mirror slides to where the host says, your own DoTs on it tick, timers run down.
function mirrorTick(m,dt){
  if(tickDots(m,dt))return;
  ['root','snare','aslow','discord','stun','mez','fear','lost','crack','near','getUp'].forEach(k=>{if(m[k]>0)m[k]=Math.max(0,m[k]-dt)});
  if(m.casting&&m.casting.shown){m.casting.t+=dt;if(m.casting.t>m.casting.dur+0.3)m.casting=null}
  if(m.wind>0){m.wind=m.stun>0||m.mez>0||m.fear>0||m.root>0?0:m.wind-dt} // the host's charge wind-up ('cp' charge): a stun or root wastes it there too
  if(m.wuEnd){if(time>m.wuEnd||m.stun>0||m.mez>0||m.fear>0){m.wuEnd=0;m.atk=1}else m.atk=Math.max(0.01,m.atk-dt)} // the host's wind-up ('wu'): held until the strike arrives, or dropped if it never does
  if(m.chill>0){m.chillT=(m.chillT||8)-dt;if(m.chillT<=0)m.chill=0}if(m.weak&&m.weak.t>0)m.weak.t-=dt;
  const dx=m.tx-m.x,dy=m.ty-m.y,d=Math.hypot(dx,dy);if(d>0.05){const k=Math.min(1,dt*10);m.x+=dx*k;m.y+=dy*k;m.walk+=dt*1.4}}
// Your hit on a mirror (combat.js hitMob): shows here at once, the host applies it for real.
function mirrorHit(m,dmg,kind,label,src){m.hp=Math.max(1,m.hp-dmg);m._hitT=time;
  if(src==='pet'){m.petT=pet;m.threat.pet+=dmg*((pet&&pet.threat)||3)+(m.petHit?0:20);m.petHit=1;floatText(m.x,m.y-18,String(dmg),'#d8d2c0',0,'small');log('Your '+petName()+' hits '+m.def.name+' for '+dmg+'.','#bdb6a0','fight')}
  else{m.threat.p+=dmg;floatText(m.x,m.y-18,String(dmg),kind==='dot'?'#9be37a':kind==='song'?'#ffd27a':kind==='shield'?'#ff9a4a':'#ffffff',0,(kind==='dot'||kind==='song'||kind==='shield')?'small':'hit');log('Your '+label+' hits '+m.def.name+' for '+dmg+'.','#e8e2cf','fight')}
  if(!player.target&&src!=='pet')player.target=m;
  if(m.mez>0&&m.mezDeep)m.mezDeep=0;else if(m.mez>0)m.mez=0;
  if(kind==='direct')m.lost=0;
  netSend({t:'h',i:m.nid,d:dmg,k:kind,n:String(label||'').slice(0,24),s:src==='pet'?1:0})}
// Send what changed on the mirrors since last frame: effects you put on, your threat.
function mirrorSync(dt){const fx=[];
  mirrors.forEach(m=>{if(m.dead)return;SHARE.fx.forEach(k=>{const v=m[k]||0;if(v>(m._last[k]||0)+0.3){fx.push([m.nid,k,nr1(v)]);if(k==='aslow')fx.push([m.nid,'aslowX',m.aslowX||1.6]);m._mine[k]=time}m._last[k]=v})});
  if(fx.length)netSend({t:'fx',l:fx});
  mirrorThreatT-=dt;if(mirrorThreatT>0)return;mirrorThreatT=SHARE.threat;const th=[];
  mirrors.forEach(m=>{if(m.dead)return;const v=Math.round(m.threat.p+m.threat.pet),pt=(pet||pet2)&&m.threat.pet>m.threat.p?1:0;if(v!==m._ts||pt!==(m._tp|0)){if(v===m._ts||v===0||Math.abs(v-m._ts)>=1||pt!==(m._tp|0)){m._ts=v;m._tp=pt;th.push([m.nid,v,pt])}}}); // pt: your pet holds it (PT1.3)
  if(th.length)netSend({t:'th',l:th})}
// Knockbacks (combat.js knockBack, v0.200): you pushed a host monster. Hold your copy where it landed for a moment and
// tell the host, so the next update doesn't drag it back to where it stood before.
function netKnock(m){m._kbT=time;m.tx=m.x;m.ty=m.y;m.wx=m.x;m.wy=m.y;netSend({t:'kb',i:m.nid,x:Math.round(m.x*10)/10,y:Math.round(m.y*10)/10})}
// Taunts (combat.js): on a mirror, ask the host to put you on top of its list.
function netTaunt(m){if(m&&m.mirror)netSend({t:'tn',i:m.nid})}
/* Host → this guest: what its monsters did */
function mirrorIn(d){if(net.role!=='guest'||d.f!=='h')return false;
  if(d.t==='m'){(d.l||[]).forEach(mirrorApply);return true}
  if(d.t==='mp'){pastIn(d);return true}
  if(d.t==='mr'){if(!netGuestMirror())return true;const keep=new Set(d.l||[]);
    mirrors.forEach((m,id)=>{if(!keep.has(id)&&!m.dead){mirrors.delete(id);const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1);if(player.target===m)player.target=null}});return true}
  if(d.t==='k'){const m=mirrors.get(d.i);if(!m||m.dead||!netGuestMirror())return true;m.hp=0;if(d.v)vanishMob(m);else killMob(m);mirrors.delete(d.i);return true} // v: wails and vanishes (the Prior, the Bellringer)
  if(d.t==='mh'){const m=mirrors.get(d.i);if(!m||m.dead||player.dead||!netGuestMirror())return true;
    const toPet=pet&&m.threat.pet>m.threat.p&&dist(m,pet)<30;m.wuEnd=0;m.atk=1;animSwing(m,toPet?pet:player);m.near=0.3;if(toPet)hurtPet(m,pet);else hurtPlayer(m);return true}
  if(d.t==='sw'){const m=mirrors.get(d.i);if(!m||m.dead)return true;const v=d.g===net.myId?player:peers.get(d.g);m.wuEnd=0;m.atk=1;if(v&&(v===player||peerHere(v)))animSwing(m,v);m.near=0.3;return true}
  if(d.t==='wu'){const m=mirrors.get(d.i);if(!m||m.dead||!netGuestMirror())return true;m.atk=Math.max(0.01,Math.min(2,+d.a||0));m.aimX=+d.x||m.x;m.aimY=+d.y||m.y;m.wuEnd=time+m.atk+0.4;m.near=0.3;return true} // the wind-up starts: same countdown the host runs
  if(d.t==='cp'){const m=mirrors.get(d.i);if(!m||m.dead||!netGuestMirror())return true;const k=String(d.k||'');
    if(k==='charge'){m.wind=CHARGE.wind;m.dir=player.x>m.x?1:-1} // its head-down frame (anim.js), then the rush arrives as moves
    else if(k==='malent')malrecEntGuest(m); // Brother Malrec rises (js/malrec_entrance.js)
    else if(k==='howl'){animHowl(m);log(cap(m.def.name)+' throws back his head and howls!','#ffb37a')}
    else{castPlay(m,k);const w=TELL_SAY[k];if(w)floatText(m.x,m.y-26,w[0],w[1],k==='squeal')}return true}
  if(d.t==='bc'){const m=mirrors.get(d.i);if(m&&!m.dead&&m.def.bcharge&&netGuestMirror())bcMsg(m,d);return true} // the Boar boss's charge (js/boarboss.js)
  if(d.t==='mz'){const m=mirrors.get(d.i);if(m&&!m.dead&&m.def.end&&netGuestMirror())malStart(m,String(d.k||''),d.g==null?null:String(d.g),+d.a||0);return true} // Malrec's big moves (js/malrec_fight.js)
  if(d.t==='sp'){const m=mirrors.get(d.i);if(!m||m.dead||player.dead)return true;const col=d.c||'#c8a0ff',base=Math.max(0,Math.min(9999,+d.b||0));
    if(castOnDecoy(m,String(d.n||'spell')))return true; // your Phantasm takes it (js/world.js)
    beams.push({x1:m.x,y1:m.y-12,x2:player.x,y2:player.y-8,t:0,col:col});burst(player.x,player.y-8,col,8);
    if(player.buffs.deflect>0){floatText(player.x,player.y-20,'DODGE','#cfd6e0');log('You dodge the '+String(d.n||'spell').toLowerCase()+'.','#9fb8e0');return true}
    if(d.k){sfxMove('bone_hit',player);let dmg=Math.max(1,Math.round(tankMods(base*rr(0.85,1.15))));if(dev.god)dmg=0;dmg=Math.round(shieldDmg(dmg));player.hp-=dmg; // the Skeleton King's bone: no level gap, like solo
      if(dmg>0)floatText(player.x,player.y-20,String(dmg),col);log(cap(m.def.name)+' hurls a bone at YOU for '+dmg+'.',col);if(player.hp<=0&&!lastStand())playerDie(m);return true}
    mobSpellHit(m,base,String(d.n||'spell'),col);return true}
  if(d.t==='sa'){if(netGuestMirror())summonShow(d.k,+d.x||0,+d.y||0);return true} // someone called a named: it arrives with the next update
  if(d.t==='sx'){const A=curArea(),n=A&&A.named.find(o=>o.key&&o.sp.type===d.k);if(n){giveItem(n.key,1);saveInv();log(TYPES[d.k].name+' is already here. You keep the '+ITEMS[n.key].name.toLowerCase()+'.','#9aa')}return true}
  if(d.t==='fs'){floorApply(d);return true}
  if(d.t==='tl'){const m=mirrors.get(d.i);if(m&&!m.dead)tollRing(m);return true} // the Bellringer's toll: your phone works out how hard it hits you
  if(d.t==='gs'){const m=mirrors.get(d.i);if(m)m._gspots=(d.s||[]).map(q=>({x:+q[0]||0,y:+q[1]||0}));return true} // the Prior's ripples, so you can step off them
  if(d.t==='gl'){const m=mirrors.get(d.i);if(m&&!m.dead&&!player.dead)graspLand(m,(d.s||[]).map(q=>({x:+q[0]||0,y:+q[1]||0})));if(m)m._gspots=null;return true}
  if(d.t==='dc'){const A=curArea();if(A&&A.instance&&netGuestMirror())dungeonCleared(+d.x||0,+d.y||0);return true} // your own chest and the stairs out
  if(d.t==='hz'){const m=mirrors.get(d.i);if(!m||m.dead)return true;
    hazards.push({x:+d.x||0,y:+d.y||0,r:Math.max(4,Math.min(60,+d.r||20)),t:0,dur:Math.max(0.3,Math.min(5,+d.d||1.5)),m:m,mult:+d.mu||0,label:d.n?String(d.n).slice(0,24):undefined});
    floatText(m.x,m.y-26,(d.n||'Ember Brand')+'!','#ff8a3c');return true}
  return false}

/* ==========================================================================================================
   PARTY: things players do for each other (heals, heals over time, group buffs). Player to player, through the host.
   ========================================================================================================== */
// Tap a player (or their row under your health) to pick them: your heals and heals over time land on them. Tap again to heal yourself.
function allyPicked(){return !!(player.allyId&&peerHere(peers.get(player.allyId)))}
const allyNow=()=>peers.get(player.allyId);
function allyReach(quiet){if(!allyPicked())return false;const r=allyNow();
  if(dist(player,r)>SHARE.healRange){if(!quiet){log(r.name+' is out of range. Move closer.','#ff8a80');floatText(player.x,player.y-24,'Out of range','#ff8a80')}return false}
  if(typeof sightClear==='function'&&!sightClear(player,r)){if(!quiet)log("You can't see "+r.name+' from here.','#ff8a80');return false}return true}
function allyToggle(id){const p=peers.get(id);if(!peerHere(p)){player.allyId=null;return}player.allyId=player.allyId===id?null:id;
  log(player.allyId?'You pick '+p.name+'. Your heals'+AB.filter(a=>a.ally).map(a=>' and '+a.name).join('')+' go to them. Tap them again to heal yourself.':'Your heals go to you again.','#9fd8ff')}
// The player nearest a tap, if the tap is on one (js/input.js).
function peerAt(wx,wy,maxD){let best=null,bd=maxD;peersHere().forEach(p=>{const d=Math.hypot(wx-p.x,wy-(p.y-9));if(d<bd){bd=d;best=p}});return best?{p:best,d:bd}:null}
// Called from applyAbilityCore: true when the heal went to the picked player.
function netHealAlly(a,h){if(!allyPicked())return false;const r=allyNow();
  if(!allyReach(true)){log(r.name+' moved out of range. '+a.name+' fizzles.','#ff8a80');return true}
  netTo(r.id,{t:'hl',h:a.full?-1:h,n:a.name});burst(r.x,r.y-6,a.col,12,true);{const s=a.full?Math.ceil((r.mhp||0)-(r.hp||0)):h;if(s>0){floatText(r.x,r.y-22,'+'+s,'#7dffa6');netShowHeal(r.id,s)}}
  log(a.name+' heals '+r.name+(a.full?' fully.':' for '+h+'.'),'#7dffa6','fight');return true}
function netHotAlly(a,dur,heal){if(!allyPicked())return false;const r=allyNow();
  if(!allyReach(true)){log(r.name+' moved out of range. '+a.name+' fizzles.','#ff8a80');return true}
  netTo(r.id,{t:'ho',id:a.id,n:a.name,d:dur,h:heal});burst(r.x,r.y-6,a.col,10,true);log(a.name+' is on '+r.name+' ('+Math.round(dur)+'s).','#7dffa6');return true}
// Buffs that work as "you and everyone nearby" (EverQuest style): every player close by gets them too.
// Only buffs that are plain numbers on the player (no pets, stances or shields that need the caster's own class code).
const GROUP_BUFFS=['bark','ward'];
// Buffs you put on the one player you picked (ability field ally:1, like a heal): Druid's Thornskin. They carry their
// number (v: the thorns' damage per hit), worked out on the caster's phone.
const ALLY_BUFFS=[].concat(...Object.values(CLASSES).map(c=>c.abilities.filter(a=>a.ally&&a.buff).map(a=>a.buff)));
// Called from applyAbilityCore: true when the buff went to the picked player (or fizzled because they walked off).
function netBuffPicked(a,dur,val){if(!allyPicked())return false;const r=allyNow();
  if(!allyReach(true)){log(r.name+' moved out of range. '+a.name+' fizzles.','#ff8a80');return true}
  netTo(r.id,{t:'bf',k:a.buff,d:dur,n:a.name,v:val||0});burst(r.x,r.y-6,a.col,12,true);log(a.name+' is on '+r.name+durTxt(dur)+'.','#c8b07a');return true}
function netBuffAlly(a,dur){if(GROUP_BUFFS.indexOf(a.buff)<0)return;const got=[];
  peersHere().forEach(p=>{if(dist(player,p)>SHARE.healRange)return;netTo(p.id,{t:'bf',k:a.buff,d:dur,n:a.name});burst(p.x,p.y-6,a.col,10,true);got.push(p.name)});
  if(got.length)log(a.name+' is on '+got.join(', ')+' too.','#c8b07a')}
function partyIn(d){if(d.t!=='hl'&&d.t!=='ho'&&d.t!=='bf')return false;if(player.dead)return true;const p=peers.get(d.f),who=p?p.name:'Someone',L=player.lvl;
  if(d.t==='hl'&&d.q&&player.hp>=maxHP(L))return true; // a song or holy ground while you're at full health: nothing to show
  if(d.t==='hl'){const h=d.h<0?maxHP(L)-player.hp:Math.max(0,Math.min(99999,Math.round(+d.h||0)));player.hp=Math.min(maxHP(L),player.hp+h);
    floatText(player.x,player.y-22,'+'+Math.round(h),'#7dffa6',0,d.q?'small':undefined);burst(player.x,player.y-6,'#7dffa6',d.q?4:10,true);log(who+"'s "+(d.n||'heal')+' heals you for '+Math.round(h)+'.','#7dffa6','fight');return true}
  if(d.t==='ho'){const id='ally_'+(d.f||'')+'_'+(d.id||'hot');player.hots=(player.hots||[]).filter(o=>o.id!==id);
    player.hots.push({id:id,name:String(d.n||'Heal').slice(0,24),t:Math.min(60,+d.d||0),next:2,heal:Math.max(0,Math.min(9999,+d.h||0)),holy:0,holyAll:0});
    log(who+"'s "+(d.n||'heal')+' is on you ('+Math.round(+d.d||0)+'s).','#7dffa6');return true}
  const ally=ALLY_BUFFS.indexOf(d.k)>=0;if(GROUP_BUFFS.indexOf(d.k)<0&&!ally)return true;const dur=Math.max(0,Math.min(99999,+d.d||0));
  player.buffs[d.k]=Math.max(player.buffs[d.k]||0,dur);if(ally){player.bval=player.bval||{};player.bval[d.k]=Math.max(0,Math.min(999,+d.v||0))}burst(player.x,player.y-6,'#c8b07a',10,true);log(who+"'s "+String(d.n||'buff')+' is on you'+(dur<100?' ('+Math.round(dur)+'s)':'')+'.','#c8b07a');return true}

/* ==========================================================================================================
   CHARM ON SHARED MONSTERS (v0.200): the host hands the monster to the player who charmed it. It leaves the host's world
   (and everyone else's) and becomes that player's pet on their phone, seen by the others like any pet. When the charm breaks,
   the charmer sends it back with where it stands and its health, and the host lets it loose: it turns on the charmer (or falls
   asleep for a thrall, or just walks home if the charmer left). If the pet is slain, it respawns like any kill.
   ========================================================================================================== */
const hostCharmed=new Map(); // host: monster id -> {m, by: player id, z: area}
const charmIds=new Set();    // guest: ids of host monsters you hold as a pet (so a late update doesn't bring a copy back)
// Guest (combat.js charmMob): the copy becomes your pet; ask the host for the real one.
function netCharmTake(m){mirrors.delete(m.nid);charmIds.add(m.nid);netSend({t:'cm',i:m.nid})}
// Guest (combat.js releaseCharm): the charm broke. quiet: it just goes home (you left, or you're down).
function netCharmGive(m,quiet){const P=pet;pet=null;charmIds.delete(m.nid);
  const mode=quiet?0:m.thrallT?2:1;
  if(mode===2){floatText(P.x,P.y-26,'Zz','#e0c3ff');log(cap(m.def.name)+' slips out of your charm and falls asleep.','#e0c3ff')}
  else if(mode===1){burst(P.x,P.y-6,'#ff4d4d',12);floatText(P.x,P.y-26,'FREE!','#ff4d4d');log(cap(m.def.name)+' breaks free of your charm and turns on YOU!','#ff4d4d')}
  netSend({t:'cx',i:m.nid,x:Math.round(P.x),y:Math.round(P.y),hp:Math.max(1,Math.round(P.hp)),md:mode,mz:m.thrallT||0});m.thrallT=0}
// Guest (combat.js damagePet): your charmed pet was slain.
function netCharmSlain(m){charmIds.delete(m.nid);netSend({t:'cd',i:m.nid})}
// Host: a guest charmed one of your monsters. Take it out of the world until it comes back.
function charmTaken(nid,by){const m=netMob(nid),p=peers.get(by);if(!m||m.dead||m.def.boss||!p||p.z!==zoneId)return;
  const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1);hostCharmed.set(nid,{m:m,by:by,z:zoneId});
  if(player.target===m)player.target=null;authRosterT=0;authMobT=0; // the others drop their copy straight away
  log(p.name+' charms '+m.def.name+'.','#ff9de2')}
// Host: put a held monster back. how: 0 walks home, 1 turns on the charmer, 2 falls asleep (thrall).
function charmRestore(c,how,x,y,hp,mz){const m=c.m;
  if(isFinite(x)&&isFinite(y)&&!blocked(x,y)&&Math.hypot(m.x-x,m.y-y)<400){m.x=x;m.y=y}
  Object.assign(m,{hp:Math.max(1,Math.min(m.maxhp,isFinite(hp)?hp:m.hp)),dots:[],mez:0,stun:0,fear:0,root:0,snare:0,lost:0,aslow:0,chill:0,_ns:{}});
  mobs.push(m);
  if(how===2){m.state='idle';m.threat={p:0,pet:0};m.mez=mz;m.mezDeep=0;m.calm=mz+6;m.wx=m.x;m.wy=m.y;return}
  if(how===1&&peerHere(peers.get(c.by))){m.state='chase';m.threat={p:0,pet:0,a:{[c.by]:999}};m.allyHad=1;m.atk=1;return}
  m.state='return';m.threat={p:0,pet:0}}
function charmBack(d,by){const c=hostCharmed.get(d.i);if(!c||c.by!==by)return;hostCharmed.delete(d.i);if(c.z!==zoneId)return;
  charmRestore(c,d.md===2?2:d.md===1?1:0,+d.x,+d.y,+d.hp,Math.max(0,Math.min(30,+d.mz||0)))}
// Host: a player left (or everyone left your area): their charmed monsters come back and walk home.
function charmFreeAll(by){hostCharmed.forEach((c,nid)=>{if(by&&c.by!==by)return;hostCharmed.delete(nid);if(c.z===zoneId)charmRestore(c,0)})}

/* ---------- Death souls (owner, Nov 29; the rules are in js/combat.js) ----------
   Your souls go out to everyone whenever the list changes (a new one, one moved to a dungeon's door, one taken back) and to
   anyone who joins: {t:'soul', l:[[z,x,y],...]} is every soul you have out (empty: none). b:[z,x,y] = that one just rose
   (it rises for them too); pk:[z,x,y] = that one was just taken back (they see the pickup). Owner, Nov 29 late: every soul
   is kept, so a player can have several.
   Each player's souls are kept on their own entry by id (p.souls), never "the partner"; each shows faintly to everyone else
   for SOUL_SEEN seconds, and while any are out a small soul shows by the player's name (render.js), so others know they
   could help them back. z,x,y alone (the newest soul) is still sent for v0.262-0.267 phones, which knew one soul. */
function netSoul(to,picked,born){if(net.state!=='on'||simState.busy)return;const L=soul.list,one=q=>[q.z,q.x,q.y],last=L[L.length-1];
  const d={t:'soul',l:L.map(one),z:last?last.z:'',x:last?last.x:0,y:last?last.y:0};
  if(born)d.b=one(born);if(picked)d.pk=one(picked);if(to)netTo(to,d);else netSend(d)}
function soulIn(p,d){const old=p.souls||[],ok=a=>Array.isArray(a)&&typeof a[0]==='string'&&AREA_OF[a[0]]&&isFinite(+a[1])&&isFinite(+a[2]);
  const same=(q,a)=>q.z===a[0]&&q.x===Math.round(+a[1])&&q.y===Math.round(+a[2]);
  // An older phone sends one soul as z,x,y (z '' = none); a newer one sends the list.
  const L=Array.isArray(d.l)?d.l.filter(ok).slice(0,SOUL_MAX):typeof d.z==='string'&&d.z?[[d.z,d.x,d.y]].filter(ok):[];
  const bornHere=a=>d.b&&ok(d.b)&&same({z:a[0],x:Math.round(+a[1]),y:Math.round(+a[2])},d.b);
  // A soul already known keeps its own clock (so it still fades out after SOUL_SEEN); a new one starts now.
  p.souls=L.map(a=>{const k=old.find(q=>same(q,a));return k&&!bornHere(a)?k:{z:a[0],x:Math.round(+a[1]),y:Math.round(+a[2]),at:time,born:!!bornHere(a)}});
  // Taken back: the pickup plays, faintly, if you're there to see it. (An older phone only says pk:1 with no spot.)
  const pk=ok(d.pk)?old.find(q=>same(q,d.pk)):d.pk&&old.length&&!L.length?old[old.length-1]:null;
  if(pk&&pk.z===zoneId&&peerHere(p)&&time-pk.at<SOUL_SEEN)soulPickFx(pk.x,pk.y,p,SOUL_FX.faint)}

/* ---------- Teammate jump (owner, Nov 30, board card J1; testing only: TEST_JUMP in js/data/testing.js) ----------
   When someone in the game dies and wakes at the safe spot, they tell everyone where they woke ({t:'rs', z, x, y}). Every
   OTHER player gets a short line with a button: "<name> fell and is back at <place>. Go to <name>?". Tapping it puts you
   beside the spot they woke at (not their body, not a revive), so you can walk back to their soul together. The same
   button sits on their row under your health and in Menu → Group while the offer lasts (TEST_JUMP.window seconds, while
   they stay in that area and up). ONE WAY ONLY (owner): the one who died never gets a jump back, so a run still shows
   the honest walk back. Never pauses. Out of a fight only. Dungeons: only into your own group's run (the host's copy:
   the host stands on that floor, or you are the host and inside the same dungeon). If you die too, your offers go (and
   none come while you're down): everyone who fell walks back. Works per player id, up to NET.max.
   Solo play never touches it (nothing is sent or shown unless a game is on). */
const jumps=new Map(); // player id -> {z, x, y, at, shut: bar closed with ✕}
const jumpOn=()=>typeof TEST_JUMP!=='undefined'&&TEST_JUMP.on&&settings.teamJump!==false;
// Called from respawnPlayer (js/combat.js) once you're standing at the safe spot.
function netRespawned(){if(net.state!=='on'||simState.busy||typeof TEST_JUMP==='undefined'||!TEST_JUMP.on)return; // the others' own switch decides if they see it
  netSend({t:'rs',z:zoneId,x:Math.round(player.x),y:Math.round(player.y)})}
// "the Crossroads", "Town 1": an area's name as it reads in a sentence.
function placeName(z){const n=zoneName(z);if(!n)return 'the safe spot';return /\d$|^Wolfwood$/.test(n)?n:'the '+n}
// A teammate woke up: offer the jump (unless you're already right there).
function jumpIn(p,d){if(!jumpOn()||player.dead||typeof d.z!=='string'||!AREA_OF[d.z]||!isFinite(+d.x)||!isFinite(+d.y))return;
  const J={z:d.z,x:Math.round(+d.x),y:Math.round(+d.y),at:time,shut:false};
  if(d.z===zoneId&&!player.dead&&Math.hypot(player.x-J.x,player.y-J.y)<TEST_JUMP.near){jumps.delete(p.id);return}
  jumps.set(p.id,J);log(p.name+' fell and is back at '+placeName(J.z)+'. Go to '+p.name+'?','#9fd8ff');netStatus()}
// The offer for a player, if it still holds: within the window, they're still in that area and up.
function jumpFor(id){const J=jumps.get(id),p=peers.get(id);if(!J)return null;
  if(!jumpOn()||!p||net.state!=='on'||time-J.at>TEST_JUMP.window||p.z!==J.z||p.dead){jumps.delete(id);netStatus();return null}
  // PT3.14 (owner, Dec 13): the offer ends once you're together, wherever they've walked since (it used to check only the
  // spot they woke at, so it stayed up long after you'd regrouped).
  if(J.z===zoneId&&!player.dead&&(Math.hypot(player.x-J.x,player.y-J.y)<TEST_JUMP.near||Math.hypot(player.x-p.x,player.y-p.y)<TEST_JUMP.near)){jumps.delete(id);netStatus();return null}
  return J}
// Why you can't jump right now ('' = you can). Short: it shows on the button.
function jumpWhy(id){const J=jumpFor(id);if(!J)return 'gone';
  if(player.dead)return 'After you wake';
  if(inCombat())return 'In a fight';
  if(simState.busy||zoneId==='arena'||zoneId==='dun')return 'Not from here';
  const k=AREA_OF[J.z];if(!k||!MAPS[k])return 'Not there';
  if(MAPS[k].instance&&J.z!==zoneId){ // a dungeon: only into the group's run, which is the host's copy
    const A=curArea(),door=x=>JSON.stringify(instanceDoor(x)),h=peers.get('h');
    const ok=net.role==='host'?!!(A&&A.instance&&door(A.id)===door(k)):!!(h&&h.z===J.z&&!h.dead);
    if(!ok)return 'Not your run'}
  return ''}
// Tap Go: land beside the spot they woke at.
function netJump(id){const p=peers.get(id),why=jumpWhy(id);
  if(why==='gone'){log('That jump is over.','#9aa');return}
  if(why){const t=why==='In a fight'?"You can't jump in a fight.":why==='After you wake'?'Wake first, then jump.':why==='Not your run'?p.name+' is in a dungeon run your group isn\'t in. Walk there instead.':"You can't jump from here.";
    log(t,'#ff8a80');floatText(player.x,player.y-24,why==='In a fight'?'Not in a fight':why,'#ff8a80');return}
  const J=jumps.get(id);jumps.delete(id);
  if(player.follow)netUnfollow('');
  if(J.z!==zoneId){const A=curArea(),k=AREA_OF[J.z];enterZone(J.z,A&&A.instance&&MAPS[k].instance?A.id:undefined)} // inside the same dungeon: the same run
  // Beside them (PT3.14, owner Dec 13: it landed at the area's start, where they woke, after they'd walked on): where they
  // stand now if they're still in that area, else where they woke. First open spot left, right, below, above, else on it.
  const tx=isFinite(p.x)&&p.z===J.z?Math.round(p.x):J.x,ty=isFinite(p.y)&&p.z===J.z?Math.round(p.y):J.y;
  const L=TEST_JUMP.land,tries=[[-L,0],[L,0],[0,L],[0,-L],[-L,L],[L,L],[0,0]];let at=[tx,ty];
  for(const q of tries)if(!blocked(tx+q[0],ty+q[1])){at=[tx+q[0],ty+q[1]];break}
  player.x=at[0];player.y=at[1];player.tx=null;player.tapGoal=null;player.cast=null;player.queued=null;player.sit=false;player.target=null;
  if(pet){pet.x=player.x-10;pet.y=player.y+4;pet.target=null}if(pet2){pet2.x=player.x+10;pet2.y=player.y+4;pet2.target=null}
  player.onTile=tileAt(player.x,player.y);arriveSafe();
  burst(player.x,player.y-8,'#9fd8ff',14,true);floatText(player.x,player.y-28,'With '+p.name,'#9fd8ff',true);
  log('You go to '+p.name+' at '+placeName(J.z)+'.','#9fd8ff');netSendState();netStatus()}
// Every frame (netTick): the line at the top shows the newest offer still up, greyed with the reason when you can't go.
function jumpTick(){let el=document.getElementById('jumpbar');let best=null;
  if(player.dead&&jumps.size){jumps.clear();netStatus()} // you fell too: you walk back like they do (one way only), so your offers go
  if(net.state==='on'&&jumps.size)jumps.forEach((J,id)=>{if(jumpFor(id)&&!J.shut&&(!best||J.at>best.J.at))best={id:id,J:J}});
  if(!best){if(el&&el.style.display!=='none')el.style.display='none';return}
  if(!el){el=document.createElement('div');el.id='jumpbar';
    el.innerHTML='<span class="jtxt"></span><button class="jgo"></button><button class="jx">✕</button>';document.body.appendChild(el);
    el.addEventListener('click',e=>{e.stopPropagation();const id=el.dataset.id;if(e.target.classList.contains('jgo'))netJump(id);else if(e.target.classList.contains('jx')){const J=jumps.get(id);if(J)J.shut=true}});
    ['touchstart','pointerdown','mousedown'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation()))}
  const p=peers.get(best.id),why=jumpWhy(best.id),txt=p.name+' fell and is back at '+placeName(best.J.z)+'. Go to '+p.name+'?',go=why?why:'Go';
  el.dataset.id=best.id;const a=el.querySelector('.jtxt'),b=el.querySelector('.jgo');
  if(a.textContent!==txt)a.textContent=txt;if(b.textContent!==go)b.textContent=go;b.classList.toggle('off',!!why);
  // Just under the top-left HUD (your frame with the players' rows, a target frame), however tall it is now.
  let y=0;['pcol','tcol','talk'].forEach(k=>{const e=document.getElementById(k);if(e&&e.offsetParent!==null&&getComputedStyle(e).visibility!=='hidden'){const r=e.getBoundingClientRect();if(r.left<innerWidth/2)y=Math.max(y,r.bottom)}});
  const top=Math.round(y+6)+'px';if(y>0&&el.style.top!==top)el.style.top=top;
  if(el.style.display!=='flex')el.style.display='flex'}
// The souls of the players with you on your minimap and map (nice extra): a faint blue ghost pin per soul in that area.
function jumpSoulPins(id){if(net.state!=='on'||typeof TEST_JUMP==='undefined'||!TEST_JUMP.on)return[];const o=[];
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
  peers.forEach(p=>(p.souls||[]).forEach(q=>{if(q.z===id&&time-q.at<SOUL_SEEN)o.push({x:Math.floor(q.x/T),y:Math.floor(q.y/T),name:esc(p.name)+"'s soul",soul:true,mark:true,found:true})}));return o}
