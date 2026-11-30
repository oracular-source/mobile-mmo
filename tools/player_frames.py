# Player bodies and attack poses into the game (character lane, Nov 27): takes the owner-approved draft 2 looks
# (tools/player_pass_draft.py, all 14 classes) and writes them into js/data/sprites.js as PLAYER15.
# Each class: s = standing, a/b = left/right foot lifted, p = poses {name: [wind-up frame, strike frame]}, x = anchor
# column per frame (the column that lines up with the standing body's middle, so a wider pose doesn't slide the body).
# Run: python3 tools/player_frames.py
import os,sys,json,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_pass_draft as PD, warrior_draft as W
import punch_set as PS   # v0.243 bare-handed punch set
import monk_moves as MM  # v0.245 the Monk's ability moves
import warrior_swing_draft as WS
# Owner (Nov 27): the old chop ended with the blade pointing at the ground and read as stabbing down; option A,
# a forward slash ending just below level, replaces it for all three knights (same body as chop_2, so same head spot).
W.F['slash_2']=WS.O['A'][2];PD.HEADBOX['slash_2']=PD.HEADBOX['chop_2']
outline=W.outline

def step(rows,side):
    # Lift one foot a pixel: the left or right group of boot pixels (O) in the bottom row, and the leg (w) above it.
    g=[list(r) for r in rows];last=g[-1];cols=[x for x,c in enumerate(last) if c=='O']
    groups=[];
    for x in cols:
        if groups and x==groups[-1][-1]+1:groups[-1].append(x)
        else:groups.append([x])
    for x in groups[side] if len(groups)>side else []:
        ys=[];y=len(g)-1
        while y>=0 and g[y][x] in 'wO':ys.append(y);y-=1
        for y in sorted(ys):g[y][x]=g[y+1][x] if y+1<len(g) else '.'
        g[len(g)-1][x]='.'
    return [''.join(r) for r in g]

def no_glow(rows,glow):
    # The staff strike (melee main attack for robe classes): the cast pose's staff lift, without the spell glow.
    # Only the three spots cast() puts the glow: the off hand (column 0, rows 8-9) and just above the staff top (column 11).
    g=[list(r) for r in rows]
    for y in (8,9):
        if g[y][0]==glow:g[y][0]='.'
    top=next(y for y in range(len(g)) if g[y][11]!='.')
    if g[top][11]==glow:g[top][11]='.'
    return [''.join(r) for r in g]

KNIGHTS=('warrior','paladin','shadowknight')
# Bard without the lute (owner, Nov 28): the Bard doesn't start with a lute and whistles his songs, so the lute is gone from
# his body; it comes back as an off-hand item in the offhand pass. Both arms hang like everyone else's empty hands. His
# slash: the right hand goes to the rapier at his left hip (wind-up), then the arm thrusts forward (strike); with a rapier
# equipped it is drawn in that hand for the slash and is back at the hip the rest of the time (BARD_GRIP), bare-handed it's a fist.
BARD_IDLE=['........YY...','....AAAAY....','...AAaaaAA...','...hhhhhh....','...sesses....','...ssssss....','....ssss.....',
 '..HHnnnnNN...','.HHnnnnnRNN..','.HnnnnnnnNN..','.syyyyyyyNS..','...HnnnnnN...','...HnnnnNN...','...ww.ww.....','...ww.ww.....','...OO.OO.....']
BARD_UP=BARD_IDLE[:8]+['.HHnnnnnRN...','.HnnnnnnNN...','.syyyyyySN...']+BARD_IDLE[11:]
BARD_OUT=BARD_IDLE[:8]+['.HHnnnnnRNNSS','.HnnnnnnnN...','.syyyyyyyN...']+BARD_IDLE[11:]
# Ranger's bow draw (owner, Nov 28: "bows don't read"). The bow arm is already locked out toward the target in his old
# strike frame; for the draw his back hand comes up to the cheek (the hanging left hand goes), and js/render.js draws the
# bow without its straight string and the string as a V from both tips to that hand, with an arrow along it (RANGER_DH:
# the hand spot, fill grid). The release keeps the bow arm out, the string snaps straight, and the hand opens back a pixel.
RANGER_DH=(10,5)
def ranger_draw(act):
    g=[list(r) for r in act]
    if g[9][1]=='s':g[9][1]='.'
    g[5][10]='S';return [''.join(r) for r in g]
def ranger_release(act):
    g=[list(r) for r in act]
    if g[9][1]=='s':g[9][1]='.'
    g[4][9]='S';return [''.join(r) for r in g]
# Maces (owner, Nov 28: maces pummel, not stab): the Paladin's swings are the knights' raise and a smash (TILT below); the
# Cleric swats sideways (cleric_swat, Nov 29; his old overhead pummel is gone).
BARD_GRIP={'main':[[8,10,236],[11,8,90]]}  # fill-grid spots: the hand at the hip drawing the blade, then the hand thrust out
# Shaman's spear stab (owner, Nov 28: "the spear doesn't stab"): it used to lift like a staff. Wind-up: the hand pulls back
# to the body with the spear levelled at the target, point a little up; strike: the arm shoots straight out and the spear
# drives forward flat (SPEAR_GRIP: fill-grid hand spot and angle, 90 = pointing straight ahead).
def spear_body(hand):
    g=[list(r) for r in PD.D['shaman']['idle']]
    for x in (10,11,12):g[8][x]='.'
    for x in range(10,hand):g[8][x]='s'
    g[8][hand]='S';return [''.join(r) for r in g]
