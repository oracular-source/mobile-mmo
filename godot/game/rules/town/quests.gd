class_name Quests
extends RefCounted
## The wizard's quest line and the Seeing Stone (js/quest.js, js/ui.js wizardGift, js/tutorial.js tutTen). The steps, texts
## and numbers are data (data/town.json). The line starts once you carry the stone; a step is a boss and (except the last)
## a side task, counted at the same time and turned in separately, in any order. Both in = the wizard says what's next.
##
## Per player: PlayerModel.quest {step, b, s: counted; b_in, s_in: turned in; seen: heard} and PlayerModel.stone {orb: has the
## stone; gift: had his Enchant Orb; seen: opened it once; ten: 0, 1 = calling about level 10, 2 = heard}.
## Events, all with player: quest_progress {part, text, n, of}, quest_done {part, text}, quest_turned_in {part, text, xp},
## quest_step {step, name}, stone_given, orb_given, stone_calls; and quest_changed after anything worth saving.

const PARTS: Array[StringName] = [&"boss", &"side"]
const COUNT := {&"boss": "b", &"side": "s"}
const IN := {&"boss": "b_in", &"side": "s_in"}
const CALL_LEVEL := 10
const FIRST_GIFT := "Take this Seeing Stone: it will call you when I need you. And this Enchant Orb: show it to the gem cutter."
const LATE_GIFT := "Here's that Enchant Orb. The gem cutter will show you what to do."
const NO_ROOM := "Take this Seeing Stone: it will call you when I need you. Make room in your bags and I'll give you something else."
const PART_DONE := "Good, that's part of it. Turn it in, then see to the rest."
const ALL_DONE := "It's done, then? Turn it in and I'll tell you what I know."


## The step you're on, {} = no stone yet, or the line is finished.
static func current(p: PlayerModel) -> Dictionary:
	var all := TownData.quests()
	return all[p.quest.step] if p.stone.orb and p.quest.step < all.size() else {}


static func has_part(q: Dictionary, part: StringName) -> bool:
	return q.get(String(part)) is Dictionary


static func done(p: PlayerModel, part: StringName) -> bool:
	var q := current(p)
	return has_part(q, part) and int(p.quest[COUNT[part]]) >= int(q[String(part)].n)


static func turned_in(p: PlayerModel, part: StringName) -> bool:
	return p.quest[IN[part]] > 0


## Still to be turned in.
static func open(p: PlayerModel, part: StringName) -> bool:
	return has_part(current(p), part) and not turned_in(p, part)


## XP for one part: a share of what the step's level needs, never more than a share of the level you're on. None at the cap.
static func xp(s: GameState, p: PlayerModel, part: StringName) -> int:
	var d := TownData.all()
	var q := current(p)
	if q.is_empty() or p.lvl >= s.tuning.level_cap:
		return 0
	var k := String(part)
	return Rules.js_round(minf(s.tuning.need(int(q.lvl)) * float(d.quest_xp) * float(d.quest_split[k]), s.tuning.need(p.lvl) * float(d.quest_cap[k])))


## A part waits to be turned in, or the step hasn't been heard yet.
static func ready(p: PlayerModel) -> bool:
	return not current(p).is_empty() and (not p.quest.seen or PARTS.any(func(k: StringName) -> bool: return open(p, k) and done(p, k)))


static func calling(p: PlayerModel) -> bool:
	return p.stone.orb > 0 and p.stone.ten == 1


## The stone pulses: news from the wizard, or you never opened it.
static func glows(p: PlayerModel) -> bool:
	return p.stone.orb > 0 and (not p.stone.seen or ready(p) or calling(p))


## The two open parts can be flipped through on the quest line.
static func can_flip(p: PlayerModel) -> bool:
	return not Tutorial.on(p) and not calling(p) and p.stone.seen and p.quest.seen and open(p, &"boss") and open(p, &"side")


