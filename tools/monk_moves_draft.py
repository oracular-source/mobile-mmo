# Monk moves draft (Art lane, Nov 29; owner: "the Monk's abilities get their own moves and join the punch cycle").
# DRAFT ONLY: draws every Monk ability's move pixel by pixel at the real 15x18 size (13x16 fill + black outline) in his
# current look, and films each one as a looping clip at true speed (one 1.5 s swing gap per loop, his global cooldown) on
# plain bright ground, whole-number nearest scaling. It does not touch the game: nothing here is read by js/.
#   python3 tools/monk_moves_draft.py            -> docs/media/clips/v0.243-monk-<ability>.gif + out/clips-monk.json
#   python3 tools/monk_moves_draft.py --sheet    -> also out/monk-moves-sheet.png (every frame, for checking)
# Body and palette come from the game's own player frame data (tools/player_pass_draft.py, the same grids
# tools/player_frames.py turns into PLAYER15): the standing Monk's head and tunic, bare arms, wrapped fists, the scroll in
# his off (back) hand drawn from its tier-0 picture in js/data/offhands.js (".cpHpc / .cpppc"). The main punch cycle
# (straight, body shot, off-hand cross) is the v0.242 ?punch draft (tools/punch_draft.py), redrawn here only to film it.
# References looked at first: "pixel monk kick" sprite sheets and Slynyrd's Pixelblog 53 (punches and kicks): a kick reads
# by its chamber (knee up) then the snap out, the hit frame is held a beat longest, anticipation moves the same way as
# the strike, and the recovery goes back toward the stance.
# Coordinates: fill-grid space of the standing body (head rows 0-6, tunic 7-11, legs 12-15, facing right: the front (near)
# hand is the right one at x 10, the back hand with the scroll at x 1). Frames may reach past that box (kicks, lying).
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_pass_draft as PD
from PIL import Image

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDLE=PD.D['monk']['idle']
PAL={'k':'#0b0a0f','w':'#8a7f70','O':'#4a3b33','S':'#f0c99a','s':'#d9a77c','e':'#1a1820','H':'#9a815c','n':'#846c4a',
     'N':'#6c5738','T':'#2a2d36','h':'#2a1e16','W':'#d8d0bc',   # PLAYER15.monk.c (the game's colours)
     'x':'#b07f5c',                                             # closed eyes (a darker skin line)
     'c':'#6e4a2a','p':'#d8cfba',                               # the scroll, tier 0 (js/data/offhands.js)
     'a':'#ffffff','b':'#f6e7b0',                               # hit spark on the dummy / stun stars
     'y':'#c9a24a','Y':'#9c7a2a','o':'#6e4a2a','u':'#f2e6c8'}   # training dummy: straw, dark straw, post; Hundred Fists after-image fists
GROUND='#cfc39a';GROUND2='#c2b58b';SHADOW='#a99c72'

# ---------- the body pieces ----------
ARM_PX={(2,7),(9,7),(1,8),(2,8),(9,8),(10,8),(1,9),(10,9),(1,10),(10,10)}   # both arms of the standing body
class Fr:
    def __init__(s):s.d={};s.sc=None
    def put(s,x,y,c):s.d[(x,y)]=c
    def px(s,pts,c):
        for x,y in pts:s.put(x,y,c)
def upper(f,bx=0,by=0,hdy=0,closed=False,hdx=0):
    """Head (rows 0-6, moved by hdx/hdy on top of the body shift) and tunic (rows 7-11, plus the sash tail) without arms."""
    for y in range(0,12):
        for x,c in enumerate(IDLE[y]):
            if c=='.' or (x,y) in ARM_PX:continue
            if y<=6:
                if closed and c=='e':c='x'
                f.put(x+bx+hdx,y+by+hdy,c)
            else:f.put(x+bx,y+by,c)
    f.put(9+bx,12+by,'T')
def legs(f,back,front,top=12,bx=0):
    """Two straight-down legs: per row the left column of each 2-px leg (top to bottom), boots on the last row."""
    for L in (back,front):
        for i,x in enumerate(L):
            c='O' if i==len(L)-1 else 'w';f.put(x+bx,top+i,c);f.put(x+bx+1,top+i,c)
STAND=([3,3,3,3],[6,6,6,6]);WIDE=([3,3,2,2],[6,7,7,8]);EASE=([3,3,3,3],[6,6,7,7])  # the game's STANCE_STEP / EASE
def fist(f,x,y,c='W'):f.px([(x,y),(x+1,y),(x,y+1),(x+1,y+1)],c)
def palm(f,x,y):
    """Open palm pushed forward: wrapped heel of the hand (2x2) with the fingers standing up from it."""
    fist(f,x,y);f.put(x+1,y-1,'S')
