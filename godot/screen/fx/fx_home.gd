class_name FxHome
extends Node
## Where every effect lives: hits, thrown things, dust, what buffs look like, and the small life of the area (life/). Hears
## GameState.events and reads the state; changes nothing. What there is to show is listed in fx_kinds.gd; what spells look like
## is in spells/ (one SpellLook per family, spells/spell_look.gd).
##
## Cheap on phones: everything is drawn from one picture (fx_sheet.gd) into a few layers, so all of it is four draw calls at
## most, however much is going on: on the ground, over everyone, light, over the darkness. Things that must stand among the
## characters (a blade over the enemy in front of you, wading, animals) are SortBits. Effects come from a pool.

const VIEW_PAD := 48.0            # px past the screen's edge that still count as in view
const POISON := Color("#6aa84f")
const PALE := Color("#e6dcff")
const GOLD := Color("#ffd27a")
const GOAL := Color("#c9a227")
const PILLARS := {&"purple": [Color("#b57bff"), 5.0], &"named": [Color("#ff9de2"), 4.0], &"rare": [Color("#5fa8ff"), 3.0], &"orb": [Color("#7fe0d8"), 2.2]}   # best first
const POOL := 24
const GIFTS := {&"stone": [&"orb", 14], &"ring": [&"common", 10]}   # the sparkle: colour, how many

var state: GameState
var actors: Node
var me := -1
var world: WorldView
var life := WorldLife.new()
var noise: Callable               # (what, map spot): the sound layer hears the small life here
var lights := DarkLights.new()
var specks := Specks.new()
var sparks := Specks.new(true)
var time := 0.0                   # seconds this has run: every loop's clock
var _shake := Vector2.ZERO        # px, seconds left
var view := Rect2()               # what is on screen, ground px
var stone: Fx                     # the stone just thrown (spells/thrown_looks.gd): the hit of the same tick sizes it
var _swings := {}                 # player id -> {at: when his move began, hit: monster ids it has struck}
var _told := {}                   # the last hit heard, and how long its number waits
var _told_wait := 0.0
var _kinds := FxKinds.kinds()
var _casts := FxKinds.casts()
var _buffs := FxKinds.buffs()
var _marks := FxKinds.marks()
var _live: Array[Fx] = []
var _pool: Array[Fx] = []
var _layers: Array[Layer] = []    # floor, over, lit
var _blades: Array[SortBit] = []
var _blade := {}                  # SortBit -> [BladeSet, picture, where he stands]
var _wading := Wading.new()
var _phantasm := Phantasm.new()
var _looks := {}                  # monster id -> its BossLook (bosses/); -1 = this area's rooms
var _spells: Array[SpellLook] = SpellLook.all()
var _lives := {}                  # area id -> its WorldLife, kept as long as slice.gd keeps the area


## One draw call's worth of effects.
class Layer:
	extends Node2D
	var home: FxHome
	var id := 0
	var busy := false             # drew something last time

	func _draw() -> void:
		home._draw_layer(self)


func setup(s: GameState, a: Node, player_id: int) -> void:
	state = s
	actors = a
	me = player_id
	FxSheet.of("stone")           # loads the sheet
	for i in POOL:
		_pool.append(Fx.new())
	for id: int in [FxKind.FLOOR, FxKind.OVER, FxKind.LIT, FxKind.GLOW]:
		var l := Layer.new()
		if id == FxKind.GLOW:
			l.material = CanvasItemMaterial.new()
			l.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		l.home = self
		l.id = id
		_layers.append(l)
	_wading.home = self
	_phantasm.home = self
	for q in _spells:
		q.home = self
		q.state = s
	s.events.listen(_heard)


func _exit_tree() -> void:
	for n: Node in _layers + [lights]:
		if is_instance_valid(n) and n.get_parent() == null:
			n.free()


