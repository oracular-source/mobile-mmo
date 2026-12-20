class_name ForkDef
extends Resource
## A skill fork (classes.js FORKS): at `level` the player picks one of two versions of one ability.

@export var level: int = 10
@export var ability_id: StringName
@export var options: Array[ForkOptionDef] = []
