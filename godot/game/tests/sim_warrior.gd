extends SceneTree
## Headless Warrior sim on the Godot rules layer (GODOT2 pilot). Mirrors the web baseline 1:1
## (docs/research/godot2/web_baseline_warrior.md): seeded arena duels (Warrior 1-5 vs grave rat 1-2 and mire beetle 2-3,
## Ironshell 7 vs Warrior 5-7, 20 seeds), plus a real 5-minute walk round the crossroads pulling camps.
## Prints JSON and writes /tmp/godot_sim_warrior.json; if the web numbers (/tmp/web_sim_warrior.json) are there, it
## adds the per-scenario % difference.
##   godot --headless --path godot -s res://game/tests/sim_warrior.gd [-- --seeds 20 --pace-secs 300 --pace-seeds 5]

const Bot := preload("res://game/tests/warrior_bot.gd")
const AreaLoader := preload("res://game/world/area_loader.gd")
const OUT := "/tmp/godot_sim_warrior.json"
const WEB := "/tmp/web_sim_warrior.json"
const DUELS := [
	[1, "rat", 1], [1, "rat", 2], [1, "beetle", 2], [1, "beetle", 3],
	[2, "rat", 1], [2, "rat", 2], [2, "beetle", 2], [2, "beetle", 3],
	[3, "rat", 1], [3, "rat", 2], [3, "beetle", 2], [3, "beetle", 3],
	[4, "rat", 1], [4, "rat", 2], [4, "beetle", 2], [4, "beetle", 3],
	[5, "rat", 1], [5, "rat", 2], [5, "beetle", 2], [5, "beetle", 3],
	[5, "ironshell", 7], [6, "ironshell", 7], [7, "ironshell", 7],
]

var tuning: RulesTuning
var warrior: ClassDef


func _initialize() -> void:
	var args := _args()
	tuning = RulesTuning.load_default()
	warrior = load("res://game/data/generated/classes/warrior.tres")
	var seeds := int(args.get("seeds", 20))
	var t0 := Time.get_ticks_msec()
	var duels: Array = []
	for d: Array in DUELS if seeds > 0 else []:
		duels.append(_duel_row(d[0], StringName(d[1]), d[2], seeds))
	# The same duels on the web game's one shared clock, to show what the two-clock change itself moves.
	var duels_one: Array = []
	Cast.shared_clock = true
	for d: Array in DUELS if seeds > 0 and not args.has("no-web-clock") else []:
		duels_one.append(_duel_row(d[0], StringName(d[1]), d[2], seeds))
	Cast.shared_clock = false
	var pace: Array = []
	for k in range(1, int(args.get("pace-seeds", 5)) + 1):
		pace.append(_walk(k, float(args.get("pace-secs", 300)), args.has("debug")))
	var out := {
		"header": {"what": "Godot rules layer (godot/game/rules), Warrior, solo, headless", "tick": GameState.TICK,
			"seeds": "duel s uses seed 1000+s, s=0..%d" % (seeds - 1), "bot": "tests/warrior_bot.gd (web BOTS.warrior order)",
			"swings": "main-attack swings (auto-attack on its own clock)", "run_ms": Time.get_ticks_msec() - t0},
		"duels": duels, "duels_one_clock": duels_one, "pace": pace,
	}
	var web: Variant = JSON.parse_string(FileAccess.get_file_as_string(WEB)) if FileAccess.file_exists(WEB) else null
	if typeof(web) == TYPE_DICTIONARY:
		out["compare"] = _compare(duels, pace, web)
		out["compare_one_clock"] = _compare(duels_one, pace, web)
	var text := JSON.stringify(out, " ")
	var f := FileAccess.open(OUT, FileAccess.WRITE)
	f.store_string(text)
	f.close()
	print(text)
	quit(0)


func _args() -> Dictionary:
	var a := {}
	var list := OS.get_cmdline_user_args()
	for i in list.size():
		if list[i].begins_with("--") and i + 1 < list.size():
			a[list[i].substr(2)] = list[i + 1]
	return a