## A new area is on screen: the layers move into it, what was playing stops, its animals come with it.
func new_area(w: WorldView) -> void:
	for f in _live:
		_pool.append(f)
	_live.clear()
	stone = null
	_swings.clear()
	specks.n = 0
	sparks.n = 0
	for b in _blades:
		b.queue_free()
	_blades.clear()
	_blade.clear()
	_wading.new_area()
	_phantasm.new_area()
	life.leave()
	for l: BossLook in _looks.values():
		l.leave()
	_looks.clear()
	world = w
	_put(_layers[0], 1)                                        # just over the ground picture
	_put(_layers[1], world.sorted.get_index() + 1)             # over everyone, before the darkness
	_put(lights, world.light.get_index() + 1)
	_put(_layers[3], world.overlay.get_index())
	_put(_layers[2], world.overlay.get_index())
	for q in _spells:
		q.new_area()
	for id: String in _lives.keys():
		if not is_instance_valid(_lives[id].world):
			_lives.erase(id)
	if not _lives.has(w.area_id) or _lives[w.area_id].world != w:
		_lives[w.area_id] = new_life()
		_lives[w.area_id].build(w, state.map, sparks)
	life = _lives[w.area_id]
	lights.new_area(w.light, life.night)
	if BossLooks.AREAS.has(w.area_id):
		_looks[-2] = BossLooks.make(BossLooks.AREAS[w.area_id], self, null)
	if state.rooms and BossLooks.ROOMS != "":
		_looks[-1] = BossLooks.make(BossLooks.ROOMS, self, null)


func new_life() -> WorldLife:
	var l := WorldLife.new()
	l.state = state
	l.noise = noise
	return l


## The small life of an area made ready ahead of time (ahead.gd).
func keep(id: String, l: WorldLife) -> void:
	if l:
		_lives[id] = l


func _put(n: Node, i: int) -> void:
	if n.get_parent():
		n.get_parent().remove_child(n)
	world.add_child(n)
	world.move_child(n, i)


# ---------- What happened ----------

func _heard(kind: StringName, d: Dictionary) -> void:
	if world == null:
		return
	_boss_looks()
	for l: BossLook in _looks.values():
		l.heard(kind, d)
	for q in _spells:
		q.heard(kind, d)
	match kind:
		&"cast":
			var p := state.player(d.player)
			var a := p.ability(d.ability)
			if a and _casts.has(a.id):
				_casts[a.id].call(self, p, actors.view(p.id), a, state.mob(d.target))
		&"hit":
			if d.kind == &"direct":
				_hit(d)
		&"snared":
			var m := state.mob(d.mob)
			if m:
				specks.burst(spot(m), _snare_colour(m), 8)
		&"last_stand":
			specks.burst(spot(state.player(d.player)) + Vector2(0, -8), GOLD, 18, true)
		&"service":
			_shopped(d)
		&"level_up":
			var f := play(&"cheer", 0.0, 2.1)
			f.who = state.player(d.player)
		&"tut_gift":                                           # the wizard hands you something (js/tutorial.js)
			if d.player == me and GIFTS.has(d.what):
				specks.burst(spot(state.player(me)) + Vector2(0, -12), UiTheme.rarity_color(GIFTS[d.what][0]), GIFTS[d.what][1], true)
		&"died":
			var p := state.player(d.player)
			var f := play(&"thud", -0.32, 0.1)                 # as his body lands (hero.json dead, beats 0-2)
			f.at = spot(p)
			f.flip = p.dir < 0
		&"mob_killed":
			if d.player == me:
				_good_drop(d)
		&"mounted":
			_poof(state.player(d.player))
		&"dismounted":
			if d.why != &"dead":
				_poof(state.player(d.player))
		&"horse_changed":
			if d.what == &"coat" and state.player(d.player).riding:
				_poof(state.player(d.player))


## A horse comes, goes or changes colour in a cloud that covers it.
func _poof(p: PlayerModel) -> void:
	var sheet := HorsePics.of("poof")
	var f := play(&"poof", 0.0, sheet.life)
	f.sheet = sheet
	f.at = _drawn_at(p)


