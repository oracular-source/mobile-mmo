"""LOOT2a (Art 2, Dec 20): the loot sack, examples only (nothing in the game). One sack lies where the kill fell; the sack
itself says what's inside with a faint glow, nothing more (owner, Dec 19 23:09): plain brown, a soft blue glow for a blue,
a soft pink glow for a pink, a fainter teal for an orb. No beam, no bounce, no glint.

Three shapes, drawn pixel by pixel at true game size (characters are 15x18):
  A sack   9x10  tied neck with a two-flap tuft, fat round bottom (potato sack)
  B pouch  8x7   drawstring purse, gathered band on top
  C bundle 10x7  cloth bundle, two knotted corner ears on top
Each in 4 states (plain, blue, pink, orb), the glow a slow soft pulse of 8 pictures (0.2 s each, 1.6 s loop).

References looked at first (Dec 20): "pixel loot bag" (itch.io loot/bag icon packs: pxelcoder goblin loot pouch,
happysmily pixel loot icons, greenpixels monster loot), "video game loot sack" (Realm of the Mad God's ground bags,
Guild Wars 2 bag of loot), real burlap sack photos (stock photos of tied jute sacks). Technique taken, not design:
  1. Silhouette first: the tied neck and flared tuft (or the drawstring band, or knotted ears) is what makes it read
     as a bag at 8-10 px; the body is just a fat rounded blob with a flat-ish bottom where it sits on the ground.
     RotMG's ground bags are the same idea: tiny, one outline, rarity told by colour only, never by size or motion.
  2. Three tones, lit from the top-left: light on the upper-left bulge, mid body, shadow down the right and along the
     bottom; real burlap folds sag toward the bottom, so the shadow pools there; one or two darker specks hint the weave.
  3. Glow as light leaking out, not paint: the cord/mouth pixels take the colour (light from inside) and a one-pixel
     halo hugs the outline, with a fainter second ring; both breathe slowly. The body stays brown in every state.
In the game the body would sit under the area's light like any prop and the glow would draw after the dark (as the
Bone Throw's glow does), so it reads at night without lighting up the ground.

Run from the repo root: python3 tools/loot_sacks.py [--round2] [--film]  (--round2: A, A1, A2, graveyard only)
  writes /home/claude/out/sacks/frames/*.png, sack_patch.js (the draft hook for tools/showcase/film.py, FILM_PATCH),
  board.gif (3 shapes x 4 states at 10x on plain ground); --film also films the 3 places x 3 shapes (true light)."""
import os,sys,json,math,base64,io,subprocess,glob
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT='/home/claude/out/sacks'
# k outline, L/M/D burlap light/mid/shadow (M = palette 'o' leather brown, D = palette 'r' rags; L is one new light
# burlap tone, to record in art/palette.md if the sack ships), c cord, x weave speck
PAL={'k':'#0b0a0f','L':'#93693d','M':'#6e4a2a','D':'#4a3b33','c':'#3a2c22','x':'#5a3e26'}
SHAPES={
 'A':["..kk.kk..",
      "..kLkMk..",
      "...kck...",
      "..kLMMk..",
      ".kLLMMMk.",
      "kLLMxMMDk",
      "kLMMMMDDk",
      "kMMxMMDDk",
      ".kDMDDDk.",
      "..kkkkk.."],
 # Round 2 (owner, Dec 20 01:14: sack A "a little bit too big"): the same sack 1 px and 2 px smaller, tuft, cord and
 # fat round bottom kept; A stays as it was for the side-by-side.
 'A1':[".kk..kk.",   # 8x9, 1 px smaller each way
       ".kLkkMk.",
       "..kcck..",
       ".kLMMMk.",
       "kLLMxMDk",
       "kLMMMMDk",
       "kMMxMDDk",
       ".kDMDDk.",
       "..kkkk.."],
 'A2':[".kk.kk.",    # 7x8, 2 px smaller each way
       ".kLkMk.",
       "..kck..",
       ".kLMMk.",
       "kLLMxDk",
       "kLMMMDk",
       ".kMDDk.",
       "..kkk.."],
 'B':["..kkkk..",
      "..kcck..",
      ".kLLMMk.",
      "kLLMMMDk",
      "kLMxMDDk",
      ".kMDDDk.",
      "..kkkk.."],
 'C':[".kk....kk.",
      ".kLk..kMk.",
      "..kLkkMk..",
      ".kLLccMDk.",
      "kLLMMxMMDk",
      "kLMMMMMDDk",
      ".kkkkkkkk."],
}
RAR={'blue':'#5fa8ff','pink':'#ff9de2','orb':'#7fe0d8'}  # the game's own rarity colours (js/data/items.js RAR)
STR={'blue':1.0,'pink':1.0,'orb':0.8}                     # the orb a touch fainter
NF,FT=8,0.2   # 8 pictures, 0.2 s each
R1,R2,MOUTH=0.30,0.12,0.55   # halo ring 1, ring 2, light in the mouth (at the pulse's peak)
PAD=2
hexrgb=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))