SPEAR_GRIP={'main':[[9,8,78],[12,8,90]]}
# Magician's cast (owner, Nov 28, slot looks): his cast lifts the staff, not the book arm. The off arm (fill columns 0-2)
# stays down where it hangs when he stands, so the spellbook in his off hand stays put; the glow sits on the staff top.
def mag_cast(act,idle):
    g=[list(r) for r in act];dy=len(act)-len(idle)
    for y in range(len(g)):
        for x in range(3):g[y][x]=idle[y-dy][x] if y>=dy else '.'
    return [''.join(r) for r in g]
# Rogue double stab (owner OK'd "plan 2", Nov 28; hands swapped Nov 29; items swapped Nov 29 v0.236 notes). Every Stab is
# two stabs. The hands keep their moves: the far hand (back side, column 1) stabs forward first: the body lunges a pixel and
# that arm reaches across the chest and out past the front edge. Then the near hand (front side) lifts high beside the head,
# comes over in front and drives a diagonal stab down-forward onto the target in reverse grip. Owner (v0.236 notes): "the
# MAIN dagger does the forward stab", so the items sit the other way round: the main dagger lives in the far hand (hanging
# blade down at his back side when he stands, like the old left knife), the off-hand item (Parrying Dagger; none = a fist)
# in the near hand (hanging at his front side). On any attack the near hand first comes up to a guard in front of the chest
# (where the dagger used to be held) and the far hand jabs; his other weapon moves (pose main: Backstab, Gouge, ...) are
# that same jab, so the main dagger stabs forward everywhere. The down stab: the blade leans 45 degrees down-forward out of the bottom of the fist (a clean 1:1 slope, the
# off-hand layer's tilt in js/render.js), so the tip lands at body height just past his front edge, not on the ground.
# Frames: guard, far hand out (hit), near fist raised, near fist over, near fist down (hit). Timings (POSE_T) and which frames
# land a hit (POSE_HIT) are data; Build's two hits use the gap between the landings (Stab's beat).
def _lunge(upper,act):
    return [list('.'+r.ljust(len(act[0])-1,'.')) for r in upper[:13]]+[list(r) for r in act[13:]]
def _no_far(g,x):
    for y in (8,9,10,11):
        if g[y][x] in 'HSl':g[y][x]='.'          # the far arm (sleeve, hand, and its hanging knife) leaves the side
def _no_near(g,x0):
    for y in (6,7,8,9):
        for x in range(x0,len(g[y])):
            if g[y][x] in 'SsNly':g[y][x]='.'     # the near arm leaves its spot (held out at the guard, or hanging empty)
def _fist(g,x,y,big):
    g[y][x]='S'
    if big:                                       # bare hands: a 2x2 fist, like the Monk's punch
        for a,b in ((x+1,y),(x,y+1),(x+1,y+1)):
            while len(g[b])<=a:g[b].append('.')
            g[b][a]='S'
def rogue_jab(upper,act,big=False):
    """The far hand stabs forward: lunging, the arm runs across the chest and out past the front edge."""
    g=_lunge(upper,act);_no_far(g,2)
    for x in range(7,13):g[9][x]='H' if big else 's'   # forearm across the chest (bare hands, v0.245: his sleeve, not a bare arm)
    for x in range(7,11):
        if g[10][x]!='.':g[10][x]='d'            # its shadow on the tunic
    if big:                                       # v0.245 bare: the sleeve's shade under it past the body, then the impact fist (2x3)
        for x in (11,12):
            while len(g[10])<=x:g[10].append('.')
            g[10][x]='N'
        for y,c in ((8,'S'),(9,'S'),(10,'s')):
            for x in (13,14):
                while len(g[y])<=x:g[y].append('.')
                g[y][x]=c
    else:_fist(g,13,9,big)
    return [''.join(r) for r in g]
def rogue_lift(upper):
    """The near fist raised high beside the top of the hood (sleeve up the front of the hood), standing legs. The item
    is held cocked back level over the top of his head (ROGUE_PH turn 90), above the eyes, "like Michael Myers"."""
    g=[list(r) for r in upper];_no_near(g,10)
    for y in (2,3,4,5,6):g[y][10]='N'
    g[1][10]='S';return [''.join(r) for r in g]
def rogue_over(upper,act,big=False):
    """The near fist come forward, still held high (lunging): the item stays cocked back level (the same turn as the
    lift, no spin), now in front of the hood, ready to drive down."""
    g=_lunge(upper,act);_no_near(g,11)
    for x,y in ((11,7),(11,6),(12,5),(12,4),(12,3)):
        while len(g[y])<=x:g[y].append('.')
        g[y][x]='N'
    _fist(g,12,2,big)
    return [''.join(r) for r in g]
def rogue_down(upper,act,big=False):
    """The near fist driven forward at shoulder height (lunging), a row under the over frame; the off-hand blade
    leans 45 degrees down-forward out of the bottom of the fist (ROGUE_PH: turn 0 = blade down, tilt 45)."""
    g=_lunge(upper,act);_no_near(g,11)
    g[7][11]='N';g[6][12]='s';_fist(g,13,6,big)
    return [''.join(r) for r in g]
