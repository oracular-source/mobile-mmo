"""The Drowned Prior swings his lantern at you (Art lane, Nov 29; owner: "make the Drowned Prior swing the lantern at you";
then "it doesn't read: the lantern turns upside down as it swings, and its light should be a natural warm flame colour").
His regular attack (MOB_POSES.prior) is drawn from his standing picture, an underarm swing on the lantern's chain, like
swinging a censer or a hand lantern at someone:
  wind  - arm drawn back low, the lantern swung back behind his hand on its chain
  smear - arm sweeping forward, the lantern swinging up under it, a faint 1-px trail along the arc it came from
  hit   - arm thrust out in front, the lantern flung out level on its chain, onto you (front 20 px: lands on you, reach 21)
  rec   - arm lowering, the lantern swinging back down to hang
How it's drawn:
  - Body: his standing picture with the lantern arm, hand, chain and lantern taken out; the robe's right edge gets its
    outline (column 20).
  - The lantern (rows 18-24, columns 20-24 of the standing picture) is copied pixel for pixel and only moved, never turned:
    it always hangs upright from the end of its chain (cap on top, point at the bottom), whatever angle the chain swings to.
  - The chain is one clean 1-px silver line from the hand to the middle of the lantern's cap (where it hangs from).
  - The sleeve is a 2-px robe-coloured line from the shoulder to the wrist with a black outline, drawn over the robe (his
    near arm), then the pale cuff and the 2x2 hand last, so the hand always closes on the chain.
  - No glow on the swing (physical hit); the trail is single dim pixels along the chain end's path, behind it only.
  - The lantern's flame is warm (Nov 29): in every picture of him (standing, walking, his cast, sinking and coming back,
    this swing), the glass pixels between the lantern's brass sides are a small flame: yellow tip, pale gold core, orange
    at the wick (they were the ghostly mint and white). His light pool is warm and flickers like a fire (js/render.js).
The lantern must stay whole and identical in every frame: the script checks that and stops if anything covers it.
Run from the repo root: python3 tools/prior_swing.py   (warms the flame in MONASTERY_SPR.prior/priorstep, MOB_CASTS.prior,
BOSS_FX prior_vanish/prior_return, and rewrites MOB_POSES.prior, in js/data/sprites.js; same result every run)"""
import json,math,re
P='js/data/sprites.js'
src=open(P).read()

# ---------- the warm flame ----------
GHOST={'#e4fff4','#8fd0b4'}       # the old cold glass colours
BRASS='#4c4a42'                    # the lantern's brass sides
FLAME=('#ffd070','#fff0b0','#ff9a3c')   # tip, core, wick
def warm(rows,pal):
  """Recolour the lantern's glass in one picture: ghost-coloured pixels with the brass beside them become a flame, by
  where they sit in their column of glass (top = tip, bottom = wick, between = core). Adds letters to pal as needed.
  Returns the new rows (unchanged if there's no cold glass, so it is safe to run again)."""
  g=[list(r) for r in rows];H=len(g);Wd=max(len(r) for r in g)
  at=lambda r,c:pal.get(g[r][c]) if 0<=r<H and 0<=c<len(g[r]) and g[r][c]!='.' else None
  glass={(r,c) for r in range(H) for c in range(len(g[r])) if at(r,c) in GHOST and BRASS in (at(r,c-1),at(r,c+1),at(r-1,c),at(r+1,c))}
  if not glass:return rows
  def letter(hexv):
    for k,v in pal.items():
      if v==hexv:return k
    free=next(ch for ch in 'yYzZ0123456789!$%&*+=?@^~' if ch not in pal);pal[free]=hexv;return free
  for r,c in glass:
    up=(r-1,c) in glass;dn=(r+1,c) in glass
    g[r][c]=letter(FLAME[0] if dn and not up else FLAME[2] if up and not dn else FLAME[1])
  return [''.join(x) for x in g]

