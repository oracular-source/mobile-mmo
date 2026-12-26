class_name Intent
extends RefCounted
## What a player asks for. Touch, keys, a bot or a guest's network message all become these and go to the Authority,
## which checks and applies them inside the tick. Nothing else changes a player.

enum Kind { MOVE_TO, STEER, STOP, SET_TARGET, CAST_SLOT, CAST_ABILITY, AUTO_ATTACK, SIT, RESPAWN, WEAR, UNWEAR, PET, OPTION, DEV, SUMMON, LEAVE_RUN,
	TAP_FOLK, TALK, WINDOW, SERVICE, TURN_IN, STONE, MOUNT, STABLE,
	TARGET_STEP, SET_SLOT, SWAP_SLOTS, PICK_FORK, OPTION_VALUE, FRIEND }

var kind: Kind
var at: Vector2 = Vector2.ZERO
var target_id: int = -1
var slot: int = 0
var ability_id: StringName
var on: bool = false
var gear_slot: StringName


## Tap a townsperson: talk to them, walking up first if they're far (town/folk.gd).
static func tap_folk(who: StringName) -> Intent:
	return _named(Kind.TAP_FOLK, who)


## The talk panel: "next" (a tap on it), "pick" (button 0 or 1), "close".
static func talk(what: StringName, pick := -1) -> Intent:
	return _named(Kind.TALK, what, pick)


## Which window is open now and what is picked in it (the tour's lessons watch this; closing one ends its talk). "" = none.
static func window(name: StringName, picked: StringName = &"") -> Intent:
	return _named(Kind.WINDOW, name, 0, picked)


## Something a townsperson or the stone does with your things (town/services.gd ACTS lists them): a bag or bank square, or a worn slot.
static func service(what: StringName, square := -1, worn_slot: StringName = &"") -> Intent:
	return _named(Kind.SERVICE, what, square, worn_slot)


## Hand in a part of the quest: "boss" or "side".
static func turn_in(part: StringName) -> Intent:
	return _named(Kind.TURN_IN, part)


## Tap the Seeing Stone (or the quest line under your health).
static func stone() -> Intent:
	return _named(Kind.STONE, &"")


## Next (1) or Back (-1): the next monster nearby, nearest first (targeting.gd). sees: the Tab key instead, which reaches
## everything on the screen; half the view in map px.
static func target_step(dir: int, sees := Vector2.ZERO) -> Intent:
	var i := _named(Kind.TARGET_STEP, &"", dir)
	i.at = sees
	return i


## The Spells page: put a learned ability on a bar slot (loadout.gd). "" empties it.
static func set_slot(bar_slot: int, ab_id: StringName) -> Intent:
	return _named(Kind.SET_SLOT, ab_id, bar_slot)


## Arranging the buttons: two slots trade places.
static func swap_slots(a: int, b: int) -> Intent:
	var i := _named(Kind.SWAP_SLOTS, &"", a)
	i.target_id = b
	return i


## A skill choice: the level it opened at and the side ("a" / "b") (loadout.gd).
static func pick_fork(level: int, side: StringName) -> Intent:
	return _named(Kind.PICK_FORK, side, level)


## A setting the rules must know (GameSettings.FOR_RULES), by its name, as text: "nextTgt" "pick", "autoCast" "true".
static func option_value(what: StringName, value: String) -> Intent:
	return _named(Kind.OPTION_VALUE, what, 0, StringName(value))


## A tap on a friend, or on their row: your heals go to them, or back to you (friends.gd).
static func friend(player_id: int) -> Intent:
	var i := Intent.new()
	i.kind = Kind.FRIEND
	i.target_id = player_id
	return i


## The Mount button: call your horse, or send it off.
static func mount() -> Intent:
	return _named(Kind.MOUNT, &"")


## The stable master's window: "buy", or "coat" with the coat's name.
static func stable(what: StringName, coat: StringName = &"") -> Intent:
	return _named(Kind.STABLE, what, 0, coat)


static func _named(k: Kind, what: StringName, n := 0, extra: StringName = &"") -> Intent:
	var i := Intent.new()
	i.kind = k
	i.ability_id = what
	i.slot = n
	i.gear_slot = extra
	return i


## A finger tap on the ground: like move_to, but a tapped hole means "go down it", and a tap on a tree, a wall or water
## walks to the nearest ground you can stand on.
static func tap_ground(p: Vector2) -> Intent:
	var i := move_to(p)
	i.on = true
	return i


## The developer panel's buttons: "level", "die", "quest", "goto:<area>", "boss:<type>". Refused unless the authority allows them.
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


## drop_cast: the Sit button, which also lets go of the spell you are casting.
static func sit(want: bool, drop_cast := false) -> Intent:
	var i := Intent.new()
	i.kind = Kind.SIT
	i.on = want
	i.slot = 1 if drop_cast else 0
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
