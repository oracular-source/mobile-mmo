class_name SpellInfo
extends RefCounted
## What an ability really does, in plain words and numbers, for the spell card (js/spellinfo.js spellInfo). Text only, no
## drawing. Every number comes from the ability's record and the rules' own formulas and constants (Rules, RulesTuning, the
## kinds), so the card can't drift from the fight. Held to the web's text for every ability by tools/godot_spellinfo_compare.py.
##   var i := SpellInfo.new(state, player, ability, level)     i.what, i.rows [[label, text]], i.rules, i.common

const NEVER_ENDS := 9999.0               # a buff this long lasts until you die

var what := ""
var rows: Array = []                     # [label, text]
var rules: Array[String] = []
var common: Array[String] = []           # rules every ability of its sort shares

var _s: GameState
var _t: RulesTuning
var _p: PlayerModel
var _a: AbilityDef
var _q: Dictionary                       # the ability's own extras, by their web names
var _lv: int
var _power: float                        # STR or INT from gear
var _scales := false                     # a number here grows with that power
var _dur: float
var _area := ""
var _stack := ""


func _init(s: GameState, p: PlayerModel, a: AbilityDef, lv: int) -> void:
	_s = s
	_t = s.tuning
	_p = p
	_a = a
	_q = a.params
	_lv = lv
	_power = Rules.power(p, a)
	_dur = Rules.at(a, a.duration, lv)
	_kind()
	_shared()


## An ability with one side of a skill choice laid on its base, without touching the real one.
static func with_side(p: PlayerModel, f: ForkDef, o: ForkOptionDef) -> AbilityDef:
	return p.cls.ability(f.ability_id).with_overrides(o.overrides)


## What a side changes: rows whose text differs from the base ability at the same level, and rules it adds (forkDiff).
static func changes(s: GameState, p: PlayerModel, f: ForkDef, o: ForkOptionDef, lv: int) -> Array:
	var was := SpellInfo.new(s, p, p.cls.ability(f.ability_id), lv)
	var now := SpellInfo.new(s, p, with_side(p, f, o), lv)
	var old := {}
	for r: Array in was.rows:
		old[r[0]] = r[1]
	var out := []
	for r: Array in now.rows:
		if old.get(r[0]) != r[1]:
			out.append([r[0], (old[r[0]] + " → " if old.has(r[0]) else "new: ") + r[1]])
	for t in now.rules:
		if not was.rules.has(t):
			out.append(["New", t])
	return out


# ---------- Numbers as words ----------

## A number the way the web writes it: no ".0", no long tails.
static func _n(x: Variant) -> String:
	var v := float(x)
	return str(int(v)) if v == floorf(v) else String.num(v, 4)


static func _whole(x: float) -> String:
	return str(Rules.js_round(x))


static func _secs(x: Variant) -> String:
	return _n(Rules.js_round(float(x) * 10.0) / 10.0) + "s"


static func _pct(x: float) -> String:
	return str(Rules.js_round(x * 100.0)) + "%"


static func _tiles(px: Variant) -> String:
	var t := Rules.js_round(float(px) / GameMap.T * 10.0) / 10.0
	return _n(t) + (" tile" if t == 1.0 else " tiles")


## Low to high of one roll; each hit is rounded and at least 1.
func _roll(v: float, which := "hit") -> String:
	var r: Array = _t.raw.ROLL[which]
	var lo := maxi(1, Rules.js_round(v * float(r[0])))
	var hi := maxi(1, Rules.js_round(v * float(r[1])))
	return str(lo) if lo == hi else "%d–%d" % [lo, hi]


## How often something ticks in `secs` when the first tick comes after `first` and then every `every` seconds. A tick due on
## the very moment the effect ends still lands.
static func _ticks(secs: float, first: float, every: float) -> int:
	return 0 if secs + 1e-6 < first else floori((secs - first) / every + 1e-6) + 1


# ---------- Its numbers at this level ----------

func _on(key: String) -> bool:
	return true if _q.get(key) else false


func _f(key: String, or_else := 0.0) -> float:
	return float(_q.get(key, or_else))


## Its damage, heal or a snare's ticks, with your power.
func _hit(key: StringName) -> float:
	_scales = true
	return Rules.ab_val(_a, key, _lv) * _power


func _extra(key: String) -> float:
	return Rules.extra(_a, key, _lv)


## An extra that grows with your power too.
func _strong(key: String) -> float:
	_scales = true
	return _extra(key) * _power


func _row(label: String, text: String) -> void:
	rows.append([label, text])


func _rule(text: String, if_so := true) -> void:
	if if_so:
		rules.append(text)


func _x(name: String) -> float:
	return float(_t.raw.XR[name])


func _undead() -> void:
	if _on("undead"):
		_rule("Undead take " + _n(_q.undead) + "× damage" + (" (living mobs take the normal amount)." if _a.kind.id == &"nuke" and _f("undead") == 2.0 else "."))


## Does any ability you know by now fit?
func _know(ok: Callable) -> bool:
	return _p.abilities.values().any(func(b: AbilityDef) -> bool: return b.level <= _lv and ok.call(b))


# ---------- What each kind says ----------

