# Cast hold frames (Art; draft v0.242, live v0.243 with the owner's answers, Nov 29). Writes js/data/cast_hold.js: the cast
# frames of every robe caster (pose 'cx'), drawn pixel by pixel at 15x18 from the same approved bodies as the old cast pose
# (tools/player_pass_draft.py cast()), never moved or scaled. Six frames:
#   0 raise    staff lifted 2 rows, off hand half up
#   1 high A   staff up 3 rows (the old cast frame), off hand up
#   2 high B   staff up 4 rows: high A / high B swap = the 1-px up-and-down shake of a heal, buff or summon (flare on B)
#   3 aim A    high A's body, the staff tipped toward the target (CAST_AIM): instant hostile spells release on it, and a long
#              hostile cast holds it
#   4 aim B    aim A with the staff hand and staff one pixel further forward: aim A / aim B swap = the 1-px side-to-side wobble
#   5 snap     the arm one row lower and the staff pointed further down at the target (CAST_SNAP): a long hostile cast's release
#   6 wave B   high A with the staff hand and staff one pixel forward (away from the body): high A / wave B swap slowly = a
#              summon's side-to-side wave, always in front of the body (owner, Nov 29; replaces v0.249's quick up-and-down)
#   9 sum raise the raise again with CAST_WAVE's angle: a summon starts and ends upright too
#   8 sum up   high B again, its own frame so a summon's release (staff lifted up with the flare) keeps CAST_WAVE's angle:
#              the Magician's scepter stays upright from the wave into the lift (owner, Nov 29)
#   7 wave A   high A again, but its own frame so the summon wave can hold the weapon straight up (CAST_WAVE): the Magician's
#              scepter stands upright while he summons, like the Necromancer's staff (owner, Nov 29: upright = defensive)
# Sets: p = staff in hand, e = no weapon (the staff hand an open palm, fingers up; palm pushed forward on the aim frames).
# po / eo = the same with an EMPTY off hand (owner, Nov 29: the old off hand, a fist under its glow, read as holding
# something): the hand sits up on top of the raised sleeve, no painted glow (v0.245: one pixel on the sleeve's top edge,
# holding the robe open, no thumb out). so / eso:
# the standing and walking frames (s, a, b) with the empty off hand opened the same way (palm flat and turned up).
# Run from the repo root: python3 tools/cast_hold.py
import os,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_pass_draft as PD, player_frames as PF
PAD=4   # empty rows on top so the staff pumped up 4 rows still fits (the frames are anchored at the feet)
ROBE='HnNdwOGRrkQAa'
def off_hand(o,hand,glow,openh):
    """The off hand (fill columns 0-1). hand 1 = half up, 2 = up. openh: empty hand, palm open on top (no glow)."""
    s=PAD-3
    o[12+s][1]='.'                      # the hanging hand leaves the bottom of the sleeve
    if not openh:
        if hand==1:o[11+s][1]='H';o[11+s][0]='s'
        if hand==2:o[11+s][1]='H';o[10+s][1]='H';o[10+s][0]='s';o[9+s][0]=glow;o[8+s][0]=glow
        return
    # v0.245 (owner, Nov 29): the hand holds the robe open, so it is one skin pixel tucked on the top edge of the sleeve,
    # rising only 1 px above it (it rose 2, fingers stacked, with a thumb out that floated like it held something). The
    # sleeve colour covers the arm all the way up.
    if hand==1:o[11+s][1]='H';o[10+s][1]='s'                  # sleeve, the hand on top
    if hand==2:o[11+s][1]='H';o[10+s][1]='H';o[9+s][1]='s'    # raised: sleeve two rows, the hand on top
def lift(rows,glow,n,hand,openh):
    """PD.cast() with the lift as a knob: the staff arm lifts the staff n rows."""
    g=[list('.'*13) for _ in range(PAD)]+[list(r.ljust(13,'.')) for r in rows];h=len(g);o=[r[:] for r in g];P=PAD
    for y in range(h):
        for x in range(10,13):
            if g[y][x] not in ROBE:o[y][x]='.'
    for y in range(h):
        for x in range(10,13):
            if g[y][x]!='.' and g[y][x] not in ROBE and o[y-n][x]=='.':o[y-n][x]=g[y][x]
    fy=next(y for y in range(h) if g[y][11]=='S')-n
    for y in range(fy,P+9):o[y][9]=o[y][9] if o[y][9]!='.' else 'n'   # the sleeve follows the arm up
    o[fy][10]='s'
    off_hand(o,hand,glow,openh)
    return [''.join(r) for r in o]
def nudge(rows,dx):
    """The wobble: the staff hand and the staff (everything right of the robe, columns 10+) one pixel sideways."""
    g=[list(r) for r in rows];o=[r[:] for r in g]
    for y in range(len(g)):
        for x in range(10,len(g[y])):
            if g[y][x] not in ROBE:o[y][x]='.'
    for y in range(len(g)):
        for x in range(10,len(g[y])):
            c=g[y][x]
            if c!='.' and c not in ROBE and 0<=x+dx<len(g[y]) and o[y][x+dx]=='.':o[y][x+dx]=c
        if dx>0 and g[y][10]=='s' and o[y][10]=='.':o[y][10]='n'   # the sleeve follows the hand out
    return [''.join(r) for r in o]
