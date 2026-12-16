"""MP1 review clips: the same moment on two phones, side by side (left: the player doing it, right: a teammate watching).
Uses the two-game setup of tools/mp_audit.py. Run: python3 tools/mp_clips.py <version> [name ...] -> docs/media/clips/"""
import os, sys, subprocess, shutil
import mp_audit as A, group_lib as G
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
ROOT = G.ROOT; BOX = 84; N = 150
CAST = "(id)=>{const A=ABI[id];const t=[...mirrors.values()][0];player.target=t;player.mp=maxMP(player.lvl);for(let k=0;k<8;k++)if(applyAbilityCore(A,A.tgt?t:null,false)!=='miss')break}"
# name: class, label, {frame: ability}, keep the main attack going
CLIPS = {
    'hide': ('rogue', 'Rogue', {20: 'hide'}, 0),
    'shield': ('cleric', 'Cleric', {20: 'aura'}, 0),
    'dot': ('necro', 'Necromancer', {15: 'plague', 45: 'cdark'}, 0),
    'shoot': ('ranger', 'Ranger', {15: 'shoot', 60: 'shoot', 105: 'shoot'}, 0),
    'song': ('bard', 'Bard', {15: 'smend', 40: 'travel'}, 0),
    'consec': ('paladin', 'Paladin', {15: 'consec'}, 0),
    'names': ('wizard', 'Wizard', {10: 'frost', 45: 'frost', 80: 'frost', 115: 'frost'}, 0),
}
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)

def clip(br, ver, name):
    cls, label, plan, _ = CLIPS[name]
    g = G.Group(br, [('warrior', 'Wren', ''), (cls, 'Fen', '')], 'crossroads', 12); g.connect()
    s = g.ev(0, "()=>__open(player.x,player.y)")
    g.ev(0, A.SETUP, s); g.ev(0, "a=>{dev.god=true;settings.autoCast=false;__place(a.x-6,a.y+22,1)}", s)
    g.ev(1, "a=>{dev.god=true;settings.autoCast=false;__place(a.x,a.y,1)}", s)
    if name in ('song', 'consec'): g.ev(0, "()=>{__D.hpFloor=0;player.hp=maxHP(player.lvl)*0.5}"); g.ev(1, "()=>{__D.hpFloor=0;player.hp=maxHP(player.lvl)*0.5}")
    for i in (0, 1): g.ev(i, A.CAM, s)
    g.step(40); g.ev(0, A.CLEAR); g.ev(1, A.CLEARG)
    d = '/tmp/mp/f_' + name; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f in range(N):
        if f in plan: g.ev(1, CAST, plan[f])
        g.step(1); mate, me = [A.img(x) for x in g.all(A.CROP, BOX)]
        w, h = me.size; o = Image.new('RGB', ((w * 2 + 10) // 2 * 2, (h + 34) // 2 * 2), '#17161c'); dr = ImageDraw.Draw(o)
        o.paste(me, (0, 34)); o.paste(mate, (w + 10, 34))
        dr.text((8, 6), label + "'s phone", font=FONT, fill='#ffffff'); dr.text((w + 18, 6), "Teammate's phone", font=FONT, fill='#9fd8ff')
        o.save('%s/%04d.jpg' % (d, f), quality=96)
    print(name, o.size, 'errors', g.errs, flush=True); g.close()
    dst = '%s/docs/media/clips/v%s-mp1-%s.mp4' % (ROOT, ver, name)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', d + '/%04d.jpg', '-vf', 'eq=gamma=1.35,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-movflags', '+faststart', dst], check=True)

if __name__ == '__main__':
    G.serve()
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for n in sys.argv[2:] or CLIPS: clip(br, sys.argv[1], n)
