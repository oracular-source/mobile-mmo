"""Showcase draft 4: joins the shots from solo.py and group.py into one vertical video with a few captions.
Run after both: python3 tools/teaser/d4/assemble.py  ->  /tmp/d4/showcase-draft4.mp4
Crops enlarge only by whole numbers with nearest-neighbour (owner: no blurry or squashed clips). No music (owner, draft 3 notes)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

SH = '/tmp/d4/shots'; OUT = '/tmp/d4/cut'; os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
W, H = 720, 1280

# name, trim start (s), length (s or None = to the end), 2x crop centre (x, y) or None, caption
CUT = [
    ('g_gnawbone',         0.0, None, (335, 520), None),                          # hook: the group on Gnawbone, rats out of the walls
    ('s_monk_alone',       0.0, None, None, 'Every class moves its own way'),
    ('s_monk_wolves',      0.0, None, None, None),
    ('s_gear',             0.0, None, None, 'Your gear shows'),
    ('s_horses',           0.0, None, None, None),                                # quiet beat
    ('sp_magician_summon', 0.6, None, None, 'Spells with their own feel'),
    ('sp_frostbolt',       0.0, None, None, None),
    ('sp_druid_heal',      0.0, None, None, None),
    ('sp_bard_song',       0.0, None, None, None),
    ('g_wide',             0.0, None, None, 'Better together'),
    ('g_greyfang',         0.0, None, None, None),
    ('g_bellringer',       0.0, None, None, None),
    ('g_prior',            0.0, None, (320, 560), 'No way out but through'),
]

def caption_png(text, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W // 2, int(H * 0.13)), text, font=ImageFont.truetype(FONT, 40), fill=(255, 233, 168, 255),
           anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 255))
    im.save(path)

def run(args): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + args, check=True)

parts = []
for i, (name, ss, dur, crop, cap) in enumerate(CUT):
    src = os.path.join(SH, name + '.mp4'); dst = os.path.join(OUT, '%02d_%s.mp4' % (i, name))
    vf = 'fps=30'
    if crop:  # 2x: cut a 360x640 window and double it with nearest-neighbour
        x = max(0, min(W - 360, crop[0] - 180)); y = max(0, min(H - 640, crop[1] - 320))
        vf += ',crop=360:640:%d:%d,scale=720:1280:flags=neighbor' % (x, y)
    args = ['-ss', str(ss), '-i', src]
    if cap:
        png = os.path.join(OUT, 'cap%02d.png' % i); caption_png(cap, png)
        args += ['-loop', '1', '-i', png, '-filter_complex',
                 '[0:v]%s[v];[1:v]format=rgba,fade=in:st=0.2:d=0.25:alpha=1[c];[v][c]overlay=0:0:shortest=1,format=yuv420p' % vf]
    else:
        args += ['-vf', vf + ',format=yuv420p']
    if dur: args += ['-t', str(dur)]
    run(args + ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', dst]); parts.append(dst)

# End card: just the title (owner: no call to action, no tagline)
card = os.path.join(OUT, 'title.png'); im = Image.new('RGB', (W, H), (8, 7, 10)); d = ImageDraw.Draw(im)
d.text((W // 2, H // 2), "Oren's Heart", font=ImageFont.truetype(FONT, 64), fill=(255, 233, 168), anchor='mm')
im.save(card); tc = os.path.join(OUT, '99_title.mp4')
run(['-loop', '1', '-i', card, '-t', '2.6', '-vf', 'fps=30,fade=in:st=0:d=0.5,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', tc])
parts.append(tc)

lst = os.path.join(OUT, 'list.txt'); open(lst, 'w').write(''.join("file '%s'\n" % p for p in parts))
dst = '/tmp/d4/showcase-draft4.mp4'
run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', dst])
print(dst, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst], capture_output=True, text=True).stdout.strip(), 's')

# Music back on (owner, Nov 29 late: "bring the music back, just the one that we have"): the teaser soundtrack from tools/teaser/music.py,
# drum hits on the cuts and the heartbeat under the fights.
import json, sys
FIGHTS = {'g_gnawbone', 's_monk_wolves', 'g_greyfang', 'g_bellringer', 'g_prior'}
t = 0.0; cuts = []; fights = []
for p in parts:
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
    if t > 0: cuts.append(round(t, 3))
    if any(p.endswith('_%s.mp4' % f) for f in FIGHTS): fights.append([round(t, 3), round(t + d, 3)])
    t += d
wav = os.path.join(OUT, 'music.wav')
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'music.py'),
                json.dumps({'total': t, 'cuts': cuts, 'fights': fights}), wav], check=True)
withm = '/tmp/d4/showcase-draft4-music.mp4'
run(['-i', dst, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', withm])
print(withm)
