extends Node
## Films the crossroads' campfire at night for the start screen (not exported): 24 pictures, 8 a second, 1 px a game px, into
## assets/start/campfire.png (6 across). Run it again when the crossroads, the fire or the darkness there changes:
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/start_backdrop.tscn

const FIRE := Vector2(328, 411)
const CUT := Vector2i(160, 300)               # the fire is in the middle (start/campfire.gd)
var slice: Node
var ready_to := false


func _ready() -> void:
	process_priority = 100
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new("user://backdrop.json"))
	add_child(slice)
	var out := Image.create_empty(CUT.x * 6, CUT.y * 4, false, Image.FORMAT_RGB8)
	await get_tree().create_timer(1.0).timeout
	ready_to = true
	await get_tree().create_timer(3.0).timeout
	var t0 := Time.get_ticks_msec()
	for f in 24:
		while Time.get_ticks_msec() - t0 < f * 125:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		@warning_ignore("integer_division")
		out.blit_rect(im, Rect2i(Vector2i(360, 600) - CUT / 2, CUT), Vector2i(f % 6 * CUT.x, f / 6 * CUT.y))
	out.save_png("res://assets/start/campfire.png")
	slice.keeper.state = null
	get_tree().quit()


func _process(_d: float) -> void:
	if not ready_to:
		return
	slice.state.mobs.clear()
	slice.hud.visible = false
	for v: Node2D in slice.actors.views.values():
		v.visible = false
	get_viewport().canvas_transform = Transform2D(0.0, (Vector2(360, 600) - slice.world.origin - FIRE).round())
