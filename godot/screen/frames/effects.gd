class_name Effects
extends RefCounted
## Everything that is on you or on your target right now, as icons for FxRow (js/render.js ui(), js/frames.js myDebuffs): one
## {k: what it is, icon, col, name, t: seconds left (0 = no clock), stack: a word in the corner, deb: it hurts, oth: someone else's}
## each, in the order they show: what hurts first (yours before others'), then buffs. Reads the state only.
## A new effect in the rules gets its line here.

const LONG := 3600.0                     # a stance or Hide: no clock
const PRIOR_GRIP := preload("res://game/rules/bosses/prior.gd").MIRE_SLOW
const OWN := {&"sprint": ["speed", "#7dbbd0", "Sprint"], &"laststand": ["heart", "#ffd27a", "Last Stand"]}
const PLAIN_DOT := {&"bleed": ["dagger", "#ff8a80"], &"burn": ["flame", "#ff9a4a"], &"trick": ["drip", "#ff9de2"]}

static var _buffs := {}                  # buff id -> [icon, colour, name], learned from the classes in play


static func on_you(s: GameState, p: PlayerModel) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if p.stun_t > 0.0:
		_add(out, "stun", "star", Color("#ffe08a"), "Stunned", p.stun_t, true)
	if p.slow_t > 0.0:
		if is_equal_approx(p.slow_x, PRIOR_GRIP):
			_add(out, "mire", "drip", Color("#7fa8b8"), "Slowed by the water", p.slow_t, true)
		else:
			_add(out, "toll", "hourglass", Color("#c8b8a0"), "Slowed by the toll", p.slow_t, true)
	for b: StringName in p.buffs:
		var left: float = p.buffs[b]
		if left > 0.0 and b != &"hide":
			var d := buff_look(s, b)
			_add(out, b, d[0], d[1], d[2], left if left < LONG else 0.0)
	for h in p.hots:                                      # Renew and its kind: the web game never showed these
		var a := _any(s, p, h.id)
		_add(out, "hot%s%d" % [h.id, h.get("by", p.id)], a.icon if a else &"renew", a.color if a else Color("#7dffa6"), h.name, h.t)
	if p.hide_t > 0.0:                                    # Old Scar's Hide Grips
		_add(out, "thick", "shield", Color("#ff9de2"), "Thick hide", p.hide_t)
	if p.over_shield > 0.0:
		_add(out, "over", "shield", Color("#9be37a"), "Shielded", p.over_shield_t)
	var hold: float = p.cls.params.get("holdLine", 0.0)     # Warrior: how much Hold the Line is saving you
	var n := mini(int(p.cls.params.get("holdMax", 4)), Combat.fighting(s, p).size()) if hold > 0.0 else 0
	if n > 0:
		var less := "-%d%%" % roundi(hold * n * 100.0)
		_add(out, "hold", "shield", Color("#8a9bb5"), "Hold the Line " + less, 0.0, false, less)
	for id in p.songs:
		var a := p.ability(id)
		if a:
			_add(out, "song" + String(id), a.icon if a.icon != &"" else &"note", a.color, a.display_name, 0.0)
	return out


static func on_target(p: PlayerModel, t: MobModel) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for q: Array in [["mez", "mez", "#e0c3ff", "Asleep", t.mez], ["stun", "star", "#ffe08a", "Stunned", t.stun], ["fear", "ghost", "#d9a0ff", "Afraid", t.fear],
			["root", "roots", "#8fd17a", "Rooted", t.root], ["snare", "boot", "#a8d8a0", "Snared", t.snare]]:
		_mob(out, q)
	for d in t.dots:
		var a := p.ability(d.id)
		var plain: Array = PLAIN_DOT.get(d.id, ["drip", "#9be37a"])
		_add(out, "dot" + String(d.id), a.icon if a and a.icon != &"" else plain[0], a.color if a else Color(str(plain[1])), d.name, d.t, true)
		out[-1].oth = d.by != p.id
	if t.chill > 0:
		_add(out, "chill", "frost", Color("#bfe6ff"), "Chilled x%d" % t.chill, 0.0, true, "x%d" % t.chill)
	for q: Array in [["aslow", "hourglass", "#c8b8a0", "Slowed", t.aslow], ["discord", "notes", "#ffd27a", "Discord", t.discord],
			["weak", "hand", "#c8b07a", "Weakened", t.weak_t], ["crack", "shatter", "#ffb37a", "Sundered", t.crack]]:
		_mob(out, q)
	if t.mark > 0.0:
		_add(out, "mark", "target", Color("#ffb37a"), "Marked", 0.0, true)
	if out.any(func(q: Dictionary) -> bool: return q.oth):     # yours first, the rest in the order they came
		var theirs := out.filter(func(q: Dictionary) -> bool: return q.oth)
		out = out.filter(func(q: Dictionary) -> bool: return not q.oth)
		out.append_array(theirs)
	return out


static func _mob(out: Array[Dictionary], q: Array) -> void:
	if q[4] > 0.0:
		_add(out, q[0], q[1], Color(str(q[2])), q[3], q[4] if q[4] < 100.0 else 0.0, true)


static func _add(out: Array[Dictionary], k: String, icon: String, col: Color, called: String, t: float, deb := false, stack := "") -> void:
	out.append({"k": k, "icon": icon, "col": col, "name": called, "t": t, "stack": stack, "deb": deb, "oth": false})


## Your ability of this id, or a friend's here who put it on you.
static func _any(s: GameState, p: PlayerModel, id: StringName) -> AbilityDef:
	var a := p.ability(id)
	for pid: int in s.players:
		if a == null:
			a = (s.players[pid] as PlayerModel).ability(id)
	return a


## A buff's icon, colour and name come from the ability that gives it, of any class here (a friend may have put it on you).
static func buff_look(s: GameState, b: StringName) -> Array:
	if OWN.has(b):
		return [OWN[b][0], Color(str(OWN[b][1])), OWN[b][2]]
	if not _buffs.has(b):
		for id: int in s.players:
			for a in (s.players[id] as PlayerModel).cls.abilities:
				if a.buff != &"":
					_buffs[a.buff] = [String(a.icon) if a.icon != &"" else "aura", a.color, a.display_name]
	return _buffs.get(b, ["aura", Color("#cfc8b2"), String(b).capitalize()])