def arm(f,pts):f.px(pts,'s')
def scroll(f,hx,hy,turn=0):
    """The scroll at the back hand (hand pixel hx, hy): ".cpHpc / .cpppc" turned 0 (level) or 90 (upright)."""
    f.sc=(hx,hy,turn)
def put_scroll(f):
    if not f.sc:return
    hx,hy,turn=f.sc
    pic=[(-2,0,'c'),(-1,0,'p'),(1,0,'p'),(2,0,'c'),(-2,1,'c'),(-1,1,'p'),(0,1,'p'),(1,1,'p'),(2,1,'c')]
    for dx,dy,c in pic:
        if turn==90:dx,dy=-dy,dx
        f.put(hx+dx,hy+dy,c)
def guard(f,bx=0,by=0):
    """Hands up in front of the chin (the guard he settles into): front fist at the chin, back fist by the cheek."""
    arm(f,[(9+bx,7+by),(10+bx,7+by)]);fist(f,10+bx,5+by)
    arm(f,[(2+bx,7+by),(2+bx,8+by)]);f.put(2+bx,9+by,'W');scroll(f,2+bx,9+by)
def hang(f,bx=0,by=0,back=True,front=True):
    """The standing arms (hanging, fists at the belt)."""
    if back:arm(f,[(2+bx,7+by),(1+bx,8+by),(2+bx,8+by),(1+bx,9+by)]);f.put(1+bx,10+by,'W');scroll(f,1+bx,10+by)
    if front:arm(f,[(9+bx,7+by),(9+bx,8+by),(10+bx,8+by),(10+bx,9+by)]);f.put(10+bx,10+by,'W')

def stand():
    f=Fr();upper(f);legs(f,*STAND);hang(f);return f

# ---------- the main punch cycle (v0.242 ?punch draft, redrawn) ----------
def p_straight_w():
    f=Fr();upper(f);legs(f,*EASE);hang(f,front=False);arm(f,[(9,7),(9,8)]);fist(f,9,9);return f
def p_straight():
    f=Fr();upper(f,1);legs(f,*WIDE);hang(f,1,0,front=False);arm(f,[(10,7),(11,7),(12,7)]);fist(f,13,7);return f
def p_body_w():
    f=Fr();upper(f);legs(f,*EASE);hang(f,front=False);arm(f,[(9,7),(9,8),(9,9)]);fist(f,9,10);return f
def p_body():
    f=Fr();upper(f,1);legs(f,*WIDE);hang(f,1,0,front=False);arm(f,[(10,7),(10,8),(11,9),(12,9)]);fist(f,13,9);return f
def p_cross_w():
    f=Fr();upper(f);legs(f,*EASE);arm(f,[(9,7),(10,7)]);fist(f,10,5)
    arm(f,[(2,7),(1,8),(0,9)]);f.put(-1,10,'W');scroll(f,-1,10);return f
def p_cross():
    f=Fr();upper(f,1);legs(f,*WIDE);arm(f,[(10,7),(11,7)]);fist(f,11,5)
    arm(f,[(x,8) for x in range(4,13)]);fist(f,13,8);scroll(f,14,8,90);return f

# ---------- Mend: palms pressed together at the chest, eyes shut, one slow breath ----------
def mend_in():
    f=Fr();upper(f);legs(f,*STAND);arm(f,[(9,7),(10,7)]);palm(f,10,8)
    arm(f,[(2,7),(2,8),(3,9)]);f.put(4,9,'W');scroll(f,4,9);return f
def mend_pray(breath=0):
    f=Fr();upper(f,0,-breath,closed=True);legs(f,*STAND)
    arm(f,[(9,7-breath),(10,7-breath)]);f.px([(10,4-breath),(10,5-breath),(11,5-breath)],'S');fist(f,10,6-breath)  # palm upright at the chest, fingers up
    hang(f,0,-breath,front=False);return f

# ---------- Flying Kick: crouch, leap with the knee chambered, flying side kick, land ----------
def fk_crouch():
    f=Fr();upper(f,0,1);legs(f,[3,2,2],[6,7,7],top=13);guard(f,0,1);return f
