class_name WebLink
extends NetLink
## Phone to phone in the browser, the web game's way (js/net.js): WebRTC through PeerJS, loaded only when someone hosts or joins.
## PeerJS's free public server only introduces the phones; the game's data goes straight between them, or through the free Open Relay
## when they can't reach each other (often two phones on one home Wi-Fi). window.orenNetOpts can point a test at its own server.

const JS := """(function(){if(window.orenNet){return}
var LIB='https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js',PRE='orens-eye-godot-v1-',ABC='ABCDEFGHJKMNPQRSTUVWXYZ';
var ICE=[{urls:'stun:stun.l.google.com:19302'},{urls:'stun:stun1.l.google.com:19302'},{urls:'stun:stun.cloudflare.com:3478'}];
var RELAY={host:'staticauth.openrelay.metered.ca',secret:'openrelayprojectsecret',hours:24};
var O=window.orenNetOpts||{},q=[],peer=null,links={},seq=0,on=0,timer=0,tries=0;
function say(n){q.push(n)}
function b64(u){var s='',i;for(i=0;i<u.length;i+=8192){s+=String.fromCharCode.apply(null,u.subarray(i,i+8192))}return btoa(s)}
function bytes(s){var b=atob(s),u=new Uint8Array(b.length),i;for(i=0;i<b.length;i++){u[i]=b.charCodeAt(i)}return u}
function lib(){return new Promise(function(ok,bad){if(window.Peer){return ok()}var s=document.createElement('script');s.src=O.lib||LIB;
  s.onload=function(){window.Peer?ok():bad(new Error('the connection library is missing'))};
  s.onerror=function(){bad(new Error('Could not load the connection library. Check your internet.'))};document.head.appendChild(s)})}
function ice(){var l=ICE.slice();if(O.ice){return Promise.resolve(O.ice)}if(!(window.crypto&&crypto.subtle)){return Promise.resolve(l)}
  var u=Math.floor(Date.now()/1000+RELAY.hours*3600)+':oren',e=new TextEncoder();
  return crypto.subtle.importKey('raw',e.encode(RELAY.secret),{name:'HMAC',hash:'SHA-1'},false,['sign']).then(function(k){return crypto.subtle.sign('HMAC',k,e.encode(u))}).then(function(g){
    l.push({urls:['turn:'+RELAY.host+':80','turn:'+RELAY.host+':80?transport=tcp','turn:'+RELAY.host+':443','turns:'+RELAY.host+':443?transport=tcp'],username:u,credential:b64(new Uint8Array(g))});return l}).catch(function(){return l})}
function opts(l){var o={config:{iceServers:l}};for(var k in (O.peer||{})){o[k]=O.peer[k]}return o}
function wire(c,who){links[who]=c;
  c.on('open',function(){clearTimeout(timer);say(['open',who])});
  c.on('data',function(d){var u=d instanceof ArrayBuffer?new Uint8Array(d):ArrayBuffer.isView(d)?new Uint8Array(d.buffer,d.byteOffset,d.byteLength):null;if(u){say(['data',who,b64(u)])}});
  function gone(){if(links[who]===c){delete links[who];say(['close',who])}}
  c.on('close',gone);c.on('error',gone);
  c.on('iceStateChanged',function(s){if(s==='checking'){say(['step','Linking the phones...'])}else if(s==='failed'){gone()}})}
function fail(t){say(['fail',t]);shut()}
function shut(){on++;clearTimeout(timer);for(var k in links){try{links[k].close()}catch(e){}}links={};var p=peer;peer=null;if(p){try{p.destroy()}catch(e){}}}
function word(e){return e.type==='peer-unavailable'?'No game with that code. Check the letters, and that the other phone still shows them.':['network','server-error','socket-error','socket-closed'].indexOf(e.type)>=0?'Could not reach the matchmaker that introduces the phones. Check your internet and try again.':'Connection error ('+(e.type||e.message)+').'}
function code(){var a=new Uint32Array(4),s='';crypto.getRandomValues(a);for(var i=0;i<4;i++){s+=ABC[a[i]%ABC.length]}return s}
function open(my,l){var c=code(),p=new Peer(PRE+c.toLowerCase(),opts(l));peer=p;
  p.on('open',function(){if(peer===p){say(['code',c])}});
  p.on('connection',function(x){if(peer===p){wire(x,++seq)}});
  p.on('disconnected',function(){if(peer===p){setTimeout(function(){try{if(peer===p&&p.disconnected&&!p.destroyed){p.reconnect()}}catch(e){}},3000)}});
  p.on('error',function(e){if(peer!==p){return}if(e.type==='unavailable-id'&&tries++<3){try{p.destroy()}catch(x){}open(my,l);return}
    if(Object.keys(links).length===0){fail(word(e))}})}
window.orenNet={
 host:function(){shut();q=[];tries=0;var my=on;say(['step','Reaching the matchmaker...']);
  lib().then(ice).then(function(l){if(on===my){open(my,l)}}).catch(function(e){if(on===my){fail(e.message)}})},
 join:function(c){shut();q=[];var my=on;say(['step','Looking for game '+c+'...']);
  timer=setTimeout(function(){if(on===my){fail('Could not link the phones. Try with one of them on mobile data.')}},O.wait||20000);
  lib().then(ice).then(function(l){if(on!==my){return}var p=new Peer(opts(l));peer=p;
   p.on('open',function(){if(peer===p&&!links[0]){wire(p.connect(PRE+c.toLowerCase(),{reliable:true,serialization:'raw'}),0)}});
   p.on('error',function(e){if(peer===p&&!(links[0]&&links[0].open)){fail(word(e))}})}).catch(function(e){if(on===my){fail(e.message)}})},
 send:function(who,s){var c=links[who];if(c&&c.open){try{c.send(bytes(s))}catch(e){}}},
 take:function(){if(!q.length){return ''}var s=JSON.stringify(q);q=[];return s},
 drop:function(who){var c=links[who];if(c){delete links[who];setTimeout(function(){try{c.close()}catch(e){}},300)}},
 close:function(){q=[];shut()}};
})()"""

var _js: JavaScriptObject


static func works() -> bool:
	return OS.has_feature("web")


func _init() -> void:
	JavaScriptBridge.eval(JS, true)
	_js = JavaScriptBridge.get_interface("orenNet")


func host() -> void:
	_js.host()


func join(code: String) -> void:
	_js.join(code)


func send(who: int, packet: PackedByteArray) -> void:
	_js.send(who, Marshalls.raw_to_base64(packet))


func take() -> Array:
	var t := str(_js.take())
	if t == "":
		return []
	var out: Array = []
	for n: Array in JSON.parse_string(t):
		if n[0] in ["open", "close", "data"]:
			n[1] = int(n[1])
		if n[0] == "data":
			n[2] = Marshalls.base64_to_raw(n[2])
		out.append(n)
	return out


func drop(who: int) -> void:
	_js.drop(who)


func close() -> void:
	_js.close()