## The line under your name and health, "" = none yet (js/frames.js questLine). Ready to turn in comes first, then the side
## task, then the boss; flip shows the other one.
static func goal(p: PlayerModel, flip := false) -> String:
	if not p.stone.orb:
		return ""
	if Tutorial.on(p):
		return Tutorial.goal(p)
	if calling(p):
		return "The wizard calls"
	if not p.stone.seen:
		return "Tap the Seeing Stone"
	var parts: Array[StringName] = []
	for k: StringName in [&"side", &"boss"]:
		if open(p, k):
			parts.append(k)
	if parts.is_empty():
		return "Seeing Stone"
	if parts.size() == 2 and done(p, &"boss") and not done(p, &"side"):
		parts.reverse()
	var now := parts[1 if flip and parts.size() > 1 else 0]
	var q := current(p)
	var d: Dictionary = q[String(now)]
	if done(p, now):
		return "Turn in: " + _what(d.text)
	if not p.quest.seen:
		return "New quest: " + str(q.name)
	return count_text(d, int(p.quest[COUNT[now]]))


## "Kill 10 tunnel rats 3/10"; a part that is one kill has no count.
static func count_text(d: Dictionary, n: int) -> String:
	return str(d.text) + (" %d/%d" % [mini(n, int(d.n)), int(d.n)] if int(d.n) > 1 else "")


## "Kill the Skeleton King" -> "Skeleton King", "Kill 10 tunnel rats" -> "tunnel rats".
static func _what(text: String) -> String:
	var t := text.trim_prefix("Kill ").trim_prefix("the ")
	var first := t.get_slice(" ", 0)
	return t.trim_prefix(first + " ") if first.is_valid_int() else t


## Where the map points (js/quest.js questMark), map px: the boss; once he is done, the side task while it is open. Label
## and place come from the step; the wizard's tour hides them.
static func marks(p: PlayerModel) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var q := current(p)
	if q.is_empty() or Tutorial.on(p):
		return out
	if not done(p, &"boss"):
		out.append(_mark(q.boss, str(q.boss.text)))
	elif has_part(q, &"side") and not done(p, &"side") and q.side.has("mark"):
		out.append(_mark(q.side, "%s (%d/%d)" % [q.side.text, p.quest.s, int(q.side.n)]))
	return out


static func _mark(part: Dictionary, label: String) -> Dictionary:
	return {"area": str(part.mark.area), "x": (float(part.mark.x) + 0.5) * GameMap.T, "y": (float(part.mark.y) + 0.5) * GameMap.T, "label": label}


## Kill credit, from KillPayout's last step (Brother Iris: once his finale has paid). Not when the guards did most of it.
static func killed(s: GameState, m: MobModel, p: PlayerModel) -> void:
	var q := current(p)
	if q.is_empty() or m.pdmg < m.odmg:
		return
	for part in PARTS:
		if open(p, part) and not done(p, part) and String(m.type) in q[String(part)].kinds:
			_counted(s, p, part, q[String(part)])
			return


static func _counted(s: GameState, p: PlayerModel, part: StringName, d: Dictionary) -> void:
	var key: String = COUNT[part]
	p.quest[key] += 1
	if done(p, part):
		s.events.emit(&"quest_done", {"player": p.id, "part": part, "text": d.text})
	else:
		s.events.emit(&"quest_progress", {"player": p.id, "part": part, "text": d.text, "n": p.quest[key], "of": int(d.n)})
	changed(s, p)