## The orb's light as an enchant lands (more of it at +3 and +5) or an orb is made, sparks off the smith's anvil (js/ui.js).
func _shopped(d: Dictionary) -> void:
	var at := spot(state.player(d.player)) + Vector2(0, -10)
	var smith := Folk.here(state, &"smith")
	match d.act:
		&"enchant":
			specks.burst(at, PILLARS[&"orb"][0], 30 if d.e >= 5 else 22 if d.e >= 3 else 16, true)
		&"move_enchant":
			specks.burst(at, PILLARS[&"orb"][0], 14, true)
		&"make_orb":
			specks.burst(at, PILLARS[&"orb"][0], 12, true)
		&"smelt", &"smelt_all":
			if smith:
				specks.burst(smith.pos() + world.origin + Vector2(6, -6), Color("#ffb347"), 10, true)
				specks.burst(smith.pos() + world.origin + Vector2(6, -6), Color("#ffe08a"), 6, true)


func _snare_colour(m: MobModel) -> Color:
	for id: int in state.players:                                  # whoever's move did it, this same tick
		var p: PlayerModel = state.players[id]
		if p.pose_at == state.time and p.target_id == m.id and p.ability(p.pose_ability):
			return p.ability(p.pose_ability).color
	return FxKinds.TEAL


## Your blow lands (js/anim.js swingHit): the mark of your weapon, sized by the hit next to your normal one; a crit is one
## size up. It waits for the picture: the rules hit the moment you tap, but his arm needs a wind-up and an arrow must fly.
## A move of several blows (Stab, Flurry) marks each as it lands. Your number waits just as long (number_wait).
func _hit(d: Dictionary) -> void:
	_told = d
	_told_wait = 0.0
	var p := state.player(d.player)
	var m := state.mob(d.mob)
	var a := p.ability(p.pose_ability) if p else null
	var v: ActorView = actors.view(p.id) if p else null
	if a == null or m == null or v == null:
		return
	var tier := _size(p, m, d.dmg, d.crit)
	if stone and stone.who == m and stone.by == v and stone.t <= 0.0:
		stone.tier = tier
		stone.life = stone.fly + FxSheet.of("chips_%d_r" % tier).life
		stone = null
		return
	if not a.melee or not a.targeted and a.kind.id != &"cleave":   # a hop or a trap is no swing
		return
	if not _swings.has(p.id) or _swings[p.id].at != p.pose_at:
		_swings[p.id] = {"at": p.pose_at, "hit": []}
	var hit: Array = _swings[p.id].hit                             # whom this swing has struck so far
	var late := state.time - p.pose_at
	if late > 0.0:                                                 # only the later blows of the same move
		var beat: Array = a.params.get("beat", [])
		if hit.size() >= beat.size() or late > beat[-1] + 0.05 or d.label != a.display_name:
			return
	var n := hit.count(m.id)
	hit.append(m.id)
	var weapon := _weapon(p, v, a, n)
	if weapon == "":
		return
	var flies := _flies(&"hit", d)
	var at := v.lands_at()
	_told_wait = flies if flies >= 0.0 else maxf(0.0, (float(at[n]) if n < at.size() else float(at[0]) + n * 0.07) - late)
	var way := (m.pos() - p.pos()).normalized()
	var name := weapon
	match weapon:
		"fist": name = "%s_%d_%d" % [weapon, tier, randi() % 2]
		"sword", "dagger": name = "%s_%d_%s" % [weapon, tier, "l" if way.x < 0.0 else "r"]
		"bow": name = "%s_%d_%d" % [weapon, tier, posmod(roundi(way.angle() / (PI / 4.0)), 8)]
		_: name = "%s_%d" % [weapon, tier]
	var sheet := FxSheet.of("hit_" + name) if FxSheet.info.sheets.has("hit_" + name) else null
	if sheet == null:                                              # a staff or scepter has no mark of its own
		return
	var f := play(&"hit", -_told_wait, sheet.life)
	f.sheet = sheet
	f.who = m
	f.n = 1 if weapon == "fist" and tier == 2 else 0
	# Fists and mace heads land on the near side, cuts and stabs mid-body.
	var near := 1.0 if weapon in ["fist", "mace", "rapier"] else 0.5 if weapon == "dagger" else 0.0
	f.off = Vector2(-way.x * maxf(0.0, half_width(m) - 3.0) * near, -FxSheet.r(body_height(m) * 0.5))


