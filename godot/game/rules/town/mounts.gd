class_name Mounts
extends RefCounted
## Your horse and the stable master who sells it (js/mount.js). The only file that changes PlayerModel.riding; `horse`
## (own, coat, saddle, auto) is what a save keeps. Price, speed, colours and waits are data/town.json `horse`.
## No fighting from the saddle: any spell or attack gets you off first, and so does any hit. After a few calm seconds you
## climb back on by yourself (horse.auto). Riding only changes your speed, in Rules.run_speed.
## Events: `mounted` {player, why: manual | buy | auto}, `dismounted` {player, why: manual | hit | cast | quiet | dead},
## `mount_refused` {player, why: fight | place}, `horse_refused` {player, why: far | iris | copper},
## `horse_changed` {player, what: bought | coat | auto} (saves you).

const HIT := 0.5                     # losing more health than this since the last tick is a hit


static func speed() -> float:
	return float(TownData.horse().speed)


static func price() -> int:
	return int(TownData.horse().price)


## He only sells once this character has opened Brother Iris's chest (the web's malrecDown).
static func iris_down(p: PlayerModel) -> bool:
	return p.loot_mem.first.has(&"malrec")


## Anywhere but a dungeon run.
static func can_ride_here(s: GameState) -> bool:
	return not s.map.instance


static func up(s: GameState, p: PlayerModel, why: StringName) -> void:
	if p.riding:
		return
	p.riding = true
	p.sit = false
	p.ride_idle = 0.0
	s.events.emit(&"mounted", {"player": p.id, "why": why})


static func off(s: GameState, p: PlayerModel, why: StringName) -> void:
	if not p.riding:
		return
	p.riding = false
	p.ride_idle = 0.0
	s.events.emit(&"dismounted", {"player": p.id, "why": why})


## The Mount button. Sent off by hand, it stays away until after your next fight.
static func toggle(s: GameState, p: PlayerModel) -> void:
	if not p.horse.own:
		return
	if p.riding:
		off(s, p, &"manual")
		p.ride_hold = true
	elif Combat.in_combat(s, p):
		s.events.emit(&"mount_refused", {"player": p.id, "why": &"fight"})
	elif not can_ride_here(s):
		s.events.emit(&"mount_refused", {"player": p.id, "why": &"place"})
	else:
		p.ride_hold = false
		up(s, p, &"manual")


## Once per player tick: off when hit, casting, sitting, lying or somewhere it can't go; back on when it's been calm.
static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	if not p.horse.own:
		return
	var hit := p.ride_hp >= 0.0 and p.hp < p.ride_hp - HIT
	p.ride_hp = p.hp
	if p.ride_area != s.map.id:
		p.ride_area = s.map.id
		p.ride_idle = 0.0
	var fight := Combat.in_combat(s, p)
	if fight:
		p.ride_hold = false
	var busy := p.sit or p.lying or p.casting() or not can_ride_here(s)
	if p.riding:
		if hit:
			off(s, p, &"hit")
		elif busy:
			off(s, p, &"quiet")
		return
	var calm: bool = p.horse.auto and not p.ride_hold and not fight and not hit and not busy and not p.hidden()
	p.ride_idle = p.ride_idle + dt if calm else 0.0
	if p.ride_idle >= float(TownData.horse().autoMount):
		up(s, p, &"auto")


## Any spell or attack gets you off first, also one that then can't go off (combat.js:643).
static func cast_started(s: GameState, p: PlayerModel) -> void:
	off(s, p, &"cast")


static func greeting(_s: GameState, p: PlayerModel) -> String:
	if p.horse.own:
		p.chatter += 1                # in turn, never the shared dice
		return "Settled in fine. Whistle and she comes." if p.chatter % 2 else "Mind the back end of that one. She kicks."
	if iris_down(p):
		return "So Iris's done for. Right, then: one horse. Not cheap. Worth every coin."
	return "Save up enough coin and one of these fine steeds could be yours. Not while Brother Iris's about, mind. No horse of mine goes out on those roads till he's dealt with."


## From his window: "buy", or "coat" with its name (free, as often as you like, before you buy too).
static func act(s: GameState, p: PlayerModel, what: StringName, coat: StringName) -> void:
	var why := &""
	if not Folk.near(s, p, &"stable"):
		why = &"far"
	elif what == &"coat":
		if coats().has(String(coat)) and p.horse.coat != String(coat):
			p.horse.coat = String(coat)
			s.events.emit(&"horse_changed", {"player": p.id, "what": &"coat"})
	elif what == &"buy" and not p.horse.own:
		if not iris_down(p):
			why = &"iris"
		elif p.copper < price():
			why = &"copper"
		else:
			p.copper -= price()
			give(s, p, &"buy")
			Talk.open(s, p, Folk.here(s, &"stable"), ["She's yours. Whistle and she'll come."], {"win": &"stable"})
	if why != &"":
		s.events.emit(&"horse_refused", {"player": p.id, "why": why})


## It's yours: from the stable master, or the Dev menu.
static func give(s: GameState, p: PlayerModel, how: StringName) -> void:
	p.horse.own = 1
	p.ride_hold = false
	s.events.emit(&"horse_changed", {"player": p.id, "what": &"bought" if how == &"buy" else how})
	up(s, p, how)


## Climb back on by yourself, or only with the button (Intent.option auto_mount).
static func set_auto(s: GameState, p: PlayerModel, on: bool) -> void:
	p.horse.auto = int(on)
	s.events.emit(&"horse_changed", {"player": p.id, "what": &"auto"})


static func coats() -> Array:
	return TownData.horse().coats.map(func(c: Array) -> String: return c[0])
