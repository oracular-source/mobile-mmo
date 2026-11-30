# Cast hold draft (Art, owner Nov 29: "they don't hold up their staff long enough for spells ... a little more flavor").
# DRAFT, used only with ?cast in the URL. Writes js/data/cast_draft.js: four extra frames per robe caster, drawn pixel by
# pixel at 15x18 from the same approved bodies as the cast pose (tools/player_pass_draft.py cast()), never moved or scaled:
#   0 raise    staff lifted 2 rows, off hand half up (no glow yet)
#   1 hold A   = today's cast frame (staff up 3 rows, off hand up with its glow)
#   2 hold B   staff pumped up one more row (4): hold A / hold B swap slowly while the spell charges (the living hold)
#   3 release  hold A's body; js/render.js tilts the staff forward at a clean slope (CAST_REL below) as the bolt leaves
# Kept out of tools/player_frames.py on purpose (other helpers edit it) and out of PLAYER15 (the live game is untouched).
# Run from the repo root: python3 tools/cast_hold_draft.py
import os,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_pass_draft as PD, player_frames as PF
PAD=4   # empty rows on top so the staff pumped up 4 rows still fits (the frames are anchored at the feet)
def lift(rows,glow,n,hand):
    """PD.cast() with the lift as a knob: the staff arm lifts the staff n rows; hand 0 = off hand down, 1 = half up, 2 = up with the glow."""
    g=[list('.'*13) for _ in range(PAD)]+[list(r.ljust(13,'.')) for r in rows];h=len(g);o=[r[:] for r in g];P=PAD
    robe='HnNdwOGRrkQAa'
    for y in range(h):
        for x in range(10,13):
            if g[y][x] not in robe:o[y][x]='.'
    for y in range(h):
        for x in range(10,13):
            if g[y][x]!='.' and g[y][x] not in robe and o[y-n][x]=='.':o[y-n][x]=g[y][x]
    fy=next(y for y in range(h) if g[y][11]=='S')-n
    for y in range(fy,P+9):o[y][9]=o[y][9] if o[y][9]!='.' else 'n'   # the sleeve follows the arm up
    o[fy][10]='s'
    # off hand (cast(): hand at row 10 col 0 with glow above, in its 3-row padded rows; here shifted by PAD-3)
    s=P-3
    if hand==1:o[12+s][1]='.';o[11+s][1]='H';o[11+s][0]='s'
    if hand==2:o[12+s][1]='.';o[11+s][1]='H';o[10+s][1]='H';o[10+s][0]='s';o[9+s][0]=glow;o[8+s][0]=glow
    return [''.join(r) for r in o]
def frames(id):
    idle=PD.D[id]['idle'];gl=PD.GLOW[id]
    fr=[lift(idle,gl,2,1),lift(idle,gl,3,2),lift(idle,gl,4,2),lift(idle,gl,3,2)]
    if id=='magician':fr=[PF.mag_cast(f,idle) for f in fr]   # his book arm stays down (owner, Nov 28)
    return fr
# Release angle per class, degrees clockwise from straight up, on the clean steps js/render.js tiltRows draws (27 = 1:2).
# The Magician already casts with his scepter at 45 (approved); his release points it on to 63 (1:2 off level).
CAST_REL={'magician':63}
CAST_HOLD={'magician':45}   # his approved cast angle; everyone else holds the staff upright
# Bare-handed (owner, Nov 29: with no weapon the cast showed one hand glowing and the other still closed round a staff that
# isn't there). The staff hand opens: the arm keeps its lift and ends in an open palm, fingers up (two skin pixels, like the
# off hand), never a gripping fist; on the release the arm pushes out one more pixel toward the target, palm forward.
def open_hand(rows,release):
    g=[list(r) for r in rows];fy=next(y for y,r in enumerate(g) if len(r)>11 and r[11]=='S' and r[10]=='s')
    g[fy][11]='s';g[fy-1][11]='s'
    if release:g[fy-1][11]='.';g[fy][12]='s';g[fy-1][12]='s'
    tip=(12,fy-1) if release else (11,fy-1)
    return [''.join(r) for r in g],tip
def bare(id):
    out=[open_hand(PF.cut(id,r)[0],i==3) for i,r in enumerate(frames(id))]
    return {'p':[PF.grid(r) for r,_ in out],'pg':[[t[0]+1,t[1]+1] for _,t in out]}
def build():
    out={}
    for id in PD.GLOW:
        o1=lambda m:m and [m[0]+1,m[1]+1,m[2]]
        cs=[PF.cut(id,r) for r in frames(id)]
        mid=len(PF.grid(PF.cut(id,PD.D[id]['idle'])[0])[0])//2
        hold=CAST_HOLD.get(id,0)
        pg=[o1(m) for _,m in cs]
        for i,m in enumerate(pg):
            if m:m[2]=[hold,hold,hold,CAST_REL.get(id,27)][i]
        out[id]={'p':[PF.grid(r) for r,_ in cs],'x':[mid]*4,'pg':pg,'e':dict(bare(id),x=[mid]*4)}
    return out
if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
    d=build()
    txt=('// Cast hold DRAFT frames (written by tools/cast_hold_draft.py; used only with ?cast). Per robe caster: p = raise,\n'
         '// hold A, hold B, release (15x18 bodies drawn pixel by pixel), x = anchor column, pg = [grip x, grip y, angle];\n'
         '// e = the same four with no weapon: the staff hand open (pg = the open hand, where the glow sits).\n'
         'const CAST_DRAFT_FRAMES={\n'+',\n'.join('  %s:%s'%(k,json.dumps(v,separators=(',',':'))) for k,v in d.items())+'\n};\n')
    open('js/data/cast_draft.js','w').write(txt);print('wrote js/data/cast_draft.js for',len(d),'classes')
