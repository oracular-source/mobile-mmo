"""Card 3 (Art 2): writes js/data/mob_idle.js, the owner-approved idle loops (standing still: breathing, sniffs, blinks,
the Skeleton King popping his head off) from the draft frames in tools/idle/<file>.json, so the game draws exactly what was
reviewed. Only keys in APPROVED go in. Re-run after changing a draft: python3 tools/idle/game_export.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'js', 'data', 'mob_idle.js')
# game image key (def.img) -> draft file. Owner OKs: Dec 11 (rats, Bellringer, Bride, King head pop; Prior after the eye fix;
# Ironshell done to his note: feelers move, pincers still; Old Gnawbone with no bone, Dec 11 23:25; Dec 13: Prior's even lantern swing, boar ears + tail only).
APPROVED = {'gnaw': 'gnaw', 'brat': 'brat', 'palerat': 'palerat', 'bellringer': 'bellringer', 'prior': 'prior', 'boss1': 'boss1_b',
            'bride': 'bride', 'ironshell': 'ironshell', 'boar': 'boar'}
# ID1 (Art 1, Dec 14): the 8-direction animals (W5) stand in their new side picture, so their loops are redrawn on it
# (tools/idle/dir_*_idle.py -> <key>_d8.json). Marked 'd8' so the game checks them against MOB_DIRS[k].v.e.stand; an
# optional 'w' list is a monster's own left-facing frames (Gnawbone). A d8 draft replaces the old one for that key.
D8 = {'beetle': 'beetle_d8', 'boar': 'boar_d8', 'brat': 'brat_d8', 'palerat': 'palerat_d8', 'gnaw': 'gnaw_d8', 'ironshell': 'ironshell_d8'}


def build():
    M = {}
    for k, f in APPROVED.items():
        d = json.load(open(os.path.join(HERE, f + '.json')))
        fr = [[r if isinstance(r, str) else ''.join(r) for r in g] for g in d['frames']]
        for g in fr:
            assert all(len(r) == len(g[0]) for r in g), (k, 'ragged frame')
        assert len(fr) == len(d['ms']), (k, 'frames vs ms')
        M[k] = {'f': fr, 'ms': d['ms'], 'pal': d['pal']}
    for k, f in D8.items():
        p = os.path.join(HERE, f + '.json')
        if not os.path.exists(p):
            print('no d8 draft yet for', k, '(old loop kept, the game skips it)'); continue
        d = json.load(open(p))
        e = {'f': [list(g) for g in d['frames']], 'ms': d['ms'], 'pal': d['pal'], 'd8': 1}
        if d.get('w'):
            e['w'] = [list(g) for g in d['w']]
            assert len(e['w']) == len(e['f']), (k, 'w frames vs e frames')
        for g in e['f'] + e.get('w', []):
            assert all(len(r) == len(g[0]) for r in g), (k, 'ragged frame')
        assert len(e['f']) == len(e['ms']), (k, 'frames vs ms')
        M[k] = e
    js = ('// Idle loops while a monster stands still (Art 2 card 3, owner-approved Dec 11): breathing, sniffs, blinks, the\n'
          '// Skeleton King popping his head off. Numbers only; drawn by js/render.js (mobIdleFrame). Written by tools/idle/game_export.py.\n'
          'const MOB_IDLE=' + json.dumps(M, separators=(',', ':')) + ';\n')
    open(OUT, 'w').write(js)
    print('wrote', OUT, len(js) // 1024, 'KB', list(M))


if __name__ == '__main__':
    build()
