#!/usr/bin/env python3
"""Records the web game's code-made sounds into fixed files for Godot (GODOT2 Q8: "sounds recorded", 3-5 versions each).

  python3 tools/godot_record_sounds.py            record the pilot set (see PILOT below)
  python3 tools/godot_record_sounds.py --check    also play 3 sounds live (real-time AudioContext) and compare levels
  python3 tools/godot_record_sounds.py --list FILE   also write a listening list (absolute path + one line per file)

Why recorded and not rebuilt: every sound effect and scenery sound is built live by js/audio.js from the recipes in
js/data/sounds.js and js/data/ambience.js. Rebuilding that synth in Godot means a second sound engine to keep in step;
recording each recipe a few times (each take with its own dice for pitch wobble and noise) keeps today's sounds exactly.

How: loads the REAL js/data/sounds.js, js/audio.js, js/data/ambience.js and js/ambience.js in headless Chrome and renders
each sound with an OfflineAudioContext (faster than real time, sample-exact, no audio device). Loudness is the game's at
default settings, nothing normalised: the per-kind slider (70), the Master slider (70 -> SFX_MASTER boost), the
compressor and the limiter are all in the chain, built by the game's own sfxBuild (it only adds the boost and limiter
for a "live" context, so the render tells it the offline context is live).

What a file holds (so Godot adds only what changes play to play):
  * baked: the recipe, its call-site level (MOB_CRY for monster cries, the ambience slider for scenery), the pitch wobble
    (`jit`) or the scenery pitch roll (spread evenly over its range across the takes), the random noise, the room echo.
  * NOT baked (sounds.json says what to do in Godot): the +-10% level wobble every play gets, scenery level rolls,
    distance (volume, treble cut, extra echo far off), left/right, walls, per-monster pitch and level (MOB_SFX).
Files: 16-bit mono WAV, 44.1 kHz, the left channel of the game's stereo output (exactly what one speaker plays with the
sound in front of you). Godot imports WAV as QOA-compressed by default: tiny CPU cost to play, about 1/5 the size.
"""
import json, math, os, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'assets', 'sounds')
SR = 44100
TAKES = 4          # takes for a sound with dice in it; a sound with no dice gets 1
LEAD = 0.3         # s of silence before the sound starts (tools/sound_measure.py: starting at 0 s reads attacks too quiet)

# The pilot set (GODOT2 first slice: crossroads + Warrior). kind: sfx = your own sounds (Sound slider "sfx"),
# mob = monster voices (slider "mob"), amb = scenery spot sounds, crit = critter sounds (both on the Ambience slider).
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
]

PAGE = """<!DOCTYPE html><html><body><script>var settings={sound:true},player={x:0,y:0};</script>
<script src="js/data/sounds.js"></script><script src="js/audio.js"></script>
<script src="js/data/ambience.js"></script><script src="js/ambience.js"></script>
<script>
// Real-time tap (the --check): every node the game connects to the speakers is also fed to a recorder.
const _conn=AudioNode.prototype.connect;window._toDest=[];
AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode)_toDest.push(this);return _conn.call(this,d,...a)};
// Does this recipe roll dice (pitch wobble, or noise read from a random spot)? The room echo's random tail doesn't count.
function dice(R){return !!(R.jit>0||(R.layers||[]).some(L=>(L.wave==='noise'||L.wave==='impulse')&&L.fix==null))}
function recipe(name,kind){return kind==='amb'||kind==='crit'?AMB_SOUNDS[name]:SOUNDS[name]}
// Render one take. pitch/vol as the game's call would pass them. Returns the left channel.
async function take(name,kind,pitch,vol,secs){const R=recipe(name,kind);
  const ctx=new OfflineAudioContext(2,Math.ceil(44100*secs),44100);
  const AC=window.AudioContext;window.AudioContext=OfflineAudioContext; // sfxBuild adds the live boost + limiter only for a live context
  let b;try{b=sfxBuild(ctx)}finally{window.AudioContext=AC}
  if(kind==='amb'||kind==='crit'){const g=ctx.createGain();g.gain.value=ambVolume();g.connect(b.m); // the Ambience slider's bus (ambBus)
    ambPlay(ctx,b.nb,b.rv,g,name,%(lead)s,vol,0,0,pitch)}   // near you, straight ahead: no treble cut, no extra echo
  else sfxBuildSound(ctx,b.nb,b.rv,b.m,R,%(lead)s,pitch,vol,0,0);
  const buf=await ctx.startRendering();return Array.from(buf.getChannelData(0))}
// The same sound through the game's real sfx() on a live AudioContext, captured for `secs` seconds.
async function live(name,o,secs){audioWake();await actx.resume();
  const rec=actx.createScriptProcessor(4096,2,2),got=[];rec.onaudioprocess=e=>{got.push(Array.from(e.inputBuffer.getChannelData(0)))};
  _toDest.forEach(n=>_conn.call(n,rec));const z=actx.createGain();z.gain.value=0;_conn.call(rec,z);_conn.call(z,actx.destination);
  await new Promise(r=>setTimeout(r,300));sfx(name,o);await new Promise(r=>setTimeout(r,secs*1000));
  rec.disconnect();return {sr:actx.sampleRate,x:[].concat(...got)}}
</script></body></html>""" % {'lead': LEAD}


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
    pg.route('http://local/js/**', lambda r: r.fulfill(path=os.path.join(ROOT, r.request.url.split('http://local/')[1].split('?')[0])))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://local/')
    return br, pg, errs


