"""Captures every class's real game pictures (stand, two walk steps, attack wind-up and strike) with no off-hand item,
in rags and in Zone 1 blue gear, for the slot-looks draft (character lane, owner Nov 28: design looks for every off hand
and every visible slot). Run from anywhere: python3 tools/slot_looks_capture.py -> /tmp/od/frames.json"""
import asyncio,json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
ORDER=['warrior','paladin','shadowknight','cleric','rogue','ranger','bard','shaman','monk','wizard','necro','druid','enchanter','magician']
JS='''()=>{const cw=CLASS_WEAPON[CLS];const wid=cw?Object.keys(ITEMS).find(k=>ITEMS[k].wt===cw[0]&&ITEMS[k].look===2):'';
 const P=PLAYER15[CLS],off=P&&P.n?'n':'',res={};
 for(const [name,lk] of [['rags',null],['blue',{chest:1,head:1}]]){
  const im=mkRags(CLS,wid||'',lk,off),fr=[],url=c=>c.toDataURL();
  const ax=im.ax+(im.pad||0);
  fr.push(['s',url(im.c),ax,im.h,im.by||0]);
  im.steps.forEach((f,i)=>fr.push(['w'+i,url(f.c),ax,f.h,f.by||0]));
  const k=im.poses.skill?'skill':(im.poses.main?'main':Object.keys(im.poses)[0]);
  if(k)im.poses[k].forEach((p,i)=>fr.push(['p'+i,url(p.im.c),p.ax,p.im.h,p.im.by||0]));
  res[name]=fr}
 if(CLS==='bard'){const im=mkRags(CLS,wid||'',null,'L'),ax=im.ax+(im.pad||0);res.lute=[['s',im.c.toDataURL(),ax,im.h,im.by||0]].concat(im.steps.map((f,i)=>['w'+i,f.c.toDataURL(),ax,f.h,f.by||0]));
  const n=mkRags(CLS,wid||'',null,'');res.nolute=[['s',n.c.toDataURL(),0,n.h,0]]}
 return res}'''
async def main():
  out={}
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    for cls in ORDER:
      await pg.goto('file://'+ROOT+'/index.html?debug');await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",cls)
      await pg.goto('file://'+ROOT+'/index.html?debug');await pg.wait_for_timeout(900)
      out[cls]=await pg.evaluate(JS)
    print('errors',errs);await b.close()
  os.makedirs('/tmp/od',exist_ok=True);json.dump(out,open('/tmp/od/frames.json','w'))
asyncio.run(main())
