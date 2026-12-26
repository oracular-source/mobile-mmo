extends "res://game/tests/bot.gd"
## js/sim.js BOTS.rogue (Evade used for damage: Evade, then Backstab).


func prep() -> bool:
	if p.hidden() or not knows(&"hide"):
		return true
	if can(&"hide"):
		use(&"hide")
	return false


func think(_forced: MobModel = null) -> void:
	if p.casting():
		return
	var t := target()
	if t == null:
		return
	var fight := fighting_all()
	var on := on_me()
	if (fight.is_empty() or (p.hidden() and on.is_empty())) and (p.hidden() or knows(&"hide")):
		if not p.hidden():
			if can(&"hide"):
				use(&"hide")
			return
		if not knows(&"backstab"):                  # it comes at level 2: open with Stab (sim.js:253)
			if near(t, 14.0) and can(&"stab"):
				use(&"stab", t)
			return
		if near(t, 14.0) and can(&"backstab"):
			use(&"backstab", t)
		elif fight.has(t) and p.dist_to(t) <= 18.0 and not ready(&"backstab") and can(&"stab"):
			use(&"stab", t)
		return
	near(t, 14.0)
	if not on.is_empty() and can(&"evade"):
		use(&"evade")
		return
	if p.dist_to(t) > 18.0 + t.pad():
		return
	if (t.stun > 0.0 or t.lost > 0.0) and can(&"backstab"):
		use(&"backstab", t)
		return
	if t.def.rank != MonsterDef.Rank.BOSS and can(&"gouge"):
		use(&"gouge", t)
		return
	if can(&"knife") and s.mobs_within(t.pos(), float(_ab(&"knife").params.bounce.r)).size() >= 2:
		use(&"knife", t)
		return
	if not dot(t, &"rend") and can(&"rend"):
		use(&"rend", t)
		return
	if HitKinds.open_to(p, t) and can(&"backstab") and not (knows(&"gouge") and p.cds.get(&"gouge", 0.0) <= 4.0):
		use(&"backstab", t)
		return
	if can(&"stab"):
		use(&"stab", t)
