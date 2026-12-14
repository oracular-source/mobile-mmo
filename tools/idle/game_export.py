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


def build():
    M = {}
    for k, f in APPROVED.items():
        d = json.load(open(os.path.join(HERE, f + '.json')))
        fr = [[r if isinstance(r, str) else ''.join(r) for r in g] for g in d['frames']]
        for g in fr:
            assert all(len(r) == len(g[0]) for r in g), (k, 'ragged frame')
        assert len(fr) == len(d['ms']), (k, 'frames vs ms')
        M[k] = {'f': fr, 'ms': d['ms'], 'pal': d['pal']}
    js = ('// Idle loops while a monster stands still (Art 2 card 3, owner-approved Dec 11): breathing, sniffs, blinks, the\n'
          '// Skeleton King popping his head off. Numbers only; drawn by js/render.js (mobIdleFrame). Written by tools/idle/game_export.py.\n'
          'const MOB_IDLE=' + json.dumps(M, separators=(',', ':')) + ';\n')
    open(OUT, 'w').write(js)
    print('wrote', OUT, len(js) // 1024, 'KB', list(M))


if __name__ == '__main__':
    build()
