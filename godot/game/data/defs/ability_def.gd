class_name AbilityDef
extends Resource
## One ability of one class, with every number the rules read and the text inputs the spell card needs.
## Numbers that grow are [base, per level past the learn level] (lvAt in state.js); cooldowns are start/floor/step (cdAt).
## Fields only one or two abilities use (Warrior's Battle Stance bonus, Hamstring's bleed) stay in `params` until a second
## user turns up, so this record doesn't grow a field per spell.

@export_group("Rules")
@export var id: StringName
@export var js_id: StringName          ## the web game's id (saves, sims, docs), when it differs
@export var kind: AbilityKindDef
@export var level: int = 1             ## learned at
@export var mana: float = 0.0          ## level-1 cost; grows with MANA_GROW (classes.js)
@export var cast_time: float = 0.0     ## seconds standing still; 0 = instant, usable while moving
@export var has_cooldown: bool = false
@export var cooldown: PackedFloat64Array  ## [start, floor, seconds off per level]
@export var cast_range: float = 0.0    ## px; 0 = self
@export var targeted: bool = false
@export var melee: bool = false        ## weapon skill: STR power, swing pose, no mana growth
@export var off_gcd: bool = false      ## fires the moment you tap it, even mid-swing
@export var toggle: bool = false
@export var damage: PackedFloat64Array ## [base, per level]; empty = no damage
@export var heal: PackedFloat64Array
@export var duration: PackedFloat64Array
@export var radius: float = 0.0
@export var buff: StringName           ## buff id for kind "buff"
@export var params: Dictionary = {}    ## the rest, keyed by the JS field name

@export_group("Spell card")
@export var display_name: String
@export var short_name: String         ## the button label
@export var tag: String                ## the card's one-line role ("Stun", "Pull")
@export var icon: StringName
@export var color: Color = Color.WHITE

@export_group("Looks and net")
@export var look_id: StringName        ## overrides kind.look_id when set
@export var beam_color: Color = Color(0, 0, 0, 0)  ## transparent = no beam


## Value of a growing [base, per level] number at character level `lv` (state.js lvAt).
func grow(pair: PackedFloat64Array, lv: int) -> float:
	if pair.is_empty():
		return 0.0
	return pair[0] + pair[1] * maxf(0.0, lv - level)


## Cooldown at level `lv` (state.js cdAt): shrinks each level past learning, never under the floor.
func cooldown_at(lv: int) -> float:
	if not has_cooldown:
		return 0.0
	return maxf(cooldown[1], cooldown[0] - cooldown[2] * maxf(0.0, lv - level))


## A copy with a fork's overrides applied. The web game edits ability objects in place (state.js applyForks); here the
## base record never changes, so switching class or fork can't leave a stale number behind.
func with_overrides(overrides: Dictionary) -> AbilityDef:
	var out: AbilityDef = duplicate()
	out.params = params.duplicate(true)
	for key: String in overrides:
		if key in out and key != "params":
			out.set(key, overrides[key])
		else:
			out.params[key] = overrides[key]
	return out
