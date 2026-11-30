# Bare-handed punch set (Art lane, v0.243; owner's v0.242 answers: "one shared bare-handed punch set for every class, the
# Monk included; weapons change the animations once you hold one"). Used by tools/player_frames.py (run that, not this).
# Every class with no weapon shown punches the same three moves on its main attack, one per swing in turn (js/anim.js
# punchPose): p1 straight (wind-up, strike), p2 low body shot, p3 off-hand cross (the far hand across the chest and out,
# the near fist up at the chin guard; the Monk's scroll stays in his crossing fist, everyone else crosses empty-handed).
# The Rogue's bare Stab (no off-hand item) is a one-two: today's cross, then an uppercut (pdblb, take B of the draft).
# The Monk keeps the exact combo frames the owner approved (his p1 is his own straight punch); every other class gets the
# same moves drawn on its own body by shared() below, with the same rules:
#   - strikes step in: the upper body moves one column forward and the legs take the shared melee stance;
#   - every punch ends in the shared 2x2 fist, two pixels of arm (sleeve, then skin) past the body's front edge;
#   - straight at the shoulder row, body shot two rows lower, cross one row under the shoulder.
# v0.245 (owner, Nov 29: "they're wearing a robe ... that bare arm looks awkward"): a class whose arms are sleeved (robes,
# tunics, leather) punches with its sleeve: every punching arm is drawn in sleeve colours, two rows deep (the lit sleeve,
# its shade under it), and only the fist is skin; on the strike frame the fist is a touch bigger, 2 wide and 3 tall (lit
# skin over a row of shade skin), so it reads as a fist coming at you. Bare-armed bodies (Warrior, Paladin, Shadow
# Knight; the Monk's own frames) keep the bare skin arm and the 2x2 fist.
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))

def G(rows):return [list(r) for r in rows]
def S(g):
    n=max(len(r) for r in g);return [''.join(r).ljust(n,'.') for r in g]
def put(g,x,y,c):
    while len(g[y])<=x:g[y].append('.')
    g[y][x]=c
def fist2(g,x,y,c):
    """The shared 2x2 fist (top-left at x, y)."""
    for a,b in ((x,y),(x+1,y),(x,y+1),(x+1,y+1)):put(g,a,b,c)
def punch_arm(g,front,y,arm,fc,fy=None):
    """Shared punch: arm pixels from the body's front edge (front = first column past the body), then the 2x2 fist
    right after them, its top row at fy (default: the arm's row). arm = colours from the shoulder outward."""
    for i,c in enumerate(arm):put(g,front+i,y,c)
    fist2(g,front+len(arm),y if fy is None else fy,fc)

def fist_big(g,x,y,c='S',sh='s'):
    """The impact fist (v0.245): 2 wide, 3 tall, centred on the arm's row y (lit skin, a row of shade skin at the bottom)."""
    for a in (x,x+1):put(g,a,y-1,c);put(g,a,y,c);put(g,a,y+1,sh)
def sleeve_punch(g,front,y,n,SL,SD):
    """A sleeved arm out from the body's front edge: n pixels of lit sleeve on row y with its shade under them, then the
    impact fist."""
    for i in range(n):put(g,front+i,y,SL);put(g,front+i,y+1,SD)
    fist_big(g,front+n,y)

# ---------- Every class but the Monk: the same moves on its own body ----------
ARMCH='sSxNnHd'   # sleeve, skin and bracer letters an arm is drawn with
def _hand(g,front):
    """The front (near) or back (far) hand on the standing body: the lowest skin pixel well right (left) of the middle."""
    mid=len(g[0])//2;best=None
    for y in range(6,min(13,len(g))):
        for x,c in enumerate(g[y]):
            if c in 'Ss' and (x>=mid+2 if front else x<=mid-3):
                if best is None or y>best[1] or (y==best[1] and (x>best[0] if front else x<best[0])):best=(x,y)
    return best
def _arm(g,h):
    """The arm above a hand: that column, up from the hand while it is sleeve or skin. Top to bottom (the hand last)."""
    x,y=h;px=[]
    while y>=0 and x<len(g[y]) and g[y][x] in ARMCH:px.append((x,y));y-=1
    return px[::-1]
