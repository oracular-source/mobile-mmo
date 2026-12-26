class_name Critter
extends RefCounted
## One small living thing. Looks only: nothing in the rules knows it is there. Each family is a file in this folder; which
## name on the map makes which family is world_life.gd's list. Positions are ground-picture pixels, its feet.

var life: WorldLife
var kind := ""
var home := Vector2.ZERO
var at := Vector2.ZERO
var dir := 1
var t := 0.0                      # seconds in what it is doing
var doing := &"sit"
var beat := 0.0                   # its own offset, so no two move in step
var still := false                # a neighbour area's, seen past the border: it keeps to its spot
var bit: SortBit                  # its place among the characters, for those with a body on the ground


func setup(_d: Dictionary, _i: int) -> void:
	pass


## near: how far you are from it; from_home: from its spot. Both huge while you lie dead.
func tick(_dt: float, _near: float, _from_home: float) -> void:
	pass


## The layers it wants to draw in (FxKind.FLOOR...), right now.
func layers() -> int:
	return 0


func draw(_on: CanvasItem, _layer: int) -> void:
	pass


static func some(a: float, b: float) -> float:
	return randf_range(a, b)


## Shows its picture i among the characters. up: px off the ground; rows: only its top rows (FxSheet.put).
## one_sided: never mirrored (a horse from the front or behind).
func stand(sheet: FxSheet, i: int, up := 0.0, rows := 0, one_sided := false) -> void:
	if bit == null:
		bit = SortBit.new()
		bit.picture = _stand
		life.world.sorted.add_child(bit)
	_sheet = sheet
	_pic = i
	_up = up
	_rows = rows
	_flip = dir < 0 and not one_sided
	bit.place(FxSheet.rv(at), FxSheet.r(at.y), i * 2 + (1 if _flip else 0) + (int(up * 4.0) + 64) * 1024 + rows * 1048576)


var _sheet: FxSheet
var _pic := 0
var _up := 0.0
var _rows := 0
var _flip := false

func _stand(on: SortBit) -> void:
	_sheet.put(on, Vector2(0, -FxSheet.r(_up)), _pic, _flip, Color.WHITE, _rows)


func hide() -> void:
	if bit:
		bit.visible = false
