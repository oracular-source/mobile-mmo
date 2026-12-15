"""Desk (Dec 14): the wizard tutorial script (card TU1) as one source, written out two ways:
docs/tutorial-script.md (for Code to build from) and a review page that shows every line in the
speaker panel the owner picked (portrait in a gold frame, gold name, text, "Tap to go on").
Portraits are the real townsfolk pictures from js/data/townsfolk.js. Run: python3 tools/desk/tutorial_script.py"""
import json, re, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]

W, G, S, B, M, Y = 'wizard', 'gems', 'smith', 'bank', 'marrow', 'you'
NAMES = {W: 'The wizard', G: 'Gem cutter', S: 'Smith', B: 'Banker', M: 'Marrow the Peddler', Y: 'You'}

# Each scene: title, when (what triggers it), lines [(speaker, text, stage note or '')], questions.
SCENES = [
 dict(id='wake', title='1. The crossroads: you arrive',
  when='A brand-new character appears at the crossroads, next to the wizard. The panel opens on its own.',
  lines=[
   (W, "Ah, there you are. Took you long enough.", ''),
   (W, "Where are you from?", 'A short beat: you say nothing. The wizard does all the talking (owner: we just show up).'),
   (W, "Doesn't matter. Nobody ever does.", ''),
   (W, "Can't count how many wandering souls this week. Must be the rift.", "\"The rift\" is a story hook, never explained here."),
  ],
  ask=["New first line: \"Ah, there you are. Took you long enough.\" Better?"]),
 dict(id='skip', title='1b. Second character on: the skip question',
  when='Only from your second character on. Right after "Must be fate", two buttons in the panel.',
  lines=[
   (W, "Are you familiar with how things work around here?", 'Buttons: [I know]  [Show me]'),
   (W, "Good. Saves us both a walk.", 'If you pick I know.'),
   (W, "Your Seeing Stone. And a ring, already enchanted. Don't say I never gave you anything.", 'Stone and the +2 ring go straight in. No spare orbs.'),
   (W, "Rats. Crossroads. Good luck.", 'Quest step 1 starts. Tutorial over.'),
  ],
  ask=[]),
 dict(id='stone', title='2. The Seeing Stone',
  when='First character (or "Show me"). Straight on from scene 1.',
  lines=[
   (W, "Here. A Seeing Stone. I can talk to you through it, wherever you wander.", 'The stone appears in the top bar with its banner.'),
   (W, "Don't lick it.", ''),
   (W, "I know a way to make coin off rats. Follow me, I'll show you. Town's this way.", 'He turns and walks into town at his normal pace. You follow.'),
  ],
  ask=[]),
 dict(id='walk', title='3. The walk into town',
  when="While he walks. These show on their own, one every few seconds; you don't tap them. The game never stops.",
  lines=[
   (W, "Keep up. I'm old, not slow.", ''),
   (W, "The dead have started getting up again. Very rude of them.", ''),
   (W, "Town's the other way. The one with the buildings.", 'Only if you wander well off the road. Comes through the stone.'),
  ],
  ask=["Are walking lines that pop up on their own OK, or should the wizard stay quiet while you walk?"]),
 dict(id='gems', title='4. The gem cutter: ring and two orbs',
  when='He stops at the gem cutter. Each line waits for a tap; the enchant lines wait for you to do it.',
  lines=[
   (W, "This is the gem cutter. Best eye in town. Only eye in town, some days.", ''),
   (W, "A gift. A ring, nothing fancy. Put it on: tap it in your bags.", 'Class ring (+1 to a stat that fits your class) goes in your bags. Waits until you wear it; your bags glow so you find them.'),
   (W, "Suits you. And two orbs. The cutter will show you.", '2 orbs go in your bags.'),
   (G, "Tap the ring you're wearing, then the orb. That's it. That's the whole secret.", 'Waits for the first enchant.'),
   (G, "Plus one. Feel that? No? Do it again.", 'After enchant 1.'),
   (G, "Plus two. Now you're dangerous. To rats.", 'After enchant 2.'),
   (G, "Find any gems out there, bring them to me. I pay well for pretty rocks.", ''),
  ],
  ask=[]),
 dict(id='smith', title='5. The smith',
  when='Next stop on the tour.',
  lines=[
   (W, "The smith. Don't touch anything that's glowing.", ''),
   (S, "Nothing for you yet. Come back when you've found something blue. Or pink, if you're lucky.", "Teaches the rarity tiers. Needs the smith to do something with blue/pink gear (idea on the backlog: he buys or breaks down blues and pinks for more); until then he says \"come back when your gear's worth looking at\"."),
  ],
  ask=[]),
 dict(id='bank', title='6. The bank',
  when='Next stop.',
  lines=[
   (W, "The banker. Keeps your things safe.", ''),
   (B, "Safe as the grave. Safer, around here.", 'Dry, not rude (owner).'),
  ],
  ask=[]),
 dict(id='marrow', title='7. Marrow and your bags',
  when='Next stop.',
  lines=[
   (W, "Marrow. Buys anything. And I do mean anything.", ''),
   (M, "Rat tails, beetle shells, old bones. Your junk is my treasure. Sell it here.", ''),
   (W, "Your bags are on your portrait. When new loot comes in, it'll tell you.", 'The bag mark on your portrait flashes once here so you see where it is.'),
   (M, "Come back with full bags! Or don't. I'll be here. I'm always here.", ''),
  ],
  ask=[]),
 dict(id='tower', title="8. The wizard's tower and stable, then off to the rats",
  when='Last stop. After the final line he goes back to his spot; the quest marker shows on the map.',
  lines=[
   (W, "That's my tower. Lovely inside, I'm told. I mostly sit out here.", 'A wink at buildings you can\'t enter (owner: no interiors).'),
   (W, "And those are my horses. Save up enough coin and one of these fine steeds could be yours.", ''),
   (W, "Now, rats. The crossroads is crawling with them. Their junk goes to Marrow.", ''),
   (W, "I'll speak through the stone when I need you. Go on. Everyone starts with rats.", 'Quest step 1 starts (tunnel rats + Old Gnawbone).'),
  ],
  ask=[]),
 dict(id='lvl10', title='9. Level 10: the stone chimes in',
  when="When you reach level 10 the panel does NOT open on its own (owner: you may be mid-fight). The Seeing Stone glows bigger than usual and keeps pulsing until you tap it; tapping it plays these lines.",
  lines=[
   (W, "Feel that? You've grown. There's a choice waiting for you: a new skill.", ''),
   (W, "Pick it from your Menu. Change your mind at any campfire. They're on your map.", ''),
  ],
  ask=["Level 10: the stone pulses brighter (and chimes once) until you tap it, then he speaks. Enough to get noticed, or do you want something bigger?"]),
]

