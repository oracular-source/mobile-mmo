"""Works out every enemy's stopping distance (reach) and attack lunge from its real pictures (Art lane, Nov 28).
Run from the repo root: python3 tools/mob_reach.py   (rewrites reach: and lunge: in js/data/mobs.js; needs Playwright + Chrome)
reach: front + BODY + 1 + GAP, so at rest there are GAP empty pixels between the enemy's nose/weapon and your body
  (front = rightmost opaque pixel of its standing picture minus (w>>1); BODY = 5, how far your 15-px body reaches out
  from its middle at its widest on the side facing the enemy (outline included; most rows are 4)).
lunge: how many pixels the attack frames slide forward so the hit frame lands BITE px onto your body:
  max(0, reach - BODY - 1 + BITE - hitFront). Drawn only (js/anim.js poseLunge); rules never see it."""
import asyncio,os,re,sys
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BODY=5;GAP=3;BITE=3
# Swinging things past the standing picture's front (owner, Dec 20, question 34): the chanter's censer hangs ~4 px further out
# while he idles, so he stops 4 px further off you.
EXTRA={'chanter':4}
JS='''()=>{const op=cv=>{const x=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let r=-1;
   for(let y=0;y<cv.height;y++)for(let i=0;i<cv.width;i++)if(x[(y*cv.width+i)*4+3]>0&&i>r)r=i;return r};
 const o={};for(const k of Object.keys(TYPES)){const im=IMG[TYPES[k].img];if(!im)continue;const P=MOB_POSE_IMG[TYPES[k].img];
   o[k]={front:op(im.c)-(im.w>>1),hit:P&&P.hit?op(P.hit.im.c)-P.hit.ax:null,w:im.w}}return o}'''
async def probe():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'))
    pg=await b.new_page();await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.wait_for_timeout(1500)
    r=await pg.evaluate(JS);await b.close();return r
def main():
  R=asyncio.run(probe());P=os.path.join(ROOT,'js/data/mobs.js');src=open(P).read()
  for k,e in R.items():
    reach=e['front']+BODY+1+GAP+EXTRA.get(k,0)
    hitF=e['hit'] if e['hit'] is not None else e['front']   # no drawn frames: the generic lunge (mobAnim) uses the same number
    lunge=max(0,reach-BODY-1+BITE-hitF)
    m=re.search(r"^(  %s:\{name:'[^']*',img:'[^']*',)((?:reach:\d+,)?(?:lunge:\d+,)?)"%re.escape(k),src,re.M)
    if not m:print('skip',k);continue
    src=src[:m.end(1)]+f'reach:{reach},'+(f'lunge:{lunge},' if lunge else '')+src[m.end():]
    print(f'{k:11} front {e["front"]:2} hit {str(e["hit"]):4} reach {reach:2} lunge {lunge}')
  open(P,'w').write(src)
if __name__=='__main__':main()  # importing this file (e.g. for probe()) must not rewrite mobs.js
