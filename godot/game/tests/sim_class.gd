extends SceneTree
## Any class's duels on the Godot rules against the web game's (docs/research/godot2/web_baseline_classes.json, made by
## tools/godot_web_baseline.py --cls). The Warrior has its own, longer one (sim_warrior.gd).
##   godot --headless --path godot -s res://game/tests/sim_class.gd -- --cls druid,monk --seeds 10
##   options: --cls all   --seeds 10   --one-clock 1 (only on the web game's shared clock)   --pair 1 (the pack of two too)
## A class needs its playbook in tests/bots/<class>.gd. Prints one line per duel and writes /tmp/godot_sim_<class>.json.

const SEED0 := 1000

var tuning := RulesTuning.load_default()


func _initialize() -> void:
	var args := {}
	var list := OS.get_cmdline_user_args()
	for i in list.size() - 1:
		if list[i].begins_with("--"):
			args[list[i].substr(2)] = list[i + 1]
	var web: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://") + "../docs/research/godot2/web_baseline_classes.json"))
	var want: String = args.get("cls", "all")
	var names: Array = web.classes.keys() if want == "all" else Array(want.split(","))
	print("class        duel               wins      web s  godot s  diff   one clock   dmg web/godot   casts")
	for id: String in names:
		if not ResourceLoader.exists("res://game/tests/bots/%s.gd" % id):
			continue
		var out: Array = []
		for w: Dictionary in web.classes[id].duels:
			if int(w.n) > 1 and not args.has("pair"):
				continue
			out.append(_compare(id, w, int(args.get("seeds", 10)), args.has("one-clock")))
		var mean := 0.0
		for r: Dictionary in out:
			mean += r.diff_pct / out.size()
		print("%-12s mean kill time %+.1f%%" % [id, mean])
		var f := FileAccess.open("/tmp/godot_sim_%s.json" % id, FileAccess.WRITE)
		f.store_string(JSON.stringify(out, " "))
	quit(0)


func _compare(id: String, w: Dictionary, seeds: int, one_clock_only: bool) -> Dictionary:
	Cast.shared_clock = true
	var one := _runs(id, w, seeds)
	Cast.shared_clock = false
	var two := one if one_clock_only else _runs(id, w, seeds)
	var web_t: float = w.ttk.mean
	var r := {"cls": id, "level": w.level, "mob": w.mob, "n": w.n, "wins": two.wins, "runs": seeds, "web": web_t, "godot": two.ttk,
		"diff_pct": (two.ttk / web_t - 1.0) * 100.0, "one_clock_pct": (one.ttk / web_t - 1.0) * 100.0, "dmg": two.dmg, "casts": two.casts,
		"one_clock_casts": one.casts}
	print("%-12s L%-2d %dx %-9s %2d/%-2d   %6.2f   %6.2f  %+5.1f%%   %+5.1f%%     %5.1f / %-5.1f   %s" % [id, w.level, w.n, w.mob, two.wins,
		seeds, web_t, two.ttk, r.diff_pct, r.one_clock_pct, w.dmg_taken.mean, two.dmg, _short(two.casts)])
	return r


func _runs(id: String, w: Dictionary, seeds: int) -> Dictionary:
	var out := {"wins": 0, "ttk": 0.0, "dmg": 0.0, "casts": {}}
	for i in seeds:
		var r := _duel(id, int(w.level), StringName(w.mob), int(w.mobLv), int(w.n), SEED0 + i)
		if r.win:
			out.wins += 1
			out.ttk += r.t
		out.dmg += r.dmg / seeds
		for k: StringName in r.casts:
			out.casts[k] = out.casts.get(k, 0.0) + float(r.casts[k]) / seeds
	out.ttk /= maxi(1, out.wins)
	return out


## One fight in the web sim's frame (sim.js simFight): arena, up to 15 s to get ready, topped up, then the monsters 80 px
## east; the bot thinks, then the tick runs.
func _duel(id: String, lv: int, type: StringName, mob_lv: int, n: int, seed_value: int) -> Dictionary:
	var s := GameState.new(tuning)
	s.rng.seed_to(seed_value)
	s.set_map(GameMap.arena())
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, load("res://game/data/generated/classes/%s.tres" % id), lv, s.map.start)
	p.xp_frozen = true
	var casts := {}
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"cast":
			casts[d.ability] = int(casts.get(d.ability, 0)) + 1)
	var bot: RefCounted = load("res://game/tests/bots/%s.gd" % id).new(s, auth, p)
	var t := 0.0
	while t < 15.0 and not bot.prep():
		auth.step(GameState.TICK)
		t += GameState.TICK
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.sit = false
	for i in n:
		var sp := SpawnPoint.new()
		sp.type = type
		sp.x = p.x + 80.0 + i * 14.0
		sp.y = p.y + (14.0 if i > 0 else 0.0)
		sp.lv = Vector2i(mob_lv, mob_lv)
		sp.group = "pair" if n > 1 else ""
		sp.no_respawn = true
		s.spawns.append(sp)
		s.spawn(sp).at_pull = true
	t = 0.0
	var dmg := 0.0
	while t < 240.0 and not p.dead and _foes_left(s, p):
		var hp0 := p.hp
		bot.think()
		auth.step(GameState.TICK)
		t += GameState.TICK
		dmg += maxf(0.0, hp0 - p.hp)
	return {"win": not p.dead and t < 240.0, "t": t, "dmg": dmg, "casts": casts}


## A charmed monster still has to be fought: it counts as alive.
static func _foes_left(s: GameState, p: PlayerModel) -> bool:
	return s.mobs.any(func(m: MobModel) -> bool: return not m.dead) or p.pets.any(func(q: PetModel) -> bool: return q.is_charm())


static func _short(c: Dictionary) -> String:
	var keys := c.keys()
	keys.sort_custom(func(a: StringName, b: StringName) -> bool: return String(a) < String(b))
	return ", ".join(keys.map(func(k: StringName) -> String: return "%s %.1f" % [k, c[k]]))
