"""Card P8b (Art 1, Dec 15): every remaining class's skills in one go: the Rogue, Monk, Ranger and Bard in full, and one signature
spell per robe (one helper each: tools/player_dirs_sk_<name>.py). Also when each spell's effect comes out (fx, seconds after the
press: the staff lands, the hand opens, the strum; js/anim.js moveWait).
Run: python3 tools/player_dirs_sk_all.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import importlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import SRC
NAMES = ['rogue', 'monk', 'ranger', 'bard', 'robes1', 'robes2']
FX = {'wizard': {'nova': .27}, 'enchanter': {'flash': .27}, 'magician': {'detonate': .26}, 'shaman': {'totem': .26}, 'bard': {'crescendo': .22}}


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    for n in [n for n in NAMES if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'player_dirs_sk_%s.py' % n))]:
        r = importlib.import_module('player_dirs_sk_' + n).build(D, None)
        if n in D and r is not None and r is not D: D[n] = r
    for c, K in FX.items():
        for k, s in K.items(): D[c]['arm']['sk'][k]['fx'] = s
    if 'player_dirs_sk_all' not in head: head = head.rstrip() + '\n// the other ten classes\' skills: tools/player_dirs_sk_all.py (last).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
