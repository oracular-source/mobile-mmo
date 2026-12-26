class_name TopFrames
extends Control
## The top of the screen (js/frames.js, js/render.js ui): your frame left, your target's right, the effects under each, your pet's
## row, your cast bar and the "Next" chip. Reads the state once a frame; every part draws again only when it looks different.
## It also says how far down its two columns reach, so the quest line, the minimap and a talk stand under them (hud_windows.gd).

signal portrait_pressed                  # your frame was tapped: the bags

const LEFT := Vector2(8, 11)             # page px, the web game's places
const RIGHT := Vector2(367, 11)
const FX_Y := 113.0                      # the effect icons, one row always kept free
const QUEST_Y := 156.0                   # the quest line's place with one row of effects
const QUEST_H := 53.0
const FX_EVERY := 0.1                    # the web game's HUD clock
const SLOP := 24.0

var state: GameState
var me := -1
var settings: GameSettings
var party: Party                         # who you play together with (net/party.gd)
var you := UnitFrame.new(true)
var foe := UnitFrame.new(false)
var your_fx := FxRow.new()
var foe_fx := FxRow.new()
var pet := PetRow.new()
var friend := FriendRow.new()            # who you play together with, under your pet
var casting := OwnCast.new()
var quest_shown := false                 # the quest line stands between the effects and the pet's row
var _fx_t := 0.0
var _finger := -1
var _from := Vector2.ZERO
var _warming := false


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	you.position = LEFT
	you.warn_low = true
	you.mouse_filter = Control.MOUSE_FILTER_STOP
	you.gui_input.connect(_touched)
	foe.position = RIGHT
	your_fx.position = Vector2(LEFT.x + 2.0, FX_Y)
	foe_fx.position = Vector2(RIGHT.x + 2.0, FX_Y)
	for c: Control in [you, foe, pet, friend, casting, foe_fx, your_fx]:
		add_child(c)
	foe.visible = false
	foe_fx.visible = false
	s.events.listen(_on_event)


func layout(page_size: Vector2) -> void:
	size = page_size
	for c: Control in [you, you.face, foe]:                   # the pictures stand on whole screen pixels
		c.queue_redraw()


func set_me(id: int) -> void:
	me = id
	you.set_loot(false)
	your_fx.forget()
	foe_fx.forget()
	_fx_t = 0.0


func covers(p: Vector2) -> bool:
	return portrait_rect().has_point(p) or your_fx.covers(p) or foe_fx.covers(p) or friend.covers(p)


## What a tap opens the bags with: all of your frame (page px).
func portrait_rect() -> Rect2:
	return Rect2(you.position, you.size)


## How far down (page px) your column and your target's reach right now.
func left_bottom() -> float:
	var y := FX_Y + your_fx.size.y
	if quest_shown:
		y = quest_y() + QUEST_H
	if pet.visible:
		y += 7.0 + PetRow.SIZE.y
	return y + 7.0 + FriendRow.HIGH if friend.visible else y


func right_bottom() -> float:
	return FX_Y + foe_fx.size.y


func quest_y() -> float:
	return QUEST_Y + (your_fx.rows - 1) * FxRow.STEP


## below: nothing may start above this (someone is talking).
func arrange(below: float) -> void:
	pet.position = Vector2(LEFT.x, (quest_y() + QUEST_H if quest_shown else FX_Y + your_fx.size.y) + 7.0)
	friend.position = pet.position + Vector2(0, PetRow.SIZE.y + 7.0 if pet.visible else 0.0)
	if Pc.on:                                                # right over the spell bar (web 82 px up)
		casting.position = Vector2(roundf(size.x / 2.0), size.y - 224.0)
	else:
		casting.position = Vector2(OwnCast.MIDDLE, maxf(maxf(OwnCast.TOP, left_bottom() + 7.0), below))


## The bags were opened: nothing in them is new any more.
func seen_bags() -> void:
	you.set_loot(false)