def _front(g,y):return max(x for x,c in enumerate(g[y]) if c!='.')+1   # first column past the body on row y
def shared(F,id,h):
    """p1-p3 for one class (fill frames outlined, so ready for PLAYER15), from its bare standing body h (both arms hanging).
    F = tools/player_frames (its CUT[0] says which off-hand variant is being built)."""
    cut=F.CUT[0]
    if cut in (F.no_shield,F.no_knife,F.no_quiver,F.banded):h=cut(h)   # draw on the variant's own body, then outline as is
    post=F.back_lute if cut is F.back_lute else (lambda r:r)               # the Bard's lute slung on his back goes on last
    fin=lambda g:F.outline(post(S(g)))
    g0=G(S(h));fh=_hand(g0,True)
    if not fh:return {}
    fa=_arm(g0,fh);T=fa[0][1];ch=[g0[y][x] for x,y in fa][:-1] or ['s']
    arm=lambda i:ch[i] if i<len(ch) else 's'          # the arm's own letters from the shoulder down, skin past them
    bh=_hand(g0,False);ba=_arm(g0,bh) if bh else []
    # Sleeved arms (v0.245): the far arm's sleeve letter is the lit sleeve, the near arm's the shade; bare arms stay skin.
    sleeved=any(c not in 'sSx' for c in ch)
    SD=ch[0];SL=next((g0[y][x] for x,y in ba if g0[y][x] not in 'sSx'),SD) if sleeved else 's'
    if sleeved:arm=lambda i:SD                       # a sleeved arm is sleeve all the way to the fist
    for x,y in fa:g0[y][x]='.'
    fe=_front(g0,T);L=F.leg_rows(h)
    def legs(g,sh,strike):return G(F.legs_into(S(g),h,sh,(F.STANCE_STEP if strike else F.STANCE_EASE)[L]))
    def strike_body(no_back=False):
        """Upper body one column forward, the near arm gone (and the far arm, for the cross)."""
        g=[['.']+r[:] for r in g0]
        if no_back:
            for x,y in ba:g[y][x+1]='.'
        return g
    out={}
    # p1 straight: wind-up = the standing body; strike = the near arm straight out at the shoulder row.
    s=strike_body()
    if sleeved:sleeve_punch(s,fe+1,T,2,SL,SD)
    else:punch_arm(s,fe+1,T,[arm(0),'s'],'S')
    out['p1']=[F.outline(post(S(G(h))))]+[fin(legs(s,1,1))]
    # p2 body shot: wind-up = the near fist drawn back low beside the belt; strike = driven out two rows lower.
    w=[r[:] for r in g0]
    for i in range(3):put(w,fe,T+i,arm(i))
    fist2(w,fe,T+3,'S')
    s=strike_body();put(s,fe+1,T,arm(0));put(s,fe+1,T+1,arm(1))
    if sleeved:sleeve_punch(s,fe+1,T+2,2,SL,SD)
    else:punch_arm(s,fe+1,T+2,[arm(2),'s'],'S')
    out['p2']=[fin(legs(w,0,0)),fin(legs(s,1,1))]
    # p3 off-hand cross (needs a free far arm: knights' raw shield frames have none, so they skip it).
    if ba:
        bx,bT=ba[0];bc=[g0[y][x] for x,y in ba][:-1] or ['s']
        w=[r[:] for r in g0]
        for x,y in ba:w[y][x]='.'
        put(w,fe,T,arm(0));put(w,fe+1,T,arm(1) if sleeved else 's');fist2(w,fe+1,T-2,'S')          # near fist up at the chin guard
        put(w,bx,bT,bc[0]);put(w,max(0,bx-1),bT+1,bc[1] if len(bc)>1 else (SL if sleeved else 's'));put(w,max(0,bx-1),bT+2,'S')   # far hand drawn back
        s=strike_body(True);y=T+1
        x0=min(x for x,c in enumerate(s[y]) if c!='.')
        for x in range(x0,fe+1):s[y][x]=SL                                      # forearm across the chest (sleeve, or skin)
        for x in range(x0+1,fe):
            if s[y+1][x] in 'nNH':s[y+1][x]='d'                                 # its shadow on the clothes
        if sleeved:sleeve_punch(s,fe+1,y,2,SL,SD)
        else:punch_arm(s,fe+1,y,['s','s'],'S')
        put(s,fe+1,T,arm(0));fist2(s,fe+1,T-2,'S')                             # near fist stays up at the guard
        out['p3']=[fin(legs(w,0,0)),fin(legs(s,1,1))]
    return out