def obj(name):
  i=src.index('const %s='%name);j=src.index('\n',i);return json.loads(src[i+len('const %s='%name):j].rstrip().rstrip(';'))
MS=obj('MONASTERY_SPR');MPAL=obj('MONASTERY_PAL')
for k in ('prior','priorstep'):MS[k]=warm(MS[k],MPAL['prior'])
IDLE=MS['prior'];IPAL=MPAL['prior']
m=re.search(r'^const MOB_POSES=(.*);\s*$',src,re.M);MP=json.loads(m.group(1));PAL=MP['prior']['pal']
for v in IPAL.values():            # the pose palette carries every standing colour (the flame's too)
  if v not in PAL.values():PAL[next(ch for ch in 'yYzZ0123456789' if ch not in PAL)]=v
TO={k:next(p for p,h in PAL.items() if h==v) for k,v in IPAL.items()}   # standing letters -> pose letters
H=len(IDLE);W=len(IDLE[0]);AX=W>>1
# the lantern block, exactly as in the standing picture (row 0 = its cap)
LANT={(r-18,c-20):TO[IDLE[r][c]] for r in range(18,25) for c in range(20,25) if IDLE[r][c]!='.' and not (r>=23 and c==20)}
TOP=(-1,2)        # where it hangs from: just above the middle of its cap, in block coordinates
SHOULDER=(12,18)
def body():
  g={}
  for r in range(H):
    for c in range(W):
      ch=IDLE[r][c]
      if ch=='.' or (r>=12 and c>=21) or (r==11 and c>20):continue
      g[(r,c)]=TO[ch]
  for r in range(12,27):g[(r,20)]='k'          # the robe's right edge, where the arm used to hang
  g[(14,19)]=TO['h']                            # the old cuff pixel becomes robe
  return g
def line(a,b):
  (r0,c0),(r1,c1)=a,b;out=[];dr,dc=abs(r1-r0),abs(c1-c0);sr=1 if r1>r0 else -1;sc=1 if c1>c0 else -1;err=dc-dr;r,c=r0,c0
  while True:
    out.append((r,c))
    if (r,c)==(r1,c1):break
    e2=2*err
    if e2>-dr:err-=dr;c+=sc
    if e2<dc:err+=dc;r+=sr
  return out
