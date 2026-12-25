class_name Actor
extends RefCounted
## What players and monsters share: where they stand, which way they face, and the animation beat the screen shows.
## Facing and pose are decided in the rules tick (in game time), so a 60 or 120 fps screen draws the same frame.

const CALL_HOLD := 0.75              # a boss's squeal, the Pale Rat rearing up: the length of their pictures

var id: int = 0
var x: float = 0.0
var y: float = 0.0
var dir: int = 1                     # -1 left, 1 right: the sprite's side (fx.js moveToward turns only on clear sideways steps)
var face: Vector2 = Vector2.RIGHT    # the way it heads (8-direction sprites read this)
var walk: float = 0.0                # seconds spent walking (the walk cycle's clock)
var moved: bool = false              # moved this tick
var wp: Dictionary = {}              # the corner it's walking to (path.js e.wp), empty = none
var pose: StringName = &"idle"       # idle, walk, swing, cast, hurt, squeal, call, climb, dead, or a move by name
var pose_till: float = 0.0           # a move plays out until then (play)
var pose_at: float = 0.0             # game time the pose started: the screen's frame = (time - pose_at) * fps


func pos() -> Vector2:
	return Vector2(x, y)


func dist_to(o: Actor) -> float:
	return Vector2(x - o.x, y - o.y).length()


## Its speed in wading water, as a share of full speed (`x` = the water's own).
func wading(x: float) -> float:
	return x


## Starts a one-off pose (a swing, a cast) at this game time.
func set_pose(p: StringName, now: float) -> void:
	pose = p
	pose_at = now
	pose_till = 0.0


## A move of its own (a howl, a spell going off) that plays this long whatever else it does.
func play(p: StringName, now: float, secs: float) -> void:
	set_pose(p, now)
	pose_till = now + secs


## The resting pose for this tick: walking if it moved, else idle; a one-off pose plays out first.
func settle_pose(now: float, hold: float) -> void:
	if now < pose_till:
		return
	if (pose == &"swing" or pose == &"hurt") and now - pose_at < hold:
		return
	if (pose == &"squeal" or pose == &"call") and now - pose_at < CALL_HOLD:
		return
	var p: StringName = &"walk" if moved else &"idle"
	if p != pose:
		pose = p
		pose_at = now
