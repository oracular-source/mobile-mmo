extends "res://game/tests/bot.gd"
## js/sim.js BOTS.necro.


func prep() -> bool:
	if not p.pets.is_empty():
		return not p.casting()
	if not knows(&"raise"):
		return true
	if not p.casting() and can(&"raise"):
		use(&"raise")
	return false


func think(_forced: MobModel = null) -> void:
	if p.dead or p.casting() or p.lying:
		return
	var t := target()
	if t == null:
		return
	var on := on_me_near()
	var all := fighting_all()
	if all.is_empty():
		if near(t, 75.0):
			if can(&"plague"):
				use(&"plague", t)
			elif near(t, 55.0) and can(&"tap"):
				use(&"tap", t)
		return
	if not on.is_empty() and hp() < 0.45 and not p.pets.is_empty() and can(&"shroud"):
		stop()
		use(&"shroud")
		return
	if not on.is_empty() and p.buff(&"bones") <= 0.0 and can(&"bones"):
		use(&"bones")
		return
	if p.pets.is_empty():
		_alone(on[0] if not on.is_empty() else null)
		return
	if all.size() >= 2:
		var big := biggest(all)
		if big.fear <= 0.0 and can(&"dread") and p.dist_to(big) <= 80.0:
			use_on(&"dread", big, other_than(all, big, t))
			return
	for m in all:
		if not dot_full(m, &"plague") and p.dist_to(m) <= 80.0 and can(&"plague"):
			use_on(&"plague", m, t)
			return
	for m in on:
		if m.snare <= 0.0 and not dot_full(m, &"cdark") and p.dist_to(m) <= 80.0 and can(&"cdark"):
			use_on(&"cdark", m, t)
			return
	if knows(&"cdark") and not dot_full(t, &"cdark") and mp() > 0.5 and p.dist_to(t) <= 80.0 and can(&"cdark"):
		use(&"cdark", t)
		return
	if p.pets[0].hp < p.pets[0].maxhp / 2.0 and can(&"mendb"):
		stop()
		use(&"mendb")
		return
	if on.is_empty() and hp() >= 0.7:
		sit_down()
		return
	if can(&"tap") and near(t, 55.0):
		use(&"tap", t)


func _alone(th: MobModel) -> void:
	if not knows(&"raise"):
		var t := target()
		if not dot_full(t, &"plague") and can(&"plague") and p.dist_to(t) <= 80.0:
			use(&"plague", t)
		elif can(&"tap") and near(t, 55.0):
			use(&"tap", t)
		return
	if th and can(&"dread"):
		use(&"dread", th)
		return
	if th and th.snare <= 0.0 and p.dist_to(th) <= 80.0 and can(&"cdark"):
		use(&"cdark", th)
		return
	if (th == null or p.dist_to(th) > 50.0) and can(&"raise"):
		stop()
		use(&"raise")
		return
	if th and p.dist_to(th) < 30.0 + th.pad():
		kite(th)
	if th and can(&"tap") and p.dist_to(th) <= 60.0:
		use(&"tap", th)
