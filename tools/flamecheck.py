# Flame check: for every flame in every area, is it ever drawn over someone who is standing in front of it? (FL1, owner Dec 15)
# Run: python3 tools/flamecheck.py   (gate, shrine and altar show as wrong: they are buildings, not props; check those by eye)
import asyncio,collections,os
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await (await b.new_context(viewport={'width':900,'height':900})).new_page()
    await pg.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))+'?debug'); await pg.wait_for_timeout(900); await pg.click('#start'); await pg.wait_for_timeout(700)
    r=await pg.evaluate("""()=>{const out=[];for(const z of ['cross','town','gy','wolf','chapel','tunnel','crypt','d1','d2']){enterZone(z);const A=curArea(),O=MAPS[A.id||curArea().id]&&A.objs||A.objects||[];
      const L=[...(A.flames||[]).filter(f=>!f.hid).map(f=>['flame',f,f.x-2,f.y-6,f.x+6,f.y+1]),...(A.caps||[]).map(f=>['cap',f,f.x,f.y-4,f.x+14,f.y+12]),...(A.fox||[]).map(f=>['fox',f,f.x,f.y,f.x+14,f.y+12])];
      L.forEach(([k,f,x0,y0,x1,y1])=>{const foot=k==='flame'?f.y+1:y1;
        const prop=A.trees.filter(t=>t.prop&&t.b[0]<=x0+3&&t.b[2]>=x1-3&&t.b[1]<=y1&&t.b[3]>=y0).sort((a,b)=>Math.abs(a.y-f.by)-Math.abs(b.y-f.by))[0];
        let bad=0,lo=99,hi=-99;for(let x=Math.round(x0)-5;x<=x1+5;x+=2)for(let y=Math.round(foot)-1;y<=Math.round(foot)+44;y++){if(blocked(x,y))continue;
          const over=!(y>f.by);                       // the flame is drawn over him
          const bodyOver=prop?y>prop.y:true;           // his body is drawn over the thing that burns
          if(over&&bodyOver&&y-30<y1){bad++;lo=Math.min(lo,y-foot);hi=Math.max(hi,y-foot)}}
        out.push([z,k,f.k||'?',prop?'sorted@'+(prop.y-f.by):'ground',f.by-foot,bad,lo,hi,(f.x/T).toFixed(1)+','+(f.y/T).toFixed(1)])})}
      return out}""")
    g=collections.OrderedDict()
    for z,k,kind,own,d,bad,lo,hi,at in r: q=g.setdefault((k,kind,own,d),[0,0,99,-99,[]]); q[0]+=1; q[1]+=bad>0; q[2]=min(q[2],lo); q[3]=max(q[3],hi); q[4].append(z+' '+at)
    print('total',len(r),'wrong at some spot',sum(x[5]>0 for x in r))
    for a,q in g.items(): print('%-5s %-16s %-12s line is foot%+d | %d of %d wrong, feet %s..%s below the flame | %s'%(*a,q[1],q[0],q[2] if q[1] else '-',q[3] if q[1] else '-',', '.join(q[4][:3])))
    await b.close()
asyncio.run(main())
