class_name BossLook
extends RefCounted
## What one boss (or one dungeon area's rooms) shows beyond an ordinary monster: its own body pictures, and what it puts on the
## ground, in the air and over the dark. FxHome makes one per living boss, passes on the game's events, and keeps it playing
## after the boss is gone until done(). Reads the rules (m, m.boss, state.rooms); changes nothing.
##
## To add one: a file here extending BossLook and one line in boss_looks.gd. Pictures come from sheets
## captured from the web game (tools/godot_export_*.py), not from redrawing. Draw into the three shared layers, or make SortBits for what must stand
## among the characters (home.world.sorted).

var home: FxHome
var state: GameState
var m: MobModel                    # null for a dungeon area's rooms
var gone: bool = false             # its monster has left the game


## Called once, after home, state and m are set.
func begin() -> void:
	pass


func heard(_kind: StringName, _d: Dictionary) -> void:
	pass


func tick(_dt: float) -> void:
	pass


## Draws its body its own way this frame (v._show, v._show_move). False = the ordinary pictures.
func body(_v: ActorView) -> bool:
	return false


## Has something to draw in this layer now (FxKind.FLOOR, OVER, LIT): an empty layer costs nothing.
func busy(_layer: int) -> bool:
	return false


func draw(_on: CanvasItem, _layer: int) -> void:
	pass


## Asked once its monster is gone: true = nothing left to play.
func done() -> bool:
	return true


## Leaving the area, or done: free any nodes it made.
func leave() -> void:
	pass


## Pictures to show once at load so the first use doesn't stop the phone.
static func warm() -> Array[Texture2D]:
	return []
