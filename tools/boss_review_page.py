"""Review page for tools/boss_moves_draft.py: art/drafts/boss-moves-draft1.html. Run after the draft script."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'art/drafts/boss-moves-draft1.json')))

FAMILIES = [
 ('The Drowned Prior', 'Today at half health he just vanishes in a puff of green specks with WAIL! over his head. Here he really wails and goes down into his own flood water.', [
  ('prior_vanish', 'Wail and sink', 'Throws his head back, jaw dropped wide (red inside), and wails, shaking, sound lines pulsing up. Then he sinks straight down into the water, still wailing; rings spread, bubbles rise, his lantern glows under the water and goes out.', 0),
  ('prior_return', 'Coming back in the finale', 'When Malrec dies and the water pours in: bubbles and a green glow, then his hood breaks the surface and he rises, dripping.', 0)]),
 ('The Bellringer', 'Today he vanishes in a puff of dark specks. Here he howls, rings his bell one last time, and melts into the dark.', [
  ('bellringer_vanish', 'Howl, one last toll, into the dark', 'Hoists the clapper and howls (red mouth, sound lines), slams it down: one hollow note rolls out (looks only: no stun, no damage). Then he goes dark from the feet up, ragged, dark smoke lifting off, until only his two orange eyes are left. They blink once and go out.', 0),
  ('bellringer_return', 'Coming back in the finale', 'Two orange eyes open in the dark, and his shape fills in round them.', 0)]),
 ('Brother Malrec', 'Candle Wake today: a burst over a candle and a wisp pops out. Here you can see where it comes from and where it goes. Same timing, same wisps, same heal.', [
  ('candle_wake', 'Candle Wake', 'Each time he loses a sixth of his health: he lifts his caged flame and it turns gold (the call); gold motes cross the room to a candle; its flame stretches, flares white-gold and tears free as a candle wisp, leaving the candle smoking. The wisp drifts to him bobbing (shortened here), sinks into his chest and his gold trim burns bright as he heals. Kill it first and it gutters out (that death is already in the game).', 0)])]

ASKS = ['Mark each one <b>keep / change / skip</b>, like before.',
        '<b>The Bellringer\'s last toll</b> is looks only (no stun, no damage). Keep it harmless, or would you like it to be a real last Toll you have to step away from? That would make the fight a bit harder, so it goes on the backlog first.',
        '<b>Candle Wake:</b> should the candle the wisp came from stay dark until that wisp is killed or reaches him? It would show you at a glance how many wisps are still out. Drawn here, it lights again after the heal.']

esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
sets = [[k, t, d, b] for _, _, items in FAMILIES for k, t, d, b in items]
fam_html = ''.join('<section class="fam" id="f' + str(i) + '"><h2 class="famh">' + esc(n) + '</h2><p class="dim">' + esc(s) + '</p>' +
                   ''.join('<div class="panel" data-k="' + k + '"></div>' for k, _, _, _ in items) + '</section>' for i, (n, s, items) in enumerate(FAMILIES))
nav = ''.join('<a href="#f' + str(i) + '">' + esc(n) + '</a>' for i, (n, _, _) in enumerate(FAMILIES))

page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dungeon 1 boss moves draft 1</title>
<style>
/* VOICE: a game dev's review sheet, plain and quick to judge on a phone
   IDEA: an animator's light table: each move playing big, its frames laid out below
   PICTURE: the mobs themselves, animated at real speed, the warrior standing in to take the hit
   COLOUR and TYPE: crypt dark stone, bone white, one grave-red accent; Pixelify Sans titles, Inter body
   LAYOUT: one column, a section per family, each move a stage then a frame strip */
@import url('https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;600&display=swap');
:root{color-scheme:dark;--bg:#16141a;--stone:#24212b;--line:#3a3542;--ink:#ece6da;--dim:#a39b8e;--red:#ff4a3a}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(20px,4vw,48px) max(4vw,14px);max-width:900px;margin:auto}
h1{font:700 clamp(30px,6vw,46px)/1.05 'Pixelify Sans',sans-serif;margin:0 0 10px;text-wrap:balance}
h2{font:700 24px/1.1 'Pixelify Sans',sans-serif;margin:0 0 4px}.famh{font-size:32px;margin-top:34px}
p{margin:0 0 12px;max-width:66ch}.dim{color:var(--dim);font-size:15px}
.nav{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.nav a{color:var(--ink);background:var(--stone);border:1px solid var(--line);border-radius:8px;padding:10px 14px;text-decoration:none;font-weight:600;min-height:44px}
.panel{background:var(--stone);border:1px solid var(--line);border-radius:10px;padding:16px;margin:16px 0}
.stage{background:#1b1820;border-radius:8px;padding:8px}
canvas{display:block;width:100%;image-rendering:pixelated;background:#2b2731;border-radius:6px}
.stage canvas{max-width:460px;margin:auto}
.ctl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}
button{font:600 15px Inter,sans-serif;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid var(--line);background:#2f2a37;color:var(--ink)}
button[aria-pressed=true]{background:var(--ink);color:#16141a}
button:focus-visible,.nav a:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.strip{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;padding:12px 0 4px}
.strip figure{margin:0;flex:none;width:132px;scroll-snap-align:start}.strip canvas{width:132px}
.strip figcaption{font-size:13px;color:var(--dim);line-height:1.35;margin-top:6px}.strip figcaption em{color:var(--ink);font-style:normal;font-weight:600}
.asks{border-left:3px solid var(--red)}ol{padding-left:20px;margin:0}li{margin:6px 0}
</style></head><body><div class="band">
<h1>Dungeon 1 boss moves: draft 1</h1>
<p>The last placeholder bursts in Dungeon 1 get bodies: the Prior and the Bellringer leaving at half health and coming back in the finale, and Malrec&#39;s Candle Wake. Drawn from today&#39;s sprites, real speed. Drafts only: nothing in the game has changed yet.</p>
<nav class="nav">""" + nav + """</nav>
<div class="panel asks"><h2>What I'd like from you</h2><ol>""" + ''.join('<li>' + a + '</li>' for a in ASKS) + """</ol></div>
""" + fam_html + """
</div>
<script>
{
const D=""" + json.dumps(D, separators=(',', ':')) + """,P=D.player;
const SETS=""" + json.dumps(sets) + """;
const esc=t=>t.replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
function bounds(frs){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;frs.forEach(f=>f.px.forEach(([x,y])=>{x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}));return{x0,y0,x1,y1}}
function paint(ctx,f,ox,oy,flip,w){f.px.forEach(([x,y,c])=>{ctx.fillStyle=f.pal[c]||'#f0f';ctx.fillRect(ox+(flip?w-1-x:x),oy+y,1,1)})}
const slow={},paused={};
SETS.forEach(([k,t,d,bite])=>{const el=document.querySelector('.panel[data-k="'+k+'"]');
  el.innerHTML='<h2>'+esc(t)+'</h2><p class="dim">'+esc(d)+'</p><div class="stage"><canvas></canvas></div><div class="ctl"><button data-s="1" aria-pressed="true">Real speed</button><button data-s="4" aria-pressed="false">Slow (4x)</button><button data-p aria-pressed="false">Pause</button></div><div class="strip"></div>';
  slow[k]=1;const frs=D[k],b=bounds(frs),cv=el.querySelector('canvas'),ctx=cv.getContext('2d');
  const W=b.x1-b.x0+(bite?26:12),H=Math.max(30,b.y1-b.y0+12),gy=H-3;cv.width=W;cv.height=H;cv.style.maxWidth=(W*6)+'px';
  const total=frs.reduce((a,f)=>a+f.ms,0);let t0=0,last=performance.now();
  function tick(now){const dt=Math.min(100,now-last);last=now;if(!paused[k])t0=(t0+dt/slow[k])%total;let acc=0,i=0;for(;i<frs.length;i++){acc+=frs[i].ms;if(t0<acc)break}
    ctx.fillStyle='#2b2731';ctx.fillRect(0,0,W,H);ctx.fillStyle='#332e3a';for(let x=0;x<W;x+=8)ctx.fillRect(x,gy-4,6,1);
    const ox=4-b.x0,oy=gy-b.y1;if(bite)paint(ctx,P,ox+b.x1-6,gy-17,true,15);
    paint(ctx,frs[Math.min(i,frs.length-1)],ox,oy,false,0);requestAnimationFrame(tick)}
  requestAnimationFrame(tick);
  const st=el.querySelector('.strip'),w=b.x1-b.x0+3,h=b.y1-b.y0+3;
  st.innerHTML=frs.map((f,i)=>'<figure><canvas width="'+w+'" height="'+h+'"></canvas><figcaption><em>'+(i+1)+'.</em> '+esc(f.label)+'<br>'+f.ms+' ms</figcaption></figure>').join('');
  st.querySelectorAll('canvas').forEach((c,i)=>{const x=c.getContext('2d');x.fillStyle='#2b2731';x.fillRect(0,0,w,h);paint(x,frs[i],1-b.x0,1-b.y0,false,0);c.style.height=(132*h/w)+'px'});
  el.querySelector('.ctl').addEventListener('click',e=>{const bt=e.target.closest('button');if(!bt)return;
    if(bt.dataset.p!==undefined){paused[k]=!paused[k];bt.setAttribute('aria-pressed',paused[k]);bt.textContent=paused[k]?'Play':'Pause';return}
    slow[k]=+bt.dataset.s;el.querySelectorAll('[data-s]').forEach(x=>x.setAttribute('aria-pressed',x===bt))})});
}
</script></body></html>
"""
out = os.path.join(ROOT, 'art/drafts/boss-moves-draft1.html')
open(out, 'w').write(page); print('wrote', out, len(page) // 1024, 'KB')
