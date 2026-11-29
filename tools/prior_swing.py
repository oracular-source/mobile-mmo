"""The Drowned Prior swings his lantern at you (Art lane, Nov 29; owner: "make the Drowned Prior swing the lantern at you").
His regular attack (MOB_POSES.prior) is drawn from his standing picture, an overhead swing on the lantern's chain:
  wind  - arm raised up and back, the lantern swung up behind his head on its chain (the frame grows upward)
  smear - arm coming forward, the lantern coming over the top and down toward you, a faint 1-px trail behind it
  hit   - arm out in front, the lantern at full reach on you (front 19 px: lands on you with no lunge, reach stays 21)
  rec   - arm lowering, the lantern swinging back down to hang at his side
How it's drawn:
  - Body: his standing picture with the lantern arm, hand, chain and lantern taken out; the robe's right edge gets its
    outline (column 20).
  - The lantern (rows 18-24, columns 20-24 of the standing picture) is copied pixel for pixel and only moved; its flame
    and glass stay as they are. Its centre sits at a set distance from the hand, at an angle per frame (0 = hanging
    straight down, 90 = straight out in front, 180 = straight up).
  - The chain is one clean 1-px silver line from the hand to the lantern's edge, pointing at its centre.
  - The sleeve is a 2-px dark line from the shoulder to the wrist with a black outline, drawn over the robe (it is his
    near arm), then the pale cuff and the 2x2 hand last, so the hand always closes on the chain.
  - No glow on the swing (physical hit); the trail is single dim pixels along the lantern's path, behind it only.
The lantern must stay whole and identical in every frame: the script checks that and stops if anything covers it.
Run from the repo root: python3 tools/prior_swing.py   (rewrites MOB_POSES.prior in js/data/sprites.js; same result every run)"""
import json,math,re
P='js/data/sprites.js'
src=open(P).read()
def obj(name):
  i=src.index('const %s='%name);j=src.index('\n',i);return json.loads(src[i+len('const %s='%name):j].rstrip().rstrip(';'))
IDLE=obj('MONASTERY_SPR')['prior'];IPAL=obj('MONASTERY_PAL')['prior']
m=re.search(r'^const MOB_POSES=(.*);\s*$',src,re.M);MP=json.loads(m.group(1));PAL=MP['prior']['pal']
TO={k:next(p for p,h in PAL.items() if h==v) for k,v in IPAL.items() if v in PAL.values()}   # standing letters -> pose letters
H=len(IDLE);W=len(IDLE[0]);AX=W>>1
# the lantern block, exactly as in the standing picture
LANT={(r-18,c-20):TO[IDLE[r][c]] for r in range(18,25) for c in range(20,25) if IDLE[r][c]!='.' and not (r>=23 and c==20)}
LC=(3,2)          # its centre (glass), in block coordinates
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
  """hand: top-left of the 2x2 hand; ang/dist: where the lantern's centre sits from the hand's middle;
  trail: (from_angle, to_angle) the lantern's centre travelled along, drawn as dim single pixels behind it."""
  g={};hr,hc=hand;mid=(hr+0.5,hc+0.5);a=math.radians(ang)
  cr=round(mid[0]+dist*math.cos(a));cc=round(mid[1]+dist*math.sin(a))
  lan={(cr-LC[0]+r,cc-LC[1]+c):ch for (r,c),ch in LANT.items()}
  if trail:                                     # dim pixels on the arc the lantern's centre came along
    a0,a1=trail;n=14
    for i in range(n+1):
      t=math.radians(a0+(a1-a0)*i/n);p=(round(mid[0]+dist*math.cos(t)),round(mid[1]+dist*math.sin(t)))
      if all(abs(p[0]-q[0])+abs(p[1]-q[1])>2 for q in lan):g[p]='i'
  # the chain: from the hand toward the lantern's centre, up to the lantern's edge
  ch=[];HAND={(hr,hc),(hr,hc+1),(hr+1,hc),(hr+1,hc+1)}
  start=min(HAND,key=lambda q:(q[0]-cr)**2+(q[1]-cc)**2)   # the hand pixel nearest the lantern
  for p in line(start,(cr,cc)):
    if p in lan:break
    if p not in HAND:ch.append(p)
  B=body()
  for p,v in B.items():g[p]=v
  for p in ch:g[p]='o'
  for p,v in lan.items():g[p]=v
  # the sleeve: shoulder to wrist, 2 px thick, outlined, over the robe
  wrist=(hr,hc-1)
  arm=set();steep=abs(wrist[0]-SHOULDER[0])>abs(wrist[1]-SHOULDER[1])
  two=(lambda r,c:((r,c),(r,c+1))) if steep else (lambda r,c:((r,c),(r+1,c)))   # 2 px thick across the arm
  for r,c in line(SHOULDER,wrist):arm|=set(two(r,c))
  for r,c in arm:
    for d in ((1,0),(-1,0),(0,1),(0,-1)):
      q=(r+d[0],c+d[1])
      if q not in arm and q not in lan and q not in ch:g[q]='k'
  for r,c in line(SHOULDER,wrist):a,b=two(r,c);g[a]='f';g[b]='c'   # robe-coloured sleeve, one edge in shadow
  g[(hr,hc-1)]='t';g[(hr+1,hc-1)]='t'           # pale cuff
  for p,v in zip(((hr,hc),(hr,hc+1),(hr+1,hc),(hr+1,hc+1)),'qnnq'):g[p]=v   # the hand closes on the chain
  for r,c in ((hr-1,hc),(hr-1,hc+1),(hr+2,hc),(hr+2,hc+1),(hr,hc+2),(hr+1,hc+2)):   # hand outline where it's open
    if (r,c) not in g:g[(r,c)]='k'
  for p,v in lan.items():assert g[p]==v,('lantern covered at',p)
  r0=min(r for r,c in g);c0=min(c for r,c in g);assert c0>=0
  r1=H-1;c1=max(c for r,c in g)
  rows=[''.join(g.get((r,c),'.') for c in range(0,c1+1)) for r in range(r0,r1+1)]
  return {'rows':rows,'ax':AX,'by':0}
pose={'t':[0.38,0.07,0.17,0.16],'pal':PAL,
  'wind':frame((0,18),-125,7),                  # arm up and back, lantern swung up behind his head
  'smear':frame((7,22),125,6,trail=(230,150)),  # arm coming forward, lantern over the top toward you
  'hit':frame((12,23),92,6),                    # arm out, lantern at full reach on you
  'rec':frame((14,21),35,6)}                    # arm lowering, lantern swinging back down to his side
if __name__=='__main__':
  MP['prior']=pose
  out=src[:m.start(1)]+json.dumps(MP,separators=(',',':'))+src[m.end(1):]
  open(P,'w').write(out)
  for k in ('wind','smear','hit','rec'):
    f=pose[k];print(k,'front',len(f['rows'][0].rstrip('.'))-1-f['ax'] if False else max(len(r.rstrip('.')) for r in f['rows'])-1-f['ax']);print('\n'.join(f['rows']))
