class_name AreaPics
extends RefCounted
## An area's big pictures (ground, wind sheet, water, things, darkness, firelight), readable a slab at a time, so the next area can
## be made ready while you walk without a stutter (ahead.gd). A browser game has one thread: unpacking a whole ground picture stops a
## phone for ~0.2 s, a slab of it for a few ms. tools/godot_bake_areas.sh cuts them into assets/<area>/pics.slabs (bake_pics.gd);
## the web build carries only that file, not the PNGs. Slabs cut from an older PNG are never used: the PNG itself is, in one go.

const NAMES := ["ground", "wind", "water_loops", "things_atlas", "light", "glow"]
const FILE := "res://assets/%s/pics.slabs"
const PNG := "res://assets/%s/%s.png"
const SLAB_PX := 128 * 1024               # about 10 ms on a phone

var area := ""
var _made := {}                           # name -> Texture2D
var _index := {}                          # name -> {src, w, h, format, slabs: [[from, bytes]...]}
var _file: FileAccess
var _from := 0                            # where the first slab starts
var _bytes := PackedByteArray()           # the picture being put together


func _init(id: String) -> void:
	area = id
	if FileAccess.file_exists(FILE % id):
		_file = FileAccess.open(FILE % id, FileAccess.READ)
		_index = _file.get_var()
		_from = _file.get_position()


## The picture, null if this area has none of that name.
func pic(name: String) -> Texture2D:
	return _made.get(name)


## Everything there is to do, in small pieces. Whoever runs them keeps this object until the last one is done.
func steps() -> Array[Callable]:
	var out: Array[Callable] = []
	for name: String in NAMES:
		var png: String = PNG % [area, name]
		var d: Dictionary = _index.get(name, {})
		if d.is_empty() or FileAccess.file_exists(png) and FileAccess.get_md5(png) != d.src:
			if ResourceLoader.exists(png):
				out.append(_whole.bind(name))
			continue
		for s: Array in d.slabs:
			out.append(_slab.bind(s, int(d.format)))
		out.append(_finish.bind(name))
	return out


func _whole(name: String) -> void:
	_made[name] = load(PNG % [area, name])


func _slab(s: Array, format: int) -> void:
	_file.seek(_from + int(s[0]))
	var im := Image.new()
	im.load_webp_from_buffer(_file.get_buffer(int(s[1])))
	if im.get_format() != format:         # a slab with nothing see-through in it comes back without that channel
		im.convert(format)
	_bytes.append_array(im.get_data())


func _finish(name: String) -> void:
	var d: Dictionary = _index[name]
	_made[name] = ImageTexture.create_from_image(Image.create_from_data(int(d.w), int(d.h), false, int(d.format), _bytes))
	_bytes = PackedByteArray()


## Cuts one area's pictures into its slabs file. False if something didn't come back exactly the same.
static func bake(id: String) -> bool:
	var index := {}
	var all := PackedByteArray()
	for name: String in NAMES:
		var png: String = PNG % [id, name]
		if not ResourceLoader.exists(png):
			continue
		var im := (load(png) as Texture2D).get_image()
		var alpha := im.detect_alpha() != Image.ALPHA_NONE
		im.convert(Image.FORMAT_RGBA8 if alpha else Image.FORMAT_RGB8)
		var rows := maxi(1, floori(float(SLAB_PX) / im.get_width()))
		var slabs := []
		for y in range(0, im.get_height(), rows):
			var b := im.get_region(Rect2i(0, y, im.get_width(), mini(rows, im.get_height() - y))).save_webp_to_buffer(false)
			slabs.append([all.size(), b.size()])
			all.append_array(b)
		index[name] = {"src": FileAccess.get_md5(png), "w": im.get_width(), "h": im.get_height(), "format": im.get_format(), "slabs": slabs}
	var f := FileAccess.open(FILE % id, FileAccess.WRITE)
	if f == null:
		return false
	f.store_var(index)
	f.store_buffer(all)
	f.close()
	return _same(id)


static func _same(id: String) -> bool:
	var p := AreaPics.new(id)
	for name: String in p._index:
		var d: Dictionary = p._index[name]
		for s: Array in d.slabs:
			p._slab(s, int(d.format))
		var was := (load(PNG % [id, name]) as Texture2D).get_image()
		was.convert(int(d.format))
		if not _looks_same(was.get_data(), p._bytes, int(d.format)):
			push_error("%s %s: slabs differ from the picture" % [id, name])
			return false
		p._bytes = PackedByteArray()
	return true


## The same but for the colour of pixels that can't be seen at all.
static func _looks_same(a: PackedByteArray, b: PackedByteArray, format: int) -> bool:
	if a == b:
		return true
	if a.size() != b.size() or format != Image.FORMAT_RGBA8:
		return false
	for i in range(0, a.size(), 4):
		if a[i + 3] != b[i + 3] or a[i + 3] > 0 and (a[i] != b[i] or a[i + 1] != b[i + 1] or a[i + 2] != b[i + 2]):
			return false
	return true