func refresh() -> void:
	var p := state.player(me)
	if p == null or _warming:
		return
	you.title = p.called()
	you.level = p.lvl
	you.hp = p.hp / p.max_hp()
	var mm := p.max_mp()
	you.mp = p.mp / mm if mm > 0.0 else -1.0
	var need := state.tuning.need(p.lvl)
	you.xp = float(p.xp) / need if need > 0 and p.lvl < state.tuning.level_cap else 1.0
	you.sync()
	casting.show_player(p)
	pet.show_pet(state, p.pets[0] if not p.pets.is_empty() else null)
	var f: Array = party.friends() if party else []
	var here := state.player(f[0].pid) if not f.is_empty() else null
	friend.show_friend(f[0] if not f.is_empty() else {}, here, here != null and p.ally_id == here.id)
	var t := state.mob(p.target_id)
	var has := t != null and not t.dead
	if has != foe.visible:
		foe.visible = has
		foe_fx.visible = has
		foe_fx.forget()
		_fx_t = 0.0
	if has:
		_show_foe(p, t)
	_fx_t -= get_process_delta_time()
	if _fx_t > 0.0:
		return
	_fx_t = FX_EVERY
	you.face.show_player(p)
	var rows := clampi(int(settings.at(&"fxRows")), 1, 2) if settings else 1
	your_fx.show_list(Effects.on_you(state, p), rows)
	if has:
		foe_fx.show_list(Effects.on_target(p, t), rows)


func _show_foe(p: PlayerModel, t: MobModel) -> void:
	if foe.mob != t.type:
		foe.mob = t.type
		foe.title = PetRow.bare(t.def.display_name)
		foe.trait_line = " · ".join(PackedStringArray((["Undead"] if t.def.undead else []) + (["Armored"] if t.def.armor >= 0.5 else [])))
	foe.level = t.lv
	foe.tint = UiTheme.con(t.lv - p.lvl)
	foe.level_tint = foe.tint
	foe.hp = t.hp / t.maxhp
	var c := CastBars.cast_of(t)
	if not c.is_empty():
		foe.set_cast(c.name, c.t / maxf(0.01, c.dur))
	elif t.charge == &"wind":
		foe.set_cast("Charge", 1.0 - float(t.mem.get("wind_t", 0.0)) / BoarCharge.WIND)
	else:
		foe.set_cast("", 0.0)
	foe.sync()


## Draws both frames, a cast bar and every effect icon once, nearly invisible, so the first fight doesn't stop the phone
## (see DeathPanel.warm).
func warm() -> void:
	if _warming:
		return
	_warming = true
	var alpha := modulate.a
	modulate.a = 0.02
	foe.visible = true
	foe_fx.visible = true
	foe.mob = &"rat"
	foe.title = UiTheme.LETTERS
	foe.trait_line = UiTheme.LETTERS
	var list: Array[Dictionary] = []
	var t := MobModel.new()                                 # a monster with everything on it
	for k: StringName in [&"mez", &"stun", &"fear", &"root", &"snare", &"aslow", &"discord", &"weak_t", &"crack", &"mark"]:
		t.set(k, 9.0)
	t.chill = 1
	var p := state.player(me)
	list.append_array(Effects.on_target(p, t))
	for a in p.cls.abilities:
		list.append({"k": String(a.id), "icon": String(a.icon), "col": a.color, "name": a.display_name, "t": 1.0, "stack": "x1", "deb": false, "oth": false})
	foe_fx.show_list(list, 4)
	for on: bool in [false, true]:
		foe.set_cast(UiTheme.LETTERS if on else "", 0.5)
		foe.sync()
		for i in UiTheme.WARM_FRAMES:
			await get_tree().process_frame
	foe.set_cast("", 0.0)
	foe.mob = &""
	foe.visible = false
	foe_fx.visible = false
	list.clear()
	foe_fx.show_list(list, 1)
	modulate.a = alpha
	_warming = false


## A tap anywhere on your frame; any finger, so it works while the thumb steers.
func _touched(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	you.accept_event()
	if e.pressed:
		_finger = e.index
		_from = e.position
	elif e.index == _finger:
		_finger = -1
		if Rect2(Vector2.ZERO, you.size).grow(SLOP).has_point(e.position):
			portrait_pressed.emit()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) == me and (kind == &"loot" or kind == &"tut_gift" and d.what in [&"ring", &"orbs", &"bag_mark"]):
		you.set_loot(true)