def fk_chamber(dy=-3):
    f=Fr();upper(f,0,dy);guard(f,0,dy)
    legs(f,[3,3,2,2],[0],top=12+dy)               # back leg hangs, toe pointed
    f.d.pop((0,12+dy),None);f.d.pop((1,12+dy),None)
    for x in (6,7,8):f.put(x,12+dy,'w');f.put(x,13+dy,'w')  # front thigh level, knee forward
    f.px([(8,14+dy),(9,14+dy),(8,15+dy)],'w');f.px([(9,15+dy),(9,16+dy),(8,16+dy)],'O')  # shin tucked down under the knee
    return f
def fk_kick(dy=-3):
    f=Fr();upper(f,-1,dy,hdx=-1)                  # leaning back into the kick
    arm(f,[(8,7+dy),(9,7+dy)]);fist(f,9,5+dy)      # front fist guards the chin
    arm(f,[(1,7+dy),(0,7+dy),(-1,7+dy)]);f.put(-2,7+dy,'W');scroll(f,-2,7+dy)   # scroll arm out behind for balance
    for x in range(6,13):f.put(x,11+dy,'w');f.put(x,12+dy,'w')   # front leg straight out at hip height
    f.px([(13,10+dy),(13,11+dy),(13,12+dy),(14,11+dy),(14,12+dy)],'O')  # the boot, sole forward
    f.px([(3,12+dy),(4,12+dy),(3,13+dy),(4,13+dy),(2,14+dy),(3,14+dy)],'w');f.px([(1,15+dy),(2,15+dy)],'O')  # back leg tucked
    return f
def fk_land():
    f=Fr();upper(f,0,1);legs(f,[3,2,1],[7,8,9],top=13);guard(f,0,1);return f

# ---------- Tiger Leap (Flying Kick fork A): a flying knee, both hands reaching in like claws ----------
def tl_knee(dy=-3):
    f=Fr();upper(f,1,dy)
    arm(f,[(10,7+dy),(11,6+dy)]);palm(f,12,4+dy)                     # front hand reaching in high, a tiger's claw
    arm(f,[(2,7+dy),(1,7+dy),(0,7+dy)]);f.put(-1,7+dy,'W');scroll(f,-1,7+dy)   # scroll arm thrown back
    f.px([(7,12+dy),(8,12+dy),(9,12+dy),(8,11+dy),(9,11+dy),(10,11+dy),(10,10+dy),(11,10+dy),(11,11+dy),(12,10+dy)],'w')  # thigh driving up, knee leading
    f.px([(10,12+dy),(11,12+dy),(10,13+dy),(9,13+dy)],'w');f.px([(8,14+dy),(9,14+dy)],'O')   # shin folded back under the knee
    f.px([(4,12+dy),(5,12+dy),(3,13+dy),(4,13+dy),(2,14+dy),(3,14+dy)],'w');f.px([(1,15+dy),(2,15+dy)],'O')  # back leg trailing
    return f

# ---------- Crane Kick (Flying Kick fork B): same kick, lands in the crane stance (stuns around him) ----------
def ck_crane():
    f=Fr();upper(f)
    arm(f,[(9,7),(10,6),(11,5)]);f.px([(12,4),(13,4)],'W');f.put(13,3,'S')          # front arm up and out like a wing
    arm(f,[(2,7),(1,6),(0,5)]);f.put(-1,4,'W');scroll(f,-1,4,90)                     # back arm the other wing
    legs(f,[4,4,4,4],[0]);f.d.pop((0,12),None);f.d.pop((1,12),None)                 # standing on the back leg
    for x in (6,7,8):f.put(x,12,'w');f.put(x,13,'w')                                  # front knee high
    f.px([(8,14),(9,14)],'w');f.px([(8,15),(9,15)],'O');return f                     # foot hanging, toe down

# ---------- Feign Death: stagger back, knees go, flat on his back (head away from the mob) ----------
def fd_stagger():
    f=Fr();upper(f,-1,0,hdx=-1);legs(f,[3,3,2,2],[6,6,6,6])
    arm(f,[(8,7),(9,6),(10,5)]);f.put(10,4,'S');f.put(11,4,'W')                   # front arm flung up
    arm(f,[(1,7),(0,8)]);f.put(-1,9,'W');scroll(f,-1,9);return f
def fd_buckle():
    f=Fr();upper(f,-2,3,hdx=-1);legs(f,[1,2,2],[5,6,7],top=15-2)
    arm(f,[(7,10),(8,11)]);f.put(9,12,'W');arm(f,[(0,10),(-1,11)]);f.put(-2,12,'W');scroll(f,-2,12);return f
