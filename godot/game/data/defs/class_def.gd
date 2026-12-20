class_name ClassDef
extends Resource
## A playable class. A player model holds one of these (not a global), so the class can switch without a restart and the
## sim can run every class in one process (review-rules.md A).

@export var id: StringName
@export var display_name: String
@export var role: String
@export var solo: String               ## how it solos, as shown on class select
@export var blurb: String
@export var description: String
@export var sprite: StringName
@export var hp: PackedFloat64Array     ## [base, per level]
@export var has_mana: bool = false
@export var mana: PackedFloat64Array   ## [base, per level]; empty when has_mana is false
@export var armor_class: float = 0.0
@export var regen: float = 1.0
@export var caster: bool = false       ## INT power, caster gear
@export var gear_groups: PackedStringArray  ## extra gear groups it wears (Paladin: warrior, knight)
@export var weapon_type: StringName    ## items.js WPN_OF
@export var crit_chance: float = 0.05  ## items.js CRIT: the class's own, else the base
@export var passive: Dictionary = {}   ## the class passive (pass), JS field names
@export var params: Dictionary = {}    ## class-only rules (Warrior: holdLine, holdMax, lastStand, defThreat = threat x in Defensive Stance)
@export var loadout: PackedStringArray ## the 8 starting buttons, in order
@export var abilities: Array[AbilityDef] = []
@export var forks: Array[ForkDef] = []


func ability(ab_id: StringName) -> AbilityDef:
	for a in abilities:
		if a.id == ab_id:
			return a
	return null
