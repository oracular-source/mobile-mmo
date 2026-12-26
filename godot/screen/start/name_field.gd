class_name NameField
extends Control
## Where a name is typed. In a browser a real text box lies exactly over it, so tapping it opens the phone's own keyboard
## (Godot can't open one from its canvas); elsewhere it's Godot's own box.

const JS := """
window.orenName=window.orenName||(function(){var i=document.createElement('input');i.type='text';i.maxLength=14;i.autocomplete='off';i.spellcheck=false;
i.setAttribute('autocapitalize','words');i.setAttribute('enterkeyhint','done');i.setAttribute('aria-label','Character name');i.placeholder='Type a name';
i.style.cssText='position:fixed;display:none;box-sizing:border-box;margin:0;border:2px solid #56565e;border-radius:3px;background:#0b0b0e;color:#e8e2cf;padding:0 12px;outline:none;font-family:sans-serif;z-index:5';
i.addEventListener('keydown',function(e){e.stopPropagation();if(e.key==='Enter')i.blur()});i.addEventListener('keyup',function(e){e.stopPropagation()});
document.body.appendChild(i);
return{to:function(x,y,w,h,f){var s=i.style;s.left=x+'px';s.top=y+'px';s.width=w+'px';s.height=h+'px';s.fontSize=f+'px';s.display='block'},
away:function(){i.blur();i.style.display='none'},read:function(){return i.value},write:function(v){i.value=v}}})()"""

var web := OS.has_feature("web")
var _js: JavaScriptObject
var _line: LineEdit
var _at := []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if web:
		JavaScriptBridge.eval(JS, true)
		_js = JavaScriptBridge.get_interface("orenName")
	else:
		_line = LineEdit.new()
		_line.max_length = CharName.LONGEST
		_line.placeholder_text = "Type a name"
		_line.add_theme_font_size_override("font_size", 30)
		for s: String in ["normal", "focus"]:
			var b := UiTheme.box(UiTheme.WELL_FULL, UiTheme.IRON).duplicate()
			b.content_margin_left = 20.0
			_line.add_theme_stylebox_override(s, b)
		_line.text_submitted.connect(func(_t: String) -> void: _line.release_focus())
		add_child(_line)
	visibility_changed.connect(_follow)


func text() -> String:
	return str(_js.read()) if _js else _line.text


func put(words: String) -> void:
	if _js:
		_js.write(words)
	elif _line:
		_line.text = words


func _process(_delta: float) -> void:
	_follow()


## The browser's box goes where this one is, and away with it.
func _follow() -> void:
	if _line:
		_line.size = size
		return
	if _js == null:
		return
	if not is_visible_in_tree():
		if not _at.is_empty():
			_at = []
			_js.away()
		return
	var r := get_global_transform_with_canvas() * Rect2(Vector2.ZERO, size)
	var d := maxf(0.5, float(JavaScriptBridge.eval("devicePixelRatio", true))) if _at.is_empty() or Engine.get_process_frames() % 60 == 0 else float(_at[5])
	var now := [r.position.x / d, r.position.y / d, r.size.x / d, r.size.y / d, maxf(16.0, 30.0 * r.size.y / size.y / d), d]
	if now != _at:
		_at = now
		_js.to(now[0], now[1], now[2], now[3], now[4])


func _exit_tree() -> void:
	if _js:
		_js.away()
