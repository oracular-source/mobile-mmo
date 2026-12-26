class_name Fx
extends RefCounted
## One effect playing right now. FxHome keeps these in a pool; what the fields mean beyond t and life is up to the kind.

var kind: FxKind
var t := 0.0                      # seconds in; below 0 it is still waiting (for the blow to land)
var life := 0.0
var at := Vector2.ZERO            # where, in ground-picture pixels
var off := Vector2.ZERO           # from `who`, when it follows someone
var from := Vector2.ZERO
var who: Actor                    # follows this one
var by: ActorView                 # whose move it belongs to
var fly := 0.0                    # seconds in the air, for what is thrown
var tier := 0                     # 0 a normal hit, 1 big, 2 biggest
var flip := false                 # facing left
var n := 0
var col := Color.WHITE
var sheet: FxSheet
