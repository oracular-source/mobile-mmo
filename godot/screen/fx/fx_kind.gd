class_name FxKind
extends RefCounted
## One kind of effect. FxHome moves its clock (f.t) and asks it to draw in the layers it names. Kinds hold no state of their
## own beyond what is the same for every one playing: that lives in the Fx.
## An effect that is one animation needs no class at all: play(&"sheet") and set f.sheet.

const FLOOR := 1                  # on the ground, under everyone
const OVER := 2                   # over everyone, in the room's light (under the darkness)
const LIT := 4                    # over the darkness: hits, sparks, anything that must read in the dark
const GLOW := 8                   # light laid over the darkness, just under LIT: what is drawn here only brightens

var layers := LIT


## Once a frame while it plays (also while it waits, f.t < 0). home: to start others or throw specks.
func tick(_f: Fx, _home: FxHome) -> void:
	pass


func draw(_f: Fx, _on: CanvasItem, _layer: int) -> void:
	pass
