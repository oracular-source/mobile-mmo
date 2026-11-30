# Punch draft (Art lane, Nov 29; owner: "the unarmed rogue looks a little bit silly", and the Monk needs punch combos).
# DRAFT: writes PUNCH15 into js/data/sprites.js; the game only uses it when opened with ?punch (js/render.js punchMerge,
# js/anim.js pose pick). Without ?punch the game looks exactly as before. Run: python3 tools/punch_draft.py
# A. Bare-handed Rogue Stab as a real one-two: the far fist's cross (today's first hit, kept), then the near fist punches
#    instead of the raised-fist down "stab". Same five frames and timings, hits on frames 1 and 4 (Stab's 0.42 s beat).
#    Take A (?punch): near fist chambers at the chest, then a straight jab at head height.
#    Take B (?punch=b): near fist drops to the hip, then an uppercut that ends in front of his face.
# B. Monk combo: his main attack cycles three punches (one per swing, each still one hit, same timing): today's straight
#    punch, a low body shot with the same hand, then the off hand (with the scroll in it) crossing over the chest.
# C. Shared fist: both use punch_arm() below: a 2x2 fist that lands 3 pixels past the body's front edge, the arm a
#    sleeve/skin line from the shoulder (Rogue: dark sleeve + skin fist; Monk: bare arm + wrapped fist).
import os,sys,json,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_frames as F, player_pass_draft as PD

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
    right after them (a full punch = a 2-pixel arm, so the fist lands 2-3 px past the body), its top row at fy (default:
    the arm's row). arm = colours from the shoulder outward (e.g. 'Ns' sleeve then skin)."""
    for i,c in enumerate(arm):put(g,front+i,y,c)
    fist2(g,front+len(arm),y if fy is None else fy,fc)

# ---------- A. Rogue, bare hands ----------
def rogue_bases():
    d=PD.D['rogue'];idle=F.no_knife(F.cut('rogue',d['idle'])[0]);return idle,d['act']
def near_off(g,x0):
    for y in range(5,12):
        for x in range(x0,len(g[y])):
            if g[y][x] in 'SsNly':g[y][x]='.'
def r_chamber(idle):
    """Take A, frame 2: back on his feet after the cross; the near fist pulled in to the chest (2x2 against the mantle,
    elbow tucked under it), ready to fire."""
    g=G(idle);near_off(g,10);fist2(g,9,7,'S');put(g,10,9,'N');return S(g)
def r_half(idle,act):
    """Take A, frame 3 (lunging): the near fist on its way, just leaving his front edge at shoulder height."""
    g=F._lunge(idle,act);near_off(g,11);punch_arm(g,11,7,'','S',6);return S(g)
def r_jab(idle,act):
    """Take A, frame 4 (lunging, hit): the near arm straight out at head height, fist 3 px past his front edge."""
    g=F._lunge(idle,act);near_off(g,11);punch_arm(g,11,7,'Ns','S',6);return S(g)
def r_low(idle):
    """Take B, frame 2: the near fist dropped to the hip (sleeve down his front), knees still, loading the uppercut."""
    g=G(idle);near_off(g,10);put(g,10,7,'N');put(g,10,8,'N');fist2(g,10,9,'S');return S(g)
def r_rise(idle,act):
    """Take B, frame 3 (lunging): the fist swinging forward and up from the hip, at the belt line."""
    g=F._lunge(idle,act);near_off(g,11);put(g,11,7,'N');put(g,11,8,'N');put(g,12,8,'s');fist2(g,13,7,'S');return S(g)
def r_upper(idle,act):
    """Take B, frame 4 (lunging, hit): the uppercut's top, forearm upright in front of his chin, fist level with the eyes."""
    g=F._lunge(idle,act);near_off(g,11);put(g,11,7,'N');put(g,12,6,'s');put(g,12,5,'s');fist2(g,12,3,'S');return S(g)

def rogue():
    idle,act=rogue_bases()
    F.CUT[0]=F.no_knife
    try:
        f0=F.grid(idle);f1=F.grid(F.rogue_jab(idle,act,True))
        A=[f0,f1,F.grid(r_chamber(idle)),F.grid(r_half(idle,act)),F.grid(r_jab(idle,act))]
        B=[f0,f1,F.grid(r_low(idle)),F.grid(r_rise(idle,act)),F.grid(r_upper(idle,act))]
    finally:F.CUT[0]=None
    T=F.POSE_T['rogue']['dbl'];H=F.POSE_HIT['rogue']['dbl'];X=[7,8,7,8,8]
    # pg: the fist spots (outlined grid), where a hand glow or aura would sit
    return {'x':{'pdbl':X,'pdblb':X},'t':{'pdbl':T,'pdblb':T},'hit':{'pdbl':H,'pdblb':H},
            'ne':{'p':{'pdbl':A,'pdblb':B},'pg':{'pdbl':[[2,10],[14,10],[11,9],[14,8],[15,8]],'pdblb':[[2,10],[14,10],[12,11],[15,9],[14,5]]}}}

# ---------- B. Monk combo ----------
def monk_bases():
    d=PD.D['monk'];return d['idle'],d['act']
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
def stance(rows,stand,sh,strike):
    L=F.leg_rows(stand);return F.legs_into(rows,stand,sh,(F.STANCE_STEP if strike else F.STANCE_EASE)[L])
def monk():
    idle,act=monk_bases()
    m2=[F.grid(stance(m_low_wind(idle),idle,0,0)),F.grid(stance(m_low(idle,act),idle,1,1))]
    m3=[F.grid(stance(m_cross_wind(idle),idle,0,0)),F.grid(stance(m_cross(idle,act),idle,1,1))]
    T=[0.07,0.16]
    # ph: the cross frame names its off hand (the extended fist) and turns the scroll upright (90)
    return {'x':{'m2':[7,8],'m3':[7,8]},'t':{'m2':T,'m3':T},'hit':{'m2':[1],'m3':[1]},'p':{'m2':m2,'m3':m3},
            'pg':{'m2':[None,None],'m3':[None,None]},'ph':{'m3':[[1,11,0],[15,9,90]]},'c':{'d':PD.D['monk']['pal']['d']}}

def build():return {'rogue':rogue(),'monk':monk()}

if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
    data=build();path='js/data/sprites.js';src=open(path).read()
    block=('// PUNCH15_START (DRAFT, written by tools/punch_draft.py, do not edit by hand)\n'
           '// Punch draft (?punch only, merged in js/anim.js): merged over PLAYER15 when the page is opened with ?punch.\n'
           '// rogue: the bare-handed Stab as a one-two (pdbl take A jab, pdblb take B uppercut); monk: combo poses m2 (body\n'
           '// shot) and m3 (off-hand cross with the scroll), cycled with his main punch.\n'
           'const PUNCH15='+json.dumps(data,separators=(',',':'))+';\n// PUNCH15_END\n')
    if 'PUNCH15_START' in src:src=re.sub(r'// PUNCH15_START.*?// PUNCH15_END\n',lambda m:block,src,flags=re.S)
    else:src=src.rstrip('\n')+'\n'+block
    open(path,'w').write(src);print('wrote PUNCH15 (draft)')
    for k,v in data['rogue']['ne']['p'].items():
        for i,g in enumerate(v):print(k,i);print('\n'.join(g))
    for k in ('m2','m3'):
        for i,g in enumerate(data['monk']['p'][k]):print(k,i);print('\n'.join(g))
