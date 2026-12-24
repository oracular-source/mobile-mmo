extends SceneTree
## Every ability of every class whose kinds have rules is cast once (and once with each fork side on it), at a pack of
## three in the arena, with no script errors and with something to show for it. Quick: a second or two.
##   godot --headless --path godot -s res://game/tests/kinds_test.gd

const CLASSES := ["warrior", "paladin", "cleric", "druid", "shaman", "wizard", "ranger", "rogue", "monk", "necro",
	"enchanter", "magician", "shadowknight", "bard"]
const LEVEL := 15
# Casts that answer for a kind of their own: what must have been heard after it.
const SHOWS := {
	&"nuke": [&"hit"], &"stun": [&"stunned"], &"backstab": [&"backstab"], &"mark": [&"marked"], &"cleave": [&"hit"],
	&"dot": [&"dot_on"], &"root": [&"rooted"], &"snare": [&"snared"], &"slow": [&"slowed"], &"heal": [&"healed"],
	&"hot": [&"hot_on", &"healed"], &"canni": [&"mana_back"], &"ground": [&"ground_on", &"ground_tick", &"ground_off"],
	&"trap": [&"ground_on", &"ground_off"], &"blink": [&"blinked"], &"stealth": [&"buff_on"], &"evade": [&"lost_you"],
	&"buff": [&"buff_on"], &"taunt": [&"taunted"],
	&"pet": [&"pet_summoned", &"pet_swing"], &"petheal": [&"pet_healed"], &"petbuff": [&"buff_on"], &"detonate": [&"detonated", &"hit"],
	&"mez": [&"slept"], &"charm": [&"charmed", &"charm_broke"], &"fear": [&"feared"], &"decoy": [&"decoy_on", &"decoy_off"],
	&"feign": [&"feign_on", &"feign_off"], &"lifetap": [&"lifetap", &"healed"], &"song": [&"song_on", &"song_pulse"],
	&"crescendo": [&"song_pulse"],
}

## Counts script errors, which Godot only prints: a test that "passed" with errors in the log hasn't.
class ErrorCount:
	extends Logger
	var n := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool,
			_error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		n += 1


var errors := ErrorCount.new()
var tuning := RulesTuning.load_default()
var failed := 0
var skipped: Array[String] = []


func _initialize() -> void:
	OS.add_logger(errors)
	var n := 0
	for id: String in CLASSES:
		var cls: ClassDef = load("res://game/data/generated/classes/%s.tres" % id)
		for a in cls.abilities:
			if not AbilityKinds.has(a.kind.id):
				skipped.append("%s %s (%s)" % [id, a.id, a.kind.id])
				continue
			_cast_once(cls, a.id, {})
			n += 1
		for f in cls.forks:
			for o in f.options:
				if AbilityKinds.has(cls.ability(f.ability_id).kind.id):
					_cast_once(cls, f.ability_id, {f.level: String(o.id)})
					n += 1
	_small_rules()
	ok(errors.n == 0, "%d errors in the log" % errors.n)
	print("kinds: %d casts, %d failed; no rules yet: %s" % [n, failed, ", ".join(skipped) if not skipped.is_empty() else "none"])
	quit(1 if failed > 0 else 0)


func ok(good: bool, what: String) -> void:
	if not good:
		failed += 1
		printerr("FAILED: " + what)


## A fresh arena with a pack of beetles in reach, already in a fight (or not, for Hide).
func _stage(cls: ClassDef, forks: Dictionary, fight: bool, lv := LEVEL) -> Array:
	var s := GameState.new(tuning)
	s.rng.seed_to(7)
	s.set_map(GameMap.arena())
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, cls, lv, Vector2(208, 160))
	p.xp_frozen = true
	p.fork_pick = forks
	p.rebuild_abilities()
	for i in 3:
		var sp := SpawnPoint.new()
		sp.type = &"beetle"
		sp.x = p.x + 12.0 + i * 4.0
		sp.y = p.y + i * 6.0
		sp.lv = Vector2i(lv, lv)
		sp.no_respawn = true
		var m := s.spawn(sp)
		m.hp = m.maxhp * 4.0                          # nothing dies before it has shown what it does
		m.dir = -1
		if fight:
			Combat.engage(s, m, p)
	p.target_id = s.mobs[0].id
	return [s, auth, p]


