class_name Services
extends RefCounted
## What the townsfolk and the Seeing Stone do with your things (js/ui.js canEnchant to the bags' click handler, js/combat.js
## autoBreaks): sell, orbs, enchants, dust, smelting, stars, the bank. Every price is TownData.shop(). Asked for with
## Intent.service(what, square, slot); `square` is a bag square unless it says otherwise.
##
##   what          needs                       does
##   sell          Marrow                      the square for copper (not starred gear)
##   sell_junk     Marrow                      all junk; keys, orbs and gear never count
##   buy_orb       gem cutter or Marrow        an orb for copper; refused when bags are full
##   make_orb      nothing                     dust into an orb, anywhere
##   break_down    nothing                     gear into dust (not starred); a blue or pink at the smith is smelted instead
##   break_quick   nothing                     the same for the "break down gear" mode: only plain white and green gear
##   smelt         smith                       one blue or pink into more dust and some copper
##   smelt_all     smith                       every blue and pink that is not starred or enchanted
##   enchant       gem cutter or the tour      slot: worn gear one step up for an orb and copper; never fails
##   move_enchant  gem cutter or the tour      wears the square's gear and moves the worn piece's steps onto it
##   star, unstar  nothing                     the square's (or slot's) KIND of gear is kept: no selling, breaking, auto dust
##   auto_dust     the Seeing Stone            square: 0 off, 1 white, 2 up to green, 3 up to blue; -1 the next one
##   gem_tip       nothing                     "Got it" on the first-enchant hint
##   bank_in       banker or the tour          a bag square into the bank
##   bank_out      banker or the tour          square: a BANK square into your bags
##   destroy       nothing                     junk or a key gone for good (gear breaks down instead)
##
## Events: `service` {player, act, ...} when done: id, n, e (what and its enchant), copper and dust (what you got or paid), as each
## act has them. `service_refused` {player, act, why, ...}: far, bags_full, bank_full, starred, copper (need, have), orb, dust (need),
## max, not_gear, safe, gear, no_stone, class. `dusted` {player, id, n, dust}: a pickup the stone broke. Lasting changes also say
## bags_changed, worn_changed or town_changed, which is what saves them.

const AUTO_MODES := 4


static func act(s: GameState, p: PlayerModel, what: StringName, square: int, slot: StringName) -> void:
	match what:
		&"sell":
			_sell(s, p, square)
		&"sell_junk":
			_sell_junk(s, p)
		&"buy_orb":
			_buy_orb(s, p)
		&"make_orb":
			_make_orb(s, p)
		&"break_down":
			_break_down(s, p, square)
		&"break_quick":
			var b := _at(p, square)
			if b.is_empty():
				return
			if Bags.item(b.id).slot == &"":
				_no(s, p, what, &"not_gear")
			elif not quick_safe(p, b):
				_no(s, p, what, &"safe")
			else:
				_break_down(s, p, square, true)
		&"smelt":
			_smelt(s, p, square)
		&"smelt_all":
			_smelt_all(s, p)
		&"enchant":
			_enchant(s, p, slot)
		&"move_enchant":
			_move_enchant(s, p, square)
		&"star", &"unstar":
			_star(s, p, what, _at(p, square) if square >= 0 else p.worn.get(slot, {}))
		&"auto_dust":
			if not p.stone.orb:
				_no(s, p, what, &"no_stone")
				return
			p.auto_dust = (p.auto_dust + 1) % AUTO_MODES if square < 0 else clampi(square, 0, AUTO_MODES - 1)
			_done(s, p, what, {"mode": p.auto_dust})
			s.events.emit(&"town_changed", {"player": p.id})
		&"gem_tip":
			_tip_read(s, p)
		&"bank_in":
			_bank(s, p, what, p.bags, p.bank, square)
		&"bank_out":
			_bank(s, p, what, p.bank, p.bags, square)
		&"destroy":
			_destroy(s, p, square)


# ---------- Who does what, and what it costs (the screen asks these too) ----------

static func can_sell(s: GameState, p: PlayerModel) -> bool:
	return Folk.near(s, p, &"marrow")


static func can_enchant(s: GameState, p: PlayerModel) -> bool:
	return Folk.near(s, p, &"gems") or Tutorial.free_enchant(p)


static func can_buy_orb(s: GameState, p: PlayerModel) -> bool:
	return Folk.near(s, p, &"gems") or Folk.near(s, p, &"marrow")


