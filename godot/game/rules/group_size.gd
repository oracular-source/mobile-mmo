class_name GroupSize
extends RefCounted
## Monsters tuned for how many players are in their area (js/net.js hostParty, mobScale; js/spawns.js groupDef; the numbers are
## GROUP_SCALE in js/data/mobs.js). One in a fight keeps its numbers until it walks home. Alone: everything as it is.
## To do from 3 players up: extra monsters in packs (js/spawns.js groupExtras).

const HP := 0.9                      # more health for each player after the first
const DMG := 0.3                     # harder hits, the same way, for at most DMG_MAX players
const DMG_MAX := 5

static var _defs := {}               # [type, players] -> MonsterDef


## Someone came or went.
static func fit(s: GameState) -> void:
	var n := maxi(1, s.players.size())
	if n == s.group_n:
		return
	s.group_n = n
	for m in s.mobs:
		scale(s, m)


static func scale(s: GameState, m: MobModel) -> void:
	if m.gn == s.group_n or m.dead or m.state == &"chase":
		return
	var x := _hp(s.group_n) / _hp(m.gn)
	m.maxhp *= x
	m.hp *= x
	m.gn = s.group_n
	m.def = _def(s, m.type, m.gn)


static func _hp(n: int) -> float:
	return 1.0 + HP * (n - 1)


static func _def(s: GameState, type: StringName, n: int) -> MonsterDef:
	var base := s.monster_def(type)
	if n <= 1:
		return base
	var key := [type, n]
	if not _defs.has(key):
		var d: MonsterDef = base.duplicate()
		var x := 1.0 + DMG * (mini(n, DMG_MAX) - 1)
		d.damage *= x
		d.damage_per_level *= x
		_defs[key] = d
	return _defs[key]
