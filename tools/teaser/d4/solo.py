"""Showcase draft 4, solo shots (personal-use teaser, not part of the game). Each shot is one page load of the real game,
stepped by hand at true 30 fps (see solo_lib.py). Run from anywhere:
  python3 tools/teaser/d4/solo.py [shot names...]      -> /tmp/d4/shots/<name>.mp4 and /tmp/d4/shots/solo.json
Shot JS: setup runs once with G (__game), P (player), F (this shot's settings: S zoom, amb light, tick(i), post(i), focus(),
sm camera smoothing). Frame i < 0 is warm-up (not filmed)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solo_lib import run, OUT

# Clears every mob but the ones kept, and keeps the scene quiet.
CLEAR = "const keep=new Set(KEEP);G.mobs.forEach(o=>{if(!keep.has(o))o.dead=true});"

SHOTS = [
 # 1. The Monk's kata on his own in a Wolfwood clearing: three punches, Crane Kick (two kicks), Flurry, the Whirling Flurry
 #    twirl, then Dragon Strike. Poses are played straight (no target), at their real timings.
 dict(name='s_monk_alone', cls='monk', level=14, area='wolfwood', S=9, frames=126, amb=0.7,
      setup="const KEEP=[];" + CLEAR + "P.x=842;P.y=500;P.dir=1;P.tx=null;P.target=null;G.mobs.length=0;inv.equip.offhand='charm';"
            "const seq={4:'p1',15:'p2',26:'p3',40:'ck',62:'fl',82:'wf',104:'ds'};"
            "F.tick=i=>{P.tx=null;const k=seq[i];if(k){const T=(k[0]==='p'?atkT('monk',k):null)||poseT('monk',k);P.pose={k:k,t0:time,T:T}}};"
            "F.focus=()=>[846,482];F.sm=1;"),
 # 2. Same clearing: three wolves come at him and they really trade blows (he gets bitten; health floored so it never
 #    empties). Palm Strikes between Crane Kick, Flurry, Whirling Flurry (hits all three), Leg Sweep and Dragon Strike.
 dict(name='s_monk_wolves', cls='monk', level=14, area='wolfwood', S=7, frames=160, amb=0.7, warm=24,
      setup="const W=G.mobs.filter(m=>m.type==='wolf'&&!m.dead&&m.sp&&(m.sp.group==='pk3'||m.sp.group==='pk12')).slice(0,3);const KEEP=W;" + CLEAR +
            "forkPick={10:'b',12:'b',14:'b'};applyForks();inv.equip.offhand='charm';"
            "P.x=846;P.y=508;P.dir=1;P.tx=null;"
            "const at=[[P.x+20,P.y-2],[P.x-19,P.y+3],[P.x+16,P.y+13]];W.forEach((m,k)=>{m.hx=at[k][0];m.hy=at[k][1]});"
            "W.forEach((m,k)=>{m.x=at[k][0];m.y=at[k][1];m.state='chase';m.threat={p:999,pet:0};m.atk=0.3+k*0.35;m.hp=m.maxhp=Math.round(m.maxhp*(k===0?3.2:4.5));m.emerge=null});"
            "P.target=W[0];window.__W=W;"
            "const seq={'-2':'palm',12:'palm',28:'flurry',50:'palm',64:'palm',80:'sweep',96:'palm',112:'flurry',134:'dragon',150:'palm'};"
            "F.tick=i=>{P.tx=null;if(P.hp<maxHP(P.lvl)*0.42)P.hp+=maxHP(P.lvl)*0.02;"
            "  if(!P.target||P.target.dead)P.target=W.find(m=>!m.dead);const id=seq[i];"
            "  if(id&&P.target){P.gcd=0;P.cds[id]=0;P.dir=P.target.x<P.x?-1:1;cast(ABI[id],true)}};"
            "F.focus=()=>[P.x,P.y-6];F.sm=0.15;",
      report="()=>JSON.stringify({st:__W.map(m=>[m.state,m.stun,m.fear,m.lost,Math.round(m.x),Math.round(m.y),m.root,m.calm]),p:[__game.player.x,__game.player.y],hp:[__game.player.hp,maxHP(__game.player.lvl)],w:__W.map(m=>[Math.round(m.hp),m.maxhp,m.dead])})"),
 # 3. The same Warrior on the same spot (in front of the crossroads gate), gear swapped on the beat: starter rags (Rusty
 #    Sword, Dented Shield) -> Zone 1 blues (Gravewarden Mail, Helm, Greaves and Blade) -> Malrec's pinks (Ashen Plate and
 #    Headsman Blade, in the boss's ember-and-ash colours; Malrec drops no helm or legs, so those stay blue). A swing each look.
 dict(name='s_gear', cls='warrior', level=14, area='crossroads', S=10, frames=150, amb=0.95,
      setup="const KEEP=[];" + CLEAR + "G.mobs.length=0;P.x=405;P.y=588;P.dir=1;P.tx=null;P.target=null;"
            "const E=inv.equip,set=o=>{['chest','head','legs','weapon','offhand'].forEach(k=>delete E[k]);Object.assign(E,o)};"
            "const L=[{weapon:'rsword',offhand:'ishield'},{weapon:'gwblade',offhand:'kite',chest:'gravemail',head:'gwhelm',legs:'barrowgreaves'},"
            "{weapon:'malaxe',offhand:'kite',chest:'malplate',head:'gwhelm',legs:'barrowgreaves'}];set(L[0]);"
            "const sw=()=>{P.pose={k:'main',t0:time,T:atkT('warrior','main')||poseT('warrior','main')}};"
            "F.tick=i=>{P.tx=null;P.dir=1;if(i===50)set(L[1]);if(i===100)set(L[2]);if(i===22||i===72||i===122)sw()};"
            "F.focus=()=>[405,590];F.sm=1;"),
 # 4. Two riders trotting side by side along the crossroads' west road, trees either side: you (a Ranger) on the chestnut
 #    and a second rider (a Wizard with his staff) a length behind, drawn with the game's own mounted-rider code.
 dict(name='s_horses', cls='ranger', level=14, area='crossroads', S=6, frames=126, amb=0.8, warm=6,
      setup="const KEEP=[];" + CLEAR + "G.mobs.length=0;dev.mount=true;P.sit=false;P.x=146;P.y=475;P.dir=1;P.target=null;inv.equip.weapon='yewbow';"
            "const R={x:P.x-26,y:P.y+10,dir:1,cls:'wizard',ph:0.27,lvl:14};R.img=peerImg({cls:'wizard',w:'oakstaff',ch:'',hd:'',lg:'',oh:''});window.__R=R;"
            "const src=drawMounted.toString().replace(/^function drawMounted\\(pim,moving\\)/,'function(pim,moving,R)').replace(/player\\./g,'R.').replace(/\\bCLS\\b/g,'R.cls').replace(/\\btime\\b/g,'(time+R.ph)');"
            "const dm2=(0,eval)('('+src+')'),orig=drawMounted;"
            "drawMounted=function(pim,moving){const two=()=>{shadow(R.x,R.y,14);dm2(R.img,true,R)};if(R.y<player.y)two();orig(pim,moving);if(R.y>=player.y)two()};"
            "F.tick=i=>{P.tx=P.x+40;P.ty=475;P.dir=1;};F.post=i=>{R.x=P.x-26+Math.sin(time*0.9)*3;R.y=P.y+11};"
            "F.focus=()=>[P.x-10,P.y-6];F.sm=1;"),
]

# 5. DYNAMIC SPELLS: short shots, one spell style each, cast at (or near) a real mob of that area. spell() builds the JS:
# the caster stands GAP px left of one kept mob (held in place; it may bite back if bite=1), casts [(frame, ability)] through
# the game's own cast() (negative frames = during warm-up, so a long cast is already in its hold when filming starts).
def spell(name, cls, area, mob, gap, casts, frames, weapon, level=14, warm=0, bite=0, hurt=0, dy=0, fx=0.5, S=8, extra='', what='', off=None, pos=None, amb=1.0):
    js = ("const m=G.mobs.find(o=>o.type==='%s'&&!o.dead);const KEEP=[m];" % mob + CLEAR +
          "inv.equip.weapon=%s;%s"
          "%sP.x=m.x-%d;P.y=m.y+%d;P.dir=1;P.tx=null;P.target=m;m.hx=m.x;m.hy=m.y;m.emerge=null;m.hp=m.maxhp=99999;m.casting=null;m.bolt=99;m.castT=99;m.chargeCd=99;"
          "m.state='chase';m.threat={p:999,pet:0};m.atk=%s;m.dir=-1;"
          "const C=%s;if(%d)P.hp=Math.round(maxHP(P.lvl)*%s);"
          "F.tick=i=>{P.tx=null;P.mp=999;m.root=99;%s"
          "  C.forEach(([f,id])=>{if(f===i){P.gcd=0;P.cds[id]=0;P.cast=null;P.dir=1;P.target=m;cast(ABI[id],true)}})};"
          "F.focus=()=>[P.x+%d*%s,P.y-9];F.sm=1;%s") % (
          weapon, ("inv.equip.offhand=%r;" % off) if off else "delete inv.equip.offhand;", ("m.x=%d;m.y=%d;" % pos) if pos else "", gap, dy,
          '0.6' if bite else '99', json.dumps(casts), 1 if hurt else 0, hurt or 1,
          ("if(P.hp<maxHP(P.lvl)*0.3)P.hp=Math.round(maxHP(P.lvl)*0.3);" if bite else "P.hp=Math.max(P.hp,1);"),
          gap, fx, extra)
    return dict(name=name, cls=cls, level=level, area=area, S=S, frames=frames, warm=warm, amb=amb, setup=js, what=what)

PETFIX = "let had=null;F.post=i=>{if(pet&&pet!==had){had=pet;pet.x=P.x-24;pet.target=m}};"
SHOTS += [
 spell('sp_necro_raise', 'necro', 'graveyard', 'rat', 52, [[-55, 'raise']], 66, "'malstaff'", warm=55, extra=PETFIX),
 spell('sp_magician_summon', 'magician', 'crossroads', 'beetle', 50, [[-55, 'fire']], 66, "'emberscep'", warm=55, extra=PETFIX),
 spell('sp_frostbolt', 'wizard', 'wolfwood', 'wolf', 50, [[3, 'frost'], [36, 'frost']], 60, "'lowmoon'", pos=(896,499), S=7),
 spell('sp_druid_heal', 'druid', 'crossroads', 'rat', 20, [[6, 'mend']], 62, "'mosscrook'", bite=1, hurt=0.45, warm=20, pos=(414,472)),
 spell('sp_bard_song', 'bard', 'crossroads', 'beetle', 26, [[2, 'smend'], [34, 'dirge']], 66,
       "Object.keys(ITEMS).find(k=>ITEMS[k].wt==='rapier'&&ITEMS[k].look===2)", off='lute', warm=6),
]

META = {
 's_monk_alone': ('The Monk runs his kata alone by a Wolfwood campfire: three punches, Crane Kick, Flurry, the Whirling Flurry twirl, Dragon Strike.', 'Every move, no target needed'),
 's_monk_wolves': ('Same campfire: three wolves close in and trade bites with the Monk while he answers with palms, Flurry, the twirl, Leg Sweep and Dragon Strike.', 'Then the wolves arrive'),
 's_gear': ('One Warrior in front of the crossroads gate, swinging as his gear swaps on the beat: starter rags, Zone 1 blues, then Malrec\'s ember-and-ash pinks.', 'What you wear shows'),
 's_horses': ('A Ranger and a Wizard trot their horses side by side along the tree-lined crossroads road, past a campfire.', 'Ride out together'),
 'sp_necro_raise': ('Necromancer holds Raise Bones (summon hold, staff glowing), the skeleton appears in a green burst and walks toward a grave rat.', 'Raise the dead'),
 'sp_magician_summon': ('Magician holds his scepter upright through Summon Fire; the fire elemental appears and heads for a beetle.', 'Call up fire'),
 'sp_frostbolt': ('Wizard fires two Frost Bolts across the campfire clearing into a wolf, each landing with a frost burst and damage number.', 'Frost, straight to the face'),
 'sp_druid_heal': ('A hurt Druid, bitten by a rat, casts Mending Touch: the crook tip glows and a big green +120 comes up.', 'Patch yourself up'),
 'sp_bard_song': ('Bard strums his lute: Song of Mending (green notes, +19 heals), then Dirge (red notes) ticking damage on a beetle.', 'Fight to the music'),
}

def write_json():
    out = []
    for s in SHOTS:
        f = os.path.join(OUT, s['name'] + '.mp4')
        if not os.path.exists(f): continue
        n = len(os.listdir('/tmp/d4/solo_frames/' + s['name']))
        w, c = META[s['name']]
        out.append(dict(name=s['name'], file=f, seconds=round(n / 30, 2), what=w, caption_idea=c))
    json.dump(out, open(os.path.join(OUT, 'solo.json'), 'w'), indent=1)

def main():
    only = sys.argv[1:]
    res, errs = run(SHOTS, only)
    write_json()
    print('done', res)
    bad = {k: v for k, v in errs.items() if v}
    print('errors:', bad or 'none')

if __name__ == '__main__':
    main()
