extends SceneTree
## Warrior duels against the Skeleton King and the Boar Boss in the web sim's frame (js/sim.js simFight), to compare with
## the web sim: win rate, kill time, damage taken; on the web's one clock and on ours.
##   godot --headless --path godot -s res://game/tests/sim_king_boar.gd [-- seeds]

const Mobs := preload("res://game/tests/boss_mobs.gd")
const Dodge := preload("res://game/tests/boss_dodge.gd")
const Bot := preload("res://game/tests/warrior_bot.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var seeds := int(args[0]) if not args.is_empty() else 10
	for one_clock: bool in [true, false]:
		Cast.shared_clock = one_clock
		for f: Array in [[&"boss1", 7], [&"boarboss", 13]]:
			var wins := 0
			var secs := 0.0
			var dmg := 0.0
			for i in seeds:
				var r := duel(f[0], f[1], 1000 + i)
				wins += int(r.win)
				secs += r.t if r.win else 0.0
				dmg += r.dmg
			print("%-9s %-8s wins %d/%d  kill %.1f s  taken %.0f" % [f[0], "1 clock" if one_clock else "2 clocks", wins, seeds, secs / maxi(1, wins), dmg / seeds])
	quit(0)


func duel(type: StringName, lv: int, seed_value: int) -> Dictionary:
	var s := GameState.new(RulesTuning.load_default())
	s.rng.seed_to(seed_value)
	s.set_map(GameMap.arena())
	Mobs.put(s)
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), lv, s.map.start)
	p.xp_frozen = true
	var sp := SpawnPoint.new()
	sp.type = type
	sp.x = p.x + 80.0
	sp.y = p.y
	sp.lv = Vector2i(lv, lv)
	sp.no_respawn = true
	s.spawns.append(sp)
	s.spawn(sp).at_pull = true
	var bot := Bot.new(s, auth, p)
	var dmg := 0.0
	while s.time < 420.0:
		var hp0 := p.hp
		if not Dodge.act(bot):
			bot.think(Dodge.pick(bot))
		auth.step(GameState.TICK)
		dmg += maxf(0.0, hp0 - p.hp)
		if p.dead or s.mobs.all(func(o: MobModel) -> bool: return o.dead):
			return {"win": not p.dead, "t": s.time, "dmg": dmg}
	return {"win": false, "t": s.time, "dmg": dmg}
