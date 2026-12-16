"""Desk (Dec 14): the wizard tutorial script (card TU1) as one source, written out two ways:
docs/tutorial-script.md (for Code to build from) and a review page that shows every line in the
speaker panel the owner picked (portrait in a gold frame, gold name, text, "Tap to go on").
Portraits are the real townsfolk pictures from js/data/townsfolk.js. Run: python3 tools/desk/tutorial_script.py"""
import json, re, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]

W, G, S, B, M, Y, F, D, H = 'wizard', 'gems', 'smith', 'bank', 'marrow', 'you', 'fisher', 'digger', 'stable'
NAMES = {W: 'The wizard', G: 'Gem cutter', S: 'Smith', B: 'Banker', M: 'Marrow the Peddler', Y: 'You', F: 'Old Wick', D: 'The gravedigger', H: 'The stable master'}

# Each scene: title, when (what triggers it), lines [(speaker, text, stage note or '')], questions.
SCENES = [
 dict(id='wake', title='1. The crossroads: you arrive',
  when='A brand-new character appears at the crossroads, next to the wizard. The panel opens on its own.',
  lines=[
   (W, "Well, well, well. Looks like we have another one.", ''),
   (W, "Where are you from?", 'A short beat: you say nothing. The wizard does all the talking (owner: we just show up).'),
   (W, "Doesn't matter. Nobody ever does.", ''),
   (W, "I've lost count how many wandering souls this week. Must be the rift.", "Owner, Dec 15. \"The rift\" is a story hook, never explained here."),
  ],
  ask=[]),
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
   (W, "Come on. I'll show you round town, then I've got a job for you. It involves rats.", 'Owner OK, Dec 15. Tour first, quest at the end. He turns and walks into town at his normal pace. You follow.'),
  ],
  ask=[]),
 dict(id='walk', title='3. The walk into town',
  when="While he walks. These show on their own, one every few seconds; you don't tap them. The game never stops.",
  lines=[
   (W, "Keep up. I'm old, not slow.", ''),
   (W, "The dead have started getting up again. Very rude of them.", ''),
   (W, "Town's the other way. The one with the buildings.", 'Only if you wander well off the road. Comes through the stone.'),
  ],
  ask=[]),
 dict(id='marrow', title='4. Marrow and your bags',
  when='First stop (owner, Dec 15 16:35: seeing the bag mark first helps with the gem cutter). He stops beside Marrow. No talking on the walk between stops (owner, 16:44).',
  lines=[
   (W, "Marrow. Buys anything. And I do mean anything.", ''),
   (M, "Rat tails, beetle shells, old bones. Your junk is my treasure. Sell it here.", ''),
   (W, "Your bags are on your portrait. When new loot comes in, it'll tell you.", 'The bag mark on your portrait flashes once here so you see where it is.'),
   (M, "Come back with full bags! Or don't. I'll be here. I'm always here.", ''),
  ],
  ask=[]),
 dict(id='gems', title='5. The gem cutter: put the ring on, then enchant it twice',
  when="He walks you to the gem cutter. Lines marked DO wait until you've done it, and the thing to tap glows until you do (owner, Dec 15: show them how).",
  lines=[
   (W, "This is the gem cutter. Can spot a flaw from across the square. Yours, too.", 'Owner picked C, Dec 15.'),
   (G, "*The gem cutter eyes you up and down.*", 'Owner, Dec 15. An action, not speech: in the panel with the gem cutter\'s picture, in italics without the stars, no voice blip. A small beat before the next line.'),
   (G, "Bring me an orb, I'll make your gear stronger. That's enchanting. That's the job.", 'NEW: says what this person is for.'),
   (W, "Here. A ring. Nothing fancy. Let's get it on you.", 'NEW. The class ring (+1 to a stat that fits your class) goes in your bags.'),
   (W, "Tap your picture, top left. That opens your bags.", 'NEW. DO: your portrait glows until the bags open.'),
   (W, "Now tap the ring, then Equip.", 'NEW. DO: the ring glows, then the Equip button.'),
   (W, "Suits you. And two orbs. The cutter will show you.", '2 orbs go in your bags.'),
   (G, "Tap the ring you're wearing, then Enchant.", 'NEW. DO: the worn ring glows, then the Enchant button. Right after Equip its card is already open, so skip straight to glowing Enchant. (The old line said to tap the orb, which is not how it works.)'),
   (G, "Plus one. Feel that? No? Do it again.", 'DO: after enchant 1, the button glows again.'),
   (G, "Plus two. Now you're dangerous. To rats.", 'After enchant 2. The bags close.'),
   (G, "Those two were on the wizard. After this it's an orb and some coin each time.", 'Owner OK, Dec 15. The two tutorial enchants must cost no copper: a new character has 0 and they cost 20 and 40.'),
  ],
  ask=[]),
 dict(id='smith', title='6. The smith',
  when='Next stop on the tour. He walks there and stops beside them; you follow.',
  lines=[
   (W, "This is the smith. Don't touch anything that's glowing.", ''),
   (S, "Nothing for me to do for you yet. Come back later.", "Owner, Dec 15: still a stop on the tour, though the smith has no job in the game yet. Swap in the blue and pink line once he does (backlog: the smith takes your blues and pinks)."),
  ],
  ask=[]),
 dict(id='tower', title='7. The stable master',
  when='Next stop. He walks you right up to the stable master (owner: never "over there").',
  lines=[
   (W, "This is the stable master. Want a horse someday? Here's who you see.", 'He walks you right up; the stable master stands with the horses in the paddock (owner, Dec 14) and sells the first horse.'),
   (H, "Time saved traveling is worth its weight in gold!", "The owner's own line, Dec 15: final."),
   (H, "Save up enough coin and one of these fine steeds could be yours.", ''),
  ],
  ask=[]),
 dict(id='bank', title='8. The bank, then off to the rats',
  when='Last stop. The bank pops open for a quick look and you close it (owner, Dec 15 16:35). The quest comes last, once you have met everyone; then he goes back to his spot and the quest marker shows on the map.',
  lines=[
   (W, "This is the banker.", 'Short on purpose: the banker introduces himself (owner, Dec 15).'),
   (B, "I keep what you can't carry. Best part of the job? People hand me their gold, and some of them never come back.", "Owner's idea, Dec 15 (reworked from 'never come back for their gold')."),
   (W, "Go on, have a look inside.", 'Ours, Dec 15. The wizard nudges; your next tap pops the bank open by itself (owner, 16:48: no glowing circle round the banker).'),
   (B, "Tap a thing to leave it with me, tap again to take it back. The ✕ closes it.", 'Ours, Dec 15. DO: the close button glows until you close it.'),
   (W, "That's everyone. Now, that job. The crossroads is crawling with rats. Sell their junk to Marrow.", 'NEW.'),
   (W, "I'll speak through the stone when I need you. Go on. Everyone starts with rats.", 'Quest step 1 starts (tunnel rats + Old Gnawbone).'),
  ],
  ask=[]),
 dict(id='lvl10', title='9. Level 10: the stone chimes in',
  when="When you reach level 10 the panel does NOT open on its own (owner: you may be mid-fight). The Seeing Stone glows bigger than usual and keeps pulsing until you tap it; tapping it plays these lines.",
  lines=[
   (W, "Feel that? You've grown. There's a choice waiting for you: a new skill.", ''),
   (W, "Pick it from your Menu. Change your mind at any campfire. They're on your map.", ''),
  ],
  ask=[]),
]