# The main dagger (in the far hand) per frame, fill grid [x, y, degrees clockwise from up]: hanging blade down at his back
# side (180), a column forward while lunging; levelled forward (90) on the jab.
ROGUE_FAR=[1,9,180];ROGUE_FAR_L=[2,9,180];ROGUE_JAB=[13,9,90]
ROGUE_PG={'main':[ROGUE_FAR,ROGUE_JAB],'dbl':[ROGUE_FAR,ROGUE_JAB,ROGUE_FAR,ROGUE_FAR_L,ROGUE_FAR_L]}
# The off-hand item (in the near hand) per frame, outlined grid [x, y, turn, tilt]: the item's own picture points blade down;
# turn = square turn clockwise (180 = blade up at the guard, 90 = cocked back behind the head, 270 = levelled forward),
# tilt = degrees the blade then leans forward on a clean slope (45 = 1:1). Standing (ROGUE_OH): hanging blade down.
ROGUE_PH={'main':[[12,8,180],[13,8,180]],'dbl':[[12,8,180],[13,8,180],[11,2,90],[13,3,90],[14,7,0,45]]}
ROGUE_OH=[11,10,0]
# Cleric's sideways swat (owner, Nov 29: "looks fantastic", his real melee attack, pose main): a horizontal arc, not the
# overhead pummel the Paladin keeps. Wind-up: the mace arm cocks across the chest, hand out past the left side, mace
# level and pointing back (270). Pass: the hand sweeps in front of the belly, the mace now level forward (90), its head
# just showing past the body. Strike: the arm straight out at chest height, mace level forward. Only square turns (270 and
# 90), so the mace keeps exactly its picture in every frame.
def cleric_swat(idle):
    def base():
        g=[list(r) for r in idle];g[8][10]='.';g[8][11]='.';return g
    w=base()
    for x in range(2,10):w[8][x]='N' if x<9 else 'n'   # the sleeve across the chest
    w[7][1]='H';w[8][1]='s';w[8][0]='S'                 # the hand past the left side
    m=base();m[8][9]='N';m[9][8]='N';m[9][7]='s';m[9][6]='S'
    st=base();st[8][10]='N';st[8]+=['.'];st[8][11]='s';st[8][12]='S'
    for g in (w,m,st):
        n=max(len(r) for r in g)
        for r in g:r+=['.']*(n-len(r))
    return [[''.join(r) for r in g] for g in (w,m,st)]
SWAT_GRIP=[[0,8,270],[6,9,90],[12,8,90]]   # fill-grid hand spot and mace angle per frame
POSE_T={'rogue':{'dbl':[0.06,0.2,0.14,0.08,0.22],'pdblb':[0.06,0.2,0.14,0.08,0.22]},'cleric':{'main':[0.1,0.04,0.14]}}   # seconds per frame
POSE_HIT={'rogue':{'dbl':[1,4],'pdblb':[1,4]},'cleric':{'main':[2]}}                             # frames where a hit lands (pdblb: the bare one-two, same beat as Stab)
SHIFT={'rogue':1,'monk':1}  # strike frames that step one pixel forward (body drawn one column further right)
# Shared melee stance (owner, v0.237 notes: "put it in for real, legs spread apart a little more"). Every melee strike
# frame stands wide: the front leg steps forward and the back leg braces back, sized by leg length, never squashed or cut
# (each leg row slides sideways whole, the outline is drawn after). STANCE_STEP[leg rows] = (front leg, back leg) sideways
# offsets per leg row, top to bottom: 2-row legs (Cleric, Shaman under their robes) step 2 px each way at the boots, the
# leg above them 1 px so the slant stays joined (owner, v0.241: 1 px didn't read as a step; ease-in frames 1 px at the boots);
# 3-row legs (Bard) and 4-row legs (knights, Monk) slant out on a clean 1:1 / 1:2 line to two pixels forward and one back.
# The strike legs go under the strike frame's hips (sh = its body shift), so a frame whose upper body is drawn a column
# forward no longer leaves the legs sliding back a pixel (the Paladin's v0.237 fix, now the Warrior and Shadow Knight too).
# Wind-up (and the Cleric's pass) frames ease in: half the step (STANCE_EASE), so the strike doesn't pop. The Rogue keeps
# his own lunge (owner likes it); the Warrior's thrust (skill) takes the shared stance too.
STANCE_IDS=('warrior','paladin','shadowknight','monk','bard','cleric','shaman')
STANCE_STEP={2:([1,2],[-1,-2]),3:([0,1,2],[0,0,-1]),4:([0,1,1,2],[0,0,-1,-1])}
STANCE_EASE={2:([0,1],[0,-1]),3:([0,0,1],[0,0,0]),4:([0,0,1,1],[0,0,0,0])}
def leg_rows(stand):
    """How many rows at the bottom of a standing fill frame are legs (boot and leg pixels in columns 0-10, no tunic)."""
    n=0
    for r in reversed(stand):
        c=r[:11]
        if ('w' in c or 'O' in c) and not any(t in c for t in 'nNH'):n+=1
        else:break
    return n
def legs_into(pose,stand,sh,step=None):
    """The standing legs (bottom rows, columns 0-10) put under the pose frame's hips (sh = its body shift); step = (front,
    back) sideways offsets per leg row (STANCE_STEP), the front leg = the boot group right of the gap between the feet."""
    L=leg_rows(stand);P=[list(r) for r in pose];dy=len(P)-len(stand)
    legs=[list(r[:11].ljust(11,'.')) for r in stand[len(stand)-L:]]
    boots=[x for x,c in enumerate(legs[-1]) if c=='O'];gap=next((x for x in range(boots[0],boots[-1]) if legs[-1][x]=='.'),None) if boots else None
    if gap is not None and step:
        fr,bk=step;W=len(legs[0])
        for j,row in enumerate(legs):
            new=['.']*W
            for x,c in enumerate(row):
                if c=='.':continue
                X=x+(fr[j] if x>gap else bk[j])
                assert 0<=X<W,'stance leg leaves the frame'
                new[X]=c
            legs[j]=new
    for j,row in enumerate(legs):
        y=len(stand)-L+j+dy
        for x in range(len(row)):
            X=x+sh
            while len(P[y])<=X:P[y].append('.')
            if x<11 or row[x]!='.':P[y][X]=row[x]
    return [''.join(r) for r in P]
