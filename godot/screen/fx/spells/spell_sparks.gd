class_name SpellSparks
extends SpellLook
## The little shower of the spell's colour as it takes hold (js/fx.js burst, called all over js/combat.js applyAbility), once his
## drawn move lets it out. A spell drawn its own way (a bubble, roots, a ring of ice) throws none, nor does any weapon hit.

const ON_YOU := {&"heal": 12, &"hot": 10, &"buff": 12, &"stealth": 10, &"evade": 10, &"crescendo": 20}      # kind -> how many
const ON_IT := {&"root": [0, 8, false], &"dot": [-6, 8, true], &"slow": [-6, 8, false], &"mark": [-10, 8, false],
	&"mez": [-10, 10, true], &"fear": [-6, 10, true]}                                                    # how high, how many, rising
const OWN: Array[StringName] = [&"stance", &"mshield", &"bones", &"bark", &"aura", &"elink", &"bandage"]
const ICE := Color("#e6f6ff")
const HELD := Color("#c8f08a")
const PURPLE := Color("#b57bff")
const PINK := Color("#ff9de2")
const GREEN := Color("#7dffa6")
const RED := Color("#ff4d4d")
const BONE := Color("#cfc8b2")
const FIRE := Color("#ff9a4a")
const GOLD := Color("#ffd27a")

var _built := {}                   # player -> their build-up as last heard, so the burst comes once
var _wait: Array = []              # [seconds left, on whom (Actor) or null, offset or spot, colour, how many, rising, cast at, mob id]


func new_area() -> void:
	_wait.clear()


func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"cast":
			_cast(state.player(d.player), d)
		&"miss":                                 # resisted: it never took hold
			_wait = _wait.filter(func(w: Array) -> bool: return w[7] != d.mob or w[6] != state.time)
		&"root_bites":                           # Thornlash on what your roots hold
			_on(state.mob(d.mob), -6, HELD, 10, true, _late(state.player(d.player)))
		&"build_up":                             # the last Strike it takes: the next hit on you, or your next Siphon, is ready
			if d.kind in ["guard", "siphon"] and d.n >= d.max and _built.get(d.player, 0) < d.max:
				_on(state.player(d.player), -14, Color(str(state.player(d.player).cls.passive.col)), 6, true)
			_built[d.player] = d.n
		&"taunted":
			_on(state.mob(d.mob), -8, state.player(d.player).ability(state.player(d.player).pose_ability).color, 8, false)
		&"trick":                                # a purple did its small thing
			if d.has("x"):
				_at(Vector2(d.x, d.y - 6.0), ICE, 10, true)
			else:
				_on(state.mob(d.mob) if d.has("mob") else state.player(d.player), -8, PURPLE, 6, true)
		&"shattered":
			_on(state.mob(d.mob), -6, ICE, 16, true, _late(state.player(d.get("player", home.me))))
		&"charmed":
			_on(_pet(d), -6, PINK, 14, true)
		&"charm_broke":
			_on(state.mob(d.mob), -6, RED, 12, false)
		&"pet_summoned":
			_at(Vector2(d.x, d.y - 6.0), GREEN, 16, true)
		&"pet_died":
			if d.has("x"):
				_at(Vector2(d.x, d.y - 6.0), BONE, 12, false)
		&"pet_healed":
			_on(_pet(d), -6, state.player(d.player).ability(state.player(d.player).pose_ability).color, 10, true)
		&"detonated":
			_at(Vector2(d.x, d.y - 6.0), FIRE, 22, true, float(move(state.player(d.player), &"detonate").get("fx", 0.0)))
		&"explosion":
			_at(Vector2(d.x, d.y - 6.0), FIRE, 18, true)
		&"song_pulse":
			if d.power > 1.0 or str(d.song) in ["dmg", "heal"]:
				_on(state.player(d.player), -6, state.player(d.player).ability(d.ability).color, 14 if d.power > 1.0 else 5, true)


func _pet(d: Dictionary) -> PetModel:
	for q: PetModel in state.player(d.player).pets:
		if q.id == d.pet:
			return q
	return null


## A bolt's own time in the air, for what happens where it lands.
func _late(p: PlayerModel) -> float:
	var a := p.ability(p.pose_ability) if p else null
	return release(p, a) + 0.15 if a and is_bolt(a) else 0.0


func _cast(p: PlayerModel, d: Dictionary) -> void:
	var a := p.ability(d.ability)
	if a == null:
		return
	var k := a.kind.id
	var q := move(p, a.id)
	var wait := float(q.get("fx", 0.0))
	if ON_YOU.has(k) and not a.id in OWN:
		var f := state.player(int(d.get("friend", -1)))      # it lands on the friend you picked
		_on(f if f else p, -6, a.color, 3 if q.get("faint", 0) else ON_YOU[k], true, wait)
	elif ON_IT.has(k):
		var m := state.mob(int(d.target))
		var w: Array = ON_IT[k]
		_on(m, w[0], a.color, w[1], w[2], wait)
	elif k == &"cleave" and not a.melee and not a.id in [&"nova", &"bdraw"]:
		_on(p, -6, a.color, 14, false, wait)
	elif k == &"cleave" and a.melee and a.mana > 0.0:
		_on(p, -6, a.color, 14, false)
	elif k == &"trap":
		_on(p, 0, a.color, 8, false, wait)


func _on(who: Actor, up: float, c: Color, n: int, rising: bool, wait := 0.0) -> void:
	if who:
		_wait.append([wait, who, Vector2(0, up), c, n, rising, state.time, who.id])


func _at(map_spot: Vector2, c: Color, n: int, rising: bool, wait := 0.0) -> void:
	_wait.append([wait, null, map_spot + home.world.origin, c, n, rising, state.time, -1])


func tick(dt: float) -> void:
	for w: Array in _wait.duplicate():
		w[0] -= dt
		if w[0] <= 0.0:
			_wait.erase(w)
			home.specks.burst((home._drawn_at(w[1]) if w[1] else Vector2.ZERO) + w[2], w[3], w[4], w[5])