static func can_smith(s: GameState, p: PlayerModel) -> bool:
	return Folk.near(s, p, &"smith")


static func at_bank(s: GameState, p: PlayerModel) -> bool:
	return Folk.near(s, p, &"bank") or Tutorial.at_bank(p)


## Copper for the next step on something at +e (nothing during the tour: a new character has no coin).
static func enchant_fee(p: PlayerModel, e: int) -> int:
	return 0 if Tutorial.free_enchant(p) else int(TownData.shop().enchFee[e])


## Copper to move the worn piece's steps onto this one; -1 = nothing to gain.
static func move_fee(p: PlayerModel, b: Dictionary) -> int:
	var it := Bags.item(b.id) if b.has("id") else null
	if it == null or it.slot == &"":
		return -1
	var gain := int(p.worn.get(it.slot, {}).get("e", 0)) - int(b.get("e", 0))
	return gain * int(TownData.shop().moveFee) if gain > 0 else -1


const PURPLE_DUST := 60               # a pink gives 35


## Dust from breaking a piece down anywhere: by rarity, and half an orb back for every enchant step.
static func dust_for(b: Dictionary) -> int:
	var rar := Bags.item(b.id).rarity
	return (PURPLE_DUST if rar == &"purple" else int(TownData.shop().dust.get(String(rar), 1))) + _orbs_back(b)


## What the smith gives for a piece: {dust, copper}, or {} if he won't take it (blues and pinks only: a purple is never swept up with them).
static func smith_for(b: Dictionary) -> Dictionary:
	var it := Bags.item(b.id) if b.has("id") else null
	var sh := TownData.shop()
	if it == null or it.slot == &"" or not sh.smithDust.has(String(it.rarity)):
		return {}
	return {"dust": int(sh.smithDust[String(it.rarity)]) + _orbs_back(b), "copper": it.value * int(sh.smithCopper[String(it.rarity)])}


## "Smelt blues and pinks" leaves starred and enchanted gear alone.
static func smeltable(p: PlayerModel, b: Dictionary) -> bool:
	return not smith_for(b).is_empty() and not p.keep.has(b.id) and int(b.get("e", 0)) == 0


## The whole lot at the smith: {n, dust, copper}.
static func smelt_worth(p: PlayerModel) -> Dictionary:
	var out := {"n": 0, "dust": 0, "copper": 0}
	for b in p.bags:
		if smeltable(p, b):
			var got := smith_for(b)
			out.n += 1
			out.dust += got.dust
			out.copper += got.copper
	return out


static func junk_worth(p: PlayerModel) -> int:
	var c := 0
	for b in p.bags:
		if not b.is_empty() and Bags.item(b.id).rarity == &"junk":
			c += Bags.item(b.id).value * int(b.n)
	return c


## May the tap-to-break mode take it? Never blues, pinks, enchanted or starred gear.
static func quick_safe(p: PlayerModel, b: Dictionary) -> bool:
	var it := Bags.item(b.id)
	return it.slot != &"" and not p.keep.has(b.id) and int(b.get("e", 0)) == 0 and not it.rarity in [&"rare", &"named", &"purple"]


## The gem cutter walks you through your first enchant (the hint on your bags) until you have done one or said "Got it".
static func first_enchant(s: GameState, p: PlayerModel) -> bool:
	return p.stone.orb and not p.stone.gem_tip and not Tutorial.on(p) and can_enchant(s, p)


## The gem cutter's and the smith's own first words, "" = one of their usual lines.
static func greeting(_s: GameState, p: PlayerModel, kind: StringName) -> String:
	if kind == &"gems" and p.stone.orb and not p.stone.gem_tip:
		return "The wizard sent you? Tap a piece you're wearing and I'll show you."
	if kind == &"smith" and p.bags.any(func(b: Dictionary) -> bool: return smeltable(p, b)):
		return "Good iron in those bags. Blues and pinks, I'll smelt them and pay you for it."
	return ""


# ---------- The stone breaks what you pick up ----------

## Would it? Never pinks, never a kind you starred. Worn and enchanted things never come through a pickup.
static func auto_breaks(p: PlayerModel, id: StringName) -> bool:
	if p.auto_dust <= 0 or not p.stone.orb or p.keep.has(id):
		return false
	var it := Bags.item(id)
	var need := int(TownData.shop().autoRar.get(String(it.rarity), 0)) if it and it.slot != &"" else 0
	return need > 0 and p.auto_dust >= need


