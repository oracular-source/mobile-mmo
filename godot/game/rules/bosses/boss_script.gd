class_name BossScript
extends RefCounted
## One boss's special fight, one instance per living boss (MobModel.boss). Everything a fight remembers (which phase, its
## clocks, its helpers) lives in the script's own fields, so MobModel stays the same for every monster.
## Rules only: no drawing, no sound. Say what happened with s.events.emit(); the screen reads this script's fields.
##
## To add a boss: a file here extending BossScript, one line in bosses.gd.

## The cast in progress, as a cast bar reads it: {name, t, dur, boss, ...the move's own}. Empty = not casting.
var cast: Dictionary = {}


## Kinds in the monster's behaviour list (MonsterDef.behaviours) this script plays itself, so the list skips them.
func owns() -> Array[StringName]:
	return []


## Every tick while it lives, fighting or not, stunned or not: clocks that must never stop.
func clock(_s: GameState, _m: MobModel, _dt: float) -> void:
	pass


## Its turn in a fight (not stunned, asleep or feared), before the ordinary walk-up-and-swing. True = busy, nothing else.
func think(_s: GameState, _m: MobModel, _v: Actor, _d: float, _spd: float, _dt: float) -> bool:
	return false


## A stun, sleep or fear just landed: by default the cast in hand is lost.
func held(s: GameState, m: MobModel) -> void:
	if not cast.is_empty():
		var c := cast
		cast = {}
		interrupted(s, m, c)
		s.events.emit(&"boss_interrupted", {"mob": m.id, "name": c.get("name", "")})


## A cast was broken off: set the clock for the next try here.
func interrupted(_s: GameState, _m: MobModel, _c: Dictionary) -> void:
	pass


## A hit took it to this health. True = the script took over (it leaves instead of dying), so no ordinary death.
func hurt_to(_s: GameState, _m: MobModel, _p: PlayerModel) -> bool:
	return false


## It died for good (called once, before the payout). True = the script pays out later itself (KillPayout.pay_later).
func died(_s: GameState, _m: MobModel, _p: PlayerModel) -> bool:
	return false


## Its fight keeps this spawn from coming back for now (the spawn's clock still runs).
func holds_respawn(_m: MobModel, _sp: SpawnPoint) -> bool:
	return false


## The fight is off (you died or got away) and it is home again at full health: everything as at the start.
func reset(_s: GameState, _m: MobModel) -> void:
	cast = {}
