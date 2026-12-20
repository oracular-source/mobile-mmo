extends RefCounted
## The web sim's Warrior bot (js/sim.js BOTS.warrior and the B helpers), rule for rule, but it plays like a player
## does here: it reads the game state and sends intents to the Authority. It never changes the state itself.
## Decision order: docs/research/godot2/web_baseline_warrior.md (pull, close in, Last Stand bandage, stance, low-health
## bandage, taunt, out of reach, Hamstring, Bash, Cleave on 2+, Cleave a stunned target, Strike).
## Strike is the main attack: here that's auto-attack (its own swing clock), so rule 12 just keeps auto-attack on.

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


func live() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool: return not m.dead)


func fighting_all() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool: return not m.dead and m.state == &"chase")


func on_me() -> Array[MobModel]:
	return s.mobs.filter(func(m: MobModel) -> bool:
		return not m.dead and m.state == &"chase" and Combat.victim(s, m) == p and m.lost <= 0.0 and m.mez <= 0.0)


func hp() -> float:
	return p.hp / Rules.max_hp(p.cls, p.lvl)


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


func strike(t: MobModel) -> void:
	if Cast.shared_clock:                            # the web's way: no auto-attack, tap Strike when the GCD is free
		if can(&"strike"):
			use(&"strike", t)
		return
	if p.target_id != t.id:
		auth.submit(p.id, Intent.set_target(t.id))
	if not p.auto_attack:
		auth.submit(p.id, Intent.auto_attack(true))


## One decision a tick (sim.js:166-190). forced: a target the caller picked (the crossroads walk).
func think(forced: MobModel = null) -> void:
	if p.dead or p.casting():
		return
	var t := forced if forced else target()
	if t == null:
		return
	var pad := t.pad()
	if fighting_all().is_empty():
		var thr := _ab(&"throw")
		if thr and p.lvl >= thr.level:
			if near(t, 75.0) and can(&"throw"):
				use(&"throw", t)
			return
		if not near(t, 14.0):
			return
		if can(&"bash"):
			use(&"bash", t)
			return
		strike(t)
		return
	if t.state == &"chase" and p.dist_to(t) > 16.0 + pad and not (t.stun > 0.0):
		stop()
	else:
		near(t, 14.0)
	var hitting := on_me().filter(func(m: MobModel) -> bool: return p.dist_to(m) < 16.0 + m.pad() and not (m.stun > 0.0))
	if p.buff(&"laststand") > 0.0 and can(&"bandage"):
		stop()
		use(&"bandage")
		return
	var st := _ab(&"stance")
	if st and p.lvl >= st.level:
		var def_on := p.buff(&"stance") > 0.0
		var risky := hp() < 0.4 or on_me().size() >= 3
		if def_on != risky and (risky or hp() > 0.7) and can(&"stance"):
			use(&"stance")
			return
	if hp() < 0.35 and hitting.is_empty() and can(&"bandage"):
		stop()
		use(&"bandage")
		return
	for m in fighting_all():
		if Combat.victim(s, m) != p and m.mez <= 0.0 and p.dist_to(m) <= 38.0 and can(&"wtaunt"):
			use(&"wtaunt", m)
			auth.submit(p.id, Intent.set_target(t.id))
			return
	if p.dist_to(t) > 18.0 + pad:
		return
	if not (t.snare > 0.0) and t.hp / t.maxhp > 0.25 and can(&"ham"):
		use(&"ham", t)
		return
	if can(&"bash"):
		use(&"bash", t)
		return
	var close := live().filter(func(m: MobModel) -> bool: return p.dist_to(m) <= 24.0 + m.pad())
	if close.size() >= 2 and can(&"cleave"):
		use(&"cleave")
		return
	if t.stun > 0.0 and not (p.buff(&"stance") > 0.0) and can(&"cleave"):
		use(&"cleave")
		return
	strike(t)
