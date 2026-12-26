#!/usr/bin/env python3
"""Game data converter for the Godot port (GODOT2 layer 1): js/data -> Godot Resources (.tres).

Runs the web game's real data files in node (tools/godot_data_dump.js), then writes typed Resources into
godot/game/data/generated/. The JS stays the source of truth until the switch, so this is meant to be re-run whenever
Code changes a number: output is deterministic (sorted, stable ids, fixed float format) so a re-run only changes the
lines whose numbers changed.

Scope: all 14 classes with every ability and fork, the monsters of the crossroads and the rat tunnel, and the items and
loot tables they can drop for any class. Widen PILOT_AREAS to grow it.

Usage: python3 tools/godot_convert_data.py            (writes the files, prints a summary)
       python3 tools/godot_convert_data.py --check    (exit 1 if a re-run would change anything)
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'game', 'data', 'generated')
RES_OUT = 'res://game/data/generated'
DEFS = 'res://game/data/defs'

PILOT_CLASSES = ['warrior', 'paladin', 'shadowknight', 'cleric', 'druid', 'shaman', 'rogue', 'monk', 'ranger', 'bard',
                 'wizard', 'necro', 'magician', 'enchanter']
PILOT_AREAS = ['crossroads', 'rat_tunnel', 'graveyard', 'crypt', 'wolfwood', 'boar_cave', 'chapel', 'town1', 'dungeon1', 'dungeon1_f2']
# Made in a fight, so they're on no map line: Brother Iris's candle wisps, the Skeleton King's bats.
MADE_MONSTERS = ['cwisp', 'kbat']

# Glossary names in new code (GODOT2 Q9, docs/glossary.md). Old ids stay in js_id so saves/sims/docs can be matched.
ID_RENAME = {'malrec': 'iris'}

# ---------------------------------------------------------------------------------------------------------------------
# Tables the JS doesn't have as data yet. Each one replaces branches spread across rules files; the source is named so
# the port can check it. Keep them small and tell Code when a number here changes in the JS.

# PURP1 (owner, Dec 20): purples are the tier above pink and the only gear with a trick; dungeon bosses drop them. In the frozen web
# game these are still pinks, and its other pinks still have tricks, so the change is made here, for Godot only.
PURPLES = {'prior': ['priorcowl'], 'bellringer': ['bellband']}      # Brother Iris's are his weapons, one a class
PINKS = {'prior': ['priorhood'], 'bellringer': ['bellring']}        # their pinks, Godot only too (Iris's is his chest piece)
def purple(iid, it):
    return any(iid in v for v in PURPLES.values()) or iid.startswith('mal') and it.get('slot') == 'weapon'


# One record per ability kind (candidate 1 of the architecture review). crit: spellinfo.js:292 canCrit + combat.js:851.
# net: net.js netCast ('c') for every cast; 'h' hit reports on shared monsters; 'sh'/'hl' heals shown; 'bf' buffs on an
# ally; 'tn' taunt on a host monster. look ids are the screen layer's effect names (to be registered in layer 4).
KINDS = {
    'nuke':   dict(what='Hits your target.', rows=['damage', 'cooldown', 'cast_time', 'cast_range'], crit='ALWAYS',
                   target=True, look='hit', net=['c', 'h'], src='combat.js applyAbilityCore (nuke)'),
    'heal':   dict(what='Heals you.', rows=['heal', 'cooldown', 'cast_time'], crit='HEAL', target=False,
                   look='heal_burst', net=['c', 'sh', 'hl'], src='combat.js:851'),
    'stun':   dict(what="Hits your target and stuns it: it can't move, attack or cast.",
                   rows=['damage', 'duration', 'cooldown', 'cast_range'], crit='ALWAYS', target=True, look='stun_stars',
                   net=['c', 'h'], src='combat.js (stun), spellinfo.js:41-46'),
    'snare':  dict(what="Slows your target's walking.", rows=['duration', 'damage', 'cooldown', 'cast_range'],
                   crit='IF_DAMAGE', target=True, look='snare', net=['c', 'h'], src='combat.js (snare), spellinfo.js:111'),
    'buff':   dict(what='A lasting effect on you.', rows=['duration', 'cooldown'], crit='NEVER', target=False,
                   look='buff_glow', net=['c', 'bf'], src='combat.js (buff)'),
    'cleave': dict(what='Hits every mob around you.', rows=['damage', 'radius', 'cooldown'], crit='IF_DAMAGE',
                   target=False, look='swing_arc', net=['c', 'h'], src='combat.js (cleave)'),
    'taunt':  dict(what='Your target turns to you: your threat goes above everyone else\'s.', rows=['cooldown', 'cast_range'],
                   crit='NEVER', target=True, look='shout', net=['c', 'tn'], src='combat.js (taunt), net.js netTaunt'),
    # Healers and holds
    'hot':    dict(what='Heals you a little every 2 seconds.', rows=['heal', 'duration', 'cooldown'], crit='NEVER',
                   target=False, look='heal_motes', net=['c', 'sh', 'hl'], src='combat.js (hot), update.js:71'),
    'root':   dict(what="Holds your target in place: it can't walk, but it can still swing and cast.",
                   rows=['duration', 'cooldown', 'cast_time', 'cast_range'], crit='NEVER', target=True, look='roots',
                   net=['c', 'h'], src='combat.js (root), combat.js:20 ROOT_BREAK'),
    'slow':   dict(what='Your target swings slower (it still runs at full speed).', rows=['duration', 'cooldown', 'cast_range'],
                   crit='NEVER', target=True, look='slow_aura', net=['c', 'h'], src='combat.js (slow)'),
    # Damage
    'dot':    dict(what='Your target takes damage every 3 seconds.', rows=['damage', 'duration', 'cooldown', 'cast_range'],
                   crit='ALWAYS', target=True, look='dot_drip', net=['c', 'h'], src='combat.js (dot), update.js:223 tickDots'),
    'mark':   dict(what='Your hits on your target do more until it dies.', rows=['cooldown', 'cast_range'], crit='NEVER',
                   target=True, look='mark', net=['c', 'h'], src='combat.js (mark), hitMob'),
    'backstab': dict(what="A big hit from behind, from Hide, or on a target that isn't watching you.",
                   rows=['damage', 'cooldown', 'cast_range'], crit='ALWAYS', target=True, look='backstab', net=['c', 'h'],
                   src='combat.js (backstab), backstabOpen'),
    'ground': dict(what='A circle on the ground that works on whoever stands in it.',
                   rows=['damage', 'heal', 'radius', 'duration', 'cooldown'], crit='IF_DAMAGE', target=False,
                   look='ground_circle', net=['c', 'h', 'gr'], src='combat.js (ground), update.js:98'),
    'trap':   dict(what='A trap at your feet: the first mob to step in is hit and bleeds.', rows=['damage', 'cooldown'],
                   crit='ALWAYS', target=False, look='trap', net=['c', 'h'], src='combat.js (trap), update.js:113'),
    # Getting about, hiding, health for mana
    'blink':  dict(what='Moves you a short way at once.', rows=['cooldown'], crit='NEVER', target=False, look='blink',
                   net=['c'], src='combat.js (blink) and blink()'),
    'stealth': dict(what="You hide: monsters don't notice you until you attack or get hit.", rows=['cooldown'],
                   crit='NEVER', target=False, look='smoke', net=['c'], src='combat.js (stealth), hidden()'),
    'evade':  dict(what='Everything fighting you loses track of you for a moment.', rows=['duration', 'cooldown'],
                   crit='NEVER', target=False, look='smoke', net=['c', 'h'], src='combat.js (evade), update.js:171'),
    'canni':  dict(what='Trades health for mana.', rows=['cooldown'], crit='NEVER', target=False, look='mana_burst',
                   net=['c'], src='combat.js (canni)'),
    # Pets, sleep, fear and songs
    'lifetap': dict(what='Hits your target and heals you for a share of it.', rows=['damage', 'cooldown', 'cast_range'],
                   crit='ALWAYS', target=True, look='lifetap', net=['c', 'h'], src='combat.js (lifetap)'),
    'pet':    dict(what='Calls a pet that fights for you.', rows=['cast_time', 'cooldown'], crit='NEVER', target=False,
                   look='summon', net=['c'], src='combat.js raisePet, updatePet'),
    'petheal': dict(what='Heals your pet.', rows=['heal', 'cooldown', 'cast_time'], crit='NEVER', target=False,
                   look='pet_heal', net=['c'], src='combat.js (petheal)'),
    'petbuff': dict(what='Your pet attacks faster for a while.', rows=['duration', 'cooldown'], crit='NEVER', target=False,
                   look='pet_glow', net=['c'], src='combat.js (petbuff)'),
    'detonate': dict(what='Your pet blows up and hits everything around it.', rows=['damage', 'radius', 'cooldown'],
                   crit='ALWAYS', target=False, look='explosion', net=['c', 'h'], src='combat.js (detonate)'),
    'mez':    dict(what='Puts your target to sleep. Anything that hits it wakes it.', rows=['duration', 'cooldown', 'cast_range'],
                   crit='NEVER', target=True, look='sleep_stars', net=['c', 'h'], src='combat.js (mez)'),
    'charm':  dict(what='Your target fights for you until the charm breaks; then it comes for you.',
                   rows=['duration', 'cooldown', 'cast_time', 'cast_range'], crit='NEVER', target=True, look='charm',
                   net=['c', 'h'], src='combat.js charmMob, releaseCharm'),
    'decoy':  dict(what='A see-through copy of you that nearby monsters attack instead.', rows=['duration', 'cooldown'],
                   crit='NEVER', target=False, look='phantasm', net=['c'], src='combat.js (decoy), victimSolo'),
    'fear':   dict(what='Your target runs from you.', rows=['duration', 'cooldown', 'cast_range'], crit='NEVER', target=True,
                   look='fear', net=['c', 'h'], src='combat.js (fear), path.js fearThink'),
    'feign':  dict(what='You drop to the ground and your foes lose interest.', rows=['cooldown'], crit='NEVER', target=False,
                   look='feign', net=['c'], src='combat.js (feign), shroudStart, update.js:29'),
    'song':   dict(what='A song that pulses every 3 seconds until you stop it (two at once).', rows=['heal', 'damage', 'radius'],
                   crit='NEVER', target=False, look='song_notes', net=['c', 'sg'], src='combat.js (song), songPulse'),
    'crescendo': dict(what='Your songs end in one big pulse.', rows=['cooldown'], crit='NEVER', target=False, look='crescendo',
                   net=['c', 'h'], src='combat.js (crescendo), songPulse'),
}

# Monster think ladder, in the exact order of update.js:183-197. (flag, behaviour kind, can it take the whole tick).
BEHAVIOUR_CHAIN = [
    ('adds', 'summon_adds', False), ('callAt', 'call_for_help', True), ('boss', 'boss_think', True),
    ('wake', 'candle_wake', False), ('end', 'iris_think', True), ('heal', 'heal_cast', True), ('grasp', 'grasp', True),
    ('toll', 'toll', True), ('birth', 'birth', True), ('cast', 'cast', True), ('chant', 'chant', False),
    ('brand', 'brand', False), ('burn', 'burn', False), ('blink', 'blink', False), ('flee', 'flee', True),
    ('charge', 'charge', True), ('flit', 'flit', True), ('swoop', 'swoop', True),
]
# Corpses' Grave Rag is a literal in combat.js:547 (lootIds), not in items.js.
EXTRA_JUNK = {'dead': {'rag': 0.3}}
# Rat tunnel, crypt and boar cave pay better: combat.js:549 checks these zone ids.
CAVE_ZONES = ['crypt', 'tunnel', 'boarcave']

# JS ability field -> AbilityDef field. Anything not listed goes into params under its JS name.
AB_FIELDS = {'lvl': 'level', 'mana': 'mana', 'cast': 'cast_time', 'cd': 'cooldown', 'range': 'cast_range',
             'tgt': 'targeted', 'melee': 'melee', 'offGcd': 'off_gcd', 'toggle': 'toggle', 'dmg': 'damage',
             'heal': 'heal', 'dur': 'duration', 'radius': 'radius', 'buff': 'buff', 'name': 'display_name',
             'short': 'short_name', 'tag': 'tag', 'icon': 'icon', 'col': 'color', 'beam': 'beam_color'}
AB_PACKED = {'cooldown', 'damage', 'heal', 'duration'}
AB_BOOL = {'targeted', 'melee', 'off_gcd', 'toggle'}
AB_FLOAT = {'mana', 'cast_time', 'cast_range', 'radius'}
AB_NAME = {'buff', 'icon'}
AB_COLOR = {'color', 'beam_color'}

MOB_FIELDS = {'name', 'img', 'lv', 'hp', 'hpl', 'dmg', 'dmgl', 'spd', 'aggro', 'armor', 'reach', 'lunge', 'undead',
              'named', 'rare', 'boss', 'noxp', 'death', 'zone'}
ITEM_FIELDS = {'name', 'rar', 'slot', 'value', 'stack', 'ac', 'sta', 'str', 'dex', 'wis', 'int', 'cls', 'wt', 'lean',
               'look', 'pic', 'src', 'starter', 'retired', 'desc'}


# ---------------------------------------------------------------------------------------------------------------------
# .tres writing. Godot's text resource format, written by hand so the converter needs no Godot install.

class Ref:
    """A reference to another resource in the file being written."""
    def __init__(self, kind, rid):
        self.kind, self.rid = kind, rid

    def text(self):
        return '%s("%s")' % ('ExtResource' if self.kind == 'ext' else 'SubResource', self.rid)


class Name(str):
    """Written as a StringName (&"x")."""


class Packed:
    def __init__(self, kind, values):
        self.kind, self.values = kind, list(values)


class Typed:
    """A typed array of a script class: Array[ExtResource(script)]([...])."""
    def __init__(self, script_ref, items):
        self.script_ref, self.items = script_ref, items


class Raw:
    def __init__(self, s):
        self.s = s


def num(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, int):
        return str(v)
    s = repr(float(v))
    if s in ('inf', '-inf', 'nan'):
        raise ValueError('number Godot cannot store: %r' % v)
    return s if ('.' in s or 'e' in s) else s + '.0'


def flt(v):
    return num(float(v))


def gstr(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def color(hexstr):
    h = hexstr.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return Raw('Color(%s, %s, %s, 1)' % tuple(num(round(c, 7)) for c in (r, g, b)))


def val(v):
    if isinstance(v, Raw):
        return v.s
    if isinstance(v, Ref):
        return v.text()
    if isinstance(v, Name):
        return '&' + gstr(v)
    if isinstance(v, Packed):
        if v.kind == 'PackedStringArray':
            return 'PackedStringArray(%s)' % ', '.join(gstr(x) for x in v.values)
        return '%s(%s)' % (v.kind, ', '.join(flt(x) for x in v.values))
    if isinstance(v, Typed):
        return 'Array[%s]([%s])' % (v.script_ref.text(), ', '.join(val(x) for x in v.items))
    if isinstance(v, str):
        return gstr(v)
    if isinstance(v, (bool, int, float)):
        return num(v)
    if v is None:
        return 'null'
    if isinstance(v, list):
        return '[' + ', '.join(val(x) for x in v) + ']'
    if isinstance(v, dict):
        if not v:
            return '{}'
        return '{\n' + ',\n'.join('%s: %s' % (gstr(k), val(v[k])) for k in sorted(v)) + '\n}'
    raise TypeError('cannot write %r' % (v,))


class TresFile:
    """One .tres: ext_resources numbered in order of first use, sub_resources by the ids the caller gives."""
    def __init__(self, script_class):
        self.script_class = script_class
        self.ext = []          # (type, path)
        self.subs = []         # (id, props)

    def ext_ref(self, typ, path):
        key = (typ, path)
        if key not in self.ext:
            self.ext.append(key)
        return Ref('ext', str(self.ext.index(key) + 1))

    def script(self, name):
        return self.ext_ref('Script', '%s/%s.gd' % (DEFS, name))

    def sub(self, sid, props):
        self.subs.append((sid, props))
        return Ref('sub', sid)

    def text(self, props):
        lines = ['[gd_resource type="Resource" script_class="%s" format=3]' % self.script_class, '']
        for i, (typ, path) in enumerate(self.ext):
            lines.append('[ext_resource type="%s" path="%s" id="%d"]' % (typ, path, i + 1))
        if self.ext:
            lines.append('')
        for sid, sp in self.subs:
            lines.append('[sub_resource type="Resource" id="%s"]' % sid)
            lines += ['%s = %s' % (k, val(v)) for k, v in sp]
            lines.append('')
        lines.append('[resource]')
        lines += ['%s = %s' % (k, val(v)) for k, v in props]
        return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------------------------------------------------

def load_js():
    out = subprocess.run(['node', os.path.join(ROOT, 'tools', 'godot_data_dump.js'), ROOT],
                         check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    for w in data.pop('_warnings'):
        print('  warning (JS load):', w)
    for d in data.pop('_dropped'):
        print('  warning (not plain data, skipped):', d)
    return data


def new_id(js_id):
    return ID_RENAME.get(js_id, js_id)


def res_path(folder, rid):
    return '%s/%s/%s.tres' % (RES_OUT, folder, rid)


def ability_props(ab, tres):
    """AbilityDef properties from one JS ability (or a fork's overrides when partial)."""
    props, params = [], {}
    for k in sorted(ab):
        v = ab[k]
        if k in ('id', 'kind'):
            continue
        f = AB_FIELDS.get(k)
        if f is None:
            params[k] = v
        elif f == 'cooldown':
            if v is not None:
                props += [('has_cooldown', True), ('cooldown', Packed('PackedFloat64Array', v))]
        elif f in AB_PACKED:
            props.append((f, Packed('PackedFloat64Array', v)))
        elif f in AB_BOOL:
            props.append((f, bool(v)))
        elif f in AB_FLOAT:
            props.append((f, float(v)))
        elif f in AB_NAME:
            props.append((f, Name(v)))
        elif f in AB_COLOR:
            props.append((f, color(v)))
        elif f == 'level':
            props.append((f, int(v)))
        else:
            props.append((f, v))
    return props, params


def fork_overrides(sets, tres):
    """A fork's `set` in AbilityDef field names, so with_overrides() can apply it with set()."""
    out = {}
    for k, v in sets.items():
        f = AB_FIELDS.get(k)
        if k == 'kind':                                  # a side that turns the ability into another kind (Wild Regrowth)
            out['kind'] = tres.ext_ref('Resource', res_path('ability_kinds', v))
        elif f is None:
            out[k] = v
        elif f in AB_PACKED:
            out[f] = Packed('PackedFloat64Array', v)
        elif f in AB_COLOR:
            out[f] = color(v)
        elif f in AB_NAME:
            out[f] = Name(v)
        elif f in AB_BOOL:
            out[f] = bool(v)
        elif f in AB_FLOAT:
            out[f] = float(v)
        else:
            out[f] = v
    return out


def for_me(it, cls, C, wpn_of):
    """state.js forMe (lines 17-19): personal loot. Kept in step by hand; the headless test compares a few."""
    if it.get('slot') == 'weapon':
        return it.get('wt') == wpn_of.get(cls)
    if it.get('lean'):
        return bool(C.get('caster')) if it['lean'] == 'caster' else not C.get('caster')
    c = it.get('cls')
    return (not c) or c == cls or (c == 'caster' and bool(C.get('caster'))) or c in (C.get('gear') or [])


def in_pool(iid, it):
    """state.js pool: random pools leave out a mob's own items, starters and retired ones."""
    return bool(it.get('slot')) and iid != 'gnawring' and not it.get('src') and not it.get('retired') and not it.get('starter')


def area_monsters(d, area):
    """Monster types on a map, from its `things` lines (the map text format, docs/map-format.md; not JS)."""
    names = []
    for line in d['MAPS'][area]['things'].split('\n'):
        p = line.split('#')[0].split()
        if p and p[0] in ('spawn', 'named', 'rare'):
            t = d['AREA_MOBS'].get(p[1], 'dead')   # area.js: unknown names become corpses
            if t not in names:
                names.append(t)
            if p[0] == 'named' and any(w.startswith('pack=') for w in p) and 'wolf' not in names:
                names.append('wolf')                # area.js: a named's pack is wolves
    return sorted(names)


def write(files, rel, text):
    files[rel] = text


def build(d):
    files = {}
    report = {'ability_params': {}, 'monster_params': {}, 'oddities': []}
    L = d['LOOT']

    # Ability kinds
    used_kinds = sorted({a['kind'] for c in PILOT_CLASSES for a in d['CLASSES'][c]['abilities']} |
                        {o['set']['kind'] for c in PILOT_CLASSES for f in d['FORKS'].get(c, []) for o in f['opts']
                         if 'kind' in o['set']})
    for k in used_kinds:
        if k not in KINDS:
            sys.exit('STOP: ability kind %r has no record in KINDS (tools/godot_convert_data.py)' % k)
        K = KINDS[k]
        t = TresFile('AbilityKindDef')
        t.script('ability_kind_def')
        write(files, 'ability_kinds/%s.tres' % k, t.text([
            ('script', t.script('ability_kind_def')), ('id', Name(k)), ('card_what', K['what']),
            ('card_rows', Packed('PackedStringArray', K['rows'])), ('crit', Raw(str(['NEVER', 'ALWAYS', 'IF_DAMAGE', 'HEAL'].index(K['crit'])))),
            ('needs_target', K['target']), ('look_id', Name(K['look'])),
            ('net_messages', Packed('PackedStringArray', K['net'])), ('js_source', K['src'])]))

    # Classes, abilities, forks
    for cid in PILOT_CLASSES:
        C = d['CLASSES'][cid]
        ab_refs = []
        for ab in C['abilities']:
            t = TresFile('AbilityDef')
            sc = t.script('ability_def')
            props, params = ability_props(ab, t)
            if params:
                report['ability_params']['%s.%s' % (cid, ab['id'])] = sorted(params)
            look = 'swing' if ab.get('melee') and ab.get('tgt') and not ab.get('beam') else ('bolt' if ab.get('beam') else '')
            head = [('script', sc), ('id', Name(new_id(ab['id'])))]
            if new_id(ab['id']) != ab['id']:
                head.append(('js_id', Name(ab['id'])))
            head.append(('kind', t.ext_ref('Resource', res_path('ability_kinds', ab['kind']))))
            tail = [('params', params)] if params else []
            if look:
                tail.append(('look_id', Name(look)))
            rel = 'abilities/%s_%s.tres' % (cid, new_id(ab['id']))
            write(files, rel, t.text(head + props + tail))
            ab_refs.append('%s/%s' % (RES_OUT, rel))

        t = TresFile('ClassDef')
        sc = t.script('class_def')
        abs_typed = Typed(t.script('ability_def'), [t.ext_ref('Resource', p) for p in ab_refs])
        fork_subs = []
        for f in d['FORKS'].get(cid, []):
            opts = []
            for o in f['opts']:
                sid = 'fork_%d_%s' % (f['lvl'], o['id'])
                opts.append(t.sub(sid, [('script', t.script('fork_option_def')), ('id', Name(o['id'])),
                                        ('display_name', o['name']), ('description', o['desc']),
                                        ('overrides', fork_overrides(o['set'], t))]))
                if f['ab'] not in [a['id'] for a in C['abilities']]:
                    report['oddities'].append('fork %s L%d names unknown ability %s' % (cid, f['lvl'], f['ab']))
            fork_subs.append(t.sub('fork_%d' % f['lvl'], [('script', t.script('fork_def')), ('level', f['lvl']),
                                                          ('ability_id', Name(new_id(f['ab']))),
                                                          ('options', Typed(t.script('fork_option_def'), opts))]))
        known = {'name', 'role', 'solo', 'blurb', 'desc', 'sprite', 'hp', 'mana', 'ac', 'regen', 'caster', 'gear',
                 'loadout', 'abilities', 'pass'}
        cparams = {k: v for k, v in C.items() if k not in known}
        crit = d['CRIT']['cls'].get(cid, d['CRIT']['base'])
        props = [('script', sc), ('id', Name(cid)), ('display_name', C['name']), ('role', C['role']),
                 ('solo', C['solo']), ('blurb', C['blurb']), ('description', C['desc']),
                 ('sprite', Name(C.get('sprite', cid))), ('hp', Packed('PackedFloat64Array', C['hp'])),
                 ('has_mana', C.get('mana') is not None)]
        if C.get('mana') is not None:
            props.append(('mana', Packed('PackedFloat64Array', C['mana'])))
        props += [('armor_class', float(C['ac'])), ('regen', float(C['regen'])), ('caster', bool(C.get('caster'))),
                  ('gear_groups', Packed('PackedStringArray', C.get('gear') or [])),
                  ('weapon_type', Name(d['WPN_OF'][cid])), ('crit_chance', float(crit)),
                  ('passive', C.get('pass') or {}), ('params', cparams),
                  ('loadout', Packed('PackedStringArray', [new_id(x) for x in C['loadout']])),
                  ('abilities', abs_typed), ('forks', Typed(t.script('fork_def'), fork_subs))]
        write(files, 'classes/%s.tres' % cid, t.text(props))

    # Monsters and their loot tables
    own_item = {it['src']: iid for iid, it in d['ITEMS'].items() if it.get('src')}
    mob_ids = sorted({m for a in PILOT_AREAS for m in area_monsters(d, a)} | set(MADE_MONSTERS))
    item_ids = set()
    for mid in mob_ids:
        M = d['TYPES'][mid]
        nid = new_id(mid)
        # Loot (combat.js lootIds, in its order)
        lt = TresFile('LootTable')
        boss = bool(M.get('named')) or mid == 'boss1' or mid in d['NAMED_PINKS'] or mid == 'malrec'
        junk = d['JUNK'].get(mid)
        lp = [('script', lt.script('loot_table')), ('monster_id', Name(nid)), ('coin_per_level', float(L['coin']))]
        if junk:
            lp += [('junk_item', Name(junk)), ('junk_chance', float(L['junk'])), ('junk_always', junk == 'shell')]
            item_ids.add(junk)
        if mid in EXTRA_JUNK:
            lp.append(('extra_junk', EXTRA_JUNK[mid]))
            item_ids.update(EXTRA_JUNK[mid])
        if not boss and not M.get('rare'):
            lp += [('gear_roll', True), ('common_chance', float(L['mobCommon'])),
                   ('common_per_level', float(L['mobCommonLv'])), ('uncommon_chance', float(L['mobUnc'])),
                   ('rare_chance', float(L['mobRare'])), ('rare_min_level', int(L['mobRareLv']))]
        lp += [('cave_areas', Packed('PackedStringArray', CAVE_ZONES)), ('cave_multiplier', float(L['caveX']))]
        keys = {z: [k[mid], d['KEY_CHANCE'][k[mid]]] for z, k in sorted(d['KEY_DROPS'].items()) if mid in k}
        if keys:
            lp.append(('key_drops', keys))
            item_ids.update(v[0] for v in keys.values())
        if M.get('rare'):
            lp += [('rare_mob', True), ('rare_blue_chance', float(L['rareMobBlue']))]
        if own_item.get(mid):
            lp.append(('own_item', Name(own_item[mid])))
            item_ids.add(own_item[mid])
        if mid in d['NAMED_PINKS']:
            pinks = [i for i in d['NAMED_PINKS'][mid] if not purple(i, d['ITEMS'][i])] + PINKS.get(mid, [])
            lp += [('named_pinks', Packed('PackedStringArray', pinks)), ('pink_chance', float(L['namedPink'])),
                   ('pink_step', float(L['pinkStep'])), ('named_blue_chance', float(L['namedBlue']))]
            item_ids.update(pinks)
            if mid in PURPLES:
                lp.append(('purples', Packed('PackedStringArray', PURPLES[mid])))
                item_ids.update(PURPLES[mid])
            for p in pinks:
                if d['ITEMS'][p]['rar'] != 'named':
                    report['oddities'].append('%s\'s "pink" %s is %s, not a pink (combat.js:527 NAMED_PINKS)' %
                                              (mid, p, d['ITEMS'][p]['rar']))
        if boss or M.get('rare'):
            lp.append(('blue_cooldown_min', float(L['blueCD'])))
        if mid == 'malrec':
            orb, orb_lv = 1.0, 0
        elif boss:
            orb, orb_lv = L['orbNamed'], 0
        elif M.get('rare'):
            orb, orb_lv = L['orbRare'], 0
        else:
            orb, orb_lv = L['orbMob'], L['orbMobLv']
        lp += [('orb_chance', float(orb)), ('orb_min_level', int(orb_lv))]
        item_ids.add('orb1')
        if mid in ('boss1', 'malrec'):
            lp += [('pink_chance', float(L['namedPink'])), ('pink_step', float(L['pinkStep'])), ('named_blue_chance', float(L['namedBlue']))]   # their pinks differ per class: tuning.json pools
        write(files, 'loot/%s.tres' % nid, lt.text(lp))

        # Monster
        t = TresFile('MonsterDef')
        sc = t.script('monster_def')
        behs, chain_keys = [], set()
        for flag, kind, ends in BEHAVIOUR_CHAIN:
            if M.get(flag):
                v = M[flag]
                params = v if isinstance(v, dict) else {'waves': v} if isinstance(v, list) else \
                    {} if v == 1 else {'at': v}
                behs.append(t.sub('beh_%s' % kind, [('script', t.script('behaviour_def')), ('kind', Name(kind)),
                                                    ('can_end_tick', ends), ('params', params)]))
                chain_keys.add(flag)
        behs.append(t.sub('beh_chase_and_swing', [('script', t.script('behaviour_def')),
                                                  ('kind', Name('chase_and_swing')), ('can_end_tick', True)]))
        rank = 3 if (M.get('boss') or M.get('end')) else 2 if M.get('rare') else 1 if M.get('named') else 0
        mparams = {k: v for k, v in M.items() if k not in MOB_FIELDS and k not in chain_keys}
        if mparams:
            report['monster_params'][mid] = sorted(mparams)
        props = [('script', sc), ('id', Name(nid))]
        if nid != mid:
            props.append(('js_id', Name(mid)))
        props += [('display_name', M['name']), ('look_id', Name(new_id(M['img']))),
                  ('levels', Raw('Vector2i(%d, %d)' % tuple(M['lv']))), ('hp', float(M['hp'])),
                  ('hp_per_level', float(M['hpl'])), ('damage', float(M['dmg'])), ('damage_per_level', float(M['dmgl'])),
                  ('speed', float(M['spd'])), ('aggro', float(M['aggro'])), ('armor', float(M.get('armor', 0))),
                  ('reach', float(M['reach'])), ('lunge', float(M.get('lunge', 0))),
                  ('attack_time', float(d['MOBX']['atk'])), ('rank', Raw(str(rank))), ('undead', bool(M.get('undead'))),
                  ('gives_xp', not M.get('noxp')), ('death', Name(M.get('death', 'flip'))), ('zone_name', M.get('zone', '')),
                  ('params', mparams), ('behaviours', Typed(t.script('behaviour_def'), behs)),
                  ('loot', t.ext_ref('Resource', res_path('loot', nid)))]
        write(files, 'monsters/%s.tres' % nid, t.text(props))

    # Items: everything the pilot monsters can drop for a pilot class (junk, own items, pinks, orbs, the class's pools)
    for cid in PILOT_CLASSES:
        C = d['CLASSES'][cid]
        for iid, it in d['ITEMS'].items():
            if it['rar'] in ('common', 'uncommon', 'rare') and in_pool(iid, it) and for_me(it, cid, C, d['WPN_OF']):
                item_ids.add(iid)
            # The Skeleton King's and Brother Iris's pinks: only named in tuning.json's pools (below), so they need adding here
            if it['rar'] == 'named' and iid.startswith(('b1', 'mal')) and in_pool(iid, it) and for_me(it, cid, C, d['WPN_OF']):
                item_ids.add(iid)
    item_ids.update(i for i in d['ITEMS'] if i.startswith('tring_'))   # the wizard's ring (his tour)
    for iid in sorted(item_ids):
        it = d['ITEMS'][iid]
        t = TresFile('ItemDef')
        props = [('script', t.script('item_def')), ('id', Name(new_id(iid)))]
        if new_id(iid) != iid:
            props.append(('js_id', Name(iid)))
        props += [('display_name', it['name']), ('rarity', Name('purple' if purple(iid, it) else it['rar']))]
        if it.get('slot'):
            props.append(('slot', Name(it['slot'])))
        props += [('value', int(it.get('value', 0))), ('stackable', bool(it.get('stack')))]
        for js, g in (('ac', 'armor_class'), ('sta', 'stamina'), ('str', 'strength'), ('dex', 'dexterity'),
                      ('wis', 'wisdom'), ('int', 'intelligence')):
            if it.get(js):
                props.append((g, int(it[js])))
        for js, g in (('cls', 'gear_group'), ('wt', 'weapon_type'), ('lean', 'lean'), ('pic', 'picture'),
                      ('src', 'from_monster')):
            if it.get(js):
                props.append((g, Name(new_id(it[js]) if js == 'src' else it[js])))
        if it.get('look'):
            props.append(('look_tier', int(it['look'])))
        if it.get('starter'):
            props.append(('starter', True))
        if it.get('retired'):
            props.append(('retired', True))
        if it.get('desc'):
            props.append(('description', it['desc']))
        if it.get('slot'):
            props.append(('usable_by', Packed('PackedStringArray',
                                              sorted(c for c in d['CLASSES'] if for_me(it, c, d['CLASSES'][c], d['WPN_OF'])))))
        if iid in d['TRICKS'] and purple(iid, it):
            props.append(('tricks', d['TRICKS'][iid]))
        extra = sorted(set(it) - ITEM_FIELDS)
        if extra:
            report['oddities'].append('item %s has unconverted fields %s' % (iid, extra))
        write(files, 'items/%s.tres' % new_id(iid), t.text(props))

    # Rules-wide numbers (GODOT2 layer 2 reads them through game/rules/tuning.gd). Plain JSON, not a .tres: one flat table
    # of knobs the sim may override, written straight from the JS values. pools: each pilot class's random gear pools in
    # the JS order of ITEMS (state.js pool), so a seeded pick() picks the same item.
    pools = {}
    for cid in PILOT_CLASSES:
        C = d['CLASSES'][cid]
        pools[cid] = {r: [new_id(i) for i in d['ITEM_ORDER'] if d['ITEMS'][i]['rar'] == r and in_pool(i, d['ITEMS'][i])
                          and for_me(d['ITEMS'][i], cid, C, d['WPN_OF'])] for r in ('common', 'uncommon', 'rare')}
        # The big two's pinks for this class (state.js BOSS1, MALREC: your weapon type's, and one chest piece, your own group's first)
        mine = [i for i in d['ITEM_ORDER'] if d['ITEMS'][i]['rar'] == 'named' and in_pool(i, d['ITEMS'][i]) and for_me(d['ITEMS'][i], cid, C, d['WPN_OF'])]
        mal = [i for i in mine if i.startswith('mal')]
        arm = [i for i in mal if d['ITEMS'][i]['slot'] != 'weapon']
        own = [i for i in arm if d['ITEMS'][i].get('cls') == cid or d['ITEMS'][i].get('cls') in (C.get('gear') or [])]
        pools[cid]['boss1'] = [new_id(i) for i in mine if i.startswith('b1')]
        pools[cid]['iris'] = [new_id(i) for i in (own or arm)[:1]]
        pools[cid]['iris_purple'] = [new_id(i) for i in mal if purple(i, d['ITEMS'][i])]
    tuning = {k: d[k] for k in ('XP_KILL', 'KILLS_PER_LEVEL', 'LEVEL_CAP', 'STD_MOB', 'TOUGH_RANGE', 'AREA_XP', 'AGGRO',
                                'STATS', 'CRIT', 'MOBX', 'ROLL', 'LVGAP', 'CAST_PUSH', 'DOT_TICK', 'HOT_TICK',
                                'ROOT_BREAK', 'HASTE', 'SONG_EVERY', 'PET_BURN', 'CHARM_X', 'FEIGN', 'XR', 'LIFETAP_HEAL',
                                'SKELETON', 'MANA_GROW', 'MANA_REGEN', 'GCD', 'PSPEED', 'BUFFX',
                                'ARRIVE', 'WADE', 'GROUP_XP', 'SOUL_XP', 'SOUL_FREE_LV', 'SOUL_TOUCH', 'ZONE_OF')}
    # Changing areas and the rat tunnel's fight: js/path.js RIM (walking into a hole), js/world.js HOLE_CLIMB (seconds a rat takes
    # out of its wall hole) and SUMMON_TEXT (what a named's spot says), items.js chests per map. Only the pilot maps' own.
    tuning.update({k: d[k] for k in ('RIM', 'HOLE_CLIMB', 'CHEST_REFILL')})
    summons = {w[7:] for a in PILOT_AREAS for line in d['MAPS'][a]['things'].split('\n') for w in line.split('#')[0].split() if w.startswith('summon=')}
    tuning['SUMMON_TEXT'] = {k: v for k, v in d['SUMMON_TEXT'].items() if k in summons}
    tuning['CHEST_ODDS'] = {k: v for k, v in d['CHEST_ODDS'].items() if k in PILOT_AREAS}
    tuning['orbChest'] = L['orbChest']
    tuning['LOOT'] = {k: L[k] for k in ('coin', 'junk', 'mobCommon', 'mobCommonLv', 'mobUnc', 'mobRare', 'mobRareLv', 'caveX',
                                        'namedPink', 'pinkStep', 'namedBlue', 'blueCD', 'orbMob', 'orbMobLv', 'orbNamed', 'orbRare')}
    tuning['pools'] = pools
    tuning['_source'] = 'js/data/*.js, combat.js (ROLL LVGAP CAST_PUSH DOT_TICK MOBX ARRIVE), state.js (GCD PSPEED BUFFX), fx.js (WADE), path.js (RIM), world.js (HOLE_CLIMB SUMMON_TEXT)'
    write(files, 'tuning.json', json.dumps(tuning, indent=1, sort_keys=True) + '\n')

    # What the test compares against: a few numbers straight from the JS.
    W = d['CLASSES']['warrior']
    expect = {
        'warrior': {'hp': W['hp'], 'ac': W['ac'], 'abilities': len(W['abilities']), 'forks': len(d['FORKS']['warrior']),
                    'strike_dmg': next(a['dmg'] for a in W['abilities'] if a['id'] == 'strike'),
                    'bash_cd_at_10': max(next(a for a in W['abilities'] if a['id'] == 'bash')['cd'][1],
                                         next(a for a in W['abilities'] if a['id'] == 'bash')['cd'][0] -
                                         next(a for a in W['abilities'] if a['id'] == 'bash')['cd'][2] * (10 - 1)),
                    'fork10_a_dur': d['FORKS']['warrior'][0]['opts'][0]['set']['dur']},
        'monsters': {m: {'hp': d['TYPES'][m]['hp'], 'hpl': d['TYPES'][m]['hpl'], 'dmg': d['TYPES'][m]['dmg'],
                         'behaviours': [k for f, k, _ in BEHAVIOUR_CHAIN if d['TYPES'][m].get(f)] + ['chase_and_swing']}
                     for m in mob_ids},
        'classes': {c: {'hp': d['CLASSES'][c]['hp'], 'mana': d['CLASSES'][c].get('mana'), 'ac': d['CLASSES'][c]['ac'],
                        'abilities': [[new_id(a['id']), a['kind'], a.get('mana', 0), a.get('dmg'), a.get('cd')]
                                      for a in d['CLASSES'][c]['abilities']],
                        'forks': [f['ab'] for f in d['FORKS'].get(c, [])]} for c in PILOT_CLASSES},
        'items': len(item_ids),
        'loot_junk_chance': L['junk'],
    }
    write(files, 'expected.json', json.dumps(expect, indent=1, sort_keys=True) + '\n')
    return files, report


def main():
    check = '--check' in sys.argv
    d = load_js()
    files, report = build(d)
    if check:
        stale = [rel for rel, txt in files.items()
                 if not os.path.exists(os.path.join(OUT, rel)) or open(os.path.join(OUT, rel)).read() != txt]
        print('up to date' if not stale else 'STALE: %s' % ', '.join(sorted(stale)))
        sys.exit(1 if stale else 0)
    # Rebuild the folder from scratch so a removed record doesn't linger (only generated files live here).
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    for rel in sorted(files):
        p = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', newline='\n') as fh:
            fh.write(files[rel])
    counts = {}
    for rel in files:
        counts[rel.split('/')[0]] = counts.get(rel.split('/')[0], 0) + 1
    print('wrote %d files to godot/game/data/generated: %s' % (len(files), ', '.join('%s %d' % kv for kv in sorted(counts.items()))))
    for k, v in sorted(report['ability_params'].items()):
        print('  ability params (not typed yet) %s: %s' % (k, ', '.join(v)))
    for k, v in sorted(report['monster_params'].items()):
        print('  monster params (not typed yet) %s: %s' % (k, ', '.join(v)))
    for o in report['oddities']:
        print('  note:', o)


if __name__ == '__main__':
    main()
