#!/usr/bin/env python3
"""Records the web game's code-made sounds into fixed files for Godot (GODOT2 Q8: "sounds recorded", 3-5 versions each).

  python3 tools/godot_record_sounds.py            record the set (see PILOT below); also writes board.json
  python3 tools/godot_record_sounds.py --new      record only sounds that have no files yet; the others stay as they are
  python3 tools/godot_record_sounds.py --check    also play 3 sounds live (real-time AudioContext) and compare levels
  python3 tools/godot_record_sounds.py --board    only rewrite board.json (a map or a number changed, no sound did)
  python3 tools/godot_record_sounds.py --compare FILE   levels at the speaker, web game against Godot (FILE: see sound_check.gd)
  python3 tools/godot_record_sounds.py --list FILE   also write a listening list (absolute path + one line per file)

Why recorded and not rebuilt: every sound effect and scenery sound is built live by js/audio.js from the recipes in
js/data/sounds.js and js/data/ambience.js. Rebuilding that synth in Godot means a second sound engine to keep in step;
recording each recipe a few times (each take with its own dice for pitch wobble and noise) keeps today's sounds exactly.

How: loads the REAL js/data/sounds.js, js/audio.js, js/data/ambience.js and js/ambience.js in headless Chrome and renders
each sound with an OfflineAudioContext (faster than real time, sample-exact, no audio device). Loudness is the game's at
default settings, nothing normalised: the per-kind level (SOUND_MIX in js/data/music.js, sliders at their defaults), the
Master slider (its default -> SFX_MASTER boost), the compressor and the limiter are all in the chain, built by the game's own sfxBuild (it only adds the boost and limiter
for a "live" context, so the render tells it the offline context is live).

What a file holds (so Godot adds only what changes play to play):
  * baked: the recipe, its call-site level (MOB_CRY for monster cries, the ambience slider for scenery), the pitch wobble
    (`jit`) or the scenery pitch roll (spread evenly over its range across the takes), the random noise, the room echo.
  * NOT baked (sounds.json says what to do in Godot): the +-10% level wobble every play gets, scenery level rolls,
    distance (volume, treble cut, extra echo far off), left/right, walls, per-monster pitch and level (MOB_SFX) for the
    types close to their family's voice. Types far from it (gnaw 0.6, ironshell 0.75, brat 0.8) get their own files with
    pitch and level baked in, because speeding a file up or down would change its length too.
board.json: only what godot/sound/sound_board.gd reads while playing: per sound its files, limits, reach and how much
quieter the web's treble cut makes it with distance; per area its music and its scenery spots with their places on the map.
Files: 16-bit mono WAV, 44.1 kHz, the left channel of the game's stereo output (exactly what one speaker plays with the
sound in front of you). Godot imports WAV as QOA-compressed by default: tiny CPU cost to play, about 1/5 the size.
"""
import json, math, os, re, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'assets', 'sounds')
SR = 44100
TAKES = 4          # takes for a sound with dice in it; a sound with no dice gets 1
RENAME = {'malrec': 'iris'}   # glossary names, as tools/godot_convert_data.py writes them
LEAD = 0.3         # s of silence before the sound starts (tools/sound_measure.py: starting at 0 s reads attacks too quiet)

