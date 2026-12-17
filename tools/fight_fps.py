"""How fast is a fight? (FPS2, Dec 16) Draws the same spot calm and with a pack on you, at 1440p, for any list of versions, and counts
per frame what is slow on a graphics card. Must be 0 with CARD='&card=1': back (a big picture still being painted copied into a small one or
one kept off the card, so the card stops and hands it back: 22-27 ms a frame on the owner's PC), grad (new gradients), clip (odd shapes), mix (blending modes a browser may not do on the card).
Run: python3 tools/fight_fps.py [commit ...]   ('.' = your working copy, the default). No graphics card here: compare, don't quote."""
import sys,os,subprocess,tempfile,threading,functools,http.server
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));vers=sys.argv[1:] or ['.']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
COUNT="""(()=>{const N=window.__n={back:0,grad:0,mix:0,clip:0,screen:0,resize:0,img:0,rect:0},P=CanvasRenderingContext2D.prototype;let fr=0;
 const raf=window.requestAnimationFrame;window.requestAnimationFrame=f=>raf.call(window,t=>{fr++;f(t)});
 const gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){if(o&&o.willReadFrequently)this._off=1;return gc.call(this,t,o)};
 const off=c=>c._off||Math.min(c.width,c.height)<128,w=(k,f)=>{const o=P[k];P[k]=function(...a){f.call(this,a);return o.apply(this,a)}};
 w('beginPath',function(){this._r=0});w('rect',function(){this._r=(this._r||0)+1});w('clip',function(){if(this._r!==1)N.clip++});
 w('drawImage',function(a){N.img++;if(/destination-in|source-in|source-out|atop|xor/.test(this.globalCompositeOperation))N.mix++;const q=a[0];if(q.id==='c')N.screen++;if(off(this.canvas)&&q.getContext&&!off(q)&&fr-(q._w||-9)<3)N.back++;this.canvas._w=fr});
 w('fillRect',function(){N.rect++;if(this.fillStyle instanceof CanvasGradient)N.grad++;this.canvas._w=fr});w('clearRect',function(){this.canvas._w=fr});
 w('getImageData',function(){if(!off(this.canvas))N.back++});
 for(const k of['width','height']){const d=Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype,k);Object.defineProperty(HTMLCanvasElement.prototype,k,{get:d.get,set(v){N.resize++;d.set.call(this,v)}})}})()"""
PACK="""(n)=>{dev.god=true;const l=mobs.filter(m=>!m.dead&&!m.def.boss&&!m.def.named).sort((a,b)=>dist(a,player)-dist(b,player)).slice(0,n);
 if(l.length){player.x=l[0].x;player.y=l[0].y+6;player.target=l[0];l.forEach((m,i)=>{m.maxhp=m.hp=99999;m.x=player.x+Math.cos(i)*18;m.y=player.y+Math.sin(i)*14;engage(m)})}return l.length}"""
RUN="""(n)=>new Promise(done=>{let i=0,js=0,t0=0;const r0=render,ms=[];Object.keys(__n).forEach(k=>__n[k]=0);let last=performance.now();
 const f=()=>{const t=performance.now();if(i>0)ms.push(t-last);last=t;if(++i>n){ms.sort((a,b)=>a-b);const o={ms:+ms[ms.length>>1].toFixed(1),slow:+ms[Math.floor(ms.length*.95)].toFixed(1)};for(const k in __n)o[k]=+(__n[k]/n).toFixed(1);done(o);return}requestAnimationFrame(f)};requestAnimationFrame(f)})"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--disable-frame-rate-limit','--disable-gpu-vsync']+(os.environ.get('GPU','').split()))
    for i,v in enumerate(vers):
        d=ROOT
        if v!='.':d=tempfile.mkdtemp();subprocess.run(f'git archive {v} | tar -x --exclude=docs -C {d}',shell=True,cwd=ROOT,check=True)
        s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start()
        for area in os.environ.get('AREAS','wolfwood,dungeon1').split(','):
            c=b.new_context(viewport={'width':2560,'height':1440},service_workers='block');q=c.new_page();q.on('pageerror',lambda e:print('ERR',e));q.add_init_script(COUNT+";try{localStorage.setItem('ashfen-class','\"warrior\"');localStorage.setItem('ashfen-music-asked','1')}catch(e){}")
            q.goto(f'http://127.0.0.1:{s.server_port}/index.html?debug&area={area}&level=12'+os.environ.get('CARD',''));q.evaluate("()=>{dev.god=true;startGame()}");q.wait_for_timeout(6000)
            print(f'{v:9}{area:10} calm ',q.evaluate(RUN,60),flush=True)
            n=q.evaluate(PACK,8);q.wait_for_timeout(1000);q.evaluate("()=>{player.hp=9999}")
            print(f'{v:9}{area:10} pack{n}',q.evaluate(RUN,60),flush=True)
            if area=='crossroads':q.evaluate("()=>{mobs.forEach(m=>{m.state='idle';m.target=null});player.target=null;player.x=12*16;player.y=7*16}");q.wait_for_timeout(700);print(f'{v:9}{area:10} Ironshell corner',q.evaluate(RUN,60),flush=True)
            c.close()
    b.close()
