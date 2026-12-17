"""Is the picture still the same? Draws the same moments with the last commit and with your working copy (random choices locked per
frame) and compares them pixel by pixel. For changes that should only make drawing faster. Run: python3 tools/same_picture.py
The diagonal glide (diagSnap, moves the view by up to a pixel) is off here. CARD='&card=1' checks the route for computers with a graphics card. OLD=<commit> compares with another version.
Difference pictures (old | new | difference) land in /tmp/same/."""
import os, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = tempfile.mkdtemp(); os.makedirs('/tmp/same', exist_ok=True)
subprocess.run('git archive '+os.environ.get('OLD','HEAD')+' | tar -x --exclude=docs -C ' + OLD, shell=True, cwd=ROOT, check=True)
import threading,functools,http.server,io,base64,sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
P={'old':(OLD,8841),'new':(ROOT,8842)}
for d,pt in P.values():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',pt),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start()
INIT="""(()=>{let vt=1000,a=7;Math.random=()=>{a=(a*1664525+1013904223)>>>0;return a/4294967296};window.__reseed=n=>{a=n>>>0};const c=[];window.requestAnimationFrame=f=>{c.push(f);return c.length};performance.now=()=>vt;Date.now=()=>1.79e12+vt;window.__s=n=>{for(let i=0;i<n;i++){vt+=1000/30;window.__n=(window.__n||0)+1;a=(__n*7919+13)>>>0;try{seedRng(__n*31+7)}catch(e){}c.splice(0).forEach(f=>f(vt))}}})()"""
SC=[('crossroads','druid',''),('crossroads','warrior','fight'),('town1','bard',''),('graveyard','cleric','fight'),('wolfwood','rogue','fight'),('wolfwood','necro','pet'),('chapel','wizard','fight'),('crypt','monk','fight'),('rat_tunnel','paladin','fight'),('dungeon1','magician','pet'),('dungeon1b','shaman','fight'),('marsh','ranger','fight')]
ACT="""(k)=>{dev.god=true;const l=mobs.filter(m=>!m.dead).sort((a,b)=>dist(a,player)-dist(b,player)).slice(0,3);if(k==='pet'){const s=AB.find(b=>b.kind==='pet');if(s)raisePet(s.pet)}
 if(l.length){player.x=l[0].x-16;player.y=l[0].y+6;player.target=l[0];l.forEach(m=>{m.maxhp=m.hp=9999;engage(m)})}}"""
CAST="""(i)=>{const a=AB.filter(b=>b.lvl<=player.lvl);const A=a[i%a.length];player.mp=999;player.cds={};player.gcd=0;try{if(player.target&&!player.target.dead)cast(A)}catch(e){}}"""
grab="()=>document.getElementById('c').toDataURL()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']+os.environ.get('GPU','').split());tot=0
    maps=None
    for area,cls,act in SC:
        pg={}
        errs=[]
        for k,(d,pt) in P.items():
            c=b.new_context(viewport={'width':900,'height':640},service_workers='block');q=c.new_page();q.on('pageerror',lambda e,k=k:errs.append(k+' '+str(e)));q.add_init_script(INIT+";try{localStorage.setItem('ashfen-class','\"%s\"')}catch(e){}"%cls)
            q.goto(f'http://127.0.0.1:{pt}/index.html?debug&area={area}&level=12'+os.environ.get('CARD',''));q.evaluate("()=>{settings.autoCast=true;settings.fps=false;if(typeof diagSnap!=='undefined')diagSnap=(x,y,xr,sn)=>sn(y);startGame()}");pg[k]=q
        ok=pg['new'].evaluate("()=>curArea()&&curArea().id")
        for q in pg.values():
            q.evaluate("__s(60)")
            if act:q.evaluate(ACT,act)
            q.evaluate("()=>{__reseed(99);seedRng(3)}")
        worst=0;bad=0;wf=None
        for f in range(14):
            for q in pg.values():
                if act:q.evaluate(CAST,f)
                if f%3==0:q.evaluate("f=>{keys&&0;player.tx=player.x+(f%2?30:-30);player.ty=player.y+(f%4?20:-20)}" if False else "f=>{player.tx=player.x+(f%2?30:-30);player.ty=player.y+(f%4?20:-20);player.tapGoal=null}",f)
                q.evaluate("__s(5)")
            A,B=[np.asarray(Image.open(io.BytesIO(base64.b64decode(pg[k].evaluate(grab).split(',')[1]))).convert('RGB')).astype(int) for k in ('old','new')]
            D=np.abs(A-B).max(2);n=int((D>6).sum())
            if n>bad:bad=n;wf=(A,B,D,f)
            worst=max(worst,int(D.max()))
        same=pg['old'].evaluate("()=>[player.x,player.y,mobs.length].map(v=>Math.round(v*100)/100)")==pg['new'].evaluate("()=>[player.x,player.y,mobs.length].map(v=>Math.round(v*100)/100)")
        print(f'{area:11}{cls:9}{act:6} area={ok} same moment={same} worst diff={worst} pixels off by >6: {bad} of {900*640}',errs[:2],flush=True)
        if bad>0:
            A,B,D,f=wf;Image.fromarray(np.concatenate([A,B,np.repeat(np.minimum(255,D*8)[:,:,None],3,2)],1).astype('uint8')).save(f'/tmp/same/diff_{area}_{cls}.png')
        for q in pg.values():q.context.close()
    b.close()