func _kind() -> void:
	match _a.kind.id:
		&"nuke", &"stun": _say_hit()
		&"backstab": _say_backstab()
		&"lifetap": _say_lifetap()
		&"cleave": _say_cleave()
		&"heal": _say_heal()
		&"hot": _say_hot()
		&"dot": _say_dot()
		&"root": _say_root()
		&"snare", &"slow": _say_snare()
		&"buff": _say_buff()
		&"petbuff": _say_petbuff()
		&"pet": _say_pet()
		&"petheal": _say_petheal()
		&"detonate": _say_detonate()
		&"feign": _say_feign()
		&"mez": _say_mez()
		&"ground": _say_ground()
		&"trap": _say_trap()
		&"song": _say_song()
		&"stealth", &"evade", &"fear", &"charm", &"taunt", &"decoy", &"mark", &"canni", &"crescendo", &"blink": _say_small()
		_: what = _a.tag


func _say_hit() -> void:
	var n := int(_q.get("hits", 1))
	var stun := _a.kind.id == &"stun"
	var v := _hit(&"damage")
	what = "Hits your target and stuns it: it can't move, attack or cast." if stun else \
		"A big hit that is made for a frozen (rooted) target." if _on("shatter") else \
		"Two quick stabs, each with its own roll and crit." if n == 2 and _on("swap2") else \
		"Several quick hits on your target, each with its own roll and crit." if n > 1 else \
		"Leap to your target and kick it." if _on("dash") else \
		"Throws a knife at your target that skips on to other mobs fighting you." if _on("bounce") else "Hits your target."
	_rule("The second dagger goes to a weaker mob right next to you if one has less health left than your target.", n == 2 and _on("swap2"))
	if _on("bounce"):
		var b: Dictionary = _q.bounce
		_rule("Bounces to up to %s other mobs already fighting you within %s of the target, for %s (%s) each. Never pulls mobs that aren't fighting you."
			% [_n(b.n), _tiles(b.r), _pct(b.x), _roll(v * float(b.x))])
	if v > 0.0 and not _on("shatter"):
		_row("Damage per hit" if n > 1 else "Damage", _roll(v) + (" × %d hits" % n if n > 1 else ""))
	if _on("shatter"):
		_row("On a frozen target", _roll(v))
		_row("On anything else", "%s (%s)" % [_roll(v * HitKinds.NOT_FROZEN), _pct(HitKinds.NOT_FROZEN)])
		_rule("A frozen (rooted) target takes the full hit and the freeze breaks.")
	if stun:
		_row("Stun", _secs(Rules.at(_a, _p.cls.ability(_a.id).duration, _lv) if _on("blind") else _dur))
		_stack = "Recast sets the stun again (no stacking)."
		_rule("A stun stops a mob's spell (interrupt).")
	_rule("Never misses, so it always breaks a cast.", _on("sure"))
	_rule("Chill: each hit slows the mob %s more (up to %d stacks, %s), fading %ss after your last one."
		% [_pct(_t.chill), _t.chill_max, _pct(_t.chill * _t.chill_max), _n(_t.chill_secs)], _on("chill"))
	if _on("vsRoot"):
		_rule("Hits %s harder on an enemy held by roots%s" % [_pct(_f("vsRoot") - 1.0),
			", %s harder on a snared or slowed one (the bigger one counts)." % _pct(_f("vsSnare") - 1.0) if _on("vsSnare") else "."])
	_rule("Fires the moment you tap it, even mid-swing (no global wait).", _a.off_gcd)
	if _on("battleX"):
		_rule("In Battle Stance it hits %s harder; in Defensive Stance the stun lasts %s longer." % [_pct(_f("battleX") - 1.0), _pct(_f("defStun", 1.0) - 1.0)])
	if _on("hitSlow"):
		_rule("Each hit slows the enemy's attacks by %s for %ss (not on top of a stronger slow)." % [_pct(1.0 - 1.0 / float(_q.hitSlow.x)), _n(_q.hitSlow.dur)])
	if String(_a.id) == _p.cls.passive.get("main", ""):
		_rule(_p.cls.passive.text)
	var combo: Dictionary = _p.cls.params.get("combo", {})
	if combo.has("cut") and String(_a.id) == combo.main:
		var cuts: Array = combo.cut.keys().map(func(k: String) -> String:
			var b := _p.ability(StringName(k))
			return "%ss off %s" % [_n(combo.cut[k]), b.display_name if b else k])
		_rule("Each hit that lands takes %s's cooldown." % ", ".join(cuts))
	if String(_a.id) in combo.get("by", []):
		_rule("Your next skill is quicker: you wait %ss after it instead of %ss. That skill doesn't set it up again." % [_n(combo.gcd), _n(_t.gcd)])
	_rule("You leap next to the target first (stops at walls).", _on("dash"))
	_rule("Knocks the mob back %s (not bosses)." % _tiles(_f("knock")), _on("knock"))
	if _on("petHeal"):
		_row("Heals your pet", _whole(_strong("petHeal")))
	if _on("shot"):
		var w: ItemDef = Bags.item(_p.worn[&"weapon"].id) if _p.worn.has(&"weapon") else null
		_rule("Shoot while walking. With no bow you throw a rock: same damage." if w and w.weapon_type == &"bow" else "You have no bow: you throw a rock. Same damage.")
	_rule("Costs %s of your max health (%s now). Needs more health than that to use." % [_pct(_f("hpCost")), _whole(_max_hp() * _f("hpCost"))], _on("hpCost"))
	_rule("The punches go round every mob within %s of you, your target first." % _tiles(_f("spread")), _on("spread"))
	_rule("Landing stuns every mob within %s for %s (half on bosses)." % [_tiles(_f("craneR")), _secs(_f("crane"))], _on("crane"))
	_rule("If the mob dies within %ss, Flying Kick is ready again." % _n(_f("tiger")), _on("tiger"))
	if _on("burstR"):
		_rule("Splashes %s (%s) onto every mob within %s of the target and chills them." % [_pct(_f("burstX")), _roll(v * _f("burstX")), _tiles(_f("burstR"))])
	if _on("bombDot"):
		var tk := _ticks(HitKinds.BOMB_SECS, _t.dot_tick, _t.dot_tick)
		var burn := _strong("bombDot")
		_rule("Then burns %s every %ss for %ss (%d ticks, %s), then explodes for %s on every mob within %s (early if the mob dies)."
			% [_whole(burn), _n(_t.dot_tick), _n(HitKinds.BOMB_SECS), tk, _whole(burn * tk), _whole(_strong("bombBoom")), _tiles(_f("bombR"))])
	_rule("The target hits %s softer for %ss." % [_pct(1.0 - _f("weak")), _n(_f("weakT"))], _on("weak"))
	_rule("Also hits and stuns every other mob in front of you within %s (stun %s as long)." % [_tiles(_f("sweep")), _pct(_f("sweepX"))], _on("sweep"))
	_rule("With another mob fighting you: a %s sleep instead, broken by any damage (not on bosses). Alone or on a boss: the normal stun." % _secs(_dur), _on("blind"))
	_rule("Your next %s Backstabs work from any side (for %ss)." % [_n(_f("kidney")), _n(HitKinds.KIDNEY_SECS)], _on("kidney"))
	_undead()
	_rule("Each hit lands on its own frame of the move.", n > 1 and _on("beat"))


