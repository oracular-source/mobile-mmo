"""Puts a music take over real footage of the town, for the Sound lane showcase: one slow stroll is filmed once, then each take
plays over it with no other sounds. python3 tools/music/film_town.py <version> a b c  -> docs/media/clips/v<ver>-mus-town-<take>.mp4"""
import base64, io, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FPS = 15; N = 600; D = '/tmp/town_film'
JS = '''async([from,to])=>{const W=window.__W,A=curArea(),P=__game.player,out=[];const cv=document.querySelector('canvas'),c=document.createElement('canvas');
 for(let i=from;i<to;i++){for(let k=0;k<2;k++){time+=1/30;update(1/30)}P.hp=P.maxhp;render();const bw=176,bh=116,sx=Math.round((W.x-bw/2-camX)*S),sy=Math.round((W.y-bh/2-camY)*S);
 c.width=bw*S;c.height=bh*S;const g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(cv,sx,sy,bw*S,bh*S,0,0,bw*S,bh*S);out.push(c.toDataURL())}return out}'''
def film():
    os.makedirs(D, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 760, 'height': 844}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('file://' + ROOT + '/index.html?debug&film&level=8'); pg.wait_for_timeout(1500)
        try: pg.click('text=Play', timeout=2000)
        except Exception: pass
        pg.wait_for_timeout(1000); pg.evaluate("__game.enterZone('town')"); pg.wait_for_timeout(1200)
        print(pg.evaluate('''()=>{const A=curArea(),P=__game.player;areaCritters(A);simState.busy=true;const o=A.objs.find(o=>o.kind==='campfire'),x=o.x*T+o.w*T/2,y=o.y*T;P.x=x+24;P.y=y+22;window.__W={x:x,y:y-6};return [S,A.w,A.h,o.x,o.y]}'''))
        for k in range(0, N, 50):
            for i, f in enumerate(pg.evaluate(JS, [k, k + 50])):
                im = Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB'); m = max(1, round(4 / (im.width / 176))); im.resize((im.width * m, im.height * m), Image.NEAREST).save(f'{D}/{k + i:04d}.png')
        print('errors', err[:3]); b.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', D + '/%04d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '/tmp/town.mp4'], check=True)
if __name__ == '__main__':
    if not os.path.exists('/tmp/town.mp4') or '--refilm' in sys.argv: film()
    for k in [a for a in sys.argv[2:] if len(a) == 1]:
        out = f'{ROOT}/docs/media/clips/{sys.argv[1]}-mus-town-{k}.mp4'
        secs = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/out/music/town-{k}.mp3'], capture_output=True, text=True).stdout.strip()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '3', '-i', '/tmp/town.mp4', '-i', f'{ROOT}/out/music/town-{k}.mp3', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', secs, '-movflags', '+faststart', out], check=True)
        print(os.path.basename(out), os.path.getsize(out) // 1024, 'KB')
