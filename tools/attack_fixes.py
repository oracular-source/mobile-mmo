"""Owner's notes on the enemy attacks (Art lane, Nov 28): one blade per frame, a bite that reads, a body that moves as one
piece, and a lantern that stays in the hand. Rewrites only its own entries in js/data/sprites.js, so it can be re-run
after a merge: MOB_POSES.skel (graveyard and crypt skeletons), MOB_POSES.boss1 (Skeleton King), MOB_POSES.greyfang
and ROUND_FX.rend.oldscar (the Prior's attack moved to tools/prior_swing.py). Every step is a fixed pixel edit or is drawn from the standing picture, so a
second run gives the same result.
  1. Skeletons and the Skeleton King: on the smear the swing trail forked past the blade's tip and ran on below it, so the
     sword looked doubled; the blade now runs out to a single tip and the trail only sits above it (where the sword came
     from). The hit frame had a pale motion line parallel to the blade (a ghost blade): gone. The King's wind-up arm was
     a 14-px straight bone line beside his skull, outlined like a blade: it is now a bent arm (elbow out) and his skull
     and shoulder are whole again.
  2. Greyfang: his wind-up was his standing picture one row lower for 0.16 s, so the bite came out of nowhere. Now (like
     Gnawbone's): wind-up 0.3 s, head drawn back and down with the jaws opening; smear: lunging with the jaws wide;
     hit: jaws snapped shut, head down onto you; recover. v0.241: the jaws gape around your head on the
     smear and the head comes down so they shut across your face (hit 5 px onto you). v0.243: the neck reaches 4 px
     further on the hit (3 on the smear) so the nose ends just past your far eye and the bite covers your whole head.
     v0.245 (owner: "the neck is too long ... he turns into a hot dog"): the neck stretches only 1-2 px; the whole wolf
     springs in instead (drawn 5/8 px further in on smear/hit), rearing up on straightened hind legs, nose on the same spot.
  3. Old Scar's rend (every third bite): frames 3-5 slid his back half up and down against his front half, so he looked
     split in two. Now the whole body tugs back and forth as one piece (the clamped bite picture moved whole), with the
     blood drops kept.
  4. The Drowned Prior: moved to tools/prior_swing.py (Nov 29), which redraws his whole lantern swing.
Run from the repo root: python3 tools/attack_fixes.py"""
import json,re,sys
P='js/data/sprites.js'
src=open(P).read()
def grab_obj(name):
  m=re.search(r'^const %s=(.*);\s*$'%name,src,re.M);return m,json.loads(m.group(1))
mMP,MP=grab_obj('MOB_POSES');mRF,RF=grab_obj('ROUND_FX')
WOLF_SPR=None
def wolf_idle(k):
  i=src.index('const WOLF_SPR=');i=src.index('\n  '+k+':[',i);i=src.index('[',i);return json.loads(src[i:src.index(']',i)+1])
def undead_idle(k):
  i=src.index('const UNDEAD_SPR=');i=src.index('\n  '+k+':[',i);i=src.index('[',i);return json.loads(src[i:src.index(']',i)+1])

class G:
  "A frame as an editable grid that grows to the right when drawn past its edge."
  def __init__(s,rows):s.g=[list(r) for r in rows]
  @property
  def w(s):return len(s.g[0])
  def get(s,r,c):return s.g[r][c] if 0<=r<len(s.g) and 0<=c<s.w else '.'
  def set(s,r,c,ch):
    if r<0 or r>=len(s.g) or c<0:return
    while c>=s.w:
      for row in s.g:row.append('.')
    s.g[r][c]=ch
  def put(s,r,c,text):            # a run of pixels left to right
    for i,ch in enumerate(text):s.set(r,c+i,ch)
  def rows(s):    # trimmed on the right and at the bottom (frames stand on their bottom row)
    out=[''.join(r) for r in s.g]
    while out and not out[-1].strip('.'):out.pop()
    n=max(len(x.rstrip('.')) for x in out);return [x[:n].ljust(n,'.') for x in out]
