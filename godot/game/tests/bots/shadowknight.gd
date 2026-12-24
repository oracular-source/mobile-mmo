extends "res://game/tests/bot.gd"
## js/sim.js BOTS.shadowknight.


func prep() -> bool:
	if p.casting():
		return false
	if p.lvl >= 4 and p.pets.is_empty():
		if can(&"minion"):
			use(&"minion")
		return false
	return true


func think(_forced: MobModel = null) -> void:
	if p.dead or p.casting():
		return
	var t := target()
	if t == null:
		return
	var all := fighting_all()
	if all.is_empty():
		if can(&"disease"):
			if near(t, 75.0):
				use(&"disease", t)
		elif near(t, 14.0) and can(&"sstrike"):
			use(&"sstrike", t)
		return
	close_in(t)
	if can(&"bdraw"):
		var n := near_me(_ab(&"bdraw").radius)
		if n > 0 and (hp() < 0.3 or (hp() < 0.4 and n >= 2)):
			use(&"bdraw")
			return
	if all.size() >= 3:
		var big := biggest(all)
		if big.fear <= 0.0 and can(&"terror"):
			use_on(&"terror", big, other_than(all, big, t))
			return
	if t.hp / t.maxhp > 0.5 and hp() > 0.5 and can(&"harm") and p.dist_to(t) <= 30.0:
		use(&"harm", t)
		return
	if hp() < 0.7 and can(&"siphon") and p.dist_to(t) <= 60.0:
		use(&"siphon", t)
		return
	if not dot_full(t, &"disease") and can(&"disease"):
		use(&"disease", t)
		return
	if near_me(24.0) >= 2 and can(&"dcleave"):
		use(&"dcleave")
		return
	if p.dist_to(t) <= 18.0 + t.pad() and can(&"sstrike"):
		use(&"sstrike", t)
