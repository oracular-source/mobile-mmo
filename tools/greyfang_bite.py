"""Greyfang's bite, legs down (Art lane, Nov 29, card B "Greyfang love pass").
Owner (v0.262 review): at the new enemy timing the bite looked too fast and the rear-up barely read; keep his legs down and
make it a bite at the head, timed so it reads (the Drowned Prior's long wind-up and Gnawbone's bite are the models).
Replaces the v0.241-v0.245 rear-up frames (tools/attack_fixes.py no longer touches Greyfang). Every frame is cut from his
standing picture, all four feet on the ground in every frame:
  wind   the coil: whole wolf drawn back 2 px and down a pixel (crouch), head pulled back and low, his usual snarl
  wind2  the tell (new, the last part of the wind-up): a pixel further back, jaws gaping wide, the hind legs bracing
  smear  the lunge: the whole wolf springs in low (feet sliding with him, hind legs pushing behind), jaws wide
  hit    the clamp: jaws snapped shut across your face, held a beat (neck 2 px longer, nose where v0.245's landed)
  rec    back to standing, a few px forward of his spot
Timing lives in js/anim.js (EATK_T.greyfang, plus GF_SLOW for the ?gfslow comparison take).
Run from the repo root: python3 tools/greyfang_bite.py   (rewrites MOB_POSES.greyfang in js/data/sprites.js)"""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import attack_fixes as AF   # helpers only (its own write happens only when run as a script)
from attack_fixes import G,move,jaw_open,stretch,wolf_idle,GF_SHUT,untop
P='js/data/sprites.js'

def legs(rows,c0,c1,d):
  "Slant one leg pair: its lower rows (17 and down) slide d px (row 17 by sign(d), 18 and down by d), so the feet push back (d<0) or reach forward (d>0) while the thighs stay under the body. Feet stay on the bottom row."
  g=[list(r) for r in rows];H=len(g)
  for r in range(17,H):
    k=(1 if d>0 else -1) if (r==17 and abs(d)>1) else d
    seg=g[r][c0:c1+1];new=['.']*len(seg)
    for i,ch in enumerate(seg):
      j=i+k
      if ch!='.' and 0<=j<len(seg):new[j]=ch
    g[r][c0:c1+1]=new
  return [''.join(r) for r in g]
def crouch(rows):
  "Fold one leg row (row 17): the body sinks a pixel, feet stay down."
  return rows[:17]+rows[18:]
def seam(rows,fixes):
  g=[list(r) for r in rows]
  for r,c,ch in fixes:g[r][c]=ch
  return [''.join(r) for r in g]

def frames():
  I=wolf_idle('greyfang');W=len(I[0]);ax=W>>1
  pad=lambda rows,n=3:[r.ljust(W+n,'.') for r in rows]
  # wind: the coil: head back 2 and down 1, his standing snarl, crouched
  wind=pad(I)+['.'*(W+3)]
  wind=move(wind,24,13,1,-2);wind=seam(wind,((5,22,'A'),(14,22,'k')))
  wind=crouch(wind)[:len(I)]
  # wind2: the tell: jaws gaping wide, hind feet braced back a pixel, still crouched
  w2=jaw_open(jaw_open(pad(I)+['.'*(W+3)]*2,r0=9),r0=10)
  w2=move(w2,24,13,1,-2);w2=seam(w2,((5,22,'A'),(14,22,'k')))
  w2=crouch(w2);w2=legs(w2,0,15,-1)
  # smear: the lunge: springs in low, neck 1 px longer, jaws still wide, hind legs pushing, forefeet reaching
  sm=jaw_open(jaw_open(pad(I)+['.'*(W+3)]*2,r0=9),r0=10)
  sm=stretch(sm,1);sm=legs(sm,0,15,-2);sm=legs(sm,17,29,1)
  # hit: the clamp: jaws shut across your face, neck 2 px longer, legs planted wide
  ht=pad([GF_SHUT.get(i,r) for i,r in enumerate(I)])
  ht=stretch(ht,2)
  ht=legs(ht,0,15,-2);ht=legs(ht,17,29,1)
  f=lambda rows,a:{'rows':untop(G(rows).rows()),'ax':a,'by':0}
  # Where he lands: the hit's nose ends about where v0.245's did (front +31 from his middle, ~4 px onto your face);
  # the whole wolf springs in 9 px on the hit, 5 on the smear (a draw offset only, rules never see it).
  return {'wind':f(wind,ax+2),'wind2':f(w2,ax+3),'smear':f(sm,ax-5),'hit':f(ht,ax-9),'rec':f(pad(I),ax-3)}

if __name__=='__main__':
  src=open(P).read();m=re.search(r'^const MOB_POSES=(.*);\s*$',src,re.M);MP=json.loads(m.group(1))
  MP['greyfang'].update(frames());MP['greyfang']['t']=[0.3,0.08,0.18,0.14]   # MOB_POSES t = the old timing (?eatkt=0)
  if '--print' in sys.argv:
    for k in ('wind','wind2','smear','hit','rec'):print(k,MP['greyfang'][k]['ax']);print('\n'.join(MP['greyfang'][k]['rows']))
  else:
    open(P,'w').write(src[:m.start(1)]+json.dumps(MP,separators=(',',':'))+src[m.end(1):]);print('wrote',P)