# Tap lines after the tutorial: one picked at random each time you tap them. NEW = new tonight; the rest are in the game today.
TAPS = {
 W: [("Mind the stone. It bites.", 'changed'), ("Horses? Yes, I sell them. Don't ask why.", ''),
     ("Seen an eye floating about? No? Good. Tell me if you do.", 'new'),
     ("Another one fell out of the sky this morning. You lot are multiplying.", 'new'),
     ("Don't stand in the fire. People always stand in the fire.", 'new')],
 G: [("An orb, a steady hand and a good eye. That's all enchanting is.", ''),
     ("Plus five is as far as any steel will take it. I've tried.", ''),
     ("Hold still, the light's just right.", ''),
     ("Found a gem? Let me see. Don't breathe on it.", 'new')],
 S: [("Iron, fire and patience. That's the whole trade.", ''),
     ("Lost a fight? Go find your soul before it gets cold out there.", ''),
     ("Mind the sparks.", ''), ("The dog's not for sale. I've been asked.", 'new')],
 B: [("Your things are safe with me. Safer than with you, out there.", ''),
     ("Deposits, withdrawals. No questions asked. Well, a few.", ''),
     ("Every coin counted. Twice, on a slow day.", 'new'),
     ("Still here. So is your gold. Funny how that works.", 'new')],
 M: [("Rat whiskers, beetle shells, old bones... bring them to me, I buy it all.", ''),
     ("They say Old Gnawbone ate a whole cart once. Wheels and all.", ''),
     ("Orbs? I've a few. Not cheap, mind.", ''),
     ("One person's junk is another person's... also junk. But I'll buy it.", 'new')],
}
TAP_ASK = ["Banker: the coin-flip line (\"Heads I keep it, tails you lose\") is cut with the rude ones. OK?",
           "The wizard's line \"Mind the orb. It bites.\" becomes \"Mind the stone\" (orb now only means enchanting). OK?",
           "The eye line teases Malrec's eye before you've seen it. Keep it, or save it for after the crypt?"]

