# Monk moves into the game (Art lane, v0.245; owner on the v0.243 draft: "Everything on the Monk looks fantastic", build
# them all live). Used by tools/player_frames.py (run that, not this): every Monk ability's move as PLAYER15.monk poses.
# The drawing is tools/monk_moves_draft.py (pixel by pixel at 15x18, the owner-approved frames), with his two changes:
#   - Crane Kick: no more hands up first and the crane stance after. Leap in, two kicks in the air (a mid kick, then a
#     high kick) with both arms held straight up the whole time, then land.
#   - Feign Death breathes (chest rises a pixel every half second); Still Water lies perfectly still (the draft had it the
#     other way round). Both lie with the hands at the sides.
# Each move plays in place of the next punch (js/anim.js monkMove), then the punch cycle carries on. Frames come out as
# outlined grids with their own anchor column (ax: the standing body's middle, fill column 6), how far they reach below
# the feet (by), the scroll hand per frame (ph: the scroll is the off-hand layer, never drawn into the body), seconds per
# frame (t), which frames land a hit (hit) and, for the leaps, how far back toward the start each frame is drawn (tr).
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import monk_moves_draft as D
from monk_moves_draft import Fr,upper,legs,arm,fist,scroll,guard,fk_crouch,fk_chamber,fk_land

# ---------- Crane Kick (redo, owner Nov 29): both arms straight up through two kicks in the air ----------
def arms_up(f,dy):
    """Both arms raised straight overhead: the front fist (2x2) high past the head, the scroll hand upright above the
    back shoulder (the scroll held up like a baton)."""
    arm(f,[(9,7+dy),(10,6+dy),(11,5+dy),(11,4+dy),(11,3+dy)]);fist(f,11,1+dy)
    arm(f,[(2,7+dy),(1,6+dy),(0,5+dy),(0,4+dy),(0,3+dy)]);f.put(0,2+dy,'W');scroll(f,0,2+dy,90)
def tuck_back(f,dy):
    """The other leg tucked up under him (knee bent, boot back)."""
    f.px([(4,12+dy),(5,12+dy),(4,13+dy),(5,13+dy),(3,14+dy),(4,14+dy)],'w');f.px([(2,15+dy),(3,15+dy)],'O')
def ck_jump(dy=-3):
    """Off the ground, knee chambered, the arms going straight up."""
    f=Fr();upper(f,0,dy);arms_up(f,dy)
    legs(f,[3,3,2,2],[0],top=12+dy);f.d.pop((0,12+dy),None);f.d.pop((1,12+dy),None)   # back leg hangs, toe pointed (as fk_chamber)
    for x in (6,7,8):f.put(x,12+dy,'w');f.put(x,13+dy,'w')                             # front thigh level, knee forward
    f.px([(8,14+dy),(9,14+dy),(8,15+dy)],'w');f.px([(9,15+dy),(9,16+dy),(8,16+dy)],'O');return f
def ck_kick1(dy=-3):
    """First kick: the front leg snaps straight out at hip height, sole forward."""
    f=Fr();upper(f,0,dy);arms_up(f,dy)
    for x in range(6,13):f.put(x,12+dy,'w');f.put(x,13+dy,'w')
    f.px([(13,11+dy),(13,12+dy),(13,13+dy),(14,12+dy),(14,13+dy)],'O');tuck_back(f,dy);return f
def ck_switch(dy=-4):
    """Between the kicks, a little higher: both knees pulled up."""
    f=Fr();upper(f,0,dy);arms_up(f,dy)
    for x in (6,7,8):f.put(x,12+dy,'w');f.put(x,13+dy,'w')
    f.px([(8,14+dy),(9,14+dy)],'w');f.px([(8,15+dy),(9,15+dy)],'O');tuck_back(f,dy);return f
def ck_kick2(dy=-4):
    """Second kick, higher: the leg drives up on a diagonal, the boot at chest height."""
    f=Fr();upper(f,0,dy);arms_up(f,dy)
    for x,y in ((6,12),(7,12),(8,11),(9,11),(10,10),(11,10)):f.put(x,y+dy,'w');f.put(x,y+1+dy,'w')
    f.px([(12,8+dy),(12,9+dy),(12,10+dy),(13,9+dy),(13,10+dy)],'O');tuck_back(f,dy);return f

# ---------- the moves: key -> [(frame, seconds, lands a hit)] ----------
LIE_BACK=4   # lying, he is moved this far back from where he stood (he fell backwards): at melee range his boots stay clear of the mob
def back(f,n=LIE_BACK):
    f.d={(x-n,y):c for (x,y),c in f.d.items()}
    if f.sc:f.sc=(f.sc[0]-n,f.sc[1],f.sc[2])
    return f
def lie_still():return back(D.fd_lie(0))
def lie_breath():
    """The breath in: the chest (columns 7-10) rises one pixel, the arm lying on it riding up with it; his back and the
    ground line stay where they are, so only the top of the chest moves."""
    f=D.fd_lie(0);top=11;d=f.d
    for x in range(7,11):
        a,b=d.get((x,top+1)),d.get((x,top+2))
        if a:d[(x,top)]=a
        if b:d[(x,top+1)]=b
    return back(f)