def frames(id):
    d,poses=_frames(id)
    stand=d['idle']
    if id in STANCE_IDS:
        L=leg_rows(stand)
        for k,fr in poses.items():
            if k=='cast':continue
            for i,(r,sh) in enumerate(fr):
                if i==len(fr)-1:fr[i]=(legs_into(r,stand,sh,STANCE_STEP[L]),sh)
                else:fr[i]=(legs_into(r,stand,sh,STANCE_EASE[L]),sh)
    return d,poses
def _frames(id):
    d=PD.D[id];poses={}
    if id=='bard':
        d=dict(d,idle=BARD_IDLE);poses['main']=[(BARD_UP,0),(BARD_OUT,0)];return d,poses
    if id=='ranger':   # bows draw (owner, Nov 28): full draw, then the release (see RANGER_DRAW below)
        poses['main']=[(ranger_draw(d['act']),0),(ranger_release(d['act']),0)];return d,poses
    if id in KNIGHTS:
        F=W.F if id=='warrior' else {k:PD.rehead(k,PD.heads[id]) for k in ('chop_1','chop_2','slash_2','stab_1','stab_2')}
        poses['main']=[(F['chop_1'],0),(F['slash_2'],1)]   # auto attack: raise, slash forward
        poses['skill']=[(F['stab_1'],0),(F['stab_2'],1)]  # abilities: draw back, thrust
        if id=='paladin':poses['skill']=poses['main']      # a mace pummels, never stabs (owner, Nov 28): raise, then bring it down
        if id=='shadowknight':poses['main']=[(F['chop_1'],0),(F['chop_2'],1)]  # two sword classes, two swings (owner, Nov 28): the Warrior slashes across, the Shadow Knight hacks straight down
    elif id in PD.GLOW:
        poses['cast']=[(d['act'],0),(d['act'],0)]
        if id=='magician':poses['cast']=[(mag_cast(d['act'],d['idle']),0)]*2
        poses['main']=[(d['idle'],0),(no_glow(d['act'],PD.GLOW[id]),0)]  # staff strike for Cleric's Smite, Shaman's Jab
        if id=='shaman':poses['main']=[(spear_body(9),0),(spear_body(12),0)]  # spear stab: pull back, thrust (SPEAR_GRIP)
        if id=='cleric':poses['main']=[(f,0) for f in cleric_swat(d['idle'])]  # sideways swat (SWAT_GRIP)
    else:
        s=SHIFT.get(id,0)
        poses['main']=[(d['idle'],0),(d['act'],s)]
        if id=='rogue':   # from the guard body (near hand up in front, its old dagger cut out); the items are put back by ROGUE_PG / ROGUE_PH
            h=cut(id,d['idle'])[0];jab=(rogue_jab(h,d['act']),1)
            poses['main']=[(d['idle'],0),jab]     # his other weapon moves: the far hand's jab with the main dagger (owner, v0.236 notes)
            poses['dbl']=[(d['idle'],0),jab,(rogue_lift(h),0),(rogue_over(h,d['act']),1),(rogue_down(h,d['act']),1)]
    return d,poses

CUT=[None]   # a transform applied to every finished fill frame before its outline (off-hand variants, build())
def grid(rows):return outline(CUT[0](rows) if CUT[0] else rows)

# ---------- Weapon layer (character lane, Nov 27; owner OK'd the draft 4 weapon looks) ----------
# The bodies above were drawn holding their starter weapon. The game now draws the equipped weapon as its own layer
# (js/data/weapons.js), so each frame is cut here: the old weapon pixels are removed, and the frame records where the
# hand closes and which way the weapon pointed (its tip), so any weapon can be put back in that hand at that angle.
import math
def weapon_px(id,rows):
    """Which pixels of a fill grid are the old weapon (by class: the letters and where they sit)."""
    out=set()
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c=='.':continue
            if id in KNIGHTS: hit=x>=7 and (c in 'lL' or (c=='y' and y<9))   # sword: blade, guard, pommel (belt is lower)
            elif id=='rogue': hit=x>=9 and c in 'ly' and y<9                  # the dagger in the right hand (off-hand knife and belt stay)
            elif id=='ranger': hit=x>=10 and c in 'oB'                        # bow stave and string
            elif id in PD.GLOW: hit=x>=10 and c not in 'HnNdsS'               # staff and its head, right of the robe
            else: hit=False                                                   # Monk (fists) and Bard (lute; rapier at the hip)
            if hit:out.add((x,y))
    return out
