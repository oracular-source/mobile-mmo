"""Grabs the Necromancer's real game pictures (best Zone 1 gear, idle and cast poses) and a skeleton for the app icon drafts.
Run from the repo root: python3 tools/icon/grab.py, then python3 tools/icon/make_icons.py (drafts land in tools/icon/out)."""
import asyncio,base64,json,os
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));OUT=os.path.join(ROOT,'tools/icon/src');os.makedirs(OUT,exist_ok=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page()
    await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("()=>{localStorage['ashfen-class']=JSON.stringify('necro')}")
    await pg.goto('file://'+ROOT+'/index.html?debug&film&level=15&area=crypt');await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play',timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1200)
    r=await pg.evaluate('''()=>{const out={};
      for(const [n,h] of [['prior','priorcowl'],['qg','qgcowl']]){inv.equip={weapon:'malstaff',chest:'malrobe',head:h};const im=playerImg();
        out.posekeys=Object.keys(im.poses||{});
        for(const k of Object.keys(im.poses||{})){const v=im.poses[k];const arr=Array.isArray(v)?v:[v];
          arr.forEach((s,i)=>{const c=s&&(s.c||s.im&&s.im.c);if(c&&c.toDataURL)out[n+'_'+k+i]=c.toDataURL()})}}
      const sk=G=__game;const m=__game.mobs.find(m=>m.type==='cskel');
      if(m){const im=m.im||IMG[m.def.spr||m.type];out.skelinfo=Object.keys(m).slice(0,40).join(',');}
      out.imgkeys=Object.keys(IMG).filter(k=>/skel|bone/i.test(k)).join(',');
      for(const k of Object.keys(IMG)){if(/skel/i.test(k)&&IMG[k]&&IMG[k].c&&IMG[k].c.toDataURL)out['mob_'+k]=IMG[k].c.toDataURL()}
      return out}''')
    print(r.get('posekeys'),r.get('imgkeys'))
    for k,v in r.items():
      if isinstance(v,str) and v.startswith('data:'):open(f'{OUT}/p_{k}.png','wb').write(base64.b64decode(v.split(',')[1]))
    await b.close()
asyncio.run(main())
