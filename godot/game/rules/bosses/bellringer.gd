extends MonkScript
## The Bellringer (Dungeon 1's bell foundry). world.js:613-628, 795-848.
## The Toll: he heaves the clapper up for 1.5 s, then one shockwave rolls out along the floor from him. Nothing happens
## until its line crosses you: close in you're stunned (longer the closer), further out slowed and hurt less the further you
## are. A pillar, a wall, the fallen bell or the bell mould between you and him takes it. Distances are on the floor's
## squashed circle (0.6 as tall as wide), so it hits exactly when the line you see reaches your feet.
##
## For the screen, on top of monk.gd's:
##   rings         the waves out now, each: x, y, t (seconds rolling; below 0 = not yet), life, last (his last toll),
##                 cut[RAYS] (how far the line runs in each direction round him before something heavy stops it, FREE = open),
##                 what[RAYS] (what stopped it), hits (key -> {x, y, r}: where it smashes into cover, once radius(t) >= r)
##   radius(t)     how far out the line is. The vanishing picture is 2.93 s; the kill counts 0.3 s before its end.
## Events: toll_rings {mob, ring} when a wave starts rolling, toll_meets {mob, player, how, cover} when it is settled for a
##   player (how: stun, slow, cover, slipped, far), player_stunned {player, secs}; the hit is spell_hurt and slowed.

const TOLL := {"first": 4.0, "every": 10.0, "dur": 1.5, "stunR": 36.0, "stunMax": 3.0, "stunMin": 1.0, "slowR": 150.0,
	"slow": 3.0, "slowMax": 0.5, "x": 1.2, "spd": 90.0, "minX": 0.25}
const SQUASH := 0.6
const RAYS := 256
const FREE := 1e9
const LAST_TOLL := 0.42              # world.js VANISH.toll: the clapper hits the floor this long into his vanishing
const LEAVE := 2.63                  # world.js vanishT: the wail and the vanishing (js/data/boss8.js), less 0.3
const MIRE_SLOW := 0.35              # prior.gd's: the toll knocks his hands back down (finale)

var rings: Array[Dictionary] = []


func _init() -> void:
	kind = &"toll"
	first = TOLL.first
	every = TOLL.every
	near_px = TOLL.slowR * 0.8
	finale_px = TOLL.slowR
	leave_secs = LEAVE
	cd = first


static func radius(t: float) -> float:
	return clampf(t * TOLL.spd, 0.0, TOLL.slowR)


static func floor_dist(a: Vector2, b: Vector2) -> float:
	return Vector2(b.x - a.x, (b.y - a.y) / SQUASH).length()


## The wave is made as he starts, since he won't move until it goes: what shelters whom is worked out a few directions a
## tick while the bar fills, so the slam itself costs a phone nothing.
func _begin(_s: GameState, m: MobModel, _v: Actor) -> void:
	cast = {"name": "Toll", "t": 0.0, "dur": TOLL.dur, "boss": true, "kind": kind, "ring": _ring(m, false)}


func _fight_tick(s: GameState, _m: MobModel, _v: Actor, _dt: float) -> void:
	if not cast.is_empty():
		_shade(s.map, cast.ring, ceili(RAYS * cast.t / TOLL.dur))


func _land(s: GameState, m: MobModel, c: Dictionary) -> void:
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.slow_t > 0.0 and is_equal_approx(p.slow_x, MIRE_SLOW):
			p.slow_t = 0.0
	_roll(s, m, c.ring, 0.0)


## A real one, only without the stun.
func _leaving(s: GameState, m: MobModel) -> void:
	_roll(s, m, _ring(m, true), LAST_TOLL)


static func _ring(m: MobModel, last: bool) -> Dictionary:
	var cut := PackedFloat32Array()
	cut.resize(RAYS)
	cut.fill(FREE)
	var what: Array[StringName] = []
	what.resize(RAYS)
	return {"x": m.x, "y": m.y, "t": 0.0, "t0": 0.0, "life": TOLL.slowR / TOLL.spd + 0.25, "last": last, "rung": false,
		"cut": cut, "what": what, "hits": {}, "ray": 0, "met": {}, "was": 0.0}


func _roll(s: GameState, m: MobModel, r: Dictionary, delay: float) -> void:
	r.t0 = s.time + delay
	r.t = -delay
	rings.append(r)
	s.add_timer(0.0, &"call", {"fn": _wave.bind(m, r)})


