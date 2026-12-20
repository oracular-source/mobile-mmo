## Reads an area's data (godot/game/areas/generated/<area>/area.json, made by tools/godot_import_map.py) into plain data.
## No drawing and no nodes: the rules layer uses it headless (sim, tests, a server later), the screen layer reads the same
## object to place the exported pictures.
## Use:  var a = AreaLoader.load_area("crossroads")   (preload this file as AreaLoader)
##       if a.errors.is_empty(): a.solid_at_px(x, y) ...
extends RefCounted

const FORMAT := 1
const GENERATED := "res://game/areas/generated/%s/area.json"

# Walk codes per tile, as the web game builds them (js/area.js): what pathing and sight read.
const OPEN := 0
const WATER := 2
const SCENERY := 3
const SOLID_OBJECT := 5

var id := ""
var name := ""
var tile_px := 16
var w := 0                       # tiles
var h := 0
var w_px := 0                    # game pixels
var h_px := 0
var info := {}                   # tint, zone, levels, rules, wade, instance, enter, wake, start_exit, start_px...
var tiles: PackedStringArray     # one string per row, one character per tile
var legend := {}                 # tile character -> {name, walk, tags}
var walk := PackedByteArray()    # w*h walk codes (OPEN / WATER / SCENERY / SOLID_OBJECT)
var slow := PackedByteArray()    # w*h, 1 = wading or flood: slowed
# Collision. fine = the game's real grid (1 px cells, from the browser export); coarse = 4 px cells built from the text.
var coarse_cell := 4
var coarse_w := 0
var coarse_h := 0
var coarse := PackedByteArray()
var wet := PackedByteArray()     # coarse cells that are water (wading look, splashes)
var has_fine := false
var fine := PackedByteArray()    # w_px*h_px, 1 = solid
var objects: Array = []          # {kind, tile, size, blocks, footprint, hitbox_px, opt, look, light_tiles...}
var mob_types := {}              # type id -> {name, lv, pack, camp, named, rare, undead}
var spawns: Array = []           # {i, kind (spawn/named/rare/pack), type, x, y, tile, lv, group, route?, lying?, follow?...}
var camps: Array = []            # {id, members (spawn indexes), types, count, lv, x, y}
var named: Array = []
var exits: Array = []            # {name, tile, to, at?, land_tile?, rim?}
var joins: Array = []            # {side, map, dx, dy, from?, to?}
var edge: Array = []
var edge_thin: Array = []
var chests: Array = []
var fogs: Array = []
var lights: Array = []
var flames: Array = []
var critters: Array = []
var npcs: Array = []
var rat_holes: Array = []
var seals: Array = []
var lockins: Array = []
var bars: Array = []
var finale = null
var out_stairs = null
var errors: PackedStringArray = []


static func load_area(area_id: String) -> RefCounted:
	return load_file(GENERATED % area_id)


static func load_file(path: String) -> RefCounted:
	var a = new()
	var text := FileAccess.get_file_as_string(path)
	if text.is_empty():
		a.errors.append("can't read %s (run tools/godot_import_map.py)" % path)
		return a
	var d = JSON.parse_string(text)
	if typeof(d) != TYPE_DICTIONARY:
		a.errors.append("%s is not valid JSON" % path)
		return a
	a._read(d)
	return a


func _read(d: Dictionary) -> void:
	if int(d.get("format", 0)) != FORMAT:
		errors.append("area format %s, this loader reads %d: re-run the importer" % [d.get("format"), FORMAT])
		return
	id = d.id
	name = d.name
	tile_px = int(d.tile_px)
	w = int(d.size_tiles[0]); h = int(d.size_tiles[1])
	w_px = w * tile_px; h_px = h * tile_px
	for k in ["zone", "levels", "tint", "tint_def", "blend", "rules", "wade", "instance", "enter", "wake", "start_exit", "start_at_tile", "start_px"]:
		info[k] = d.get(k)
	tiles = PackedStringArray(d.tiles)
	legend = d.legend
	walk = _digits(d.walk, w, h, "walk")
	slow = _digits(d.slow, w, h, "slow")
	var c: Dictionary = d.collision
	coarse_cell = int(c.coarse.cell_px)
	coarse_w = int(c.coarse.w); coarse_h = int(c.coarse.h)
	coarse = _digits(c.coarse.rows, coarse_w, coarse_h, "coarse collision")
	wet = _digits(c.wet.rows, coarse_w, coarse_h, "wet")
	if c.fine != null:
		fine = _runs(c.fine.rle, int(c.fine.w), int(c.fine.h))
		has_fine = fine.size() == w_px * h_px
	objects = d.objects; mob_types = d.mob_types; spawns = d.spawns; camps = d.camps; named = d.named
	exits = d.exits; joins = d.join; edge = d.edge; edge_thin = d.edge_thin
	chests = d.chests; fogs = d.fogs_px; lights = d.lights_px; flames = d.flames_px
	critters = d.critters_px; npcs = d.npcs_px; rat_holes = d.rat_holes
	seals = d.seals; lockins = d.lockins; bars = d.bars; finale = d.finale; out_stairs = d.out_stairs
	if tiles.size() != h:
		errors.append("tiles has %d rows, size says %d" % [tiles.size(), h])
	for r in tiles:
		if r.length() != w:
			errors.append("a tile row is %d wide, size says %d" % [r.length(), w])
			break


## Rows of "0"/"1"/"5"... digits into one byte per cell.
func _digits(rows: Array, cw: int, ch: int, what: String) -> PackedByteArray:
	var out := PackedByteArray()
	if rows.size() != ch:
		errors.append("%s: %d rows, expected %d" % [what, rows.size(), ch])
		return out
	out.resize(cw * ch)
	var i := 0
	for r in rows:
		var s: String = r
		if s.length() != cw:
			errors.append("%s: a row is %d wide, expected %d" % [what, s.length(), cw])
			return PackedByteArray()
		for k in cw:
			out[i] = s.unicode_at(k) - 48
			i += 1
	return out


## Run lengths per row (open first, then solid, alternating) into one byte per pixel.
func _runs(rows: Array, cw: int, ch: int) -> PackedByteArray:
	var out := PackedByteArray()
	if rows.size() != ch:
		errors.append("fine collision: %d rows, expected %d" % [rows.size(), ch])
		return out
	out.resize(cw * ch)
	for y in ch:
		var x := 0
		var v := 0
		for n in rows[y]:
			var e := x + int(n)
			if e > cw:
				errors.append("fine collision row %d runs past the edge" % y)
				return PackedByteArray()
			if v == 1:
				_fill(out, y * cw + x, y * cw + e)
			x = e
			v = 1 - v
		if x != cw:
			errors.append("fine collision row %d is %d wide, expected %d" % [y, x, cw])
			return PackedByteArray()
	return out


static func _fill(a: PackedByteArray, from: int, to: int) -> void:
	for k in range(from, to):
		a[k] = 1


## Is this game pixel solid? Off the map counts as solid. Uses the game's real grid when the export is in.
func solid_at_px(x: float, y: float) -> bool:
	var px := int(floor(x)); var py := int(floor(y))
	if px < 0 or py < 0 or px >= w_px or py >= h_px:
		return true
	if has_fine:
		return fine[py * w_px + px] == 1
	return coarse[(py / coarse_cell) * coarse_w + px / coarse_cell] == 1


func walk_at(tx: int, ty: int) -> int:
	if tx < 0 or ty < 0 or tx >= w or ty >= h:
		return SCENERY
	return walk[ty * w + tx]


func solid_cells() -> int:
	var g := fine if has_fine else coarse
	return g.count(1)