# ---------- Rogue: the bare Stab's second blow is an uppercut (owner picked take B) ----------
def near_off(g,x0):
    for y in range(5,12):
        for x in range(x0,len(g[y])):
            if g[y][x] in 'SsNly':g[y][x]='.'
def r_low(idle):
    """Frame 2: the near fist dropped to the hip (sleeve down his front), knees still, loading the uppercut."""
    g=G(idle);near_off(g,10);put(g,10,7,'N');put(g,10,8,'N');fist2(g,10,9,'S');return S(g)
def r_rise(F,idle,act):
    """Frame 3 (lunging): the fist swinging forward and up from the hip, at the belt line (the forearm in his sleeve, v0.245)."""
    g=F._lunge(idle,act);near_off(g,11);put(g,11,7,'N');put(g,11,8,'N');put(g,12,8,'H');fist2(g,13,7,'S');return S(g)
def r_upper(F,idle,act):
    """Frame 4 (lunging, hit): the uppercut's top, forearm upright in front of his chin, fist level with the eyes.
    v0.245: the forearm is his sleeve, two wide (lit on the side toward you, shade behind), and the fist is the bigger
    impact fist, 3 wide and 2 tall (lit skin over shade skin), so it stays level with the eyes."""
    g=F._lunge(idle,act);near_off(g,11);put(g,11,7,'N')
    for y in (5,6):put(g,12,y,'H');put(g,13,y,'N')
    for x in (12,13,14):put(g,x,3,'S');put(g,x,4,'s')
    return S(g)
ROGUE_UPPER_PG=[[2,10],[14,10],[12,11],[15,9],[14,5]]   # the fist spots (outlined grid) per frame

# ---------- Monk: the combo exactly as the owner approved it ----------
def back_off(g,x1):
    for y in range(7,11):
        for x in range(0,x1):
            if g[y][x] in 'sSW':g[y][x]='.'
def front_off(g,x0):
    for y in range(7,11):
        for x in range(x0,len(g[y])):
            if g[y][x] in 'sSW':g[y][x]='.'
def m_low_wind(idle):
    """Body shot wind-up: the front fist drawn back and low beside the belt (elbow back)."""
    g=G(idle);front_off(g,9);put(g,9,7,'s');put(g,9,8,'s');put(g,9,9,'s');fist2(g,9,10,'W');return S(g)
def m_low(idle,act):
    """Body shot (strike, one step forward): the front arm drives out low, fist at belly height."""
    g=G(act);front_off(g,10);put(g,10,7,'s');put(g,10,8,'s');punch_arm(g,10,9,'sss','W');return S(g)
def m_cross_wind(idle):
    """Off-hand cross wind-up: the front fist comes up to guard at the chin, the scroll hand draws back."""
    g=G(idle);front_off(g,9);put(g,9,7,'s');put(g,10,7,'s');fist2(g,10,5,'W')
    back_off(g,3);put(g,2,7,'s');put(g,1,8,'s');put(g,0,9,'s');put(g,0,10,'W');return S(g)
def m_cross(idle,act):
    """Off-hand cross (strike, one step forward): the scroll hand's arm runs across the chest and out, wrapped fist
    3 px past the body with the scroll upright in it; the front fist stays up at the chin guard."""
    g=G(act);front_off(g,10);back_off(g,4)
    for x in range(4,10):g[8][x]='s'                   # forearm across the chest
    for x in range(5,9):
        if g[9][x]!='.':g[9][x]='d'                    # its shadow on the tunic
    punch_arm(g,10,8,'ss','W')
    put(g,10,7,'s');fist2(g,10,5,'W');return S(g)
def monk(F,PD):
    """The Monk's p2 and p3 frames and the cross's off-hand spot (ph: the scroll upright in the crossing fist)."""
    d=PD.D['monk'];idle,act=d['idle'],d['act']
    def stance(rows,strike):
        L=F.leg_rows(idle);return F.legs_into(rows,idle,1 if strike else 0,(F.STANCE_STEP if strike else F.STANCE_EASE)[L])
    p2=[F.grid(stance(m_low_wind(idle),0)),F.grid(stance(m_low(idle,act),1))]
    p3=[F.grid(stance(m_cross_wind(idle),0)),F.grid(stance(m_cross(idle,act),1))]
    return {'p2':p2,'p3':p3},{'p3':[[1,11,0],[15,9,90]]}