## js/anim.js swingKind: what leaves the mark; "" = none (a thrown stone cracks by itself). n: blows on this one before it.
func _weapon(p: PlayerModel, v: ActorView, a: AbilityDef, n: int) -> String:
	var held := v.holds("w")
	if a.params.has("shot"):
		return "bow" if held else ""
	if a.params.has("bow") and not held or a.id == &"throw":
		return ""
	if a.beam_color.a > 0.0:                                       # the knife, and Ensnaring Shot
		return "dagger"
	if n > 0 and a.params.has("swap2"):                            # Stab's second blow is the other hand
		return "dagger" if v.holds("o") else "fist"
	return String(FxSheet.info.weapon.get(String(p.cls.id), "fist")) if held else "fist"


## 0 a normal hit, 1 big (45% over your main attack's average), 2 biggest (2.4 times it).
func _size(p: PlayerModel, m: MobModel, dmg: float, crit: bool) -> int:
	var main := p.main_attack()
	var x := 1.0 + p.stat(&"strength") * Rules.MELEE_PER_STR if main.melee else 1.0 + p.stat(&"intelligence") * Rules.SPELL_PER_INT
	var usual := Rules.ab_val(main, &"damage", p.lvl) * x * (1.0 - m.def.armor)
	var k := dmg / usual if usual > 0.0 else 1.0
	return mini(2, (2 if k >= 2.4 else 1 if k >= 1.45 else 0) + (1 if crit else 0))


## A column of light for the best thing it dropped (js/combat.js lootPillar).
func _good_drop(d: Dictionary) -> void:
	var m := state.mob(d.mob)
	if m:
		pillar(d.get("items", []), spot(m))


func pillar(items: Array, at: Vector2) -> void:
	var best := &""
	for id: StringName in items:
		var it := Bags.item(id)
		if it and PILLARS.has(it.rarity) and (best == &"" or PILLARS.keys().find(it.rarity) < PILLARS.keys().find(best)):
			best = it.rarity
	if best == &"":
		return
	var f := play(&"pillar", 0.0, PILLARS[best][1])
	f.at = at
	f.col = PILLARS[best][0]
	specks.burst(f.at + Vector2(0, -6), f.col, 14, true)


# ---------- Starting one ----------

## Starts an effect. at: seconds in (negative = wait that long first). The caller fills in the rest.
func play(kind: StringName, at: float, life_s: float) -> Fx:
	var f: Fx = _pool.pop_back() if not _pool.is_empty() else Fx.new()
	f.kind = _kinds[kind]
	f.t = at
	f.life = life_s
	f.at = Vector2.ZERO
	f.off = Vector2.ZERO
	f.who = null
	f.by = null
	f.fly = 0.0
	f.tier = 0
	f.flip = false
	f.n = 0
	f.sheet = null
	_live.append(f)
	return f


## How much later than the tap your number for this hit (or miss, or heal) should show: when what you sent arrives.
## -1 = nothing to wait for (pops.gd, which hears each event after this).
func number_wait(kind: StringName, d: Dictionary) -> float:
	var w := _flies(kind, d)
	return _told_wait if w < 0.0 and is_same(d, _told) else w


func _flies(kind: StringName, d: Dictionary) -> float:
	for q in _spells:
		var w := q.number_wait(kind, d)
		if w >= 0.0:
			return w
	return -1.0


## Where someone stands, in ground-picture pixels.
func spot(a: Actor) -> Vector2:
	return a.pos() + world.origin


## Half its body's width and its height, as the web game measures them for hit marks.
func half_width(m: Actor) -> float:
	var v: ActorView = actors.view(m.id)
	return minf(10.0, floorf((v.width() if v else 12.0) / 2.0))


func body_height(m: Actor) -> float:
	var v: ActorView = actors.view(m.id)
	return minf(22.0, v.side_height() if v else 14.0)


# ---------- Every frame ----------

## js/fx.js shake: a boss's big moment rattles the view up to `px` game pixels, for `secs`.
func shake(px: float, secs: float) -> void:
	_shake = Vector2(px if _shake.y <= 0.0 else maxf(px, _shake.x), maxf(secs, _shake.y))


## How far off the view is this frame, whole game pixels (slice.gd adds it to the camera).
func shaken(dt: float) -> Vector2:
	if _shake.y <= 0.0:
		return Vector2.ZERO
	var k := _shake.x * minf(1.0, _shake.y / 0.25)
	_shake.y -= dt
	return Vector2(randf_range(-k, k), randf_range(-k, k)).round()