func _say_backstab() -> void:
	var v := _hit(&"damage")
	what = "A big stab in the back. Only works from behind, from Hide, or on a stunned or Evaded target."
	_row("From behind", _roll(v * 2.0, "soft") + " (2×, or the target stunned or Evaded)")
	_row("From Hide", _roll(v * 3.0, "soft") + " (3×, never misses)")
	_rule("Attacking from Hide with your main attack opens with Backstab when it's ready.")


func _say_lifetap() -> void:
	var v := _hit(&"damage")
	var share := _f("tapHeal", _t.raw.LIFETAP_HEAL)
	what = "Hits your target and heals you for part of the damage."
	_row("Damage", _roll(v))
	_row("Heals you", "%s of the damage dealt (%s)" % [_pct(share), _roll(v * share)])
	_rule("Your skeleton(s) heal for %s of what it heals you." % _pct(_f("petTap")), _on("petTap"))
	_rule("A second mob within %s of the target takes %s." % [_tiles(_x("twin")), _pct(_f("twin"))], _on("twin"))


func _say_cleave() -> void:
	var v := _hit(&"damage")
	var one := _on("single")
	var hurts := not _a.damage.is_empty()
	what = "Stuns every mob around you (it can wake and pull mobs that weren't fighting)." if not one and not hurts and _on("stun") else \
		("One heavy hit on the target next to you" if one else "Hits every mob around you") + (
		" and heals you a share of your health, more with more mobs." if _on("drain") else
		(" and heals you." if one else " and heals you for each mob hit.") if _on("tapPer") else
		" and freezes them in place." if _on("root") else " and stuns them." if _on("stun") else ".")
	if hurts:
		_row("Damage per mob", _roll(v))
	if _on("mainX"):
		_row("On your target", _roll(v * _f("mainX")))
		_row("On the others", _roll(v * _f("sideX")))
	if _on("stun"):
		_row("Stun", _secs(_extra("stun")))
	if _on("root"):
		_row("Freeze (root)", _secs(_extra("root")))
	if _on("tapPer"):
		_row("Heals you", _whole(_strong("tapPer")) + " per mob hit")
	if _on("drain"):
		var d: Array = _q.drain
		_row("Heals you", "%s of your max health with one mob near you, +%s per extra mob, up to %s (%d+ mobs)"
			% [_pct(d[0]), _pct(d[1]), _pct(d[2]), Rules.js_round((d[2] - d[0]) / d[1]) + 1])
		_rule("Resisted mobs still count toward the heal.")
	if not one:
		_area = "Every mob within %s of you%s" % [_tiles(_a.radius), " (plus its reach)" if _a.melee else ""]
	_rule("Needs two or more mobs next to you.", _on("need2"))
	_rule("Needs your target next to you.", one or _on("needT"))
	_rule("Cracks your target's armor: +20%% damage taken for %ss." % _n(_f("crack")), _on("crack"))
	_rule("%s× threat on every mob hit." % _n(_f("threatX")), _on("threatX"))
	_rule("In Battle Stance, stunned mobs take %s more (Shield Bash, then Cleave)." % _pct(_f("vsStun") - 1.0), _on("vsStun"))
	_rule("Knocks mobs back %s (not bosses)." % _tiles(_f("knock")), _on("knock"))
	_rule("Heals you %s of the damage dealt." % _pct(_f("healPct")), _on("healPct"))
	_undead()
	_rule("Each mob rolls its own resist.")


func _say_heal() -> void:
	if _on("full"):
		what = "Heals you (or the player you picked in a group) to full health."
		_row("Healing", "Full (%s)" % _n(_max_hp()))
		_rule("Can't crit.")
	else:
		var v := _hit(&"heal")
		what = "Heals you (or the player you picked in a group)."
		_row("Healing", _roll(v, "soft"))
		_row("Crit heal", "%s (%s chance)" % [_roll(v * _t.crit_x, "soft"), _pct(Rules.crit_chance(_p))])
	if _on("holy"):
		_rule("Holy: %s of the heal (%s) burns every undead fighting within %s of you." % [_pct(_f("holy")), _whole(_hit(&"heal") * _f("holy")), _tiles(HealKinds.HOLY_REACH)])
	_rule("Healing past full becomes a shield for %ss." % _n(HealKinds.SHIELD_SECS), _on("overShield"))


