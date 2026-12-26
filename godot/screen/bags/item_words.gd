class_name ItemWords
extends RefCounted
## How an item's stats read (js/state.js itemStats, lvTag, trickLine; js/ui.js detailStrip's comparison).

const NAMES := {&"armor_class": "AC", &"stamina": "STA", &"strength": "STR", &"dexterity": "DEX", &"wisdom": "WIS", &"intelligence": "INT"}
const SLOT_NAMES := {&"offhand": "Off-hand"}
const TRICK := Color("#b57bff")


## One decimal at most, none when it's whole (state.js r1).
static func num(v: float) -> String:
	return String.num(snappedf(v, 0.1), 1).trim_suffix(".0")


static func slot_name(slot: StringName) -> String:
	return SLOT_NAMES.get(slot, String(slot).capitalize())


## " · Lv 6", shown capped: 15 reads as 14's stats.
static func level(lv: int) -> String:
	return " · Lv %d" % mini(lv, Gear.CAP) if lv > 0 else ""


## "AC 4 · STA +2".
static func stats(b: Dictionary) -> String:
	var st := Gear.item_stats(b)
	var out: Array[String] = []
	for k: StringName in NAMES:
		if st.has(k):
			out.append(("AC " if k == &"armor_class" else NAMES[k] + " +") + num(st[k]))
	return " · ".join(out) if not out.is_empty() else "No stats"


## "vs Cloth Cap · Lv 2: AC +3 · STA -1", as FlowText pieces: what you'd gain green, what you'd lose red.
static func against(p: PlayerModel, b: Dictionary, slot: StringName) -> Array:
	var old: Dictionary = p.worn.get(slot, {})
	var out: Array = [[StringName(Gear.compare(p, b))]]
	out += FlowText.words("vs " + ("nothing worn" if old.is_empty() else TownWords.named(old.id, old.get("e", 0)) + level(old.get("lv", 0))) + ":", UiTheme.DIM)
	var diff := Gear.item_stats(b)
	var had := Gear.item_stats(old)
	for k: StringName in had:
		diff[k] = diff.get(k, 0.0) - had[k]
	var parts: Array = []
	for k: StringName in NAMES:
		var v := snappedf(diff.get(k, 0.0), 0.1)
		if v != 0.0:
			parts.append(["%s %s%s" % [NAMES[k], "+" if v > 0.0 else "", num(v)], UiTheme.BETTER if v > 0.0 else UiTheme.WARN])
	if parts.is_empty():
		out.append(["same", UiTheme.DIM])
	for i in parts.size():
		if i > 0:
			out.append([" · ", UiTheme.INK])
		out.append(parts[i])
	return out


## A pink's own trick for your class.
static func trick(p: PlayerModel, it: ItemDef) -> String:
	return it.tricks.get(String(p.cls.id), it.tricks.get("all", {})).get("desc", "")
