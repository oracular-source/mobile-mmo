"""Puts a music take over real footage of the town, for the Sound lane showcase: one stroll round town is filmed once, then each take
plays over it with no other sounds. python3 tools/music/film_town.py <version> a b c  -> docs/media/clips/v<ver>-mus-town-<take>.mp4"""
import base64, json, os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FPS = 30; D = '/tmp/town_film'; BW, BH = 208, 132
# A walk round town (owner, Dec 15 20:50: "take a stroll around instead of just sitting there"): the player really walks, on the
# game's own tap-to-walk, from one townsperson to the next and back to the fire, stopping a moment at each.
SETUP = '''()=>{const A=curArea(),P=__game.player;areaCritters(A);simState.busy=true;const o=A.objs.find(o=>o.kind==='campfire'),fx=o.x*T+o.w*T/2,fy=o.y*T;
 const go=(x,y)=>{const g=walkGoal(P,x,y);P.tx=g.x;P.ty=g.y;P.tapGoal=g;P.stuckT=0;P.sit=false;return g};
 const N=(A.folk||[]).map(n=>[n.folk||n.name,Math.round(n.x),Math.round(n.y)]);
 P.x=fx+24;P.y=fy+22;window.__W={x:P.x,y:P.y-8,go,fx,fy,k:0,wait:1,t:0,P};return {S,w:A.w,h:A.h,fire:[fx,fy],N,objs:A.objs.map(o=>o.kind+'@'+o.x+','+o.y).join(' ')}}'''
JS = '''async([n,stops])=>{const W=window.__W,P=W.P,out=[];const cv=document.querySelector('canvas'),c=document.createElement('canvas'),bw=%d,bh=%d;
 for(let i=0;i<n;i++){for(let k=0;k<1;k++){time+=1/30;W.t+=1/30;
   if(W.wait>0){W.wait-=1/30;if(W.wait<=0&&W.k<stops.length){const s=stops[W.k];W.g=W.go(s[0],s[1]);W.leg=0}}
   else if(W.k<stops.length){W.leg+=1/30;if(Math.hypot(P.x-W.g.x,P.y-W.g.y)<7||W.leg>14||P.tx==null){W.log=(W.log||'')+' '+W.k+'@'+W.t.toFixed(1);W.wait=stops[W.k][2]||.03;W.k++;if(W.k>=stops.length)W.end=W.t}}
   update(1/30)}
  P.hp=P.maxhp;W.x+=(P.x-W.x)*.075;W.y+=(P.y-8-W.y)*.075;render();const sx=Math.round((W.x-bw/2-camX)*S),sy=Math.round((W.y-bh/2-camY)*S);
  c.width=bw*S;c.height=bh*S;const g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(cv,sx,sy,bw*S,bh*S,0,0,bw*S,bh*S);out.push(c.toDataURL('image/jpeg',.95));if(W.end&&W.t>W.end+1.5)break}
 return {f:out,done:!!W.end&&W.t>W.end+1.5,log:W.log,p:[P.x,P.y]}}''' % (BW, BH)
STOPS = json.loads(os.environ.get('STOPS', '[[376,126,2.4],[286,128,2.4],[216,158,2],[234,192,2.2],[246,262,2.4],[318,298,1.6],[418,196,2.6],[352,182,2.5],[418,196,1.5],[318,298,1.5],[246,262,2],[292,226,0],[234,192,1.6],[216,158,2],[286,128,2],[328,64,1.5],[376,126,2],[352,182,3]]'))
def film():
    shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 760, 'height': 560}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('file://' + ROOT + '/index.html?debug&film&level=8'); pg.wait_for_timeout(1500)
        try: pg.click('text=Play', timeout=2000)
        except Exception: pass
        pg.wait_for_timeout(1000); pg.evaluate("__game.enterZone('town')"); pg.wait_for_timeout(1200); print(pg.evaluate(SETUP)); k = 0; t0 = time.time()
        while STOPS and k < 4000:
            r = pg.evaluate(JS, [30, STOPS])
            for f in r['f']: open(f'{D}/{k:04d}.jpg', 'wb').write(base64.b64decode(f.split(',')[1])); k += 1
            if r['done']: break
        if STOPS: print(k, 'frames', round(time.time() - t0), 's', r['log'], r['p'])
        print('errors', err[:3]); b.close()
    if STOPS: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', D + '/%04d.jpg', '-vf', 'scale=iw*2:ih*2:flags=neighbor', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '/tmp/town.mp4'], check=True)
if __name__ == '__main__':
    if not os.path.exists('/tmp/town.mp4') or '--refilm' in sys.argv: film()
    for k in [a for a in sys.argv[2:] if len(a) == 1]:
        out = f'{ROOT}/docs/media/clips/{sys.argv[1]}-mus-town-{k}.mp4'
        secs = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/out/music/town-{k}.mp3'], capture_output=True, text=True).stdout.strip()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '3', '-i', '/tmp/town.mp4', '-i', f'{ROOT}/out/music/town-{k}.mp3', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', secs, '-movflags', '+faststart', out], check=True)
        print(os.path.basename(out), os.path.getsize(out) // 1024, 'KB')