def body(s):
  g=SHAPES[s];w,h=len(g[0]),len(g);im=Image.new('RGBA',(w+PAD*2,h+PAD*2),(0,0,0,0))
  for y,r in enumerate(g):
    for x,ch in enumerate(r):
      if ch!='.':im.putpixel((x+PAD,y+PAD),hexrgb(PAL[ch])+(255,))
  return im
def glow(s,st,f):
  g=SHAPES[s];w,h=len(g[0])+PAD*2,len(g)+PAD*2;im=Image.new('RGBA',(w,h),(0,0,0,0))
  if st=='plain':return im
  col=hexrgb(RAR[st]);pulse=(0.6+0.4*(0.5-0.5*math.cos(2*math.pi*f/NF)))*STR[st]
  on=lambda x,y:0<=y-PAD<len(g) and 0<=x-PAD<len(g[0]) and g[y-PAD][x-PAD]!='.'
  n4=lambda x,y:[(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
  ring1={(x,y) for x in range(w) for y in range(h) if not on(x,y) and any(on(a,b) for a,b in n4(x,y))}
  ring2={(x,y) for x in range(w) for y in range(h) if not on(x,y) and (x,y) not in ring1 and any(p in ring1 for p in n4(x,y))}
  for (x,y) in ring1:
    if y-PAD>=len(g)-1:continue   # no halo under its bottom row: it sits on the ground there (the shadow does)
    im.putpixel((x,y),col+(round(255*R1*pulse),))
  for (x,y) in ring2:
    if y-PAD>=len(g)-2:continue
    im.putpixel((x,y),col+(round(255*R2*pulse),))
  for y,r in enumerate(g):   # light leaking out of the mouth: the cord pixels (and A's/C's tuft insides)
    for x,ch in enumerate(r):
      if ch=='c':im.putpixel((x+PAD,y+PAD),col+(round(255*MOUTH*pulse),))
  return im

def frames():
  os.makedirs(OUT+'/frames',exist_ok=True);data={}
  for s in SHAPES:
    b=body(s);b.save(f'{OUT}/frames/sack{s}_body.png');data[s]={'body':uri(b),'w':b.width,'h':b.height,'glow':{}}
    for st in ('blue','pink','orb'):
      data[s]['glow'][st]=[]
      for f in range(NF):
        gl=glow(s,st,f);gl.save(f'{OUT}/frames/sack{s}_{st}{f}.png');data[s]['glow'][st].append(uri(gl))
  return data
def uri(im):
  bb=io.BytesIO();im.save(bb,'PNG');return 'data:image/png;base64,'+base64.b64encode(bb.getvalue()).decode()

def patch(data):
  """The draft hook (film only, appended to js/area.js by film.py's FILM_PATCH): body drawn with the world (under the
  area's light), glow after the dark. window.SACKS=[{x,y,s,st}] is set by the scene."""
  js=("// LOOT2a draft (film only): loot sacks\nconst SACK_DATA="+json.dumps(data)+";const SACK_IMG={};"
   "for(const s in SACK_DATA){const D=SACK_DATA[s],mk=u=>{const i=new Image();i.src=u;return i};SACK_IMG[s]={body:mk(D.body),w:D.w,h:D.h,glow:{}};for(const st in D.glow)SACK_IMG[s].glow[st]=D.glow[st].map(mk)}\n"
   "window.SACKS=[];\n"
   "window.addEventListener('load',()=>{const f0=fxDraw,f1=fxDrawLit;\n"
   " const at=(q,I)=>[Math.round(q.x)-(I.w>>1),Math.round(q.y)-I.h+%d];\n"
   " fxDraw=function(){f0();SACKS.forEach(q=>{const I=SACK_IMG[q.s];shadow(q.x,q.y,4);const [x,y]=at(q,I);lx.drawImage(I.body,x,y)})};\n"
   " fxDrawLit=function(){f1();const f=Math.floor(time/%s)%%%d;SACKS.forEach(q=>{if(q.st==='plain')return;const I=SACK_IMG[q.s],[x,y]=at(q,I);lx.drawImage(I.glow[q.st][f],x,y)})}});\n")%(PAD,FT,NF)
  open(OUT+'/sack_patch.js','w').write(js)

ROWS=['A','B','C']   # what the board and the film show; --round2 = today's A against A1 and A2
def board(name='board'):
  """One row per shape in ROWS x 4 states (plain, blue, pink, orb) at 10x on plain grass, no lighting."""
  K,CW,CH=10,16,16;bg=hexrgb('#242c20');fr=[]
  for f in range(NF):
    im=Image.new('RGB',(CW*4,CH*len(ROWS)),bg)
    for r,s in enumerate(ROWS):
      b=body(s)
      for c,st in enumerate(('plain','blue','pink','orb')):
        ox=c*CW+(CW-b.width)//2;oy=r*CH+(CH-b.height)//2+1;by=oy+b.height-PAD   # feet row
        cx=ox+b.width//2
        for dx in range(-4,5):im.putpixel((cx+dx,by-1),tuple(int(v*0.5) for v in bg))   # the game's shadow, 2 rows
        for dx in range(-3,4):im.putpixel((cx+dx,by),tuple(int(v*0.5) for v in bg))
        im.paste(b,(ox,oy),b);g=glow(s,st,f);im.paste(Image.alpha_composite(Image.new('RGBA',g.size,(0,0,0,0)),g),(ox,oy),g)
    fr.append(im.resize((im.width*K,im.height*K),Image.NEAREST))
  gif(fr,f'{OUT}/{name}.gif',int(FT*1000))

def gif(fr,path,ms):
  q=[f.quantize(colors=255,method=Image.Quantize.MEDIANCUT,kmeans=1,dither=Image.Dither.NONE) for f in fr]
  q[0].save(path,save_all=True,append_images=q[1:],duration=ms,loop=0,optimize=False,disposal=1);print(path,len(q))

def film(scenes=('sackx','sackg','sackw')):
  env=dict(os.environ,FILM_PATCH=OUT+'/sack_patch.js')
  for scene in scenes:
    for s in ROWS:
      d=f'/tmp/sackfilm/{scene}{s}';os.makedirs(d,exist_ok=True);[os.remove(p) for p in glob.glob(d+'/*.png')]
      subprocess.run([sys.executable,ROOT+'/tools/showcase/film.py',scene],env=dict(env,FILM_OUT=d,FILM_QS='&sack='+s),check=True,cwd=ROOT)
      K=4;fr=[Image.open(p).convert('RGB') for p in sorted(glob.glob(d+'/*.png'))]
      fr=[f.resize((f.width*K,f.height*K),Image.NEAREST) for f in fr]
      gif(fr,f'{OUT}/{scene}{s}.gif',33)

if __name__=='__main__':
  data=frames();patch(data)
  if '--round2' in sys.argv:
    ROWS[:]=['A','A1','A2'];board('board2')
    if '--film' in sys.argv:film(('sackg',))
  else:
    board()
    if '--film' in sys.argv:film()