func tick(dt: float) -> void:
	if world == null:
		return
	time += dt
	view = (get_viewport().canvas_transform.affine_inverse() * get_viewport().get_visible_rect()).grow(VIEW_PAD)
	specks.tick(dt)
	sparks.tick(dt)
	var i := 0
	while i < _live.size():
		var f := _live[i]
		f.t += dt
		if f.t >= f.life:
			if f == stone:
				stone = null
			_live[i] = _live[-1]
			_live.pop_back()
			_pool.append(f)
			continue
		if f.who:
			f.at = _drawn_at(f.who)
		f.kind.tick(f, self)
		i += 1
	for q in _spells:                      # before the lights are gathered (_people)
		q.tick(dt)
	_boss_looks()
	_people()
	for id: int in _looks.keys():
		var bl: BossLook = _looks[id]
		bl.tick(dt)
		if bl.gone and bl.done():
			bl.leave()
			_looks.erase(id)
	var p := state.player(me)
	if p:                                  # none for a moment while you switch class
		life.tick(dt, time, view, _drawn_at(p), not p.dead)
	for l in _layers:
		var now := _busy(l.id)
		if now or l.busy:
			l.queue_redraw()
		l.busy = now


## A look for every boss there is; one whose boss has left plays on until it is done.
func _boss_looks() -> void:
	for l: BossLook in _looks.values():
		l.gone = l.m != null and not state.mobs.has(l.m)
	for m in state.mobs:
		if m.boss and not _looks.has(m.id) and BossLooks.LOOKS.has(m.type):
			_looks[m.id] = BossLooks.make(BossLooks.LOOKS[m.type], self, m)
		elif BossLooks.PLAIN.has(m.type) and not _looks.has(m.id):
			_looks[m.id] = BossLooks.make(BossLooks.PLAIN[m.type], self, m)
		if _looks.has(m.id):
			var v: ActorView = actors.view(m.id)
			if v:
				v.boss_look = _looks[m.id]


func _drawn_at(a: Actor) -> Vector2:
	var v: ActorView = actors.view(a.id)
	return v.position if v else spot(a)


## Blades over enemies, wading, poison specks, a rare's glimmer, lights that move.
func _people() -> void:
	for b in _blades:
		b.visible = false
	var n := 0
	for id: int in state.players:
		var p: PlayerModel = state.players[id]
		var v: ActorView = actors.view(id)
		if v:
			_wading.show(p, v)
			_phantasm.show(p, v)
			n = _blade_over(p, v, n)
	lights.begin()
	var often := minf(1.0, get_process_delta_time() * 60.0)          # the web game's chances are per 1/60 s
	for m in state.mobs:
		if m.dead:
			continue
		var v: ActorView = actors.view(m.id)
		if v == null or not view.has_point(v.position):
			continue
		if v.visible and (v.boss_look == null or v.boss_look.wades):   # nor one still taking shape (the finale)
			_wading.show(m, v)
		else:
			_wading.dry(m.id)
		if not m.dots.is_empty() and randf() < 0.25 * often:
			specks.add(v.position.x + randf_range(-4, 4), v.position.y - randf_range(4, 12), 0, -10, 0.5, POISON)
		if m.def.rank == MonsterDef.Rank.RARE:
			lights.add(v.position + Vector2(0, -6), 30, 0, 34)
			if randf() < 0.12 * often:
				specks.add(v.position.x + (randf() - 0.5) * v.width(), v.position.y - randf() * v.side_height(), 0, -8, 0.7, PALE)
		if m.def.params.has("glow"):
			lights.add(v.position + Vector2(-8 if m.dir < 0 else 8, -8), float(m.def.params.glow), 46, 0)
		elif m.def.params.has("float"):
			lights.add(v.position + Vector2(0, -10), 26, 26, 0)
	for l: BossLook in _looks.values():
		l.lights(lights)
	for q in _spells:
		q.lights(lights)
	lights.finish()


