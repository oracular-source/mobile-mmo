class_name SortBit
extends Node2D
## Something small that has its own place among the characters and trees (north to south): a blade over the enemy in front of
## you, the water round your legs, a rabbit. It draws whatever `picture` draws, with 0,0 at the node's spot.

var picture: Callable
var look := -1                    # what it shows now; it is only drawn again when this changes


func _draw() -> void:
	if picture.is_valid():
		picture.call(self)


## At `spot` in the ground picture, sorted as if its feet stood at y = `feet`.
func place(spot: Vector2, feet: float, now: int) -> void:
	position = Vector2(spot.x, feet)
	if now != look or not visible:
		look = now
		queue_redraw()
	visible = true
