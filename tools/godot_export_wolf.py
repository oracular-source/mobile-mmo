#!/usr/bin/env python3
"""GODOT1 pilot: the blight wolf's export, now done by the general monster exporter (tools/godot_export_mob.py).

  python3 tools/godot_export_wolf.py   -> godot/assets/wolf/ (same as: python3 tools/godot_export_mob.py wolf)

Same frames, anchor and wolf.json keys as the pilot (checked pixel for pixel); the general exporter only adds fields
(timing table, stun picture, death shadow) and files (stun_e/w.png, the death shadow).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_mob

if __name__ == '__main__':
    godot_export_mob.main(['wolf'])