# What is recorded (GODOT2: crossroads + Warrior first, then the rat tunnel, the bosses' rooms and Dungeon 1). kind: sfx = your own sounds (Sound slider "sfx"),
# mob = monster voices (slider "mob"), talk = townsfolk (slider "talk"), amb = scenery spot sounds, crit = critter sounds (both on the Ambience slider).
# vol = the level the game's call adds on top of the recipe (baked in).
PILOT = [
    # Warrior: every move that lands is a weapon hit (Strike, Shield Bash, Cleave, Hamstring, Retaliation all play the
    # hit of what's in your hand; Throw Stone counts as a fist). Bandage, Taunt, Stance: no sound in the game.
    dict(name='hit_blade', kind='sfx', what='Warrior hit with a sword or axe (Strike, Shield Bash, Cleave, Hamstring)'),
    dict(name='crit_blade', kind='sfx', what='Warrior critical hit with a blade'),
    dict(name='hit_blunt', kind='sfx', what='Warrior hit with a mace or staff'),
    dict(name='crit_blunt', kind='sfx', what='Warrior critical hit with a mace or staff'),
    dict(name='hit_fist', kind='sfx', what='Throw Stone landing (counts as a fist hit)'),
    dict(name='crit_fist', kind='sfx', what='Throw Stone critical'),
    dict(name='hurt', kind='mob', what='something hits you: the muffled thud (alone, or under a monster attack at 0.55)'),
    dict(name='level_up', kind='sfx', what='level up: three music-box notes over a low bell'),
    # crossroads monsters (rat and beetle are pitch 1, level 1 in MOB_SFX)
    dict(name='notice_rat', kind='mob', vol='MOB_CRY', what='a rat spots you (eek-eek)'),
    dict(name='attack_rat', kind='mob', what='a rat bites you'),
    dict(name='die_rat', kind='mob', vol='MOB_CRY', what='a rat dies'),
    dict(name='notice_beetle', kind='mob', vol='MOB_CRY', what='a beetle spots you'),
    dict(name='attack_beetle', kind='mob', what='a beetle bites you'),
    dict(name='die_beetle', kind='mob', vol='MOB_CRY', what='a beetle dies'),
    # the rat tunnel (step 2). trat 0.95 and palerat 1.12 play the rat's files at that speed.
    *[dict(name='%s_%s' % (w, t), of='%s_%s' % (w, f), type=t, kind='mob', vol=None if w == 'attack' else 'MOB_CRY', what='%s: %s' % (n, d))
      for t, f, n in (('brat', 'rat', 'big tunnel rat'), ('gnaw', 'rat', 'Old Gnawbone'), ('ironshell', 'beetle', 'Ironshell'))
      for w, d in (('notice', 'spots you'), ('attack', 'hits you'), ('die', 'dies'))],
    dict(name='gnaw_squeal', kind='mob', what='Old Gnawbone shrieks for his rats'),
    dict(name='amb_rt_scurry', kind='amb', area='rat_tunnel', what='claws skittering, from the rat nearest you (spot)'),
    dict(name='amb_rt_squeak', kind='amb', area='rat_tunnel', far=True, what='a tiny squeak somewhere far off (not placed; its "far" sound is baked)'),
    dict(name='splash_in', kind='crit', what='anyone stepping into the creek'),
    # loot (only drops that matter make a sound) and the "UI" sounds (buttons are silent by the owner's rule)
    dict(name='chime_blue', kind='sfx', what='blue (rare) drop: a small silver bell struck twice'),
    dict(name='chime_pink', kind='sfx', what='pink (named) drop: a church bell'),
    dict(name='loot_key', kind='sfx', what='a summon key drops'),
    dict(name='loot_orb', kind='sfx', what='an enchant orb drops'),
    dict(name='loot_dust', kind='sfx', what="the Wizard's Orb breaks an item into dust"),
    dict(name='coins', kind='sfx', what='buy or sell at a shop (cha-ching)'),
    dict(name='nope', kind='sfx', what="can't do that (not ready, no mana, bags full): wooden tok-tok"),
    # crossroads scenery (in the game: spots from AMBIENCE.crossroads, critters from AMB_CRITTER; no beds or zone loops,
    # AMB_GAME has them off)
    dict(name='amb_chirp', kind='amb', what='crossroads songbird in the trees (spot)'),
    dict(name='amb_tw_crackle', kind='amb', what='campfire crackle (spot)'),
    dict(name='brook_d', kind='amb', what='the creek rolling, heard only at the bank (spot, plays in pairs)'),
    dict(name='crit_buzz', kind='amb', what='moths buzzing round a lantern (spot)'),
    dict(name='crit_caw', kind='crit', what='a crow caws as it takes off'),
    dict(name='crit_wings', kind='crit', what="a crow's wings as it lifts off"),
    dict(name='crit_chirp_a', kind='crit', what='a songbird chirp, take A (perched or taking off)'),
    dict(name='crit_chirp_b', kind='crit', what='a songbird chirp, take B'),
    dict(name='crit_frog', kind='crit', what='a frog croaks on the creek bank'),
    dict(name='crit_plop', kind='crit', what='a frog lands in the water'),
    dict(name='amb_ww_owl', kind='crit', what='the owl in the birch hoots'),
    dict(name='spark_pop', kind='crit', what='the campfire throws up sparks'),
    dict(name='amb_leaves', kind='amb', gust=1, what='a breeze in the leaves as a gust crosses you (sound_ambience.gd _breeze)'),
    # the bosses' rooms and Dungeon 1: whoever lives there, then the fights. Three takes each, two for what comes once a fight.
    *[dict(name='%s_%s' % (w, f), kind='mob', vol=None if w == 'attack' else 'MOB_CRY', takes=3, what='%s: %s' % (n, d))
      for f, n in (('skel', 'crypt skeleton'), ('boar', 'thornback boar'), ('dead', 'shambling or drowned corpse'), ('cult', 'cultist'))
      for w, d in (('notice', 'spots you'), ('attack', 'hits you'), ('die', 'dies'))],
    *[dict(name='%s_%s' % (w, t), of='%s_%s' % (w, f), type=t, kind='mob', vol=None if w == 'attack' else 'MOB_CRY', takes=2, what='%s: %s' % (n, w))
      for t, f, n, ws in (('boarboss', 'boar', 'the Boar Boss', 'notice attack die'), ('prior', 'cult', 'the Drowned Prior', 'notice attack'),
                          ('bellringer', 'cult', 'the Bellringer', 'notice attack'), ('malrec', 'cult', 'Brother Iris', 'notice attack die')) for w in ws.split()],
    dict(name='notice_king', kind='mob', vol='MOB_CRY', takes=2, what='the Skeleton King sees you'),
    dict(name='attack_king', kind='mob', takes=3, what="the Skeleton King's sword"),
    dict(name='die_wisp', kind='mob', vol='MOB_CRY', takes=2, what='a wisp goes out'),
    *[dict(name=n, kind='mob', takes=k, what=d) for n, k, d in (
        ('bone_fly', 2, "Bone Throw leaves the King's hand"), ('bone_hit', 3, 'the bone cracks where it lands; a rib snapping out'),
        ('king_rip', 1, 'he tears his skull off'), ('king_bats', 1, 'bats burst out of his neck'), ('king_crumble', 1, 'he falls apart'),
        ('king_sword', 1, 'his sword hits the floor'), ('king_crown', 1, 'and his crown'),
        ('boar_hoof', 3, "a hoofbeat of the boar's rush"), ('boar_ram', 2, 'a boar runs into you'), ('bb_scrape', 3, 'the Boar Boss paws the ground'),
        ('bb_snort', 1, 'his charge is locked'), ('bb_skid', 1, 'he skids'), ('bb_crash', 1, 'he runs into rock'), ('bb_huff', 2, 'dazed'),
        ('prior_grasp', 2, 'pale hands come up'), ('prior_gone', 1, 'the Prior wails and sinks away'),
        ('boss_toll', 2, "the Bellringer's toll"), ('bell_gone', 1, 'the Bellringer howls and is gone'),
        ('candle_wake', 3, "a candle flares for Brother Iris"), ('ash_bolt', 3, 'fire let loose'), ('dead_rise', 1, 'his second arms tear out'),
        ('mob_mend', 2, 'a heal lands on a monster'), ('demon_chant', 1, 'the watching eye leaves the robes'))],
    # the graveyard's, Wolfwood's, the chapel's and the crypt's own voices
    *[dict(name='%s_%s' % (w, f), kind='mob', vol=None if w == 'attack' else 'MOB_CRY', takes=3 if f != 'bride' else 2, what='%s: %s' % (n, d))
      for f, n, ws in (('wolf', 'blight wolf', 'notice attack die'), ('bride', 'the Weeping Bride', 'notice attack die'), ('wisp', 'ash wisp', 'notice attack'))
      for w, d in (('notice', 'spots you'), ('attack', 'hits you'), ('die', 'dies')) if w in ws.split()],
    *[dict(name='%s_%s' % (w, t), of='%s_%s' % (w, f), type=t, kind='mob', vol=None if w == 'attack' else 'MOB_CRY', takes=2, what='%s: %s' % (n, w))
      for t, f, n in (('greyfang', 'wolf', 'Greyfang'), ('cbat', 'rat', 'a crypt bat')) for w in ('notice', 'attack', 'die')],
    # what the small life does (AMB_CRITTER; godot/screen/fx/life says when)
    *[dict(name=n, kind='crit', takes=k, what=d) for n, k, d in (
        ('crit_bubble', 4, 'a marsh gas bubble pops'), ('crit_rustle', 4, 'a rabbit bolts through the leaves, and each hop'),
        ('crit_brush', 4, 'a deer pushes into the bushes'), ('crit_hoof', 4, "a deer's hoof comes down as it bounds"), ('crit_clop', 4, "a paddock horse's hoof"), ('amb_tw_horse', 3, 'a horse snorts'),
        ('amb_rt_drip', 4, 'a drop lands in a tunnel pool'), ('amb_d1_drip', 4, "a drop lands in the dungeon's flood"),
        ('amb_rt_trickle', 3, 'crumbs of earth land'), ('amb_rt_clod', 3, 'a clod of earth lands'), ('fish_swirl', 3, 'a cave fish darts'),
        ('fish_out', 3, 'a fish leaps out of the pond'), ('amb_ch_plop', 3, 'and lands back in'), ('crit_bat', 4, 'a bat chitters'),
        ('dog_bark', 4, 'the farm dog barks'), ('dog_huff', 3, 'the farm dog lifts its head'))],
    # scenery of the other areas (their spots in AMBIENCE)
    *[dict(name=n, kind='amb', area=a, takes=k, far=f, what=d) for n, a, k, f, d in (
        ('amb_ww_howl', 'wolfwood', 2, True, 'a wolf howls far off (not placed)'), ('amb_ww_twig', 'wolfwood', 4, False, 'a twig snaps in the trees'),
        ('tree_rustle', 'wolfwood', 4, False, 'leaves rustle in a tree'), ('crit_cricket', 'graveyard', 4, False, 'crickets by the pool'),
        ('amb_gy_lap', 'graveyard', 4, False, 'the pool laps'), ('amb_gy_raven', 'graveyard', 3, False, 'a raven in the dead oak'),
        ('amb_gy_bell', 'graveyard', 1, False, 'the graveyard bell, one stroke'), ('amb_ch_finch', 'chapel', 4, False, 'a finch in the chapel trees'),
        ('amb_ch_bell', 'chapel', 2, False, 'the fallen bell hums'), ('amb_cy_bones', 'crypt', 4, False, 'bones rattle on the nearest skeleton'),
        ('amb_cy_pebble', 'crypt', 3, False, 'a pebble bounces somewhere close'), ('amb_d1_lap', 'dungeon1', 4, False, 'the flood laps'),
        ('amb_d1_bell', 'dungeon1', 2, True, 'a muffled bell, far off (not placed)'), ('amb_d2_whisper', 'dungeon1_f2', 3, False, 'the nearest cultist whispers'),
        ('amb_d2_tick', 'dungeon1_f2', 4, False, 'the bell mold ticks as it cools'), ('amb_d2_ember', 'dungeon1_f2', 4, False, 'embers crackle'),
        ('amb_d2_hiss', 'dungeon1_f2', 3, False, 'the ember pit hisses'), ('amb_d2_swell', 'dungeon1_f2', 2, True, 'the ritual swells, far off (not placed)'),
        ('amb_bc_snuffle', 'boar_cave', 4, False, 'a resting boar snuffles'))],
    dict(name='amb_bc_snuffle_low', of='amb_bc_snuffle', at='mob:boarboss', kind='amb', area='boar_cave', takes=2, what='the Boar Boss breathes in his sleep'),
    dict(name='amb_bc_straw', kind='amb', area='boar_cave', steps=1, what='straw under a foot'),
    # Town 1's folk, on the frame you see (AMB_FOLK), and the wizard's orb: one swell of its hum (AMB_BEDS.bed_orbhum, pulse)
    dict(name='amb_tw_anvil', kind='amb', folk='smith', takes=3, what="the smith's hammer lands"),
    dict(name='coin_flip', kind='amb', folk='bank', takes=3, what='the banker flips a coin'),
    dict(name='orb_twinkle', kind='amb', folk='wizard', takes=3, what="a spark off the wizard's orb"),
    # townsfolk talking: one mumbled syllable each at their own pitch (TALK_VOICE); sound_talk.gd strings them into a line's mumble
    *[dict(name='talk_' + k, of='talk_' + v, type=k, kind='talk', takes=3, what='%s: one syllable' % n) for k, v, n in (
        ('smith', 'gravel', 'the smith'), ('gems', 'clear', 'the gem cutter'), ('bank', 'clear', 'the banker'), ('marrow', 'clear', 'Marrow'),
        ('wizard', 'breath', 'the wizard'), ('fisher', 'breath', 'Old Wick'), ('stable', 'gravel', 'the stable master'), ('digger', 'gravel', 'the gravedigger'))],
    dict(name='orb_hum', kind='amb', area='town1', bed='bed_orbhum', takes=2, what="the wizard's orb hums: one swell"),
]