def fd_lie(breath=0,hands=False):
    f=Fr()
    rows=[
    ".....ss.............",
    "...hTsss.sssWW......",
    "..hhTsessHnnnTnnwwwO",
    "..hhTsssxnnnnTnnwwwO",
    "..hhTsessNNNNTNNwwwO",
    "...hTsss............",
    ]
    top=11
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c=='.':continue
            if c=='x':c='s'
            f.put(x-3,top+y,c)
    if breath:                                   # Still Water: the chest rises a pixel
        for x in range(6,11):f.put(x,top+1,'n' if x>6 else 'H')
    if hands:                                    # Still Water: hands folded on the chest instead of at his side
        for x in range(6,11):f.d.pop((x,top),None) if (x,top) in f.d and f.d[(x,top)] in 'sW' else None
        f.put(7,top+1-breath,'W');f.put(8,top+1-breath,'W')
    f.sc=(9,top+5,0);return f

# ---------- Perfect Split (Feign fork A): springs up straight into an open-palm thrust (the stun) ----------
def ps_rise():
    f=Fr();upper(f,0,2);legs(f,[2,2],[7,8],top=14);arm(f,[(9,9),(10,9)]);fist(f,10,10)
    arm(f,[(2,9),(1,10)]);f.put(0,11,'W');scroll(f,0,11);return f
def ps_palm():
    f=Fr();upper(f,1);legs(f,*WIDE);arm(f,[(10,7),(11,7),(12,7),(13,7)]);palm(f,14,6)
    hang(f,1,0,front=False);return f

# ---------- Leg Sweep: drop low, the front leg sweeps along the ground, back up ----------
def ls_drop():
    f=Fr();upper(f,0,3);legs(f,[2,2],[7,8],top=14);arm(f,[(9,10),(10,11),(11,12)]);fist(f,11,13)   # hand down to the ground ahead
    arm(f,[(2,10),(1,11)]);f.put(0,12,'W');scroll(f,0,12);return f
def ls_sweep():
    f=Fr();upper(f,-1,4,hdx=-1)
    arm(f,[(1,11),(0,12),(0,13)]);f.put(0,14,'W');scroll(f,-1,14,90)                 # back hand braced on the ground
    arm(f,[(8,11),(9,10)]);fist(f,9,8)                                                # front fist up in guard
    f.px([(2,16),(3,16),(4,16),(3,17),(4,17)],'w');f.px([(1,17),(2,17)],'O')        # back leg folded under (squat)
    for x in range(6,13):f.put(x,16,'w');f.put(x,17,'w')                             # front leg swept out along the ground
    f.px([(13,15),(13,16),(13,17),(14,16),(14,17)],'O');return f                     # the boot hooks the ankle
def ls_up():
    f=Fr();upper(f,0,1);legs(f,[3,2,2],[7,8,8],top=13);guard(f,0,1);return f

# ---------- Flurry: five quick alternating punches at different heights ----------
def jab(front=True,h=7,mid=False):
    """One flurry punch: front fist straight out (row h) or the back (scroll) fist crossing over at row h."""
    f=Fr();upper(f,1);legs(f,*WIDE)
    if front:
        arm(f,[(10,7)]+[(x,h) for x in range(11,13)]);fist(f,13,h);hang(f,1,0,front=False)
    else:
        arm(f,[(10,7),(11,7)]);fist(f,11,5)
        arm(f,[(x,h) for x in range(4,13)]);fist(f,13,h);scroll(f,14,h,90)
    return f
def fl_tuck():
    f=Fr();upper(f,1);legs(f,*WIDE);guard(f,1,0);return f

# ---------- Hundred Fists (Flurry fork A): one fist, seven punches so fast the fists leave after-images ----------
def hf(front,h,ghosts):
    f=jab(front,h)
    for gh in ghosts:
        if abs(gh-h)>1:fist(f,13,gh,'u')   # the last punches still hanging in the air, pale
    return f

# ---------- Whirling Flurry (Flurry fork B): punches spinning round, front then behind ----------
def mirror(f,cx=6):
    g=Fr();g.d={(2*cx-x,y):c for (x,y),c in f.d.items()}
    if f.sc:g.sc=(2*cx-f.sc[0],f.sc[1],f.sc[2])
    g.flip=True;return g
def wf_turn():
    """Mid-spin: square to the camera for a beat, both fists tucked at the chest."""
    f=Fr();upper(f);legs(f,[3,3,3,3],[6,6,6,6])
    arm(f,[(2,7),(2,8)]);f.put(3,9,'W');scroll(f,3,9,0)
    arm(f,[(9,7),(9,8)]);fist(f,8,9);return f

