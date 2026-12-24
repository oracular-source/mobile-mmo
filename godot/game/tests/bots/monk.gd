extends "res://game/tests/bot.gd"
## js/sim.js BOTS.monk: Palm Strike, then a skill on the short wait; Feign Death splits a pack, then back to camp with the one that stays.

var camp := Vector2.INF              # where you pulled from: fight there, away from the others' home
var split := false


func think(_forced: MobModel = null) -> void:
	if p.casting() or p.lying:                       # lying down: let the split happen
		return
	var t := target()
	if t == null:
		return
	var pad := t.pad()
	var fight := fighting_all()
	if camp == Vector2.INF:
		camp = p.pos()
	if split and fight.size() == 1 and p.pos().distance_to(camp) > 8.0:
		auth.submit(p.id, Intent.move_to(camp))
		return
	split = false
	if fight.is_empty():
		if can(&"fkick"):
			if near(t, 55.0):
				use(&"fkick", t)
		elif near(t, 14.0) and can(&"palm"):
			use(&"palm", t)
		return
	if can(&"mfeign") and (fight.size() >= 2 or (hp() < 0.15 and t.hp / t.maxhp > 0.3)):
		stop()
		use(&"mfeign")
		split = fight.size() >= 2
		return
	if t.state == &"chase" and p.dist_to(t) > 16.0 + pad and t.stun <= 0.0:
		stop()
	else:
		near(t, 14.0)
	if hp() < 0.35 and can(&"mmend"):
		use(&"mmend")
		return
	if hp() < 0.35 and not on_me().is_empty() and can(&"deflect"):
		use(&"deflect")
		return
	if p.dist_to(t) > 18.0 + pad:
		return
	if p.quick_until <= s.time:                       # Palm first: the next skill then comes quicker
		if can(&"palm"):
			use(&"palm", t)
		return
	for id: StringName in [&"sweep", &"flurry", &"dragon", &"palm"]:
		if can(id):
			use(id, t)
			return
