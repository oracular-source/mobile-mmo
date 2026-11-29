"""Brother Malrec's regular attack, redrawn from his standing picture (Art lane, Nov 28: his old swing pulled the staff off his
hand and redrew the lantern). The staff pivots in his hand: each row of the staff slides sideways by (lean x rows from the
hand), so every pixel of the crook and lantern stays exactly as drawn; the lower shaft swings back behind his robe.
Run from the repo root: python3 tools/malrec_swing.py   (rewrites MOB_POSES.malrec in js/data/sprites.js)"""
import json,math,re
P='js/data/sprites.js'
src=open(P).read()
def grab(key):
  i=src.index(key);j=src.index(']',i);return json.loads(src[i+len(key)-1:j+1])
IDLE=grab('  malrec:[');H=len(IDLE);W=len(IDLE[0])
i=src.index('  malrec:{"k"');PAL=json.loads(src[i+9:src.index('}',i)+1])
PIV=11  # the row his hand closes on the staff
def staff_row(r):
  row=IDLE[r]
  seg=row[17:] if r<9 else 'k'+row[18:]   # above his shoulder the staff's own outline; lower down his robe owns column 17
  return seg.rstrip('.')
def body_row(r):
  row=IDLE[r];cut=17 if r<9 else 18
  return row[:cut]
def frame(lean,arc=None):
  pad=14;w=W+pad;g=[['.']*w for _ in range(H)]
  for r in range(H):   # staff first, so his robe covers the shaft where it swings behind him
    s=staff_row(r);x0=17+round(lean*(PIV-r))
    for k,ch in enumerate(s):
      if ch!='.' and 0<=x0+k<w:g[r][x0+k]=ch
  if arc:   # a faint swing trail just ahead of the lantern's path (no glow: physical attack)
    a0,a1,R=arc
    for n in range(40):
      a=math.radians(a0+(a1-a0)*n/39);x=round(20+R*math.sin(a));y=round(PIV-R*math.cos(a))
      for dy,ch in ((0,'g'),(1,'G')):
        if 0<=y+dy<H and 0<=x<w and g[y+dy][x]=='.':g[y+dy][x]=ch
  for r in range(H):
    for k,ch in enumerate(body_row(r)):
      if ch!='.':g[r][k]=ch
  rows=[''.join(x) for x in g];n=max(len(x.rstrip('.')) for x in rows)
  return {'rows':[x[:n] for x in rows],'ax':W>>1,'by':0}
pose={'t':[0.36,0.06,0.18,0.14],'pal':PAL,
  'wind':frame(-0.3),             # leans the staff back over his shoulder
  'smear':frame(0.45,(10,62,11)), # swinging forward, a faint trail ahead of the lantern
  'hit':frame(0.7),               # lantern out in front at the target
  'rec':frame(0.25)}              # coming back upright
m=re.search(r'^const MOB_POSES=(.*);\s*$',src,re.M)
MP=json.loads(m.group(1));MP['malrec']=pose
src=src[:m.start(1)]+json.dumps(MP,separators=(',',':'))+src[m.end(1):]
open(P,'w').write(src)
for k in ('wind','smear','hit','rec'):print(k);print('\n'.join(pose[k]['rows']))
