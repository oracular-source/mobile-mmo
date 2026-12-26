class_name Friends
extends RefCounted
## What players do for each other in one area (js/net.js "PARTY"). You pick a friend with a tap: your heals and Thornskin land on
## them until you tap them again. Barkskin and Spirit Ward reach everyone near you, and a Bard's songs help them at half strength.
## Alone there is nobody to find, so every one of these answers "nobody" and solo play stays as it was.

const REACH := 110.0                                   # js/net.js SHARE.healRange, map px
const FOR_ALL: Array[StringName] = [&"bark", &"ward"]  # js/net.js GROUP_BUFFS


## Can this ability land on a friend you picked?
static func can_give(a: AbilityDef) -> bool:
	return a.kind.id in [&"heal", &"hot"] or a.params.has("ally")


## The friend you picked, while they are here and standing; null = your heals are your own.
static func picked(s: GameState, p: PlayerModel) -> PlayerModel:
	var q := s.player(p.ally_id) if p.ally_id != p.id else null
	return q if q and not q.dead else null


## A tap on a friend, or on their row: pick them, or let them go.
static func tap(s: GameState, p: PlayerModel, id: int) -> void:
	var q := s.player(id)
	var why := &""
	if q == null or q == p:
		why = &"away"
	elif p.ally_id == id:
		p.ally_id = -1
		s.events.emit(&"friend_picked", {"player": p.id, "friend": -1})
		return
	elif q.dead:
		why = &"down"
	elif not p.abilities.values().any(func(a: AbilityDef) -> bool: return can_give(a) and p.lvl >= a.level):
		why = &"nothing"
	if why != &"":
		s.events.emit(&"friend_refused", {"player": p.id, "friend": id, "why": why})
		return
	p.ally_id = id
	s.events.emit(&"friend_picked", {"player": p.id, "friend": id})


## Close enough, and nothing in between? "" = yes.
static func gate(s: GameState, p: PlayerModel, q: PlayerModel) -> StringName:
	if p.dist_to(q) > REACH:
		return &"friend_far"
	return &"" if s.map.zone == "arena" or s.map.sight_clear(p.x, p.y, q.x, q.y) else &"friend_hidden"


## Who the spell now taking hold is for: the friend it was started on, or yourself.
static func receiver(s: GameState, p: PlayerModel) -> PlayerModel:
	var q := s.player(p.cast_for)
	return q if q and not q.dead else p


## Everyone else standing near you.
static func near(s: GameState, p: PlayerModel) -> Array[PlayerModel]:
	var out: Array[PlayerModel] = []
	if s.players.size() < 2:
		return out
	for id: int in s.players:
		var q: PlayerModel = s.players[id]
		if q != p and not q.dead and q.dist_to(p) <= REACH:
			out.append(q)
	return out


## The share of a friend's song of this sort that reaches you (0 = none; the best one counts). js/net.js teamSong.
static func song_share(s: GameState, p: PlayerModel, sort: String) -> float:
	var best := 0.0
	for q in near(s, p):
		var a := Songs.of_sort(q, sort) if not q.songs.is_empty() else null
		if a:
			best = maxf(best, float(a.params.get("team", 0.0)))
	return best