func _say_hot() -> void:
	var per := _hit(&"heal")
	var tk := _ticks(_dur, _t.hot_tick, _t.hot_tick)
	what = "Heals you (or the player you picked in a group) a little every %ss." % _n(_t.hot_tick)
	_row("Healing per tick", _roll(per, "soft"))
	_row("Total", "≈%s over %s (%d ticks)" % [_whole(per * tk), _secs(_dur), tk])
	_stack = "Recast restarts it (one at a time)."
	_rule("Holy: each tick burns undead fighting within %s for %s." % [_tiles(HealKinds.HOLY_REACH), _whole(per * _f("holy"))], _on("holy"))
	_rule("Radiant: each tick also burns living mobs near you for %s of that." % _pct(_f("holyAll")), _on("holyAll"))
	_rule("While it lasts, the next big hit on you (a tenth of your health or more) is blocked.", _on("ward"))
	_rule("Heal ticks can't crit.")


func _say_dot() -> void:
	var per := _hit(&"damage")
	var tk := _ticks(_dur, _t.dot_tick, _t.dot_tick)
	what = "Poisons your target: it takes damage every %ss." % _n(_t.dot_tick)
	_row("Damage per tick", _roll(per, "soft"))
	_row("Total", "≈%s over %s (%d ticks), ≈%s with crits" % [_whole(per * tk), _secs(_dur), tk,
		_whole(per * tk * (1.0 + Rules.crit_chance(_p) * (_t.crit_x - 1.0)))])
	_stack = "Stacks up to %s times on one mob; past that a recast replaces the oldest." % _n(_f("stack")) if _on("stack") else "Recast replaces it (restarts the timer; no stacking)."
	var more := float(_p.cls.params.get("dotStack", 0.0))
	if more > 0.0:
		var c := int(_q.get("cnt", 1))
		_row("With another DoT on", _roll(per * (1.0 + more), "soft") + " per tick")
		_rule("Shaman: each DoT ticks %s harder for every other DoT on the same mob%s." % [_pct(more), " (this one counts as %d for the others)" % c if c > 1 else ""])
	_rule("Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.")
	_rule("When the mob dies, the rest jumps to the nearest mob fighting you (within %s)." % _tiles(DotKinds.LEAPS), _on("leap"))
	_rule("Also lands on up to %s mobs within %s of the target, at %s." % [_n(_f("spores")), _tiles(DotKinds.SPREADS), _pct(_f("sporeX"))], _on("spores"))
	_rule("The mob hits %s softer while it lasts." % _pct(1.0 - _f("weak")), _on("weak"))
	_rule("Your Siphon heals %s× off a mob with it." % _n(_f("wither")), _on("wither"))
	_rule("From Hide: stops the mob's spell, delays its next one by %ss, and bleeds %s×." % [_n(DotKinds.GARROTE_PUSH), _n(_f("garrote"))], _on("garrote"))
	_rule("Uses STR (a bleed).", _a.melee)


func _say_root() -> void:
	what = "Holds your target in place: it can't walk, but it can still swing and cast."
	_row("Hold", _secs(_dur))
	_stack = "Recast sets it again."
	_rule("Each direct hit on it has a 1 in %d chance to break it. DoT ticks never do." % Rules.js_round(1.0 / _f("brk", _t.root_break)))
	_rule("Shatter does its full hit on a frozen target (and breaks it).", _know(func(b: AbilityDef) -> bool: return b.params.has("shatter")))


func _say_snare() -> void:
	var slow := _a.kind.id == &"slow"
	what = "Your target swings slower (it still runs at full speed)." if slow else \
		"Slows your target's walking to %s speed.%s" % [_pct(_t.snare_keep), " It also attacks and casts slower." if _on("aslow") else ""]
	_row("Duration" if slow else "Slow", _secs(_dur))
	var ax := _f("aslowX", 1.4) if slow else _f("slowX", _t.aslow_default) if _on("aslow") else 0.0
	if ax > 0.0:
		_row("Attack slow", "attacks %s slower (swing every %s instead of %s)" % [_pct(1.0 - 1.0 / ax), _secs(_t.mob_swing * ax), _secs(_t.mob_swing)])
	_rule("Also slows its spellcasting by as much.", _on("aslow") and not _on("swingOnly"))
	if _on("defSlowX"):
		_rule("In Defensive Stance it slows swings %s and bleeds half as much." % _pct(1.0 - 1.0 / _f("defSlowX")))
	if not _a.damage.is_empty():
		_row("Damage", _roll(_hit(&"damage")))
	_rule("A bow shot (with no bow, a thrown rock: same numbers).", _on("bow"))
	if _on("dot"):
		var per := _hit(&"dot")
		var tk := _ticks(_dur, _t.dot_tick, _t.dot_tick)
		_row("Damage per tick", _roll(per, "soft"))
		_row("Total", "≈%s over the snare (%d ticks)" % [_whole(per * tk), tk])
		_rule("Also ticks like a DoT while the snare holds (its own DoT: stacks with your others).")
	if _on("thorns"):
		_rule("Thorns: %s every %ss while it walks (not while it stands and swings)." % [_whole(_strong("thorns")), _n(_t.dot_tick)])
	if _on("splash"):
		_rule("Also %s every mob within %s of your target%s." % ["slows" if slow else "snares", _tiles(_f("splash")), " for %s as long" % _pct(_f("splashX")) if _on("splashX") else ""])
	_rule("Slowed mobs take %s× from Mind Rot." % _n(_f("deepSlow")), _on("deepSlow"))
	_rule("You get %s of your mana back every second while it lasts." % _pct(_f("drain")), _on("drain"))
	_stack = "Recast sets it again (no stacking)."
	_rule("Lasts longer on lower-level mobs, shorter on higher ones.")