def frame(hand,ang,dist,trail=None):
  """hand: top-left of the 2x2 hand; ang/dist: where the chain's end sits from the hand's middle (0 = hanging straight
  down, 90 = straight out in front, negative = back behind the hand); the lantern hangs upright from that end.
  trail: (from_angle, to_angle) the chain's end travelled along, drawn as dim single pixels behind it."""
  g={};hr,hc=hand;mid=(hr+0.5,hc+0.5);a=math.radians(ang)
  er=round(mid[0]+dist*math.cos(a));ec=round(mid[1]+dist*math.sin(a))   # the chain's end
  lan={(er-TOP[0]+r,ec-TOP[1]+c):ch for (r,c),ch in LANT.items()}      # hung upright from it
  HAND={(hr,hc),(hr,hc+1),(hr+1,hc),(hr+1,hc+1)}
  start=min(HAND,key=lambda q:(q[0]-er)**2+(q[1]-ec)**2)   # the hand pixel nearest the chain's end
  ch=[p for p in line(start,(er,ec)) if p not in HAND and p not in lan]
  B=body()
  for p,v in B.items():g[p]=v
  for p in ch:g[p]='o'
  for p,v in lan.items():g[p]=v
  # the sleeve: shoulder to wrist, 2 px thick, outlined, over the robe
  wrist=(hr,hc-1)
  arm=set();steep=abs(wrist[0]-SHOULDER[0])>abs(wrist[1]-SHOULDER[1])
  two=(lambda r,c:((r,c),(r,c+1))) if steep else (lambda r,c:((r,c),(r+1,c)))
  for r,c in line(SHOULDER,wrist):arm|=set(two(r,c))
  for r,c in arm:
    for d in ((1,0),(-1,0),(0,1),(0,-1)):
      q=(r+d[0],c+d[1])
      if q not in arm and q not in lan and q not in ch:g[q]='k'
  for r,c in line(SHOULDER,wrist):a_,b_=two(r,c);g[a_]='f';g[b_]='c'
  g[(hr,hc-1)]='t';g[(hr+1,hc-1)]='t'           # pale cuff
  for p,v in zip(((hr,hc),(hr,hc+1),(hr+1,hc),(hr+1,hc+1)),'qnnq'):g[p]=v   # the hand closes on the chain
  for r,c in ((hr-1,hc),(hr-1,hc+1),(hr+2,hc),(hr+2,hc+1),(hr,hc+2),(hr+1,hc+2)):
    if (r,c) not in g:g[(r,c)]='k'
  if trail:                                     # dim pixels on the arc the lantern's middle came along, on open ground only
    a0,a1=trail;n=14
    for i in range(n+1):
      t=math.radians(a0+(a1-a0)*i/n);p=(round(mid[0]+dist*math.cos(t))+3,round(mid[1]+dist*math.sin(t)))   # +3: the lantern's middle
      if p not in g and all(abs(p[0]-q[0])+abs(p[1]-q[1])>1 for q in lan):g[p]='i'
  for p,v in lan.items():assert g[p]==v,('lantern covered at',p)
  r0=min(r for r,c in g);c0=min(c for r,c in g);assert c0>=0
  r1=max(H-1,max(r for r,c in g));c1=max(c for r,c in g)
  rows=[''.join(g.get((r,c),'.') for c in range(0,c1+1)) for r in range(r0,r1+1)]
  return {'rows':rows,'ax':AX,'by':r1-(H-1)}   # a lantern below his hem grows the frame down; by keeps his feet in place
pose={'t':[0.38,0.07,0.17,0.16],'pal':PAL,
  'wind':frame((14,14),-60,5),                  # arm drawn back low, lantern swung back behind the hand
  'smear':frame((13,21),40,5,trail=(-40,30)),   # arm sweeping forward, lantern swinging up under it, trail where it came from
  'hit':frame((11,23),95,5),                    # arm thrust out, lantern flung out level onto you
  'rec':frame((14,22),35,5)}                    # arm lowering, lantern swinging back down to hang
if __name__=='__main__':
  MP['prior']=pose
  out=src[:m.start(1)]+json.dumps(MP,separators=(',',':'))+src[m.end(1):]
  def put(out,name,val,sep):
    i=out.index('const %s='%name);j=out.index('\n',i);tail=';' if out[i:j].rstrip().endswith(';') else ''
    return out[:i]+'const %s='%name+json.dumps(val,separators=sep)+tail+out[j:]
  out=put(out,'MONASTERY_SPR',MS,(', ',':'));out=put(out,'MONASTERY_PAL',MPAL,(', ',':'))
  # his cast and his sinking/coming back carry the lantern too
  mc=re.search(r'^const MOB_CASTS=(.*);\s*$',out,re.M);MC=json.loads(mc.group(1))
  for C in MC['prior'].values():
    for f in C['h']+C['r']:f['rows']=warm(f['rows'],C['pal'])
  out=out[:mc.start(1)]+json.dumps(MC,separators=(',',':'))+out[mc.end(1):]
  mb=re.search(r'^const BOSS_FX=(.*);\s*$',out,re.M);BF=json.loads(mb.group(1))
  for k in ('prior_vanish','prior_return'):
    D=BF['deaths'][k]
    for f in D['f']:f['rows']=warm(f['rows'],D['pal'])
  out=out[:mb.start(1)]+json.dumps(BF,separators=(',',':'))+out[mb.end(1):]
  open(P,'w').write(out)
  for k in ('wind','smear','hit','rec'):
    f=pose[k];print(k,'front',max(len(r.rstrip('.')) for r in f['rows'])-1-f['ax'],'by',f['by']);print('\n'.join(f['rows']))
