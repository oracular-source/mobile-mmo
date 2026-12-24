extends RefCounted
## What every class's sim bot shares: the web sim's B helpers (js/sim.js), rule for rule, but played like a player does
## here: it reads the game state and sends intents to the Authority. It never changes the state itself.
## Each class's playbook is tests/bots/<class>.gd (the Warrior's is warrior_bot.gd): think() is one decision a tick.

var s: GameState
var auth: Authority
var p: PlayerModel


func _init(state: GameState, authority: Authority, player: PlayerModel) -> void:
	s = state
	auth = authority
	p = player


func _ab(id: StringName) -> AbilityDef:
	return p.ability(id)


## B.can: learned, off cooldown, its wait free (Cast's own gate, so the bot can't do what a player couldn't).
func can(id: StringName) -> bool:
	var a := _ab(id)
	return a != null and Cast.check(s, p, a) == &""


## B.ready: the same, but the wait may still be running.
func ready(id: StringName) -> bool:
	var a := _ab(id)
	return knows(id) and p.cds.get(id, 0.0) <= 0.0 and p.mp >= Rules.mana_cost(s.tuning, p.cls, a, p.lvl)


func knows(id: StringName) -> bool:
	var a := _ab(id)
	return a != null and p.lvl >= a.level


func use(id: StringName, t: MobModel = null) -> void:
	auth.submit(p.id, Intent.cast_ability(id, t.id if t else -1))


func stop() -> void:
	auth.submit(p.id, Intent.stop())


## B.near: walk toward it until within r (melee r gets the monster's size added). True once there.
func near(m: MobModel, r: float) -> bool:
	if r <= 20.0:
		r += m.pad()
	if p.dist_to(m) > r:
		auth.submit(p.id, Intent.move_to(m.pos()))
		return false
	stop()
	return true


func aim(t: MobModel) -> void:
	auth.submit(p.id, Intent.set_target(t.id))


## B.kite: back away from it, curving round the room so you don't end up in a corner; the first clear way of four.
func kite(m: MobModel) -> void:
	var away := (p.pos() - m.pos()).normalized() if p.pos() != m.pos() else Vector2.RIGHT
	var mid := Vector2(s.map.w_px, s.map.h_px) * 0.5
	var out := (p.pos() - mid).normalized()
	var along := Vector2(-out.y, out.x)
	if along.dot(away) < 0.0:
		along = -along
	var w := clampf((p.pos().distance_to(mid) - 50.0) / 70.0, 0.0, 1.0)
	var way := along
	for u: Vector2 in [(away * (1.0 - w) + along * w).normalized(), along, -along, away]:
		if _clear(u):
			way = u
			break
	auth.submit(p.id, Intent.move_to(p.pos() + way * 24.0))


func _clear(u: Vector2) -> bool:
	for k: float in [6.0, 12.0, 18.0, 24.0]:
		if s.map.blocked(p.x + u.x * k, p.y + u.y * k):
			return false
	return true


## B.stepOut: straight out to r from a spot.
func step_out(from: Vector2, r: float) -> void:
	var u := (p.pos() - from).normalized() if p.pos() != from else Vector2.RIGHT
	auth.submit(p.id, Intent.move_to(from + u * r))


## B.faceAway: a nudge away from it, so Blink goes there.
func face_away(m: MobModel) -> void:
	auth.submit(p.id, Intent.steer(p.pos() - m.pos()))
	stop()


## Before the pull: raise a pet, hide, set a trap. True once ready. (sim.js prep)
func prep() -> bool:
	return true


func dot(m: MobModel, id: StringName) -> bool:
	return m.dots.any(func(d: Dictionary) -> bool: return d.id == id)


## The same for a DoT that can stack: on only at full stacks, so it gets cast again as the fork says.
func dot_full(m: MobModel, id: StringName) -> bool:
	return m.dots.filter(func(d: Dictionary) -> bool: return d.id == id).size() >= int(_ab(id).params.get("stack", 1))


## Cast at one monster but keep fighting another.
func use_on(id: StringName, m: MobModel, back_to: MobModel) -> void:
	use(id, m)
	aim(back_to)


func sit_down() -> void:
	stop()
	auth.submit(p.id, Intent.sit(true))


## The healthiest one in a fight, and one that isn't it.
func biggest(list: Array[MobModel]) -> MobModel:
	var best := list[0]
	for m in list:
		if m.hp > best.hp:
			best = m
	return best


func other_than(list: Array[MobModel], m: MobModel, fallback: MobModel) -> MobModel:
	for o in list:
		if o != m:
			return o
	return fallback


func on_me_near() -> Array:
	return AbilityKinds.nearest_first(on_me(), p.pos())


## Walk in to melee, or stand and let it come.
func close_in(t: MobModel) -> void:
	if t.state == &"chase" and p.dist_to(t) > 16.0 + t.pad() and t.stun <= 0.0 and t.fear <= 0.0 and t.mez <= 0.0:
		stop()
	else:
		near(t, 14.0)


func mp() -> float:
	return p.mp / p.max_mp() if p.cls.has_mana else 1.0


## Who is on you and free to hit, nearest first.
func free_on_me() -> Array:
	return AbilityKinds.nearest_first(on_me().filter(func(m: MobModel) -> bool: return m.root <= 0.0 and m.stun <= 0.0), p.pos())


func near_me(r: float) -> int:
	return s.mobs_within(p.pos(), r, true).size()


func live() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool: return not m.dead)


func fighting_all() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool: return not m.dead and m.state == &"chase")


func on_me() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool:
		return not m.dead and m.state == &"chase" and Combat.victim(s, m) == p and m.lost <= 0.0 and m.mez <= 0.0 and m.fear <= 0.0)


func hp() -> float:
	return p.hp / p.max_hp()


## B.target: the current target if alive, else the first monster chasing, else the nearest.
func target() -> MobModel:
	var t := s.mob(p.target_id)
	if t and not t.dead:
		return t
	var f := fighting_all()
	if not f.is_empty():
		return f[0]
	var best: MobModel = null
	var bd := 999.0
	for m in live():
		if m.dist_to(p) < bd:
			bd = m.dist_to(p)
			best = m
	return best


func think(_forced: MobModel = null) -> void:
	pass