## One fight in the web sim's frame (sim.js simFight): arena, the mob 80 px east, bot thinks then the tick runs.
func _duel(L: int, type: StringName, mob_lv: int, seed_value: int) -> Dictionary:
	var s := GameState.new(tuning)
	s.rng.seed_to(seed_value)
	s.set_map(GameMap.arena())
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, warrior, L, s.map.start)
	p.xp_frozen = true
	var c := _counter(s, p)
	var sp := SpawnPoint.new()
	sp.type = type
	sp.x = p.x + 80.0
	sp.y = p.y
	sp.lv = Vector2i(mob_lv, mob_lv)
	sp.no_respawn = true
	s.spawns.append(sp)
	var m := s.spawn(sp)
	m.at_pull = true
	var bot := Bot.new(s, auth, p)
	var max_t := 420.0 if m.def.rank != MonsterDef.Rank.NORMAL else 240.0
	var t := 0.0
	var dmg := 0.0
	var result := "timeout"
	while t < max_t:
		var hp0 := p.hp
		bot.think()
		auth.step(GameState.TICK)
		t += GameState.TICK
		if p.hp < hp0:
			dmg += hp0 - p.hp
		if p.dead:
			result = "death"
			break
		if s.mobs.all(func(o: MobModel) -> bool: return o.dead):
			result = "win"
			break
	return {"win": result == "win", "death": result == "death", "timeout": result == "timeout", "t": t, "dmg": dmg,
		"xp": Rules.xp_pay(tuning, mob_lv, m.def, L, "crossroads") if result == "win" else 0,
		"swings": c.casts.get(&"strike", 0), "mob_hits": c.hurt, "abilities": c.casts}


func _duel_row(L: int, type: StringName, mob_lv: int, seeds: int) -> Dictionary:
	var rs: Array = []
	for i in seeds:
		rs.append(_duel(L, type, mob_lv, 1000 + i))
	var wins := rs.filter(func(r: Dictionary) -> bool: return r.win)
	var ab := {}
	for r: Dictionary in rs:
		for k: StringName in r.abilities:
			ab[String(k)] = ab.get(String(k), 0.0) + float(r.abilities[k]) / rs.size()
	return {"warrior": L, "mob": String(type), "mobLv": mob_lv, "runs": rs.size(), "wins": wins.size(),
		"deaths": rs.filter(func(r: Dictionary) -> bool: return r.death).size(),
		"timeouts": rs.filter(func(r: Dictionary) -> bool: return r.timeout).size(),
		"ttk_s_wins": _stat(wins, "t"), "dmg_taken": _stat(rs, "dmg"), "xp": _stat(rs, "xp"), "swings": _stat(rs, "swings"),
		"mob_hits_landed": _stat(rs, "mob_hits"), "abilities_mean_per_fight": ab}


## The sim's own listener: counts casts and hits taken. (The only thing listening; screen, sound and net aren't there.)
func _counter(s: GameState, p: PlayerModel) -> Dictionary:
	var c := {"casts": {}, "hurt": 0, "kills": 0}
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"cast" and d.player == p.id:
			c.casts[d.ability] = int(c.casts.get(d.ability, 0)) + 1
		elif kind == &"hurt" and d.player == p.id:
			c.hurt += 1
		elif kind == &"mob_killed" and d.player == p.id:
			c.kills += 1)
	return c


static func _stat(rows: Array, key: String) -> Variant:
	if rows.is_empty():
		return null
	var sum := 0.0
	for r: Dictionary in rows:
		sum += float(r[key])
	var mean := sum / rows.size()
	var v := 0.0
	for r: Dictionary in rows:
		v += pow(float(r[key]) - mean, 2)
	return {"mean": snappedf(mean, 0.01), "sd": snappedf(sqrt(v / rows.size()), 0.01)}


