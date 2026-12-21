class_name SaveFile
extends RefCounted
## Reads and writes the save on this device (in a browser, Godot keeps user:// in the browser's own storage).
## A write goes to a new file first and the last good save is kept as a backup, so a phone dying halfway through a
## write costs a few seconds of play, never a character.

var path: String


func _init(p := "user://save.json") -> void:
	path = p


func read() -> Dictionary:
	for f: String in [path, path + ".bak"]:
		var d := _read_one(f)
		if not d.is_empty():
			return d
	return SaveSchema.fresh()


func _read_one(f: String) -> Dictionary:
	if not FileAccess.file_exists(f):
		return {}
	var j := JSON.new()                          # not parse_string: a damaged save is expected, not an error to print
	if j.parse(FileAccess.get_file_as_string(f)) != OK:
		return {}
	return SaveSchema.upgrade(j.data)


func write(d: Dictionary) -> bool:
	var f := FileAccess.open(path + ".new", FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(d))
	f.close()
	if not _read_one(path).is_empty():           # only a save that still reads may become the backup
		DirAccess.rename_absolute(path, path + ".bak")
	return DirAccess.rename_absolute(path + ".new", path) == OK


func erase() -> void:
	for f: String in [path, path + ".bak", path + ".new"]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
