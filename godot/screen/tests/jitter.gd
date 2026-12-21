extends Node
## Jitter check (not part of the game): walks the Warrior diagonally for 2 s so a --write-movie run can be measured
## (his body must hold still against his own health bar).
##   xvfb-run -s "-screen 0 1080x2044x24" godot --path godot --write-movie /tmp/j.png --fixed-fps 60 res://screen/tests/jitter.tscn

var slice: Node
var t := 0.0


func _ready() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	add_child(slice)


func _process(delta: float) -> void:
	t += delta
	var p: PlayerModel = slice.state.player(slice.me)
	if t > 0.3:
		slice.router.walk_to(p.pos() + Vector2(-40, 40))   # south-west, his worst
	if t > 2.5:
		get_tree().quit()
