class_name RoomChests
extends RoomPart
## The area's chests (js/render.js drawChest): the oak chest shut, open with the gold still in it for a moment, then emptied (one
## coin left); the buried lockbox; the chest that drops in where a boss vanished. They stand among the characters and never
## block anyone, as on the web. Open means opened by you: everyone has their own turn. The words are in room_words.gd.

const GOLD_S := 1.2                  # CHEST_GOLD
const DROP_S := 0.22
const DROP_PX := 14.0
const DUST: Array[Color] = [Color("#6e6458"), Color("#8a7f70"), Color("#5a5248")]
const LOOKS := ["chest_shut", "chest_shut2", "chest_full", "chest_open", "box_shut", "box_open"]

var _bits := {}                      # RoomChest -> SortBit
var _odd := {}                       # RoomChest -> which of the two shut pictures: goes with where it first stood
var _past: Array = []                # a neighbour's chests past a joined border: [SortBit, entry], looks only


func begin() -> void:
	RoomSheet.load_it()
	for p: Array in RoomSheet.info.past.get(home.world.area_id, []):
		_past.append([_bit(p), p])


func warm(on: Node2D) -> void:
	warm_bit(on, RoomSheet.tex)


func _bit(key: Variant) -> SortBit:
	var b := SortBit.new()
	b.picture = _draw.bind(key)
	return keep(b, home.world.sorted) as SortBit


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"chest_opened" and d.player == home.me:
		home.specks.burst(Vector2(d.x, d.y - 4) + origin, FxHome.GOLD, 10 if d.small else 16, true)


func tick(_dt: float) -> void:
	for c in rooms.chests:
		if not _bits.has(c):
			_bits[c] = _bit(c)
			_odd[c] = (floori(c.x / GameMap.T) + floori(c.y / GameMap.T)) % 2 == 1
		var b: SortBit = _bits[c]
		var since := state.time - c.pop_at
		if since < 0.0:
			b.visible = false
			continue
		var k := minf(1.0, since / DROP_S)
		var up := roundi((1.0 - k * k) * DROP_PX)
		if up == 0 and b.look >= 100:                  # it lands with a bump of dust
			home.specks.bits(Vector2(c.x, c.y) + origin, DUST, 10, 18.0, 4.0, 0.9)
		var at := FxSheet.rv(c.pos() + origin)
		b.place(at, at.y, up * 100 + _look(c, _odd[c]))
	for q: Array in _past:
		var p: Array = q[1]
		var there: AreaRooms = state.run.rooms_of.get(p[4])
		var c: RoomChest = there.chests[p[5]] if there and there.chests.size() > p[5] else null
		var at := FxSheet.rv(Vector2(p[0], p[1]) + origin)
		(q[0] as SortBit).place(at, at.y, _look(c, p[3] == 1) if c else 4 if p[2] else 0 if p[3] == 1 else 1)


func _look(c: RoomChest, odd: bool) -> int:
	var open := c.opened.has(home.me)
	if c.small:
		return 5 if open else 4
	if open:
		return 2 if state.time - c.opened[home.me] < GOLD_S else 3
	return 0 if odd else 1


func _draw(on: SortBit, _key: Variant) -> void:
	RoomSheet.put(on, LOOKS[on.look % 100], Vector2(0, -(on.look / 100)))
