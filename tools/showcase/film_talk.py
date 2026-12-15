"""Films a townsperson's talk panel with voice takes, for the Sound lane showcase (VB1). The panel is page HTML, not canvas, so
this takes screenshots (film_sound.py films the canvas). Run from the repo root: python3 tools/showcase/film_talk.py
Writes docs/media/clips/v<ver>-snd-voice-{a,b}.mp4. The sound starts on the frame the line comes up."""
import base64,os,re,subprocess,wave
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VER=re.search(r'Prototype v(0\.\d+)',open(ROOT+'/index.html').read()).group(1)
N,AT=100,[15,62] # frames filmed; the frames his two lines come up on
D='/tmp/ft';os.makedirs(D,exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
  errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
  g.goto('file://'+ROOT+'/index.html?debug&film&level=20');g.wait_for_timeout(1500);g.add_script_tag(path=ROOT+'/js/data/move_takes.js')
  try:g.click('text=Play',timeout=2000)
  except Exception:pass
  g.wait_for_timeout(1200);g.evaluate("__game.enterZone('gy')");g.wait_for_timeout(1200)
  g.evaluate('''()=>{const A=curArea();window.DG=A.folk.find(f=>f.folk==='digger');simState.busy=true;__game.mobs.forEach(m=>m.dead=true);player.x=DG.x+20;player.y=DG.y+14;player.dir=-1;player.target=null;document.getElementById('log').style.visibility='hidden'}''')
  for i in range(N):
    g.evaluate('''([i,at])=>{const k=at.indexOf(i);if(k>=0)talkOpen(DG,TOWNSFOLK.digger.lines[k]);player.hp=maxHP(player.lvl);time+=1/30;update(1/30);render();if(talk)talkPlace()}''',[i,AT])
    g.screenshot(path=f'{D}/{i:04d}.png',clip={'x':0,'y':0,'width':390,'height':560})
  for tag in 'ab':
    pcm=g.evaluate('''async([tag,at,n])=>{const oc=new OfflineAudioContext(2,Math.ceil(44100*(n/30+1)),44100),b=sfxBuild(oc),v=SFX_BASE*0.8;
      at.forEach(f=>{const t=0.02+f/30;if(tag==='b')sfxBuildSound(oc,b.nb,b.rv,b.m,MOVE_TAKES.dig_hrm,t,1,v*MOVE_TAKES.dig_hrm.vol,0);
        else TALK_MUMBLE.forEach(([s,p])=>sfxBuildSound(oc,b.nb,b.rv,b.m,MOVE_TAKES.dig_syl,t+s,p,v*MOVE_TAKES.dig_syl.vol,0))});
      const B=await oc.startRendering(),L=B.getChannelData(0),R=B.getChannelData(1),o=new Int16Array(L.length*2),k=SFX_MASTER*0.7/0.7;
      for(let i=0;i<L.length;i++){o[2*i]=Math.tanh(L[i]*k)*32767;o[2*i+1]=Math.tanh(R[i]*k)*32767}
      let s='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}''',[tag,AT,N])
    with wave.open(D+'/a.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(base64.b64decode(pcm))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',D+'/%04d.png','-i',D+'/a.wav','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',f'{ROOT}/docs/media/clips/v{VER}-snd-voice-{tag}.mp4'],check=True)
  print('errors',errs);b.close()