# Tap lines after the tutorial: one picked at random each time you tap them. NEW = new tonight; the rest are in the game today.
TAPS = {
 W: [("Mind the stone. It bites.", 'changed'), ("Horses? Ask the stable master. I just keep him in business.", 'changed'),
     ("Another one fell out of the sky this morning. You lot are multiplying.", 'new'),
     ("Don't stand in the fire. People always stand in the fire.", 'new'),
     ("That's my tower. Lovely inside, I'm told. I mostly sit out here.", 'moved out of the tour, Dec 15')],
 G: [("An orb, a steady hand and a good eye. That's all enchanting is.", ''),
     ("Plus five is as far as any steel will take it. I've tried.", ''),
     ("Hold still, the light's just right.", ''),
     ("Found a gem? Let me see. Don't breathe on it.", 'new')],
 S: [("Iron, fire and patience. That's the whole trade.", ''),
     ("Lost a fight? Go find your soul before it gets cold out there.", ''),
     ("Mind the sparks.", ''), ("The dog's not for sale. I've been asked.", 'new')],
 B: [("Your things are safe with me. Safer than with you, out there.", ''),
     ("Deposits, withdrawals. No questions asked. Well, a few.", ''),
     ("Heads I keep it, tails you lose.", ''),
     ("Every coin counted. Twice, on a slow day.", 'new')],
 F: [("Shh. You'll scare the fish.", ''),
     ("Twenty years on this creek. Caught a boot once. Good boot.", '')],
 D: [("Folk keep on about some floating eye. Never seen it. Seen plenty of the dead get up, though.", 'new'),
     ("Dig 'em down, they climb back up. Job for life.", 'new')],
 H: [("Fine steeds, every one. Not cheap. Worth every coin.", 'new'),
     ("Mind the back end of that one. She kicks.", 'new')],
 M: [("Rat whiskers, beetle shells, old bones... bring them to me, I buy it all.", ''),
     ("They say Old Gnawbone ate a whole cart once. Wheels and all.", ''),
     ("Orbs? I've a few. Not cheap, mind.", ''),
     ("One person's junk is another person's... also junk. But I'll buy it.", 'new')],
}
TAP_ASK = []

GENERAL_ASK = []

# ---------- markdown for Code ----------
def md():
    o = ["# Wizard tutorial script (TU1)", "",
         "Desk draft, Dec 14, updated Dec 15 after the owner's test of the opening; lines marked NEW wait on his OK (owner: witty, doesn't take itself too seriously, never breaks the fourth wall). "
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
    folk = {k: {'pal': tf[k]['pal'], 'f': tf[k]['frames'][0]} for k in (W, G, S, B, M, F)}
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