AREAS = ['crossroads', 'rat_tunnel', 'crypt', 'boar_cave', 'dungeon1', 'dungeon1_f2', 'graveyard', 'wolfwood', 'chapel', 'town1']   # the areas whose spots and music go into board.json

# The crypt bats' voice is one line inside js/cryptbats.js, which needs the whole game: only that line is taken.
CBAT = re.search(r'MOB_SFX\.cbat=\{[^}]*\}', open(os.path.join(ROOT, 'js', 'cryptbats.js')).read()).group(0)

PAGE = """<!DOCTYPE html><html><body><script>var settings={sound:true},player={x:0,y:0};</script>
<script src="js/data/sounds.js"></script><script src="js/data/chant_takes.js"></script><script src="js/data/music.js"></script><script src="js/audio.js"></script>
<script src="js/data/ambience.js"></script><script src="js/ambience.js"></script>
<script>
%(cbat)s;
// Real-time tap (the --check): every node the game connects to the speakers is also fed to a recorder.
const _conn=AudioNode.prototype.connect;window._toDest=[];
AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode)_toDest.push(this);return _conn.call(this,d,...a)};
// Does this recipe roll dice (pitch wobble, or noise read from a random spot)? The room echo's random tail doesn't count.
function dice(R){return !!(R.jit>0||(R.layers||[]).some(L=>(L.wave==='noise'||L.wave==='impulse')&&L.fix==null))}
function recipe(name,kind){return kind==='amb'||kind==='crit'?AMB_SOUNDS[name]:SOUNDS[name]}
// Render one take. pitch/vol as the game's call would pass them. far: 0..1 = how far across its reach (treble cut, echo),
// true = an unplaced far-off sound, 'wall' = behind a wall. Returns the left channel.
async function take(name,kind,pitch,vol,secs,far){const R=recipe(name,kind),wall=far==='wall';far=far||0;
  const ctx=new OfflineAudioContext(2,Math.ceil(44100*secs),44100);
  const AC=window.AudioContext;window.AudioContext=OfflineAudioContext; // sfxBuild adds the live boost + limiter only for a live context
  let b;try{b=sfxBuild(ctx)}finally{window.AudioContext=AC}
  if(kind==='amb'||kind==='crit'){const g=ctx.createGain();g.gain.value=ambVolume();g.connect(b.m); // the Ambience slider's bus (ambBus)
    ambPlay(ctx,b.nb,b.rv,g,name,%(lead)s,vol,0,wall?0.85:far,pitch)}
  else{const lp=wall?AMB_DIST.wallLp:far>0.1?Math.round(AMB_DIST.lpNear*Math.pow(AMB_DIST.lpFar/AMB_DIST.lpNear,far)):0; // sndSpace
    sfxBuildSound(ctx,b.nb,b.rv,b.m,R,%(lead)s,pitch,vol,lp,0)}
  const buf=await ctx.startRendering();return Array.from(buf.getChannelData(0))}
// One swell of a bed that comes and goes (js/ambience.js ambBedBuild, `pulse`): the orb's hum. Its distance is only loudness.
async function takeBed(name,pitch,vol,secs){const ctx=new OfflineAudioContext(2,Math.ceil(44100*secs),44100);
  const AC=window.AudioContext;window.AudioContext=OfflineAudioContext;let b;try{b=sfxBuild(ctx)}finally{window.AudioContext=AC}
  const g=ctx.createGain();g.gain.value=ambVolume();g.connect(b.m);const pan=ctx.createStereoPanner();pan.connect(g);
  const B=ambBedBuild(ctx,b.nb,AMB_BEDS[name],pan,0,vol,0.01);B.pt=%(lead)s;ambBedDrift(B,0,%(lead)s+0.01);
  const buf=await ctx.startRendering();return Array.from(buf.getChannelData(0))}
// Music joins after the compressor (js/music.js musGet): file -> its level -> Master boost -> limiter. Returns the level that
// chain gives the file, so Godot can play the mp3 straight at it.
async function musicGain(file){const mp3=await (await fetch(file)).arrayBuffer(),probe=new OfflineAudioContext(2,44100,44100),A=await probe.decodeAudioData(mp3);
  const ctx=new OfflineAudioContext(2,44100*40,44100),s=ctx.createBufferSource();s.buffer=A;const AC=window.AudioContext;window.AudioContext=OfflineAudioContext;
  aboost=null;try{sfxBuild(ctx)}finally{window.AudioContext=AC}
  const g=ctx.createGain();g.gain.value=MUSIC_LEVEL*mixVol('musVol');s.connect(g);g.connect(aboost);s.start(0,20);const out=await ctx.startRendering();
  const e=(b,o,n)=>{let q=0;for(let c=0;c<2;c++){const d=b.getChannelData(Math.min(c,b.numberOfChannels-1));for(let i=o;i<o+n;i++)q+=d[i]*d[i]}return q};
  const n=Math.floor(44100*Math.min(38,A.duration-22));return Math.sqrt(e(out,44100,n)/e(A,44100*21,n))}
// The same sound through the game's real sfx() on a live AudioContext, captured for `secs` seconds.
async function live(name,o,secs){audioWake();await actx.resume();
  const rec=actx.createScriptProcessor(4096,2,2),got=[];rec.onaudioprocess=e=>{got.push(Array.from(e.inputBuffer.getChannelData(0)))};
  _toDest.forEach(n=>_conn.call(n,rec));const z=actx.createGain();z.gain.value=0;_conn.call(rec,z);_conn.call(z,actx.destination);
  await new Promise(r=>setTimeout(r,300));sfx(name,o);await new Promise(r=>setTimeout(r,secs*1000));
  rec.disconnect();return {sr:actx.sampleRate,x:[].concat(...got)}}
</script></body></html>""" % {'lead': LEAD, 'cbat': CBAT}