MOVES={
 'mend':[(D.mend_in,0.1,0),(lambda:D.mend_pray(0),0.22,0),(lambda:D.mend_pray(1),0.26,0),(lambda:D.mend_pray(0),0.12,0),(D.mend_in,0.08,0)],
 'fk':[(fk_crouch,0.06,0),(fk_chamber,0.08,0),(D.fk_kick,0.18,1),(fk_land,0.1,0)],
 'tl':[(fk_crouch,0.06,0),(fk_chamber,0.08,0),(D.tl_knee,0.18,1),(fk_land,0.1,0)],
 'ck':[(fk_crouch,0.06,0),(ck_jump,0.07,0),(ck_kick1,0.14,1),(ck_switch,0.06,0),(ck_kick2,0.16,1),(fk_land,0.1,0)],
 'fd':[(D.fd_stagger,0.1,0),(D.fd_buckle,0.1,0)],          # the fall; then he lies there (fdl) until he gets up
 'fdl':[(lie_still,0.5,0),(lie_breath,0.5,0)],               # lying: 0 still (Still Water), 0/1 swapping = breathing (Feign Death)
 'fdup':[(D.fd_buckle,0.12,0)],                              # up through the crouch
 'ps':[(D.ps_rise,0.08,0),(D.ps_palm,0.22,0)],               # Perfect Split: springs up into the palm thrust (the stun)
 'ls':[(D.ls_drop,0.08,0),(D.ls_sweep,0.2,1),(D.ls_up,0.1,0)],
 'fl':[(D.fl_tuck,0.05,0),(lambda:D.jab(True,7),0.07,1),(D.fl_tuck,0.03,0),(lambda:D.jab(False,8),0.07,1),(D.fl_tuck,0.03,0),
       (lambda:D.jab(True,9),0.07,1),(D.fl_tuck,0.03,0),(lambda:D.jab(False,6),0.07,1),(D.fl_tuck,0.03,0),(lambda:D.jab(True,8),0.1,1)],
 'hf':[(D.fl_tuck,0.05,0),(lambda:D.hf(True,7,[]),0.05,1),(lambda:D.hf(True,9,[7]),0.05,1),(lambda:D.hf(True,6,[9,7]),0.05,1),
       (lambda:D.hf(True,8,[6,9]),0.05,1),(lambda:D.hf(True,10,[8,6]),0.05,1),(lambda:D.hf(True,7,[10,8]),0.05,1),
       (lambda:D.hf(True,8,[7,10]),0.1,1),(D.fl_tuck,0.06,0)],
 'wf':[(D.wf_turn,0.04,0)]+[x for i in range(6) for x in
       [(((lambda h=[7,8,9,7,8,9][i]:D.jab(True,h)) if i%2==0 else (lambda h=[7,8,9,7,8,9][i],i=i:D.mirror(D.jab(i%4==1,h)))),0.07,1)]
       +([(D.wf_turn,0.04,0)] if i<5 else [])],
 'df':[(D.df_cross,0.1,0),(D.df_parry1,0.1,0),(D.df_parry2,0.1,0),(D.df_guard,0.3,0)],
 'ds':[(D.ds_coil,0.16,0),(D.ds_kick,0.2,1),(D.ds_recover,0.14,0)],
}
# The leaps (Flying Kick, Tiger Leap, Crane Kick) travel with the dash: the game moves you at the press, so each early frame
# is drawn this share of the way back toward where you jumped from (crouch at the start, the chamber half way, then there).
TRAVEL={'fk':[1,0.55],'tl':[1,0.55],'ck':[1,0.55]}

def beats(key):
    """Seconds from the press to each landing (the start of each hit frame), for the ability's beat in js/data/classes.js."""
    out=[];e=0
    for _,t,h in MOVES[key]:
        if h:out.append(round(e,2))
        e+=t
    return out

def grid(f):
    """One frame as outlined rows plus its anchor column, rows below the feet, and the scroll hand [x, y, turn]."""
    d=D.outline(f.d)
    xs=[x for x,_ in d];ys=[y for _,y in d]
    x0=min(min(xs),-1);x1=max(max(xs),13);y0=min(min(ys),-1);y1=max(max(ys),16)   # never smaller than the standing box
    rows=[''.join(d.get((x,y),'.') for x in range(x0,x1+1)) for y in range(y0,y1+1)]
    ph=[f.sc[0]-x0,f.sc[1]-y0,f.sc[2]] if f.sc else None
    return rows,6-x0,y1-16,ph

def build():
    """{key: {f: [rows...], x: [ax...], by: [...], ph: [...], t: [...], hit: [frame indexes]}} for PLAYER15.monk."""
    out={}
    for k,seq in MOVES.items():
        g=[grid(fn()) for fn,_,_ in seq]
        out[k]={'f':[r for r,_,_,_ in g],'x':[a for _,a,_,_ in g],'by':[b for _,_,b,_ in g],'ph':[p for _,_,_,p in g],
                't':[t for _,t,_ in seq],'hit':[i for i,(_,_,h) in enumerate(seq) if h]}
    return out

if __name__=='__main__':
    for k in MOVES:print(k,'beats',beats(k),'move %.2fs'%sum(t for _,t,_ in MOVES[k]))
