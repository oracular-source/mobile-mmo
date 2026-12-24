// Loads the web game's real data (js/data/*.js plus the few tables that still live in rules files) in node and prints it as
// JSON for tools/godot_convert_data.py. Why node and not a text parser: the JS files are the source of truth and hold
// expressions, comments and functions; running them is the only way to get exactly what the game sees.
// Usage: node tools/godot_data_dump.js <repo root>
'use strict';
const vm = require('vm'), fs = require('fs'), path = require('path');
const root = process.argv[2] || path.join(__dirname, '..');

// Browser stand-ins. Any name the scripts reach for that node doesn't have (document, canvas, audio, other files' functions)
// becomes `any`: a harmless thing you can call, index or construct. Only plain literals are read back out below, so a stub
// can never leak into the data.
const any = new Proxy(function () {}, {
  get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'length' ? 0 : k === 'then' ? undefined : any,
  apply: () => any, construct: () => any, set: () => true,
});
const real = { console, Math, JSON, Object, Array, Date, Number, String, Boolean, Symbol, Map, Set, WeakMap, RegExp, Error,
  TypeError, parseInt, parseFloat, isFinite, isNaN, Promise, Proxy, Reflect, Infinity, NaN, undefined,
  Uint8Array, Uint8ClampedArray, Int16Array, Float32Array, Float64Array, Uint32Array, Int32Array, ArrayBuffer, DataView,
  atob: s => Buffer.from(s, 'base64').toString('binary'), btoa: s => Buffer.from(s, 'binary').toString('base64'),
  setTimeout: () => 0, clearTimeout: () => 0, setInterval: () => 0, clearInterval: () => 0, requestAnimationFrame: () => 0,
  location: { search: '', hash: '', href: 'http://localhost/', hostname: 'localhost' },
  localStorage: { getItem: () => null, setItem() {}, removeItem() {}, key: () => null, length: 0 },
  performance: { now: () => 0 }, navigator: { userAgent: 'node', maxTouchPoints: 0 },
};
const sandbox = new Proxy(real, {
  has: () => true,
  get: (t, k) => (k in t ? t[k] : k === Symbol.unscopables ? undefined : any),
});
real.window = sandbox; real.self = sandbox; real.globalThis = sandbox;
const ctx = vm.createContext(sandbox);

// Same order as index.html, but only what the data needs. Rules files (state, area, combat) are loaded only for the
// tables they still hold (JUNK, AREA_MOBS, NAMED_PINKS, MOBX); a failure after those lines is reported, not fatal.
const files = ['js/core.js', 'js/rng.js', 'js/fx.js', 'js/save.js', 'js/data/classes.js', 'js/data/mobs.js', 'js/data/items.js',
  'js/data/tiles.js', ...fs.readdirSync(path.join(root, 'js/data/maps')).sort().map(f => 'js/data/maps/' + f),
  'js/state.js', 'js/area.js', 'js/combat.js', 'js/path.js', 'js/world.js', 'js/cryptbats.js'];
const warnings = [];
for (const f of files) {
  try { vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f }); }
  catch (e) { warnings.push(f + ': ' + String(e && e.message || e).slice(0, 160)); }
}

// Read the tables back. Functions in data (NAMED_PINKS) are called; anything else that isn't plain data is dropped loudly.
const out = vm.runInContext(`(function(){
  const need = {CLASSES, FORKS, STATS, CRIT, MANA_GROW, TYPES, AGGRO, KILLS_PER_LEVEL, XP_KILL, LEVEL_CAP, STD_MOB, TOUGH_RANGE,
    AREA_XP, GROUP_SCALE, ITEMS, RAR, TRICKS, WPN_OF, KEY_DROPS, KEY_CHANCE, CHEST_ODDS, ILV, LOOT, JUNK, AREA_MOBS, MOBX,
    MAPS, GROUP_XP, SOUL_XP, SOUL_FREE_LV, SOUL_TOUCH,
    // Rules-wide numbers that still live in rules files (combat.js, state.js); read for the rules layer's tuning.json.
    ROLL, LVGAP, CAST_PUSH, DOT_TICK, HOT_TICK, ROOT_BREAK, HASTE, SONG_EVERY, PET_BURN, CHARM_X, FEIGN, XR, LIFETAP_HEAL, SKELETON, MANA_REGEN, GCD, PSPEED, HOLE_CLIMB, RIM, SUMMON_TEXT, CHEST_REFILL, BUFFX, ARRIVE, WADE, ITEM_ORDER: Object.keys(ITEMS), AREA_OF: (typeof AREA_OF !== 'undefined' ? AREA_OF : {}), ZONE_OF: (typeof ZONE_OF !== 'undefined' ? ZONE_OF : {})};
  const pinks = {}; Object.keys(NAMED_PINKS).forEach(k => pinks[k] = NAMED_PINKS[k]());
  need.NAMED_PINKS = pinks;
  return need; })()`, ctx);
const dropped = [];
const clean = (v, where) => {
  if (v === null || typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean') return v;
  if (Array.isArray(v)) return v.map((x, i) => clean(x, where + '[' + i + ']'));
  if (typeof v === 'object') { const o = {}; Object.keys(v).forEach(k => { const c = clean(v[k], where + '.' + k); if (c !== undefined) o[k] = c; }); return o; }
  dropped.push(where + ' (' + typeof v + ')'); return undefined;
};
const data = clean(out, 'data');
data._warnings = warnings; data._dropped = dropped;
process.stdout.write(JSON.stringify(data));