def line(r0,c0,r1,c1):
  "Pixels of a straight line (Bresenham)."
  out=[];dr,dc=abs(r1-r0),abs(c1-c0);sr=1 if r1>r0 else -1;sc=1 if c1>c0 else -1;err=dc-dr;r,c=r0,c0
  while True:
    out.append((r,c))
    if r==r1 and c==c1:break
    e2=2*err
    if e2>-dr:err-=dr;c+=sc
    if e2<dc:err+=dc;r+=sr
  return out
def outline(g,cells,ch='k'):
  for r,c in cells:
    for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
      if g.get(r+dr,c+dc)=='.':g.set(r+dr,c+dc,ch)

# ---------- 1. one blade per frame (skeleton + Skeleton King) ----------
def fix_skel(E):
  s=G(E['smear']['rows'])
  s.put(10,23,'GGG')          # the trail comes down onto the blade's back (was a black block above the tip)
  s.put(11,23,'kkk');s.set(11,26,'.')   # blade's top edge runs on to the tip
  s.put(12,23,'GgG');s.set(12,26,'k')   # the blade itself, out to one tip (was cut short by a black bar)
  s.put(13,23,'kkk')          # bottom edge
  s.put(14,20,'.....')        # trail that ran on below the blade (read as a second sword)
  E['smear']['rows']=s.rows()
  h=G(E['hit']['rows'])
  for r,c in ((6,17),(7,18),(8,19),(9,20),(9,21),(10,22),(11,23),(12,24)):h.set(r,c,'.')   # the ghost blade
  E['hit']['rows']=h.rows()
def fix_king(E):
  s=G(E['smear']['rows'])
  s.put(14,33,'GGGG')         # trail meets the blade's back
  s.put(15,33,'kkkk');s.set(15,37,'.')
  s.put(16,33,'GgGl');s.set(16,37,'k')  # blade out to a single tip
  s.put(17,33,'kkkk')
  for r in (18,19):s.put(r,28,'.........')   # trail below the blade
  E['smear']['rows']=s.rows()
  h=G(E['hit']['rows'])
  for r in range(11,25):
    for c in range(24,h.w):
      if h.get(r,c)=='w':h.set(r,c,'.')                 # the ghost blade
  E['hit']['rows']=h.rows()
  # wind-up: whole skull and shoulder from his standing picture, then a bent arm up to the sword
  I=undead_idle('king');w=G(E['wind']['rows']);OFF=12   # wind row = standing row + 12
  for r in range(11,25):
    for c in range(13,w.w):
      if r>=12 or c>=15:w.set(r,c,'.') if not (r==11 and c in (17,18,19)) else None
  for ir in range(0,13):
    for c,ch in enumerate(I[ir]):
      if c>19 or (ir==12 and c>20):continue
      if ir in (10,11) and c>19:continue
      if ch!='.':w.set(ir+OFF,c,ch)
  w.set(OFF+12,20,'k')        # mantle edge
  arm=line(12,18,17,21)+line(17,21,22,19)
  for r,c in arm:w.set(r,c,'w')
  for r,c in ((16,21),(17,21)):w.set(r,c,'W')          # the elbow knob
  outline(w,arm+[(16,21)])
  E['wind']['rows']=w.rows()


# ---------- 2. Greyfang's bite reads (like Gnawbone's) ----------
# The shut jaw of his hit frame (rows 7-9).
GF_SHUT={7:"...k.kAadddddddddddddAAAAAAaaaaaawwwwwwkk",8:"..kAkAaaaddddddddddaAAAAAAAAaadaaaaakk...",
  9:".kAAAaaaaSaaaaaaaaaaAAAAAAAAaaadddkk....."}