func _buff_words() -> String:
	var stance := _pct(1.0 - _f("stanceX", _t.stance_take))
	match _a.buff:
		&"bark": return "You take %s less damage from every hit." % _pct(1.0 - Rules.BARK_TAKE)
		&"stance":
			if _a.toggle:
				return "Tap to switch between Battle Stance and Defensive Stance. In Defensive you take %s less damage from every hit and build double threat. In Battle your skills hit harder." % stance
			return "You take %s less damage from every hit.%s" % [stance, " Your melee hits %s softer." % _pct(1.0 - _f("stanceHit")) if _on("stanceHit") else ""]
		&"aura": return "Nothing can hurt you. You can't attack either (heals and buffs still work)."
		&"mshield": return "Hits take your mana first: each mana point soaks %s damage. It collapses when your mana runs out." % _n(_f("soak", 1.0))
		&"sprint": return "You run %s faster." % _pct(Rules.SPRINT_X - 1.0)
		&"fshield": return "Every mob that hits you in melee takes damage back."
		&"thornskin": return "Whatever hits the one wearing it takes thorn damage back."
		&"bones": return "Bones soak the next %s hits on you, then fall apart." % _n(_f("soakHits", 3.0))
		&"link": return "Your pet takes half of every melee hit on you (needs a pet out)."
		&"ward": return "+%s armor and +%s max health." % [_n(Rules.WARD_AC), _pct(Rules.WARD_HP - 1.0)]
		&"rapid": return "Shoot fires %d× as fast." % Rules.js_round(1.0 / _t.rapid_x)
		&"deflect": return "Every melee hit on you misses."
	return "A buff on you."


func _say_buff() -> void:
	what = _buff_words()
	if _a.toggle:
		_row("Lasts", "until you tap it again")
		_rule("Battle: Strike +15%, Shield Bash +15%, Cleave +30% on stunned mobs, Hamstring bleeds fully. Defensive: Shield Bash stuns 30% longer, Hamstring slows swings more (half the bleed).")
		_rule("Fires the moment you tap it, even mid-swing. %ss between swaps." % _n(_a.cooldown_at(_p.lvl)))
	else:
		_row("Lasts", "until you die" if _dur >= NEVER_ENDS else _secs(_dur))
	if _on("val"):
		_row("Burn on attackers (pet)" if _on("onPet") else "Burn back per hit" if _a.buff == &"fshield" else "Damage back per hit", _roll(_strong("val"), "soft"))
	_rule("Goes on your pet (on you when no pet is out).", _on("onPet"))
	_rule("In a group: also lands on players near you.", _a.buff in [&"bark", &"ward"])      # net.js GROUP_BUFFS
	_rule("In a group: goes on the player you picked (tap them, like for a heal); otherwise on you.", _on("ally"))
	if _on("soakHits"):
		_row("Soaks per hit", "up to " + _whole(_strong("soakEach")))
		_row("Hits", _n(_f("soakHits")))
		_rule("Ends after %s hits or when the time runs out, whichever comes first. Works on spell bolts too." % _n(_f("soakHits")))
	if _on("retal"):
		_rule("Retaliation: every hit you take strikes back for %s." % _whole(_extra("retal") * Rules.melee_power(_p)))
	if _on("shelter"):
		_rule("You also heal %s every %ss while it lasts." % [_whole(_strong("shelter")), _n(_t.hot_tick)])
	if _on("wrath"):
		_rule("When it ends, holy light hits every mob within %s for %s (1.5× on undead)." % [_tiles(_f("wrathR")), _whole(_strong("wrath"))])
	_stack = "Recast refreshes it."
	_rule("Lasts until you die.", _dur >= NEVER_ENDS)


func _say_petbuff() -> void:
	what = "Your pet attacks %s faster." % _pct(_f("petHaste", 1.3) - 1.0)
	_row("Lasts", _secs(_dur))
	_rule("Your pet loses %s of its health every second while it lasts." % _pct(_f("petDrain")), _on("petDrain"))
	_rule("Your pet's hits splash %s onto mobs within %s of its target." % [_pct(_f("petSplash")), _tiles(Pets.SPLASH_REACH)], _on("petSplash"))
	_rule("Needs a pet out.")