GENERAL_ASK = ["Is the wit about right? Dry and a bit cheeky, never winking at the camera. More, less, or just right?",
               "Keep calling him \"the wizard\" for now, or does he get a name?"]

# ---------- markdown for Code ----------
def md():
    o = ["# Wizard tutorial script (TU1)", "",
         "Desk draft, Dec 14 (owner: witty, doesn't take itself too seriously, never breaks the fourth wall). "
         "Every line shows in the speaker panel (top, under the health bars, left of the minimap; portrait in a gold frame, "
         "gold name, text one size bigger than chat, \"Tap to go on\"; never pauses) with that speaker's voice blip. "
         "Generated from `tools/desk/tutorial_script.py`; edit there.", ""]
    for s in SCENES:
        o += [f"## {s['title']}", f"*When:* {s['when']}", ""]
        for sp, t, n in s['lines']:
            o.append(f"- **{NAMES[sp]}:** {t}" + (f"  _({n})_" if n else ''))
        o.append("")
    o += ["## Tap lines after the tutorial (one at random per tap)", ""]
    for sp, ls in TAPS.items():
        o.append(f"**{NAMES[sp]}:** " + " / ".join(f"\"{t}\"" + (f" ({k})" if k else '') for t, k in ls))
        o.append("")
    return "\n".join(o)

# ---------- review page ----------
def page():
    src = (ROOT / 'js/data/townsfolk.js').read_text()
    tf = json.loads(re.search(r'const TOWNSFOLK=(\{.*\});', src, re.S).group(1))
    folk = {k: {'pal': tf[k]['pal'], 'f': tf[k]['frames'][0]} for k in (W, G, S, B, M)}
    data = dict(names=NAMES, scenes=SCENES, taps=TAPS, tapAsk=TAP_ASK, ask=GENERAL_ASK, folk=folk)
    return TEMPLATE.replace('__DATA__', json.dumps(data))