# ---------- Deflect: crossed-arm block, a circling parry with each hand (the scroll as a baton), settle in guard ----------
def df_cross():
    f=Fr();upper(f);legs(f,*EASE)
    arm(f,[(9,7),(10,6),(10,5)]);fist(f,10,3)                                         # front forearm upright before the face
    arm(f,[(2,7),(3,6),(4,6),(5,6),(6,6),(7,6),(8,6),(9,6)]);f.put(11,6,'W');scroll(f,11,6,90)  # back forearm across it
    return f
def df_parry1():
    f=Fr();upper(f);legs(f,*EASE)
    arm(f,[(9,7),(10,7),(11,6)]);palm(f,12,5)                                         # front hand sweeps out, palm turned
    arm(f,[(2,7),(2,8)]);f.put(3,9,'W');scroll(f,3,9);return f
def df_parry2():
    f=Fr();upper(f);legs(f,*EASE)
    arm(f,[(9,7),(9,8)]);fist(f,9,9)
    arm(f,[(2,7),(3,6)]+[(x,6) for x in range(4,12)]);f.put(12,6,'W');scroll(f,12,6,90)  # the scroll hand bats across, scroll upright
    return f
def df_guard():
    f=Fr();upper(f);legs(f,*EASE);guard(f);return f

# ---------- Dragon Strike: a long coil (knee chambered high), then a push kick at the belly that throws the mob back ----------
def ds_coil():
    f=Fr();upper(f,-1,1,hdx=-1)
    arm(f,[(8,8),(8,9)]);fist(f,7,10)                                                 # front fist pulled back to the hip
    arm(f,[(1,8),(0,9)]);f.put(-1,10,'W');scroll(f,-1,10)                             # scroll hand drawn back low
    legs(f,[3,3,3,2],[0],top=12);f.d.pop((0,12),None);f.d.pop((1,12),None)
    f.px([(5,12),(6,12),(7,12),(8,11),(9,11),(8,12),(9,12)],'w')                       # front knee pulled up high
    f.px([(8,13),(9,13),(8,14)],'w');f.px([(9,14),(9,15),(8,15)],'O');return f
def ds_kick():
    f=Fr();upper(f,-2,1,hdx=-1)                                                       # leaning well back
    arm(f,[(7,8),(8,7)]);fist(f,8,5)                                                  # front fist to the chin
    arm(f,[(0,8),(-1,9)]);f.put(-2,10,'W');scroll(f,-2,10)                            # scroll arm down behind
    legs(f,[2,2,1,1],[0],top=12);f.d.pop((0,12),None);f.d.pop((1,12),None)
    for x in range(6,13):f.put(x,11,'w');f.put(x,12,'w')                             # leg driven straight out at the belly
    f.px([(13,9),(13,10),(13,11),(13,12),(14,10),(14,11),(14,12)],'O');return f      # flat sole, toes up
def ds_recover():
    f=Fr();upper(f,0,0);legs(f,*WIDE);guard(f);return f

# ---------- moves: (frame, seconds, hits on it) ----------
# Each loop is one 1.5 s swing gap (the global cooldown): the move, then standing until the next swing.
HOLD=0.08   # Slynyrd: hold the hit frame a beat; our hit frames are the longest of each move
MOVES={}
MOVES['palm']=[(p_straight_w,0.07,0),(p_straight,0.16,1),(stand,1.27,0),
               (p_body_w,0.07,0),(p_body,0.16,1),(stand,1.27,0),
               (p_cross_w,0.07,0),(p_cross,0.16,1),(stand,1.27,0)]