## Hand in a part: its XP; with both in, the step closes, the wizard says how it went and what's next.
static func turn_in(s: GameState, p: PlayerModel, part: StringName) -> void:
	if not part in PARTS or not open(p, part) or not done(p, part):
		return
	var q := current(p)
	var pay := xp(s, p, part)
	p.quest[IN[part]] = 1
	p.xp += pay
	s.events.emit(&"quest_turned_in", {"player": p.id, "part": part, "text": q[String(part)].text, "xp": pay})
	if open(p, &"boss") or open(p, &"side"):
		Talk.close(s, p)                             # "turn it in" is answered
	else:
		s.events.emit(&"quest_step", {"player": p.id, "step": p.quest.step, "name": q.name})
		p.quest = {"step": p.quest.step + 1, "b": 0, "s": 0, "b_in": 0, "s_in": 0, "seen": 0}
		var next := current(p)
		Talk.open(s, p, speaker(s, p), [q.done] if next.is_empty() else [q.done, next.intro], {"win": &"stone"})
	Progress.level_ups(s, p)
	changed(s, p)


## The wizard himself if you're beside him, else his voice through the stone.
static func speaker(s: GameState, p: PlayerModel) -> Variant:
	return Folk.here(s, &"wizard") if Folk.near(s, p, &"wizard") else &"wizard"


## What the wizard has to tell you right now, "" = nothing new.
static func news(_s: GameState, p: PlayerModel) -> String:
	if not ready(p):
		return ""
	if not p.quest.seen:
		return current(p).intro
	var left := PARTS.any(func(k: StringName) -> bool: return open(p, k) and not done(p, k))
	return PART_DONE if left else ALL_DONE


## Once per player tick: with the stone's window open you've heard what's new (ui.js renderOrb and questCard, as they draw).
static func tick(s: GameState, p: PlayerModel) -> void:
	if p.window != &"stone" or not p.stone.orb:
		return
	var new_step: bool = not p.quest.seen and not current(p).is_empty()
	if p.stone.seen and not new_step:
		return
	p.stone.seen = 1
	if new_step:
		p.quest.seen = 1
	changed(s, p)


## His first talk: the stone and one Enchant Orb. Bags full: the stone still comes, the orb waits for the next talk.
static func wizard_gift(s: GameState, p: PlayerModel, f: FolkModel) -> void:
	var first: bool = not p.stone.orb
	p.stone.orb = 1
	if first:
		s.events.emit(&"stone_given", {"player": p.id})       # first, so its banner leads
	if Bags.try_give(s, p, &"orb1", 1):
		p.stone.gift = 1
		s.events.emit(&"orb_given", {"player": p.id})
	Talk.open(s, p, f, [NO_ROOM if not p.stone.gift else FIRST_GIFT if first else LATE_GIFT])
	changed(s, p)


## The Seeing Stone was tapped (Intent.stone): the tour's own answer, the level 10 call, or its window with any news.
static func stone_tapped(s: GameState, p: PlayerModel) -> void:
	if not p.stone.orb:
		return
	if Tutorial.on(p):
		Tutorial.stone_tapped(s, p)
	elif calling(p):
		p.stone.ten = 2
		Talk.open(s, p, &"wizard", TownData.tut().ten)
		changed(s, p)
	else:
		var say := news(s, p)                            # before the window marks it as heard
		Folk.open_window(s, p, &"stone")
		if say != "":
			Talk.open(s, p, speaker(s, p), [say], {"win": &"stone"})


## You just reached a level (Progress.level_ups): at 10 the stone calls once about the skill choice, and waits for your tap.
static func reached(s: GameState, p: PlayerModel, lv: int) -> void:
	if lv != CALL_LEVEL or not _to_call(p):
		return
	p.stone.ten = 1
	s.events.emit(&"stone_calls", {"player": p.id})
	changed(s, p)


## A character that passed level 10 before Godot had skill choices was never called: it finds the stone calling as it loads.
static func call_late(p: PlayerModel) -> void:
	if p.lvl >= CALL_LEVEL and _to_call(p):
		p.stone.ten = 1


static func _to_call(p: PlayerModel) -> bool:
	return p.stone.orb > 0 and p.stone.ten == 0 and not p.fork_pick.has(CALL_LEVEL) and Loadout.fork_at(p, CALL_LEVEL) != null


static func changed(s: GameState, p: PlayerModel) -> void:
	s.events.emit(&"quest_changed", {"player": p.id})
