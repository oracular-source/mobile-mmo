class_name NetCodec
extends RefCounted
## Turns the rules' models into plain data for the wire and back. Works off each model's own field list, so a new field on a
## player or a monster travels by itself; only what must stay home, or changes every tick without being seen, is named here.
## A thing that points at another (a cast's ability, a pet's owner) travels as its id.

# Never sent for a player: rebuilt from other fields, kept on their own phone, or the host's own notes.
const HOME: Array[StringName] = [&"id", &"cls", &"abilities", &"bank", &"explored", &"seen_from", &"seen_in", &"tut", &"tour", &"pets", &"decoy",
	&"tab_seen", &"tab_at", &"prev_id", &"goal", &"steer", &"wp", &"heading", &"stuck_t", &"walk", &"late_hits", &"exit_tap", &"exit_guard", &"exit_guard_t",
	&"at_exit", &"at_summon", &"rim_t", &"folk_goal", &"ride_idle", &"ride_hp", &"ride_area", &"arrive_t", &"cast_for", &"wrath", &"mana_drain", &"hide_wait", &"x", &"y"]
# Only their own phone needs these.
const OWN: Array[StringName] = [&"bags", &"over", &"copper", &"loot_mem", &"kills", &"first_kill", &"keep", &"stone", &"quest", &"dust", &"auto_dust",
	&"souls", &"soul_told", &"talk", &"chatter", &"window", &"window_pick", &"cds", &"gcd", &"swing_t", &"queued", &"xp", &"death",
	&"auto_attack", &"auto_always", &"auto_root", &"next_tgt", &"held_id", &"mez_nearest_add", &"pick_up", &"tricks", &"xp_frozen"]
const MOB_HOME: Array[StringName] = [&"id", &"def", &"type", &"sp", &"boss", &"wt", &"wx", &"wy", &"atk", &"parked", &"mem", &"arr_calm", &"arr_d", &"flee_t",
	&"flee_to", &"fear_t", &"fear_to", &"on_death", &"pdmg", &"odmg", &"calm", &"at_pull", &"was_held", &"wp", &"walk", &"x", &"y", &"cast_break", &"bitten"]
const PET_HOME: Array[StringName] = [&"id", &"wp", &"walk", &"charmed", &"x", &"y", &"atk", &"bash_t", &"taunt_t", &"first_hit"]
# What happened to one player and concerns nobody else.
const OWN_EVENTS: Array[StringName] = [&"loot", &"bags_changed", &"worn_changed", &"town_changed", &"quest_changed", &"quest_progress", &"quest_done", &"quest_step",
	&"cast_failed", &"bar_changed", &"bar_refused", &"bar_opened", &"fork_picked", &"fork_refused", &"no_targets", &"unqueued", &"walk_stuck", &"explored",
	&"place_found", &"open_window", &"close_window", &"talk_line", &"talk_closed", &"tut_changed", &"tut_gift", &"stone_calls", &"stone_given", &"journal_found",
	&"dev_said", &"dusted", &"left_behind", &"service", &"service_refused", &"horse_changed", &"horse_refused", &"mount_refused", &"summon_spot", &"summon_refused",
	&"soul_back", &"souls_moved", &"exit_closed", &"build_up", &"friend_picked", &"friend_refused", &"run_done", &"chest_shut", &"bar_stuck"]

# What rooms, the dungeon run and the finale say about themselves; the rest of their fields point at things.
const ROOM_PARTS := ["seals", "locks", "bars", "chests"]
const RUN: Array[StringName] = [&"on", &"t0", &"chest", &"stairs", &"keep"]

static var _lists := {}


## Every field a model's script gives it, except the named ones. Worked out once a kind.
static func fields(o: Object, but: Array[StringName]) -> Array[StringName]:
	var key: Script = o.get_script()
	if not _lists.has(key):
		var out: Array[StringName] = []
		for q in o.get_property_list():
			if q.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and not StringName(q.name) in but:
				out.append(StringName(q.name))
		_lists[key] = out
	return _lists[key]


static func enc(v: Variant) -> Variant:
	match typeof(v):
		TYPE_OBJECT:
			if v is AbilityDef:
				return {"@a": (v as AbilityDef).id}
			if v is MobModel:
				return {"@m": (v as MobModel).id}
			if v is PlayerModel:
				return {"@p": (v as PlayerModel).id}
			return null
		TYPE_CALLABLE, TYPE_SIGNAL, TYPE_RID:
			return null
		TYPE_DICTIONARY:
			var d := {}
			for k: Variant in v:
				d[k] = enc(v[k])
			return d
		TYPE_ARRAY:
			var a := []
			for x: Variant in v:
				a.append(enc(x))
			return a
		TYPE_FLOAT:
			return snappedf(v, 0.001) if is_finite(v) else v
	return v


