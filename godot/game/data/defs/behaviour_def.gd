class_name BehaviourDef
extends Resource
## One step of a monster's think list. The web game checks a ladder of flags in a fixed order every tick
## (update.js:183-197); each flag a monster has becomes one of these, in that same order.

@export var kind: StringName
## True when this step can take the whole tick (the monster casts, flees or charges instead of chasing and swinging).
@export var can_end_tick: bool = false
@export var params: Dictionary = {}
