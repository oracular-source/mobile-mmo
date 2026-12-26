class_name FolkModel
extends RefCounted
## One townsperson in this area: where they stand, and a walk if they're on one (js/world.js folkWalk; only the wizard has
## walking pictures). The screen draws from these fields.

var kind: StringName
var name: String
var x: float = 0.0
var y: float = 0.0
var visiting: bool = false           # doesn't live here: the wizard at the crossroads during his tour
var path: Array[Vector2] = []        # spots still to walk to, map px; empty = standing
var speed: float = 0.0
var hold: bool = false               # on a walk, but stopped to wait for you
var view: StringName = &"s"          # the way he walks: s, n, e, w
var walked: float = 0.0              # seconds of walk cycle so far (steps keep up with the ground at any speed)
var then: Callable                   # called with (state) on arrival


func pos() -> Vector2:
	return Vector2(x, y)


func walking() -> bool:
	return not path.is_empty()
