extends Node
## DRAFT of the redesigned start screen (MENU1), for the owner's review; not in the game. Real campfire, real characters.
##   godot ... --resolution 720x1363 res://screen/tests/start2/start2_draft.tscn -- --out /tmp/s2   (saves frames per page)

const FIRE := Vector2(328, 411)
const FACES := "res://assets/icons/classes"
# class, level, where it was, what it wears, its place at the fire
const MINE := [
	[&"warrior", 12, "Wolfwood", {"weapon": "rsword", "chest": "ringmail"}, Vector2(-25, 9)],
	[&"magician", 9, "Sunken Graveyard", {}, Vector2(25, 9)],
	[&"bard", 6, "Rat tunnel", {}, Vector2(-20, -13)],
	[&"rogue", 3, "Crossroads", {}, Vector2(21, -13)]]
const ORDER: Array[StringName] = [&"warrior", &"paladin", &"shadowknight", &"cleric", &"druid", &"shaman", &"bard", &"enchanter",
	&"wizard", &"magician", &"necro", &"rogue", &"ranger", &"monk"]

var slice: Node
var out := "/tmp/s2"
var page := Page.new()
var who := []                    # PlayerModels at the fire


func _ready() -> void:
	process_priority = 100
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new("user://s2.json").erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new("user://s2.json"))
	add_child(slice)
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _process(_d: float) -> void:
	if who.is_empty():
		return
	var s: GameState = slice.state
	s.mobs.clear()
	slice.hud.visible = false
	for i in who.size():
		var p: PlayerModel = who[i]
		p.x = FIRE.x + MINE[i][4].x
		p.y = FIRE.y + MINE[i][4].y
		p.sit = page.pick != i or page.kind != "fire"
		p.face = (Vector2(0, 1) if not p.sit else -MINE[i][4]).normalized()
		p.dir = 1 if p.face.x >= 0 else -1
	var vs := get_viewport().get_visible_rect().size
	var at: Vector2 = slice.world.origin + FIRE
	get_viewport().canvas_transform = Transform2D(Vector2(6, 0), Vector2(0, 6), (Vector2(vs.x / 2, 690) - at * 6).round())
	for p: PlayerModel in who:
		var v: ActorView = slice.actors.view(p.id)
		if v:
			v.visible = page.kind == "fire"
	page.marks.clear()
	for i in who.size():
		page.marks.append(get_viewport().canvas_transform * (slice.world.origin + who[i].pos()))
	page.t += _d
	page.queue_redraw()


func _run() -> void:
	await _wait(1.0)
	var s: GameState = slice.state
	var first: PlayerModel = s.player(slice.me)
	for i in MINE.size():
		var m: Array = MINE[i]
		var p := first if i == 0 else Progress.new_player(s, load(PlayerSwitch.CLASSES % m[0]), m[1], FIRE)
		p.lvl = m[1]
		for slot: String in m[3]:
			p.worn[StringName(slot)] = {"id": StringName(m[3][slot]), "n": 1, "lv": m[1]}
		who.append(p)
	var top := CanvasLayer.new()
	top.layer = 50
	add_child(top)
	page.size = get_viewport().get_visible_rect().size
	top.add_child(page)
	await _wait(1.0)
	for shot: Array in [["fire", 0], ["fire", 1], ["big", 0], ["new", 2], ["empty", 0]]:
		page.kind = shot[0]
		page.pick = shot[1]
		page.build()
		page.t = 0.0
		await _wait(0.8)
		for f in 24:                               # 24 pictures, 1/8 s apart: a 3 s loop
			while page.t < 0.8 + f * 0.125:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s%d_%02d.png" % [out, shot[0], shot[1], f])
	get_tree().quit()


