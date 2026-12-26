#!/usr/bin/env python3
"""The small life of the Zone 1 areas side by side, web game above, Godot below, true light (tools/godot_fx_compare.py does the
work). Animals roll their own dice in both, so poses and moments differ; the drawing, the places and the light must not.
  python3 tools/godot_life_compare.py --out /tmp/life [--only paddock,graves]"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_fx_compare as fxc

FR = [2, 90, 180, 270]
fxc.CELL, fxc.Z = 112, 4
# at: where you stand (map px); look: where the middle of the picture is from there
fxc.SCENES = {
    'paddock': {'area': 'town1', 'at': [482, 262], 'look': [0, -86], 'frames': FR},
    'stable': {'area': 'town1', 'at': [400, 330], 'look': [0, -70], 'frames': FR},
    'dog': {'area': 'town1', 'at': [225, 262], 'look': [-20, -20], 'frames': FR},
    'graves': {'area': 'graveyard', 'at': [610, 262], 'look': [-10, -50], 'frames': FR},
    'tower': {'area': 'graveyard', 'at': [376, 210], 'look': [0, -80], 'frames': FR},
    'cryptmouth': {'area': 'graveyard', 'at': [216, 350], 'look': [0, -60], 'frames': FR},
    'crypt': {'area': 'crypt', 'at': [352, 480], 'look': [0, -50], 'frames': FR},
    'deer': {'area': 'wolfwood', 'at': [1040, 400], 'look': [-90, 0], 'frames': FR},
    'firefly': {'area': 'wolfwood', 'at': [808, 640], 'look': [0, -20], 'frames': FR},
    'chapelpond': {'area': 'chapel', 'at': [330, 240], 'look': [-20, -60], 'frames': FR},
    'censer': {'area': 'chapel', 'at': [600, 540], 'look': [0, -40], 'frames': FR},
    'pillars': {'area': 'boar_cave', 'at': [150, 130], 'look': [0, -20], 'frames': FR},
}
if __name__ == '__main__':
    fxc.main()
