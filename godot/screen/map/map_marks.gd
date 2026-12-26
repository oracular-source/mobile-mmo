class_name MapMarks
extends RefCounted
## What is marked on the minimap and the map, and how it's drawn (js/minimap.js): the area's places you've found, ways out
## (always shown, so you can leave), where your quest points, the wizard on his tour, your souls, friends. A mark is
## {x, y (tiles, its middle), name, icon, pic, col, way: a way out or down, goal: points at you from the rim, to, sub}.

const SHEET := "res://assets/map/marks.png"
const GOAL := Color("#c9b6ff")
const SOUL := Color("#f2fbff")
const FRIEND := Color("#7fd0ff")
const EVERY := 0.25                       # seconds between looks at what moved (the wizard, friends)
const PAGE_PX := 1.85                     # page px per web px: an icon pixel at Small
const SIZES := {"S": 1.0, "M": 1.5, "L": 2.0}
const WHAT := {"exit": "Way out", "town": "Way out", "door": "Way down", "fire": "Rest spot", "skull": "Named", "chest": "Hidden chest",
	"mark": "Marker", "soul": "Soul"}
const WAY: Array[String] = ["east", "south", "west", "north"]
const EIGHT: Array[String] = ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"]

static var _sheet: Texture2D


static func sheet() -> Texture2D:
	if _sheet == null:
		_sheet = load(SHEET)
	return _sheet


static func list(s: GameState, p: PlayerModel, area: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for q: Dictionary in Places.of(area).get("pins", []):
		if q.open or Explored.has_seen(p, area, int(q.x), int(q.y)):
			out.append({"x": q.x + 0.5, "y": q.y + 0.5, "name": q.name, "icon": q.icon, "pic": "exit%d" % int(q.rot) if q.icon == "exit" else q.icon,
				"rot": int(q.rot), "col": Color(str(Places.all().colors[q.icon])), "way": q.way, "goal": false, "to": q.get("to", ""), "sub": ""})
	for m in Quests.marks(p):
		if m.area == area:
			out.append(_goal(m.x / GameMap.T, m.y / GameMap.T, m.label, "mark", GOAL, "Your quest"))
	var w := Tutorial.mark(s, p)
	if not w.is_empty() and w.area == area:
		out.append(_goal(w.x + 0.5, w.y + 0.5, "The wizard", "mark", GOAL, "He's waiting for you"))
	for q in p.souls:
		if q.area == area:
			out.append(_goal(q.x / GameMap.T, q.y / GameMap.T, "Your soul", "soul", SOUL, "Walk here to take your XP back"))
	return out


static func _goal(x: float, y: float, text: String, icon: String, col: Color, sub: String) -> Dictionary:
	return {"x": x, "y": y, "name": text, "icon": icon, "pic": icon, "rot": 0, "col": col, "way": false, "goal": true, "to": "", "sub": sub}


## The other players in your area, in tiles.
static func friends(s: GameState, me: int) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for id: int in s.players:
		if id != me:
			out.append(s.players[id].pos() / GameMap.T)
	return out


## Whole screen pixels per icon pixel, in page px.
static func unit(on: Control, pin_size: String) -> float:
	var s := maxf(0.01, on.get_global_transform_with_canvas().get_scale().x)
	return maxf(1.0, roundf(PAGE_PX * s * float(SIZES.get(pin_size, 1.0)))) / s


## An icon with its middle at a spot (page px), on a whole screen pixel. The control's filter must be nearest.
static func draw_icon(on: Control, m: Dictionary, at: Vector2, u: float) -> void:
	var r: Array = Places.all().marks[m.pic]
	var to := on.get_global_transform_with_canvas()
	var size := Vector2(r[2], r[3]) * u
	var corner := to.affine_inverse() * (to * (at - size / 2.0)).round()
	on.draw_texture_rect_region(sheet(), Rect2(corner, size), Rect2(r[0], r[1], r[2], r[3]), m.col)


## One of the smooth shapes: "you" (a pointer), "rim" (an arrow at the edge), "friend" (a dot). half: half its picture, page px.
static func draw_shape(on: Control, what: String, at: Vector2, angle: float, half: float, col := Color.WHITE) -> void:
	var r: Array = Places.all().marks[what]
	on.draw_set_transform(at, angle)
	on.draw_texture_rect_region(sheet(), Rect2(-half, -half, half * 2.0, half * 2.0), Rect2(r[0], r[1], r[2], r[3]), col)
	on.draw_set_transform(Vector2.ZERO)


static func draw_you(on: Control, p: PlayerModel, at: Vector2, u: float) -> void:
	draw_shape(on, "you", at, p.face.angle(), u * 24.0 / 5.0)


## An arrow on the rim of a box, pointing at a spot outside it.
static func draw_rim(on: Control, box: Rect2, at: Vector2, u: float, col: Color) -> void:
	var c := box.get_center()
	var d := at - c
	var k := minf(box.size.x / 2.0 / maxf(0.001, absf(d.x)), box.size.y / 2.0 / maxf(0.001, absf(d.y)))
	draw_shape(on, "rim", c + d * k, d.angle(), u * 3.0 * 24.0 / 14.0, col)


## "12 tiles north-east" from you.
static func way_to(p: PlayerModel, m: Dictionary) -> String:
	var d := Vector2(m.x, m.y) - p.pos() / GameMap.T
	var n := roundi(d.length())
	return "right here" if n < 2 else "%d tiles %s" % [n, EIGHT[posmod(roundi(d.angle() / (PI / 4.0)), 8)]]