func _cast_once(cls: ClassDef, ab_id: StringName, forks: Dictionary) -> void:
	var a0: AbilityDef = cls.ability(ab_id)
	var st := _stage(cls, forks, a0.kind.id != &"stealth")
	var s: GameState = st[0]
	var auth: HostAuthority = st[1]
	var p: PlayerModel = st[2]
	var a := p.ability(ab_id)
	var what := "%s %s%s" % [cls.id, ab_id, " fork %s" % forks if not forks.is_empty() else ""]
	var heard := {}
	s.events.listen(func(kind: StringName, d: Dictionary) -> void: heard[kind] = d)
	p.hp = p.max_hp() * 0.7
	p.mp = p.max_mp() * 0.7
	var mp0 := p.mp
	if a.kind.id == &"backstab":
		s.mobs[0].dir = 1
		s.mobs[0].x = p.x + 12.0                      # its back to you
	_give_what_it_needs(s, p, a)
	var why := &"x"
	for tries in 6:                                  # a miss is fair; try again
		p.cds.clear()
		p.gcd = 0.0
		p.swing_t = 0.0
		why = Cast.try_cast(s, p, a, Cast.Source.BOT)
		var bar := a.cast_time
		while bar > -0.1:
			p.stun_t = 0.0
			for m in s.mobs:
				m.atk = 9.0                           # no hits taken while the bar fills
			auth.step(GameState.TICK)
			bar -= GameState.TICK
		if why != &"" or not heard.has(&"miss") or a.kind.id == &"cleave":
			break
		heard.erase(&"miss")
	ok(why == &"", "%s was refused: %s" % [what, why])
	if a.mana > 0.0 and a.kind.id != &"canni":
		ok(p.mp < mp0, what + " cost no mana")
	for t in int(30.0 * (Rules.at(a, a.duration, p.lvl) + 2.0 if a.duration.size() > 0 and a.duration[0] < 100.0 else 9.0 if a.kind.id == &"feign" else 2.0)):
		auth.step(GameState.TICK)
	var shows: Array = SHOWS[a.kind.id]
	if a.kind.id == &"cleave" and a.damage.is_empty():   # Color Flash only stuns
		shows = [&"stunned"]
	for kind: StringName in shows:
		ok(heard.has(kind) or (kind == &"stunned" and heard.has(&"blinded")), "%s: no %s" % [what, kind])


## Some work on what you already have out: a pet, a song.
func _give_what_it_needs(s: GameState, p: PlayerModel, a: AbilityDef) -> void:
	if a.kind.id in [&"petheal", &"petbuff", &"detonate"] or a.params.has("shroud"):
		for b: AbilityDef in p.abilities.values():
			if b.kind.id == &"pet":
				Pets.summon(s, p, b.params.get("pet", {}))
				return
	if a.kind.id == &"crescendo":
		p.songs = [&"dirge", &"smend"]


## A few rules a cast alone doesn't show.
func _small_rules() -> void:
	var load_cls := func(id: String) -> ClassDef: return load("res://game/data/generated/classes/%s.tres" % id)

	var st := _stage(load_cls.call("druid"), {}, true)
	var s: GameState = st[0]
	var p: PlayerModel = st[2]
	ok(Rules.mana_cost(tuning, p.cls, p.ability(&"rot"), 1) == 8.0, "a level 1 cost is the plain one")
	ok(Rules.mana_cost(tuning, p.cls, p.ability(&"rot"), 15) == 19.0, "Creeping Rot costs 19 at level 15, not %s" % Rules.mana_cost(tuning, p.cls, p.ability(&"rot"), 15))
	p.mp = 1.0
	ok(Cast.check(s, p, p.ability(&"rot")) == &"no_mana", "no mana, no cast")

	st = _stage(load_cls.call("rogue"), {}, false)
	s = st[0]
	p = st[2]
	p.buffs[&"hide"] = 99.0
	for i in 60:
		(st[1] as HostAuthority).step(GameState.TICK)
	ok(s.mobs.all(func(m: MobModel) -> bool: return m.state == &"idle"), "nothing notices a hidden Rogue")
	var heard := {}
	s.events.listen(func(kind: StringName, d: Dictionary) -> void: heard[kind] = d)
	Cast.try_cast(s, p, p.main_attack(), Cast.Source.BOT)
	ok(heard.has(&"backstab") and heard.backstab.from_hide and not p.hidden(), "Stab out of Hide opens with Backstab")

	st = _stage(load_cls.call("cleric"), {}, true)
	s = st[0]
	p = st[2]
	p.buffs[&"aura"] = 5.0
	var hp0 := p.hp
	for i in 20:
		Combat.hurt_player(s, s.mobs[0], p)
	ok(p.hp == hp0, "Divine Aura stops every hit")
	ok(Cast.check(s, p, p.ability(&"smite")) == &"in_aura", "and you can't attack in it")

	st = _stage(load_cls.call("wizard"), {}, true)
	s = st[0]
	p = st[2]
	p.buffs[&"mshield"] = 9.0
	p.mana_soak = 2.5
	hp0 = p.hp
	var mp0 := p.mp
	Combat.hurt_player(s, s.mobs[0], p)
	ok(p.hp == hp0 and p.mp < mp0, "Mana Shield takes it out of your mana")

	st = _stage(load_cls.call("ranger"), {}, true)
	s = st[0]
	p = st[2]
	for i in 3:
		p.cds.clear()
		p.gcd = 0.0
		Cast.try_cast(s, p, p.ability(&"trap"), Cast.Source.BOT)
	ok(s.grounds.size() == 2, "two traps at most")
	Combat.player_die(s, p, s.mobs[0])
	ok(s.grounds.is_empty() and p.buffs.is_empty(), "dying takes your traps and buffs with you")
