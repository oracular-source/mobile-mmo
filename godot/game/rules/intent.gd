class_name Intent
extends RefCounted
## What a player asks for. Touch, keys, a bot or a guest's network message all become these and go to the Authority,
## which checks and applies them inside the tick. Nothing else changes a player.

enum Kind { MOVE_TO, STEER, STOP, SET_TARGET, CAST_SLOT, CAST_ABILITY, AUTO_ATTACK, SIT, RESPAWN, WEAR, UNWEAR, PET, OPTION, DEV, SUMMON, LEAVE_RUN }

var kind: Kind
var at: Vector2 = Vector2.ZERO
var target_id: int = -1
var slot: int = 0
var ability_id: StringName
var on: bool = false


## A finger tap on the ground: like move_to, but a tapped hole means "go down it", and a tap on a tree, a wall or water
## walks to the nearest ground you can stand on.
static func tap_ground(p: Vector2) -> Intent:
	var i := move_to(p)
	i.on = true
	return i


## The developer panel's buttons: "level", "die", "goto:<area>", "boss:<type>". Refused unless the authority allows them.
static func dev(what: String) -> Intent:
	var i := Intent.new()
	i.kind = Kind.DEV
	i.ability_id = StringName(what)
	return i


static func move_to(p: Vector2) -> Intent:
	var i := Intent.new()
	i.kind = Kind.MOVE_TO
	i.at = p
	return i


## A held direction (joystick, keys): walk straight that way, sliding along walls; ZERO lets go. No path finding,
## so the body follows the thumb instead of zig-zagging along the walk grid.
static func steer(d: Vector2) -> Intent:
	var i := Intent.new()
	i.kind = Kind.STEER
	i.at = d.normalized() if d != Vector2.ZERO else Vector2.ZERO
	return i


static func stop() -> Intent:
	var i := Intent.new()
	i.kind = Kind.STOP
	return i


static func set_target(mob_id: int) -> Intent:
	var i := Intent.new()
	i.kind = Kind.SET_TARGET
	i.target_id = mob_id
	return i


## A tapped button (pad, grid or key): slot 0-7.
static func cast_slot(s: int) -> Intent:
	var i := Intent.new()
	i.kind = Kind.CAST_SLOT
	i.slot = s
	return i


## A cast by ability id, with an optional target first (bots; a spellbook tap).
static func cast_ability(ab_id: StringName, mob_id: int = -1) -> Intent:
	var i := Intent.new()
	i.kind = Kind.CAST_ABILITY
	i.ability_id = ab_id
	i.target_id = mob_id
	return i


static func auto_attack(want: bool) -> Intent:
	var i := Intent.new()
	i.kind = Kind.AUTO_ATTACK
	i.on = want
	return i


static func sit(want: bool) -> Intent:
	var i := Intent.new()
	i.kind = Kind.SIT
	i.on = want
	return i


## Wear the item in a bag square.
static func wear(square: int) -> Intent:
	var i := Intent.new()
	i.kind = Kind.WEAR
	i.slot = square
	return i


## Take off what is worn in a slot (gear.gd SLOTS).
static func unwear(gear_slot: StringName) -> Intent:
	var i := Intent.new()
	i.kind = Kind.UNWEAR
	i.ability_id = gear_slot
	return i


## Yes to the way out of a cleared dungeon (DungeonRun's run_done asked).
static func leave_run() -> Intent:
	var i := Intent.new()
	i.kind = Kind.LEAVE_RUN
	return i


## Lay the key on the named's spot you stand at (summon.gd): the panel's Summon button.
static func summon() -> Intent:
	var i := Intent.new()
	i.kind = Kind.SUMMON
	return i


## The pet bar: "attack" (at your target), "back_off", "break_charm". pet_id -1 = all of your pets.
static func pet(order: StringName, pet_id: int = -1) -> Intent:
	var i := Intent.new()
	i.kind = Kind.PET
	i.ability_id = order
	i.target_id = pet_id
	return i


## A setting the rules must know: "mez_nearest_add" (sleep goes on the extra coming at you, not your target).
static func option(what: StringName, want: bool) -> Intent:
	var i := Intent.new()
	i.kind = Kind.OPTION
	i.ability_id = what
	i.on = want
	return i


static func respawn() -> Intent:
	var i := Intent.new()
	i.kind = Kind.RESPAWN
	return i