def move(rows,cmin,rmax,dr,dc):
  "Move every pixel right of column cmin and above row rmax by (dr,dc), whole (the head turning as one piece)."
  g=G(rows);cells=[(r,c,g.get(r,c)) for r in range(0,rmax+1) for c in range(cmin,g.w) if g.get(r,c)!='.']
  for r,c,_ in cells:g.set(r,c,'.')
  for r,c,ch in cells:g.set(r+dr,c+dc,ch)
  return [''.join(x) for x in g.g]
def jaw_open(rows,c0=32,c1=38,r0=9):
  "Drop the lower jaw one more pixel: everything from row r0 down in the snout's columns moves down a row and the mouth row above it is repeated."
  g=[list(r) for r in rows]
  for r in range(len(g)-1,r0-1,-1):
    for c in range(c0,c1+1):g[r][c]=g[r-1][c] if r>r0 else g[r0-1][c]
  return [''.join(x) for x in g]
def stretch(rows,dc,cmin=24,rmax=13):
  "Stretch the neck: the head (columns cmin and right, rows up to rmax) moves dc to the right, whole; the gap is filled by repeating column cmin-1 (the neck's own pixels)."
  g=G(move(rows,cmin,rmax,0,dc))
  for c in range(cmin,cmin+dc):
    for r in range(0,rmax+1):g.set(r,c,g.get(r,cmin-1))
  return [''.join(x) for x in g.g]
def lean(rows,c0,c1,n,rmax=None):
  "Lean the front up: every column right of c0 moves up as one piece, 0 rows at c0 rising to n rows at c1 and beyond (a tilt, nothing scaled)."
  g=G(rows);H=len(g.g);out=G(['.'*g.w for _ in range(H)])
  for c in range(g.w):
    d=0 if c<=c0 else n if c>=c1 else round(n*(c-c0)/(c1-c0))
    for r in range(H):
      ch=g.get(r,c)
      if ch!='.' and (rmax is None or r<=rmax):out.set(r-d,c,ch)
      elif ch!='.':out.set(r,c,ch)
  return [''.join(x) for x in out.g]
def foreleg(rows,s,p,far=False):
  "A foreleg reaching forward and down from the shoulder s=(row,col) to the paw p: 2 px thick like his standing legs (near leg light 'a', far leg shade 'D'), black outline, the paw a pixel longer at the tip."
  g=G(rows);cells=set();pts=line(s[0],s[1],p[0],p[1]);pr,pc=p;ch='D' if far else 'a'
  for r,c in pts:
    for q in ((r,c),(r,c+1)):g.set(q[0],q[1],ch);cells.add(q)
  g.set(pr,pc+2,'D');cells.add((pr,pc+2))   # the paw's toes
  outline(g,list(cells))
  return [''.join(x) for x in g.g]
def gf_hind(I,push,rise=0):
  """Both hind legs planted (owner, Nov 29: the old galloping hind pair left him on one leg). His standing picture's
  hind pair (rows 14-20, columns 0-16: belly fringe, near leg light, far leg shaded), with the lower leg slanted back
  so the feet sit behind the hips and push: push=1 moves rows 17 and down 1 px back; push=2 also moves rows 18 and down
  a second pixel. The feet stay on the bottom row in every frame."""
  out=[]
  for i,r in enumerate(I[14:21]):
    r=r[:17];row=14+i;d=(1 if row>=17 else 0)+(1 if push>1 and row>=18 else 0)
    out.append((r[d:]+'.'*d) if d else r)
  return out[:3]+[out[2]]*rise+out[3:]   # rise: the thigh row repeated, the hind legs straighten and lift the body (v0.245)
def close_belly(rows,c0=14,c1=24,r0=11,r1=14):
  "Black outline under any belly fur left open where the front legs were taken out (between the hind legs and the forelegs)."
  g=G(rows)
  for c in range(c0,c1+1):
    for r in range(r0,r1+1):
      if g.get(r,c) not in '.k' and g.get(r+1,c)=='.':g.set(r+1,c,'k')
  return [''.join(x) for x in g.g]