MOVES['mend']=[(mend_in,0.1,0),(lambda:mend_pray(0),0.22,0),(lambda:mend_pray(1),0.26,0),(lambda:mend_pray(0),0.12,0),(mend_in,0.08,0)]
MOVES['flying-kick']=[(fk_crouch,0.06,0),(fk_chamber,0.08,0),(fk_kick,0.18,1),(fk_land,0.1,0)]
MOVES['tiger-leap']=[(fk_crouch,0.06,0),(fk_chamber,0.08,0),(tl_knee,0.18,1),(fk_land,0.1,0)]
MOVES['crane-kick']=[(fk_crouch,0.06,0),(fk_chamber,0.08,0),(fk_kick,0.16,1),(fk_land,0.06,0),(ck_crane,0.36,'stun')]
MOVES['feign-death']=[(fd_stagger,0.1,0),(fd_buckle,0.1,0),(fd_lie,1.6,0),(fd_buckle,0.12,0)]
MOVES['perfect-split']=[(fd_stagger,0.1,0),(fd_buckle,0.1,0),(fd_lie,1.0,0),(ps_rise,0.08,0),(ps_palm,0.22,'stun')]
MOVES['still-water']=[(fd_stagger,0.1,0),(fd_buckle,0.1,0)]+[(lambda:fd_lie(0,True),0.5,0),(lambda:fd_lie(1,True),0.5,0)]*3+[(fd_buckle,0.12,0)]
MOVES['leg-sweep']=[(ls_drop,0.08,0),(ls_sweep,0.2,'stun'),(ls_up,0.1,0)]
MOVES['flurry']=[(fl_tuck,0.05,0),(lambda:jab(True,7),0.07,1),(fl_tuck,0.03,0),(lambda:jab(False,8),0.07,1),(fl_tuck,0.03,0),
                 (lambda:jab(True,9),0.07,1),(fl_tuck,0.03,0),(lambda:jab(False,6),0.07,1),(fl_tuck,0.03,0),(lambda:jab(True,8),0.1,1)]
MOVES['hundred-fists']=[(fl_tuck,0.05,0),(lambda:hf(True,7,[]),0.05,1),(lambda:hf(True,9,[7]),0.05,1),(lambda:hf(True,6,[9,7]),0.05,1),
                        (lambda:hf(True,8,[6,9]),0.05,1),(lambda:hf(True,10,[8,6]),0.05,1),(lambda:hf(True,7,[10,8]),0.05,1),
                        (lambda:hf(True,8,[7,10]),0.1,1),(fl_tuck,0.06,0)]
_wf=[]
for i in range(6):
    side=1 if i%2==0 else -1;h=[7,8,9,7,8,9][i]
    _wf.append(((lambda h=h:jab(True,h)) if side>0 else (lambda h=h:mirror(jab(i%4==1,h))),0.07,('L' if side<0 else 1)))
    if i<5:_wf.append((wf_turn,0.04,0))
MOVES['whirling-flurry']=[(wf_turn,0.04,0)]+_wf
MOVES['deflect']=[(df_cross,0.1,0),(df_parry1,0.1,0),(df_parry2,0.1,0),(df_guard,0.3,0)]
MOVES['dragon-strike']=[(ds_coil,0.16,0),(ds_kick,0.2,'knock'),(ds_recover,0.14,0)]
# Leap: Flying Kick and its forks travel in (their dash): body x per frame (world px), back home at the loop.
TRAVEL={'flying-kick':[-16,-9,0,0],'tiger-leap':[-16,-9,0,0],'crane-kick':[-16,-9,0,0,0]}
DUMMY2={'whirling-flurry'}     # a second dummy behind him
TITLES={'palm':'Palm Strike (main attack): the punch cycle','mend':'Mend','flying-kick':'Flying Kick','tiger-leap':'Tiger Leap (Flying Kick, level 14 A)',
 'crane-kick':'Crane Kick (Flying Kick, level 14 B)','feign-death':'Feign Death','perfect-split':'Perfect Split (Feign Death, level 10 A)',
 'still-water':'Still Water (Feign Death, level 10 B)','leg-sweep':'Leg Sweep','flurry':'Flurry','hundred-fists':'Hundred Fists (Flurry, level 12 A)',
 'whirling-flurry':'Whirling Flurry (Flurry, level 12 B)','deflect':'Deflect','dragon-strike':'Dragon Strike'}
