extends "res://game/tests/bot.gd"
## js/sim.js BOTS.wizard, without its boss and out-of-mana rules (nothing on the crossroads fights that long).


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var fight := fighting_all()
	if fight.is_empty():
		if near(t, 75.0):
			if can(&"fireball"):
				use(&"fireball", t)
			elif can(&"frost"):
				use(&"frost", t)
		return
	var on := free_on_me()
	var th: MobModel = on[0] if not on.is_empty() else null
	var d := th.dist_to(p) if th else 999.0
	if on.size() >= 2 and d > 20.0 + th.pad() and can(&"fwall") and mp() > 0.3:
		use(&"fwall", th)
		return
	if hp() < 0.35:
		if p.buff(&"mshield") <= 0.0 and can(&"mshield"):
			use(&"mshield")
			return
		if th and d < 20.0 + th.pad() and can(&"blink"):
			face_away(th)
			use(&"blink")
			return
		if th and can(&"freeze"):
			use(&"freeze", th)
			return
	if t.root > 0.0 and can(&"shatter"):
		if p.dist_to(t) <= _ab(&"shatter").cast_range:
			use(&"shatter", t)
			return
		if th == null:
			near(t, _ab(&"shatter").cast_range - 4.0)
			return
	if th and d < 26.0 + th.pad() and can(&"freeze"):
		use(&"freeze", th)
		return
	if near_me(34.0) >= 2 and can(&"nova"):
		use(&"nova")
		var strong: MobModel = fight[0]
		for m in fight:
			if m.hp > strong.hp:
				strong = m
		aim(strong)
		return
	if th and d < 14.0 + th.pad() and can(&"blink"):
		face_away(th)
		use(&"blink")
		return
	var held := fight.filter(func(m: MobModel) -> bool: return m.root > 0.0 and m.dist_to(p) < m.reach() + 8.0)
	if th and d < maxf(30.0, th.reach() + 6.0):
		kite(th)
	elif not held.is_empty():
		step_out(held[0].pos(), 40.0)                 # a frozen one still swings at what's in its reach
	elif p.dist_to(t) > 75.0:
		near(t, 75.0)
	else:
		stop()
	if p.dist_to(t) > 50.0 and th == null and can(&"fireball"):
		stop()
		use(&"fireball", t)
		return
	if can(&"frost"):
		if p.dist_to(t) <= 80.0:
			use(&"frost", t)
		elif th and d <= 80.0:
			use(&"frost", th)
