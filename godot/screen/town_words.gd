class_name TownWords
extends RefCounted
## What the log and the banner say when a townsperson or the stone does something with your things (js/ui.js, js/combat.js,
## the web game's words). hud.gd asks for each event; "" / [] = nothing to say. The bag and bank windows show a refusal too.

const AUTO := ["Off", "White", "Up to green", "Up to blue"]
const AUTO_WHAT := ["Keep everything you pick up.", "White gear breaks into dust.", "White and green gear break into dust.",
	"White, green and blue gear break into dust."]
const FAR := {&"enchant": "Enchant at the gem cutter in Town 1.", &"move_enchant": "Move enchants at the gem cutter in Town 1.",
	&"buy_orb": "Buy orbs from the gem cutter or Marrow in Town 1.", &"sell": "Sell to Marrow in Town 1.",
	&"sell_junk": "Sell to Marrow in Town 1.", &"smelt": "Smelt at the smith in Town 1.", &"smelt_all": "Smelt at the smith in Town 1.",
	&"bank_in": "Visit the banker in Town 1.", &"bank_out": "Visit the banker in Town 1."}


static func line(kind: StringName, d: Dictionary) -> String:
	match kind:
		&"service":
			return _done(d)
		&"service_refused":
			return refused(d)
		&"journal_found":
			return "Journal: %s added to your collection." % UiTheme.item_name(d.id)
		&"dusted":
			return "Your orb breaks the %s into %d dust." % [UiTheme.item_name(d.id), d.dust]
		&"worn_changed":
			if d.get("how") == &"wear":
				return "You equip the %s." % UiTheme.item_name(d.id)
			if d.get("how") == &"unwear":
				return "You remove the %s." % UiTheme.item_name(d.was)
	return ""


static func banner(kind: StringName, d: Dictionary) -> Array:
	if kind == &"service" and d.act == &"enchant":
		return ["Enchanted", named(d.id, d.e), UiTheme.rarity_color(&"orb")]
	return []


## "+2 Cloth Cap".
static func named(id: StringName, e: int) -> String:
	return ("+%d " % e if e > 0 else "") + UiTheme.item_name(id)


static func _done(d: Dictionary) -> String:
	var name := named(d.id, d.get("e", 0)) if d.has("id") else ""
	match d.act:
		&"sell":
			return "Marrow pays you %d copper for the %s%s." % [d.copper, name, " ×%d" % d.n if d.n > 1 else ""]
		&"sell_junk":
			return "Marrow pays you %d copper for your junk." % d.copper if d.copper > 0 else "You have no junk to sell."
		&"buy_orb":
			return "You buy an Enchant Orb for %d copper." % d.copper
		&"break_down":
			return "You break down the %s into %d orb dust." % [name, d.dust]
		&"smelt":
			return "The smith smelts the %s: %d orb dust and %d copper." % [name, d.dust, d.copper]
		&"smelt_all":
			return "The smith smelts %d piece%s: %d orb dust and %d copper." % [d.n, "s" if d.n > 1 else "", d.dust, d.copper]
		&"enchant":
			return "The orb sinks into your gear: %s." % name
		&"move_enchant":
			return "Your +%d moves onto the %s (%d copper)." % [d.e, UiTheme.item_name(d.id), d.copper]
		&"star":
			return "Starred: every %s is kept." % name
		&"unstar":
			return "%s unstarred." % name
		&"auto_dust":
			return "Auto-disenchant: %s. %s" % [AUTO[d.mode].to_lower(), AUTO_WHAT[d.mode]]
		&"destroy":
			return "You destroy the %s." % name
	return ""


static func refused(d: Dictionary) -> String:
	match d.why:
		&"far":
			return FAR.get(d.act, "")
		&"bags_full":
			return "Your bags are full."
		&"bank_full":
			return "The bank is full."
		&"starred":
			return "%s is starred. Unstar it first." % UiTheme.item_name(d.id)
		&"orb":
			return "You need an Enchant Orb."
		&"dust":
			return "You need %d dust." % d.need
		&"copper":
			match d.act:
				&"buy_orb":
					return "An orb costs %d copper; you have %d." % [d.need, d.have]
				&"move_enchant":
					return "Moving the enchant costs %d copper; you have %d." % [d.need, d.have]
			return "This step costs %d copper; you have %d." % [d.need, d.have]
		&"not_gear":
			return "Only gear breaks down into dust."
		&"safe":
			return "That one is kept safe: tap Done, then pick it to break it down."
		&"nothing":
			return "Nothing for the smith: he takes blues and pinks (not starred or enchanted ones)."
		&"class":
			return "Your class can't use this."
	return ""
