"""Films the townsfolk's talk panel with each one's voice, for the Sound lane showcase (VB1). The panel is page HTML, not
canvas, so this takes screenshots (film_sound.py films the canvas). Run from the repo root:
python3 tools/showcase/film_talk.py [digger smith gems bank marrow wizard fisher stable]   (no names = all)
Writes docs/media/clips/v<ver>-snd-voice-<who>.mp4: two of their lines, with the game's own notes (talkNotes)."""
import base64,os,re,subprocess,sys,wave
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VER=re.search(r'Prototype v(0\.\d+)',open(ROOT+'/index.html').read()).group(1)
ZONE={'digger':'gy','fisher':'cross'};ALL='digger smith gems bank marrow wizard fisher stable'.split()
N,AT=110,[12,64] # frames filmed; the frames the two lines come up on
D='/tmp/ft';os.makedirs(D,exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
  for who in sys.argv[1:] or ALL:
    g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('file://'+ROOT+'/index.html?debug&film&level=20');g.wait_for_timeout(1200)
    try:g.click('text=Play',timeout=2000)
    except Exception:pass
    g.wait_for_timeout(900);g.evaluate("z=>__game.enterZone(z)",ZONE.get(who,'town'));g.wait_for_timeout(1000)
    ok=g.evaluate("""w=>{const A=curArea();window.WHO=A.folk.find(f=>f.folk===w);if(!WHO)return false;simState.busy=true;__game.mobs.forEach(m=>m.dead=true);player.x=WHO.x+20;player.y=WHO.y+14;player.dir=-1;player.target=null;
      window.SAY=[];window.FR=0;sfxTalk=(q,t)=>talkNotes(TALK_VOICE[q.folk],t).forEach(([s,p])=>SAY.push([FR/30+s,TALK_VOICE[q.folk],p])); // the game's own notes, logged with the filmed time
      return true}""",who)
    if not ok:print('NOT FOUND',who);g.close();continue
    for i in range(N):
      g.evaluate("""([i,at])=>{FR=i;const k=at.indexOf(i);if(k>=0){const L=TOWNSFOLK[WHO.folk].lines;talkOpen(WHO,L[k%L.length])}player.x=WHO.x+20;player.y=WHO.y+14;player.hp=maxHP(player.lvl);time+=1/30;update(1/30);render();if(talk)talkPlace()}""",[i,AT])
      g.screenshot(path=f'{D}/{i:04d}.png',clip={'x':0,'y':60,'width':390,'height':500})
    pcm=g.evaluate("""async n=>{const oc=new OfflineAudioContext(2,Math.ceil(44100*(n/30+1)),44100),b=sfxBuild(oc);
      SAY.forEach(([t,V,p])=>{const R=SOUNDS[V.s];sfxBuildSound(oc,b.nb,b.rv,b.m,R,t+0.02,p,SFX_BASE*0.7*R.vol*V.v,0)}); // 0.7 = the Effects slider's default
      const B=await oc.startRendering(),L=B.getChannelData(0),R=B.getChannelData(1),o=new Int16Array(L.length*2);
      for(let i=0;i<L.length;i++){o[2*i]=Math.tanh(L[i]*SFX_MASTER)*32767;o[2*i+1]=Math.tanh(R[i]*SFX_MASTER)*32767}
      let s='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}""",N)
    with wave.open(D+'/a.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(base64.b64decode(pcm))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',D+'/%04d.png','-i',D+'/a.wav','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',f'{ROOT}/docs/media/clips/v{VER}-snd-voice-{who}.mp4'],check=True)
    subprocess.run(['cp',D+'/0030.png',f'/tmp/ft_{who}.png'])
    print(who,'errors',errs[:3]);g.close()
  b.close()