NOTES={
 'palm':'Palm Strike is his auto attack, so it keeps the v0.242 three-punch cycle (straight, body shot, off-hand cross with the scroll in the fist), one punch per 1.5 s swing. Proposal: an ability press plays its own move in place of the next punch, and the cycle carries on after it (no reset).',
 'mend':'Mend → open palm raised upright at the chest (a monk\'s salute), eyes shut, one slow breath (rises a pixel). 0.8 s, no hit. Instant heal, so the heal still lands on the press.',
 'flying-kick':'Flying Kick → crouch, leap in with the front knee chambered, flying side kick at hip height (the hit, held longest), land low in guard. 0.42 s, one hit. The leap covers ground like the dash.',
 'tiger-leap':'Tiger Leap → same leap, but a flying knee with both hands reaching in like claws (pouncing). 0.42 s, one hit, a little meaner than the plain kick.',
 'crane-kick':'Crane Kick → the flying side kick, then he lands in the crane stance (standing on one leg, knee up, arms spread like wings) as the stun goes off around him. 0.72 s, one hit.',
 'feign-death':'Feign Death → staggers back with an arm flung up, knees go, and he drops flat on his back, head away from the mob (today he just crouches like sitting). Lies there until he moves; then up through the crouch.',
 'perfect-split':'Perfect Split → the same fall; when he stands up he springs straight into an open-palm thrust, which is when the kept mob gets stunned. No damage (stun only).',
 'still-water':'Still Water → the same fall, but he lies with his hands folded on his chest and breathes slowly (chest rises a pixel every half second) while health comes back.',
 'leg-sweep':'Leg Sweep → drops low with a hand down, sweeps the front leg along the ground and hooks the ankle (the hit and the stun), back up into guard. 0.38 s, one hit.',
 'flurry':'Flurry → five quick alternating punches at different heights: front, cross with the scroll, front low, cross high, front. 0.55 s. Mismatch: in the game all five hits land at once on the press; to match this the hits would need beats like Rogue Stab.',
 'hundred-fists':'Hundred Fists → the front fist alone fires seven even faster punches, every 0.05 s, leaving pale after-image fists so it looks like a hundred. 0.46 s. Same mismatch as Flurry: the seven hits land at once today.',
 'whirling-flurry':'Whirling Flurry → he spins, punching the mob in front, then turning to punch behind him, six times (each turn shows a square-on beat). 0.62 s. Six punches spread across nearby mobs like the data; same mismatch: the hits land at once today.',
 'deflect':'Deflect → crossed-arm block in front of the face, a circling parry with the front palm, a bat-away with the scroll hand (scroll upright like a baton), then settles in a high guard. 0.6 s, no hit (Deflect deals no damage, so no counter punch).',
 'dragon-strike':'Dragon Strike → the long coil (leans back, knee pulled up high, fist cocked at the hip), then a flat-footed push kick at the belly that throws the mob back (the knockback), held longest. 0.5 s, one big hit.'}

# ---------- rendering ----------
def outline(d):
    o=dict(d)
    for (x,y) in d:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) not in d:o[(x+dx,y+dy)]='k'
    return o
def finish(f):
    """Scroll then the back hand on top (the hand holds it), then the black outline."""
    hand=None
    if f.sc:hand=f.d.get((f.sc[0],f.sc[1]))
    put_scroll(f)
    if hand:f.put(f.sc[0],f.sc[1],hand)
    return outline(f.d)
DUMMY=["..yyy..",".yYyYy.","..yyy..","ooyyyoo","..yYy..","..yyy..","..yyy..","...o...","...o...","...o...","..ooo.."]
def hexrgb(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in (0,2,4))
W_,H_=72,36;FEET=30;PX0=26   # world canvas, ground line (boots' bottom row) and the body's left column
def draw(img,d,ox,oy):
    for (x,y),c in d.items():
        X,Y=x+ox,y+oy
        if 0<=X<W_ and 0<=Y<H_:img.putpixel((X,Y),hexrgb(PAL[c]))
def dummy_d():
    d={(x,y):c for y,r in enumerate(DUMMY) for x,c in enumerate(r) if c!='.'};return outline(d)
def scene(fd,bx,hit,dum,dum2,knock):
    img=Image.new('RGB',(W_,H_),hexrgb(GROUND))
    for x in range(0,W_,9):
        for y in range(4,H_,7):img.putpixel(((x+y*3)%W_,y),hexrgb(GROUND2))   # a few specks so the ground isn't flat
    oy=FEET-15
    for x in range(PX0+bx+2,PX0+bx+10):img.putpixel((x,FEET+1),hexrgb(SHADOW))       # his shadow
    dx=PX0+18+knock
    for x in range(dx+1,dx+7):img.putpixel((x,FEET+1),hexrgb(SHADOW))
    draw(img,dum,dx+(1 if hit in (1,'stun','knock') else 0),FEET-10)
    if dum2 is not None:
        d2x=PX0-14
        for x in range(d2x+1,d2x+7):img.putpixel((x,FEET+1),hexrgb(SHADOW))
        draw(img,dum2,d2x-(1 if hit=='L' else 0),FEET-10)
    draw(img,fd,PX0+bx,oy)
    if hit in (1,'stun','knock'):
        for p in ((dx,FEET-6),(dx-1,FEET-7),(dx-1,FEET-5)):img.putpixel(p,hexrgb(PAL['a']))
    if hit=='L':
        for p in ((PX0-7,FEET-6),(PX0-6,FEET-7),(PX0-6,FEET-5)):img.putpixel(p,hexrgb(PAL['a']))
    if hit=='stun':
        for p in ((dx+2,FEET-13),(dx+5,FEET-14),(dx+3,FEET-15)):img.putpixel(p,hexrgb(PAL['b']))
    return img