# Bard: the lute stays in his hands (it is how he plays); his rapier hangs at the left hip, point down and back.
SHEATH={'bard':(3,10,236)}
def cut(id,rows):
    """Remove the weapon; return (rows, [grip x, grip y, angle in degrees clockwise from straight up] or None)."""
    wp=weapon_px(id,rows)
    if not wp:return rows,(list(SHEATH[id]) if id in SHEATH else None)
    g=[list(r) for r in rows]
    for x,y in wp:g[y][x]='.'
    fist=[(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c=='S' and any(abs(x-a)+abs(y-b)<=2 for a,b in wp)]
    if not fist:fist=[min(((x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c=='S'),key=lambda f:min(abs(f[0]-a)+abs(f[1]-b) for a,b in wp))]
    fx=sum(f[0] for f in fist)/len(fist);fy=sum(f[1] for f in fist)/len(fist)
    # Weapon axis: principal direction of its pixels; the tip is the end farther from the hand (ties: the higher end).
    mx=sum(x for x,_ in wp)/len(wp);my=sum(y for _,y in wp)/len(wp)
    sxx=sum((x-mx)**2 for x,_ in wp);syy=sum((y-my)**2 for _,y in wp);sxy=sum((x-mx)*(y-my) for x,y in wp)
    th=0.5*math.atan2(2*sxy,sxx-syy);ux,uy=math.cos(th),math.sin(th)
    ends=[max(wp,key=lambda q:(q[0]-mx)*ux+(q[1]-my)*uy),min(wp,key=lambda q:(q[0]-mx)*ux+(q[1]-my)*uy)]
    # The tip is the end clearly farther from the hand (a sword held by its hilt); for a weapon held near its middle
    # (a staff) both ends are about as far, so the upper end is the top.
    d0,d1=(math.hypot(q[0]-fx,q[1]-fy) for q in ends)
    tip=ends[0] if d0-d1>=3 else ends[1] if d1-d0>=3 else min(ends,key=lambda q:q[1])
    if (tip[0]-mx)*ux+(tip[1]-my)*uy<0:ux,uy=-ux,-uy
    # Grip: the hand's centre moved onto the weapon line (so the weapon passes through the fist).
    t=(fx-mx)*ux+(fy-my)*uy;gx=round(mx+t*ux);gy=round(my+t*uy)
    ang=math.degrees(math.atan2(ux,-uy))%360
    for a in (0,90,180,270,360):
        if abs(ang-a)<9:ang=a%360
    return [''.join(r) for r in g],[gx,gy,round(ang)]

# ---------- Empty hand (character lane, owner Nov 28) ----------
# With no weapon, the cut frames left the weapon arm sticking straight out with a one-pixel hand: a stub (Ranger and
# Paladin worst). The Monk's hands read naturally (arm hanging at the side; a 2x2 fist on the punch), so empty-hand
# frames copy him: standing and walking, the arm hangs beside the body and mirrors the class's own off arm; strike
# frames end in a 2x2 fist; the knights' leftover guard pixels go. Casters' cast poses keep their open reaching hand.
# Stored as PLAYER15[id].e, used by js/render.js only when no weapon is drawn.
def hang(id,rows):
    """Standing body with the weapon arm hanging at the side instead of held out."""
    g=[list(r) for r in rows]
    def put(x,y,c):
        if 0<=y<len(g) and 0<=x<len(g[0]):g[y][x]=c
    if id in KNIGHTS:          # bare arm down column 9: shoulder, arm, bracer, then the hand beside the belt
        put(10,7,'.');put(11,7,'.');put(9,9,'S');return [''.join(r) for r in g],[9,9]
    if id=='ranger':           # the arm held out at row 6 drops to a sleeve down column 10, hand at the belt (like his left)
        for x in (10,11,12):put(x,6,'.')
        put(10,7,'N');put(10,8,'N');put(10,9,'S');return [''.join(r) for r in g],[10,9]
    if id=='rogue':
        put(10,7,'.');put(11,7,'.');put(10,8,'N');put(10,9,'S');return [''.join(r) for r in g],[10,9]
    # Robe casters: the hand row is the one with the hand at columns 10-11; the sleeve drops down column 10 (shade
    # colour, mirroring the lit sleeve on the left) and the hand hangs below it, level with the left hand.
    hr=next(y for y,r in enumerate(rows) if r[10:12]=='sS')
    put(11,hr,'.');put(10,hr-1,'d');put(10,hr,'d');put(10,hr+1,'S');return [''.join(r) for r in g],[10,hr+1]

def unguard(id,rows):
    """Knights: the sword cut left a few guard pixels right of the belt (column 10+, row 9 down)."""
    if id not in KNIGHTS:return rows
    return [r if y<9 else r[:10]+r[10:].replace('y','.') for y,r in enumerate(rows)]

def fist(id,rows):
    """Strike frame: the arm ends in a 2x2 fist, like the Monk's punch."""
    g=[list(r) for r in unguard(id,rows)];W=len(g[0])
    if id=='ranger':           # the bow-draw arm is very long; a punch is shorter: arm two pixels, then the fist
        r=next(y for y,row in enumerate(rows) if 'yyy' in row[9:])
        for x in range(11,W):g[r][x]='.'
        xe=12
    else:
        r=max(range(len(g)),key=lambda y:max([x for x,c in enumerate(g[y]) if c in 'sS']+[-1]))
        xe=max(x for x,c in enumerate(g[r]) if c in 'sS')
    for x in (xe-1,xe):g[r][x]='S' if g[r][x]=='.' else g[r][x];g[r+1][x]='S'
    return [''.join(r) for r in g]

def empty_set(id,d,poses,idle):
    """Empty-hand frames for one class (None when nothing changes: the Monk's fists, the Bard's lute)."""
    if id=='monk':return None
    o1=lambda m:m and [m[0]+1,m[1]+1]
    if id=='bard':   # same body; with no rapier the slash ends in a fist
        e={'s':grid(idle),'a':grid(step(idle,0)),'b':grid(step(idle,1)),'p':{'main':[grid(poses['main'][0][0]),grid(fist(id,poses['main'][1][0]))]},'g':{'s':None},'pg':{'main':[o1(g) for g in BARD_GRIP['main']]}}
        ps=PS.shared(sys.modules[__name__],id,idle);e['p'].update(ps);e['pg'].update({k:[None]*len(v) for k,v in ps.items()})   # v0.243 shared punch set
        return e
    h,hp=hang(id,idle);mid=len(grid(h)[0])//2
    e={'s':grid(h),'a':grid(step(h,0)),'b':grid(step(h,1)),'p':{},'g':{'s':o1(hp)},'pg':{}}
    for name,fr in poses.items():
        if name=='cast':continue   # open hand reaching out to cast: reads fine without a staff
        ps,pg=[],[]
        for i,(r,_) in enumerate(fr):
            c,m=cut(id,r)
            if c==idle:ps.append(grid(h));pg.append(o1(hp))                      # wind-up that is just the standing body
            elif i==len(fr)-1:ps.append(grid(fist(id,c)));pg.append(o1(m))  # strike: a fist
            else:ps.append(grid(unguard(id,c)));pg.append(o1(m))
        e['p'][name]=ps;e['pg'][name]=pg
    if id=='ranger':e['p']['main']=[grid(throw_up(h)),grid(throw_out(cut(id,poses['main'][1][0])[0]))]
    if id=='rogue':   # bare hands: the near hand comes up to the guard, the far fist jabs (2x2), then the near fist raised, over and down
        jab=grid(rogue_jab(idle,d['act'],True))
        e['p']['main']=[grid(idle),jab];e['pg']['main']=[[2,10],[14,10]]
        e['p']['dbl']=[grid(idle),jab,grid(rogue_lift(idle)),grid(rogue_over(idle,d['act'],True)),grid(rogue_down(idle,d['act'],True))]
        e['pg']['dbl']=[[2,10],[14,10],[11,4],[14,6],[14,7]]
        e['ph']=ROGUE_PH;e['oh']=ROGUE_OH
        # v0.243 (owner): with no off-hand item the second blow is an uppercut, not the raised fist driven down (pdblb)
        e['p']['pdblb']=[grid(idle),jab,grid(PS.r_low(idle)),grid(PS.r_rise(sys.modules[__name__],idle,d['act'])),grid(PS.r_upper(sys.modules[__name__],idle,d['act']))]
        e['pg']['pdblb']=PS.ROGUE_UPPER_PG
    # v0.243: the shared bare-handed punch set (p1 straight, p2 body shot, p3 cross; tools/punch_set.py)
    ps=PS.shared(sys.modules[__name__],id,idle if id=='bard' else h)
    e['p'].update(ps);e['pg'].update({k:[None]*len(v) for k,v in ps.items()})
    return e

# Ranger with no bow (owner, Nov 28): Shoot becomes a thrown rock. Wind-up: the hanging arm comes up beside the head with
# the rock; release: the arm reaches out toward the target, hand open (js/anim.js flies the rock from that hand).
def throw_up(h):
    g=[list(r) for r in h];g[8][10]='.';g[9][10]='.';g[6][10]='N';g[5][10]='S';g[4][10]='S'
    return [''.join(r) for r in g]
def throw_out(c):
    g=[list(r) for r in c];r=next(y for y,row in enumerate(c) if 'yyy' in row[9:])
    for x in range(13,len(g[r])):g[r][x]='.'
    g[r][12]='S';return [''.join(r) for r in g]

# ---------- Off hand (character lane, owner Nov 28: what's in the off hand is a real item that shows and comes off) ----------
# Knights: the shield is cut out of every frame; with no off-hand item the left arm hangs bare at the side (mirroring the
# sword arm). Shields show again only when one is equipped (white and green: today's plank shield; blue: an iron band
# across the middle, owner's look ladder). Rogue: the left-hand knife shows only with a parrying blade equipped.
def is_shield(c,y,H):return c in 'oIi' or (c=='O' and y<H-4)
def no_shield(rows):
    g=[list(r) for r in rows];H=len(g)
    ii=[(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c=='i']
    xi=min(x for x,_ in ii) if ii else None
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if is_shield(c,y,H) and (xi is None or x<=xi):g[y][x]='.'
    top=next(y for y,r in enumerate(rows) if 'n' in r);xa=xi-1
    for k,c in enumerate('ssxS'):g[top+k][xa]=c                 # bare left arm and hand, like the sword arm
    for _,y in ii:
        if g[y][xi]=='.':g[y][xi]='y' if y==top+3 else 'H'     # the tunic's lit edge where the shield rim was; the belt runs on
    return [''.join(r) for r in g]
def banded(rows):
    # Blue shield (owner's look ladder): an iron band across the shield's middle row (the boss row, 'I').
    g=[list(r) for r in rows]
    for y,r in enumerate(rows):
        if 'I' in r:
            for x,c in enumerate(r):
                if c in 'oO' and x<r.index('i'):g[y][x]='z'
    return [''.join(r) for r in g]
def no_quiver(rows):return [''.join('.' if (c in 'Wo' and x<=2 and y<=3) else c for x,c in enumerate(r)) for y,r in enumerate(rows)]  # Ranger: the quiver over his shoulder
def no_knife(rows):return [''.join('.' if (c=='l' and x<=2) else c for x,c in enumerate(r)) for r in rows]
# Bard with a lute equipped (owner, Nov 28): calm, the lute is in his hands (the old lute body, L); a song change shows a
# short strum (pose 'strum'); in a fight the lute is slung on his back (B: only the ends peek out behind him, the round
# body low on his left, the head over his right shoulder) and his hand is free for the rapier (or a fist).
LUTE_BACK=[(0,9,'o'),(0,10,'o'),(0,11,'Q'),(1,12,'o'),(9,4,'o'),(10,3,'o'),(10,2,'Q'),(11,2,'Q')]
def back_lute(rows):
    g=[list(r) for r in rows]
    for x,y,c in LUTE_BACK:
        if 0<=y<len(g) and 0<=x<len(g[y]) and g[y][x]=='.':g[y][x]=c
    return [''.join(r) for r in g]
OFFHAND_CUT={'warrior':no_shield,'paladin':no_shield,'shadowknight':no_shield,'rogue':no_knife,'ranger':no_quiver}

def make(id):
    """One class's frame set (s, a, b, poses, grips, and the empty-hand set e), drawn through CUT[0]."""
    d,poses=frames(id)
    idle,gi=cut(id,d['idle']);rest=idle
    if id=='rogue':rest=hang(id,idle)[0];gi=ROGUE_FAR   # standing: both arms hang, the main dagger in the far hand blade down
    s=grid(rest);mid=len(s[0])//2
    o1=lambda m:m and [m[0]+1,m[1]+1,m[2]]+([m[3]+1,m[4]+1] if len(m)>3 else [])   # the outline adds one pixel on every side; [3:5] = a bow's string hand
    o={'s':s,'a':grid(step(rest,0)),'b':grid(step(rest,1)),'p':{},'x':{},'g':{'s':o1(gi)},'pg':{}}
    for name,fr in poses.items():
        cs=[cut(id,r) for r,_ in fr]
        if id=='bard' and name in BARD_GRIP:cs=[(r,BARD_GRIP[name][i]) for i,(r,_) in enumerate(cs)]
        if id=='shaman' and name in SPEAR_GRIP:cs=[(r,SPEAR_GRIP[name][i]) for i,(r,_) in enumerate(cs)]
        if id=='cleric' and name=='main':cs=[(r,SWAT_GRIP[i]) for i,(r,_) in enumerate(cs)]
        if id=='rogue' and name in ROGUE_PG:cs=[(r,ROGUE_PG[name][i]) for i,(r,_) in enumerate(cs)]   # the main dagger in the far hand
        if id in TILT and name in TILT[id]:cs=[(r,m and [m[0],m[1],TILT[id][name][i]]) for i,(r,m) in enumerate(cs)]
        if id=='paladin' and name in ('main','skill'):cs[1]=pal_level(*cs[1])
        if id=='ranger' and name=='main':cs[0]=(cs[0][0],cs[0][1]+list(RANGER_DH))   # draw frame: + the string hand
        o['p'][name]=[grid(r) for r,_ in cs];o['x'][name]=[mid+sh for _,sh in fr];o['pg'][name]=[o1(m) for _,m in cs]
    # Owner (Nov 28): a weapon keeps its picture in every frame. Frames listed in LEAN lean the weapon (js/render.js turns it
    # by whole quarter turns only, then slides each row sideways by its distance from the hand) instead of turning it pixel
    # by pixel, which redrew the Magician's scepter and bent the Shadow Knight's sword on the hack.
    if id in LEAN:
        o['lean']={k:[1]*len(o['p'][k]) for k in LEAN[id] if k in o['p']}
        if 's' in LEAN[id]:o['lean']['s']=1   # standing and walking frames too (the Bard's rapier at his hip, 236 degrees)
    if id in TILT:o.setdefault('lean',{}).update({k:[2]*len(o['p'][k]) for k in TILT[id] if k in o['p']})
    if id in FRONT:o['wf']=1
    if id=='rogue':o['wf']=2   # his main dagger is drawn whole over the body (js/render.js withWeapon front 2)
    if id in POSE_T:o['t']=POSE_T[id];o['hit']=POSE_HIT[id]
    if id=='rogue':o['ph']=ROGUE_PH;o['oh']=ROGUE_OH
    if id=='monk':   # v0.243: the Monk's combo (tools/punch_set.py): p1 is his own straight punch, then the body shot and the cross
        mp,mph=PS.monk(sys.modules[__name__],PD);o['p']['p1']=o['p']['main'];o['p'].update(mp);o['ph']=mph
        o['pg'].update({k:[None,None] for k in ('p1','p2','p3')})
        # v0.245: every Monk ability's own move (tools/monk_moves.py), played in place of the next punch (js/anim.js
        # monkMove). Frames carry their own anchor (x), rows below the feet (by), scroll hand (ph), timing (t), hit frames
        # (hit) and the leaps' travel (tr); nl = keep the move's own legs while walking (a kick or a fall can't take the
        # walk cycle's legs).
        o.setdefault('t',{});o.setdefault('hit',{});o['by']={};o['nl']={};o['tr']=dict(MM.TRAVEL)
        for k,m in MM.build().items():
            o['p'][k]=m['f'];o['x'][k]=m['x'];o['pg'][k]=[None]*len(m['f']);o['ph'][k]=m['ph']
            o['t'][k]=m['t'];o['hit'][k]=m['hit'];o['nl'][k]=1
            if any(m['by']):o['by'][k]=m['by']
    e=empty_set(id,d,poses,idle)
    if e:o['e']=e
    for k in (e['p'] if e else {}):   # bare-only poses take their anchor columns here (variant sets carry no x of their own)
        if k not in o['x']:o['x'][k]=o['x']['dbl'] if k=='pdblb' else [mid,mid+1]
    for k in ('p1','p2','p3'):   # every class: a variant set may have a pose the base set lacks (knights cross only without the shield)
        if k not in o['x']:o['x'][k]=[mid,mid+1]
    return d,o
LEAN={'shadowknight':('main',),'bard':('s','main','strum')}   # leaned (rows slid sideways): the hack and the rapier, as the owner approved them
# Tilted (owner, Nov 28: "the angle of the staff doesn't read, it has to be tilted"): the weapon is drawn as a straight
# slanted line with an even step pattern (js/render.js tiltRows), at angles that land on a clean step: 45 = 1:1, 27 = 1:2
# (one pixel across every two along), 76 = 1:4. Angles per pose frame, replacing the measured ones.
TILT={# Magician: no tilt (owner, Nov 29: he holds and casts his scepter exactly like the Necromancer's staff)
      'warrior':{'main':[27,117]},             # raise, then the slash forward ending just below level
      'paladin':{'main':[27,90],'skill':[27,90]},     # raise, then the smash stops halfway (owner, Nov 29: 135 looked like hitting the
                                                      # ground): the mace level, straight out at chest height onto the target's head or body
      'shaman':{'main':[76,90]}}               # spear pulled back, point a little up; then driven straight out
def pal_level(rows,m):
    """Paladin's level smash (owner, Nov 29): the mace runs straight out of the fist along the arm's own row, so it sits level
    and even (its head centred on that row), and the old sword's guard pixels left past the fist (hidden under the slanted
    mace before) go."""
    r=next(y for y,row in enumerate(rows) if 'SS' in row[9:]);x=rows[r].rindex('S')
    g=[list(row) for row in rows]
    for y in range(r-1,r+2):
        for k in range(x+1,len(g[y])):
            if g[y][k]=='y':g[y][k]='.'
    return [''.join(row) for row in g],[x,r,90]
FRONT=('magician',)   # owner (Nov 28): the scepter's head hid behind his tall hat; the weapon above the hand is drawn in front
def body(o):return {k:o[k] for k in ('s','a','b','p','g','pg','ph','oh') if k in o}   # a variant set carries its own grips (the empty hand's differ)
def build():
    out={}
    for id in PD.P.ORDER:
        CUT[0]=None;d,o=make(id)
        pal={k:v for k,v in d['pal'].items() if v and len(k)==1}
        sets=[o]+([o['e']] if 'e' in o else [])
        # Off-hand variants (owner, Nov 28): n = no off-hand item, ne = no off-hand and no weapon; band / bande = a blue
        # shield (iron band). Picked in js/render.js (mkRags) from what is equipped.
        for key,f in ((('n',OFFHAND_CUT[id]),) if id in OFFHAND_CUT else ())+((('band',banded),) if id in KNIGHTS else ()):
            CUT[0]=f;_,v=make(id);CUT[0]=None
            o[key]=body(v);sets.append(o[key])
            if 'e' in v:o[key+'e']=body(v['e']);sets.append(o[key+'e'])
        if id=='bard':
            CUT[0]=back_lute;_,v=make(id);CUT[0]=None
            o['B']=body(v);sets.append(o['B'])
            if 'e' in v:o['Be']=body(v['e']);sets.append(o['Be'])
            li=PD.D['bard']['idle'];o['L']={'s':grid(li),'a':grid(step(li,0)),'b':grid(step(li,1)),'p':{'strum':[grid(PD.D['bard']['act']),grid(li)]}}
            sh=[SHEATH['bard'][0]+1,SHEATH['bard'][1]+1,SHEATH['bard'][2]];o['pg']['strum']=[sh,sh];o['lean']['strum']=[1,1];o['x']['strum']=[len(o['s'][0])//2]*2
            sets.append(o['L'])
        used=set()
        for st in sets:
            for g in [st['s'],st['a'],st['b']]+[g for fr in st['p'].values() for g in fr]:used|=set(''.join(g))
        o['c']={k:v for k,v in pal.items() if k in used}
        if 'z' in used:o['c']['z']='#7c828e'   # shield iron band
        if 'u' in used and id=='monk':o['c']['u']=MM.D.PAL['u']   # Hundred Fists' pale after-image fists
        out[id]=o
    return out

if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
    data=build();path='js/data/sprites.js';src=open(path).read()
    head=('// PLAYER15_START (written by tools/player_frames.py, do not edit by hand)\n'
          '// Player bodies with attack poses (character lane, Nov 27; owner OK\'d draft 2 for all 14 classes). s = standing,\n'
          '// a/b = a foot lifted, p = poses {main: auto attack, skill: abilities, cast: spells} as [wind-up, strike],\n'
          '// x = the column that lines up with the standing body\'s middle, c = colours. Used ahead of RAG15.\n'
          '// Weapon layer (Nov 27): the old weapon is cut out; g.s / pg = [grip x, grip y, angle clockwise from up] per frame\n'
          '// (null = nothing in that hand), where js/render.js puts the equipped weapon (js/data/weapons.js).\n')
    txt='const PLAYER15={\n'+',\n'.join('  %s:%s'%(k,json.dumps(v,separators=(',',':'))) for k,v in data.items())+'\n};\n'
    txt+='// PLAYER15_END\n'
    block=head+txt
    if 'PLAYER15_START' in src:src=re.sub(r'// PLAYER15_START.*?// PLAYER15_END\n',lambda m:block,src,flags=re.S)
    else:src=src.rstrip('\n')+'\n'+block
    open(path,'w').write(src)
    print('wrote PLAYER15 for',len(data),'classes')
