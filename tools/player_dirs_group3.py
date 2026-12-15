"""Card P8, body type 3 (Art 1, Dec 15): the robes in 8 directions, casts included. Each has his own drawing tool
(player_dirs_<class>.py, one helper each, brief in docs/p8-brief.md); this one puts them all in one file.
Run: python3 tools/player_dirs_group3.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import importlib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js'); CLS = ['wizard', 'necro', 'enchanter', 'magician', 'druid', 'shaman']


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);"
                                            "process.stdout.write(JSON.stringify(OFFHAND_LOOKS))", os.path.join(ROOT, 'js/data/offhands.js')]))
    for c in CLS: D[c] = importlib.import_module('player_dirs_' + c).build(D, O)
    if 'group3' not in head: head = head.rstrip() + '\n// the robes: tools/player_dirs_group3.py (one tool per class).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
