extends Node2D
# Starter scene (GODOT1 step 3): proves the project opens and runs on PC and phone.
# A square follows your tap or click, and the frame rate shows, so we can compare speed later.

var target := Vector2(640, 400)
var pos := Vector2(640, 400)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed:
		target = event.position
	elif event is InputEventMouseButton and event.pressed:
		target = event.position

func _process(delta: float) -> void:
	pos = pos.move_toward(target, 400.0 * delta)
	queue_redraw()
	$UI/Info.text = "FPS: %d   Godot %s\nTap or click anywhere: the square walks there." % [
		Engine.get_frames_per_second(), Engine.get_version_info().string]

func _draw() -> void:
	draw_rect(Rect2(pos - Vector2(12, 12), Vector2(24, 24)), Color(0.85, 0.55, 0.2))