def db(x):
    return 20 * math.log10(max(x, 1e-9))


def trim(x):
    """Cut the lead-in and the silent tail (below -80 dB, where the game's envelopes end), keep a 5 ms fade-out."""
    x = np.asarray(x, dtype=np.float64)
    on = np.nonzero(np.abs(x) > 1e-4)[0]
    if not len(on): return x[:1]
    a = max(int(LEAD * SR), on[0] - int(0.001 * SR))   # start 1 ms before the first sound (the compressor's look-ahead)
    b = min(len(x), on[-1] + int(0.005 * SR))
    y = x[a:b].copy(); f = min(len(y), int(0.005 * SR)); y[-f:] *= np.linspace(1, 0, f)
    return y


def stats(y, sr=SR):
    w = int(sr * 0.05)
    rms = max(np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, max(1, len(y) - w), w // 2)) if len(y) > w else np.sqrt(np.mean(y ** 2))
    return {'peak_db': round(db(np.max(np.abs(y))), 2), 'rms50_db': round(db(rms), 2)}


def write_wav(path, y):
    if np.max(np.abs(y)) > 1: print('  WARN clipped:', path)
    pcm = np.clip(np.round(y * 32767), -32768, 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def open_page(p, live=False):
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,
                           args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page()
    pg.route('http://local/', lambda r: r.fulfill(body=PAGE, content_type='text/html'))
    pg.route(re.compile(r'http://local/(js|audio)/'), lambda r: r.fulfill(path=os.path.join(ROOT, r.request.url.split('http://local/')[1].split('?')[0])))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://local/')
    return br, pg, errs


INFO_JS = """([P,AR])=>{const out={};
 const KEEP=['vol','jit','max','gap','cd','rev'];
 P.forEach(s=>{const A=AMBIENCE[s.area||'crossroads'];
  if(s.bed){const B=AMB_BEDS[s.bed],Z=A.loops.find(Z=>Z.bed===s.bed),v=SFX_BASE*AMB_LEVEL*(Z.vol||1),P=B.pulse;
   out[s.name]={recipe_vol:1,len:P.on[1]+P.fall,dice:true,limits:{},callVol:v,bakedLevel:v*ambVolume(),reach:ambReach(s.bed,Z),
    spot:{every:[P.on[0]+P.off[0],P.on[1]+P.off[1]],at:Z.at}};return}
  const R=recipe(s.of||s.name,s.kind);if(!R){out[s.name]=null;return}
  const o={recipe_vol:R.vol||1,len:sfxLen(R),dice:dice(R),limits:{}};KEEP.forEach(k=>{if(R[k]!=null)o.limits[k]=R[k]});
  if(s.gust){o.callVol=SFX_BASE*AMB_LEVEL;o.pitchRoll=[0.92,1.08];o.volRoll=null;o.reach=ambReach(s.name,{range:14});o.tier=null} // the web never plays it: Godot's wind does
  else if(s.folk||s.steps){const E=s.steps?A.steps:AMB_FOLK[s.folk].find(E=>E.s===s.name);o.callVol=SFX_BASE*AMB_LEVEL;
   o.pitchRoll=s.steps?E.pitch:[0.97,1.03];o.volRoll=s.steps?E.vol:null;o.reach=ambReach(s.name,E);o.tier=AMB_TIER[s.name]||null}
  else if(s.kind==='amb'){const S=A.spots.find(S=>S.s===(s.of||s.name)&&(!s.at||S.at===s.at));o.spot={every:S.every,pitch:S.pitch||null,vol:S.vol||null,burst:S.burst||null,burstGap:S.burstGap||null,at:S.at};
   o.callVol=SFX_BASE*AMB_LEVEL*(A.spotVol||1);o.pitchRoll=S.pitch||null;o.volRoll=S.vol||null;o.reach=ambReach(s.name,S);o.tier=AMB_TIER[s.name]||null}
  else if(s.kind==='crit'){const ks=Object.keys(AMB_CRITTER).filter(k=>AMB_CRITTER[k].s.indexOf(s.name)>=0),C=AMB_CRITTER[ks[0]];
   o.critters=ks;o.callVol=SFX_BASE*AMB_LEVEL;o.pitchRoll=C.pitch||null;o.volRoll=C.vol||null;o.reach=ambReach(C.s[0],C);o.tier=AMB_TIER[s.name]||null;
   o.critter={max:C.max||2,win:C.win||1,delay:C.delay||null,with:C.s,at:C.at||null,chance:C.p||null}}
  else{const V=s.kind==='talk'?TALK_VOICE[s.type]:s.type?MOB_SFX[s.type]:{};o.typePitch=V.p||1;o.callMult=(s.vol==='MOB_CRY'?MOB_CRY:1)*(V.v||1);o.slider={mob:'mobVol',talk:'talkVol'}[s.kind]||'sfxVol'; // sfx(): SFX_BASE x slider x recipe vol x the call's vol
   o.callVol=SFX_BASE*sfxVol(s.kind)*(R.vol||1)*o.callMult;
   if(s.kind==='mob'&&s.name!=='hurt')o.reach={range:MOB_SFX_FAR*2/16,ref:3,roll:0.4}}
  o.bakedLevel=s.kind==='amb'||s.kind==='crit'?o.callVol*(R.vol||1)*ambVolume():o.callVol; // everything multiplied into the layers' level
  out[s.name]=o});
 return {sounds:out,mob_sfx:MOB_SFX,amb_reach:AMB_REACH,amb_dist:AMB_DIST,amb_far:AMB_FAR,talk:{voices:TALK_VOICE,tune:TALK_TUNE},hurt_under:HURT_UNDER,mob_cry:MOB_CRY,
  areas:Object.fromEntries(AR.map(a=>[a,{spots:(AMBIENCE[a]||{}).spots||[],steps:(AMBIENCE[a]||{}).steps||null,music:MUSIC[a]}])),pieces:MUSIC_PIECES,boss_music:BOSS_MUSIC,critters:AMB_CRITTER,folk:AMB_FOLK,music_back:MUSIC_BACK,mix:SOUND_MIX,
  others:OTHERS,limit:SFX_LIMIT,sfx_master:SFX_MASTER,loot:{wait:LOOT_WAIT,beat:LOOT_BEAT,cd:LOOT_CD}}}"""


def record(listfile=None, new_only=False):
    os.makedirs(OUT, exist_ok=True)
    old = {e['name']: e for e in json.load(open(os.path.join(OUT, 'sounds.json')))['sounds']} if new_only else {}
    with sync_playwright() as p:
        br, pg, errs = open_page(p)
        info = pg.evaluate(INFO_JS, [PILOT, AREAS])
        missing = [s['name'] for s in PILOT if info['sounds'][s['name']] is None]
        if missing: sys.exit('STOP: these recipes are not in the game: %s' % missing)
        sounds, lines = [], []
        for s in PILOT:
            if s['name'] in old:
                sounds.append(old[s['name']])
                continue
            I = info['sounds'][s['name']]
            # dice: the recipe's own (jit, random noise) or a pitch roll at the call (scenery)
            n = s.get('takes', TAKES) if (I['dice'] or I.get('pitchRoll')) else 1
            if I.get('pitchRoll'): lo, hi = I['pitchRoll']
            else: j = I['limits'].get('jit', 0); lo, hi = 1 - j, 1 + j
            tp = I.get('typePitch', 1)
            pitches = [1.0 * tp] if n == 1 else [round((lo + (hi - lo) * (i + 0.5) / n) * tp, 4) for i in range(n)]  # spread evenly
            secs = LEAD + I['len'] / min(pitches) + 1.5
            rname, far = s.get('of', s['name']), bool(s.get('far'))
            files, st = [], []
            for i, pt in enumerate(pitches):
                y = trim(pg.evaluate('([n,p,v,s])=>takeBed(n,p,v,s)', [s['bed'], pt, I['callVol'], secs]) if s.get('bed') else
                         pg.evaluate('([n,k,p,v,s,f])=>take(n,k,p,v,s,f)', [rname, s['kind'], pt, I['callVol'], secs, far]))
                fn = '%s_%d.wav' % (s['name'], i + 1)
                write_wav(os.path.join(OUT, fn), y)
                files.append(fn); st.append(dict(stats(y), pitch=pt, len_s=round(len(y) / SR, 3)))
                lines.append('%s\t%s%s' % (os.path.join(OUT, fn), s['what'], '' if n == 1 else ' (take %d of %d, pitch x%.3f)' % (i + 1, n, pt)))
            e = dict(name=s['name'], what=s['what'], kind=s['kind'], recipe=('AMB_SOUNDS.' if s['kind'] in ('amb', 'crit') else 'SOUNDS.') + rname,
                     variants=len(files), files=files, takes=st, one_shot=True, loop=False,
                     random=('dice in the recipe' if I['dice'] else 'pitch roll at the call') if n > 1 else 'none: one fixed take',
                     base_volume=I['recipe_vol'], baked_level=round(I['bakedLevel'], 4),
                     play=dict(vol_wobble=0.1 if s['kind'] in ('sfx', 'mob', 'talk') else 0, limits=I['limits']))
            if s['kind'] in ('sfx', 'mob', 'talk'): e['play']['slider'] = I['slider']
            for k in ('reach', 'tier', 'volRoll', 'spot', 'critters', 'critter'):
                if I.get(k) is not None: e['play'][{'volRoll': 'vol_roll'}.get(k, k)] = I[k]
            if s.get('bed'): e['play']['dull_db'], e['play']['wall_db'] = [0.0] * 5, 0.0
            elif I.get('reach') and not far:  # what the treble cut costs in level at 0, 1/4, 1/2, 3/4 and all of its reach, and behind a wall
                pw = [max(1e-20, sum(float(np.sum(np.square(pg.evaluate('([n,k,p,v,s,f])=>take(n,k,p,v,s,f)', [rname, s['kind'], tp, I['callVol'], secs, f])))) for _ in range(3)))
                      for f in (0, 0.25, 0.5, 0.75, 1, 'wall')]
                L = [round(10 * math.log10(x / pw[0]), 1) for x in pw]
                e['play']['dull_db'], e['play']['wall_db'] = L[:5], L[5]
            if s.get('type'): e['type'], e['family_sound'] = s['type'], rname
            e['ring'] = round(I['len'] / tp, 3)   # the recipe's length (sfxLen), for "loot waits for the death cry"
            sounds.append(e)
            print('  %-15s %d take%s  peak %6.1f dB  len %.2f s' % (s['name'], n, ' ' if n == 1 else 's', max(t['peak_db'] for t in st), max(t['len_s'] for t in st)), flush=True)
        gains = {}
        for M in dict.fromkeys([info['areas'][a]['music'] for a in AREAS] + ['king', 'iris', 'iris2']):
            if M: gains[M] = round(pg.evaluate('f=>musicGain(f)', info['pieces'][M]['file']), 5)
        print('  music gain:', gains)
        if errs: print('  page errors:', errs)
        br.close()
    meta = dict(made_by='tools/godot_record_sounds.py', sample_rate=SR, format='wav 16-bit mono (left channel of the game mix)',
                settings='game defaults: every slider at its default (mix below), Master boost %s, compressor + limiter baked' % info['sfx_master'], mix=info['mix'], music_gain=gains,
                game=dict((k, info[k]) for k in ('mob_sfx', 'amb_reach', 'amb_dist', 'amb_far', 'hurt_under', 'mob_cry', 'others', 'limit', 'loot')),
                sounds=sounds)
    with open(os.path.join(OUT, 'sounds.json'), 'w') as f: json.dump(meta, f, indent=1)
    write_board(info, sounds, gains)
    if listfile:
        with open(listfile, 'w') as f: f.write('\n'.join(lines) + '\n')
    print('%d sounds, %d files -> %s' % (len(sounds), sum(e['variants'] for e in sounds), OUT))
    return meta


def sources(area, at, skip):
    """js/ambience.js ambSources: the middles (px) of every tile or object a spot can come from."""
    A = area_json(area)
    T, out = A['tile_px'], []
    for part in at.split(' '):
        kind, ks = part.split(':'); ks = ks.split(',')
        if kind == 'obj': out += [((o['tile'][0] + o['size'][0] / 2) * T, (o['tile'][1] + o['size'][1] / 2) * T) for o in A['objects'] if o['kind'] in ks]
        if kind == 'tile': out += [(x * T + T / 2, y * T + T / 2) for y, r in enumerate(A['tiles']) for x, c in enumerate(r) if c in ks]
    return [int(v) for x, y in out if not any(b[0] <= x / T <= b[2] + 1 and b[1] <= y / T <= b[3] + 1 for b in skip or []) for v in (x, y)]


def area_json(area):
    return json.load(open(os.path.join(ROOT, 'godot', 'game', 'areas', 'generated', area, 'area.json')))


def moths(area):
    """js/ambience.js ambCrits: a moth buzzes from the light it circles."""
    d = os.path.join(ROOT, 'godot', 'assets', area)
    L, (ox, oy) = json.load(open(os.path.join(d, 'life.json'))), json.load(open(os.path.join(d, 'meta.json')))['origin']
    return [int(v) for c in L['critters'] if c['kind'] == 'moth' for v in (c['x'] - ox, c['y'] - oy - 6)]


def boxes(area, at, pad):
    """js/ambience.js ambSteps: the px boxes round the objects that sound under a foot."""
    A = area_json(area); T, ks = A['tile_px'], at.split(':')[1].split(',')
    return [[(o['tile'][0] - pad) * T, (o['tile'][1] - pad) * T, (o['tile'][0] + o['size'][0] + pad) * T, (o['tile'][1] + o['size'][1] + pad) * T] for o in A['objects'] if o['kind'] in ks]


def shift(sounds, name, roll):
    """How much higher (or lower) than its recorded takes a place rolls this sound's pitch; 1 when it's about the same."""
    e = next(e for e in sounds if e['name'] == name)
    mid = sum(t['pitch'] for t in e['takes']) / len(e['takes'])
    k = round((sum(roll) / 2 if roll else 1) / mid, 3)
    return k if abs(k - 1) > 0.02 else 1


def heard(area, crit):
    """The animals' sounds an area needs ready."""
    L = json.load(open(os.path.join(ROOT, 'godot', 'assets', area, 'life.json')))
    of = dict(crow=['crow'], frog=['frog', 'frog_plop'], rabbit=['rabbit', 'rabbit_hop'], deer=['deer_hoof', 'deer_cover'], horse=['horse', 'horse_clop'], cavefish=['fish_swirl'], owl=['owl'],
              bat=['bat'], dog=['dog_bark', 'dog_huff'], bubbles=['bubble_pop'], fishjump=['fish', 'fish_out'])
    ks = [k for c in L['critters'] for k in (['songbird_a', 'songbird_b'] if c.get('song') else of.get(c['kind'], []))]
    ks += ['spark'] * bool(L['fires'] or L['rings']) + ['drip_earth' if L['under'] == 'earth' else 'drip_vault'] * bool(L['drips'] and L['under']) + ['dirt_trickle', 'dirt_clod'] * bool(L['dirt'] or L['pillars'])
    return sorted({s for k in ks if k in crit for s in crit[k]['s']})


def piece(info, gains, name):
    """One song as sound_music.gd reads it. loop: [where it starts over, where it ends] in seconds of the decoded file, past the
    silence every mp3 encoder adds at both ends (browsers cut that themselves)."""
    P = info['pieces'][name]
    o = dict(piece=name, file=P['file'].split('?')[0], url=P['file'], gap=P.get('gap', [0, 0]), gain=round(gains[name] * P.get('vol', 1), 5))
    if P.get('from'): o['follows'] = P['from']
    if P.get('loop'):
        b = open(os.path.join(ROOT, o['file']), 'rb').read(8192)
        i = max(b.find(b'Xing'), b.find(b'Info')); fl = b[i + 7]
        frames = int.from_bytes(b[i + 8:i + 12], 'big')
        q = b[i + 8 + 4 * (fl & 1) + 2 * (fl & 2) + 25 * (fl & 4) + (fl & 8) // 2 + 21:]
        delay, pad = q[0] << 4 | q[1] >> 4, (q[1] & 15) << 8 | q[2]
        start = delay + 529                      # 529: the decoder's own delay
        o['loop'] = [round(start / SR, 5), round((start + frames * 1152 - delay - pad) / SR, 5)]
    return o


def write_board(info, sounds, gains):
    """The small file the game reads (godot/sound/sound_board.gd). Built from the same run, so no number is copied by hand."""
    S = {}
    for e in sounds:
        P, L = e['play'], e['play']['limits']
        o = dict(files=e['files'], kind=e['kind'], max=L.get('max', 3), gap=L.get('gap', 0), cd=L.get('cd', 0), wobble=P['vol_wobble'], ring=e['ring'])
        if e['kind'] in ('amb', 'crit'): o['centre'] = 0.7071       # the web's panner is already in these files at its centre level
        if e.get('type'): o['shares'] = e['family_sound']           # counts against the family's limits, as in the web game
        if P.get('reach'): o['reach'] = {k: v for k, v in P['reach'].items() if v is not None}
        if 'dull_db' in P: o['dull_db'], o['wall_db'] = P['dull_db'], P['wall_db']
        if P.get('critter') and e['name'] == 'splash_in': o['per_window'], o['window'], o['roll'] = P['critter']['max'], P['critter']['win'], P['vol_roll']
        S[e['name']] = o
    own = {(RENAME.get(e['type'], e['type']), e['family_sound']): e['name'] for e in sounds if e.get('type')}
    voices = {}
    for js, v in info['mob_sfx'].items():
        t = RENAME.get(js, js)
        words = [w for w in ('notice', 'attack', 'die') if '%s_%s' % (w, v['fam']) in S]
        if words: voices[t] = {}
        for w in words:
            f = '%s_%s' % (w, v['fam'])
            voices[t][w] = dict(s=own[(t, f)]) if (t, f) in own else dict(s=f, p=v.get('p', 1), v=v.get('v', 1))
    crit = {}
    for k, C in info['critters'].items():          # what an animal does -> its sounds (js/ambience.js ambCritter)
        if all(n in S for n in C['s']):
            crit[k] = dict(s=C['s'], at=C.get('at') or [0] * len(C['s']), chance=C.get('p') or [1] * len(C['s']), delay=C.get('delay') or [0, 0], max=C.get('max', 2), window=C.get('win', 1),
                           roll=C.get('vol') or [1, 1], pitch=[shift(sounds, n, C.get('pitch')) for n in C['s']])
        else: print('  no recording for critter', k)
    seqs = json.load(open(os.path.join(ROOT, 'godot', 'assets', 'folk', 'folk.json')))['kinds']
    folk = {k: dict(loop=round(sum(q[1] for q in seqs[k]['seq']), 3), at=[dict(t=e['at'] / 1000, s=e['s'], vol=e.get('vol', 1), chance=e.get('p', 1)) for e in L if e['s'] in S])
            for k, L in info['folk'].items()}
    areas = {}
    for a in AREAS:
        A, spots = info['areas'][a], []
        for sp in A['spots']:
            name = {'amb_bc_bird': 'amb_chirp'}.get(sp['s'], sp['s'])        # the same recipe under a second name
            if sp['at'] == 'mob:boarboss': name += '_low'
            if name not in S: continue
            o = dict(s=name, every=sp['every'], burst=sp.get('burst') or [1, 1], burst_gap=sp.get('burstGap') or [0.3, 0.3], roll=sp.get('vol') or [1, 1], first=sp.get('first', 0))
            k = shift(sounds, name, sp.get('pitch'))
            if k != 1: o['pitch'] = k                                          # this area rolls it higher or lower than it was recorded
            if name != sp['s'] and sp.get('range') and '_low' not in name: o['reach'] = dict(range=sp['range'])
            if sp.get('offscreen'): o['anywhere'] = True
            if sp.get('rest'): o['rest'] = True
            if sp.get('lead'): o['lead'] = sp['lead']
            if sp['at'] == 'far': o['far'] = True
            elif sp['at'] == 'room': o['room'] = True
            elif sp['at'] == 'crit:moth': o['src'] = moths(a)
            elif sp['at'].startswith('mob:'): o['mobs'] = [RENAME.get(t, t) for t in sp['at'][4:].split(',')]
            else: o['src'] = sources(a, sp['at'], sp.get('skip'))
            spots.append(o)
        for e in sounds:                                                       # a bed that comes and goes: each swell is a spot
            if e['name'] == 'orb_hum' and a == 'town1':
                spots.append(dict(s='orb_hum', every=e['play']['spot']['every'], burst=[1, 1], burst_gap=[0.3, 0.3], roll=[1, 1], first=0, src=sources(a, e['play']['spot']['at'], None)))
        M = A['music']
        mobs = list(json.load(open(os.path.join(ROOT, 'godot', 'game', 'areas', 'generated', a, 'area.json')))['mob_types'])
        areas[a] = dict(mobs=mobs, spots=spots, music=piece(info, gains, M), heard=heard(a, crit))
        St = A['steps']
        if St:
            areas[a]['steps'] = dict(s=St['s'], every=St['every'], stride=St.get('stride', 5), roll=St['vol'], boxes=boxes(a, St['at'], St.get('pad', 0)))
    D = info['amb_dist']
    X = info['mix']   # each bus = one web slider; its level at the slider's default is what's in the files
    levels = {bus: X[k]['def'] / 100 for bus, k in (('Master', 'allVol'), ('Music', 'musVol'), ('You', 'sfxVol'), ('Monsters', 'mobVol'), ('Ambience', 'ambVol'), ('Talk', 'talkVol'))}
    board = dict(made_by='tools/godot_record_sounds.py', tile=16, sounds=S, voices=voices, critters=crit, folk=folk, areas=areas, music_back=info['music_back'],
                 dist=dict(ref=D['ref'], roll=D['roll'], pan=D['pan'], edge=D['edge'], voices=D['voices'], wall=D['wallVol']),
                 levels=levels, songs={k: piece(info, gains, k) for k in ('king', 'iris', 'iris2')},
                 boss_music={RENAME.get(k, k): v for k, v in info['boss_music'].items()}, hurt_under=info['hurt_under'], limit=info['limit'], loot=info['loot'],
                 talk=dict(tune=info['talk']['tune'], voices={k: dict(s='talk_' + k, pace=v['pace'], sing=v['sing'], word=v['word']) for k, v in info['talk']['voices'].items()}))
    with open(os.path.join(OUT, 'board.json'), 'w') as f: json.dump(board, f, separators=(',', ':'))


def check(meta):
    """Plays 3 sounds through the game's real sfx() on a live AudioContext and compares their level with the takes."""
    pick = [('hit_blade', {}), ('notice_rat', {'cat': 'mob', 'vol': 0.8}), ('level_up', {})]
    byname = {e['name']: e for e in meta['sounds']}
    print('\nCheck: offline takes vs the game playing it live (peak / loudest 50 ms RMS, dB)')
    with sync_playwright() as p:
        br, pg, errs = open_page(p)
        for name, o in pick:
            rs = []
            for _ in range(3):
                r = pg.evaluate('([n,o,s])=>live(n,o,s)', [name, o, 2.0])
                x = np.asarray(r['x']); on = np.nonzero(np.abs(x) > 1e-4)[0]
                rs.append(stats(x[on[0]:on[-1]] if len(on) else x[:1], r['sr']))
            T = byname[name]['takes']
            print('  %-11s takes peak %s  rms %s | live (3 plays) peak %s  rms %s' % (
                name, '/'.join('%.1f' % t['peak_db'] for t in T), '/'.join('%.1f' % t['rms50_db'] for t in T),
                '/'.join('%.1f' % t['peak_db'] for t in rs), '/'.join('%.1f' % t['rms50_db'] for t in rs)), flush=True)
        if errs: print('  page errors:', errs)
        br.close()


def compare(measured):
    """--compare FILE (from sound_check.tscn -- --measure FILE): the same scenery and critter sounds played live by the web game's own
    ambPlay / sfx at the same spots, loudest 50 ms at the speaker, next to what Godot's speaker got."""
    G = json.load(open(measured))
    with sync_playwright() as p:
        br, pg, errs = open_page(p)
        for key, got in G.items():
            name, at = key.split('@') if '@' in key else (key, '')
            if not (name.startswith(('amb_', 'crit_', 'dog_', 'splash')) or name.startswith('notice:')) or name == 'crit_blade': continue
            x, y = (float(v) or 0.01 for v in at.split(','))   # dead centre the web leaves its panner out: never in play
            js = """async([n,x,y,s])=>{audioWake();await actx.resume();const rec=actx.createScriptProcessor(4096,2,2),got=[[],[]];
              rec.onaudioprocess=e=>{for(const c of[0,1])got[c].push(Array.from(e.inputBuffer.getChannelData(c)))};_toDest.forEach(q=>_conn.call(q,rec));
              const z=actx.createGain();z.gain.value=0;_conn.call(rec,z);_conn.call(z,actx.destination);await new Promise(r=>setTimeout(r,300));
              if(n[6]===':'){const V=MOB_SFX[n.slice(7)];sfx('notice_'+V.fam,{cat:'mob',pitch:V.p||1,vol:(V.v||1)*MOB_CRY,x:x,y:y,range:MOB_SFX_FAR*2,ref:3,roll:0.4})}else{const C=ambReach(n,{range:12}),d=Math.hypot(x,y),k=ambFall(d,C.range*16,C.ref,C.roll);ambBusN||ambBus();ambBusN.gain.value=ambVolume();
                ambPlay(actx,anoise,arev,ambBus(),n,actx.currentTime+0.02,SFX_BASE*AMB_LEVEL*k,ambPan(x,d),d/(C.range*16),1)}
              await new Promise(r=>setTimeout(r,s*1000));rec.disconnect();return{sr:actx.sampleRate,l:[].concat(...got[0]),r:[].concat(...got[1])}}"""
            L = []
            for _ in range(3):
                r = pg.evaluate(js, [name, x, y, 1.8]); a, b = np.asarray(r['l']), np.asarray(r['r'])
                w = int(r['sr'] * 0.05); c = np.concatenate([[0], np.cumsum(a * a + b * b)])
                L.append(db(math.sqrt(float(np.max(c[w:] - c[:-w])) / w / 2)))
            g = [q['rms50'] for q in got]
            print('  %-24s web %6.1f dB   Godot %6.1f dB   difference %+.1f' % (key, sum(L) / len(L), sum(g) / len(g), sum(g) / len(g) - sum(L) / len(L)), flush=True)
        if errs: print('  page errors:', errs)
        br.close()


def board_only():
    """--board: numbers only (limits, spots, distances) from today's web game; the recorded files and their measurements stay."""
    m = json.load(open(os.path.join(OUT, 'sounds.json')))
    with sync_playwright() as p:
        br, pg, _ = open_page(p); info = pg.evaluate(INFO_JS, [PILOT, AREAS]); br.close()
    write_board(info, m['sounds'], m['music_gain'])


if __name__ == '__main__':
    if '--compare' in sys.argv: sys.exit(compare(sys.argv[sys.argv.index('--compare') + 1]))
    if '--board' in sys.argv: sys.exit(board_only())
    lf = sys.argv[sys.argv.index('--list') + 1] if '--list' in sys.argv else None
    m = record(lf, '--new' in sys.argv)
    if '--check' in sys.argv: check(m)
