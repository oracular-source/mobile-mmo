"""LAMP3 (Art 1, Dec 24; owner: "the lantern in Gnawbone's cave is too rudimentary"): the hand lantern set down on the ground, a pixel picture.
  python3 tools/handlantern/draw.py   -> js/data/handlantern.js
RECIPE. A storm lantern, told by its outline: leather grip on a wire bail, a small vented cap, a round glass between two side tubes, one guard
wire across it, a wide oil tank for a foot. Iron lit top left, rust low on the right; every edge its own dark colour, no black. The glass runs
bright to dark from the wick out. The cave's one ('rats') was dropped by someone running: a crack in the glass and its shards, the carrying strap
gnawed through and trailing, oil soaked into the earth. The gravedigger's has a crumb of fresh dirt at its foot. Flame and glass glow are live."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={'n':'#25252f','j':'#3a3a42','i':'#5a5a64','I':'#8a8a90','h':'#b9b8b6','r':'#7a4a30','R':'#a0653c','w':'#40302c',
 'a':'#6b421d','b':'#a3662a','c':'#d8913a','d':'#ffc766','e':'#ffe9a8','L':'#7d5638','l':'#4a3022','o':'#1f1812','t':'#5a4632','T':'#75603f','g':'#c9b98a','x':'#3b2616'}
LAMP=['....lLLLl....',
      '...j.....j...',
      '..j..nIn..j..',
      '..j.njIin.j..',
      '..nnIhIiijn..',
      '..nrjjjjjjn..',
      '..InabcbanI..',
      '..Iabcdcbai..',
      '..Ibcdedcbi..',
      '..iwwcdcwwi..',
      '..Iabcdcbai..',
      '.nnjjjjjjjnn.',
      '.njIhIiiirjn.',
      '.nnjiiijrRnn.',
      '..nnnnnnnnn..']
CRACK={(8,7):'n',(7,8):'x',(8,9):'n',(8,10):'x',(9,8):'x'} # x, y: the split running down the right of the glass
GROUND={ # pixels on the floor (never solid), x, y from the lantern's own corner
 'rats':[(13,13,'lLl'),(15,12,'lL'),(17,13,'lLL'),(19,14,'l.t'),(-2,14,'oo'),(-3,15,'ooooo'),(-1,16,'ooo'),(12,15,'g'),(14,16,'g'),(10,16,'gh'),(3,16,'T'),(16,16,'T')],
 'grave':[(12,13,'tT'),(11,14,'tttT'),(-1,14,'t')]}
FLAME=[['.F.','.F.','FYF','yYy'],['F..','FY.','FYF','yYy'],['...','.F.','FYF','yYy'],['..F','.YF','FYF','yYy']]
def main():
    out={}
    for k in('rats','grave'):
        rows=[list(r) for r in LAMP]
        if k=='rats':
            for (x,y),c in CRACK.items(): rows[y][x]=c
        out[k]=dict(rows=[''.join(r) for r in rows],ox=1,oy=0,floor=GROUND[k])
    glass=[[x,y,c] for y,r in enumerate(LAMP) for x,c in enumerate(r) if c in 'bcde' and 6<=y<=10]
    js='// LAMP3: the hand lantern on the ground, as pixel pictures (made by tools/handlantern/draw.py; do not hand-edit).\n\'use strict\';\nconst HANDLAMP='+json.dumps(dict(pal=PAL,looks=out,glass=glass,flame=FLAME,fpal={'F':'#ffb347','Y':'#fff3cc','y':'#ffd27a'}),separators=(',',':'))+';\n'
    open(os.path.join(ROOT,'js/data/handlantern.js'),'w').write(js)
if __name__=='__main__': main()