## An item just picked up: true = it is dust now and never reaches the bags.
static func breaks_on_pickup(s: GameState, p: PlayerModel, id: StringName, n: int) -> bool:
	if not auto_breaks(p, id):
		return false
	var d := dust_for({"id": id}) * n
	p.dust += d
	s.events.emit(&"dusted", {"player": p.id, "id": id, "n": n, "dust": d})
	s.events.emit(&"bags_changed", {"player": p.id})
	return true


# ---------- Doing it ----------

static func _at(p: PlayerModel, square: int) -> Dictionary:
	return p.bags[square] if square >= 0 and square < p.bags.size() else {}


static func _orbs_back(b: Dictionary) -> int:
	return int(floor(int(b.get("e", 0)) * float(TownData.shop().dustPerOrb) / 2.0))


static func _no(s: GameState, p: PlayerModel, what: StringName, why: StringName, more := {}) -> void:
	var d := {"player": p.id, "act": what, "why": why}
	d.merge(more)
	s.events.emit(&"service_refused", d)


static func _done(s: GameState, p: PlayerModel, what: StringName, more := {}) -> void:
	var d := {"player": p.id, "act": what}
	d.merge(more)
	s.events.emit(&"service", d)


## Enough copper? Says so if not.
static func _pays(s: GameState, p: PlayerModel, what: StringName, fee: int) -> bool:
	if p.copper < fee:
		_no(s, p, what, &"copper", {"need": fee, "have": p.copper})
		return false
	return true


static func _starred(s: GameState, p: PlayerModel, what: StringName, b: Dictionary) -> bool:
	if Bags.item(b.id).slot == &"" or not p.keep.has(b.id):
		return false
	_no(s, p, what, &"starred", {"id": b.id})
	return true


static func _sell(s: GameState, p: PlayerModel, square: int) -> void:
	var b := _at(p, square)
	if b.is_empty():
		return
	if not can_sell(s, p):
		_no(s, p, &"sell", &"far")
	elif not _starred(s, p, &"sell", b):
		var c := Bags.item(b.id).value * int(b.n)
		p.copper += c
		_done(s, p, &"sell", {"id": b.id, "n": b.n, "copper": c})
		Bags.clear(s, p, [square])


static func _sell_junk(s: GameState, p: PlayerModel) -> void:
	if not can_sell(s, p):
		_no(s, p, &"sell_junk", &"far")
		return
	var c := junk_worth(p)
	p.copper += c
	_done(s, p, &"sell_junk", {"copper": c})
	Bags.clear(s, p, _squares(p, func(b: Dictionary) -> bool: return Bags.item(b.id).rarity == &"junk"))


static func _squares(p: PlayerModel, wanted: Callable) -> Array[int]:
	var out: Array[int] = []
	for i in p.bags.size():
		if not p.bags[i].is_empty() and wanted.call(p.bags[i]):
			out.append(i)
	return out


static func _buy_orb(s: GameState, p: PlayerModel) -> void:
	var price := int(TownData.shop().orbPrice)
	if not can_buy_orb(s, p):
		_no(s, p, &"buy_orb", &"far")
	elif _pays(s, p, &"buy_orb", price) and Bags.try_give(s, p, &"orb1", 1):
		p.copper -= price
		_done(s, p, &"buy_orb", {"copper": price})
		s.events.emit(&"bags_changed", {"player": p.id})


static func _make_orb(s: GameState, p: PlayerModel) -> void:
	var need := int(TownData.shop().dustPerOrb)
	if p.dust < need:
		_no(s, p, &"make_orb", &"dust", {"need": need})
	elif Bags.try_give(s, p, &"orb1", 1):
		p.dust -= need
		_done(s, p, &"make_orb", {"dust": need})
		s.events.emit(&"bags_changed", {"player": p.id})


static func _break_down(s: GameState, p: PlayerModel, square: int, quick := false) -> void:
	var b := _at(p, square)
	if b.is_empty():
		return
	if Bags.item(b.id).slot == &"":
		_no(s, p, &"break_down", &"not_gear")
	elif not quick and can_smith(s, p) and not smith_for(b).is_empty():
		_smelt(s, p, square)
	elif not _starred(s, p, &"break_down", b):
		var d := dust_for(b)
		p.dust += d
		_done(s, p, &"break_down", {"id": b.id, "e": int(b.get("e", 0)), "dust": d})
		Bags.clear(s, p, [square])