TEMPLATE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wizard tutorial script</title><meta name="claude:search" content="A review page for a pixel-art fantasy game's opening tutorial script. Each line of dialogue is shown in a dark in-game speaker panel with a pixel portrait and gold name, scene by scene, with review questions beside them. Like a dialogue script or screenplay review."><style>
body{margin:0;background:#15141a;color:#ddd6c8;font:15px/1.45 Georgia,serif}
main{max-width:640px;margin:0 auto;padding:18px 14px 60px}
h1{font-size:22px;margin:0 0 4px;color:#e8c766}h2{font-size:17px;margin:28px 0 4px;color:#e8c766}
.sub{color:#9a9384;font-size:13px}.when{color:#9a9384;font-size:13px;margin-bottom:8px;font-style:italic}
.panel{display:flex;gap:10px;align-items:flex-start;background:rgba(18,18,22,.92);border:1px solid #55555e;border-radius:4px;padding:8px 10px;margin:6px 0}
.pf{flex:none;width:48px;height:48px;border:2px solid #c9a23a;background:#2a2a31;image-rendering:pixelated}
.nm{color:#e8c766;font-size:13px;font-weight:bold;letter-spacing:.3px}.tx{font-size:15px}
.tap{color:#7d776b;font-size:11px;text-align:right}.note{color:#8fb3a0;font-size:12px;margin:-2px 0 6px 60px}
.q{background:#2b2418;border-left:3px solid #e8c766;padding:6px 10px;margin:8px 0;font-size:14px}
.q b{color:#e8c766}.tl{margin:4px 0 4px 6px;font-size:14px}.tag{font-size:10px;padding:1px 5px;border-radius:3px;margin-left:6px;vertical-align:middle}
.new{background:#2f5a3a;color:#cfe}.changed{background:#5a4a2f;color:#fec}
.top{background:#1f1d24;border:1px solid #3a3844;padding:8px 12px;border-radius:4px;font-size:14px}
</style></head><body><main>
<h1>Wizard tutorial script</h1>
<div class="sub">Desk draft, Dec 14. Every line as it would show in the speaker panel you picked. Portraits are the real townsfolk pictures; "You" is your own character. Green notes say what happens in the game.</div>
<div class="top" id="top"></div><div id="out"></div></main>
<script>
const D=__DATA__;
function face(k){const c=document.createElement('canvas');c.className='pf';c.width=48;c.height=48;
 const g=c.getContext('2d');const f=D.folk[k];if(!f){g.fillStyle='#8a8f9a';g.font='bold 26px Georgia';g.textAlign='center';g.fillText('?',24,34);return c}
 // crop the head and shoulders: the top of the body (15x18 at the bottom of a 26-tall frame)
 const w=f.f[0].length,h=f.f.length,top=h-18-2,rows=16,s=3,ox=Math.floor((48-w*s)/2);
 for(let y=0;y<rows;y++)for(let x=0;x<w;x++){const ch=f.f[top+y]&&f.f[top+y][x];if(!ch||ch==='.')continue;const col=f.pal[ch];if(!col)continue;g.fillStyle=col;g.fillRect(ox+x*s,y*s,s,s)}
 return c}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
let qn=0;const allQ=[];
function q(t,where){qn++;allQ.push([qn,t,where]);return `<div class="q" id="q${qn}"><b>Q${qn}.</b> ${esc(t)}</div>`}
let h='';
h+='<h2>Overall</h2>'+D.ask.map(t=>q(t,'Overall')).join('');
const out=document.getElementById('out');
function line(sp,t,n){const d=document.createElement('div');d.className='panel';d.appendChild(face(sp));
 const b=document.createElement('div');b.style.flex='1';b.innerHTML=`<div class="nm">${esc(D.names[sp])}</div><div class="tx">${esc(t)}</div><div class="tap">Tap to go on</div>`;d.appendChild(b);return d}
out.insertAdjacentHTML('beforeend',h);
for(const s of D.scenes){out.insertAdjacentHTML('beforeend',`<h2>${esc(s.title)}</h2><div class="when">${esc(s.when)}</div>`);
 for(const [sp,t,n] of s.lines){out.appendChild(line(sp,t,n));if(n)out.insertAdjacentHTML('beforeend',`<div class="note">${esc(n)}</div>`)}
 out.insertAdjacentHTML('beforeend',s.ask.map(t=>q(t,s.title)).join(''))}
let t='<h2>Tap lines after the tutorial</h2><div class="when">One at random each time you tap someone. Tagged lines are new tonight; the rest are in the game today.</div>';
for(const k in D.taps){t+=`<div class="nm" style="margin-top:10px">${esc(D.names[k])}</div>`+D.taps[k].map(([x,g])=>`<div class="tl">"${esc(x)}"${g?`<span class="tag ${g}">${g}</span>`:''}</div>`).join('')}
t+=D.tapAsk.map(x=>q(x,'Tap lines')).join('');out.insertAdjacentHTML('beforeend',t);
document.getElementById('top').innerHTML='<b style="color:#e8c766">'+allQ.length+' questions</b> (tap to jump):<br>'+allQ.map(([n,x])=>`<a href="#q${n}" style="color:#ddd6c8">Q${n}</a>`).join(' · ');
</script></body></html>"""

if __name__ == '__main__':
    (ROOT / 'docs/tutorial-script.md').write_text(md())
    (ROOT / 'docs/research/tutorial-script/index.html').write_text(page())
    print('wrote docs/tutorial-script.md and docs/research/tutorial-script/index.html')
