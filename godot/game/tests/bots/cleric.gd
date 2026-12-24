extends "res://game/tests/bot.gd"
## js/sim.js BOTS.cleric.


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var pad := t.pad()
	var fight := fighting_all()
	var on := on_me()
	if fight.is_empty():
		if p.lvl >= 3 and _ab(&"hlight").targeted:
			if near(t, 75.0) and can(&"hlight"):
				use(&"hlight", t)
		elif near(t, 14.0) and can(&"smite"):
			use(&"smite", t)
		return
	if t.state == &"chase" and p.dist_to(t) > 16.0 + pad and t.stun <= 0.0:
		stop()
	else:
		near(t, 14.0)
	if can(&"aura") and hp() < 0.2:
		use(&"aura")
		return
	if p.buff(&"aura") > 0.0:
		_heal()
		return
	if hp() < (0.6 if on.size() >= 2 else 0.35) and _heal():
		return
	if not on.is_empty() and not p.hot(&"renew") and can(&"renew"):
		use(&"renew")
		return
	if fight.size() >= 2 and can(&"turn"):           # two on you, one undead: send it running, fight the other
		for u in fight:
			if u.def.undead and u.fear <= 0.0 and u != t and p.dist_to(u) <= 80.0:
				use_on(&"turn", u, t)
				return
	# Against undead: heal on cooldown, every heal also burns them.
	if hp() < 0.95 and mp() > 0.25 and fight.any(func(m: MobModel) -> bool: return m.def.undead and m.dist_to(p) <= 40.0) and can(&"mheal"):
		stop()
		use(&"mheal")
		return
	if p.dist_to(t) > 18.0 + pad:
		return
	if can(&"daze"):
		use(&"daze", t)
	elif can(&"smite"):
		use(&"smite", t)


func _heal() -> bool:
	for id: StringName in [&"gheal", &"mheal"]:
		if can(id):
			stop()
			use(id)
			return true
	return false
