extends "res://game/tests/bot.gd"
## js/sim.js BOTS.enchanter.


func prep() -> bool:
	if p.casting():
		return false
	auth.submit(p.id, Intent.option(&"mez_nearest_add", true))
	if knows(&"blade") and p.pets.is_empty() and can(&"blade"):
		use(&"blade")
		return false
	return true


func think(_forced: MobModel = null) -> void:
	if p.dead or p.casting():
		return
	var all := fighting_all()
	var charmed := not p.pets.is_empty() and p.pets[0].is_charm()
	if charmed and all.is_empty():                # only the charmed one is left: a new sword sends it off, then kill it
		if can(&"blade"):
			stop()
			use(&"blade")
		return
	var t := target()
	if t == null:
		return
	if all.is_empty():
		if near(t, 75.0):
			if can(&"mrot"):
				use(&"mrot", t)
			elif not knows(&"mrot") and can(&"mlash"):
				use(&"mlash", t)
		return
	var main := s.mob(p.target_id)
	if main == null or main.dead or main.mez > 0.0:
		var awake := all.filter(func(m: MobModel) -> bool: return m.mez <= 0.0)
		main = awake[0] if not awake.is_empty() else all[0]
		aim(main)
	var on := on_me_near()
	var extra := all.filter(func(m: MobModel) -> bool: return m != main and m.mez <= 0.0 and m.def.rank != MonsterDef.Rank.BOSS)
	if not extra.is_empty() and can(&"mez") and p.dist_to(extra[0]) <= 80.0:
		use_on(&"mez", main, main)
		return
	if hp() < 0.35 and on.size() >= 2:
		if can(&"phantasm"):
			use(&"phantasm")
			return
		if can(&"flash") and p.dist_to(on[0]) <= 30.0:
			use(&"flash")
			return
	if all.size() >= 2 and not charmed and can(&"charm"):
		for m in all:
			if m != main and m.lv <= p.lvl and m.def.rank == MonsterDef.Rank.NORMAL and p.dist_to(m) <= 60.0:
				stop()
				use_on(&"charm", m, main)
				return
	var th: MobModel = null
	for m in on:
		if m.stun <= 0.0:
			th = m
			break
	if th and p.dist_to(th) < 26.0 + th.pad():
		kite(th)
	elif p.dist_to(main) > 75.0:
		near(main, 75.0)
	else:
		stop()
	var reach := p.dist_to(main) <= 80.0
	if main.aslow <= 0.0 and can(&"slow") and reach:
		use(&"slow", main)
		return
	if knows(&"mrot") and not dot_full(main, &"mrot") and can(&"mrot") and reach:
		use(&"mrot", main)
		return
	if p.pets.is_empty() and on.is_empty() and can(&"blade"):
		stop()
		use(&"blade")
		return
	if (mp() > 0.5 or p.pets.is_empty()) and can(&"mlash") and reach:
		use(&"mlash", main)
		return
	if on.is_empty() and not p.pets.is_empty() and reach:
		sit_down()