INFO_JS = """(P)=>{const A=AMBIENCE.crossroads,out={};
 const KEEP=['vol','jit','max','gap','cd','rev'];
 P.forEach(s=>{const R=recipe(s.name,s.kind);if(!R){out[s.name]=null;return}
  const o={recipe_vol:R.vol||1,len:sfxLen(R),dice:dice(R),limits:{}};KEEP.forEach(k=>{if(R[k]!=null)o.limits[k]=R[k]});
  if(s.kind==='amb'){const S=A.spots.find(S=>S.s===s.name);o.spot={every:S.every,pitch:S.pitch||null,vol:S.vol||null,burst:S.burst||null,burstGap:S.burstGap||null,at:S.at};
   o.callVol=SFX_BASE*AMB_LEVEL*(A.spotVol||1);o.pitchRoll=S.pitch||null;o.volRoll=S.vol||null;o.reach=ambReach(s.name,S);o.tier=AMB_TIER[s.name]||null}
  else if(s.kind==='crit'){const ks=Object.keys(AMB_CRITTER).filter(k=>AMB_CRITTER[k].s.indexOf(s.name)>=0),C=AMB_CRITTER[ks[0]];
   o.critters=ks;o.callVol=SFX_BASE*AMB_LEVEL;o.pitchRoll=C.pitch||null;o.volRoll=C.vol||null;o.reach=ambReach(C.s[0],C);o.tier=AMB_TIER[s.name]||null;
   o.critter={max:C.max||2,win:C.win||1,delay:C.delay||null,with:C.s,at:C.at||null,chance:C.p||null}}
  else{o.callMult=s.vol==='MOB_CRY'?MOB_CRY:1;o.slider=s.kind==='mob'?'mobVol':'sfxVol'; // sfx(): SFX_BASE x slider x recipe vol x the call's vol
   o.callVol=SFX_BASE*sfxVol(s.kind==='mob'?'mob':undefined)*(R.vol||1)*o.callMult;
   if(s.kind==='mob'&&s.name!=='hurt')o.reach={range:MOB_SFX_FAR*2/16,ref:3,roll:0.4}}
  o.bakedLevel=s.kind==='amb'||s.kind==='crit'?o.callVol*(R.vol||1)*ambVolume():o.callVol; // everything multiplied into the layers' level
  out[s.name]=o});
 return {sounds:out,mob_sfx:MOB_SFX,amb_reach:AMB_REACH,amb_dist:AMB_DIST,amb_far:AMB_FAR,hurt_under:HURT_UNDER,mob_cry:MOB_CRY,
  others:OTHERS,limit:SFX_LIMIT,sfx_master:SFX_MASTER,loot:{wait:LOOT_WAIT,beat:LOOT_BEAT,cd:LOOT_CD}}}"""


