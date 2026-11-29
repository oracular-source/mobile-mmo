"""Owner's notes on the enemy attacks (Art lane, Nov 28): one blade per frame, a bite that reads, a body that moves as one
piece, and a lantern that stays in the hand. Rewrites only its own entries in js/data/sprites.js, so it can be re-run
after a merge: MOB_POSES.skel (graveyard and crypt skeletons), MOB_POSES.boss1 (Skeleton King), MOB_POSES.greyfang,
MOB_POSES.prior and ROUND_FX.rend.oldscar. Every step is a fixed pixel edit or is drawn from the standing picture, so a
second run gives the same result.
  1. Skeletons and the Skeleton King: on the smear the swing trail forked past the blade's tip and ran on below it, so the
     sword looked doubled; the blade now runs out to a single tip and the trail only sits above it (where the sword came
     from). The hit frame had a pale motion line parallel to the blade (a ghost blade): gone. The King's wind-up arm was
     a 14-px straight bone line beside his skull, outlined like a blade: it is now a bent arm (elbow out) and his skull
     and shoulder are whole again.
  2. Greyfang: his wind-up was his standing picture one row lower for 0.16 s, so the bite came out of nowhere. Now (like
     Gnawbone's): wind-up 0.3 s, head drawn back and down with the jaws opening; smear: lunging with the jaws wide;
     hit: jaws snapped shut, head down onto you; recover.
  3. Old Scar's rend (every third bite): frames 3-5 slid his back half up and down against his front half, so he looked
     split in two. Now the whole body tugs back and forth as one piece (the clamped bite picture moved whole), with the
     blood drops kept.
  4. The Drowned Prior: his lantern hand floated off his robe on the smear, hit and recover frames (no arm), so it read
     as thrown. A sleeve now runs from his shoulder to the hand in every frame, and the robe's right edge has its outline.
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
# The stretched running legs of his approved smear/hit frames (rows 14-20), and the shut jaw of his hit frame (rows 7-9).
GF_LEGS=[".kakkdkdkdkdkdkdddkdk.k.kk...............","..k..k.kaakDDk.kkkkaak.kDDk..............",
  "......kaak.kDDk..kaak...DDk..............",".....kaak...kDDk.kaak...DDk..............",
  ".....kaak...kDDkkaak....DDk..............",".....kaaak...kDDDkaaak..DDDk.............",
  "......kkk.....kkk.kkk...kkk.............."]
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
def gf_frames():
  I=wolf_idle('greyfang');W=len(I[0]);ax=W>>1
  pad=lambda rows:[r.ljust(W+2,'.') for r in rows]
  # wind-up: crouched (one leg row folded), head drawn back and down, jaws coming open
  wind=jaw_open(pad(I)+['.'*(W+2)])
  wind=move(wind,24,13,1,-2)
  wind=[list(r) for r in wind];wind[5][22]='A';wind[14][22]='k';wind=[''.join(r) for r in wind]   # neck seams left by the move
  wind=wind[:17]+wind[18:]          # fold a leg row: the body sinks a pixel
  wind=wind[:len(I)]
  # smear: springing in, jaws wide
  sm=jaw_open(pad(I[:14])+[r.ljust(W+2,'.') for r in GF_LEGS],r0=9)
  # hit: jaws snapped shut, the head driven down onto you
  ht=pad([GF_SHUT.get(i,r) for i,r in enumerate(I[:14])]+GF_LEGS)
  # (the shut jaw at his standing head height: the forward lunge carries it onto you)
  rc=pad(I)
  f=lambda rows,a:{'rows':G(rows).rows(),'ax':a,'by':0}
  return {'wind':f(wind,ax+3),'smear':f(sm,ax-4),'hit':f(ht,ax-5),'rec':f(rc,ax-1)}
def fix_greyfang(E):
  E.update(gf_frames());E['t']=[0.3,0.07,0.16,0.13]   # Gnawbone's rhythm: a wind-up you can see, then the snap


# ---------- 3. Old Scar's rend moves as one piece ----------
def fix_rend(R):
  F=R['f'];base=F[1]['rows']        # the clamped bite: jaws shut on you
  drops={2:[(8,21,'e'),(9,20,'f')],3:[(8,22,'f'),(10,21,'e')],4:[(9,22,'e'),(11,23,'f')]}
  for i,ax in ((2,9),(3,7),(4,9)):  # tug back, ease in, tug back: the whole wolf, never half of him
    g=G(base)
    for r,c,ch in drops[i]:
      if g.get(r,c)=='.':g.set(r,c,ch)
    F[i]={'rows':g.rows(),'ax':ax,'by':0}


# ---------- 4. the Prior's lantern stays in his hand ----------
def fix_prior(E):
  for k in ('wind','smear','hit','rec'):
    g=G(E[k]['rows'])
    hand=[(r,c) for r in range(len(g.g)) for c in range(20,g.w) if g.get(r,c) in 'qn']
    if not hand:continue
    hr=min(r for r,c in hand);hc=min(c for r,c in hand if r==hr)
    if hc>20:                       # a gap between robe and hand: the sleeve fills it
      cells=[]
      for r,c in line(11,19,hr,hc-1):
        for rr,ch in ((r,'f'),(r+1,'c')):
          if g.get(rr,c) not in 'qno':g.set(rr,c,ch);cells.append((rr,c))
      outline(g,cells)
    for r in range(12,len(g.g)):    # the robe's right edge gets its outline back
      if g.get(r,19) not in '.k' and g.get(r,20)=='.':g.set(r,20,'k')
    E[k]['rows']=g.rows()

# ---------- main ----------
fix_skel(MP['skel']);fix_king(MP['boss1']);fix_greyfang(MP['greyfang']);fix_rend(RF['rend']['oldscar']);fix_prior(MP['prior'])
if __name__=='__main__':
  out=src
  out=out[:mMP.start(1)]+json.dumps(MP,separators=(',',':'))+out[mMP.end(1):]
  m=re.search(r'^const ROUND_FX=(.*);\s*$',out,re.M);out=out[:m.start(1)]+json.dumps(RF,separators=(',',':'))+out[m.end(1):]
  open(P,'w').write(out);print('wrote',P)
