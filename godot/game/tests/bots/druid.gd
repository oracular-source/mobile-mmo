extends "res://game/tests/bot.gd"
## js/sim.js BOTS.druid: snare, root and kite; Starfire on what the roots hold.


func prep() -> bool:
	if p.casting():
		return false
	for id: StringName in [&"thornskin", &"bark"]:
		if knows(id) and p.buff(id) <= 0.0:
			if can(id):
				use(id)
			return false
	return p.gcd <= 0.0


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var fight := fighting_all()
	if fight.is_empty():
		if near(t, 75.0):
			if can(&"rot"):
				use(&"rot", t)
			elif can(&"thorn"):
				use(&"thorn", t)
		return
	var on := free_on_me()
	var th: MobModel = on[0] if not on.is_empty() else null
	var d := th.dist_to(p) if th else 999.0
	var low := hp() < (0.55 if on.size() >= 2 else 0.35)
	if th and d < (48.0 if low and on.size() < 2 else 30.0) + th.pad():
		kite(th)
	elif p.dist_to(t) > 75.0:
		near(t, 75.0)
	else:
		stop()
	if low:
		if (d > 45.0 or on.size() >= 2) and can(&"mend"):
			stop()
			use(&"mend")
		return
	if knows(&"bark") and p.buff(&"bark") <= 0.0 and can(&"bark"):
		use(&"bark")
		return
	var safe := th == null or d >= 45.0 + th.pad()
	if t.root > 2.6 and safe and p.dist_to(t) <= 80.0 and can(&"starfire"):
		stop()
		use(&"starfire", t)
		return
	if fight.size() == 1 and t.root <= 0.0 and p.dist_to(t) >= 45.0 + t.pad() and p.dist_to(t) <= 80.0 and ready(&"starfire") and can(&"root"):
		stop()
		use(&"root", t)
		return
	if th and d < 45.0 and th.snare <= 0.0:
		if can(&"snare"):
			use(&"snare", th)
			return
		if can(&"root"):
			stop()
			use(&"root", th)
			return
	var extra := fight.filter(func(m: MobModel) -> bool: return m != t and m.root <= 0.0)
	if not extra.is_empty() and p.dist_to(extra[0]) <= 80.0 and can(&"root"):
		stop()
		use(&"root", extra[0])
		aim(t)
		return
	if not dot(t, &"rot") and can(&"rot"):
		use(&"rot", t)
		return
	if not extra.is_empty() and not dot(extra[0], &"rot") and mp() > 0.4 and can(&"rot") and p.dist_to(extra[0]) <= 80.0:
		use(&"rot", extra[0])
		aim(t)
		return
	if knows(&"root") and fight.size() == 1 and t.root <= 0.0 and t.hp > t.maxhp * 0.3 and can(&"root"):
		stop()
		use(&"root", t)
		return
	if can(&"thorn"):
		use(&"thorn", t)