func _say_pet() -> void:
	var def: Dictionary = _q.get("pet", _t.raw.SKELETON)
	var who := str(def.name)
	var both := " each" if def.has("pair") else ""
	var health := Rules.js_round(float(def.hp[0]) + float(def.hp[1]) * _lv)
	var hit := (float(def.dmg[0]) + float(def.dmg[1]) * _lv) * _pet_power()
	var rate := float(def.get("atk", 1.8))
	what = "Raises two skeletons that fight for you." if def.has("pair") else \
		"Summons %s %s that fights for you and holds mobs on itself." % ["an" if who.left(1).to_lower() in "aeiou" else "a", who]
	_row("Pet health", str(health) + both)
	_row("Pet hit", "%s every %s (≈%s/s)" % [_roll(hit, "pet"), _secs(rate), _n(Rules.js_round(hit / rate * 10.0) / 10.0)])
	_row("Pet armor", _n(float(def.ac) + _lv))
	if def.has("life"):
		_row("Lasts", _secs(def.life))
	_rule("One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds %s pet damage a point." % _pct(Pets.DAMAGE_PER_INT))
	_rule("Its hits count %s× for threat, so mobs turn to it." % _n(def.get("threat", 3)))
	if def.has("burn"):
		var b: Dictionary = _t.raw.PET_BURN
		_rule("Each hit sets the mob burning: %s a tick, %d ticks over %ss (refreshed by each hit)."
			% [_whole(float(def.burn[0]) + float(def.burn[1]) * _lv), _ticks(b.t, b.first, _t.dot_tick), _n(b.t)])
	if def.has("bash"):
		_rule("Stone Fist: when its mob starts a spell, it stuns it %ss (every %ss)." % [_n(def.bash.dur), _n(def.bash.cd)])
	if def.has("boom") and _know(func(b: AbilityDef) -> bool: return b.kind.id == &"detonate"):
		_rule("Detonate does %s× with this pet%s." % [_n(def.boom), " and stuns %ss" % _n(def.boomStun) if def.has("boomStun") else ""])
	_rule("Every %ss it taunts back a mob that turned on you." % _n(def.get("taunt", 0)), def.has("taunt"))
	_rule("Its hits heal you for %s of their damage." % _pct(float(def.get("tap", 0.0))), def.has("tap"))
	_rule("The second one picks up any extra mob that hits you.", def.has("pair"))


func _say_petheal() -> void:
	what = "Heals your pet."
	_row("Healing", _roll(_hit(&"heal"), "soft"))
	var pair := _p.cls.forks.any(func(f: ForkDef) -> bool:
		return f.options.any(func(o: ForkOptionDef) -> bool: return o.overrides.get("pet", {}).has("pair")))
	_rule("Needs a summoned pet out." + (" With two skeletons it mends the more hurt one." if pair else ""))


func _say_detonate() -> void:
	var v := _hit(&"damage")
	what = "Your pet explodes, hitting every mob near it. The pet is gone."
	var any := false
	for b: AbilityDef in _p.abilities.values():
		var pet: Dictionary = b.params.get("pet", {})
		if b.kind.id == &"pet" and pet.has("boom"):
			any = true
			_row("With " + str(pet.name), _roll(v * float(pet.boom)) + (" + stun %ss" % _n(pet.boomStun) if pet.has("boomStun") else ""))
	if not any:
		_row("Damage", _roll(v))
	_area = "Every mob within %s of the pet" % _tiles(_a.radius)
	_rule("Rebirth: the elemental re-forms at once, and mobs it hit turn back on it.", _on("rebirth"))
	_rule("Needs a pet out.")


func _say_feign() -> void:
	var f: Dictionary = _t.raw.FEIGN
	if _on("shroud"):
		what = "Lie down in a shroud of grave dust: every mob fighting you turns on your pet. They don't forget you."
		_row("Lie down", _secs(_f("shroud")))
		_rule("Needs a pet out (no pet: no mana or cooldown spent).")
		_rule("Ends when the time's up, you move, you cast or attack, or the pet dies. Then they come back to you with all their old hate.")
		return
	var down := _secs(f.still if _on("still") else f.dur)
	if _on("split"):
		what = "Drop to the ground: every mob fighting you walks home except your target. Alone with one mob: it drops that one too."
		_row("Lie down", "%s with a mob kept, else %s" % [_secs(f.split), down])
		_rule("Mobs sent home stay calm for %ss." % _n(f.calm))
	else:
		what = "Fall down and play dead: mobs fighting you lose interest."
		_row("Lie down", down)
	_rule("When you stand up, the mob you kept is stunned %ss." % _n(_f("standStun")), _on("standStun"))
	_rule("Still Water: you get %s of your health%s back each second while you lie there." % [_pct(_f("still")), " and mana" if _p.cls.has_mana else ""], _on("still"))
	_rule("Moving gets you up.")


func _say_mez() -> void:
	var near := _p.mez_nearest_add
	what = "Puts a mob to sleep: the closest awake mob coming at you that isn't your target (with none, your target)." if near else "Puts your target to sleep."
	_row("Sleep", _secs(_dur))
	_stack = "Recast sets it again."
	_rule("Deep Sleep: the first hit only stirs it; the second wakes it." if _on("deep") else "Any hit wakes it.")
	if _on("mass"):
		_area = "The first mob and up to %d more within %s of it" % [int(_q.mass) - 1, _tiles(_x("mass"))]
	_rule("Not on bosses. Stops a mob's spell.")
	_rule("Settings → Mez: \"My target\" puts your target to sleep instead." if near else "Settings → Mez: \"Nearest add\" sends it to the closest extra mob coming at you instead.")


func _say_ground() -> void:
	var every := _f("tick", 1.0)
	var tk := _ticks(_dur, every, every)
	what = "Rains down on the area around your target." if _on("bow") else \
		"Fire burns the ground around your target; mobs fighting you that stand in it burn." if _a.targeted else \
		("A totem at your feet heals you while you stand near it and poisons the nearest mob." if not _a.heal.is_empty() else "A totem at your feet poisons mobs that come near.") if _on("totem") else \
		"A circle on the ground at your feet."
	var per := _hit(&"damage")
	if not _a.damage.is_empty():
		_row("Damage per tick", _roll(per, "soft") + ("" if _on("all") else " (undead only)"))
		_row("Total per mob", "≈%s over %s (%d ticks, every %s)" % [_whole(per * tk), _secs(_dur), tk, _secs(every)])
	if not _a.heal.is_empty():
		var h := _hit(&"heal")
		_row("Heals you", _whole(h) + " per tick while you stand in it")
		if _on("team"):
			_row("Teammates in it", _whole(h * _f("team")) + " per tick")
	_area = "%s%s radius circle" % ["The nearest mob in a " if _on("one") else "Every mob fighting you in a ", _tiles(_a.radius)]
	_stack = "One circle at a time: a new one replaces the old."
	_rule("You take %s less damage inside it." % _pct(1.0 - _f("sanct")), _on("sanct"))
	_rule("Every mob it hits is rooted %ss, once." % _n(_f("pin")), _on("pin"))
	_rule("With no bow: a handful of thrown rocks, same numbers.", _on("bow"))
	_rule("Mobs that aren't fighting you are never pulled by it.")


