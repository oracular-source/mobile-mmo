extends SceneTree
## Headless check of the generated game data: loads every .tres under game/data/generated, prints a short summary and
## compares key numbers with the JS values the converter saved in expected.json. Exits 1 on any mismatch or load failure.
## Run: godot --headless --path godot -s res://game/tests/print_data.gd

const GEN := "res://game/data/generated"
var failures: Array[String] = []


func _init() -> void:
	var expected: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(GEN + "/expected.json"))
	var loaded := 0
	for path in _tres_files(GEN):
		var res := load(path)
		if res == null:
			failures.append("could not load " + path)
		else:
			loaded += 1
	print("loaded %d resources" % loaded)

	var w: ClassDef = load(GEN + "/classes/warrior.tres")
	var ew: Dictionary = expected.warrior
	print("%s: hp %s, AC %s, crit %s, %d abilities, %d forks, loadout %s" % [w.display_name, w.hp, w.armor_class,
		w.crit_chance, w.abilities.size(), w.forks.size(), ",".join(w.loadout)])
	_same("warrior hp", Array(w.hp), ew.hp)
	_same("warrior ac", w.armor_class, ew.ac)
	_same("warrior abilities", w.abilities.size(), ew.abilities)
	_same("warrior forks", w.forks.size(), ew.forks)
	var strike := w.ability(&"strike")
	_same("strike damage", Array(strike.damage), ew.strike_dmg)
	var bash := w.ability(&"bash")
	_same("bash cooldown at 10", bash.cooldown_at(10), ew.bash_cd_at_10)
	for a in w.abilities:
		print("  L%-2d %-17s %-6s crit=%d dmg=%s cd=%s params=%s" % [a.level, a.display_name, a.kind.id, a.kind.crit,
			a.damage, a.cooldown, a.params.keys()])
	for f in w.forks:
		print("  fork L%d %s: %s / %s" % [f.level, f.ability_id, f.options[0].display_name, f.options[1].display_name])
	var slam := bash.with_overrides(w.forks[0].options[0].overrides)
	_same("Shield Slam duration", Array(slam.duration), ew.fork10_a_dur)
	_same("base bash untouched", Array(bash.duration), [2.0, 0.1])
	_same("Shield Slam sure", slam.params.get("sure"), 1)

	for id: String in expected.classes:
		var c: ClassDef = load("%s/classes/%s.tres" % [GEN, id])
		var ec: Dictionary = expected.classes[id]
		_same(id + " hp", Array(c.hp), ec.hp)
		_same(id + " mana", Array(c.mana), ec.mana if ec.mana != null else [])
		_same(id + " ac", c.armor_class, ec.ac)
		_same(id + " forks", c.forks.map(func(f: ForkDef) -> String: return String(f.ability_id)), ec.forks)
		_same(id + " abilities", c.abilities.size(), ec.abilities.size())
		for i in c.abilities.size():
			var a := c.abilities[i]
			var ea: Array = ec.abilities[i]
			_same("%s.%s" % [id, a.id], [String(a.id), String(a.kind.id), a.mana], ea.slice(0, 3))
			_same("%s.%s damage" % [id, a.id], Array(a.damage), ea[3] if ea[3] != null else [])
			_same("%s.%s cooldown" % [id, a.id], Array(a.cooldown), ea[4] if ea[4] != null else [])
		for f in c.forks:                            # laying a fork side on must keep the kind a real record
			for o in f.options:
				var over := c.ability(f.ability_id).with_overrides(o.overrides)
				if over.kind == null:
					failures.append("%s fork %s has no kind" % [id, o.display_name])
		print("%s: %d abilities, %d forks" % [c.display_name, c.abilities.size(), c.forks.size()])

	for id: String in expected.monsters:
		var m: MonsterDef = load("%s/monsters/%s.tres" % [GEN, id])
		var em: Dictionary = expected.monsters[id]
		var kinds: Array = m.behaviours.map(func(b: BehaviourDef) -> String: return String(b.kind))
		print("%s: L%s hp %s+%s/lv dmg %s+%s/lv rank %d think %s, loot junk %s %s orb %s" % [m.display_name, m.levels,
			m.hp, m.hp_per_level, m.damage, m.damage_per_level, m.rank, kinds, m.loot.junk_item, m.loot.junk_chance,
			m.loot.orb_chance])
		_same(id + " hp", m.hp, em.hp)
		_same(id + " hp/lv", m.hp_per_level, em.hpl)
		_same(id + " dmg", m.damage, em.dmg)
		_same(id + " behaviours", kinds, em.behaviours)
		_same(id + " loot junk chance", m.loot.junk_chance, expected.loot_junk_chance)

	var items := _tres_files(GEN + "/items")
	_same("item count", items.size(), expected.items)
	var warrior_gear := 0
	for p in items:
		var it: ItemDef = load(p)
		if it.slot != &"" and it.usable_by.has("warrior"):
			warrior_gear += 1
	print("%d items, %d of them gear a Warrior can get" % [items.size(), warrior_gear])

	if failures.is_empty():
		print("DATA OK: every number matches the JS")
		quit(0)
	else:
		for f in failures:
			printerr("MISMATCH: " + f)
		quit(1)


func _same(what: String, got: Variant, want: Variant) -> void:
	# JSON numbers come back as floats, so compare numbers by value.
	if typeof(got) in [TYPE_INT, TYPE_FLOAT] and typeof(want) in [TYPE_INT, TYPE_FLOAT]:
		if not is_equal_approx(float(got), float(want)):
			failures.append("%s: %s vs JS %s" % [what, got, want])
	elif str(got) != str(want) and var_to_str(got) != var_to_str(want):
		if not (got is Array and want is Array and _arrays_match(got, want)):
			failures.append("%s: %s vs JS %s" % [what, got, want])


func _arrays_match(a: Array, b: Array) -> bool:
	if a.size() != b.size():
		return false
	for i in a.size():
		var x: Variant = a[i]
		var y: Variant = b[i]
		if typeof(x) in [TYPE_INT, TYPE_FLOAT] and typeof(y) in [TYPE_INT, TYPE_FLOAT]:
			if not is_equal_approx(float(x), float(y)):
				return false
		elif str(x) != str(y):
			return false
	return true


func _tres_files(dir: String) -> Array[String]:
	var out: Array[String] = []
	for sub in DirAccess.get_directories_at(dir):
		out.append_array(_tres_files(dir + "/" + sub))
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".tres"):
			out.append(dir + "/" + f)
	out.sort()
	return out
