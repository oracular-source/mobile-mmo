"""Animated review clips of a character look (character lane, owner Nov 28: reviews are animated, not still sheets).
Renders the real game pictures (stand, walk, attack; the Bard: calm, fight, strum) on plain grass, enlarged, as frames.
Run from anywhere: python3 tools/review_clips.py  -> /tmp/hands/anim.json (edit the S list for the states to show)."""
import asyncio,base64,json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
# state: (class, label, offhand id, weapon look or None, mode)  mode: 'plain' or 'bard'
S=[('warrior','no shield','',2),('warrior','Dented Shield','ishield',2),('warrior','Tower of the Vigil (blue)','towervigil',2),
   ('paladin','no shield','',2),('paladin','Dented Shield','ishield',2),('paladin','Tower of the Vigil (blue)','towervigil',2),
   ('shadowknight','no shield','',2),('shadowknight','Dented Shield','ishield',2),('shadowknight','Tower of the Vigil (blue)','towervigil',2),
   ('rogue','no off-hand','',2),('rogue','Parrying Dagger','pdagger',2),
   ('ranger','no quiver','',2),('ranger',"Fletcher's Quiver",'quiver',2),
   ('bard','no lute: whistles','',2),('bard','Old Lute: calm, fight, new song','lute',2)]
JS='''([lab,oid,look])=>{const cw=CLASS_WEAPON[CLS];if(cw&&look)inv.equip.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===cw[0]&&ITEMS[k].look===look);else delete inv.equip.weapon; // look 0 = no weapon
 if(oid)inv.equip.offhand=oid;else delete inv.equip.offhand;
 const W=44,H=34,out=[],base=PLAYER15[CLS].s[0].length>>1;
 const shot=(im,ax,dur)=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
   g.fillStyle='#55704a';g.fillRect(0,0,W,H);g.fillStyle='rgba(0,0,0,0.28)';g.fillRect(14,H-5,12,2);
   g.drawImage(im.c,Math.round(18-ax),H-4-(im.h-(im.by||0)));out.push([c.toDataURL(),dur])};
 const pic=fight=>{player.fightT=fight?time:null;player.strumT=0;return playerImg()};
 const stand=im=>shot(im,base+(im.pad||0),0),walk=im=>{[im,im.steps[0],im,im.steps[1],im,im.steps[0],im,im.steps[1]].forEach(f=>shot(f,base+(f.pad||im.pad||0),150))};
 const atk=im=>{const k=im.poses.skill?'skill':'main',P=im.poses[k];for(let r=0;r<2;r++){shot(P[0].im,P[0].ax,180);shot(P[1].im,P[1].ax,320);shot(im,base+(im.pad||0),250)}};
 let im=pic(false);shot(im,base+(im.pad||0),600);walk(im);
 if(CLS==='bard'&&oid){const F=pic(true);shot(F,base+(F.pad||0),400);atk(F);
   im=pic(false);const s=im.poses.strum;shot(s[0].im,s[0].ax,250);shot(s[1].im,s[1].ax,150);shot(s[0].im,s[0].ax,250);shot(s[1].im,s[1].ax,200);
   shot(F.poses.main[0].im,F.poses.main[0].ax,180);shot(F.poses.main[1].im,F.poses.main[1].ax,320);shot(F,base+(F.pad||0),700);shot(im,base+(im.pad||0),700)}
 else atk(im);
 return out}'''
import sys
if len(sys.argv)>1 and sys.argv[1]=='unarmed':   # mace pummels, then every class with no weapon and no off-hand
  S=[('cleric','mace: pummel','',2),('paladin','mace: pummel','',2)]+[(c,'no weapon','',0) for c in
    ['warrior','paladin','shadowknight','rogue','ranger','monk','bard','druid','necro','cleric','enchanter','wizard','magician','shaman']]
async def main():
  res=[]
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    cur=None
    for cls,lab,oid,look in S:
      if cls!=cur:
        await pg.goto('file://'+ROOT+'/index.html?debug');await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",cls)
        await pg.goto('file://'+ROOT+'/index.html?debug');await pg.wait_for_timeout(1200);cur=cls
      fr=await pg.evaluate(JS,[lab,oid,look]);res.append((cls,lab,fr))
    print('errors',errs);await b.close()
  json.dump(res,open('/tmp/hands/anim.json','w'))
asyncio.run(main())
