"""Card P8b (Art 1, Dec 15): every remaining class's skills in one go: the Rogue, Monk, Ranger and Bard in full, and one signature
spell per robe (one helper each: tools/player_dirs_sk_<name>.py). Also when each spell's effect comes out (fx, seconds after the
press: the staff lands, the hand opens, the strum; js/anim.js moveWait).
Run: python3 tools/player_dirs_sk_all.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import importlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import SRC
NAMES = ['rogue', 'monk', 'ranger', 'bard', 'robes1', 'robes2', 'b2_knights', 'b2_robes', 'b2_war', 'b3_a', 'b3_b']
FX = {'wizard': {'nova': .27}, 'enchanter': {'flash': .27}, 'magician': {'detonate': .26}, 'shaman': {'totem': .26}, 'bard': {'crescendo': .22}}

# Drawn but waiting for the owner's OK: left out of the game's own file (a draft run, with a path, has them all). None = the whole class.
HOLD = {'paladin': ['consec'], 'warrior': ['bandage'], 'wizard': ['blink', 'mshield'], 'necro': ['shroud', 'bones'], 'druid': ['bark'], 'cleric': ['aura'], 'shaman': ['canni'], 'magician': ['burnout', 'elink']}


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    for n in [n for n in NAMES if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'player_dirs_sk_%s.py' % n))]:
        r = importlib.import_module('player_dirs_sk_' + n).build(D, None)
        if n in D and r is not None and r is not D: D[n] = r
    # owner, Dec 16: a spell with a cast bar always uses the shared pose (point and shake, up and shake, up and hold, side to side)
    for c, k in (('necro', 'raise'), ('druid', 'root')):
        for g in ('cs', 'cse'): D[c]['arm'].get(g, {}).pop(k, None)
    for c, K in FX.items():
        for k, s in K.items(): D[c]['arm']['sk'][k]['fx'] = s
    D['ranger']['arm']['cs']['salve']['kn'] = 1   # really down on one knee (owner OK'd, Dec 16); without it his kneeling legs are never drawn
    if out == SRC:
        was = json.loads(body.rstrip().rstrip(';'))
        for c, ks in HOLD.items():
            if ks is None: D[c] = was[c]
            else:
                for g in ('sk', 'ske', 'cs', 'cse'):
                    for k in ks: D[c]['arm'].get(g, {}).pop(k, None)
                    if not D[c]['arm'].get(g): D[c]['arm'].pop(g, None)
    if 'player_dirs_sk_all' not in head: head = head.rstrip() + '\n// the other ten classes\' skills: tools/player_dirs_sk_all.py (last).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