def mag(fr,idle,openh):
    m=PF.mag_cast(fr,stand_open(idle) if openh else idle)   # his book arm stays down (owner, Nov 28)
    return m
def frames(id,openh):
    idle=PD.D[id]['idle'];gl=PD.GLOW[id];L=lambda n,hd:lift(idle,gl,n,hd,openh)
    a=L(3,2)
    fr=[L(2,1),a,L(4,2),a,nudge(a,1),L(2,2),nudge(a,1),a,L(4,2),L(2,1)]
    if id=='magician':fr=[mag(f,idle,openh) for f in fr]
    return fr
# Angles, degrees clockwise from straight up, on the clean steps js/render.js tiltRows draws (27 = 1:2, 45 = 1:1).
# The Magician holds his scepter at 45 (approved); he aims it at 63 (1:2 off level) and snaps it level at the target.
# Owner (Nov 29): the Magician casts exactly like the Necromancer, scepter for staff: no special angles any more (his old
# 45° hold / 63° aim / level snap are gone). Kept as empty tables so a class could still get its own angles later.
CAST_HOLD={}
CAST_AIM={}
CAST_SNAP={}
CAST_WAVE={}
def angles(id):
    h=CAST_HOLD.get(id,0);a=CAST_AIM.get(id,27);w=CAST_WAVE.get(id,h);return [h,h,h,a,a,CAST_SNAP.get(id,45),w,w,w,w]
# The standing off hand, empty: the knob of a fist under the sleeve opens into a flat palm turned up (two skin pixels side
# by side on top of the hand row), so it never reads as gripping anything.
def stand_open(rows):
    g=[list(r) for r in rows];ys=[y for y in range(len(g)-4) if len(g[y])>1 and g[y][1]=='s']
    if not ys:return rows
    y=max(ys);g[y][0]='s'
    return [''.join(r) for r in g]
# Bare-handed (owner, Nov 29): the staff hand opens: the arm keeps its lift and ends in an open palm, fingers up (two
# skin pixels), never a gripping fist; on the aim frames the arm pushes out one more pixel toward the target, palm forward
# (aim B pulls it back a pixel: the same 1-px wobble), and the snap pushes it out low.
def open_hand(rows,push):
    g=[list(r) for r in rows];fy=next(y for y,r in enumerate(g) if len(r)>11 and r[11]=='S' and r[10]=='s')
    g[fy][11]='s';g[fy-1][11]='s'
    if push:g[fy-1][11]='.';g[fy][12]='s';g[fy-1][12]='s'
    tip=(12,fy-1) if push else (11,fy-1)
    return [''.join(r) for r in g],tip
def bare(id,openh):
    fr=frames(id,openh);fr[4]=fr[3];fr[6]=fr[1];fr[7]=fr[1];fr[8]=fr[2];fr[9]=fr[0]   # aim B is the palm pulled back (below), not a nudged staff; wave B = high A, palm a pixel forward
    out=[open_hand(PF.cut(id,r)[0],i in (3,5,6)) for i,r in enumerate(fr)]
    r4,t4=open_hand(PF.cut(id,fr[3])[0],False)   # aim B: the palm a pixel back from aim A, fingers up
    out[4]=(r4,t4)
    return [PF.grid(r) for r,_ in out],[[t[0]+1,t[1]+1] for _,t in out]
def build():
    PF.CUT[0]=None
    out={}
    for id in PD.GLOW:
        o1=lambda m:m and [m[0]+1,m[1]+1,m[2]]
        cs=[PF.cut(id,r) for r in frames(id,False)];co=[PF.cut(id,r) for r in frames(id,True)]
        mid=len(PF.grid(PF.cut(id,PD.D[id]['idle'])[0])[0])//2
        pg=[o1(m) for _,m in cs]
        for i,m in enumerate(pg):
            if m:m[2]=angles(id)[i]
        e,epg=bare(id,False);eo,_=bare(id,True)
        idle=PF.cut(id,PD.D[id]['idle'])[0];hang=PF.hang(id,idle)[0]
        st=lambda r:[PF.grid(stand_open(x)) for x in (r,PF.step(r,0),PF.step(r,1))]
        out[id]={'x':[mid]*10,'pg':pg,'epg':epg,'p':[PF.grid(r) for r,_ in cs],'po':[PF.grid(r) for r,_ in co],'e':e,'eo':eo,
                 'so':st(idle),'eso':st(hang)}
    return out
if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
    d=build()
    txt=('// Cast hold frames (written by tools/cast_hold.py). Per robe caster, pose cx: 0 raise, 1 high A, 2 high B, 3 aim A,\n'
         '// 4 aim B, 5 snap, 6 wave B, 7 wave A, 8 summon lift, 9 summon raise (15x18 bodies drawn pixel by pixel). p = staff in hand, e = no weapon (open palm); po / eo = the same\n'
         '// with an empty off hand (palm open on top); so / eso = standing and walking (s, a, b) with the empty off hand open.\n'
         '// x = anchor column, pg = [grip x, grip y, angle] (staff), epg = [x, y] of the open hand (where the glow sits).\n'
         'const CAST_HOLD_FRAMES={\n'+',\n'.join('  %s:%s'%(k,json.dumps(v,separators=(',',':'))) for k,v in d.items())+'\n};\n')
    open('js/data/cast_hold.js','w').write(txt);print('wrote js/data/cast_hold.js for',len(d),'classes')
