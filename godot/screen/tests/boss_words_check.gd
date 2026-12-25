extends Node
## Every boss, reached through the Dev menu's list and fought for real by someone who can't die, headless (not exported):
##   godot --headless --path godot res://screen/tests/boss_words_check.tscn
## Prints what the log said and which sounds and songs played, so a missing word, a bad field or a warning shows.

const FILE := "user://boss_words_save.json"
const SECS := {&"gnaw": 25.0, &"boss1": 45.0, &"boarboss": 45.0, &"prior": 60.0, &"bellringer": 60.0, &"iris": 220.0}
const FAST := 6                       # rules ticks per frame
var slice: Node
var said: Array = []
var heard := {}
var songs: Array = []


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	for i in 20:
		await get_tree().process_frame
	var s: GameState = slice.state
	for type: StringName in DevTools.BOSSES:
		slice.hud.bosses.open()
		slice.hud.bosses.visible = false
		slice.hud.bosses.picked.emit(type)
		for i in 20:
			await get_tree().process_frame
		said = []
		heard = {}
		songs = []
		await _fight(s, type)
		print("== %s in %s\n   said: %s\n   heard: %s\n   songs: %s" % [type, s.map.id, "\n         ".join(said), heard.keys(), songs])
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _fight(s: GameState, type: StringName) -> void:
	var p := s.player(slice.me)
	var t := 0.0
	var began: float = slice.sound.voices.now
	var last := ""
	var over := 0.0                      # real seconds since he fell: his last sounds come on their own clock
	while t < SECS[type] or over < 2.5:
		if t >= SECS[type]:
			over += get_process_delta_time()
		p.hp = maxf(p.hp, p.max_hp() * 0.9)
		var m: MobModel = null
		for o in s.mobs:
			if not o.dead and (o.type == type or type == &"iris" and o.boss) and (m == null or o.type == type):
				m = o
		if m:
			if p.dist_to(m) > 40.0 and p.goal == Vector2.INF:
				slice.auth.submit(p.id, Intent.move_to(m.pos()))
			if p.dist_to(m) < 60.0:
				Combat.hit_mob(s, m, m.maxhp * FAST * GameState.TICK / 28.0, &"direct", "Strike", p)
				if randf() < 0.02:
					m.stun = 0.5
		for i in FAST if over == 0.0 else 0:
			slice.auth.step(GameState.TICK)
			t += GameState.TICK
		await get_tree().process_frame
		for l: Array in slice.hud._lines:
			if l[0] != last and not l[0] in said:
				said.append(l[0])
				last = l[0]
		for id: String in slice.sound.voices._defs:
			if slice.sound.voices._defs[id].clock.at > began:
				heard[id] = true
		var cur: Variant = slice.sound.music._cur
		if cur and (songs.is_empty() or songs[-1] != cur.data.piece):
			songs.append(cur.data.piece)