func _say_trap() -> void:
	var hit := Rules.ab_val(_a, &"damage", _lv) * _power
	var bleed := _strong("bleed")
	var secs := _f("bleedT", 12.0)
	var tk := _ticks(secs, _t.dot_tick, _t.dot_tick)
	what = "Set a trap at your feet. The first mob to step in takes a big hit and bleeds."
	_row("Hit", _roll(hit, "soft"))
	_row("Bleed", "%s every %ss for %ss (%d ticks ≈%s)" % [_whole(bleed), _n(_t.dot_tick), _n(secs), tk, _whole(bleed * tk)])
	_stack = "Two traps at most (a third replaces the oldest). Each waits %ss." % _n(GroundEffects.TRAP_LASTS)
	if _on("blast"):
		_area = "Every mob within %s of the trap%s" % [_tiles(_f("blast")), ", knocked back " + _tiles(_f("knock")) if _on("knock") else ""]


func _say_song() -> void:
	var b: Dictionary = _t.raw.BUFFX
	var chant := float(_t.raw.HASTE.chant)
	var reach := _tiles(_a.radius if _a.radius > 0.0 else Songs.REACH)
	what = "A song that plays on its own, pulsing every %ss. Two songs at once; a third replaces the oldest. Tap again to stop." % _n(_t.raw.SONG_EVERY)
	var team := _f("team")
	var mates := ""
	match str(_q.song):
		"heal":
			var h := _hit(&"heal")
			_row("Heals per pulse", _whole(h) + " (you and your pet)")
			mates = _whole(h * team) + " per pulse"
		"dmg":
			_row("Damage per pulse", _roll(_hit(&"damage"), "soft"))
			_area = "Every mob fighting within %s of you" % reach
			_rule("Doesn't wake sleeping mobs. Song hits never crit.")
		"speed":
			var out := float(b.travel) - 1.0
			var fight := float(b.travelFight) - 1.0
			_row("Run speed", "+%s (+%s while something fights you)" % [_pct(out), _pct(fight)])
			mates = "+%s (+%s while something fights them)" % [_pct(out * team), _pct(fight * team)]
		"haste":
			_row("Melee speed", _pct(1.0 / chant - 1.0) + " faster swings")
			mates = _pct(1.0 / (1.0 - (1.0 - chant) * team) - 1.0) + " faster swings"
		"discord":
			_row("Mob attack slow", "swing every %s instead of %s" % [_secs(_t.mob_swing * float(_t.raw.MOBX.discord)), _secs(_t.mob_swing)])
			_area = "Every mob within %s of you" % reach
	if _on("team"):
		_row("Teammates near you", mates)
	_rule("Dirge of Ruin: +%s for each pulse in a row a mob stays near you (up to +%s)." % [_pct(Songs.RUIN_STEP), _pct(Songs.RUIN_STEP * (Songs.RUIN_MAX - 1))], _on("ruin"))
	_rule("Requiem: each mob it kills heals you %s of your max health." % _pct(_f("requiem")), _on("requiem"))
	_rule("Bladesong: your swings also hit one mob next to your target for %s." % _pct(_f("blade")), _on("blade"))
	_rule("Battle Tempo: swing speed keeps building through a fight, up to twice as fast.", _on("tempo"))
	_rule("Mana is paid once, when you start it.")