## A real walk round the crossroads (its map, collision and spawns): from the start, pull the nearest monster near your
## level, fight it with the same bot, sit to 80% after a win, repeat; die and you wake at the start. Real levelling.
func _walk(k: int, secs: float, debug: bool = false) -> Dictionary:
	var area := AreaLoader.load_area("crossroads")
	var s := GameState.new(tuning)
	s.rng.seed_to(k * 104729)
	s.set_map(GameMap.from_area(area, String(tuning.zone_of.get("crossroads", "cross"))))
	s.load_spawns()
	for sp in s.spawns:
		s.spawn(sp)
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, warrior, 1, s.map.start)
	var c := _counter(s, p)
	var bot := Bot.new(s, auth, p)
	var pick: MobModel = null
	var pick_since := 0.0
	var pick_d := INF
	var banned := {}
	var resting := false
	var dmg := 0.0
	var walk_t := 0.0
	var fight_t := 0.0
	var rest_t := 0.0
	var tally := {"xp": 0, "deaths": 0}   # a Dictionary: lambdas capture locals by value
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"mob_killed" and d.player == p.id:
			tally.xp += int(d.xp)
		elif kind == &"died" and d.player == p.id:
			tally.deaths += 1)
	while s.time < secs:
		var hp0 := p.hp
		var on := bot.on_me()
		if p.dead:
			pick = null
			if s.time - p.dead_at > 3.0:
				auth.submit(p.id, Intent.respawn())
		elif not on.is_empty():
			fight_t += GameState.TICK
			resting = false
			var t := s.mob(p.target_id)
			bot.think(t if t and not t.dead and t.state == &"chase" else on[0])
		elif resting or bot.hp() < 0.8 and fight_t > 0.0 and pick == null:
			rest_t += GameState.TICK
			if not resting:
				resting = true
				auth.submit(p.id, Intent.sit(true))
			elif bot.hp() >= 0.8:
				resting = false
				auth.submit(p.id, Intent.sit(false))
		else:
			if pick == null or pick.dead or pick.state != &"idle":
				pick = _pick(s, p, banned)
				pick_since = s.time
				pick_d = INF
			if pick:
				walk_t += GameState.TICK
				var d := p.dist_to(pick)
				if d < pick_d - 8.0:
					pick_d = d
					pick_since = s.time
				elif s.time - pick_since > 8.0:
					banned[pick.id] = s.time + 60.0          # can't get there: try another for a minute
					pick = null
				if pick and Vector2(p.x - pick.hx, p.y - pick.hy).length() > 60.0:
					auth.submit(p.id, Intent.move_to(Vector2(pick.hx, pick.hy)))
				elif pick:
					bot.think(pick)
		if pick and pick.dead:
			pick = null
		auth.step(GameState.TICK)
		if debug and s.tick_n % 150 == 0:            # --debug 1: a line every 5 s of game time, to stderr
			var tg := s.mob(p.target_id)
			printerr("t=%.0f L%d hp=%.0f at (%.0f,%.0f) on me %d target %s" % [s.time, p.lvl, p.hp, p.x, p.y, on.size(),
				"%s lv%d %s %.0f px" % [tg.type, tg.lv, tg.state, p.dist_to(tg)] if tg else "-"])
		if p.hp < hp0 and not p.dead:
			dmg += hp0 - p.hp
	return {"seed": k, "secs": snappedf(s.time, 0.01), "level": p.lvl, "xpInLevel": p.xp, "xp_total": tally.xp,
		"kills": c.kills, "deaths": tally.deaths, "dmg_taken": snappedf(dmg, 0.1), "swings": c.casts.get(&"strike", 0),
		"abilities": c.casts, "walk_s": snappedf(walk_t, 0.1), "fight_s": snappedf(fight_t, 0.1), "rest_s": snappedf(rest_t, 0.1)}


## The nearest idle monster near your level you can walk to (the web pace run's band: L-3 to L+2, a named L+1).
func _pick(s: GameState, p: PlayerModel, banned: Dictionary) -> MobModel:
	var best: MobModel = null
	var bd := INF
	for m in s.mobs:
		if m.dead or m.state != &"idle" or banned.get(m.id, -1.0) > s.time:
			continue
		var top := p.lvl + (1 if m.def.rank != MonsterDef.Rank.NORMAL else 2)
		if m.lv > top or m.lv < p.lvl - 3:
			continue
		var d := p.dist_to(m)
		if d < bd and s.paths.steps_between(p.pos(), m.pos()) != Pathing.FAR:
			bd = d
			best = m
	return best


## Per-scenario % difference, Godot vs web: (godot - web) / web.
func _compare(duels: Array, pace: Array, web: Dictionary) -> Dictionary:
	var rows: Array = []
	var worst := 0.0
	for g: Dictionary in duels:
		for w: Dictionary in web.get("duels", []):
			if int(w.warrior) == g.warrior and w.mob == g.mob and int(w.mobLv) == g.mobLv:
				var r := {"scenario": "W%d vs %s %d" % [g.warrior, g.mob, g.mobLv], "wins": [g.wins, int(w.wins)],
					"ttk_pct": _pct(g.ttk_s_wins, w.ttk_s_wins), "dmg_pct": _pct(g.dmg_taken, w.dmg_taken),
					"xp_pct": _pct(g.xp, w.xp), "swings_pct": _pct(g.swings, w.swings)}
				for key: String in ["ttk_pct", "dmg_pct"]:
					if r[key] != null:
						worst = maxf(worst, absf(r[key]))
				rows.append(r)
	var gp := {"kills": 0.0, "xp_total": 0.0, "deaths": 0.0, "level": 0.0}
	var wp := gp.duplicate()
	for r: Dictionary in pace:
		for key: String in gp:
			gp[key] += float(r[key]) / pace.size()
	var wl: Array = web.get("pace", [])
	for r: Dictionary in wl:
		for key: String in wp:
			wp[key] += float(r[key]) / wl.size()
	return {"duels": rows, "worst_abs_pct_ttk_or_dmg": snappedf(worst, 0.1), "pace_godot_mean": gp, "pace_web_mean": wp,
		"pace_note": "web pace is an approximation (arena per spawn, walk = distance x1.4); Godot walks the real map"}


static func _pct(g: Variant, w: Variant) -> Variant:
	if g == null or w == null or float(w.mean) == 0.0:
		return null
	return snappedf((float(g.mean) - float(w.mean)) / float(w.mean) * 100.0, 0.1)
