"""Old-to-new progress reel (REEL1, owner Dec 19): saved clips in time order, 1080x1080, 30 fps.
python3 build.py [frames]   -> frames: a few stills to check; otherwise every segment + the joined reel."""
import subprocess, sys, os
C = '/home/claude/mobile-mmo/docs/media/clips/'
M = '/home/claude/mobile-mmo/docs/media/'
D = '/home/claude/mobile-mmo/art/drafts/'
OUT = '/home/claude/reel/out/'; os.makedirs(OUT, exist_ok=True)
W = H = 1080; BOXW, BOXH, TOP = 1040, 860, 90
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BG = '0x14121a'
# (file, start, seconds, date, caption, crop)
S = [
 (D+'players-draft1.png', 0, 4.5, 'Nov 21', 'First 15x18 characters (top row: before)', '520:290:0:24'),
 (M+'teaser.mp4', 3, 4.0, 'Nov 22', 'The first teaser', None),
 (C+'v0.102-bone-throw.gif', 0, 3.0, 'Nov 27', "The Skeleton King's Bone Throw", None),
 (C+'v0.107-greyfang-howl.gif', 0, 3.2, 'Nov 27', 'Greyfang howls', None),
 (C+'v0.122-gnawbone-bite.gif', 0, 2.6, 'Nov 27', 'Old Gnawbone bites', None),
 (C+'v0.137-cultist-death-burn-up.gif', 0, 2.6, 'Nov 27', 'A cultist burns up', None),
 (C+'v0.194-prior-wail-sink.gif', 0, 3.2, 'Nov 28', 'The Drowned Prior wails and sinks', None),
 (C+'v0.220-draft3-ridden-paladin.gif', 0, 3.0, 'Nov 28', 'The first horse', None),
 (C+'v0.244-ranger-ensnare-bola.gif', 0, 3.3, 'Nov 29', "The Ranger's bola", None),
 (C+'v0.253-soul-echo.gif', 0, 3.5, 'Nov 29', 'Death leaves a soul', None),
 (C+'v0.284-horse-north-ridden-ingame.gif', 0, 2.9, 'Nov 30', 'Riding away', None),
 (C+'v0.308-malrec-death-heap.gif', 0, 3.5, 'Nov 30', "Brother Iris's first death", None),
 (C+'v0.333-beetle-turns.gif', 0, 3.0, 'Dec 6', 'Monsters turn around', None),
 (C+'v0.356-wp2-compass-greyfang.gif', 0, 2.7, 'Dec 7', 'Greyfang in 8 directions', None),
 (C+'v0.365-idle-bride.gif', 0, 2.9, 'Dec 11', 'The Weeping Bride, idle', None),
 (C+'v0.385-pp2-compass-boar.gif', 0, 2.7, 'Dec 13', 'The boar in 8 directions', None),
 (C+'v0.498-p8a3-warrior-turntable.gif', 0, 3.6, 'Dec 14', 'The Warrior in 8 directions', None),
 (C+'v0.559-greyfang-prints.gif', 0, 3.5, 'Dec 14', "Greyfang's paw prints", None),
 (C+'v0.585-graveyard-back.mp4', 1, 3.5, 'Dec 15', 'Borders that join', None),
 (C+'v0.604-whirl-warrior-attack-slow.gif', 0, 3.7, 'Dec 15', 'Whirlwind', None),
 (C+'v0.620-corpse-ingame.mp4', 2, 3.5, 'Dec 15', 'The shambling corpse', None),
 (C+'v0.627-stroll-chapel.mp4', 6, 4.0, 'Dec 16', 'The Ruined Chapel', None),
 (C+'v0.633-zealot2-ingame.mp4', 2, 3.5, 'Dec 16', 'The new cult', None),
 (C+'v0.657-malrec-second-half.mp4', 4, 4.5, 'Dec 16', "Brother Iris's fight", None),
 (C+'v0.662-malrec-sweep.mp4', 1, 4.0, 'Dec 17', 'The fire sweep', None),
 (C+'v0.695-prior8e-slam.gif', 0, 3.1, 'Dec 18', 'The new Drowned Prior', None),
 (C+'v0.684-bell8-toll.gif', 0, 3.5, 'Dec 18', "The Bellringer's Toll", None),
 (C+'v0.693-ed1b-69.gif', 0, 2.4, 'Dec 18', 'Wading', None),
 (C+'v0.726-road4-a.gif', 0, 4.0, 'Dec 19', 'New ground and roads', None),
 (C+'v0.732-cob1-square.gif', 0, 4.0, 'Dec 19', 'Town 1 cobblestones', None),
]
def size(f, crop):
    if crop: w, h = crop.split(':')[:2]; return int(w), int(h)
    r = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f], capture_output=True, text=True).stdout.split(',')
    return int(r[0]), int(r[1])
def esc(t): return t.replace('\\','\\\\').replace("'", "\u2019").replace(':','\\:')
def vf(f, crop, dur, date, cap):
    w, h = size(f, crop); k = min(BOXW / w, BOXH / h)
    if k >= 1: k = int(k); sw, sh, fl = w * k, h * k, 'neighbor'
    else: sw, sh, fl = int(w * k) // 2 * 2, int(h * k) // 2 * 2, 'lanczos'
    x, y = (W - sw) // 2, TOP + (BOXH - sh) // 2
    pre = f'crop={crop},' if crop else ''
    return (f"{pre}scale={sw}:{sh}:flags={fl},fps=30,pad={W}:{H}:{x}:{y}:color={BG},"
            f"drawtext=fontfile={FONTB}:text='{esc(date)}':fontcolor=0xff9de2:fontsize=40:x=40:y=28,"
            f"drawtext=fontfile={FONT}:text='{esc(cap)}':fontcolor=0xe8e2cf:fontsize=40:x=(w-text_w)/2:y=H-95,"
            f"format=yuv420p,fade=t=in:st=0:d=0.25,fade=t=out:st={dur-0.25:.2f}:d=0.25")
def inp(f, start):
    if f.endswith('.png'): return ['-loop','1','-framerate','30','-i',f]
    if f.endswith('.gif'): return ['-ignore_loop','0','-i',f]
    return ['-ss',str(start),'-stream_loop','-1','-i',f]
def seg(i, s, frames=False):
    f, start, dur, date, cap, crop = s
    o = f'{OUT}{i:02d}.mp4'
    if frames:
        cmd = ['ffmpeg','-y','-v','error']+inp(f,start)+['-vf',vf(f,crop,dur,date,cap),'-ss',str(dur/2),'-frames:v','1',f'{OUT}f{i:02d}.jpg']
    else:
        cmd = ['ffmpeg','-y','-v','error']+inp(f,start)+['-t',str(dur),'-vf',vf(f,crop,dur,date,cap),'-an','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30',o+'.tmp.mp4']
    r = subprocess.run(cmd); 
    if not frames and r.returncode == 0: os.replace(o+'.tmp.mp4', o)
    return r.returncode
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        for i in map(int, sys.argv[2:]): print(i, seg(i, S[i], True))
    else:
        for i, s in enumerate(S): print(i, seg(i, s))