## by: whose abilities an ability's id means.
static func dec(v: Variant, s: GameState, by: PlayerModel) -> Variant:
	if v is Dictionary:
		if v.size() == 1:
			if v.has("@a"):
				return by.ability(StringName(v["@a"])) if by else null
			if v.has("@m"):
				return s.mob(int(v["@m"]))
			if v.has("@p"):
				return s.player(int(v["@p"]))
		var d := {}
		for k: Variant in v:
			d[k] = dec(v[k], s, by)
		return d
	if v is Array:
		var a := []
		for x: Variant in v:
			a.append(dec(x, s, by))
		return a
	return v


## What changed in a model since `was` (which is brought up to date). was empty = everything.
static func changes(o: Object, list: Array[StringName], was: Dictionary) -> Dictionary:
	var out := {}
	for f in list:
		var v: Variant = enc(o.get(f))
		if not was.has(f) or was[f] != v:
			was[f] = v
			out[f] = v
	return out


## Writes one received field. A field that isn't there, or is of another kind, is left alone.
static func put(o: Object, f: StringName, v: Variant) -> void:
	var now: Variant = o.get(f)
	if now is Array and v is Array:
		(now as Array).assign(v)
	elif typeof(now) == typeof(v) or (now is float and v is int) or (now is int and v is float) or (now is StringName and v is String):
		o.set(f, v)


static func pack_intent(i: Intent) -> Array:
	return [i.kind, i.at, i.target_id, i.slot, i.ability_id, i.on, i.gear_slot]


## null when it isn't a request.
static func unpack_intent(a: Variant) -> Intent:
	if not a is Array or a.size() != 7 or not a[0] is int or not a[1] is Vector2 or not a[2] is int or not a[3] is int or not a[5] is bool:
		return null
	if a[0] < 0 or a[0] >= Intent.Kind.size() or not (a[1] as Vector2).is_finite():
		return null
	var i := Intent.new()
	i.kind = a[0]
	i.at = a[1]
	i.target_id = a[2]
	i.slot = a[3]
	i.ability_id = StringName(str(a[4]))
	i.on = a[5]
	i.gear_slot = StringName(str(a[6]))
	return i


## The state of a place besides who is in it: doors, chests, water, the run, the finale; and each boss's own script. All of it plain
## fields, so a boss or a room written later travels too.
static func place(s: GameState) -> Dictionary:
	var out := {"shut": s.map.shut_now(), "slow": s.map.slow_now()}
	if s.rooms:
		for part: String in ROOM_PARTS:
			out[part] = (s.rooms.get(part) as Array).map(plain)
		out["flood"] = plain(s.rooms.flood)
	var r := {}
	for f in RUN:
		r[f] = enc(s.run.get(f))
	out["run"] = r
	out["finale"] = plain(s.run.finale) if s.run.finale else {}
	return out


static func plain(o: Object) -> Dictionary:
	var out := {}
	for f in fields(o, []):
		var v: Variant = o.get(f)
		if v is Object and not v is MobModel or v is Callable:
			continue
		out[f] = enc(v)
	return out


static func put_all(o: Object, d: Dictionary, s: GameState) -> void:
	for f: Variant in d:
		var v: Variant = dec(d[f], s, null)
		if v is MobModel:
			o.set(f, v)
		elif v != null:
			put(o, f, v)


static func put_place(d: Dictionary, s: GameState) -> void:
	if d.has("shut"):
		s.map.be_shut(d.shut)
	if d.has("slow"):
		s.map.be_slow(d.slow)
	if s.rooms:
		for part: String in ROOM_PARTS:
			if not d.has(part):
				continue
			var mine: Array = s.rooms.get(part)
			if part == "chests":                     # a boss may leave one that wasn't there
				while mine.size() < d[part].size():
					mine.append(RoomChest.new())
			for i in mini(mine.size(), d[part].size()):
				put_all(mine[i], d[part][i], s)
		if d.has("flood"):
			put_all(s.rooms.flood, d.flood, s)
	if d.has("run"):
		put_all(s.run, d.run, s)
	if d.has("finale"):
		if d.finale.is_empty():
			s.run.finale = null
		else:
			if s.run.finale == null:
				s.run.finale = Finale.new()
				s.run.finale.flood = s.rooms.flood if s.rooms else Flood.new(s.map)
			put_all(s.run.finale, d.finale, s)
