class_name RoomPart
extends RefCounted
## One thing rooms show (rooms_look.gd makes them). Map px + origin = ground px. It frees the nodes it makes in leave().

var home: FxHome
var state: GameState
var rooms: AreaRooms
var info: Dictionary = {}            # assets/<area>/rooms.json, {} where there is none
var origin := Vector2.ZERO
var _nodes: Array[Node] = []


func begin() -> void:
	pass


## Draw every picture and shader once into `on` (under the black veil).
func warm(_on: Node2D) -> void:
	pass


func heard(_kind: StringName, _d: Dictionary) -> void:
	pass


func tick(_dt: float) -> void:
	pass


func lights(_on: DarkLights) -> void:
	pass


func busy(_layer: int) -> bool:
	return false


func draw(_on: CanvasItem, _layer: int) -> void:
	pass


func leave() -> void:
	for n in _nodes:
		if is_instance_valid(n):
			n.queue_free()
	_nodes.clear()


## A node of its own under `parent` (it goes when the look does). at: which child, -1 = last.
func keep(n: Node, parent: Node, at := -1) -> Node:
	parent.add_child(n)
	if at >= 0:
		parent.move_child(n, at)
	_nodes.append(n)
	return n


## A small see-nothing copy for warm(): the texture, with the shader if it has one.
static func warm_bit(on: Node2D, tex: Texture2D, mat: Material = null) -> void:
	var s := Sprite2D.new()
	s.texture = tex
	s.region_enabled = true
	s.region_rect = Rect2(0, 0, 4, 4)
	s.material = mat
	on.add_child(s)