def record(listfile=None):
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        br, pg, errs = open_page(p)
        info = pg.evaluate(INFO_JS, PILOT)
        missing = [s['name'] for s in PILOT if info['sounds'][s['name']] is None]
        if missing: sys.exit('STOP: these recipes are not in the game: %s' % missing)
        sounds, lines = [], []
        for s in PILOT:
            I = info['sounds'][s['name']]
            # dice: the recipe's own (jit, random noise) or a pitch roll at the call (scenery)
            n = TAKES if (I['dice'] or I.get('pitchRoll')) else 1
            if I.get('pitchRoll'): lo, hi = I['pitchRoll']
            else: j = I['limits'].get('jit', 0); lo, hi = 1 - j, 1 + j
            pitches = [1.0] if n == 1 else [round(lo + (hi - lo) * (i + 0.5) / n, 4) for i in range(n)]  # spread evenly
            secs = LEAD + I['len'] / min(pitches) + 1.5
            files, st = [], []
            for i, pt in enumerate(pitches):
                y = trim(pg.evaluate('([n,k,p,v,s])=>take(n,k,p,v,s)', [s['name'], s['kind'], pt, I['callVol'], secs]))
                fn = '%s_%d.wav' % (s['name'], i + 1)
                write_wav(os.path.join(OUT, fn), y)
                files.append(fn); st.append(dict(stats(y), pitch=pt, len_s=round(len(y) / SR, 3)))
                lines.append('%s\t%s%s' % (os.path.join(OUT, fn), s['what'], '' if n == 1 else ' (take %d of %d, pitch x%.3f)' % (i + 1, n, pt)))
            e = dict(name=s['name'], what=s['what'], kind=s['kind'], recipe=('AMB_SOUNDS.' if s['kind'] in ('amb', 'crit') else 'SOUNDS.') + s['name'],
                     variants=len(files), files=files, takes=st, one_shot=True, loop=False,
                     random=('dice in the recipe' if I['dice'] else 'pitch roll at the call') if n > 1 else 'none: one fixed take',
                     base_volume=I['recipe_vol'], baked_level=round(I['bakedLevel'], 4),
                     play=dict(vol_wobble=0.1 if s['kind'] in ('sfx', 'mob') else 0, limits=I['limits']))
            if s['kind'] in ('sfx', 'mob'): e['play']['slider'] = I['slider']
            for k in ('reach', 'tier', 'volRoll', 'spot', 'critters', 'critter'):
                if I.get(k) is not None: e['play'][{'volRoll': 'vol_roll'}.get(k, k)] = I[k]
            sounds.append(e)
            print('  %-15s %d take%s  peak %6.1f dB  len %.2f s' % (s['name'], n, ' ' if n == 1 else 's', max(t['peak_db'] for t in st), max(t['len_s'] for t in st)), flush=True)
        if errs: print('  page errors:', errs)
        br.close()
    meta = dict(made_by='tools/godot_record_sounds.py', sample_rate=SR, format='wav 16-bit mono (left channel of the game mix)',
                settings='game defaults: sliders 70, Master 70 (boost %s), compressor + limiter baked' % info['sfx_master'],
                game=dict((k, info[k]) for k in ('mob_sfx', 'amb_reach', 'amb_dist', 'amb_far', 'hurt_under', 'mob_cry', 'others', 'limit', 'loot')),
                sounds=sounds)
    with open(os.path.join(OUT, 'sounds.json'), 'w') as f: json.dump(meta, f, indent=1)
    if listfile:
        with open(listfile, 'w') as f: f.write('\n'.join(lines) + '\n')
    print('%d sounds, %d files -> %s' % (len(sounds), sum(e['variants'] for e in sounds), OUT))
    return meta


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


if __name__ == '__main__':
    lf = sys.argv[sys.argv.index('--list') + 1] if '--list' in sys.argv else None
    m = record(lf)
    if '--check' in sys.argv: check(m)
