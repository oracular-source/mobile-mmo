# Off-hand looks (character lane, owner Nov 28: all approved, drafts 1-5 + legs 2). Writes js/data/offhands.js from the
# approved grids in tools/slot_looks_draft.py (OFF), so the game draws exactly what the owner OK'd.
# One off-hand type per class; looks by power like weapons: [0] Zone 1 white/green, [1] blue and up, [2] [3] saved for
# Zone 2 and Zone 3+; a pink wears its boss's colours on look [1]'s shape (OFFHAND_PINK ramps, dark to bright).
# Grid letters are looked up in the look's palette; 'H' = where the hand closes (not drawn). A list of grids = swing frames.
# mode: front (shields, over the body), held (over the body, the hand drawn back on top), back (behind the body: the quiver).
# Run: python3 tools/offhand_looks.py
import os,re,json
HERE=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(HERE,'slot_looks_draft.py')).read()
a=src.index('# ---------- Off-hand designs');b=src.index('OFFR={}')
def rgb(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
MAL=dict(soot='#3d3639',soot2='#2e2a2c',rim='#4a4246',ember='#ff7a2a',ember2='#ffb04a')
g={'json':json,'os':os,'rgb':rgb,'MAL':MAL,'__file__':os.path.join(HERE,'slot_looks_draft.py')};exec(src[a:b],g)
OFF=g['OFF']
out={}
for cls,(name,mode,looks) in OFF.items():
    L=[]
    for lk in looks[:4]:
        if lk is None:L.append(None);continue
        grid,pal=lk;L.append({'g':grid,'p':pal})
    out[cls]={'name':name,'mode':mode,'looks':L}
# Bard (owner: keep his drawn lute, calmer colours): the lute's wood (o) and dark (Q) letters by look; pink = reddish wood.
LUTE=[{'o':'#b88a5a','Q':'#7a5230'},{'o':'#b07e4e','Q':'#6e4a2a'},{'o':'#a8744a','Q':'#6a4428'},{'o':'#a06c42','Q':'#64402a'}]
PINK_LUTE={'o':'#8a4a34','Q':'#5a2e22'}
# Boss colours for pinks, dark to bright (Malrec: soot to ember, owner OK'd draft 2); other bosses from tools/gear_looks.py.
PINK={'mal':['#2e2a2c','#3d3639','#4a4246','#ff7a2a','#ffb04a'],'sk':['#3a3640','#9c927e','#cfc5b0','#b48cff','#ece4d4'],
      'prior':['#26382e','#3a5246','#5e7a6a','#8fd0b4','#7e9a88'],'fang':['#4e5360','#6c7280','#aeb4be','#9fe8ff','#dfe3e8']}
J=lambda o:json.dumps(o,separators=(',',':'))
open(os.path.join(HERE,'..','js','data','offhands.js'),'w').write(
 "// DATA ONLY (written by tools/offhand_looks.py, do not edit by hand). Off-hand looks (character lane, owner Nov 28).\n"
 "// OFFHAND_LOOKS[class] = {name, mode (front / held / back), looks: [Zone 1 white/green, blue and up, Zone 2, Zone 3+]};\n"
 "// each look {g: rows (or a list of swing frames), p: {letter: colour}}; 'H' = where the hand closes. The Rogue's off hand\n"
 "// is drawn from the dagger weapon looks (js/render.js), the Bard keeps his drawn lute with OFFHAND_LUTE colours.\n"
 "const OFFHAND_LOOKS="+J(out)+";\nconst OFFHAND_LUTE="+J(LUTE)+";\nconst OFFHAND_LUTE_PINK="+J(PINK_LUTE)+";\nconst OFFHAND_PINK="+J(PINK)+";\n")
print('wrote js/data/offhands.js',len(out),'classes')
