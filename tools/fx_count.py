"""Which effects draw too much? (FPS2, Dec 16) Counts drawing calls a frame while every class casts each of its abilities at a monster, and
while a horse comes and goes; prints the worst frame of each and the line of code behind it. Anything over ~2,000 calls shows on a 180 Hz
screen. Run: python3 tools/fx_count.py [class ...] ('horse' for the poof alone)"""
import sys,os,threading,functools,http.server
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
INIT="""(()=>{let vt=1000;const c=[];window.requestAnimationFrame=f=>{c.push(f);return c.length};performance.now=()=>vt;window.__n=0;window.__who=null;
 const P=CanvasRenderingContext2D.prototype;for(const k of['fillRect','drawImage','fill','stroke','strokeText']){const o=P[k];P[k]=function(...a){__n++;if(__who){const l=new Error().stack.split('\\n')[2].replace(/.*\\/js\\//,'').replace(/\\?v=[^:]*/,'');__who[l]=(__who[l]||0)+1}return o.apply(this,a)}}
 window.__f=()=>{vt+=1000/60;__n=0;c.splice(0).forEach(f=>f(vt));return __n};
 window.__worst=(go,n)=>{const base=Math.min(__f(),__f(),__f());go();let w=0;for(let i=0;i<n;i++)w=Math.max(w,__f());__f();return[base,w]};
 window.__line=(go,n,at)=>{go();for(let i=0;i<n;i++){__who={};const k=__f();const t=__who;__who=null;if(k>=at*0.8){const e=Object.entries(t).sort((a,b)=>b[1]-a[1])[0];return e[1]+' at '+e[0]}}return ''}})()"""
CASTS="""()=>{dev.god=true;settings.autoMount=false;const out=[];const l=mobs.filter(m=>!m.dead&&!m.def.boss).sort((a,b)=>dist(a,player)-dist(b,player))[0];player.x=l.x-16;player.y=l.y+4;l.maxhp=l.hp=1e7;engage(l);
 for(const A of AB){if(A.kind==='gate'||A.kind==='blink')continue;const go=()=>{if(l.dead)return;player.target=l;player.mp=9999;player.hp=9999;player.cds={};player.gcd=0;player.cast=null;player.x=l.x-16;player.y=l.y+4;l.hp=1e7;if(A.kind==='petheal'||A.kind==='petbuff'){if(!pet){const s=AB.find(b=>b.kind==='pet');if(s)raisePet(s.pet)}}try{cast(A)}catch(e){}};
  const n=60+Math.round((A.cast||0)*60),r=__worst(go,n);out.push([A.name||A.id,r[0],r[1],r[1]-r[0]>900?__line(go,n,r[1]):''])}return out}"""
which=sys.argv[1:] or ['horse','warrior','paladin','shadowknight','cleric','rogue','monk','ranger','bard','wizard','necro','enchanter','magician','druid','shaman']
with sync_playwright() as p:
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for c in which:
        x=b.new_context(viewport={'width':1000,'height':600},service_workers='block');q=x.new_page();q.on('pageerror',lambda e:print('ERR',e))
        q.add_init_script(INIT+";try{localStorage.setItem('ashfen-class','\"%s\"')}catch(e){}"%('warrior' if c=='horse' else c))
        q.goto(f'http://127.0.0.1:{s.server_port}/index.html?debug&area=graveyard&level=16&card=1');q.evaluate("()=>{settings.fps=false;startGame();for(let i=0;i<120;i++)__f()}")
        if c=='horse':print('poof',q.evaluate("()=>{const go=()=>horsePuff(player.x,player.y),r=__worst(go,40);return[r,__line(go,40,r[1])]}"),'riding',q.evaluate("()=>{horse.own=1;const a=__worst(()=>{},5);horse.on=true;for(let i=0;i<60;i++)__f();return[a,__worst(()=>{},5)]}"))
        else:
            R=q.evaluate(CASTS);print(c,'calm',R[0][1],'|',', '.join(f'{n} {w}'+(f' ({l})' if l else '') for n,a,w,l in sorted(R,key=lambda r:-r[2])[:6]),flush=True)
        x.close()
    b.close()
