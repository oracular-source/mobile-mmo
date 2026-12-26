class_name Songs
extends RefCounted
## The Bard's songs (combat.js songPulse, update.js:93): up to two play at once and pulse together every few seconds, walking,
## fighting or sitting. A third takes the oldest one's place; tapping one that plays stops it, free and at once.

const AT_ONCE := 2
const REACH := 32.0
const PAST_REACH := 6.0              # RING1: a song reaches this far past where a big monster stops
const DISCORD_S := 3.5               # a little longer than a pulse, so it never drops between two
const SPRINT_S := 6.0                # what Crescendo makes of Song of Travel
const FINALE_STUN := 2.0             # ...and of Discord
const RUIN_STEP := 0.15              # Dirge of Ruin: more for every pulse in a row, five steps at most
const RUIN_MAX := 6
const TEMPO_STEP := 0.05             # Battle Tempo: how fast the swing speed builds, and how much it adds in all
const TEMPO_X := 0.3
const BLADE_REACH := 20.0


static func playing(p: PlayerModel, id: StringName) -> bool:
	return p.songs.has(id)


## The playing song of a sort (heal, dmg, speed, haste, discord), or null.
static func of_sort(p: PlayerModel, sort: String) -> AbilityDef:
	for id in p.songs:
		var a := p.ability(id)
		if a and a.params.get("song") == sort:
			return a
	return null


static func start(s: GameState, p: PlayerModel, a: AbilityDef) -> void:
	if p.songs.size() >= AT_ONCE:
		stop(s, p, p.songs[0])
	p.songs.append(a.id)
	if p.song_next <= 0.0:
		p.song_next = float(s.tuning.raw.SONG_EVERY)
	s.events.emit(&"song_on", {"player": p.id, "ability": a.id})
	pulse(s, p, a, 1.0)


static func stop(s: GameState, p: PlayerModel, id: StringName) -> void:
	p.songs.erase(id)
	s.events.emit(&"song_off", {"player": p.id, "ability": id})


static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	if not Combat.in_combat(s, p):
		p.tempo = 0.0                                 # Battle Tempo starts over each fight
	if p.songs.is_empty():
		return
	p.song_next -= dt
	if p.song_next > 0.0:
		return
	p.song_next += float(s.tuning.raw.SONG_EVERY)
	var power := 1.0
	if p.note_up:                                     # the Bard's passive: every second Slash readies a stronger pulse
		power = float(p.cls.passive.x)
		p.note_up = false
	for id: StringName in p.songs.duplicate():
		pulse(s, p, p.ability(id), power)


## What one pulse does. finale: Crescendo's big last one.
static func pulse(s: GameState, p: PlayerModel, a: AbilityDef, power: float, finale := false) -> void:
	var sort: String = a.params.song
	var mult := Rules.spell_power(p)
	s.events.emit(&"song_pulse", {"player": p.id, "ability": a.id, "song": sort, "power": power, "finale": finale,
		"radius": a.radius if a.radius > 0.0 else REACH})
	match sort:
		"heal":
			var h := Rules.js_round(Rules.ab_val(a, &"heal", p.lvl) * mult * power)
			Combat.heal(s, p, h, a.display_name)
			for f in Friends.near(s, p) if a.params.has("team") else []:
				if f.hp < f.max_hp():
					Combat.heal(s, f, maxi(1, Rules.js_round(h * float(a.params.team))), a.display_name, false, p.id)
			var q := Pets.main_summon(p)
			if q:
				Pets.heal(s, q, h, a.display_name)
		"dmg":
			_hurt(s, p, a, mult * power, finale, power > 1.0 and not finale)
		"discord":
			for m in _in_reach(s, p, a):
				m.discord = DISCORD_S
				if finale and m.def.rank != MonsterDef.Rank.BOSS:
					AbilityKinds.stun(s, m, FINALE_STUN * Rules.dur_x(m.lv - p.lvl))
		"speed":
			if finale:
				p.buffs[&"sprint"] = SPRINT_S
				s.events.emit(&"buff_on", {"player": p.id, "buff": &"sprint", "secs": SPRINT_S})
		"haste":
			var t := s.mob(p.target_id)
			if finale and t and not t.dead and p.dist_to(t) <= BLADE_REACH + t.pad():
				Combat.hit_mob(s, t, _slash(p) * 3.0 * (1.0 - t.def.armor), &"direct", a.display_name, p)


static func _in_reach(s: GameState, p: PlayerModel, a: AbilityDef) -> Array[MobModel]:
	var r := a.radius if a.radius > 0.0 else REACH
	return s.mobs.filter(func(m: MobModel) -> bool: return not m.dead and m.dist_to(p) <= maxf(r, m.reach() + PAST_REACH))


## Dirge: only what is already fighting and awake. Ruin builds on a monster that stays near; Requiem heals you on a kill.
static func _hurt(s: GameState, p: PlayerModel, a: AbilityDef, mult: float, finale: bool, boosted: bool) -> void:
	var near := _in_reach(s, p, a).filter(Pets.awake_and_fighting)
	var ruin := a.params.has("ruin")
	if ruin:
		for m in s.mobs:
			if not near.has(m):
				m.ruin = 0
	for m: MobModel in near:
		var x := 1.0
		if ruin:
			m.ruin = mini(RUIN_MAX, m.ruin + (0 if finale else 1))
			x += RUIN_STEP * maxi(0, m.ruin - 1)
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, m, Rules.ab_val(a, &"damage", p.lvl) * mult * x * roll * (1.0 - m.def.armor), &"song", a.display_name, p, false, boosted)
		if m.dead and a.params.has("requiem"):
			Combat.heal(s, p, Rules.js_round(p.max_hp() * float(a.params.requiem)), a.display_name)


## The main attack's plain damage, for the songs that lend it out.
static func _slash(p: PlayerModel) -> float:
	return Rules.at(p.main_attack(), p.main_attack().damage, p.lvl) * Rules.melee_power(p)


## Chant of Blades: a melee skill's wait is this share of the usual. Battle Tempo builds it up swing by swing.
static func swing_wait(s: GameState, p: PlayerModel) -> float:
	var chant := of_sort(p, "haste")
	if chant == null:                                 # a Bard beside you, at half strength
		return 1.0 - (1.0 - float(s.tuning.raw.HASTE.chant)) * Friends.song_share(s, p, "haste")
	var x := float(s.tuning.raw.HASTE.chant)
	if chant.params.has("tempo"):
		x -= TEMPO_X * p.tempo
		p.tempo = minf(1.0, p.tempo + TEMPO_STEP)
	return x


## Song of Travel: how much faster you run (less in a fight, so it helps you get away without making you uncatchable).
static func run_speed(s: GameState, p: PlayerModel) -> float:
	var share := 1.0 if of_sort(p, "speed") else Friends.song_share(s, p, "speed")
	if share <= 0.0:
		return 1.0
	var b: Dictionary = s.tuning.raw.BUFFX
	return 1.0 + ((float(b.travelFight) if Combat.in_combat(s, p) else float(b.travel)) - 1.0) * share


## Bladesong: while the chant plays, a swing also nicks one monster beside your target.
static func bladesong(s: GameState, p: PlayerModel, t: MobModel) -> void:
	var chant := of_sort(p, "haste")
	if chant == null or not chant.params.has("blade"):
		return
	for m in s.mobs:
		if m != t and Pets.awake_and_fighting(m) and m.dist_to(t) <= BLADE_REACH:
			Combat.hit_mob(s, m, _slash(p) * float(chant.params.blade) * (1.0 - m.def.armor), &"direct", "Bladesong", p)
			return