## world.js:836 tollWave, every tick until the wave is spent. On its own timer, not the monster's tick: it rolls on when
## he's stunned, and his last one when he's gone.
func _wave(s: GameState, m: MobModel, r: Dictionary) -> void:
	r.t = s.time - r.t0
	if r.t > r.life:
		rings.erase(r)
		return
	s.add_timer(0.0, &"call", {"fn": _wave.bind(m, r)})
	if r.t < 0.0:
		_shade(s.map, r, r.ray + 24)
		return
	_shade(s.map, r, RAYS)
	if not r.rung:
		r.rung = true
		s.events.emit(&"toll_rings", {"mob": m.id, "ring": r})
	var rad := radius(r.t)
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead or r.met.has(pid):
			continue
		var d := floor_dist(Vector2(r.x, r.y), p.pos())
		if d < r.was - 3.0:                          # inside the ring without its line crossing you (a blink)
			_meets(s, m, p, r, &"slipped")
		elif rad >= d or rad >= TOLL.slowR:
			_meets(s, m, p, r, &"far" if d > TOLL.slowR else &"cover" if cover(r, p.pos()) != &"" else &"hit", d)
	r.was = rad


func _meets(s: GameState, m: MobModel, p: PlayerModel, r: Dictionary, how: StringName, d := 0.0) -> void:
	r.met[p.id] = true
	var stuns: bool = d <= TOLL.stunR and not r.last
	if how == &"hit":
		how = &"stun" if stuns else &"slow"
	s.events.emit(&"toll_meets", {"mob": m.id, "player": p.id, "how": how, "cover": cover(r, p.pos()) if how == &"cover" else &""})
	var base := (m.def.damage + m.def.damage_per_level * m.lv) * float(TOLL.x)   # a returning one's are already softer (monk.gd)
	if how == &"stun":
		var secs: float = lerpf(TOLL.stunMax, TOLL.stunMin, d / TOLL.stunR)
		for t: Dictionary in p.tricks:               # the Bellringer's Band
			secs *= float(t.get("stun", 1.0))
		p.stun_t = secs
		if p.casting():
			p.cast = {}
			s.events.emit(&"interrupted", {"player": p.id})
		s.events.emit(&"player_stunned", {"player": p.id, "secs": secs})
		Bosses.spell_hit(s, m, p, base, "Toll")
	elif how == &"slow":
		var f := minf(1.0, 1.0 - (d - TOLL.stunR) / (TOLL.slowR - TOLL.stunR))
		Bosses.slow(s, p, 1.0 - TOLL.slowMax * f, TOLL.slow)
		Bosses.spell_hit(s, m, p, base * (TOLL.minX + (1.0 - TOLL.minX) * f), "Toll")


## What shelters someone standing here from this wave, "" if nothing.
static func cover(r: Dictionary, at: Vector2) -> StringName:
	var a := posmod(Rules.js_round(atan2((at.y - r.y) / SQUASH, at.x - r.x) / 6.283 * RAYS), RAYS)
	return r.what[a] if floor_dist(Vector2(r.x, r.y), at) > r.cut[a] else &""


## world.js:820 tollShade, up to this direction: walk the floor line out until something heavy stops it.
static func _shade(map: GameMap, r: Dictionary, upto: int) -> void:
	var cut: PackedFloat32Array = r.cut
	while r.ray < mini(RAYS, upto):
		var a: int = r.ray
		r.ray += 1
		var an := a / float(RAYS) * 6.283
		var step := Vector2(cos(an), sin(an) * SQUASH)
		for q in range(14, int(TOLL.slowR) + 7, 2):
			var x: float = r.x + step.x * q
			var y: float = r.y + step.y * q
			var w := map.heavy_at(x, y)
			if w == &"":
				continue
			cut[a] = q
			r.what[a] = w
			if w != &"wall":                         # the middle of the face it hits, for the dust
				var key := "%s %d %d" % [w, floori(x / 16.0), floori(y / 16.0)] if w == &"pillar" else String(w)
				var h: Dictionary = r.hits.get_or_add(key, {"n": 0, "x": 0.0, "y": 0.0, "r": FREE})
				h.n += 1
				h.x += (x - h.x) / h.n
				h.y += (y - h.y) / h.n
				h.r = minf(h.r, q)
			break
	r.cut = cut
