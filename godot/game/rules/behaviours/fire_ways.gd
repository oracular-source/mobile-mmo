class_name FireWays
extends RefCounted
## The chapel's burning things (js/world.js): rings of embers on the ground (Ember Brand under you, a great wisp's Fire
## Ring round itself), the ash wisps' blink, and Brother Tallow growing wisps between his hands.
## A ring lives in GameState.hazards = {x, y, r, t, dur, mob, x_dmg, name}: it burns whoever still stands in it when it's full.

const BRAND_FIRST := 5.0
const BRAND_EVERY := 9.0
const BRAND_NEAR := 120.0
const BURN_FIRST := 4.0
const BURN_EVERY := 8.0
const BURN_R := 34.0
const BIRTH_FIRST := 7.0
const BIRTH_EVERY := 14.0
const BIRTH_GROW := 0.9
const BIRTH_ALIVE := 2               # two at once and three a fight, in any group
const BIRTH_TOTAL := 3
const BIRTH_HP := 0.45
const BIRTH_LV := 12


class Brand:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, d: float, _spd: float, dt: float, _b: BehaviourDef) -> bool:
		if not m.casting.is_empty():
			return false
		m.mem.brand = float(m.mem.get("brand", BRAND_FIRST)) - dt
		if m.mem.brand <= 0.0 and d <= BRAND_NEAR and v is PlayerModel:
			m.mem.brand = BRAND_EVERY
			FireWays.ring(s, m, v.pos(), 20.0, 1.5, 1.5, "Ember Brand")
			m.play(&"brand", s.time, 0.48)
		return false


class FireRing:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, d: float, _spd: float, dt: float, _b: BehaviourDef) -> bool:
		m.mem.burn = float(m.mem.get("burn", BURN_FIRST)) - dt
		if m.mem.burn <= 0.0 and d <= BURN_R + 30.0 and v is PlayerModel:
			m.mem.burn = BURN_EVERY
			FireWays.ring(s, m, m.pos(), BURN_R, 1.6, 1.1, "Fire Ring")
			m.play(&"flare", s.time, 1.72)
		return false


## An ash wisp gutters out in a puff and flares up again a few steps from you, somewhere else. A root holds it.
class Blink:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, dt: float, _b: BehaviourDef) -> bool:
		if not m.mem.has("blink"):
			m.mem.blink = s.rng.rr(3, 5)
		m.mem.blink -= dt
		if m.mem.blink > 0.0 or m.root > 0.0:
			return false
		m.mem.blink = s.rng.rr(5, 7)
		var a0 := s.rng.next() * TAU
		for k in 8:
			var to := v.pos() + Vector2(cos(a0 + k * PI / 4.0) * 26.0, sin(a0 + k * PI / 4.0) * 20.0)
			if not s.map.blocked(to.x, to.y) and not s.map.blocked(to.x, to.y - 6.0):
				var from := m.pos()
				m.x = to.x
				m.y = to.y
				m.wp = {}
				s.events.emit(&"blinks", {"mob": m.id, "from": from, "to": to})
				break
		return false


## Brother Tallow stands still while a spark swells between his hands; then it drops beside him and joins in.
class Birth:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, dt: float, _b: BehaviourDef) -> bool:
		if m.mem.get("growing", 0.0) > 0.0:
			m.mem.growing -= dt
			if m.mem.growing > 0.0:
				return true
			_born(s, m, v)
			return false
		if not m.casting.is_empty():
			return false
		m.mem.birth = float(m.mem.get("birth", BIRTH_FIRST)) - dt
		if m.mem.birth > 0.0:
			return false
		m.mem.birth = BIRTH_EVERY
		var made: Array = m.mem.get("born", [])
		if made.size() >= BIRTH_TOTAL or made.filter(func(id: int) -> bool: return s.mob(id) != null and not s.mob(id).dead).size() >= BIRTH_ALIVE:
			return false
		m.mem.growing = BIRTH_GROW
		m.play(&"birth", s.time, BIRTH_GROW)
		s.events.emit(&"grows_wisp", {"mob": m.id})
		return true

	func _born(s: GameState, m: MobModel, v: Actor) -> void:
		var at := m.pos()
		for k in 8:
			var a := s.rng.next() * TAU
			var q := m.pos() + Vector2(cos(a) * s.rng.rr(16, 24), sin(a) * s.rng.rr(10, 16))
			if not s.map.blocked(q.x, q.y):
				at = q
				break
		var sp := SpawnPoint.new()
		sp.type = &"wisp"
		sp.x = at.x
		sp.y = at.y
		sp.group = m.sp.group
		sp.lv = Vector2i(BIRTH_LV, BIRTH_LV)
		sp.no_respawn = true
		var w := s.spawn(sp)
		w.no_loot = true
		w.maxhp = Rules.js_round(w.maxhp * BIRTH_HP)
		w.hp = w.maxhp
		w.state = &"chase"
		if v is PlayerModel:
			w.threat[v.id] = 1.0
		m.mem.get_or_add("born", []).append(w.id)
		s.events.emit(&"wisp_born", {"mob": m.id, "wisp": w.id})


static func ring(s: GameState, m: MobModel, at: Vector2, r: float, dur: float, x_dmg: float, label: String) -> void:
	s.hazards.append({"x": at.x, "y": at.y, "r": r, "t": 0.0, "dur": dur, "mob": m.id, "x_dmg": x_dmg, "name": label})
	s.events.emit(&"fire_ring", {"mob": m.id, "name": label, "at": at, "r": r, "dur": dur})


## js/world.js updateHazards. A ring whose maker fell first burns nobody.
static func tick(s: GameState, dt: float) -> void:
	for h: Dictionary in s.hazards.duplicate():
		h.t += dt
		if h.t < h.dur:
			continue
		s.hazards.erase(h)
		var m := s.mob(h.mob)
		s.events.emit(&"fire_flares", {"at": Vector2(h.x, h.y), "r": h.r})
		if m == null or m.dead:
			continue
		for pid: int in s.players:
			var p: PlayerModel = s.players[pid]
			if not p.dead and Vector2((p.x - h.x) / h.r, (p.y - h.y) / (h.r * 0.6)).length() <= 1.0:
				MobSpells.hit(s, m, p, (8.0 + 2.0 * m.lv) * float(h.x_dmg), h.name)


## Walking home, Tallow's wisps go out (js/world.js birthReset).
static func went_home(s: GameState, m: MobModel) -> void:
	for id: int in m.mem.get("born", []):
		var w := s.mob(id)
		if w and not w.dead:
			w.dead = true
			w.hp = 0.0
			w.set_pose(&"dead", s.time)
			s.add_timer(KillPayout.BODY_STAYS, &"remove_mob", {"mob": w.id})
