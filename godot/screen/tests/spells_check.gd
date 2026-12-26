extends Node
## Every ability of every class (and every level 10+ choice of it), really cast on the real screen beside three monsters, with
## its effects left to play out: catches a spell look that breaks. Prints one line per class; any script error is a failure.
##   godot --headless --path godot res://screen/tests/spells_check.tscn --fixed-fps 60 [-- --classes wizard,bard]

const FILE := "user://spells_check_save.json"
var slice: Node
var s: GameState
var _most := 0                    # specks in the air at once


func _ready() -> void:
	PlayerSwitch.tours = false
	_run.call_deferred()


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(40)
	s = slice.state
	var only: Array = []
	var a := OS.get_cmdline_user_args()
	if a.size() > 1:
		only = a[1].split(",")
	for id in PlayerSwitch.ORDER:
		if not only.is_empty() and not only.has(String(id)):
			continue
		PlayerSwitch.switch(slice, id)
		await _frames(6)
		var n := 0
		for lvl: int in [6, 16]:
			for armed: bool in [false, true]:
				for pick in 2:
					n += await _all(lvl, armed, pick)
		print("%-14s %d casts, drawn at once at most: %d" % [id, n, _most])
		_most = 0
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()





func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _all(lvl: int, armed: bool, pick: int) -> int:
	var p := s.player(slice.me)
	p.lvl = lvl
	p.fork_pick.clear()
	for f: ForkDef in p.cls.forks:
		if lvl >= f.level and pick < f.options.size():
			p.fork_pick[f.level] = f.options[pick].id
	p.worn = {}
	var hero := HeroSet.of(p.cls.id)
	for it: String in hero.items:
		if armed and hero.items[it].slot in ["weapon", "offhand"]:
			p.worn[StringName(hero.items[it].slot)] = {"id": StringName(it), "n": 1, "lv": 5}
	Gear.refresh(p)
	p.rebuild_abilities()
	p.sync_bar()
	var n := 0
	for ab: AbilityDef in p.cls.abilities:
		var a := p.ability(ab.id)
		if a == null or a.level > lvl:
			continue
		s.mobs.clear()
		for at: Vector2 in [Vector2(14, 4), Vector2(18, -10), Vector2(-16, 8)]:
			var sp := SpawnPoint.new()
			sp.type = &"beetle"
			sp.lv = Vector2i(lvl, lvl)
			sp.x = p.x + at.x
			sp.y = p.y + at.y
			var m := s.spawn(sp)
			m.maxhp = 99999.0
			m.hp = m.maxhp
			m.stun = 2.0
		p.dead = false
		p.hp = p.max_hp()
		p.mp = 9999.0
		p.cds.clear()
		p.gcd = 0.0
		p.swing_t = 0.0
		p.cast = {}
		p.auto_attack = false
		p.target_id = s.mobs[0].id
		if a.kind.id in [&"petheal", &"petbuff", &"detonate"] and p.pets.is_empty():
			for b: AbilityDef in p.cls.abilities:
				if b.kind.id == &"pet":
					AbilityKinds.of(&"pet").apply(s, p, b, null, 1.0)
					break
		if Cast.try_cast(s, p, a, Cast.Source.BOT) == &"":
			n += 1
		for i in int(a.cast_time * 60.0) + 70:
			await get_tree().process_frame
			_most = maxi(_most, slice.fx.specks.n)
	return n