# v0.245 (owner: "the neck is too long ... he just turns into a hot dog"): the neck barely stretches; the whole wolf
# springs in instead (FWD: px further in than v0.243's hips, a draw offset only), rearing up on the hips (LIFT) so his
# head meets yours without a long reach. FWD + STRETCH = v0.243's stretch, so the nose lands where it did.
def notch(rows,c0=17,c1=31):
  "Close one-pixel notches the lean leaves at its pivot (a gap with body left, right and above it gets the black outline)."
  g=G(rows)
  for r in range(1,len(g.g)):
    for c in range(c0,c1+1):
      if g.get(r,c)=='.' and '.' not in (g.get(r,c-1),g.get(r,c+1),g.get(r-1,c)):g.set(r,c,'k')
  return [''.join(x) for x in g.g]
SM_STRETCH,SM_LIFT,SM_FWD,SM_RISE=1,4,5,1          # smear: neck stretch, front lift, whole body forward, body up on straightened hind legs
HT_STRETCH,HT_LIFT,HT_DOWN,HT_FWD,HT_RISE=2,4,3,8,1    # hit: same, plus the head brought down onto your face
# The head starts where the stretched neck ends, so the muzzle dip and the head-down cut follow the stretch.
HT_NECK=24+HT_STRETCH;HT_DIP=(HT_NECK+9,HT_NECK+10,-1)   # head-down cut (column), muzzle dip (from col, full col, rows)
TOP=6   # blank rows added above every Greyfang attack frame, so the lifted front and head have room to rise
def top(rows,n=TOP):return ['.'*len(rows[0])]*n+rows
def untop(rows):
  "Drop blank rows at the top (frames stand on their bottom row, so this moves nothing on screen)."
  while rows and not rows[0].strip('.'):rows=rows[1:]
  return rows
def gf_frames():
  """Greyfang's bite. v0.240 (owner: "reads as a nose boop; he must get closer and bite the face/neck") brought him in front
  of you; v0.241 (owner, Nov 29: "spring in a little bit more and make sure his bite is going over your head ... it's got
  to bite your face"): the whole body springs 1 px further, the front rises higher on the hips (both hind feet planted),
  the neck stretches further, the jaws gape in a V on the smear (upper jaw up over your head, lower jaw at your chin) and
  snap shut on your face at the hit, the head coming down onto it from above."""
  I=wolf_idle('greyfang');W=len(I[0]);ax=W>>1;T=TOP
  pad=lambda rows,n=2:[r.ljust(W+n,'.') for r in rows]
  # wind-up: crouched (one leg row folded), head drawn back and down, jaws coming open
  wind=jaw_open(pad(I)+['.'*(W+2)])
  wind=move(wind,24,13,1,-2)
  wind=[list(r) for r in wind];wind[5][22]='A';wind[14][22]='k';wind=[''.join(r) for r in wind]   # neck seams left by the move
  wind=wind[:17]+wind[18:]          # fold a leg row: the body sinks a pixel
  wind=wind[:len(I)]
  # smear: springing in: hind legs planted and pushing (feet stay down), forelegs coming up, neck stretching, jaws gaping
  sm=top(jaw_open(jaw_open(pad(I[:14],12)+[r.ljust(W+12,'.') for r in gf_hind(I,1,SM_RISE)],r0=9),r0=10))
  sm=stretch(sm,SM_STRETCH,rmax=13+T)
  sm=foreleg(sm,(13+T,24),(18+T,28),far=True);sm=foreleg(sm,(14+T,21),(19+T,25))   # from the chest under the short neck
  sm=lean(sm,17,25,SM_LIFT)             # pivots at the hips, so the hind legs and feet never lift
  sm=notch(close_belly(sm,r0=11+T-SM_LIFT,r1=14+T))
  # hit: on you: neck at full stretch, front up on the hips, jaws snapped shut, the muzzle coming down onto your face
  ht=top(pad([GF_SHUT.get(i,r) for i,r in enumerate(I[:14])],14)+[r.ljust(W+14,'.') for r in gf_hind(I,2,HT_RISE)])
  ht=stretch(ht,HT_STRETCH,rmax=13+T)
  ht=foreleg(ht,(12+T,25),(17+T,30),far=True);ht=foreleg(ht,(13+T,22),(18+T,26))
  ht=lean(ht,17,HT_NECK,HT_LIFT)            # pivots at the hips: rear and hind feet stay down, the front rises
  ht=lean(ht,*HT_DIP,rmax=12+T)         # the muzzle tips down: the bite comes down over your head onto your face
  ht=move(ht,HT_NECK,12+T,HT_DOWN,0)   # the whole head comes down a pixel onto your face (moved whole, never squashed)
  ht=[list(r) for r in ht]
  n=HT_NECK
  for r,c,ch in ((2+T,n,'k'),(2+T,n+1,'k'),(3+T,n,'A'),(3+T,n+1,'A'),(4+T,n,'A')):ht[r][c]=ch   # neck seam left by bringing the head down
  ht=[''.join(r) for r in ht]
  ht=notch(close_belly(ht,r0=11+T-HT_LIFT,r1=14+T))
  rc=pad(I)
  f=lambda rows,a,by=0:{'rows':untop(G(rows).rows()),'ax':a,'by':by}
  # Where it lands: v0.229-v0.240 put the hit 3 px onto you (front 25); v0.237's 30 sat on top of you. v0.241 springs the
  # whole body a pixel further (hips 2 px ahead of standing on smear and hit) and stretches the neck further, so the shut
  # jaws reach over your face (hit front 28, about 5 px onto you: the near eye; mob_reach's lunge drops to 0).
  # v0.243 (owner: "his nose ends a little past your far eye, so he bites your whole head"): the neck alone reaches
  # 4 px further on the hit (HT_STRETCH 6->10) and 3 on the smear, so the hips, hind feet and anchors stay put.
  # v0.245: the neck gives most of that back and the whole wolf springs in instead (ax moved by FWD, a draw offset only).
  return {'wind':f(wind,ax+3),'smear':f(sm,ax-2-SM_FWD),'hit':f(ht,ax-2-HT_FWD),'rec':f(rc,ax-1)}
