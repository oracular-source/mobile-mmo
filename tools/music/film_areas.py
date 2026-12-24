"""A minute's stroll in each area, silent, for the Sound lane showcase's music round: the page plays it behind the song.
The player wanders on the game's own tap-to-walk between spots the tool picks; monsters go about their day and leave him alone.
  python3 tools/music/film_areas.py <version> [area keys]  -> docs/media/clips/v<ver>-stroll-<area>.mp4"""
import base64, os, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from film_town import ROOT, BW, BH
AREAS = {'town': 'town', 'crossroads': 'cross', 'tunnel': 'tunnel', 'graveyard': 'gy', 'wolfwood': 'wolf', 'chapel': 'chapel', 'dungeon': 'd1', 'crypt': 'crypt', 'boarcave': 'boarcave'}; SECS = 60
SETUP = '''z=>{AGGRO.zone[z]=0;simState.busy=true;const A=curArea(),P=__game.player;areaCritters(A);P.x=P.x;const R=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(77);
 window.__W={sx:P.x,sy:P.y,x:P.x,y:P.y-8,P,t:0,wait:.8,seen:[[P.x,P.y]],R,n:0,miss:0};return [z,A.w,A.h,Math.round(P.x),Math.round(P.y)]}'''
JS = '''async n=>{const W=window.__W,P=W.P,A=curArea(),out=[],cv=document.querySelector('canvas'),c=document.createElement('canvas'),bw=%d,bh=%d;
 const pick=()=>{let best=null,bs=-1e9;for(let i=0;i<60;i++){const x=(1.5+W.R()*(A.w-3))*T,y=(1.5+W.R()*(A.h-3))*T,d=Math.hypot(x-P.x,y-P.y);if(blocked(x,y)||d<5*T||d>15*T||Math.hypot(x-W.sx,y-W.sy)<4*T)continue; // never walk back to where you came in (small rooms: the way out)
   const near=Math.min(...W.seen.map(s=>Math.hypot(s[0]-x,s[1]-y)));const s=Math.min(near,12*T)-Math.abs(d-10*T)*.3;if(s>bs){bs=s;best=[x,y]}}return best};
 for(let i=0;i<n;i++){time+=1/30;W.t+=1/30;
  if(W.wait>0){W.wait-=1/30;if(W.wait<=0){const s=pick();if(!s){W.wait=.1}else{W.g=walkGoal(P,s[0],s[1]);P.tx=W.g.x;P.ty=W.g.y;P.tapGoal=W.g;P.stuckT=0;P.sit=false;W.leg=0;W.from=[P.x,P.y]}}}
  else{W.leg+=1/30;const at=Math.hypot(P.x-W.g.x,P.y-W.g.y)<7;if(at||W.leg>9||P.tx==null){const went=Math.hypot(P.x-W.from[0],P.y-W.from[1]);W.seen.push([W.g.x,W.g.y]);if(went<20)W.miss++;else W.n++;W.wait=at?1.1:.03}}
  P.hp=P.maxhp;update(1/30);W.x+=(P.x-W.x)*.075;W.y+=(P.y-8-W.y)*.075;render();const sx=Math.round((W.x-bw/2-camX)*S),sy=Math.round((W.y-bh/2-camY)*S);
  c.width=bw*S;c.height=bh*S;const g=c.getContext('2d');g.imageSmoothingEnabled=false;g.fillRect(0,0,c.width,c.height);g.drawImage(cv,sx,sy,bw*S,bh*S,0,0,bw*S,bh*S);out.push(c.toDataURL('image/jpeg',.95))}
 return {f:out,z:zoneId,n:W.n,miss:W.miss}}''' % (BW, BH)
def main():
    ver = sys.argv[1]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for a in sys.argv[2:] or AREAS:
            pg = b.new_page(viewport={'width': 760, 'height': 560}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
            pg.goto('file://' + ROOT + '/index.html?debug&film&level=12'); pg.wait_for_timeout(1200); pg.click('#start'); pg.wait_for_timeout(700)
            pg.evaluate('z=>__game.enterZone(z)', AREAS[a]); pg.wait_for_timeout(900); info = pg.evaluate(SETUP, AREAS[a]); D = '/tmp/stroll'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); k = 0
            while k < SECS * 30:
                r = pg.evaluate(JS, 60)
                for f in r['f']: open(f'{D}/{k:04d}.jpg', 'wb').write(base64.b64decode(f.split(',')[1])); k += 1
            out = f'{ROOT}/docs/media/clips/{ver}-stroll-{a}.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', D + '/%04d.jpg', '-vf', 'scale=iw*2:ih*2:flags=neighbor', '-c:v', 'libx264', '-preset', 'medium', '-crf', '26', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
            print(info, 'legs', r['n'], 'missed', r['miss'], 'ended in', r['z'], os.path.getsize(out) // 1024, 'KB', err[:2], flush=True); pg.close()
        b.close()
if __name__ == '__main__': main()