class Page:
	extends Control

	const SIDE := 32.0
	var kind := "fire"
	var pick := 0
	var t := 0.0
	var marks: Array[Vector2] = []
	var logo: Texture2D = load("res://screen/tests/start2/logo.png")
	var faces: Texture2D = load(FACES + ".png")
	var boxes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FACES + ".json"))
	var foot := 0.0

	func build() -> void:
		for c in get_children():
			c.queue_free()
		var w := size.x - SIDE * 2.0
		match kind:
			"fire", "big":
				var m: Array = MINE[pick]
				foot = size.y - 322.0
				_btn("Play", Rect2(SIDE, size.y - 208, w, 96), 38, true)
				_btn("New character", Rect2(SIDE, size.y - 100, w * 0.44, 68), 26)
				_btn("What's new", Rect2(SIDE + w * 0.44 + 8, size.y - 100, w * 0.33, 68), 26)
				_btn("Settings", Rect2(SIDE + w * 0.77 + 16, size.y - 100, w * 0.23 - 16, 68), 24)
				_text("%s" % _name_of(m[0]), Vector2(SIDE, size.y - 304), 36, UiTheme.INK)
				_text("Level %d  ·  %s" % [m[1], m[2]], Vector2(SIDE, size.y - 256), 26, UiTheme.DIM)
				_btn("Delete", Rect2(size.x - SIDE - 118, size.y - 298, 118, 60), 22)
				if kind == "big":
					_btn("", Rect2(24, 700, 76, 110), 30).mark = &"back"
					var n := _btn("", Rect2(size.x - 100, 700, 76, 110), 30)
					n.mark = &"back"
					n.pivot_offset = n.size / 2
					n.scale.x = -1
			"empty":
				foot = size.y - 236.0
				_btn("New character", Rect2(SIDE, size.y - 208, w, 96), 38, true)
				_btn("What's new", Rect2(SIDE, size.y - 100, w / 2 - 4, 68), 26)
				_btn("Settings", Rect2(SIDE + w / 2 + 4, size.y - 100, w / 2 - 4, 68), 26)
			"new":
				var d: ClassDef = load(PlayerSwitch.CLASSES % ORDER[pick])
				foot = 0.0
				_btn("", Rect2(24, 24, 76, 76), 30).mark = &"back"
				_text("New character", Vector2(124, 38), 36, UiTheme.INK)
				_text(d.display_name, Vector2(SIDE, 566), 42, UiTheme.INK)
				_text("%s  ·  Solo: %s" % [d.role, d.solo], Vector2(SIDE, 622), 26, UiTheme.COPPER)
				var l := UiTheme.label(self, 26, UiTheme.DIM, true)
				l.text = d.blurb
				l.position = Vector2(SIDE, 662)
				l.size = Vector2(w, 80)
				_btn("Create " + d.display_name, Rect2(SIDE, size.y - 120, w, 92), 34, true)

	func _name_of(id: StringName) -> String:
		return (load(PlayerSwitch.CLASSES % id) as ClassDef).display_name

	func _btn(words: String, r: Rect2, fs: int, main := false) -> UiTheme.TouchButton:
		var b := UiTheme.TouchButton.new()
		b.text = words
		b.position = r.position.round()
		b.size = r.size.round()
		b.font_size = fs
		b.main = main
		add_child(b)
		return b

	func _text(words: String, at: Vector2, fs: int, c: Color) -> void:
		var l := UiTheme.label(self, fs, c)
		l.text = words
		l.position = at
		l.add_theme_color_override("font_outline_color", Color.BLACK)
		l.add_theme_constant_override("outline_size", 6)

	func _face(id: StringName, box: Rect2, k: float) -> void:       # stands on the box's foot
		var b: Array = boxes[String(id)]
		var sz := Vector2(b[2], b[3]) * k
		draw_texture_rect_region(faces, Rect2((Vector2(box.get_center().x - sz.x / 2, box.end.y - sz.y)).round(), sz), Rect2(b[0], b[1], b[2], b[3]))

	func _draw() -> void:
		if kind == "new":
			_draw_new()
			return
		if kind == "big":
			draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.027, 0.62))
		for i in 12:                                                # the sky darkens behind the title, the ground under the buttons
			draw_rect(Rect2(0, 0, size.x, 420 - i * 32), Color(0.02, 0.02, 0.027, 0.07))
		for i in 8:
			draw_rect(Rect2(0, foot - 60 + i * 10, size.x, 10), Color(0.03, 0.03, 0.04, 0.1 + i * 0.1))
		draw_rect(Rect2(0, foot + 20, size.x, size.y), Color(0.03, 0.03, 0.04, 0.93))
		var beat := fmod(t, 3.0)                                    # it blinks, looks aside, looks back
		var f := 1 if beat > 1.0 and beat < 1.12 or beat > 1.24 and beat < 1.36 else 2 if beat >= 1.12 and beat <= 1.24 else 3 if beat > 1.9 and beat < 2.6 else 0
		draw_texture_rect_region(logo, Rect2((size.x - 600) / 2, 92, 600, 264), Rect2(0, 66 * f, 150, 66))
		if kind == "fire" and marks.size() > pick:
			for i in marks.size():
				var on := i == pick
				var words := "%s %d" % [_name_of(MINE[i][0]), MINE[i][1]]
				var fs := 26 if on else 20
				var at := marks[i] + Vector2(-UiTheme.text_width(self, words, fs) / 2, (-128.0 if on else -108.0) if MINE[i][4].y < 0 else 46.0)
				draw_string_outline(get_theme_default_font(), at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color.BLACK)
				draw_string(get_theme_default_font(), at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UiTheme.FRESH if on else UiTheme.DIM)
		if kind == "big":
			draw_set_transform(Vector2(360, 902), 0, Vector2(1, 0.3))
			draw_circle(Vector2.ZERO, 150, Color(0, 0, 0, 0.5))
			draw_set_transform(Vector2.ZERO)
			_face(MINE[pick][0], Rect2(210, 500, 300, 402), 16)
			for i in MINE.size():
				draw_rect(Rect2(360 - 54 + i * 30, 962, 16, 16), UiTheme.FRESH if i == pick else UiTheme.IRON)

	func _draw_new() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.027, 0.86))
		draw_style_box(UiTheme.box(Color(0.05, 0.05, 0.06, 0.6), UiTheme.IRON_DIM), Rect2(SIDE, 122, size.x - SIDE * 2, 420))
		draw_set_transform(Vector2(360, 508), 0, Vector2(1, 0.3))
		draw_circle(Vector2.ZERO, 120, Color(0, 0, 0, 0.5))
		draw_set_transform(Vector2.ZERO)
		_face(ORDER[pick], Rect2(210, 150, 300, 360), 14)
		var wide := (size.x - SIDE * 2 - 8 * 4) / 5.0
		for i in ORDER.size():
			@warning_ignore("integer_division")
			var r := Rect2(SIDE + (i % 5) * (wide + 8), 768 + (i / 5) * 154, wide, 146)
			draw_style_box(UiTheme.box(UiTheme.MAIN if i == pick else UiTheme.BUTTON, UiTheme.COPPER if i == pick else UiTheme.IRON, 3 if i == pick else 2), r)
			_face(ORDER[i], Rect2(r.position, Vector2(wide, 104)), 4)
			var nm := _name_of(ORDER[i])
			var fs := 20
			while UiTheme.text_width(self, nm, fs) > wide - 8:
				fs -= 1
			draw_string(get_theme_default_font(), Vector2(r.get_center().x - UiTheme.text_width(self, nm, fs) / 2, r.end.y - 14), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE if i == pick else UiTheme.INK)
