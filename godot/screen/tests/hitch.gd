extends Node
## Hitch check (not part of the game): runs the slice in a real window, picks the nearest rat, and prints any frame
## slower than 80 ms with what had just happened (his Dec 20 report: a ~0.7 s freeze when a fight starts).
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot res://screen/tests/hitch.tscn

var slice: Node
var t := 0.0
var last := "start"
var picked := false


func _ready() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	add_child(slice)
	slice.state.events.listen(func(kind: StringName, _d: Dictionary) -> void: last = String(kind))


func _process(delta: float) -> void:
	t += delta
	if t > 0.5 and delta > 0.04:
		print("HITCH %.0f ms at %.2f s after: %s" % [delta * 1000.0, t, last])
	var s: GameState = slice.state
	var p := s.player(slice.me)
	if t > 2.0 and not picked:
		var best: MobModel = null
		for m in s.mobs:
			if not m.dead and (best == null or m.pos().distance_to(p.pos()) < best.pos().distance_to(p.pos())):
				best = m
		slice.router.pick(best)
		slice.router.walk_to(best.pos())
		picked = true
		print("picked at %.2f" % t)
	if t > 12.0:
		get_tree().quit()
