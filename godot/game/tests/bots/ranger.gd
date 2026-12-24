extends "res://game/tests/bot.gd"
## js/sim.js BOTS.ranger: shoots on the move and drags them over a trap.


func prep() -> bool:
	if p.lvl >= 3 and knows(&"trap") and _traps() == 0:
		if can(&"trap"):
			use(&"trap")
		return false
	return true


func _traps() -> int:
	return s.grounds.filter(func(g: Dictionary) -> bool: return g.shape == &"trap").size()


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var fight := fighting_all()
	if fight.is_empty():
		if near(t, 75.0):
			if can(&"mark"):
				use(&"mark", t)
			elif can(&"shoot"):
				use(&"shoot", t)
		return
	var on := AbilityKinds.nearest_first(on_me().filter(func(m: MobModel) -> bool: return m.stun <= 0.0), p.pos())
	var th: MobModel = on[0] if not on.is_empty() else null
	var d := th.dist_to(p) if th else 999.0
	if th and d < 34.0 + th.pad():
		kite(th)
	elif p.dist_to(t) > 75.0:
		near(t, 75.0)
	else:
		stop()
	if hp() < 0.35:
		if th and d < 18.0 + th.pad() and can(&"disengage"):
			use(&"disengage")
			return
		if d > 30.0 and can(&"salve"):
			stop()
			use(&"salve")
			return
	if th and d < 14.0 + th.pad() and can(&"disengage"):
		use(&"disengage")
		return
	if t.mark <= 0.0 and can(&"mark") and p.dist_to(t) <= 80.0:
		use(&"mark", t)
		return
	if th and th.snare <= 0.0 and can(&"ensnare"):
		use(&"ensnare", th)
		return
	if fight.size() >= 2 and can(&"volley") and p.dist_to(t) <= 80.0:
		use(&"volley", t)
		return
	if can(&"rapid"):
		use(&"rapid")
		return
	if th and d < 40.0 and _traps() == 0 and can(&"trap"):
		use(&"trap")
		return
	if can(&"shoot") and p.dist_to(t) <= 80.0:
		use(&"shoot", t)
