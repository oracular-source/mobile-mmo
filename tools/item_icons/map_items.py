"""Which picture each item in js/data/items.js uses (IC1 draft). One picture per item TYPE, picked by slot, weapon kind,
gear group and a few name words; prints the table and writes item_icons.json ({item key: icon key}) for the UI pass build.
python3 tools/item_icons/map_items.py"""
import json, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
src = open(os.path.join(ROOT, 'js/data/items.js')).read().replace('const RAR=', 'global.RAR=').replace('const ITEMS=', 'global.ITEMS=')
ITEMS = json.loads(subprocess.run(['node', '-e', src + ';console.log(JSON.stringify(ITEMS))'], capture_output=True, text=True).stdout)
JUNK = {'whisker': 'whisker', 'shell': 'beetle_shell', 'bone': 'bone', 'rag': 'grave_rag', 'pelt': 'wolf_pelt', 'tusk': 'boar_tusk',
        'cultrag': 'cowl', 'ember': 'cold_ember', 'dcultjunk': 'psalter', 'severed_paw': 'severed_paw', 'crown_shard': 'crown_shard',
        'orb1': 'orb', 'dust': 'dust'}
def pick(k, v):
    if k in JUNK: return JUNK[k]
    s, c, n = v.get('slot'), v.get('cls', 'any'), v['name'].lower()
    if s == 'weapon': return {'wraps': 'wraps'}.get(v.get('wt'), v.get('wt'))
    if s == 'head':
        if 'veil' in n: return 'hood'
        return {'warrior': 'helm', 'knight': 'helm', 'bard': 'feathered_hat', 'ranger': 'feathered_hat', 'cleric': 'mitre', 'shaman': 'antlers'}.get(c, 'hood')
    if s == 'chest': return {'warrior': 'mail', 'knight': 'mail', 'cleric': 'mail' if 'chain' in n else 'robe', 'rogue': 'jerkin', 'ranger': 'jerkin',
                            'bard': 'jerkin', 'shaman': 'hide_mantle', 'monk': 'gi'}.get(c, 'robe')
    if s == 'legs': return 'greaves' if c in ('warrior', 'knight') else 'trousers'
    if s == 'feet': return 'boots'
    if s == 'hands': return 'bracers' if ('bracer' in n or 'binding' in n) else 'gloves'
    if s == 'ring': return 'ring'
    if s == 'neck': return 'amulet'
    if s == 'offhand':
        if 'lantern' in n: return 'lantern'
        return {'caster': 'charm', 'warrior': 'shield', 'knight': 'tower_shield', 'cleric': 'ward', 'ranger': 'quiver', 'shaman': 'idol',
                'bard': 'lute', 'rogue': 'parry_dagger', 'enchanter': 'pendulum', 'monk': 'scroll'}.get(c, 'charm')
    return '?'
M = {k: pick(k, v) for k, v in ITEMS.items() if not v.get('retired')}
json.dump(M, open(os.path.join(HERE, 'item_icons.json'), 'w'), indent=0, sort_keys=True)
by = {}
for k, ic in M.items(): by.setdefault(ic, []).append(ITEMS[k]['name'])
for ic in sorted(by): print(f'{ic:14s} {len(by[ic]):2d}  ' + ', '.join(by[ic])[:150])
print(len(M), 'items ->', len(by), 'pictures;', 'unmapped:', by.get('?'))
