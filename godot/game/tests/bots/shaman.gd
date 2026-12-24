extends "res://game/tests/bot.gd"
## js/sim.js BOTS.shaman: slow it, poison it, totem, then jab.


func prep() -> bool:
	if p.casting():
		return false
	if p.lvl >= 6 and p.buff(&"ward") <= 0.0 and can(&"ward"):
		use(&"ward")
		return false
	return true


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var fight := fighting_all()
	if fight.is_empty():
		if near(t, 75.0) and can(&"sicken"):
			use(&"sicken", t)
		return
	var on := AbilityKinds.nearest_first(on_me().filter(func(m: MobModel) -> bool: return m.stun <= 0.0), p.pos())
	var th: MobModel = on[0] if not on.is_empty() else null
	var d := th.dist_to(p) if th else 999.0
	if not knows(&"swarm"):
		if hp() < 0.35 and can(&"sheal"):
			stop()
			use(&"sheal")
		elif not dot(t, &"sicken") and can(&"sicken") and p.dist_to(t) <= 80.0:
			use(&"sicken", t)
		elif near(t, 14.0) and can(&"jab"):
			use(&"jab", t)
		return
	if hp() < 0.4:
		if d > 30.0 and can(&"sheal"):
			stop()
			use(&"sheal")
			return
		if th:
			kite(th)
	var in_reach := fight.filter(func(m: MobModel) -> bool: return m.dist_to(p) <= 80.0)
	for m: MobModel in in_reach.filter(func(x: MobModel) -> bool: return x.aslow <= 0.0).slice(0, 1):
		if can(&"drowsy"):
			use(&"drowsy", m)
			aim(t)
			return
	for id: StringName in [&"sicken", &"swarm"]:
		for m: MobModel in in_reach.filter(func(x: MobModel) -> bool: return not dot(x, id)).slice(0, 1):
			if can(id):
				use(id, m)
				aim(t)
				return
	if th and d < 30.0 + th.pad() and GroundEffects.circle_of(s, p.id).is_empty() and can(&"totem"):
		use(&"totem")
		return
	if mp() < 0.25 and hp() > 0.7 and can(&"canni"):
		use(&"canni")
		return
	if hp() >= 0.55 and on.size() <= 1:
		if near(t, 14.0) and can(&"jab"):
			use(&"jab", t)
		return
	if th and d < 34.0 + th.pad():
		kite(th)
	elif p.dist_to(t) > 75.0:
		near(t, 75.0)
	else:
		stop()
	if hp() < 0.7 and d > 40.0 and can(&"sheal"):
		stop()
		use(&"sheal")
