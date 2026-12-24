extends "res://game/tests/bot.gd"
## js/sim.js BOTS.bard.


func fight_songs() -> Array[StringName]:
	var out: Array[StringName] = []
	for id: StringName in [&"chant", &"dirge", &"smend"]:
		if knows(id) and out.size() < 2:
			out.append(id)
	return out


func prep() -> bool:
	for id in fight_songs():
		if not Songs.playing(p, id):
			if can(id):
				use(id)
			return false
	return true


func think(_forced: MobModel = null) -> void:
	if p.dead or p.casting():
		return
	var t := target()
	if t == null:
		return
	var all := fighting_all()
	if t.mez > 0.0:
		for m in all:
			if m.mez <= 0.0:
				t = m
				aim(t)
				break
	if all.is_empty():
		if near(t, 14.0) and can(&"slash"):
			use(&"slash", t)
		return
	if hp() < 0.35:
		if not Songs.playing(p, &"smend") and can(&"smend"):
			use(&"smend")
			return
		if Songs.playing(p, &"smend") and can(&"crescendo"):
			use(&"crescendo")
			return
	if hp() > 0.7 and Songs.playing(p, &"smend") and fight_songs()[0] != &"smend":
		for id in fight_songs():
			if not Songs.playing(p, id):
				if can(id):
					use(id)
					return
				break
	for m in all:
		if m != t and m.mez <= 0.0 and m.def.rank != MonsterDef.Rank.BOSS:
			if can(&"lullaby") and p.dist_to(m) <= 70.0:
				use_on(&"lullaby", m, t)
				return
			break
	close_in(t)
	if p.dist_to(t) <= 18.0 + t.pad() and can(&"slash"):
		use(&"slash", t)