static func _smelt(s: GameState, p: PlayerModel, square: int) -> void:
	var b := _at(p, square)
	if b.is_empty():
		return
	var got := smith_for(b)
	if not can_smith(s, p):
		_no(s, p, &"smelt", &"far")
	elif got.is_empty():
		_no(s, p, &"smelt", &"nothing")
	elif not _starred(s, p, &"smelt", b):
		p.dust += got.dust
		p.copper += got.copper
		_done(s, p, &"smelt", {"id": b.id, "n": 1, "e": int(b.get("e", 0)), "dust": got.dust, "copper": got.copper})
		Bags.clear(s, p, [square])


static func _smelt_all(s: GameState, p: PlayerModel) -> void:
	if not can_smith(s, p):
		_no(s, p, &"smelt_all", &"far")
		return
	var got := smelt_worth(p)
	if got.n == 0:
		_no(s, p, &"smelt_all", &"nothing")
		return
	p.dust += got.dust
	p.copper += got.copper
	_done(s, p, &"smelt_all", got)
	Bags.clear(s, p, _squares(p, func(b: Dictionary) -> bool: return smeltable(p, b)))


static func _enchant(s: GameState, p: PlayerModel, slot: StringName) -> void:
	var b: Dictionary = p.worn.get(slot, {})
	if b.is_empty():
		return
	var e := int(b.get("e", 0))
	if e >= int(TownData.shop().enchMax):
		_no(s, p, &"enchant", &"max")
		return
	var fee := enchant_fee(p, e)
	if not can_enchant(s, p):
		_no(s, p, &"enchant", &"far")
	elif Bags.in_squares(p, &"orb1") == 0:
		_no(s, p, &"enchant", &"orb")
	elif _pays(s, p, &"enchant", fee):
		Bags.take_one(s, p, &"orb1")
		p.copper -= fee
		b["e"] = e + 1
		_tip_read(s, p)
		_done(s, p, &"enchant", {"id": b.id, "e": e + 1, "slot": slot, "copper": fee})
		Gear.changed(s, p, slot, &"enchant")


static func _tip_read(s: GameState, p: PlayerModel) -> void:
	if not p.stone.gem_tip:
		p.stone.gem_tip = 1
		s.events.emit(&"town_changed", {"player": p.id})


## The worn piece's steps go onto the new one as you put it on; the old one keeps the new one's.
static func _move_enchant(s: GameState, p: PlayerModel, square: int) -> void:
	var b := _at(p, square)
	var fee := move_fee(p, b)
	if fee < 0:
		return
	if not can_enchant(s, p):
		_no(s, p, &"move_enchant", &"far")
	elif not Gear.can_wear(p, b.id):
		_no(s, p, &"move_enchant", &"class")
	elif _pays(s, p, &"move_enchant", fee):
		var slot := Bags.item(b.id).slot
		var old: Dictionary = p.worn[slot]
		var e := int(old.e)
		var was := int(b.get("e", 0))
		p.copper -= fee
		b["e"] = e
		if was > 0:
			old["e"] = was
		else:
			old.erase("e")
		Gear.wear(s, p, square, &"move")
		_done(s, p, &"move_enchant", {"id": b.id, "e": e, "slot": slot, "copper": fee})


static func _star(s: GameState, p: PlayerModel, what: StringName, b: Dictionary) -> void:
	if b.is_empty() or Bags.item(b.id).slot == &"":
		return
	if what == &"star":
		p.keep[b.id] = 1
	else:
		p.keep.erase(b.id)
	_done(s, p, what, {"id": b.id})
	s.events.emit(&"town_changed", {"player": p.id})


static func _bank(s: GameState, p: PlayerModel, what: StringName, from: Array[Dictionary], to: Array[Dictionary], square: int) -> void:
	if square < 0 or square >= from.size() or from[square].is_empty():
		return
	if not at_bank(s, p):
		_no(s, p, what, &"far")
	elif not Bags.move(s, p, from, to, square):
		_no(s, p, what, &"bank_full" if what == &"bank_in" else &"bags_full")
	else:
		s.events.emit(&"town_changed", {"player": p.id})


static func _destroy(s: GameState, p: PlayerModel, square: int) -> void:
	var b := _at(p, square)
	if b.is_empty():
		return
	if Bags.item(b.id).slot != &"":
		_no(s, p, &"destroy", &"gear")
	else:
		_done(s, p, &"destroy", {"id": b.id, "n": b.n})
		Bags.clear(s, p, [square])
