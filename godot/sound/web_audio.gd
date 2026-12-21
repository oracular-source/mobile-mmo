class_name WebAudio
extends RefCounted
## Browsers keep sound off until the first touch. This finds the audio engine Godot opened in the page, wakes it on a touch
## (again after a phone lock or a call, which iPhones treat as an interruption), and puts it to sleep while the tab is hidden.
## `awake` says whether sounds would be heard: nothing is started before that, or it would all burst out at the first touch.

var awake := true
var _js: JavaScriptObject
var _cb: JavaScriptObject            # kept, or the browser side loses it

const JS := """(function(){if(window.orenSound){return}
var S=window.orenSound={ctx:null,tell:null};
var AC=window.AudioContext||window.webkitAudioContext;if(!AC){return}
S.poke=function(){if(S.tell){S.tell(!!S.ctx&&S.ctx.state==='running')}};
S.wake=function(){if(S.ctx&&S.ctx.state!=='running'&&S.ctx.state!=='closed'&&!document.hidden){S.ctx.resume().catch(function(){})}};
var p=AC.prototype;while(p&&!Object.prototype.hasOwnProperty.call(p,'createGain')){p=Object.getPrototypeOf(p)}if(!p){return}
var was=p.createGain;p.createGain=function(){if(this instanceof AC){p.createGain=was;S.ctx=this;this.addEventListener('statechange',S.poke)}return was.call(this)};
['touchend','pointerup','click','keydown'].forEach(function(e){window.addEventListener(e,S.wake,true)});
document.addEventListener('visibilitychange',function(){if(!S.ctx){return}if(document.hidden){S.ctx.suspend().catch(function(){})}else{S.wake()}});
})()"""


## Before any audio bus is made: the first one is how we find Godot's audio engine.
func setup() -> void:
	if not OS.has_feature("web"):
		return
	awake = false
	JavaScriptBridge.eval(JS, true)
	_js = JavaScriptBridge.get_interface("orenSound")
	_cb = JavaScriptBridge.create_callback(func(a: Array) -> void: awake = bool(a[0]))
	if _js:
		_js.tell = _cb


func poke() -> void:
	if _js:
		_js.poke()