func _say_small() -> void:
	match _a.kind.id:
		&"stealth":
			what = "You melt into the shadows: mobs won't notice you. Attacking or getting hit ends it."
			_row("Lasts", "until you attack or are hit")
			_rule("You sneak at %s speed. Can't start while something is fighting you." % _pct(Rules.HIDE_X))
		&"evade":
			what = "Every mob fighting you forgets you for a moment: Hide to escape, or get behind to Backstab."
			_row("Lasts", _secs(_dur) + " (half on bosses)")
			_rule("Only works while something is fighting you. A direct hit snaps a mob out of it.")
			_rule("Ambush: your target is stunned %ss and your next Backstab crits for %s×." % [_n(_f("evStun")), _n(_f("evCrit"))], _on("evStun"))
			_rule("Feint: every mob within %s is dazed (stunned) for %ss." % [_tiles(MoveKinds.FEINT_REACH), _n(_f("evDaze"))], _on("evDaze"))
		&"fear":
			what = "Your target runs away in terror."
			_row("Fear", _secs(_dur))
			_stack = "Recast sets it again."
			_rule("Damage doesn't break it. Stops a mob's spell. Lasts longer on lower-level mobs.")
		&"charm":
			what = "Turns an ordinary mob into your pet for a while. When it breaks free it comes for YOU."
			_row("Charm", _secs(_dur))
			_rule("Only ordinary mobs your level or lower (not named or bosses). It hits %s harder for you than it did." % _pct(float(_t.raw.CHARM_X) - 1.0))
			_rule("Thrall: when it ends the mob sleeps %ss, then walks home instead of attacking you." % _n(_f("thrall")), _on("thrall"))
		&"taunt":
			what = "Your target turns to attack you."
			_row("Threat", "set above your pet's, plus 40")
			if _on("aoe"):
				_area = "Every mob fighting within %s of you" % _tiles(_f("aoe"))
			_rule("It hits %s softer for %ss." % [_pct(1.0 - _f("weak")), _n(_f("weakT"))], _on("weak"))
			_rule("Never misses.")
		&"decoy":
			what = "A see-through copy of you appears. Mobs within %s attack it instead." % _tiles(DecoyModel.PULL)
			_row("Lasts", _secs(_dur))
		&"mark":
			what = "Marks your target: your hits (and your pet's) on it do %s more until it dies or walks home." % _pct(_f("mark", 1.2) - 1.0)
		&"canni":
			var cost := _max_hp() * _f("hpCost")
			what = "Trade health for mana."
			_row("Costs", "%s health (%s of max)" % [_whole(cost), _pct(_f("hpCost"))])
			_row("Gives", _whole(cost * _f("ratio", 1.2)) + " mana")
		&"crescendo":
			what = "Both songs end in one big pulse of whatever they were."
			_row("Pulse power", _n(_f("power")) + "× a normal pulse")
			_rule("Travel gives a %ss sprint; Chant hits your target for 3× your main attack; Discord stuns mobs %ss (not bosses)." % [_n(Songs.SPRINT_S), _n(Songs.FINALE_STUN)])
			_rule("Encore: your songs keep playing.", _on("keep"))
			_rule("Needs a song playing.")
		&"blink":
			what = "Hop backward, away from what's fighting you." if _on("back") else "Teleport a short way the way you're moving or facing."
			_row("Distance", "up to %s (stops at walls)" % _tiles(_a.cast_range))
			_rule("Recoil Shot: a free Shoot at what you hopped from, snaring it %ss." % _n(_f("recoil")), _on("recoil"))
			_rule("Two hops stored.", _on("charges"))


## With your gear, at the level the card is for.
func _max_hp() -> float:
	return Rules.max_hp(_p.cls, _lv, _p.stat(&"stamina"), Rules.WARD_HP if _p.buff(&"ward") > 0.0 else 1.0)


func _pet_power() -> float:
	return 1.0 + _p.stat(&"intelligence") * Pets.DAMAGE_PER_INT


# ---------- The rows every ability has, and the rules a sort shares ----------

func _shared() -> void:
	var id := _a.kind.id
	_rule("Also stops a mob's spell if it lands mid-cast (interrupt); a resisted one doesn't.", _on("interrupt"))
	var mana := Rules.mana_cost(_t, _p.cls, _a, _lv)
	var cool := "None"
	if _a.has_cooldown:
		cool = _secs(Tricks.cooldown(_p, _a, _lv) if _lv == _p.lvl else _a.cooldown_at(_lv))      # a purple you wear may cut it
		if _a.cooldown[2] > 0.0:
			cool += " (−%ss a level, to %ss)" % [_n(_a.cooldown[2]), _n(_a.cooldown[1])]
	var reach := "—" if id == &"blink" else "Self"
	if _a.targeted:
		reach = _tiles(_a.cast_range)
		if _a.melee and _a.cast_range <= 20.0:
			reach = "Melee (%s)" % reach
	var top := [["Mana", _n(mana) + " mana" if mana > 0.0 else "No cost"],
		["Cast", _secs(_a.cast_time) + " (stand still)" if _a.cast_time > 0.0 else "Instant (works on the move)"],
		["Cooldown", cool], ["Range", reach]]
	if _area != "":
		top.append(["Area", _area])
	if _stack != "":
		top.append(["Stacking", _stack])
	rows = top + rows
	var hurts := not _a.damage.is_empty()
	var hits := id in [&"nuke", &"stun", &"backstab", &"lifetap", &"detonate", &"trap"] or (id in [&"cleave", &"snare"] and hurts)
	if hits or id == &"dot" or (id == &"ground" and hurts):
		_row("Crit", "%s chance for %s×" % [_pct(Rules.crit_chance(_p)), _n(_t.crit_x)])
	var weapon := _a.melee or _q.has("bow")
	if _scales or id == &"pet":
		var more := _pet_power() if id == &"pet" else _power
		var int_x := float(_p.cls.params.get("intX", 1.0))
		_row("Power", ("INT (pet damage)" if id == &"pet" else "STR" if weapon else "INT" + (" (counts %s× for you)" % _n(int_x) if int_x != 1.0 else "")) \
			+ (" · ×%s from your gear" % _n(Rules.js_round(more * 100.0) / 100.0) if more != 1.0 else ""))
	if _a.targeted and id != &"taunt" and not _on("sure"):
		var even := Rules.resist_at(0)
		common.append("%s: %s on an even-level mob, +%s per level above you (mana is still spent)."
			% ["Can miss" if weapon else "Can be resisted", _pct(even), _pct(Rules.resist_at(1) - even)])
		if float(_t.lvgap.x) > 0.0 and not (_a.melee and not _t.lvgap.melee):
			common.append("On a mob above your level: %s less damage per level." % _pct(_t.lvgap.x))
	if _on("noGcd") and not _a.off_gcd:
		_rule("Doesn't cost you a swing (no %ss global wait)." % _n(_t.gcd))
	elif not _a.off_gcd:
		common.append("Starts the %ss global wait between abilities." % _n(_t.gcd))
	if _a.cast_time > 0.0:
		common.append("Moving cancels the cast; each hit you take has a %s chance to interrupt it." % _pct(_t.cast_push))
	if hits:
		common.append("Damage shown is before the mob's armor.")
