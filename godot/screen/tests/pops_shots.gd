extends Node
## Hit numbers (HITNUM2: size = crit, orange = your main attack's extra), each case really cast, checked, and filmed when asked (not exported).
##   godot --headless --path godot res://screen/tests/pops_shots.tscn
##   xvfb-run ... --fixed-fps 30 res://screen/tests/pops_shots.tscn -- --out DIR

const FILE := "user://pops_shots.json"
## name, class, main attack or spell, what is on (stance, root, dots), crit chance, the look and colour the first number must have
const CASES := [
	["plain", &"warrior", &"strike", ["stance"], 0.0, &"hit", Color.WHITE],
	["crit", &"warrior", &"strike", ["stance"], 1.0, &"big", Color.WHITE],
	["extra", &"warrior", &"strike", [], 0.0, &"hit", Pops.EXTRA],
	["extra_crit", &"warrior", &"strike", [], 1.0, &"big", Pops.EXTRA],
	["rooted", &"druid", &"thorn", ["root"], 0.0, &"hit", Pops.EXTRA],
	["poisons", &"shaman", &"jab", ["dots"], 0.0, &"hit", Color.WHITE],
	["backstab", &"rogue", &"backstab", ["hide"], 0.0, &"hit", Color.WHITE]]
var slice: Node
var s: GameState
var p: PlayerModel
var out := ""
var fails := 0
var _said := {}                     # case -> [look, colour, text] of every number over the monster


func _ready() -> void:
	var u := OS.get_cmdline_user_args()
	if u.size() >= 2:
		out = u[1]
		DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	s = slice.state
	slice.hud.visible = false
	for c: Array in CASES:
		await _case(c)
	print("hit numbers: %d failed" % fails)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


func _case(c: Array) -> void:
	PlayerSwitch.switch(slice, c[1])
	await _frames(8)
	p = s.player(slice.me)
	var luck: float = p.cls.crit_chance
	p.cls.crit_chance = c[4]
	p.lvl = 12
	p.rebuild_abilities()
	p.sync_bar()
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.auto_attack = false
	p.arriving = false
	p.buffs.clear()
	s.mobs.clear()
	s.spawns.clear()
	var at := s.paths.nearest_open(p, s.map.start + Vector2(0, -60))
	p.x = at.x
	p.y = at.y
	var sp := SpawnPoint.new()
	sp.type = &"beetle"
	sp.lv = Vector2i(12, 12)
	sp.x = p.x + 17
	sp.y = p.y
	var m := s.spawn(sp)
	m.maxhp = 90000.0
	m.hp = 90000.0
	m.stun = 99.0
	m.dir = -1
	if "stance" in c[3]:
		p.buffs[&"stance"] = 99.0
	if "hide" in c[3]:
		p.buffs[&"hide"] = 99.0
	if "root" in c[3]:
		m.root = 99.0
	if "dots" in c[3]:
		for id: StringName in [&"sicken", &"swarm"]:
			DotKinds.put(m, {"id": id, "name": String(id).capitalize(), "t": 30.0, "next": 20.0, "by": p.id, "dmg": 60.0})
	await _frames(20)
	slice.pops.clear()
	var got := []
	for go in 2:
		p.cds.clear()
		p.swing_t = 0.0
		p.gcd = 0.0
		while true:                                  # a miss shows nothing to check: again
			var n := s.time
			s.rng.seed_to(int(n * 1000.0) + 7)
			if s.rng.next() > 0.2:
				s.rng.seed_to(int(n * 1000.0) + 7)
				break
			await _frames(1)
		slice.router._send(Intent.cast_ability(c[2], m.id))
		for i in 42:
			await _frames(1)
			for q: Array in slice.pops._live:
				if not got.any(func(o: Array) -> bool: return is_same(o, q)):
					got.append(q)
					if q[4] == m.id and q[5] != &"":
						_said.get_or_add(c[0], []).append([q[5], (q[0] as Label).label_settings.font_color, (q[0] as Label).text])
			if out != "" and i % 2 == 0:
				await RenderingServer.frame_post_draw
				var mid: Vector2 = get_viewport().get_canvas_transform() * (slice.actors.view(m.id).feet() + Vector2(-8, -14))
				get_viewport().get_texture().get_image().get_region(Rect2i(Vector2i(mid) - Vector2i(110, 130), Vector2i(220, 190))).save_png(
					out.path_join("%s_%02d.png" % [c[0], go * 21 + i / 2]))
	var said: Array = _said.get(c[0], [])
	_ok(said.any(func(q: Array) -> bool: return q[0] == c[5] and q[1] == c[6]), "%s: %s, %s (%s)" % [c[0], c[5], c[6].to_html(false), said])
	_ok(said.all(func(q: Array) -> bool: return String(q[2]).is_valid_int()), "%s: only figures" % c[0])
	if "dots" in c[3]:
		_ok(said.filter(func(q: Array) -> bool: return q[0] == &"small" and q[1] == Pops.EXTRA).size() >= 2, "%s: every poison ticks again, small and orange" % c[0])
	p.cls.crit_chance = luck
