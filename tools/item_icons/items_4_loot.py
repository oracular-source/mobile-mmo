"""Round 2: drops, keys and orbs keep their round 1 pictures (owner: reading), one per item."""
import importlib.util, os
_s = importlib.util.spec_from_file_location('loot1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons_3_loot.py'))
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
MAP = {'whisker': 'whisker', 'shell': 'beetle_shell', 'bone': 'bone', 'rag': 'grave_rag', 'pelt': 'wolf_pelt', 'tusk': 'boar_tusk',
       'cultrag': 'cowl', 'ember': 'cold_ember', 'dcultjunk': 'psalter', 'severed_paw': 'severed_paw', 'crown_shard': 'crown_shard',
       'curled_tusk': 'curled_tusk', 'orb1': 'orb', 'dust': 'dust'}
def item_icons(G): return {k: (_m.ICONS[v][1], {}) for k, v in MAP.items() if k in G['ITEMS']}
