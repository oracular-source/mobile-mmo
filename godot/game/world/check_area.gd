## Headless check of the imported area data. Prints counts and any problem; exit code 1 if there's an error.
## Run:  godot --headless --path godot --script res://game/world/check_area.gd -- crossroads
extends SceneTree

const AreaLoader = preload("res://game/world/area_loader.gd")


func _init() -> void:
	var ids := OS.get_cmdline_user_args()
	if ids.is_empty():
		ids = PackedStringArray(["crossroads"])
	var bad := 0
	for area_id in ids:
		bad += _check(area_id)
	print("errors: %d" % bad)
	quit(1 if bad else 0)


func _check(area_id: String) -> int:
	var t0 := Time.get_ticks_msec()
	var a = AreaLoader.load_area(area_id)
	var ms := Time.get_ticks_msec() - t0
	var errs: PackedStringArray = a.errors.duplicate()
	if errs.is_empty():
		# Things the game needs to be true: mobs, chests and exits stand on open ground, every camp member exists,
		# every spawn's type is known, every exit tile is on the map.
		for s in a.spawns:
			if not a.mob_types.has(s.type):
				errs.append("spawn %d: unknown mob type %s" % [s.i, s.type])
			if a.solid_at_px(s.x, s.y):
				errs.append("spawn %d (%s) stands in something solid at %s,%s" % [s.i, s.type, s.x, s.y])
		for c in a.camps:
			for i in c.members:
				if int(i) >= a.spawns.size():
					errs.append("camp %s lists spawn %d, which doesn't exist" % [c.id, i])
		for e in a.exits:
			var tx := int(e.tile[0]); var ty := int(e.tile[1])
			if tx < 0 or ty < 0 or tx >= a.w or ty >= a.h:
				errs.append("exit %s is off the map" % e.name)
		for ch in a.chests:
			if a.solid_at_px(ch.x, ch.y):
				errs.append("chest at %s,%s stands in something solid" % [ch.tx, ch.ty])
		var sp: Array = a.info.start_px
		if a.solid_at_px(sp[0], sp[1]):
			errs.append("the start spot is solid")
	var monsters := 0
	for s in a.spawns:
		monsters += 1
	var walk_solid := 0
	for v in a.walk:
		if v != AreaLoader.OPEN:
			walk_solid += 1
	print("%s (%s): %dx%d tiles, loaded in %d ms" % [a.id, a.name, a.w, a.h, ms])
	print("  camps %d, monsters %d (named %d), mob types %d, exits %d, joins %d, objects %d, chests %d" % [
		a.camps.size(), monsters, a.named.size(), a.mob_types.size(), a.exits.size(), a.joins.size(), a.objects.size(), a.chests.size()])
	print("  lights %d, flames %d, critters %d, npcs %d, fogs %d" % [a.lights.size(), a.flames.size(), a.critters.size(), a.npcs.size(), a.fogs.size()])
	print("  solid tiles %d of %d; solid cells: coarse %d of %d (%d px), fine %s" % [
		walk_solid, a.w * a.h, a.coarse.count(1), a.coarse.size(), a.coarse_cell,
		("%d of %d (1 px)" % [a.fine.count(1), a.fine.size()]) if a.has_fine else "not exported"])
	for e in errs:
		printerr("  ERROR " + e)
	return errs.size()
