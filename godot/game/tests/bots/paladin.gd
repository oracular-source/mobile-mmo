extends "res://game/tests/bot.gd"
## js/sim.js BOTS.paladin.


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var pad := t.pad()
	if fighting_all().is_empty():
		if can(&"smiteu"):
			if near(t, 75.0):
				use(&"smiteu", t)
		elif can(&"taunt"):
			if near(t, 38.0):
				use(&"taunt", t)
		elif near(t, 14.0) and can(&"pstrike"):
			use(&"pstrike", t)
		return
	# Once Consecrate is down, stay inside it and let them come.
	var g := GroundEffects.circle_of(s, p.id)
	if not g.is_empty():
		if p.pos().distance_to(Vector2(g.x, g.y)) > g.r - 5.0:
			auth.submit(p.id, Intent.move_to(Vector2(g.x, g.y)))
		else:
			stop()
	elif t.state == &"chase" and p.dist_to(t) > 16.0 + pad and t.stun <= 0.0:
		stop()
	else:
		near(t, 14.0)
	var hitting := on_me().filter(func(m: MobModel) -> bool: return m.dist_to(p) < 16.0 + m.pad() and m.stun <= 0.0).size()
	if hp() < 0.2 and can(&"loh"):
		use(&"loh")
		return
	if hp() < (0.55 if hitting >= 2 else 0.35):
		if p.dist_to(t) <= 18.0 + pad and can(&"hbash"):
			use(&"hbash", t)
			return
		if can(&"pmend"):
			stop()
			use(&"pmend")
			return
	if can(&"smiteu") and p.dist_to(t) <= 80.0:
		use(&"smiteu", t)
		return
	if g.is_empty() and can(&"consec") and p.dist_to(t) < 40.0:
		stop()
		use(&"consec")
		return
	if near_me(24.0) >= 2 and can(&"dstrike"):
		use(&"dstrike")
		return
	if p.dist_to(t) > 18.0 + pad:
		return
	if can(&"hbash"):
		use(&"hbash", t)
	elif can(&"pstrike"):
		use(&"pstrike", t)
