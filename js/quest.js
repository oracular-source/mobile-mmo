// The wizard's quest line (owner, Nov 29): progress per character, kills counted, turned in through the Wizard's Orb.
// Steps and numbers are in js/data/quests.js. The line starts once you carry the orb; each step has a boss quest and
// (except the last) a side task, counted at the same time and turned in separately, in any order. When both are in,
// the wizard says what's next and the following step starts. The current boss gets a marker on the minimap and map.
const quest=(function(){const d={step:0,b:0,s:0,bIn:0,sIn:0,seen:0};
  try{const v=store.get(KEY('quest'),null);if(v)Object.keys(d).forEach(k=>{d[k]=v[k]|0})}catch(e){}return d})();
const saveQuest=()=>store.set(KEY('quest'),quest);
const questCur=()=>wiz.orb?QUESTS[quest.step]||null:null;
const questDone=(q,part)=>part==='boss'?quest.b>=q.boss.n:!!q.side&&quest.s>=q.side.n;
// XP for one part: a share of the XP needed for the step's level, but never more than QUEST_CAP of the level you're on now
// (owner, Dec 17: ten rats sized for level 6 threw a level 2 player up almost three levels). Nothing at the level cap.
const questXP=(q,part)=>player.lvl>=LEVEL_CAP?0:Math.round(Math.min(need(q.lvl)*QUEST_XP*QUEST_SPLIT[part],need(player.lvl)*QUEST_CAP[part]));
// The orb glows while a part waits to be turned in or a new step hasn't been read yet.
function questReady(){const q=questCur();if(!q)return false;
  return !quest.seen||(questDone(q,'boss')&&!quest.bIn)||(questDone(q,'side')&&!quest.sIn)}
// Called from killMob when you get credit for a kill (guests too: they run killMob on their copy). Not in the sim.
function questKill(m){const q=questCur();if(!q||simState.busy)return;let hit=null;
  if(!quest.bIn&&q.boss.kinds.includes(m.type)&&quest.b<q.boss.n){quest.b++;hit='boss'}
  else if(q.side&&!quest.sIn&&q.side.kinds.includes(m.type)&&quest.s<q.side.n){quest.s++;hit='side'}
  if(!hit)return;saveQuest();
  const p=q[hit],n=hit==='boss'?quest.b:quest.s;
  if(n>=p.n){banner('Quest complete',p.text+': turn it in at the Seeing Stone',RAR.orb);log(p.text+': done! Open the Seeing Stone to turn it in.',RAR.orb,'main');questMark();questEyeShow()} // the wizard has news: the eye nudges you up to the stone (PLAY3.4)
  else if(p.n>1){log(p.text+': '+n+'/'+p.n,'#c9b6ff');if(hit==='side'&&questDone(q,'boss'))questMark()}}
// Turning a part in pays its XP; with both parts in, the step closes and the next one starts.
function questTurnIn(part){const q=questCur();if(!q||!questDone(q,part)||(part==='boss'?quest.bIn:quest.sIn))return;
  const xp=questXP(q,part);if(part==='boss')quest.bIn=1;else quest.sIn=1;
  questEyeShow(); // the stone over your head and the one in the top left look at each other (PLAY2)
  if(xp>0){player.xp+=xp;floatText(player.x,player.y-30,'+'+xp+' xp','#c9a227',true);log('Quest turned in: '+q[part].text+'. You gain '+xp+' experience!','#c9a227','main')}
  if(quest.bIn&&(quest.sIn||!q.side)){banner('Quest line',q.name+': done',RAR.orb);
    quest.step++;quest.b=quest.s=quest.bIn=quest.sIn=quest.seen=0;
    const nx=questCur();talkOpen(wizWho(),nx?[q.done,nx.intro]:q.done,{win:'orbUI'})} // how it went, then what's next
  else talkClose(); // "turn it in" is answered
  saveQuest();levelUps();save();questMark()}
// The wizard's side of it goes in the talk panel (js/talk.js), never in the window (owner, Dec 15: nobody says two things at
// once). From the orb, away from him, the same words come as a voice from afar.
const wizWho=()=>nearFolk('wizard')?curArea().folk.find(n=>n.folk==='wizard'):{folk:'wizard',name:TOWNSFOLK.wizard.name};
// What he has to tell you right now: a step you haven't heard yet, or a part waiting to be turned in. Otherwise null.
function questNews(){const q=questCur();if(!q)return null;if(!quest.seen)return q.intro;
  if(!questReady())return null;
  const left=(!quest.bIn&&!questDone(q,'boss'))||(q.side&&!quest.sIn&&!questDone(q,'side'));
  return left?"Good, that's part of it. Turn it in, then see to the rest.":"It's done, then? Turn it in and I'll tell you what I know."}
// Opens the orb. Ask for the news first: drawing the window marks the step as heard.
function orbOpen(){const say=questNews();openModal('orbUI');if(say)talkOpen(wizWho(),say,{win:'orbUI'})}
// The current boss on the minimap and map (mapMarks is rebuilt from the save, never stored itself).
function questMark(){if(typeof mapMarks==='undefined')return;
  for(let i=mapMarks.length-1;i>=0;i--)if(mapMarks[i].quest)mapMarks.splice(i,1);
  const q=questCur();if(!q||tutOn())return; // the wizard's tour first (js/tutorial.js)
  if(!questDone(q,'boss'))mapMarks.push(Object.assign({label:q.boss.text,col:'#c9b6ff',quest:1},q.boss.mark));
  // PT3.9 (owner's duo run, Dec 13): with the boss done, the open side task keeps a marker in its own area, so the map never
  // leaves you pointed nowhere (or onward) while part of the step is still open.
  else if(q.side&&!questDone(q,'side')&&q.side.mark)mapMarks.push(Object.assign({label:q.side.text+' ('+Math.min(quest.s,q.side.n)+'/'+q.side.n+')',col:'#c9b6ff',quest:1},q.side.mark))}
setTimeout(questMark,0); // after every script has loaded (mapMarks lives in minimap.js)
// The Quest card in the orb panel.
function questCard(){const q=questCur();
  if(!wiz.orb)return '';
  if(!q)return '<h2>Quest</h2><div class="questph">Brother Iris is gone. The wizard will call you when he needs you again.</div>';
  if(!quest.seen){quest.seen=1;saveQuest()}
  const row=part=>{const p=q[part];if(!p)return '';const n=Math.min(part==='boss'?quest.b:quest.s,p.n),inn=part==='boss'?quest.bIn:quest.sIn,ok=n>=p.n;
    return '<div class="qrow'+(inn?' qin':'')+'"><span>'+(inn?'✓ ':'')+p.text+(p.n>1?' '+n+'/'+p.n:'')+'</span>'+
      (inn?'<span class="qxp">turned in</span>':ok?'<button data-act="qturn" data-v="'+part+'">Turn in · '+questXP(q,part)+' xp</button>':'<span class="qxp">'+questXP(q,part)+' xp</span>')+'</div>'};
  return '<h2>Quest: '+q.name+'</h2><p class="qtext">'+q.intro+'</p>'+row('boss')+row('side')+
    '<p class="hint">Both parts count at the same time; turn each in here as soon as it\'s done.'+(questDone(q,'boss')&&(!q.side||questDone(q,'side'))?'':' The map marks where to go.')+'</p>'}
