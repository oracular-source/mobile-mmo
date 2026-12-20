class_name ForkOptionDef
extends Resource
## One side of a level-10+ fork. `overrides` uses AbilityDef's field names (damage, duration, radius, ...); anything
## else lands in the ability's params under its JS name (sure, sweep, retal).

@export var id: StringName             ## "a" or "b" (saved as the pick)
@export var display_name: String
@export var description: String
@export var overrides: Dictionary = {}
