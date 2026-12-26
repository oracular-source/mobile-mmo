#!/usr/bin/env python3
"""Films spells in the Godot game for the Godot 1 showcase: one looping GIF per clip, true light, whole-number pixels.
  python3 tools/godot_spell_film.py [--only wizard,necro] [--out DIR]      -> tools/showcase/godot/spell-<name>.gif
casts: [seconds, ability, which monster]. crop, look: the picture in game pixels and how far its middle is from him."""
import argparse, glob, json, os, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'showcase'))
from gif import save_gif

HERE = dict(area='crossroads', at=[484, 540], lvl=16, crop=[104, 84], look=[20, -6])
B = [['beetle', 44, 2], ['beetle', 38, -20], ['beetle', 32, 22]]
CLIPS = {
    'wizard': dict(HERE, cls='wizard', gear={'weapon': 'malstaff'}, mobs=B, secs=9.4,
                   casts=[[0.2, 'frost', 0], [1.5, 'fireball', 1], [4.6, 'fwall', 0], [7.4, 'mshield', 0]]),
    'nova': dict(HERE, cls='wizard', gear={'weapon': 'malstaff'}, mobs=[['beetle', 18, 2], ['beetle', -16, 10], ['beetle', 4, -18]], look=[0, -6], crop=[96, 84], secs=2.4, casts=[[0.2, 'nova', 0]]),
    'blink': dict(HERE, cls='wizard', gear={'weapon': 'malstaff'}, mobs=[], look=[30, -6], crop=[96, 84], secs=2.0, casts=[[0.4, 'blink']]),
    'necro': dict(HERE, cls='necro', gear={}, mobs=B, secs=5.2, casts=[[0.2, 'bones', 0], [1.4, 'tap', 0], [3.0, 'plague', 1]]),
    'cleric': dict(HERE, cls='cleric', gear={}, mobs=B, secs=6.4, casts=[[0.2, 'hlight', 0], [1.6, 'mheal', 0], [4.0, 'aura', 0]]),
    'magician': dict(HERE, cls='magician', gear={}, pet='fire', mobs=[], look=[-2, -6], secs=4.0, casts=[[0.3, 'burnout'], [2.0, 'elink']]),
    'paladin': dict(HERE, cls='paladin', gear={}, mobs=[['dead', 14, 4], ['dead', -14, 6]], look=[0, -4], crop=[96, 84], secs=5.0, casts=[[0.3, 'consec', 0]]),
    'shadowknight': dict(HERE, cls='shadowknight', gear={}, mobs=[['beetle', 22, 6], ['beetle', -20, 8], ['beetle', 2, -22]], look=[0, -6], crop=[96, 84], secs=3.4, casts=[[0.3, 'bdraw', 0], [1.8, 'siphon', 0]]),
    'ranger': dict(HERE, cls='ranger', gear={'weapon': 'yewbow'}, mobs=B, secs=6.0, casts=[[0.2, 'shoot', 0], [1.4, 'ensnare', 1], [3.0, 'volley', 0]]),
    'rogue': dict(HERE, cls='rogue', gear={'weapon': 'dagger'}, mobs=B, fight=1, secs=2.4, casts=[[0.3, 'knife', 0]]),
    'bard': dict(HERE, cls='bard', gear={}, mobs=[], look=[0, -10], crop=[90, 80], secs=4.4, casts=[[0.2, 'chant'], [2.4, 'crescendo']]),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--out', default='/tmp/spell_film')
    ap.add_argument('--zoom', type=int, default=5)
    a = ap.parse_args()
    clips = {k: v for k, v in CLIPS.items() if not a.only or k in a.only.split(',')}
    os.makedirs(a.out, exist_ok=True)
    for f in glob.glob(a.out + '/*.png'):
        os.remove(f)
    json.dump({'zoom': a.zoom, 'clips': clips}, open(os.path.join(a.out, 'clips.json'), 'w'))
    subprocess.run(['timeout', '1500', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(ROOT, 'godot'), '--fixed-fps', '60', '--rendering-driver', 'opengl3',
                    '--audio-driver', 'Dummy', 'res://screen/tests/spell_film.tscn', '--', '--out', a.out], check=False)
    for k in clips:
        fr = [Image.open(f).convert('RGB') for f in sorted(glob.glob('%s/%s_[0-9]*.png' % (a.out, k)))]
        if fr:
            to = os.path.join(ROOT, 'tools', 'showcase', 'godot', 'spell-%s.gif' % k)
            save_gif(fr, to, 33)
            print(to, len(fr), 'frames', os.path.getsize(to) // 1024, 'KB', fr[0].size)


if __name__ == '__main__':
    main()
