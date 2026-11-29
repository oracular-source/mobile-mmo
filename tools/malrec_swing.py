"""Brother Malrec's regular attack, drawn from his standing picture (Art lane, Nov 28; v0.225 redraw).
The staff turns in his hand like a real staff: it pivots on the hand (column 18, row 11) by an angle per frame.
  - The crook and lantern (rows 0-2, and rows 3-10 right of the shaft) are copied pixel for pixel and only moved to where
    the top of the turned shaft ends up; the lantern keeps hanging straight down.
  - The shaft is redrawn as one clean line: a 1-pixel 's' wood line with a 'k' outline pixel on each side, from the crook
    down through his hand to the foot of the staff. The lower half swings behind his robe (the body is drawn over it).
  - His hand ('w') is drawn last, so it closes over the shaft.
v0.224's shear slid each row by a different amount, which skewed the lantern and left a stair-step shaft and a loose
stub of outline by his robe; this replaces it. No swing trail (physical attack: no glow, owner Nov 28).
Run from the repo root: python3 tools/malrec_swing.py   (rewrites MOB_POSES.malrec in js/data/sprites.js)"""
import json,math,re
P='js/data/sprites.js'
src=open(P).read()
def grab(key):
  i=src.index(key);j=src.index(']',i);return json.loads(src[i+len(key)-1:j+1])
IDLE=grab('  malrec:[');H=len(IDLE);W=len(IDLE[0])
i=src.index('  malrec:{"k"');PAL=json.loads(src[i+9:src.index('}',i)+1])
PX,PY=18,11      # the shaft column and the row his hand closes on
TOPY=2           # the shaft's top joins the crook here
FOOT=26          # the staff's bottom row when upright
def head_cells():
  out=[]
  for r in range(0,11):
    for c in range(17,W):
      ch=IDLE[r][c]
      if ch=='.':continue
      if r>=3 and (c<=18 or (c==19 and r>8)):continue   # the upright shaft (k s k): redrawn as a line (column 19 down to row 8 is the lantern's own left outline)
      out.append((r,c,ch))
  return out
HEAD=head_cells()
def body_cell(r,c):   # his body and robe: everything left of the staff (column 17 is the robe's own outline from row 9)
  return c<=(16 if r<9 else 17)
def frame(ang):
  s,co=math.sin(ang),math.cos(ang);L=PY-TOPY
  dx=round(L*s);dy=round(L*(1-co))
  pad=12;w=W+pad;g=[['.']*w for _ in range(H)]
  def put(r,c,ch,over=True):
    if 0<=r<H and 0<=c<w and (over or g[r][c]=='.'):g[r][c]=ch
  # the shaft: a straight line from the moved crook top through the hand and on to the foot
  tx,ty=PX+dx,TOPY+dy
  slope=(tx-PX)/(ty-PY) if ty!=PY else 0   # x change per row
  foot=PY+round((FOOT-PY)*co)
  line=[]
  for r in range(ty+1,foot+1):
    line.append((r,round(PX+(r-PY)*slope)))
  for r,c in line:put(r,c-1,'k',False);put(r,c+1,'k',False)
  for r,c in line:put(r,c,'s')
  r,c=line[-1];put(r+1,c,'k')                # the staff's foot gets its end cap
  for r,c,ch in HEAD:put(r+dy,c+dx,ch)       # crook and lantern: the same pixels, moved
  for r in range(H):                         # body over the staff, so the lower shaft swings behind the robe
    for c in range(W):
      if body_cell(r,c) and IDLE[r][c]!='.':g[r][c]=IDLE[r][c]
  for r,c in ((10,16),(11,16),(11,17)):g[r][c]='w'   # the hand closes over the shaft
  rows=[''.join(x) for x in g];n=max(len(x.rstrip('.')) for x in rows)
  return {'rows':[x[:n] for x in rows],'ax':W>>1,'by':0}
pose={'t':[0.36,0.06,0.18,0.14],'pal':PAL,
  'wind':frame(-0.3),   # staff tipped back over his shoulder
  'smear':frame(0.4),   # coming down
  'hit':frame(0.75),    # lantern out in front, on the target
  'rec':frame(0.3)}     # easing back upright
if __name__=='__main__':
  m=re.search(r'^const MOB_POSES=(.*);\s*$',src,re.M)
  MP=json.loads(m.group(1));MP['malrec']=pose
  out=src[:m.start(1)]+json.dumps(MP,separators=(',',':'))+src[m.end(1):]
  open(P,'w').write(out)
  for k in ('wind','smear','hit','rec'):print(k);print('\n'.join(pose[k]['rows']))
