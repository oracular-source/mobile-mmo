"""WINDALL check (Art 2, Dec 24): does every tree and bush on screen answer a gust, and is the still picture back exactly after it?
  python3 tools/wind2/check.py [area ...]        counts, in several spots of each outdoor area (all must say still 0, wrong 0, back yes)
  python3 tools/wind2/check.py ms [area] [zoom]  milliseconds a frame before, during and after a gust, where the area is densest
A phone-sized screen, stepped by hand at 60 frames a second. WIND_ROOT=<folder> runs another copy of the game (to compare)."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get('WIND_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AREAS = ['crossroads', 'town1', 'wolfwood', 'chapel', 'graveyard']
SPOTS = """n=>{simState.busy=true;render();const A=curArea(),c=[];for(let y=6;y<A.h-4;y+=3)for(let x=5;x<A.w-4;x+=3){if(A.map[y][x]!==0)continue;const X=x*16,Y=y*16;
  c.push([A.trees.filter(e=>Math.abs((e.b[0]+e.b[2])/2-X)<VW/2&&Math.abs((e.b[1]+e.b[3])/2-Y)<VH/2&&(e.tree.t2||e.bush||e.tree.shrub)).length,X,Y])}
  c.sort((a,b)=>b[0]-a[0]);const out=[c[0]];const far=[...c];while(out.length<n){let b=null,bd=-1;for(const p of far){const d=Math.min(...out.map(o=>Math.hypot(o[1]-p[1],o[2]-p[2])));if(d>bd){bd=d;b=p}}out.push(b)}return out}"""
COUNT = """([n,X,Y])=>{const P=player,G=__game;simState.busy=true;G.mobs.length=0;P.x=X;P.y=Y;P.tx=null;P.target=null;const A=curArea(),dt=1/60;
  const step=()=>{time+=dt;P.hp=P.maxhp;P.x=X;P.y=Y;render()};windReset(A);windS.next=windS.loose=time+9;for(let i=0;i<90;i++)step();windS.next=time+8;
  const snap=()=>sg.getImageData(0,0,scv.width,scv.height).data,same=(a,b)=>{if(a.length!==b.length)return -1;let k=0;for(let i=0;i<a.length;i++)if(a[i]!==b[i])k++;return k};
  const gen0=SC.gen,before=snap(),view=treesInView(A).filter(e=>e.tree.t2||e.bush||e.tree.shrub),far=new Map(),base=new Map(view.map(e=>[e,e.tree.c]));
  let wrong=0,most=0,flat=new Set(),late=0;const inn=b=>b[0]>=camX&&b[1]>=camY&&b[2]<=camX+VW&&b[3]<=camY+VH;
  for(let i=0;i<480;i++)step();
  for(let i=0;i<900;i++){step();for(const a of windS.act)if(a.f){most=Math.max(most,windS.act.length);const s=far.get(a.e)||new Set();s.add(a.f);far.set(a.e,s)}
    for(const q of windS.fl||[])if(q.wg===(windS.g||{}).id&&windS.g)flat.add(q);
    if(i===70||i===150||i===230){const live=snap(),g=SC.gen;scBuild(A,SC.x0,SC.y0,SC.w,SC.h);if(same(live,snap()))wrong++}}
  const kind=e=>{const t=(e.wact?e.wact.base:e.tree);return t.t2?t.t2.split('|')[0]:e.bush?(e.bush.dead?'dead bush':'bush'):'shrub'};
  // how much of the picture changes at the height of the gust
  const px=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data,moved={};let least=1e9;
  for(const e of view){if(!far.get(e))continue;const S=(e.bush||e.tree).sway,k=kind(e);if(!S||!S[3])continue;const t=e.tree.t2;if(!t)continue;const a=px(e.tree.c),b=px(S[3].c),w=e.tree.c.width,W=S[3].c.width;let d=0,n=0;
    for(let y=0;y<e.tree.c.height;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,j=((y+(typeof WP==='undefined'?3:WP))*W+x+(typeof WP==='undefined'?3:WP))*4;if(a[i+3])n++;if(a[i+3]!==b[j+3]||a[i]!==b[j]||a[i+1]!==b[j+1])d++}
    const s=Math.round(d/n*100);moved[k]=moved[k]===undefined?s:Math.min(moved[k],s)}
  const still={},edge={};let trees=0,full=0;for(const e of view){if(kind(e)==='deadstump')continue;const I=inn(e.b);if(I)trees++;const s=far.get(e);if(!s)(I?still:edge)[kind(e)]=((I?still:edge)[kind(e)]||0)+1;else if(I&&(s.has(3)||s.has(5)))full++}
  const fl=(windS.fl||[]).filter(q=>q.x>camX&&q.x+16<camX+VW&&q.y>camY&&q.y+16<camY+VH),flStill=fl.filter(q=>!flat.has(q)).length;
  const kinds={};view.forEach(e=>kinds[kind(e)]=(kinds[kind(e)]||0)+1);
  return{at:[X/16,Y/16],trees,full,still,edge,flat:fl.length,flStill,wrong,back:same(before,snap())===0,most,kinds,moved,pics:windS.pics.reduce((n,p)=>n+Object.keys(p.sway||{}).length,0),view:[VW,VH]}}"""
MS = """([n,X,Y,zoom])=>{const P=player,G=__game;simState.busy=true;G.mobs.length=0;P.x=X;P.y=Y;P.tx=null;render();const A=curArea(),dt=1/60;
  const px=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),run=(k,w)=>{const f=[],own=[];for(let i=0;i<k;i++){time+=dt;P.x=X;P.y=Y;const t=performance.now();render();f.push(performance.now()-t);own.push(windS.ms||0)}
    const s=a=>{const b=[...a].sort((p,q)=>p-q),m=a.reduce((p,q)=>p+q,0)/a.length;return{avg:+m.toFixed(2),p95:+b[Math.floor(b.length*0.95)].toFixed(2),max:+b[b.length-1].toFixed(2)}};return{what:w,frame:s(f),wind:s(own)}};
  windReset(A);windS.next=windS.loose=time+99;run(120);const o=[run(240,'calm')];windS.next=time+8;o.push(run(475,'getting ready (8 s before)'));const g=run(Math.round((VW+60)/115*60)+90,'gust crossing');g.most=windS.act.length;o.push(g);
  windS.next=time+99;run(200);windStart();o.push(run(Math.round((VW+60)/115*60)+90,'second gust'));return{trees:treesInView(A).filter(e=>e.tree.t2||e.bush||e.tree.shrub||e.tree.rest).length,scored:n,at:[X/16,Y/16],cam:[camX,camY,A.id,curArea().id],view:[VW,VH],o}}"""
async def main():
    ms = sys.argv[1:2] == ['ms']; args = sys.argv[2:] if ms else sys.argv[1:]; bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for a in ([args[0] if args else 'wolfwood'] if ms else args or AREAS):
            pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&wind2=1&area=' + a); await pg.wait_for_timeout(1500)
            try: await pg.click('text=Play', timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(6000)
            for _ in range(20):      # the neighbours' trees past the border come in a moment after you arrive
                if await pg.evaluate("()=>!(curArea().joins||[]).some(j=>!j.on)"): break
                await pg.wait_for_timeout(1000)
            if ms and len(args) > 1: print('zoom', await pg.evaluate(args[1])); await pg.wait_for_timeout(1500)
            for s in await pg.evaluate(SPOTS, 1 if ms else 5):
                r = await pg.evaluate(MS if ms else COUNT, s)
                if ms: print(a, r['trees'], 'trees in view', r['scored'], r['at'], r['cam'], r['view']); [print('  ', json.dumps(o)) for o in r['o']]
                else:
                    ok = not r['still'] and not r['flStill'] and not r['wrong'] and r['back']; bad += not ok
                    print('OK ' if ok else 'BAD', a, json.dumps(r))
            if errs: print('ERRORS', errs[:3]); bad += 1
            await pg.close()
        await b.close()
    if not ms: print('all good' if not bad else '%d bad' % bad)
asyncio.run(main())