def fix_greyfang(E):
  E.update(gf_frames());E['t']=[0.3,0.08,0.18,0.14]   # Gnawbone's rhythm: a wind-up you can see, then the snap


# ---------- 3. Old Scar's rend moves as one piece ----------
def fix_rend(R):
  F=R['f'];base=F[1]['rows']        # the clamped bite: jaws shut on you
  drops={2:[(8,21,'e'),(9,20,'f')],3:[(8,22,'f'),(10,21,'e')],4:[(9,22,'e'),(11,23,'f')]}
  for i,ax in ((2,9),(3,7),(4,9)):  # tug back, ease in, tug back: the whole wolf, never half of him
    g=G(base)
    for r,c,ch in drops[i]:
      if g.get(r,c)=='.':g.set(r,c,ch)
    F[i]={'rows':g.rows(),'ax':ax,'by':0}


# ---------- 4. the Prior: moved ----------
# His lantern attack is now drawn whole from his standing picture by tools/prior_swing.py (Nov 29: an overhead swing on
# the chain, the sleeve drawn to the hand in every frame), so this tool leaves MOB_POSES.prior alone.

# ---------- main ----------
fix_skel(MP['skel']);fix_king(MP['boss1']);fix_rend(RF['rend']['oldscar'])   # Greyfang moved to tools/greyfang_bite.py (v0.268, legs down)
if __name__=='__main__':
  out=src
  out=out[:mMP.start(1)]+json.dumps(MP,separators=(',',':'))+out[mMP.end(1):]
  m=re.search(r'^const ROUND_FX=(.*);\s*$',out,re.M);out=out[:m.start(1)]+json.dumps(RF,separators=(',',':'))+out[m.end(1):]
  open(P,'w').write(out);print('wrote',P)
