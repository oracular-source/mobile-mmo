#!/usr/bin/env bash
# Works out every area's walk grid for the Godot build (godot/game/world/area_store.gd). Run after tools/godot_import_map.py;
# tools/godot_export_web.py also runs it, so a build can't ship an old grid.
set -e
cd "$(dirname "$0")/.."
godot --headless --path godot -s res://game/world/bake_areas.gd
godot --headless --path godot -s res://screen/bake_pics.gd