## js/render.js p8Blades: from the strike on, his weapon is drawn again just in front of the target, if that stands south of him.
func _blade_over(p: PlayerModel, v: ActorView, n: int) -> int:
	if v.act == "" or v.act_beat <= 0:
		return n
	var m := state.mob(p.target_id)
	var b := BladeSet.of(p.cls.id)
	if m == null or m.dead or b == null or m.y <= p.y or m.y - p.y > 40.0 or absf(m.x - p.x) > 40.0:
		return n
	var move := b.move(v.act, v.held("w"), v.held("o"))
	if move.is_empty():
		return n
	var pic: Variant = move[v.act_view][v.act_beat]
	if not pic is Array:
		return n
	if n >= _blades.size():
		var nb := SortBit.new()
		nb.picture = _draw_blade
		world.sorted.add_child(nb)
		_blades.append(nb)
	var bit := _blades[n]
	var feet := maxf(_drawn_at(m).y, v.position.y) + 0.1
	_blade[bit] = [b, pic, v.position.y - feet]
	bit.look = -1                     # he may have moved against it: always drawn again (a few frames a swing)
	bit.place(v.position, feet, 0)
	return n + 1


func _draw_blade(on: SortBit) -> void:
	var b: Array = _blade[on]
	b[0].draw(on, Vector2(0, b[2]), b[1])


func _busy(layer: int) -> bool:
	if layer == FxKind.OVER and specks.n > 0 or layer == FxKind.LIT and sparks.n > 0 or life.busy(layer):
		return true
	for f in _live:
		if f.t >= 0.0 and f.kind.layers & layer:
			return true
	for l: BossLook in _looks.values():
		if l.busy(layer):
			return true
	for q in _spells:
		if q.busy(layer):
			return true
	if layer == FxKind.FLOOR:
		return state.player(me).has_goal()
	if layer == FxKind.OVER:
		for id: int in state.players:
			for b: StringName in _buffs:
				if state.players[id].buff(b) > 0.0:
					return true
			for q: PetModel in state.players[id].pets:
				if q.is_charm():
					return true
		for m in state.mobs:
			if m.snare > 0.0 or m.root > 0.0:
				return true
	return false


func _draw_layer(on: Layer) -> void:
	life.draw(on, on.id)
	match on.id:
		FxKind.FLOOR:
			var p := state.player(me)
			if p.has_goal():                                       # where you tapped to walk
				var g := FxSheet.rv(p.goal + world.origin)
				for q: Vector2 in [Vector2(-2, 0), Vector2(2, 0), Vector2(0, -1), Vector2(0, 1)]:
					FxSheet.px(on, g.x + q.x, g.y + q.y, 1, 1, GOAL)
		FxKind.OVER:
			for id: int in state.players:
				var p: PlayerModel = state.players[id]
				for b: StringName in _buffs:
					if p.buff(b) > 0.0 and not p.dead:
						_buffs[b].call(on, _drawn_at(p), time)
				for q: PetModel in p.pets:
					if q.is_charm() and view.has_point(spot(q)):
						FxKinds.heart(on, FxSheet.rv(_drawn_at(q)) - Vector2(0, actors.view(q.id).side_height() + 3.0), time)
			for m in state.mobs:
				if not m.dead and view.has_point(spot(m)):
					for k: Array in _marks:
						if k[0].call(m):
							k[1].call(on, _drawn_at(m), time)
			specks.draw(on)
		FxKind.LIT:
			sparks.draw(on)
	for f in _live:
		if f.t >= 0.0 and f.kind.layers & on.id:
			f.kind.draw(f, on, on.id)
	for q in _spells:
		if q.busy(on.id):
			q.draw(on, on.id)
	for l: BossLook in _looks.values():
		if l.busy(on.id):
			l.draw(on, on.id)


## Everything to show once at load, so the first hit doesn't make the phone stop to get it ready (warmup.gd).
func warm() -> Array[Texture2D]:
	var out: Array[Texture2D] = [DarkLights._stamp, SpellLook.stamps()]
	out.append_array(FxSheet.warm())
	for id: int in state.players:
		BladeSet.of(state.players[id].cls.id)
	out.append_array(BladeSet.warm())
	if HorsePics.tex:
		out.append(HorsePics.tex)
	for l: BossLook in _looks.values():        # this area's bosses
		out.append_array((l.get_script() as GDScript).call(&"warm"))
	return out
