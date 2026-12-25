extends RefCounted
## How the web sim's player answers a boss (js/sim.js B.counter and B.target, js/boarboss.js bcDodge), sent as intents.
## Ask before the class's own bot: act() true = it answered this tick, don't think.

const Bot := preload("res://game/tests/warrior_bot.gd")


static func act(bot: Bot) -> bool:
	return dodge_charge(bot) or answer_bone(bot)


## Adds first (sim.js B.target): the King's bats before the King, the weakest near one first; under a fifth, finish him.
static func pick(bot: Bot) -> MobModel:
	var t := bot.s.mob(bot.p.target_id)
	if t and t.dead:
		t = null
	if t == null or (_big(t) and t.hp > t.maxhp * 0.2):
		var adds := bot.live().filter(func(m: MobModel) -> bool: return m.state == &"chase" and m.at_pull and not _big(m) and m.mez <= 0.0)
		if not adds.is_empty() and (t or bot.fighting_all().any(_big)):
			var close := adds.filter(func(m: MobModel) -> bool: return m.dist_to(bot.p) <= 50.0)
			var best: MobModel = null
			for m: MobModel in close if not close.is_empty() else adds:
				if best == null or m.hp < best.hp:
					best = m
			return best
	return t if t else bot.target()


static func _big(m: MobModel) -> bool:
	return m.def.rank != MonsterDef.Rank.NORMAL


## boarboss.js:204 bcDodge: his lane is locked, or he is running: step sideways out of it, to the side with room.
static func dodge_charge(bot: Bot) -> bool:
	var p := bot.p
	for m in bot.live():
		var b := m.boss as BoarBoss
		if b == null or not ((b.phase == &"wind" and b.locked) or b.phase == &"run"):
			continue
		var r := p.pos() - m.pos()
		var side := r.cross(b.lane)
		var need := BoarBoss.half_width(b.lane) + 10.0
		if absf(side) > need or (r.dot(b.lane) < -10.0 and b.phase == &"run"):
			return false
		var g := 1.0 if side >= 0.0 else -1.0
		for way: float in [g, -g]:
			var to := p.pos() + Vector2(b.lane.y, -b.lane.x) * way * (need - absf(side) + 6.0)
			if not bot.s.map.blocked(to.x, to.y):
				bot.auth.submit(p.id, Intent.move_to(to))
				return true
		return false
	return false


## sim.js:112 B.counter for a Bone Throw: a stun that reaches breaks it; low on health and with time to make it, run out
## of range and wait there.
static func answer_bone(bot: Bot) -> bool:
	var p := bot.p
	for m in bot.live():
		if m.boss == null or not m.boss.cast.has("bone") or m.boss.cast.who != p.id:
			continue
		var c := m.boss.cast
		var d := p.dist_to(m)
		for a: AbilityDef in p.cls.abilities:
			if a.kind.id == &"stun" and bot.can(a.id) and d <= a.cast_range + (m.pad() if a.melee else 0.0):
				bot.use(a.id, m)
				return true
		var need := SkeletonKing.RANGE + 4.0 - d
		var fled: bool = c.get("bot_fled", false)
		if fled and need <= 0.0:
			bot.stop()
			return true
		if need > 0.0 and (fled or (bot.hp() < 0.6 and need / bot.s.tuning.player_speed < c.dur - c.t - 0.1)):
			c["bot_fled"] = true
			kite(bot, m)
			return true
		return false
	return false


## sim.js B.kite: back away, curving round the arena so a corner doesn't trap you.
static func kite(bot: Bot, m: MobModel) -> void:
	var p := bot.p
	var map := bot.s.map
	var away := (p.pos() - m.pos()).normalized()
	var out := p.pos() - Vector2(map.w_px, map.h_px) / 2.0
	var rd := out.length()
	out = out.normalized()
	var along := Vector2(-out.y, out.x)
	if along.dot(away) < 0.0:
		along = -along
	var w := clampf((rd - 50.0) / 70.0, 0.0, 1.0)
	var go := along
	for o: Vector2 in [(away * (1.0 - w) + along * w).normalized(), along, -along, away]:
		if [6, 12, 18, 24].all(func(k: int) -> bool: return not map.blocked(p.x + o.x * k, p.y + o.y * k)):
			go = o
			break
	bot.auth.submit(p.id, Intent.move_to(p.pos() + go * 24.0))
