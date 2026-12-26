// Runs inside the web game (tools/godot_export_mob.py): every picture of one monster, as named frames with the pixel that
// sits on its feet. Nothing is redrawn: table pictures are copied, and the few looks the game draws with code (the corpse
// pulled under, bones falling, the ashcaller's whirl) are filmed from the game's own drawing functions.
// One frame = {png, ax, ay}: (ax, ay) = the frame pixel that lands on (round(x), round(y)).
//   drawDirFrame (render.js): left = round(x)-(sw>>1)+ox, top = round(y+1)-h+by.   drawPose: left = round(x)-ax.
(arg) => {
  // 'drown' is no type of its own: the drowned monk, worn by Dungeon 1's corpses and skeletons (js/rise2.js drownDress).
  const type = arg.type, monk = type === 'drown' && drownX(), def = monk ? Object.assign({}, TYPES.dead, { img: 'drown', name: 'a drowned monk', death: undefined }) : TYPES[type], k = def.img, DIRS = arg.dirs, DV = DIR_IMG[k], S = IMG[k];
  const F = {}, out = { look: k, frames: F, dirs: {}, moves: {}, casts: {}, errors: [], def, atk: MOBX.atk };
  const up = def.float ? 6 : 0;                                   // floating things are drawn 6 px higher (render.js, anim.js)
  const png = c => c.toDataURL('image/png');
  const put = (n, c, ax, ay) => { F[n] = { png: png(c), ax, ay: ay + up }; return n };
  const dfr = (n, im, sw, ox, by, flip) => put(n, flip ? im.f : im.c, flip ? (sw >> 1) - sw + im.w + (ox || 0) : (sw >> 1) - (ox || 0), im.h - 1 - (by || 0));
  const iw = S ? S.w : DV.v.e.stand.w;
  const pose = (n, p, left) => { const im = p.im, by = (p.by || 0) + (im.by || 0);
    return left ? put(n, im.f, im.w - 1 - p.ax - (iw - 1 - 2 * (iw >> 1)), im.h - 1 - by) : put(n, im.c, p.ax, im.h - 1 - by) };
  const boxed = (n, im, box) => put(n, im.c, -box[0], -box[1]);   // boss8.js b8Paint: top = round(y) + box[1]
  const durs = L => { let p = 0; return L.map(e => { const d = +(e - p).toFixed(4); p = e; return d }) };
  const side = (d, have) => { const v = d === 's' || d === 'n' ? d : d.indexOf('w') >= 0 ? 'w' : 'e'; return have.indexOf(v) >= 0 ? v : d.indexOf('w') >= 0 ? 'w' : 'e' };

  // A camera on the game's own drawing. fn draws with the monster standing at (x, y) = (80, 120); its shadow is left out
  // unless keepShadow, because the screen draws shadows itself.
  const FW = 160, FH = 160, FX = 80, FY = 120;
  const film = (n, fn, keepShadow) => { const c = document.createElement('canvas'); c.width = FW; c.height = FH; const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
    const lx0 = lx, sh0 = shadow; lx = g; if (!keepShadow) shadow = () => {}; try { fn() } finally { lx = lx0; shadow = sh0 } lx.globalAlpha = 1; return put(n, c, FX, FY - up) };
  // Same dice every export, so a re-run gives the same bytes. Looks only ever use Math.random.
  let seed = 7; const dice = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 };
  const withDice = fn => { const r = Math.random; Math.random = dice; seed = 7; try { return fn() } finally { Math.random = r } };
  const mob = () => ({ def, type, x: FX, y: FY, hx: 0, hy: 0, dir: 1, walk: 0, state: 'idle', _nsv: { x: FX, y: FY, t: time, vx: 0, vy: 0, d8: '' } });

  const t = MOB_POSES[k] ? mobT(k) : [0.3, 0.06, 0.1, 0.1];
  out.t = { wind: [t[0]], swing: [t[1], t[2], t[3]] };
  out.lunge = [0.5, 1, 0.35];                                     // how much of def.lunge each swing frame slides in

  const KG = k === 'boss1' && typeof K8 !== 'undefined';           // ---- the Skeleton King (js/king8.js, KING2): whole, head on.
  if (KG) { const M = K8.ms, W = K8.D.wind; out.keep = true;       // His other moves: tools/godot_export_king.py
    out.t = { idle: durs(M.idle.end), walk: durs(M.walk.end), wind: durs(M.slam.end).slice(0, W), swing: durs(M.slam.end).slice(W) };
    out.lunge = out.t.swing.map((_, i) => +b8Env({ wind: W, hit: K8.D.hit }, i + W, M.slam.end.length).toFixed(3)); out.lunge_px = B8_LUNGE;
    for (const d of DIRS) { const L = n => M[n].end.map((_, i) => { const q = k8Im(d, n, i, 0); return boxed(d + '_' + n + '_' + i, q.im, q.box) }), st = k8Im(d, 'stand', 0, 0), slam = L('slam');
      out.dirs[d] = { flip: false, sr: 9, bite_sr: 9, bite_view: d, stand: [boxed(d + '_stand_0', st.im, st.box)], idle: L('idle'), walk: L('walk'), wind: slam.slice(0, W), swing: slam.slice(W) } }
    const X = M.death_on, fall = X.end.map((_, i) => { const q = k8F('death_on', i, 0); return boxed('dead_' + i, q.im, q.box) });
    out.dead = { t: durs(X.end), hold: K8_LIE - 2, fade: 0.5, sr: 0, e: fall, w: fall };
  } else if (DV) {                                                // ---- the 8-direction monsters (js/render.js DIR_IMG)
    const wh = DV.wh && DV.idl;
    const bites = Object.keys(DV.b); if (bites.indexOf('w') < 0) bites.push('w');
    const B0 = DV.b.e, tell = (MOB_POSES[k] && MOB_POSES[k].tell) || GF_TELL;
    if (B0.wind2) out.t.wind = [t[0] * (1 - tell), t[0] * tell];
    else if (B0.rise) out.t.wind = [t[0] / 2, t[0] / 2];
    else if (B0.lift) out.t.wind = DV.lt.concat([t[0] - DV.lt.reduce((a, b) => a + b, 0)]);
    for (const f of bites) { const own = !!DV.b[f], d = own ? f : 'e', B = DV.b[d], sw = (DV.v[d] || DV.v.e).stand.w;
      const one = (n, q) => dfr('bite_' + f + '_' + n, q.im, sw, q.ox, q.by, !own);
      const wind = B.wind2 ? [one('wind', B.wind), one('wind2', B.wind2)] : B.rise ? [one('rise', B.rise), one('wind', B.wind)]
        : B.lift ? B.lift.map((q, i) => one('lift' + i, q)).concat([one('wind', B.wind)]) : [one('wind', B.wind)];
      out.dirs['_' + f] = { wind, swing: ['smear', 'hit', 'rec'].map(s => one(s, B[s])), sr: DV.sh || Math.max(3, Math.round(sw / 2.6)) } }
    for (const d of DIRS) { const p = dirPick(DV, d), v = p.v, sw = v.stand.w, o = out.dirs[d] = { flip: p.flip, sr: DV.sh || Math.max(3, Math.round(sw / 2.6)) };
      if (wh) { // the ashcaller's whirl goes round behind and in front of him: baked in, one turn per idle loop, the walk on the same 12 beats
        const L = DV.idl.end, beat = (n, i, im, walk) => film(n, () => { const m = mob(), was = time; time = (i ? L[i - 1] : 0) + 0.001 + DV.idl.len * 40;
          const W = ashWhirlAt(m, DV, { im, sw, flip: p.flip, d }, walk); if (W) ashPaint(W[0], m, DV.pal); drawDirFrame(im, sw, 0, 0, m.x, m.y + 1, p.flip); if (W) ashPaint(W[1], m, DV.pal); time = was });
        o.idle = v.idle.map((im, i) => beat(d + '_idle_' + i, i, im, false)); o.stand = [o.idle[0]];
        o.walk = L.map((_, i) => beat(d + '_walk_' + i, i, v.walk[i % 4], true)); continue }
      o.stand = [dfr(d + '_stand_0', v.stand, sw, 0, 0, p.flip)];
      o.walk = v.walk.map((im, i) => dfr(d + '_walk_' + i, im, sw, 0, 0, p.flip));
      if (DV.idl && v.idle) o.idle = v.idle.map((im, i) => dfr(d + '_idle_' + i, im, sw, 0, 0, p.flip)) }
    for (const d of DIRS) { const bv = side(d, bites); out.dirs[d].bite_view = bv; out.dirs[d].wind = out.dirs['_' + bv].wind; out.dirs[d].swing = out.dirs['_' + bv].swing; out.dirs[d].bite_sr = out.dirs['_' + bv].sr }
    for (const f of bites) delete out.dirs['_' + f];
    if (DV.wk) out.t.walk = durs(DV.wk.end);
    if (DV.idl) out.t.idle = durs(DV.idl.end);
    const I = MOB_IDLE_IMG[k];
    if (!DV.idl && I && I.d8) { const sw = DV.v.e.stand.w; out.t.idle = durs(I.end);
      out.dirs.e.idle = I.f.map((im, i) => dfr('idle_e_' + i, im, sw, 0, 0, false));
      out.dirs.w.idle = (I.w || I.f).map((im, i) => dfr('idle_w_' + i, im, DV.v.w ? DV.v.w.stand.w : sw, 0, 0, !I.w)) }
    if (DV.c) { const kinds = Object.keys(DV.c.s || {}).filter(n => DIRS.every(d => DV.c[d] && DV.c[d][n])); for (const n of kinds) { const C = MOB_CAST_IMG[k][n], o = out.casts[n] = { hold: {}, release: {}, release_s: C.rt };
        for (const d of DIRS) { const q = DV.c[d][n], sw = DV.v[d].stand.w; o.hold[d] = q.h.map((f, i) => dfr('cast_' + n + '_' + d + '_h' + i, f.im, sw, f.ox, f.by, false));
          o.release[d] = q.r.map((f, i) => dfr('cast_' + n + '_' + d + '_r' + i, f.im, sw, f.ox, f.by, false)) } } }
    if (DV.ho) out.bolt_from = DV.ho;
    if (DV.r) { const o = out.moves.rend = { t: DV.rt, views: {} }; for (const f of ['e', 'w', 's', 'n']) { const sw = (DV.v[f] || DV.v.e).stand.w; o.views[f] = DV.r[f].map((q, i) => dfr('rend_' + f + '_' + i, q.im, sw, q.ox, q.by, false)) } }
    out.keep = !!DV.keep;
    if (S && !DV.keep) out.stun = { e: put('stun_e', S.c, S.w >> 1, S.h - 1 - (S.by || 0)), w: put('stun_w', S.f, S.w >> 1, S.h - 1 - (S.by || 0)) };
  } else if (typeof BOSS8 !== 'undefined' && BOSS8[k]) {          // ---- the Drowned Prior and the Bellringer (js/boss8.js)
    const I = b8Get(k), M = I.ms, W = I.wind; out.keep = true;
    out.t = { idle: durs(M.idle.end), walk: durs(M.walk.end), wind: durs(M.slam.end).slice(0, W), swing: durs(M.slam.end).slice(W) };
    out.lunge = out.t.swing.map((_, i) => +b8Env(I, i + W, out.t.wind.length + out.t.swing.length).toFixed(3)); out.lunge_px = B8_LUNGE;
    for (const d of DIRS) { const v = I.v[d], L = (n, a) => a.map((im, i) => boxed(d + '_' + n + '_' + i, im, v.box)), slam = L('slam', v.slam);
      out.dirs[d] = { flip: false, sr: 9, bite_sr: 9, bite_view: d, stand: [boxed(d + '_stand_0', v.stand, v.box)], idle: L('idle', v.idle), walk: L('walk', v.walk), wind: slam.slice(0, W), swing: slam.slice(W) } }
    { const C = I.cast, n = C.kind, r = (C.up || C.loop)[1], o = out.casts[n] = { loop: C.loop, up: C.up || null, hold_s: durs(M.cast.end).slice(0, r), hold: {}, release: {}, release_s: durs(M.cast.end).slice(r) };
      for (const d of DIRS) { const v = I.v[d], L = v.cast.map((im, i) => boxed('cast_' + n + '_' + d + '_' + i, im, v.box)); o.hold[d] = L.slice(0, r); o.release[d] = L.slice(r) } }
    for (const n of ['vanish', 'return']) { const D = MOB_DEATH_IMG[k + '_' + n]; if (D) out.moves[n] = { t: D.t, alpha: D.f.map(p => p.a === undefined ? 1 : p.a), views: { e: D.f.map((p, i) => pose('move_' + n + '_' + i, p, false)) } } }
  } else if (typeof BOARBOSS8 !== 'undefined' && k === 'boarboss') { // ---- the Boar boss (js/boarboss.js)
    out.keep = true; const ms = n => { const v = bbMs(n); return Array.isArray(v) ? v.map(x => x / 1000) : v / 1000 };
    out.t = { idle: ms('idle'), walk: [0, 1, 2, 3].map(() => ms('walk')), wind: [BG.dip, BG.wind - BG.dip], swing: BG.t }; out.lunge = BG.lunge; // his tusk gore (js/boar2.js)
    for (const d of DIRS) { const v = bbDir(d), L = (n, a) => (a || []).map((im, i) => boxed(d + '_' + n + '_' + i, im, v.box)), wind = L('wind', v.wind);
      const G = bgSet('g', d, BOARGORE8.gore[d]), gore = G.f.map((im, i) => boxed(d + '_gore_' + i, im, G.box));
      out.dirs[d] = { flip: false, sr: 15, bite_sr: 15, bite_view: d, stand: [boxed(d + '_stand_0', v.stand, v.box)], idle: L('idle', v.idle), walk: L('walk', v.walk), wind: gore.slice(0, 2), swing: gore.slice(2) };
      // His charge, for the next job: each its own loop. charge_wind and charge_run loop, charge_skid plays once and holds.
      const put8 = (n, a, t0) => { const o = out.moves[n] || (out.moves[n] = { t: t0, views: {} }); o.views[d] = a };
      put8('charge_wind', wind, wind.map(() => ms('wind'))); put8('charge_run', L('run', v.run), v.run.map(() => BC.runMs / 1000)); put8('charge_skid', L('skid', v.skid), ms('skid'));
      put8('charge_open', L('open', v.open), v.open.map(() => ms('open'))); put8('charge_crash', L('stunhit', v.stunhit), v.stunhit.map(() => ms('stunHit'))); put8('charge_stun', L('stun', v.stun), v.stun.map(() => ms('stun'))) }
  } else if (k === 'malrec') {                                    // ---- Brother Iris (js/malrec.js): always faces you, never mirrored
    out.keep = true; const L = (n, from, to) => { const a = []; for (let i = from; i < to; i++) a.push(pose(n + '_' + i, malPose(n, i, 0), false)); return a };
    out.t = { idle: Array(12).fill(0.11), wind: Array(6).fill(t[0] / 6), swing: Array(4).fill(t[1] / 4).concat([(t[2] + t[3]) / 2, (t[2] + t[3]) / 2]) }; out.lunge = [0, 0, 0, 0, 0, 0];
    const idle = L('idle2', 0, 12), cL = L('cast2L', 0, 12), cR = L('cast2R', 0, 12);
    for (const d of DIRS) { const c = d.indexOf('w') >= 0 ? cL : cR; out.dirs[d] = { flip: false, sr: def.shadow, bite_sr: def.shadow, bite_view: d, stand: [idle[0]], idle, walk: idle, wind: c.slice(0, 6), swing: c.slice(6) } }
    out.t.walk = out.t.idle;
  } else {                                                        // ---- one side view: the wisps (IMG, IMG2, MOB_POSE_IMG)
    const P = MOB_POSE_IMG[k], S2 = IMG[k + '2'];
    if (S2) out.t.idle = out.t.walk = [0.125, 0.125]; // two flames, 8 a second
    const st = {}; for (const f of ['e', 'w']) { const w = f === 'w', a = [put(f + '_stand_0', w ? S.f : S.c, S.w >> 1, S.h - 1)]; if (S2) a.push(put(f + '_stand_1', w ? S2.f : S2.c, S2.w >> 1, S2.h - 1));
      st[f] = { stand: [a[0]], walk: a, idle: S2 ? a : null, wind: P ? [pose('bite_' + f + '_wind', P.wind, w)] : [], swing: P ? ['smear', 'hit', 'rec'].map(s => pose('bite_' + f + '_' + s, P[s], w)) : [] } }
    const sr = def.float ? 3 : def.shadow || Math.max(4, Math.round(S.w / 2.4));
    for (const d of DIRS) { const f = d.indexOf('w') >= 0 ? 'w' : 'e'; out.dirs[d] = Object.assign({ flip: f === 'w', bite_view: f, sr, bite_sr: sr }, st[f]) }
    out.keep = true }

  // Side-on moves of its own (castPlay in js/anim.js): Gnawbone's squeal, the Bride's wail, a wisp's flare.
  const K = MOB_CAST_IMG[k] || {}; for (const n of Object.keys(K)) { const C = K[n]; if (!C.r.length || out.casts[n]) continue; if (C.h.length) out.errors.push('cast ' + n + ' has hold frames with no views');
    out.moves[n] = { t: C.rt, views: { e: C.r.map((p, i) => pose('move_' + n + '_e_' + i, p, false)), w: C.r.map((p, i) => pose('move_' + n + '_w_' + i, p, true)) } };
    // Drawn from some of the other views too (Ironshell's pull-in, js/ironhide.js): the same beats, each with that view's picture (render.js dirCast).
    if (DV && DV.c) for (const d of DIRS) { const L = DV.c[d] && DV.c[d][n] && DV.c[d][n].r; if (!L || !L.length || d === 'e' || d === 'w') continue; const p = dirPick(DV, d), N = C.r.length;
      const names = L.map((f, i) => dfr('move_' + n + '_' + d + '_' + i, f.im, p.v.stand.w, f.ox, f.by, p.flip)); out.moves[n].views[d] = C.r.map((_, i) => names[Math.min(L.length - 1, Math.floor(i * L.length / N))]) } }
  if (IMG[k + 'howl']) { const H = IMG[k + 'howl'], one = (n, im) => put(n, im, H.w >> 1, H.h - 1); out.moves.howl = { t: [HOWL.time - 0.12], views: { e: [one('move_howl_e_0', H.c)], w: [one('move_howl_w_0', H.f)] } } }

  // Deaths: frames of their own, or filmed.
  const D = MOB_DEATH_IMG[k] || MOB_DEATH_IMG[k + '_death'], dsr = def.float ? 3 : def.shadow || Math.max(4, Math.round(iw / 2.4));
  if (def.bcharge) { out.dead = { t: BOARGORE8.deathMs.map(x => x / 1000), hold: 1.2, fade: 1, sr: 15, e: [], w: [] }; // js/boar2.js bgDeath: he goes down on his belly
    for (const f of ['e', 'w']) { const G = bgSet('d', f, BOARGORE8.death[f]); out.dead[f] = G.f.map((im, i) => boxed('dead_' + f + '_' + i, im, G.box)) } }
  else if (D && !out.dead) out.dead = { t: D.t, hold: D.hold || 0, fade: D.fade || 0, stay: D.stay || 0, sr: dsr, alpha: D.f.map(p => p.a === undefined ? 1 : p.a),
    e: D.f.map((p, i) => pose('dead_e_' + i, p, false)), w: D.f.map((p, i) => pose('dead_w_' + i, p, !out.keep || !!DV || !!def.float)) };
  const strip = (name, secs, draw, keepShadow) => { const o = { t: [], e: [], w: [] }, FPS = 30; // film both sides at 30 a second; twins next to each other become one longer frame
    const take = dir => { const a = []; for (let i = 0; i < Math.round(secs * FPS); i++) a.push(film(name + '_' + (dir > 0 ? 'e' : 'w') + '_' + i, () => draw(i / FPS, dir), keepShadow)); return a };
    const e = withDice(() => take(1)), w = withDice(() => take(-1)); e.forEach((n, i) => { const L = o.e.length - 1;
      if (L >= 0 && F[o.e[L]].png === F[n].png && F[o.w[L]].png === F[w[i]].png) { o.t[L] += 1 / FPS; delete F[n]; delete F[w[i]] } else { o.e.push(n); o.w.push(w[i]); o.t.push(1 / FPS) } });
    o.t = o.t.map(x => +x.toFixed(4)); return o };
  if (!out.dead && k === 'dead') { // hands pull it under; its shadow fades in the film itself
    const f = dir => ({ k: 'hands', img: S, x: FX, y: FY + 1, dir, sr: dsr, life: HANDS_LIFE, d: 15 });
    out.dead = Object.assign(strip('dead', HANDS_LIFE, (s, dir) => { const q = f(dir); q.t = s; handsDraw(q) }, true), { hold: 0, fade: 0.01, sr: 0 }) }
  if (!out.dead && def.death === 'bones') { let f = null; const n0 = parts.length;
    out.dead = Object.assign(strip('dead', 1.2, (s, dir) => { if (s === 0) { const m = mob(); m.dir = dir; m.y = FY; boneCollapse(m, S); f = fxo.pop(); f.puffed = 1; f.life = 99 } f.t = s; bonesDraw(f); for (let i = 0; i < 4; i++) bonesTick(f, 1 / 120) }), { hold: 1.7, fade: 0.5, sr: 0 }); parts.length = n0 }

  // Waiting face down, and getting up (js/render.js lieDraw): out of the water, the floor or an open grave; a skeleton out of its heap.
  if (k === 'dead' || k === 'skel') { const skel = k === 'skel', sl0 = slowArea, up9 = LIE.up;
    const rise = (n, wet, grave) => { const T9 = 16, sa = wet ? { w: 40, h: 40, slow: new Uint8Array(1600).fill(1) } : null;
      let m = null; const s = strip('move_' + n, up9, (sec, dir) => { if (sec === 0) { m = mob(); m.dir = dir; m._gr = !!grave } slowArea = sa; m.getUp = Math.max(0.0001, up9 - sec); lieDraw(m); slowArea = sl0 }, false);
      out.moves[n] = { t: s.t, views: { e: s.e, w: s.w } } };
    if (skel) { rise('rise', false, false); const m = [mob(), mob()]; m[1].dir = -1; out.lying = {}; withDice(() => ['e', 'w'].forEach((f, i) => { seed = 7; out.lying[f] = film('lying_' + f, () => { m[i].lying = 1; lieDraw(m[i]) }) })) }
    else { rise('rise', false, false); rise('rise_wet', true, false); rise('rise_grave', false, true) } }

  if (monk) { // js/rise2.js: on stone he folds and lies a while (dead), in the pool he goes back under (sink); up out of the water, or of a puddle
    const P = (n, p) => pose(n, p, false), up = rise2Set('monk', 'up'), ut = up.ms.map(x => x / 1000);
    out.dead = { t: monk.fall.t, hold: 2, fade: 0.6, sr: 0, e: monk.fall.f.e.map((p, i) => P('dead_e_' + i, p)), w: monk.fall.f.w.map((p, i) => P('dead_w_' + i, p)) };
    out.moves.sink = { t: monk.sink.t, views: {} }; for (const d of DIRS) out.moves.sink.views[d] = monk.sink.f[d].map((p, i) => P('sink_' + d + '_' + i, p));
    let at = 0; const mids = ut.map(x => (at += x) - x / 2), pic = wet => up.f.map((p, i) => film('rise' + (wet ? '_wet_' : '_') + i, () => { const m = mob(); if (!wet) drawPose(monk.pud[Math.min(2, Math.floor(mids[i] * 1000 / 170))], m.x, m.y + 1, 1); rise2Pic(p, m) }));
    out.moves.rise = { t: ut, views: { e: pic(false) } }; out.moves.rise_wet = { t: ut, views: { e: pic(true) } }; out.lying = { e: film('lying', () => {}), w: 'lying' } }

  // Head-on, climbing out of a wall hole (js/anim.js emergeDraw): x = hole middle - width/2, y = the bottom of the picture.
  const TF = IMG[k + 'front']; if (TF && TF.steps) out.climb = [TF, TF.steps[0]].map((im, i) => put('climb_' + i, im.c, 0, 0));
  out.w_px = iw; out.h_px = DV && !KG ? DV.v.s.stand.h : S ? S.h : 16;
  return out
}