SCALE=4
def film(name):
    seq=MOVES[name];total=sum(t for _,t,_ in seq);frames=[]
    tr=TRAVEL.get(name);dum=dummy_d();dum2=dum if name in DUMMY2 else None
    knock=0
    for i,(fn,t,hit) in enumerate(seq):
        f=fn();fd=finish(f);bx=tr[i] if tr and i<len(tr) else 0
        if name=='dragon-strike' and i>=1:knock=6 if i==1 else 8
        frames.append((scene(fd,bx,hit,dum,dum2,knock),t))
        if hit in (1,'stun','knock','L') and t>0.07:   # the dummy only flinches for a beat, then settles
            frames[-1]=(frames[-1][0],0.06);frames.append((scene(fd,bx,0,dum,dum2,knock),round(t-0.06,2)))
    rest=round(max(0,1.5-total),2) if name!='palm' else 0
    if name=='dragon-strike':
        frames.append((scene(finish(stand()),0,0,dum,dum2,8),0.3));frames.append((scene(finish(stand()),0,0,dum,dum2,4),0.1));rest=round(rest-0.4,2)
    if rest>0:frames.append((scene(finish(stand()),0,0,dum,dum2,0),rest))
    big=[im.resize((W_*SCALE,H_*SCALE),Image.NEAREST) for im,_ in frames]
    pal=[b.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for b in big]
    out=os.path.join(ROOT,'docs/media/clips/v0.243-monk-%s.gif'%name)
    pal[0].save(out,save_all=True,append_images=pal[1:],duration=[int(round(t*1000/10))*10 for _,t in frames],loop=0,disposal=1,optimize=False)
    return out,total

def sheet():
    rows=[]
    for name,seq in MOVES.items():
        ims=[]
        for fn,_,_ in seq[:12]:
            d=finish(fn());im=Image.new('RGB',(30,26),hexrgb(GROUND));draw(im,d,8,4);ims.append(im)
        rows.append(ims)
    S=6;W=max(len(r) for r in rows)*30;img=Image.new('RGB',(W,26*len(rows)),(60,60,60))
    for j,r in enumerate(rows):
        for i,im in enumerate(r):img.paste(im,(i*30,j*26))
    p=os.path.join(ROOT,'out/monk-moves-sheet.png');os.makedirs(os.path.dirname(p),exist_ok=True)
    img.resize((img.width*S//2,img.height*S//2),Image.NEAREST).save(p);print('sheet',p)

if __name__=='__main__':
    if '--sheet' in sys.argv:sheet()
    entries=[]
    for name in MOVES:
        out,total=film(name);print(os.path.relpath(out,ROOT),'move %.2fs'%total)
        entries.append({'file':os.path.basename(out),'title':'Draft: Monk '+TITLES[name],'version':'v0.243','date':'2026-11-29',
                        'tag':'Draft: Monk moves','lane':'animation','note':NOTES[name]+' True speed, one loop = one 1.5 s swing gap. Draft only, not in the game.'})
    entries.append({'title':'Monk moves: questions','version':'v0.243','date':'2026-11-29','tag':'Draft: Monk moves','lane':'animation',
        'note':'Answer any of these in chat (keep / change / skip is fine).',
        'ask':['Does each move fit its ability?',
               'Any ability you would swap moves on (for example Dragon Strike as a double palm push instead of the push kick)?',
               'Kicks OK for the Monk (Flying Kick, Leg Sweep, Dragon Strike, Crane Kick), or fists only?',
               'Feign Death: drop flat on his back like this, instead of today\'s crouch?',
               'Flurry, Hundred Fists and Whirling Flurry show each punch, but in the game all the hits land at once on the press. Spread the hits out to match the punches (like Rogue Stab), or keep the numbers as they are?',
               'An ability plays its move in place of the next punch and the punch cycle carries on after it. Right, or should the cycle start over after an ability?']})
    p=os.path.join(ROOT,'out/clips-monk.json');os.makedirs(os.path.dirname(p),exist_ok=True)
    json.dump(entries,open(p,'w'),indent=1,ensure_ascii=False);print('wrote',os.path.relpath(p,ROOT))
