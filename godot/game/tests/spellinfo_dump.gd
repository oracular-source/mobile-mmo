extends SceneTree
## Every ability's spell card as text, for tools/godot_spellinfo_compare.py (it lays the web's beside it).
##   godot --headless --path godot -s res://game/tests/spellinfo_dump.gd -- --out /tmp/cards.json --levels 1,7,15


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[args.find("--out") + 1]
	var levels := Array(args[args.find("--levels") + 1].split(",")).map(func(t: String) -> int: return int(t))
	var s := GameState.new(RulesTuning.load_default())
	s.enter_area("crossroads")
	var all := {}
	for file in DirAccess.get_files_at("res://game/data/generated/classes"):
		if file.get_extension() != "tres":
			continue
		var cls: ClassDef = load("res://game/data/generated/classes/" + file)
		var p := Progress.new_player(s, cls, 1, s.map.start)
		for lv: int in levels:
			p.lvl = lv
			p.rebuild_abilities()
			for a in cls.abilities:
				all["%s %s %d" % [cls.id, a.id, lv]] = _card(SpellInfo.new(s, p, a, lv))
		for f in cls.forks:
			for o in f.options:
				var lv := maxi(15, f.level)
				all["%s %s %d%s" % [cls.id, f.ability_id, f.level, o.id]] = _card(SpellInfo.new(s, p, SpellInfo.with_side(p, f, o), lv))
				all["%s %s %d%s changes" % [cls.id, f.ability_id, f.level, o.id]] = SpellInfo.changes(s, p, f, o, lv)
	FileAccess.open(out, FileAccess.WRITE).store_string(JSON.stringify(all))
	var font := ThemeDB.fallback_font
	var lacks := ""
	for c in "×–≈−→·—•✓✕◀▶":
		if not font.has_char(c.unicode_at(0)):
			lacks += c
	print("cards: %d; signs the game's font lacks: %s" % [all.size(), lacks])
	quit()


func _card(i: SpellInfo) -> Dictionary:
	return {"what": i.what, "rows": i.rows, "rules": i.rules, "common": i.common}
