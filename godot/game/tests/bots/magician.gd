extends "res://game/tests/bot.gd"
## js/sim.js BOTS.magician.

var fight := "one"                  # "pair" and "boss" want the Earth elemental, one ordinary monster the Fire one


func prep() -> bool:
	if p.casting():
		return false
	if p.lvl >= 6 and p.buff(&"fshield") <= 0.0 and can(&"fshield"):
		use(&"fshield")
		return false
	var want := &"earth" if p.lvl < 2 or fight in ["pair", "boss"] else &"fire"
	if p.pets.is_empty() or p.pets[0].look != want:
		if can(want):
			use(want)
		return false
	return true


func think(_forced: MobModel = null) -> void:
	if p.dead or p.casting():
		return
	var t := target()
	if t == null:
		return
	var on := on_me_near()
	var th: MobModel = on[0] if not on.is_empty() else null
	if fighting_all().is_empty():
		if near(t, 38.0) and can(&"lash"):
			use(&"lash", t)
		return
	if p.pets.is_empty():
		if (th == null or p.dist_to(th) > 40.0) and can(&"earth"):
			stop()
			use(&"earth")
			return
		if th and p.dist_to(th) < 30.0 + th.pad():
			kite(th)
		if th and can(&"lash") and p.dist_to(th) <= 40.0:
			use(&"lash", th)
		return
	var pet := p.pets[0]
	if hp() < 0.35 and can(&"elink"):
		use(&"elink")
		return
	if hp() < 0.35 and pet.look == &"fire":
		if pet.hp < pet.maxhp * 0.3 and can(&"detonate"):
			use(&"detonate")
			return
		if th and p.dist_to(th) < 30.0 + th.pad():
			kite(th)
			return
	if pet.hp < pet.maxhp / 2.0 and can(&"mende"):
		stop()
		use(&"mende")
		return
	if t.hp / t.maxhp > 0.5 and can(&"burnout"):
		use(&"burnout")
		return
	var near_pet := live().filter(func(m: MobModel) -> bool: return m.dist_to(pet) <= 30.0).size()
	var fire := pet.look == &"fire"
	if can(&"detonate") and ((fire and t.hp / t.maxhp < 0.25 and t.dist_to(pet) <= 30.0) or (near_pet >= 2 and (fire or pet.hp < pet.maxhp * 0.25))):
		use(&"detonate")
		return
	if th == null:
		if mp() < 0.9:
			sit_down()
		elif near(t, 38.0) and can(&"lash"):
			use(&"lash", t)
		return
	if p.dist_to(th) < 20.0 + th.pad():
		kite(th)
	else:
		near(t, 38.0)
	if can(&"lash") and p.dist_to(t) > 40.0 and p.dist_to(th) <= 40.0:
		use(&"lash", th)
	elif can(&"lash") and p.dist_to(t) <= 40.0:
		use(&"lash", t)
