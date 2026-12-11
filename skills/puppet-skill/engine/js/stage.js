// puppet-stage engine: reads a plan, builds shots, and renders any frame as a pure function of time.
'use strict';
const PS = window.PS = { warnings: [], stats: { frames: 0, ms: 0 } };
function warn(msg) { if (!PS.warnings.includes(msg)) { PS.warnings.push(msg); console.warn('[puppet-stage] ' + msg); } }

// ---------- constants from the look study ----------
const LOOK = {
  parallax: { 0: .92, hang: .96, 1: 1.0, 2: 1.0, 3: 1.12, frame: 0 },
  panPxPerSec: 110, zoomPerSec: .023, dissolveF: 12, slitF: 35, curtainOpen: 1.25, curtainClose: 1.4, ctaHold: 1.0,
  shadow: { blur: 9, alpha: .3, dx: 10, dy: 16 }, rim: { dx: 3.5, dy: 5, c1: '#ffe9c4', a1: .9, b1: 1.4, c2: '#ffcf8a', a2: .38, b2: 7 },
  haze: .10, vignetteCorner: .2,
};
const KNOWN = {
  plan: ['title', 'format', 'fps', 'duration', 'captions', 'shots', 'end', 'seed', 'look', 'notes', 'voice', 'audio', 'music', 'sfx', '$schema', 'version'],
  shot: ['id', 'start', 'end', 'sky', 'set', 'cast', 'camera', 'transition_in', 'title', 'notes', 'line', 'text', 'caption_pos', 'grade', 'label', 'silhouette', 'board', 'sfx'],
  cast: ['id', 'type', 'opts', 'rides', 'mount_opts', 'x', 'y', 'scale', 'facing', 'actions', 'layer', 'rods', 'z', 'name'],
  action: ['t', 'do', 'side', 'to', 'y', 'dur', 'amount', 'times', 'notes'],
};
// extension hooks (a library pack such as lib/myth.js fills these): idle(a, P, tau, add, sn) per person each frame
const HOOKS = window.PS_HOOKS = window.PS_HOOKS || { idle: [] };
// actions that are never played on a character whose type is marked respect:true (deities)
const RESPECT_BLOCKED = window.RESPECT_BLOCKED || ['fall'];
function checkKeys(obj, list, where) { if (obj && typeof obj === 'object') for (const k of Object.keys(obj)) if (!list.includes(k) && k[0] !== '_') warn(`unknown key "${k}" in ${where} (ignored)`); }

// ---------- canvases ----------
let CV, CTX, BUF = {}, GRAIN = [], VIGN = null, DOT = null, SCRIM = null, VALANCE = null, CURTAIN = null;
function mk(w, h) { const c = new OffscreenCanvas(w, h); return c; }
function setupCanvases() {
  CV = new OffscreenCanvas(W, H); CTX = CV.getContext('2d', { alpha: false });
  for (const k of ['L', 'A', 'B']) BUF[k] = mk(W, H);
  BUF.E = mk(Math.ceil(W / 2), Math.ceil(H / 2)); BUF.Q = mk(Math.ceil(W / 4), Math.ceil(H / 4)); BUF.Q2 = mk(Math.ceil(W / 4), Math.ceil(H / 4));
  BUF.small = mk(Math.round(W / 4), Math.round(H / 4)); BUF.Ldirty = null;
  GRAIN = grainCanvases(8, 99, Math.round(W / 2), Math.round(H / 2));
  // vignette: multiply mask, corner ~ LOOK.vignetteCorner
  VIGN = mk(W, H); { const x = VIGN.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); x.save(); x.translate(W / 2, H * .47); x.scale(W / Math.hypot(W, H), H / Math.hypot(W, H));
    const R = Math.hypot(W, H) * .62, g = x.createRadialGradient(0, 0, R * .35, 0, 0, R); const c = Math.round(255 * LOOK.vignetteCorner);
    g.addColorStop(0, 'rgb(255,255,255)'); g.addColorStop(.5, 'rgb(178,172,164)'); g.addColorStop(1, `rgb(${c},${c - 6},${c - 12})`); x.fillStyle = g; x.fillRect(-R * 2, -R * 2, R * 4, R * 4); x.restore();
    const lg = x.createLinearGradient(0, 0, 0, H); lg.addColorStop(0, 'rgba(0,0,0,.35)'); lg.addColorStop(.12, 'rgba(0,0,0,0)'); lg.addColorStop(.8, 'rgba(0,0,0,0)'); lg.addColorStop(1, 'rgba(0,0,0,.45)'); x.fillStyle = lg; x.fillRect(0, 0, W, H); }
  DOT = mk(32, 32); { const x = DOT.getContext('2d'), g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,230,170,1)'); g.addColorStop(.35, 'rgba(255,226,166,.55)'); g.addColorStop(1, 'rgba(255,226,166,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); }
  SCRIM = scrimCanvas(Math.round(W * 1.9), Math.round(H * 1.3));
}

// ---------- plan normalisation ----------
const CHAR = {};
function normalizePlan(plan, sizeOverride) {
  PS.warnings = [];
  if (!plan || typeof plan !== 'object') { warn('plan is not an object; using an empty plan'); plan = {}; }
  checkKeys(plan, KNOWN.plan, 'plan');
  const fmt = sizeOverride || (plan.format === 'both' ? '9x16' : plan.format) || '9x16';
  setStage(fmt === '16x9' ? '16x9' : '9x16');
  const fps = +plan.fps || 30;
  let shots = Array.isArray(plan.shots) ? plan.shots.filter(s => s && typeof s === 'object') : [];
  if (!shots.length) { warn('plan has no shots; adding an empty stage shot'); shots = [{ id: 's01', start: 0, end: plan.duration || 3, sky: 'amber' }]; }
  shots = shots.map((s, i) => ({ ...s, _i: i, id: s.id || 's' + String(i + 1).padStart(2, '0') })).sort((a, b) => (+a.start || 0) - (+b.start || 0));
  shots.forEach((s, i) => {
    checkKeys(s, KNOWN.shot, `shot ${s.id}`);
    s.start = +s.start || (i ? shots[i - 1].end : 0);
    if (!(+s.end > s.start)) s.end = shots[i + 1] ? +shots[i + 1].start || s.start + 2.6 : s.start + 2.6;
  });
  let duration = +plan.duration || shots[shots.length - 1].end;
  if (duration < shots[shots.length - 1].end) duration = shots[shots.length - 1].end;
  const end = plan.end && typeof plan.end === 'object' ? { ...plan.end } : (plan.end === false ? null : { type: 'curtain_close' });
  if (end && end.type && end.type !== 'curtain_close' && end.type !== 'none') warn(`end.type "${end.type}" unknown; using curtain_close`);
  const caps = plan.captions && typeof plan.captions === 'object' ? plan.captions : { mode: 'none', cards: [] };
  const mode = ['en_smallcaps', 'roman_urdu', 'urdu', 'hindi', 'none'].includes(caps.mode) ? caps.mode : (warn(`captions.mode "${caps.mode}" unknown; using en_smallcaps`), 'en_smallcaps');
  const cards = (Array.isArray(caps.cards) ? caps.cards : []).filter(c => c && Array.isArray(c.words) && c.words.length).map(c => {
    const words = c.words.map(w => ({ w: String(w.w ?? w.word ?? ''), start: +w.start, end: +w.end, accent: !!w.accent })).filter(w => w.w);
    words.forEach((w, i) => { if (!(w.start >= 0)) w.start = i ? words[i - 1].end : +c.start || 0; if (!(w.end > w.start)) w.end = w.start + .35; });
    return { start: +c.start >= 0 ? +c.start : words[0].start, end: +c.end > 0 ? +c.end : words[words.length - 1].end, words, pos: c.pos };
  });
  for (const k in CHAR) delete CHAR[k];
  return { title: plan.title || '', fmt: STAGE.fmt, fps, duration, frames: Math.round(duration * fps), shots, end, captions: { mode, cards, font: caps.font, size: caps.size }, seed: plan.seed || 7 };
}

// ---------- actors ----------
let ACTOR_N = 0;
function isPerson(t) { return !!(PERSON_TYPES[t] || PERSON_ALIAS[t]); }
function resolveCast(c, shot) {
  checkKeys(c, KNOWN.cast, `cast ${c.id || '?'} in ${shot.id}`);
  const id = c.id || `${shot.id}_${c.type || 'x'}_${ACTOR_N++}`;
  const prev = CHAR[id];
  let type = c.type || prev?.type || 'villager';
  if (!isPerson(type) && !ANIMALS[type]) { warn(`cast type "${type}" unknown; using villager`); type = 'villager'; }
  const opts = { ...(prev?.opts || {}), ...(c.opts || {}) };
  const rides = c.rides !== undefined ? c.rides : prev?.rides;
  const mountOpts = { ...(prev?.mountOpts || {}), ...(c.mount_opts || {}) };
  if (!prev) CHAR[id] = { type, opts, rides, mountOpts };
  return { id, type, opts, rides: rides && ANIMALS[rides] ? rides : (rides ? (warn(`rides "${rides}" unknown; ignored`), null) : null), mountOpts };
}
const BAKES = new Map();
function bakeKey(a, facing, D) { return JSON.stringify([a.type, a.opts, a.rides, a.mountOpts, facing, D, STAGE.fmt]); }
// build the node tree for an actor (person, animal, or mount + rider), in a frame whose origin is the ground point
function actorNodes(a, facing) {
  SHX = facing < 0 ? -5 : 5;
  const rp = 'r.', mp = 'm.';
  let nodes, foot, pivotX = 0, faces = [];
  if (isPerson(a.type) && !a.rides) {
    const o = a.po; const b = buildPerson(rp, o);
    nodes = [...b.back, ...b.main]; foot = PERSON_FOOT;
  } else if (isPerson(a.type) && a.rides) {
    const M = ANIMALS[a.rides].build(mp, a.mountOpts), o = a.po, b = buildPerson(rp, o);
    const [sx, sy, ss] = M.seat, seatT = kids => T(sx, sy, kids, ss);
    if (M.riderBehindRail) nodes = [...M.back, seatT([...b.back, ...b.main]), ...(M.rail || []), ...M.main];
    else nodes = [...M.back, seatT(b.back), ...M.main, seatT(b.main)];
    foot = M.foot; pivotX = M.pivot[0];
  } else {
    const M = ANIMALS[a.type].build(mp, a.opts); nodes = [...M.back, ...M.main, ...(M.rail || [])]; foot = M.foot; pivotX = M.pivot[0];
  }
  SHX = 5;
  if (a.po && a.po.pose === 'fly') return [J('root', 0, -foot - 60, 0, [T(0, -foot, nodes)])]; // fliers turn about the chest, not the feet
  if (a.po && a.po.hipPivot && !a.rides) return [J('root', 0, -foot, 0, [T(0, -foot, nodes)])]; // lying / seated people turn about the hip
  return [J('root', pivotX, 0, 0, [T(0, -foot, nodes)])];
}
function restPose(a) {
  let P = {};
  if (isPerson(a.type)) { Object.assign(P, personRest('r.', a.po, a.rides ? (a.rides === 'elephant' && a.mountOpts.howdah !== false ? 'sit' : 'ride') : 'stand')); if (a.rides) Object.assign(P, ANIMALS[a.rides].rest('m.')); }
  else Object.assign(P, ANIMALS[a.type].rest('m.'));
  return P;
}
function actorScale(a) {
  let s = U * 1.25;
  if (isPerson(a.type)) { s *= a.po.scale || 1; if (a.rides) s = U * 1.25 * ANIMALS[a.rides].scale * (a.mountOpts.scale || 1); }
  else s = U * 1.25 * ANIMALS[a.type].scale;
  return s;
}

// ---------- actions ----------
const ACTIONS = ['raise_arm', 'lower_arm', 'point', 'bow', 'kneel', 'stand', 'walk', 'turn', 'nod', 'strike', 'fall', 'trunk_swing', 'rear', 'enter_rise', 'enter_drop', 'exit_fade', 'enter_fade', 'speak', 'flap', 'roar', 'idle', 'fly', 'draw_bow', 'release', 'throw', 'sit_up', 'open_eyes', 'close_eyes'];
function buildTimeline(a, actions, shotDur) {
  const segs = {}, adds = [];
  const R = a.rest, rp = 'r.', mp = 'm.', person = isPerson(a.type);
  const seg = (key, t, d, to, ez = sineIO) => (segs[key] = segs[key] || []).push({ t, d: Math.max(.01, d), to, ez });
  const rv = k => R[k] ?? 0;
  const list = (Array.isArray(actions) ? actions : []).filter(x => x && typeof x === 'object').map(x => ({ ...x, t: +x.t || 0 })).sort((p, q) => p.t - q.t);
  let walkSpeed = (person && !a.rides ? 165 : 230) * U;
  const init = { x: a.x, dy: (a.po && a.po.initDy) || 0, rot: a.po && a.po.pose === 'fly' ? (a.po.flyAngle ?? 74) : ((a.po && a.po.initRot) || 0), alpha: 1, flip: a.facing };
  for (const ac of list) {
    checkKeys(ac, KNOWN.action, `action of ${a.id}`);
    if ((a.po ? a.po.respect : (ANIMALS[a.type] && ANIMALS[a.type].respect)) && RESPECT_BLOCKED.includes(ac.do)) { warn(`"${ac.do}" is blocked for ${a.id} (${a.type} is marked respect); skipped`); continue; } // people via their type, sacred animals and serpents via ANIMALS[type].respect
    const t = ac.t, dur = +ac.dur > 0 ? +ac.dur : null, side = ac.side === 'back' ? 'b' : 'f';
    const pj = person ? rp : null;
    switch (ac.do) {
      case 'raise_arm': if (!pj) { warn(`raise_arm needs a person (${a.id})`); break; }
        seg(pj + side + 'ua', t, dur || .7, -150); seg(pj + side + 'fa', t, dur || .7, -18);
        if (side === 'f' && a.po.held === 'sword') seg(pj + 'held', t, dur || .7, -40); break;
      case 'lower_arm': if (!pj) break;
        for (const k of [side + 'ua', side + 'fa']) seg(pj + k, t, dur || .7, rv(pj + k)); if (side === 'f') seg(pj + 'held', t, dur || .7, rv(pj + 'held')); break;
      case 'point': if (!pj) { warn(`point needs a person (${a.id})`); break; }
        seg(pj + side + 'ua', t, dur || .6, -84); seg(pj + side + 'fa', t, dur || .6, -8); if (side === 'f' && a.po.held === 'sword') seg(pj + 'held', t, dur || .6, -82); break;
      case 'bow': if (!pj) break;
        seg(pj + 'torso', t, dur || .8, (a.po.stoop || 0) + 30); seg(pj + 'head', t, dur || .8, 16); seg(pj + 'fua', t, dur || .8, 14); seg(pj + 'ffa', t, dur || .8, -6); break;
      case 'kneel': if (!pj || a.rides) { warn(`kneel needs a standing person (${a.id})`); break; }
        { const d = dur || .8; seg(pj + 'fth', t, d, -88); seg(pj + 'fsh', t, d, 90); seg(pj + 'bth', t, d, -4); seg(pj + 'bsh', t, d, 96); seg('ch.dy', t, d, 112); seg(pj + 'skirt', t, d, .58); seg(pj + 'torso', t, d, (a.po.stoop || 0) + 6); } break;
      case 'stand': if (!pj) break;
        { const d = dur || .8; for (const k of ['fth', 'fsh', 'bth', 'bsh', 'torso', 'head']) seg(pj + k, t, d, rv(pj + k)); seg('ch.dy', t, d, 0); seg(pj + 'skirt', t, d, 1); seg('ch.rot', t, d, 0); } break;
      case 'walk': {
        const to = ac.to != null ? +ac.to * W : a.x + (a.facing > 0 ? .2 : -.2) * W;
        const from = valueBefore(segs, 'ch.x', init.x, t), dist = Math.abs(to - from); const d = dur || Math.max(.6, dist / walkSpeed);
        const dir = Math.sign(to - from) || a.facing; const flipNow = valueBefore(segs, 'ch.flip', init.flip, t);
        if (Math.sign(flipNow) !== dir) seg('ch.flip', t, .35, dir);
        seg('ch.x', t + (Math.sign(flipNow) !== dir ? .2 : 0), d, to, x => clamp(x, 0, 1) * .85 + sineIO(x) * .15);
        adds.push({ t: t + (Math.sign(flipNow) !== dir ? .2 : 0), d, kind: 'walk' }); break; }
      case 'turn': { const f = valueBefore(segs, 'ch.flip', init.flip, t); seg('ch.flip', t, dur || .26, f >= 0 ? -1 : 1); break; }
      case 'nod': adds.push({ t, d: dur || .8, kind: 'nod', times: ac.times || 2 }); break;
      case 'speak': adds.push({ t, d: dur || 1.4, kind: 'speak' }); break;
      case 'strike': if (!pj) { warn(`strike needs a person (${a.id})`); break; }
        seg(pj + 'fua', t, .3, -165); seg(pj + 'ffa', t, .3, -34); seg(pj + 'held', t, .3, a.po.held === 'sword' ? -10 : rv(pj + 'held'));
        seg(pj + 'fua', t + .3, .17, -46, easeOut); seg(pj + 'ffa', t + .3, .17, -8, easeOut); if (a.po.held === 'sword') seg(pj + 'held', t + .3, .17, -96, easeOut);
        adds.push({ t: t + .3, d: .35, kind: 'jolt' }); break;
      case 'fall': { const d = dur || .75; seg('ch.rot', t, d, -84, x => clamp(x, 0, 1) ** 2); if (pj) { seg(pj + 'fua', t, d, -120); seg(pj + 'bua', t, d, -100); seg(pj + 'head', t, d, -10); } adds.push({ t: t + d, d: .3, kind: 'bounce' }); break; }
      case 'trunk_swing': if (a.type !== 'elephant' && a.rides !== 'elephant') { warn(`trunk_swing needs an elephant (${a.id})`); break; } adds.push({ t, d: dur || 1.6, kind: 'trunk' }); break;
      case 'rear': if (!['horse', 'camel', 'lion'].includes(a.type) && !['horse', 'camel'].includes(a.rides)) { warn(`rear needs a horse (${a.id})`); break; } adds.push({ t, d: dur || 1.6, kind: 'rear' }); break;
      case 'roar': adds.push({ t, d: dur || 1.2, kind: 'roar' }); break;
      case 'flap': adds.push({ t, d: dur || 1.5, kind: 'flap' }); break;
      case 'enter_rise': init.dy = Math.max(init.dy, (H * .5) / a.scale); seg('ch.dy', t, dur || .9, 0, easeOut); a.trap = true; break;
      case 'enter_drop': init.dy = Math.min(init.dy, -(H * .9) / a.scale); seg('ch.dy', t, dur || 1.0, 0, easeBack); a.strings = true; break;
      case 'enter_fade': init.alpha = 0; seg('ch.alpha', t, dur || .6, 1); break;
      case 'exit_fade': seg('ch.alpha', t, dur || .6, 0); break;
      case 'idle': break;
      case 'fly': { // glide to (to, y) with no gait; works for any actor (pose:'fly' people, eagles, the vimana rider)
        const fromX = valueBefore(segs, 'ch.x', init.x, t), toX = ac.to != null ? +ac.to * W : fromX + a.facing * .6 * W;
        const d = dur || Math.max(.8, Math.abs(toX - fromX) / (420 * U)); const ez = x => clamp(x, 0, 1) * .8 + sineIO(x) * .2;
        const dir = Math.sign(toX - fromX) || a.facing; if (Math.sign(valueBefore(segs, 'ch.flip', init.flip, t)) !== dir) seg('ch.flip', t, .2, dir);
        seg('ch.x', t, d, toX, ez); if (ac.y != null) seg('ch.dy', t, d, (+ac.y * H - a.yFeet) / a.scale, ez);
        adds.push({ t, d, kind: 'glide' }); break; }
      case 'draw_bow': if (!pj) break; { const d = dur || 1.0; // front arm out with the bow, back hand pulls the string to the chest
        seg(pj + 'fua', t, d * .45, -86); seg(pj + 'ffa', t, d * .45, -4); seg(pj + 'held', t, d * .45, 90);
        seg(pj + 'bua', t + d * .2, d * .5, -70); seg(pj + 'bfa', t + d * .2, d * .5, 150); seg(pj + 'pull', t + d * .35, d * .65, 1); seg(pj + 'head', t, d * .4, -4); } break;
      case 'release': if (!pj) break; { const d = dur || .8;
        seg(pj + 'pull', t, .08, 0, easeOut); seg(pj + 'bua', t, .25, -40, easeOut); seg(pj + 'bfa', t, .25, 40, easeOut);
        for (const k of ['fua', 'ffa', 'held', 'bua', 'bfa', 'head']) seg(pj + k, t + .4, d, rv(pj + k)); } break;
      case 'throw': if (!pj) { warn(`throw needs a person (${a.id})`); break; } // wind up, hurl, the held item leaves the hand
        seg(pj + 'fua', t, .35, -170); seg(pj + 'ffa', t, .35, -40); seg(pj + 'torso', t, .35, -8);
        seg(pj + 'fua', t + .35, .18, -60, easeOut); seg(pj + 'ffa', t + .35, .18, -6, easeOut); seg(pj + 'torso', t + .35, .25, 10, easeOut);
        adds.push({ t: t + .35, d: .35, kind: 'jolt' }); a.thrownAt = t + .42; break;
      case 'sit_up': if (!pj) break; { const d = dur || 1.3; // from lying on the back to sitting, legs stay flat (hip pivot)
        seg('ch.rot', t, d, 0); seg('ch.dy', t, d, a.po.sitUpDy ?? 206); seg(pj + 'fth', t, d, -88); seg(pj + 'bth', t, d, -84); seg(pj + 'fsh', t, d, 2); seg(pj + 'bsh', t, d, 4);
        seg(pj + 'skirt', t, d, .32); seg(pj + 'torso', t, d, 4); seg(pj + 'head', t, d, -4); seg(pj + 'fua', t, d, -14); seg(pj + 'ffa', t, d, -40); seg(pj + 'bua', t, d, 24); seg(pj + 'bfa', t, d, -30); } break;
      case 'open_eyes': if (!pj) break; seg(pj + 'eyes', t, dur || .45, 1); break;
      case 'close_eyes': if (!pj) break; seg(pj + 'eyes', t, dur || .45, 0); break;
      default: warn(`action "${ac.do}" unknown (${a.id}); skipped`);
    }
  }
  // precompute each segment's start value (pure function of time afterwards)
  const chains = {};
  for (const key in segs) {
    const list2 = segs[key].sort((p, q) => p.t - q.t), base = key.startsWith('ch.') ? init[key.slice(3)] : (key.endsWith('skirt') ? 1 : rv(key));
    list2.forEach((s, i) => { s.from = evalChain(list2, i - 1, s.t, base); });
    chains[key] = { list: list2, base };
  }
  return { chains, adds, init };
}
function evalChain(list, j, t, base) { let v = base; for (let k = 0; k <= j; k++) { const s = list[k]; if (t < s.t) break; v = lerp(s.from, s.to, s.ez((t - s.t) / s.d)); } return v; }
function valueBefore(segs, key, base, t) { const l = (segs[key] || []).slice().sort((p, q) => p.t - q.t); let v = base; for (const s of l) { if (s.t > t) break; v = s.to; } return v; }
function chainValue(c, t) { return evalChain(c.list, c.list.length - 1, t, c.base); }

// evaluate an actor's pose + channels at shot-local time tau
function actorState(a, tau) {
  const P = Object.assign({}, a.rest), ch = Object.assign({}, a.tl.init); P._t = tau;
  for (const key in a.tl.chains) { const v = chainValue(a.tl.chains[key], tau); if (key.startsWith('ch.')) ch[key.slice(3)] = v; else P[key] = v; }
  const person = isPerson(a.type), rp = 'r.', mp = 'm.', ph = a.phase, T1 = a.T1, T2 = a.T2;
  const add = (k, v) => { if (P[k] !== undefined || a.rest[k] !== undefined) P[k] = (P[k] || 0) + v; else P[k] = v; };
  const sn = (per, o = 0) => Math.sin(2 * Math.PI * tau / per + ph + o);
  // idle sway: arms +-3, head +-1, hanging bits +-2..3
  if (person) {
    add(rp + 'fua', 3 * sn(T1)); add(rp + 'bua', 3 * sn(T1, 1.9)); add(rp + 'head', 1 * sn(T2, .7)); add(rp + 'torso', .5 * sn(T2 * 1.3, 2.1));
    add(rp + 'ffa', 1.5 * sn(T1, .6)); add(rp + 'cloak', 3 * sn(2.2)); add(rp + 'crest', 2.5 * sn(1.8, .5)); add(rp + 'aig', 3 * sn(1.6)); add(rp + 'veil', 2 * sn(2.6, .4));
    if (a.po.held === 'lamp') P[rp + 'flame'] = { a: 3 * Math.sin(tau * 11), sy: 1 + .12 * Math.sin(tau * 9.3) };
    for (const h of HOOKS.idle) h(a, P, tau, add, sn, ch);
    // staff / lamp stay upright whatever the arm does; spear / bow stay upright through a bow (torso), but follow arm moves
    const hk = rp + 'held', hd = a.po.held, R0 = a.rest;
    if (typeof P[hk] === 'number' && (hd === 'staff' || hd === 'lamp' || hd === 'spear' || hd === 'bow')) {
      const dT = (P[rp + 'torso'] || 0) - (R0[rp + 'torso'] || 0), dA = (P[rp + 'fua'] || 0) - (R0[rp + 'fua'] || 0) + (P[rp + 'ffa'] || 0) - (R0[rp + 'ffa'] || 0);
      P[hk] -= hd === 'staff' || hd === 'lamp' ? dT + dA : dT;
    }
    ch.dy += 1.2 * sn(T2 * .9, 1.1);
  } else for (const h of HOOKS.idle) h(a, P, tau, add, sn, ch);
  const mount = a.rides || (!person ? a.type : null);
  if (mount === 'horse') { add(mp + 'neck', 3 * sn(1.9, .2)); add(mp + 'head', 6 * sn(1.9, .6)); add(mp + 'tail', 7 * sn(1.4)); ch.dy += 1.6 * sn(1.9); }
  if (mount === 'elephant') { for (let i = 1; i <= 6; i++) add(mp + 'tr' + i, (2 + i * 2) * Math.sin(2 * Math.PI * tau / 2.6 - i * .55 + ph)); add(mp + 'ear', 8 * sn(1.4)); add(mp + 'head', 2 * sn(2.6, .8)); add(mp + 'tail', 9 * sn(1.1)); add(mp + 'para', 1.2 * sn(2.4, 1.2)); }
  if (mount === 'camel') { add(mp + 'neck', 3 * sn(2.4)); add(mp + 'neck2', -3 * sn(2.4, .4)); add(mp + 'head', 3 * sn(2.4, .9)); add(mp + 'tail', 6 * sn(1.3)); }
  if (mount === 'lion') { add(mp + 'tail', 6 * sn(2.2)); add(mp + 'tail2', 10 * sn(2.2, .7)); add(mp + 'head', 2 * sn(3)); }
  if (mount === 'eagle') { const f = Math.sin(2 * Math.PI * tau / 1.1 + ph); add(mp + 'wn1', 26 * f); add(mp + 'wn2', 14 * Math.sin(2 * Math.PI * tau / 1.1 + ph - .6)); add(mp + 'wf1', -22 * f); add(mp + 'wf2', -12 * Math.sin(2 * Math.PI * tau / 1.1 + ph - .6)); ch.dy += 10 * Math.sin(2 * Math.PI * tau / 1.1 + ph + 1.6); }
  if (mount === 'snake') for (let i = 0; i < 11; i++) add(mp + 's' + i, (i < 9 ? 14 : -10) * Math.sin(2 * Math.PI * tau / 1.8 - i * .7 + ph) - (i >= 9 ? 12 : 0));
  // transient additive layers
  for (const ad of a.tl.adds) {
    const u = (tau - ad.t) / ad.d; if (u < 0 || u > 1.15) continue; const uc = clamp(u, 0, 1);
    const env = uc < .2 ? sineIO(uc / .2) : uc > .8 ? sineIO((1 - uc) / .2) : 1;
    switch (ad.kind) {
      case 'walk': if (u > 1) break; {
        const sp = person && !a.rides ? 1.7 : 1.5, w = 2 * Math.PI * sp * (tau - ad.t);
        if (person && !a.rides) { add(rp + 'fth', 24 * env * Math.sin(w)); add(rp + 'bth', -24 * env * Math.sin(w)); add(rp + 'fsh', 22 * env * Math.max(0, -Math.sin(w + .9))); add(rp + 'bsh', 22 * env * Math.max(0, Math.sin(w + .9))); add(rp + 'bua', 12 * env * Math.sin(w)); add(rp + 'fua', -10 * env * Math.sin(w)); ch.dy -= 5 * env * Math.abs(Math.sin(w)); }
        else { const legs = [['fn', 0], ['hf', .25], ['ff', .5], ['hn', .75]]; for (const [l, o] of legs) { const s = Math.sin(w - o * 2 * Math.PI); add(mp + l + 'u', 18 * env * s); add(mp + l + 'l', (l[0] === 'f' ? 30 : -22) * env * Math.max(0, -Math.cos(w - o * 2 * Math.PI))); } add(mp + 'neck', 4 * env * Math.sin(2 * w)); add(mp + 'head', 3 * env * Math.sin(2 * w + .5)); ch.dy -= 4 * env * Math.abs(Math.sin(2 * w)); if (a.rides) { add(rp + 'torso', 2 * env * Math.sin(2 * w)); } }
        break; }
      case 'nod': if (u > 1) break; add((person ? rp : mp) + 'head', 9 * Math.sin(Math.PI * (ad.times || 2) * uc) ** 2 * (person ? 1 : .7)); break;
      case 'speak': if (u > 1) break; add((person ? rp : mp) + 'head', 2.2 * env * Math.sin(2 * Math.PI * 4.3 * (tau - ad.t))); add(rp + 'jaw', 6 * env * Math.abs(Math.sin(2 * Math.PI * 5.6 * (tau - ad.t)))); add(rp + 'ffa', -6 * env * Math.sin(2 * Math.PI * 1.1 * (tau - ad.t))); break;
      case 'glide': if (u > 1) break; ch.dy += 14 * env * Math.sin(2 * Math.PI * (tau - ad.t) / 1.3); ch.rot += 2.5 * env * Math.sin(2 * Math.PI * (tau - ad.t) / 1.3 + 1.2); break;
      case 'jolt': if (u > 1) break; add(rp + 'torso', 6 * Math.sin(Math.PI * uc)); break;
      case 'bounce': if (u > 1) break; ch.rot += 4 * Math.sin(Math.PI * uc) * (1 - uc); break;
      case 'trunk': if (u > 1) break; for (let i = 1; i <= 6; i++) add(mp + 'tr' + i, -(10 + i * 9) * env * (.6 + .4 * Math.sin(2 * Math.PI * 1.2 * (tau - ad.t) - i * .4))); add(mp + 'head', -8 * env); add(mp + 'ear', 14 * env * Math.sin(2 * Math.PI * 2 * (tau - ad.t))); break;
      case 'rear': if (u > 1) break; { const e = uc < .3 ? sineIO(uc / .3) : uc > .7 ? sineIO((1 - uc) / .3) : 1; ch.rot -= 24 * e; for (const l of ['fn', 'ff']) { add(mp + l + 'u', -48 * e); add(mp + l + 'l', 84 * e); } for (const l of ['hn', 'hf']) add(mp + l + 'u', 24 * e); add(mp + 'neck', -14 * e); add(mp + 'head', -12 * e); add(mp + 'tail', 18 * e); if (a.rides) { add(rp + 'torso', 14 * e); add(rp + 'fua', -40 * e); } } break;
      case 'roar': if (u > 1) break; add(mp + 'jaw', 26 * env); add(mp + 'head', -8 * env); break;
      case 'flap': if (u > 1) break; { const f = Math.sin(2 * Math.PI * 2.4 * (tau - ad.t)); add(mp + 'wn1', 30 * env * f); add(mp + 'wf1', -26 * env * f); } break;
    }
  }
  if (person && a.thrownAt != null && tau >= a.thrownAt && typeof P[rp + 'held'] === 'number') P[rp + 'held'] = { a: P[rp + 'held'], o: 0 };
  // items that stay level with the world whatever the body does (a lifted mountain)
  if (person && a.po.heldWorld) { const k = rp + 'held'; P[k] = -(ch.rot + (P[rp + 'torso'] || 0) + (P[rp + 'fua'] || 0) + (P[rp + 'ffa'] || 0)) + (a.po.heldWorldAngle || 0); }
  // hind legs stay planted while the body tips (rear / fall about the hind hoof)
  return { P, ch };
}

// ---------- shots ----------
let PLAN = null, SHOTS = [];
function layerKey(l) { return l === 'hang' ? 'hang' : clamp(+l || 0, 0, 3); }
function shotSeed(s) { return hashStr(s.id + ':' + (PLAN.seed || 7)); }
async function buildShot(s) {
  if (s._built) return s._built;
  const t0 = performance.now(), rnd = mulberry(shotSeed(s));
  const skyName = s.sky || 'amber'; let sky = skyPreset(skyName); if (!sky) { warn(`sky "${skyName}" unknown; using amber`); sky = SKIES.amber; }
  const pieces = [];
  const setList = Array.isArray(s.set) ? s.set.filter(x => x && typeof x === 'object') : [];
  let hasGround = false, hasBack = false;
  setList.forEach((e, i) => {
    const name = PROP_ALIAS[e.piece] || e.piece; const fn = PROPS[name];
    if (!fn) { warn(`set piece "${e.piece}" unknown in ${s.id}; skipped`); return; }
    const o = { ...e, night: e.night ?? (skyName === 'night' || !!sky.cool) };
    if (e.layer != null && !(+e.layer >= 0 && +e.layer <= 3)) warn(`layer ${e.layer} for ${e.piece} must be 0..3`);
    let r; try { r = fn(o, STAGE, `p${i}.`, rnd); } catch (err) { warn(`set piece "${e.piece}" failed: ${err.message}`); return; }
    if (e.layer != null && r.layer !== 'hang') r.layer = clamp(+e.layer, 0, 3);
    if (e.fore) r.fore = true; // this piece fills the bottom of the frame: no stage lip
    if (e.hang && r.layer !== 'hang') { const x = (e.x ?? .5) * W; r.nodes = [J(`p${i}.hs`, x, STAGE.flyY, 0, [A(stringLine(x, STAGE.flyY, (e.y ?? .3) * H - 40 * U, .45)), ...r.nodes])]; const an = r.anim; const ph = rnd() * 6; r.anim = (t, p) => { an && an(t, p); p[`p${i}.hs`] = 2 * Math.sin(2 * Math.PI * t / 3.2 + ph); }; r.layer = 'hang'; r.static = false; }
    r.name = name; r.lk = layerKey(r.layer); pieces.push(r); if (r.ground) hasGround = true; if (r.lk === 0) hasBack = true;
    if (Array.isArray(r.extra)) for (const ex of r.extra) { ex.name = name + '+'; ex.lk = layerKey(ex.layer); pieces.push(ex); }
  });
  if (!hasBack) pieces.push({ ...PROPS.hills({ y: STAGE.floorY / H - .17, tone: sky.cool ? '#1e2430' : '#262b27' }, STAGE, 'ah.', rnd), lk: 0, name: 'hills' });
  if (!hasGround) pieces.push({ ...PROPS.bank({}, STAGE, 'ag.', rnd), lk: 1, name: 'ground' });
  // stage lip (front planks; a 'foreground' set piece replaces it) and the title plate
  if (!pieces.some(p => p.fore)) pieces.push({ lk: 3, name: 'lip', nodes: [A(`<g filter="url(#sfx)"><rect x="${STAGE.xl - 80}" y="${H * .83}" width="${STAGE.xr - STAGE.xl + 160}" height="${H * .6}" fill="url(#pPlank)"/><rect x="${STAGE.xl - 80}" y="${H * .83}" width="${STAGE.xr - STAGE.xl + 160}" height="${H * .6}" fill="url(#tex)" opacity=".7"/><path d="M${STAGE.xl - 80},${H * .83} H${STAGE.xr + 80}" stroke="#d8a443" stroke-width="4" opacity=".7"/></g>`)] });
  if (s.title && (s.title.urdu || s.title.hindi || s.title.en)) pieces.push(titlePlate(s.title, rnd));
  // static back layer -> one canvas
  const box = [STAGE.xl - 40, -H * .2, STAGE.xr + 40, H * 1.15];
  const back = mk(Math.ceil(box[2] - box[0]), Math.ceil(box[3] - box[1])), bx = back.getContext('2d');
  bx.translate(-box[0], -box[1]); paintSky(bx, sky, box, shotSeed(s));
  bx.save(); bx.globalAlpha = .9; bx.globalCompositeOperation = 'source-over'; bx.drawImage(SCRIM, box[0], box[1], box[2] - box[0], box[3] - box[1]); bx.restore();
  for (const p of pieces) if (p.lk === 0 && p.static) { p.tree = await bakeTree(p.nodes, 1, 40); drawTree(bx, p.tree, [1, 0, 0, 1, -box[0], -box[1]], {}, 1, null); bx.setTransform(1, 0, 0, 1, -box[0], -box[1]); bx.globalAlpha = 1; p.inBack = true; }
  for (const p of pieces) if (!p.inBack) p.tree = await bakeTree(p.nodes, 1.15, 40);
  // cast
  const actors = [];
  for (const c of (Array.isArray(s.cast) ? s.cast : []).filter(x => x && typeof x === 'object')) {
    const r = resolveCast(c, s);
    const a = { ...r, layer: c.layer != null ? clamp(+c.layer, 1, 3) : 2, z: +c.z || 0, rods: !!c.rods };
    a.po = isPerson(a.type) ? personOpts(a.type, a.opts) : null;
    a.facing = c.facing === 'left' ? -1 : 1;
    if (a.po && a.po.noFlip) a.facing = 1; // a front-facing (darshan) figure is never mirrored: it would swap the hands that hold chakra and shankh
    a.x = (c.x ?? .5) * W; a.yFeet = (c.y ?? FLOOR) * H;
    a.scale = actorScale(a) * (+c.scale || 1) * (a.layer === 1 && c.scale == null ? .72 : 1);
    if (a.po && a.po.heads > 1) { const k = Math.round(clamp(1 + (1.3 - a.scale / (U * 1.25 * (a.po.scale || 1))) * .28, 1, 1.25) * 20) / 20; a.po.fanSpread = k; a.opts = { ...a.opts, _fanSpread: k }; } // Ravan: spread the ten heads apart when he is drawn small (part of the bake key)
    if (c.y == null && a.layer === 1) a.yFeet = (FLOOR - .05) * H;
    const flies = a.type === 'eagle'; if (flies && c.y == null) a.yFeet = .3 * H;
    const hs = hashStr(a.id); a.phase = (hs % 1000) / 1000 * 6.28; a.T1 = 2.4 + (hs % 7) / 6 * 1.3; a.T2 = 2.6 + (hs % 5) / 4 * 1.1;
    a.rest = restPose(a);
    a.tl = buildTimeline(a, c.actions, s.end - s.start);
    // which facings will be needed
    const needs = new Set([a.facing]); for (const key of ['ch.flip']) if (a.tl.chains[key]) for (const sg of a.tl.chains[key].list) needs.add(Math.sign(sg.to) || 1);
    const D = Math.min(2.2, Math.ceil(a.scale * 1.16 * 10) / 10);
    a.trees = {};
    for (const f of needs) {
      const key = bakeKey(a, f, D);
      if (!BAKES.has(key)) BAKES.set(key, bakeTree(actorNodes(a, f), D, 30));
      a.trees[f] = await BAKES.get(key);
    }
    actors.push(a);
  }
  actors.sort((p, q) => p.z - q.z);
  s._built = { sky, skyName, pieces, actors, back, box, ms: performance.now() - t0, flashers: pieces.filter(p => p.flash), sil: !!s.silhouette };
  return s._built;
}
function titlePlate(title, rnd) {
  const fmt = STAGE.fmt, x = (title.x ?? (fmt === '16x9' ? .76 : .7)) * W, y = (title.y ?? (fmt === '16x9' ? .16 : .155)) * H;
  const w = 380 * U * (title.scale || 1), h = 300 * U * (title.scale || 1);
  const l = x - w / 2, rr = x + w / 2, t = y, b = y + h;
  const arch = `M${r1(l)},${r1(b)} L${r1(l)},${r1(t + 70 * U)} C${r1(l)},${r1(t + 30 * U)} ${r1(l + 40 * U)},${r1(t + 22 * U)} ${r1(l + 66 * U)},${r1(t + 26 * U)} C${r1(l + 80 * U)},${r1(t)} ${r1(x - 40 * U)},${r1(t - 14 * U)} ${r1(x)},${r1(t - 36 * U)} C${r1(x + 40 * U)},${r1(t - 14 * U)} ${r1(rr - 80 * U)},${r1(t)} ${r1(rr - 66 * U)},${r1(t + 26 * U)} C${r1(rr - 40 * U)},${r1(t + 22 * U)} ${r1(rr)},${r1(t + 30 * U)} ${r1(rr)},${r1(t + 70 * U)} L${r1(rr)},${r1(b)} Z`;
  const k = 14 * U, inset = `M${r1(l + k)},${r1(b - k)} L${r1(l + k)},${r1(t + 74 * U)} C${r1(l + k)},${r1(t + 44 * U)} ${r1(l + 44 * U)},${r1(t + 38 * U)} ${r1(l + 72 * U)},${r1(t + 42 * U)} C${r1(l + 86 * U)},${r1(t + 16 * U)} ${r1(x - 40 * U)},${r1(t + 2 * U)} ${r1(x)},${r1(t - 18 * U)} C${r1(x + 40 * U)},${r1(t + 2 * U)} ${r1(rr - 86 * U)},${r1(t + 16 * U)} ${r1(rr - 72 * U)},${r1(t + 42 * U)} C${r1(rr - 44 * U)},${r1(t + 38 * U)} ${r1(rr - k)},${r1(t + 44 * U)} ${r1(rr - k)},${r1(t + 74 * U)} L${r1(rr - k)},${r1(b - k)} Z`;
  // a Devanagari plate gets a stepped temple-gate (toran) top instead of the arch; title.shape 'arch' | 'toran' forces one
  const temple = title.shape === 'toran' || (title.shape !== 'arch' && !!title.hindi && !title.urdu);
  const toran = k => { const T0 = t + k, a = l + w * .24, c = l + w * .38, d = rr - w * .38, e = rr - w * .24;
    return `M${r1(l + k)},${r1(b - k)} L${r1(l + k)},${r1(T0 + 46 * U)} L${r1(a + k)},${r1(T0 + 46 * U)} L${r1(a + k)},${r1(T0 + 20 * U)} L${r1(c + k)},${r1(T0 + 20 * U)} L${r1(c + k)},${r1(T0 - 6 * U)} L${r1(d - k)},${r1(T0 - 6 * U)} L${r1(d - k)},${r1(T0 + 20 * U)} L${r1(e - k)},${r1(T0 + 20 * U)} L${r1(e - k)},${r1(T0 + 46 * U)} L${r1(rr - k)},${r1(T0 + 46 * U)} L${r1(rr - k)},${r1(b - k)} Z`; };
  const shapeD = temple ? toran(0) : arch, insetD = temple ? toran(k) : inset, pinY = t + (temple ? 66 : 34) * U;
  const finial = temple ? `<path d="M${r1(x)},${r1(t - 6 * U)} L${r1(x)},${r1(t - 34 * U)}" stroke="#8d5d1f" stroke-width="${r1(3 * U)}"/>` + piece(`M${r1(x - 14 * U)},${r1(t - 6 * U)} C${r1(x - 20 * U)},${r1(t - 20 * U)} ${r1(x - 8 * U)},${r1(t - 30 * U)} ${r1(x)},${r1(t - 30 * U)} C${r1(x + 8 * U)},${r1(t - 30 * U)} ${r1(x + 20 * U)},${r1(t - 20 * U)} ${r1(x + 14 * U)},${r1(t - 6 * U)} Z`, 'url(#goldV)', { cw: 3, ew: 1.6 }) + `<circle cx="${r1(x)}" cy="${r1(t - 38 * U)}" r="${r1(4 * U)}" fill="#f1cd7c" stroke="#3b2608" stroke-width="1"/>` : '';
  const art = A(`<g filter="url(#sfx)">` + stringLine(l + 40 * U, STAGE.flyY, pinY - 4 * U) + stringLine(rr - 40 * U, STAGE.flyY, pinY - 4 * U) +
    piece(shapeD, '#161a24', { card: '#e8d6aa', cw: 9, extra: `<path d="${insetD}" fill="none" stroke="url(#goldV)" stroke-width="3"/><path d="${insetD}" fill="none" stroke="#e7c574" stroke-width="2" stroke-dasharray="0.1 8" stroke-linecap="round" opacity=".8"/>` }) + finial +
    pin(l + 40 * U, pinY, 7) + pin(rr - 40 * U, pinY, 7) +
    (title.en ? `<path d="M${r1(x - 92 * U)},${r1(b - 64 * U)} H${r1(x - 20 * U)} M${r1(x + 20 * U)},${r1(b - 64 * U)} H${r1(x + 92 * U)}" stroke="#c99a48" stroke-width="2"/><path d="M${r1(x)},${r1(b - 72 * U)} l7,8 -7,8 -7,-8 Z" fill="#d8a443"/>` : '') + `</g>`);
  const text = Lv(ctx => {
    if (title.urdu) { ctx.save(); ctx.font = `${Math.round(118 * U * (title.scale || 1))}px Nast`; ctx.direction = 'rtl'; ctx.textAlign = 'center'; const g = ctx.createLinearGradient(0, y + h * .2, 0, y + h * .7); g.addColorStop(0, '#f1cd7c'); g.addColorStop(.55, '#c88f34'); g.addColorStop(1, '#8d5d1f'); ctx.lineWidth = 2.4 * U; ctx.strokeStyle = '#3b2608'; ctx.strokeText(title.urdu, x, y + h * (title.en ? .6 : .7)); ctx.fillStyle = g; ctx.fillText(title.urdu, x, y + h * (title.en ? .6 : .7)); ctx.restore(); }
    if (title.hindi && !title.urdu) { ctx.save(); const tf = s2 => title.font === 'sans' ? `700 ${s2}px Deva` : `${s2}px Yatra`; let fsz = Math.round((title.font === 'sans' ? 104 : 116) * U * (title.scale || 1)); ctx.font = tf(fsz); const tw = ctx.measureText(title.hindi).width; if (tw > w * .84) { fsz = Math.floor(fsz * w * .84 / tw); ctx.font = tf(fsz); } ctx.textAlign = 'center'; const g = ctx.createLinearGradient(0, y + h * .2, 0, y + h * .7); g.addColorStop(0, '#f1cd7c'); g.addColorStop(.55, '#c88f34'); g.addColorStop(1, '#8d5d1f'); ctx.lineWidth = 2.4 * U; ctx.strokeStyle = '#3b2608'; const ty = y + h * (title.en ? .62 : .7); ctx.strokeText(title.hindi, x, ty); ctx.fillStyle = g; ctx.fillText(title.hindi, x, ty); ctx.restore(); }
    if (title.en) { ctx.save(); ctx.fillStyle = '#eadbb7'; drawSmallCaps(ctx, title.en, x, b - 26 * U, 30 * U * (title.scale || 1), { align: 'center', spacing: 3 * U }); ctx.restore(); }
  });
  return { lk: 'hang', name: 'title', nodes: [J('ttl', x, STAGE.flyY, 0, [art, text])], anim: (tt, p) => { const drop = clamp((tt - .15) / .9, 0, 1); p.ttl = { a: 1.2 * Math.sin(2 * Math.PI * tt / 3.4) + (1 - drop) * 3, y: -(1 - easeBack(drop)) * (b + 120 * U) }; } };
}

// ---------- camera ----------
function camAt(s, tau) {
  const d = s.end - s.start, u = clamp(tau / d, 0, 1), cam = s.camera && typeof s.camera === 'object' ? s.camera : {};
  const move = cam.move || 'push';
  if (!['push', 'pull', 'pan_left', 'pan_right', 'rise', 'sink', 'none', 'still'].includes(move)) warn(`camera.move "${move}" unknown; using push`);
  const pr = u * .7 + sineIO(u) * .3, c = { px: 0, py: 0, z: 1 };
  const amt = cam.amount != null ? +cam.amount : null, ph = (hashStr(s.id) % 100) / 100 * 6.28;
  const panT = (amt != null ? amt * W : LOOK.panPxPerSec * U * d), zoomT = amt != null ? amt : LOOK.zoomPerSec * d;
  switch (move) {
    case 'pan_left': c.px = panT * (.5 - pr); c.z = 1 + .008 * d * pr; break;
    case 'pan_right': c.px = panT * (pr - .5); c.z = 1 + .008 * d * pr; break;
    case 'rise': { const tr = amt != null ? amt * H : 46 * U * d; c.py = tr * (.5 - pr); c.z = 1 + .01 * d * pr; break; }
    case 'sink': { const tr = amt != null ? amt * H : 46 * U * d; c.py = tr * (pr - .5); c.z = 1 + .01 * d * pr; break; }
    case 'pull': c.z = 1 + zoomT * (1 - pr); c.px = 14 * U * d * (pr - .5); break;
    case 'none': case 'still': c.z = 1 + .006 * d * pr; break;
    default: c.z = 1 + zoomT * pr; c.px = 16 * U * d * (pr - .5) * (hashStr(s.id) % 2 ? 1 : -1);
  }
  c.py += 7 * U * Math.sin(2 * Math.PI * (s.start + tau) / 6.5 + ph); // gentle rise / sink, never still
  const f = Array.isArray(cam.focus) ? cam.focus : [.5, .55]; c.ax = f[0] * W; c.ay = f[1] * H;
  return c;
}
function layerM(c, k) { const Z = 1 + k * (c.z - 1); return [Z, 0, 0, Z, c.ax - Z * (c.ax + k * c.px), c.ay - Z * (c.ay + k * c.py)]; }

// ---------- world render ----------
function drawPieces(ctx, b, lk, m, tau) {
  for (const p of b.pieces) {
    if (p.lk !== lk || p.inBack || !p.tree) continue;
    const pose = { _t: tau }; if (p.anim) p.anim(tau, pose);
    const sil = b.sil && lk !== 0 && lk !== 'hang' && !p.keepLight && p.name !== 'title';
    if (sil) { ctx.save(); ctx.filter = 'brightness(0.06)'; }
    drawTree(ctx, p.tree, m, pose, 1, null);
    if (sil) { ctx.restore(); ctx.filter = 'none'; }
  }
}
function actorMatrix(a, st, lm) {
  const sx = a.scale * clamp(st.ch.flip, -1, 1), sy = a.scale;
  const base = [sx, 0, 0, sy, st.ch.x, a.yFeet];
  return mmul(lm, base);
}
function actorPoseFull(a, st) { const P = st.P; P.root = { a: st.ch.rot, y: st.ch.dy, o: clamp(st.ch.alpha, 0, 1) }; if (typeof P['r.skirt'] === 'number') P['r.skirt'] = { a: 0, sy: P['r.skirt'] }; return P; }
function drawActors(ctx, b, lk, lm, tau, rec) {
  let any = false;
  for (const a of b.actors) {
    if (a.layer !== lk) continue;
    const st = actorState(a, tau); if (st.ch.alpha <= .003) continue;
    const f = st.ch.flip >= 0 ? 1 : -1, tree = a.trees[f] || a.trees[-f]; if (!tree) continue;
    const m = actorMatrix(a, st, lm), P = actorPoseFull(a, st);
    ctx.save();
    if (a.trap && st.ch.dy > 0) { ctx.setTransform(1, 0, 0, 1, 0, 0); const fy = mapp(lm, 0, a.yFeet)[1]; ctx.beginPath(); ctx.rect(-50, -H, W + 100, fy + H + 4); ctx.clip(); }
    drawTree(ctx, tree, m, P, 1, rec);
    if (a.strings && st.ch.dy < 0) { ctx.setTransform(1, 0, 0, 1, 0, 0); const top = mapp(m, 0, -560)[1]; ctx.globalAlpha = .55; ctx.strokeStyle = '#e8d4a6'; ctx.lineWidth = 1.6; for (const dx of [-40, 40]) { const [hx, hy] = mapp(m, dx, -480); ctx.beginPath(); ctx.moveTo(hx, -20); ctx.lineTo(hx, hy); ctx.stroke(); } }
    ctx.restore();
    if (rec && a.rods && rec['r.hand']) { const hs = rec['r.hand']; (rec._rods = rec._rods || []).push(hs[hs.length - 1]); }
    any = true;
  }
  return any;
}
// cast pass: draw the layer's actors into L, then (inside their bbox only) a soft cast shadow (quarter res),
// the body, a warm-cream rim on light-facing edges (half res, upscaled = soft) and a rim bloom (quarter res)
function castPass(ctx, b, lk, lm, tau, rec) {
  if (!b.actors.some(a => a.layer === lk)) return;
  const L = BUF.L, lx = L.getContext('2d');
  lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalAlpha = 1; lx.globalCompositeOperation = 'source-over';
  if (BUF.Ldirty) lx.clearRect(...BUF.Ldirty);
  const recL = rec || {};
  BB = [Infinity, Infinity, -Infinity, -Infinity];
  const any = drawActors(lx, b, lk, lm, tau, recL);
  const bb = BB; BB = null;
  lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalAlpha = 1;
  if (!any || !(bb[2] > bb[0])) { BUF.Ldirty = null; return; }
  const S = LOOK.shadow, Rm = LOOK.rim, u = Math.max(.6, U);
  if (b.sil) { // shadow play: the puppets are black paper in front of a lit screen
    const x0 = Math.max(0, Math.floor(bb[0] - 4)), y0 = Math.max(0, Math.floor(bb[1] - 4)), x1 = Math.min(W, Math.ceil(bb[2] + 4)), y1 = Math.min(H, Math.ceil(bb[3] + 4));
    if (x1 <= x0 || y1 <= y0) return; BUF.Ldirty = [x0, y0, x1 - x0, y1 - y0];
    lx.globalCompositeOperation = 'source-in'; lx.fillStyle = '#0a0705'; lx.fillRect(x0, y0, x1 - x0, y1 - y0); lx.globalCompositeOperation = 'source-over';
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(L, x0, y0, x1 - x0, y1 - y0, x0, y0, x1 - x0, y1 - y0); ctx.restore(); return;
  }
  const x0 = Math.max(0, Math.floor((bb[0] - 4) / 4) * 4), y0 = Math.max(0, Math.floor((bb[1] - 4) / 4) * 4);
  const x1 = Math.min(W, Math.ceil((bb[2] + 4) / 4) * 4), y1 = Math.min(H, Math.ceil((bb[3] + 4) / 4) * 4), w = x1 - x0, h = y1 - y0;
  if (w <= 0 || h <= 0) return;
  BUF.Ldirty = [x0, y0, w, h];
  const pad = Math.ceil((S.blur * 3 + 30) * u / 4) * 4;
  const qx0 = Math.max(0, x0 - pad), qy0 = Math.max(0, y0 - pad), qx1 = Math.min(W, x1 + pad), qy1 = Math.min(H, y1 + pad), qw = qx1 - qx0, qh = qy1 - qy0;
  const Q = BUF.Q, qx = Q.getContext('2d');
  // 1) soft cast shadow, down-right
  qx.setTransform(1, 0, 0, 1, 0, 0); qx.globalCompositeOperation = 'source-over'; qx.clearRect(qx0 / 4, qy0 / 4, qw / 4 + 1, qh / 4 + 1);
  qx.filter = `brightness(0) blur(${S.blur * u / 4}px)`; qx.drawImage(L, x0, y0, w, h, x0 / 4, y0 / 4, w / 4, h / 4); qx.filter = 'none';
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = S.alpha; ctx.drawImage(Q, qx0 / 4, qy0 / 4, qw / 4, qh / 4, qx0 + S.dx * u, qy0 + S.dy * u, qw, qh); ctx.globalAlpha = 1;
  // 2) rim edge at half res: L minus L shifted toward the light, tinted cream
  const E = BUF.E, ex = E.getContext('2d'), hx = x0 / 2, hy = y0 / 2, hw = w / 2, hh = h / 2;
  ex.setTransform(1, 0, 0, 1, 0, 0); ex.globalCompositeOperation = 'source-over'; ex.clearRect(hx - 2, hy - 2, hw + 6, hh + 6);
  ex.drawImage(L, x0, y0, w, h, hx, hy, hw, hh);
  ex.globalCompositeOperation = 'destination-out'; ex.drawImage(L, x0, y0, w, h, hx + Rm.dx * u / 2, hy + Rm.dy * u / 2, hw, hh);
  ex.globalCompositeOperation = 'source-in'; ex.fillStyle = b.sky.cool ? '#f1ead8' : Rm.c1; ex.fillRect(hx - 2, hy - 2, hw + 6, hh + 6); ex.globalCompositeOperation = 'source-over';
  // 3) rim onto the body (clipped to the silhouette), then body onto the stage
  lx.globalCompositeOperation = 'source-atop'; lx.globalAlpha = Rm.a1; lx.drawImage(E, hx, hy, hw, hh, x0, y0, w, h); lx.globalAlpha = 1; lx.globalCompositeOperation = 'source-over';
  ctx.drawImage(L, x0, y0, w, h, x0, y0, w, h);
  // 4) rim bloom (soft, outside the edge)
  const Q2 = BUF.Q2, q2 = Q2.getContext('2d'); q2.setTransform(1, 0, 0, 1, 0, 0); q2.clearRect(qx0 / 4, qy0 / 4, qw / 4 + 1, qh / 4 + 1);
  q2.filter = `blur(${Rm.b2 * u / 4}px)`; q2.drawImage(E, hx, hy, hw, hh, x0 / 4, y0 / 4, w / 4, h / 4); q2.filter = 'none';
  ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = Rm.a2; ctx.drawImage(Q2, qx0 / 4, qy0 / 4, qw / 4, qh / 4, qx0, qy0, qw, qh);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  ctx.restore();
  if (recL._rods) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); for (const hnd of recL._rods) { for (const [c, lw] of [['#3a2a18', 5.5 * u], ['#c4a571', 3.5 * u]]) { ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(hnd.x, hnd.y); ctx.lineTo(hnd.x + 60 * U, H + 40); ctx.stroke(); } } ctx.restore(); recL._rods = null; }
}
function renderWorld(ctx, s, tau, rec) {
  const b = s._built; const c = camAt(s, tau);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  ctx.fillStyle = '#0b0907'; ctx.fillRect(0, 0, W, H);
  const m0 = layerM(c, LOOK.parallax[0]);
  ctx.setTransform(m0[0], m0[1], m0[2], m0[3], m0[4] + m0[0] * b.box[0], m0[5] + m0[3] * b.box[1]); ctx.drawImage(b.back, 0, 0);
  drawPieces(ctx, b, 0, m0, tau);
  const mh = layerM(c, LOOK.parallax.hang); drawPieces(ctx, b, 'hang', mh, tau);
  for (const lk of [1, 2]) { const m = layerM(c, LOOK.parallax[lk]); drawPieces(ctx, b, lk, m, tau); castPass(ctx, b, lk, m, tau, rec); }
  const m3 = layerM(c, LOOK.parallax[3]); castPass(ctx, b, 3, m3, tau, rec); drawPieces(ctx, b, 3, m3, tau);
  // lightning flash
  let fl = 0; for (const p of b.flashers) fl = Math.max(fl, p.flash(tau));
  if (fl > 0) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = .32 * fl; ctx.fillStyle = '#cfd8ee'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
}

// ---------- post: haze veil, motes, grade, vignette, grain (four full-frame passes) ----------
function post(ctx, t, f, sky) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  // 10% haze veil: softened copy (with a little warm lift baked in) laid over the frame
  const sm = BUF.small, sx = sm.getContext('2d'); sx.globalCompositeOperation = 'source-over'; sx.globalAlpha = 1; sx.filter = 'blur(3px)'; sx.drawImage(CV, 0, 0, sm.width, sm.height); sx.filter = 'none';
  sx.globalCompositeOperation = 'lighten'; sx.globalAlpha = .55; sx.fillStyle = sky.haze || '#3a2a18'; sx.fillRect(0, 0, sm.width, sm.height); sx.globalCompositeOperation = 'source-over'; sx.globalAlpha = 1;
  ctx.globalAlpha = LOOK.haze * 1.4; ctx.drawImage(sm, 0, 0, W, H); ctx.globalAlpha = 1;
  // grade: warm (or cool at night) in one soft-light pass
  ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = sky.cool ? .12 : .11; ctx.fillStyle = sky.cool ? '#55688a' : '#ffb160'; ctx.fillRect(0, 0, W, H);
  // rising dust motes in the backlight
  ctx.globalCompositeOperation = 'lighter'; const r = mulberry(4242);
  for (let i = 0; i < 64; i++) {
    const x0 = W * (.08 + r() * .84), sp = (12 + r() * 26) * U, y0 = r() * H, sz = (3 + r() * 7) * U, ph = r() * 6.28, a0 = .1 + r() * .32;
    const y = ((y0 - t * sp) % (H * .9) + H * .9) % (H * .9) + H * .05, x = x0 + 10 * U * Math.sin(t * .7 + ph);
    const fade = Math.min(1, (y - H * .05) / (H * .15), (H * .95 - y) / (H * .2)) * (.6 + .4 * Math.sin(t * 1.3 + ph));
    ctx.globalAlpha = Math.max(0, a0 * fade); ctx.drawImage(DOT, x - sz, y - sz, sz * 2, sz * 2);
  }
  ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = 1; ctx.drawImage(VIGN, 0, 0);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .2; ctx.drawImage(GRAIN[f % GRAIN.length], 0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
}

// ---------- captions ----------
function drawSmallCaps(ctx, text, x, y, size, o = {}) {
  // Cinzel-style small caps: capitals full size, lower case as smaller capitals
  const fam = o.font === 'cinzel' ? 'Cinz' : 'Corm', wt = o.font === 'cinzel' ? '900' : '700', sm = .8, sp = o.spacing ?? size * .035;
  const parts = []; for (const ch of String(text)) { const big = ch !== ch.toLowerCase() || /[0-9]/.test(ch); parts.push([ch.toUpperCase(), big ? size : size * sm]); }
  let w = 0; for (const [ch, s] of parts) { ctx.font = `${wt} ${s}px ${fam}`; w += ctx.measureText(ch).width + sp; } w -= sp;
  if (o.measure) return w;
  let cx = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  for (const [ch, s] of parts) { ctx.font = `${wt} ${s}px ${fam}`; ctx.fillText(ch, cx, y); cx += ctx.measureText(ch).width + sp; }
  return w;
}
function capLayout() {
  const v = STAGE.fmt === '16x9';
  if (PLAN && PLAN.captions && PLAN.captions.mode === 'hindi') // small Devanagari cards in the middle / lower-middle of the picture
    return { lowY: v ? .80 * H : .655 * H, highY: v ? .5 * H : .43 * H, topY: v ? .2 * H : .185 * H, footY: v ? .9 * H : .765 * H, size: v ? 46 : 58, usize: 58, maxW: W - (v ? 520 : 200) * (v ? 1 : U) };
  return { lowY: v ? .865 * H : .78 * H, highY: v ? .17 * H : .16 * H, size: v ? 54 : 66, usize: v ? 64 : 76, maxW: W - (v ? 360 : 150) * (v ? 1 : U) };
}
const CAP_POS = new Map();
// Hindi card placement: the card's text box is tested against the screen box of every puppet part (bodies, legs,
// held props) at five moments of the card. 'low' (lower-middle) when it crosses nothing; else 'top' (free sky above
// the heads, y ~.185H: below the curtain and IG's top bar), else 'foot' (the ground just under the feet, y ~.765H,
// still above the bottom 20% that IG's caption UI covers). Hung pieces (title plate, moons, clouds) count as
// obstacles too. If every band crosses something, the band with the least overlap wins ('high' = middle is last).
let CAPM = null;
function hindiCardBox(card, y, size, Lc) {
  if (!CAPM) CAPM = document.createElement('canvas').getContext('2d');
  CAPM.font = PLAN.captions.font === 'sans' ? `700 ${Math.round(size)}px Deva` : `${Math.round(size)}px DevaSerif`;
  const space = size * .32, lines = [0]; let n = 0;
  for (const w of card.words) { const wd = CAPM.measureText(w.w).width; if (n && lines[lines.length - 1] + space + wd > Lc.maxW) { lines.push(0); n = 0; } lines[lines.length - 1] += (n ? space : 0) + wd; n++; }
  const lh = size * 1.42, half = Math.max(...lines) / 2 + size * .35, y0 = y - (lines.length - 1) * lh / 2;
  return [W / 2 - half, y0 - size * 1.05, W / 2 + half, y0 + (lines.length - 1) * lh + size * .5];
}
function castParts(s, tau) { // puppet parts plus everything hung from the flies (title plate, moons, clouds, strings)
  PARTS = [];
  try {
    renderWorldDry(s, tau, {});
    const mh = layerM(camAt(s, tau), LOOK.parallax.hang);
    for (const pc of s._built.pieces) if (pc.lk === 'hang' && pc.tree) { const pose = { _t: tau }; if (pc.anim) pc.anim(tau, pose); try { drawTree(DRY, pc.tree, mh, pose, 1, null); } catch (e) { } }
  } finally { var parts = PARTS; PARTS = null; }
  return parts;
}
function hindiCardPos(card) {
  const Lc = capLayout(), size = (PLAN.captions.size || Lc.size) * (STAGE.fmt === '16x9' ? 1 : U), shrink = 6 * U;
  const bands = { low: Lc.lowY, top: Lc.topY, foot: Lc.footY, high: Lc.highY }, cost = { low: 0, top: 0, foot: 0, high: 0 };
  const boxes = {}; for (const k in bands) boxes[k] = hindiCardBox(card, bands[k], size, Lc);
  for (let i = 0; i < 5; i++) {
    const t = card.start + (card.end - card.start) * (i + .5) / 5, s = shotAt(t); if (!s || !s._built) continue;
    for (const p of castParts(s, t - s.start)) for (const k in boxes) {
      const b = boxes[k], ox = Math.min(b[2], p[2] - shrink) - Math.max(b[0], p[0] + shrink), oy = Math.min(b[3], p[3] - shrink) - Math.max(b[1], p[1] + shrink);
      if (ox > 0 && oy > 0) cost[k] += ox * oy;
    }
  }
  { const s0 = shotAt(card.start + .01); if (s0 && s0.title && (s0.title.hindi || s0.title.en)) cost.top = Infinity; } // the title plate owns the top band
  for (const k of ['low', 'top', 'foot']) if (cost[k] === 0) return k;
  return ['low', 'top', 'foot', 'high'].reduce((a, b) => cost[b] < cost[a] * .999 ? b : a);
}
function cardPos(card, idx) {
  if (['high', 'low', 'top', 'foot'].includes(card.pos)) return card.pos;
  if (CAP_POS.has(idx)) return CAP_POS.get(idx);
  if (PLAN.captions.mode === 'hindi') { const pos = hindiCardPos(card); CAP_POS.set(idx, pos); return pos; }
  // auto: put the card where no face sits, measured at the card's start, middle and end
  const Lc = capLayout(); let lowHits = 0, highHits = 0;
  for (const t of [card.start + .05, (card.start + card.end) / 2, card.end - .05]) {
    const s = shotAt(t); if (!s || !s._built) continue; const rec = {};
    renderWorldDry(s, t - s.start, rec);
    for (const k in rec) if (k.endsWith('face')) for (const fpos of rec[k]) {
      if (fpos.a < .2) continue; const top = fpos.y - fpos.r, bot = fpos.y + fpos.r;
      if (bot > Lc.lowY - Lc.size * 1.1 && top < Lc.lowY + Lc.size * .5) lowHits++;
      if (bot > Lc.highY - Lc.size * 1.1 && top < Lc.highY + Lc.size * .5) highHits++;
    }
  }
  const pos = PLAN.captions.mode === 'hindi' ? (highHits < lowHits ? 'high' : 'low') : (lowHits > 0 && highHits === 0 ? 'high' : 'low'); CAP_POS.set(idx, pos); return pos;
}
const DRY = { setTransform() { }, drawImage() { }, save() { }, restore() { }, translate() { }, rotate() { }, scale() { }, closePath() { }, ellipse() { }, setLineDash() { }, strokeRect() { }, clearRect() { }, beginPath() { }, rect() { }, clip() { }, moveTo() { }, lineTo() { }, stroke() { }, fillRect() { }, fill() { }, createRadialGradient() { return { addColorStop() { } }; }, createLinearGradient() { return { addColorStop() { } }; }, fillText() { }, strokeText() { }, measureText() { return { width: 0 }; }, quadraticCurveTo() { }, bezierCurveTo() { }, arc() { } };
function renderWorldDry(s, tau, rec) {
  const b = s._built, c = camAt(s, tau);
  for (const lk of [1, 2, 3]) drawActors(DRY, b, lk, layerM(c, LOOK.parallax[lk]), tau, rec);
}
// Hindi cards: Devanagari (Deva font), 2-4 words, one gold ACCENT word (card.words[i].accent), the word being said
// a touch brighter and larger, words still to come dimmed. No danda (the card maker drops it).
function drawCaptionsHindi(ctx, t, card, idx, al) {
  const Lc = capLayout(), pos = cardPos(card, idx), cap = PLAN.captions, size = (cap.size || Lc.size) * (STAGE.fmt === '16x9' ? 1 : U);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.direction = 'ltr'; ctx.textBaseline = 'alphabetic';
  const font = cap.font === 'sans' ? (sz => `700 ${Math.round(sz)}px Deva`) : (sz => `${Math.round(sz)}px DevaSerif`);
  ctx.font = font(size); const words = card.words.map(w => ({ ...w, wd: ctx.measureText(w.w).width }));
  const space = size * .32, lines = [[]]; let lw = 0;
  for (const w of words) { if (lines[lines.length - 1].length && lw + space + w.wd > Lc.maxW) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += (lw ? space : 0) + w.wd; }
  const lh = size * 1.42, y0 = (pos === 'top' ? Lc.topY : pos === 'foot' ? Lc.footY : pos === 'high' ? Lc.highY : Lc.lowY) - (lines.length - 1) * lh / 2;
  const widest = Math.max(...lines.map(ln => ln.reduce((s2, w) => s2 + w.wd, 0) + space * (ln.length - 1)));
  const bandW = Math.min(W * .96, widest + size * 3.2), bandH = lh * lines.length + size * 1.1, cy = y0 + (lines.length - 1) * lh / 2 - size * .32;
  const g = ctx.createRadialGradient(W / 2, cy, 0, W / 2, cy, bandW * .55); g.addColorStop(0, 'rgba(6,4,2,.6)'); g.addColorStop(1, 'rgba(6,4,2,0)');
  ctx.save(); ctx.translate(W / 2, cy); ctx.scale(1, bandH / bandW); ctx.translate(-W / 2, -cy); ctx.globalAlpha = al; ctx.fillStyle = g; ctx.fillRect(W / 2 - bandW, cy - bandW, bandW * 2, bandW * 2); ctx.restore();
  lines.forEach((ln, li) => {
    const tot = ln.reduce((s2, w) => s2 + w.wd, 0) + space * (ln.length - 1), y = y0 + li * lh; let x = W / 2 - tot / 2;
    for (const w of ln) {
      const state = t >= w.end ? 'said' : t >= w.start - .03 ? 'now' : 'next', now = state === 'now';
      const k = now ? 1 + .07 * Math.sin(Math.PI * clamp((t - w.start) / Math.max(.12, w.end - w.start), 0, 1)) : 1;
      const col = w.accent ? '#f2be55' : now ? '#fff8ea' : '#f0e2c2';
      ctx.globalAlpha = al * (state === 'next' ? .42 : 1); ctx.font = font(size * k); ctx.textAlign = 'center';
      const cx = x + w.wd / 2;
      ctx.shadowColor = 'rgba(0,0,0,.95)'; ctx.shadowBlur = 14 * U; ctx.shadowOffsetY = 2 * U; ctx.fillStyle = col; ctx.fillText(w.w, cx, y);
      ctx.shadowBlur = 3 * U; ctx.fillText(w.w, cx, y);
      if (w.accent && state !== 'next') { ctx.shadowColor = 'rgba(242,170,60,.6)'; ctx.shadowBlur = 24 * U; ctx.shadowOffsetY = 0; ctx.fillText(w.w, cx, y); }
      else if (now) { ctx.shadowColor = 'rgba(255,236,200,.45)'; ctx.shadowBlur = 18 * U; ctx.shadowOffsetY = 0; ctx.fillText(w.w, cx, y); }
      ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
      x += w.wd + space;
    }
  });
  ctx.restore();
}
function drawCaptions(ctx, t) {
  const cap = PLAN.captions; if (cap.mode === 'none' || !cap.cards.length) return;
  if (cap.mode === 'hindi') {
    const idx = cap.cards.findIndex(c => t >= c.start - .06 && t < c.end + .12); if (idx < 0) return;
    const card = cap.cards[idx], al = Math.min(clamp((t - card.start + .06) / .12, 0, 1), clamp((card.end + .12 - t) / .12, 0, 1));
    return drawCaptionsHindi(ctx, t, card, idx, al);
  }
  const idx = cap.cards.findIndex(c => t >= c.start - .06 && t < c.end + .12); if (idx < 0) return;
  const card = cap.cards[idx], Lc = capLayout(), pos = cardPos(card, idx);
  const fadeIn = clamp((t - card.start + .06) / .12, 0, 1), fadeOut = clamp((card.end + .12 - t) / .12, 0, 1), al = Math.min(fadeIn, fadeOut);
  const urdu = cap.mode === 'urdu', size = (cap.size || (urdu ? Lc.usize : Lc.size)) * (STAGE.fmt === '16x9' ? 1 : U);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  // measure words
  const words = card.words.map(w => {
    let wd; if (urdu) { ctx.font = `${size}px Nast`; ctx.direction = 'rtl'; wd = ctx.measureText(w.w).width; ctx.direction = 'ltr'; }
    else wd = drawSmallCaps(ctx, w.w, 0, 0, size, { measure: true, font: cap.font });
    return { ...w, wd };
  });
  const space = size * (urdu ? .34 : .3), lines = [[]]; let lw = 0;
  for (const w of words) { if (lines[lines.length - 1].length && lw + space + w.wd > Lc.maxW) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += (lw ? space : 0) + w.wd; }
  const lh = size * (urdu ? 1.55 : 1.12), y0 = (pos === 'high' ? Lc.highY : Lc.lowY) - (lines.length - 1) * lh / 2 + (urdu ? size * .1 : 0);
  // soft dark band behind the words
  const bandW = Math.min(W * .95, Lc.maxW * 1.05), bandH = lh * lines.length + size * 1.2, cy = y0 + (lines.length - 1) * lh / 2 - size * .3;
  const g = ctx.createRadialGradient(W / 2, cy, 0, W / 2, cy, bandW * .55); g.addColorStop(0, 'rgba(6,4,2,.55)'); g.addColorStop(1, 'rgba(6,4,2,0)');
  ctx.save(); ctx.translate(W / 2, cy); ctx.scale(1, bandH / bandW); ctx.translate(-W / 2, -cy); ctx.globalAlpha = al; ctx.fillStyle = g; ctx.fillRect(W / 2 - bandW, cy - bandW, bandW * 2, bandW * 2); ctx.restore();
  lines.forEach((ln, li) => {
    const tot = ln.reduce((s, w) => s + w.wd, 0) + space * (ln.length - 1), y = y0 + li * lh;
    let x = urdu ? W / 2 + tot / 2 : W / 2 - tot / 2;
    for (const w of ln) {
      const state = t >= w.end ? 'said' : t >= w.start ? 'now' : 'next';
      const col = state === 'now' ? '#f2be55' : '#f3e4c0';
      ctx.globalAlpha = al * (state === 'next' ? .4 : 1);
      ctx.shadowColor = 'rgba(0,0,0,.95)'; ctx.shadowBlur = 16 * U; ctx.shadowOffsetY = 2 * U; ctx.fillStyle = col;
      const draw = () => { if (urdu) { ctx.font = `${size}px Nast`; ctx.direction = 'rtl'; ctx.textAlign = 'right'; ctx.fillText(w.w, x, y); ctx.direction = 'ltr'; } else drawSmallCaps(ctx, w.w, x, y, size, { font: cap.font }); };
      draw(); ctx.shadowBlur = 4 * U; draw();
      if (state === 'now') { ctx.shadowColor = 'rgba(242,170,60,.55)'; ctx.shadowBlur = 26 * U; ctx.shadowOffsetY = 0; draw(); }
      ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
      x += urdu ? -(w.wd + space) : (w.wd + space);
    }
  });
  ctx.restore();
}

// ---------- theatre frame: valance, curtains, CTA ----------
async function bakeFrameArt() {
  const n = Math.max(7, Math.round(W / 160)), w = (W + 80) / n; let d = `M-40,0 L${W + 40},0 L${W + 40},${70 * U}`;
  for (let i = n; i > 0; i--) { const x0 = -40 + i * w, x1 = x0 - w; d += ` Q${r1(x0 - w / 2)},${r1(150 * U)} ${r1(x1)},${r1(70 * U)}`; } d += ' Z';
  let fold = ''; for (let i = 0; i < W / 40 + 2; i++) { const x = -20 + i * 42; fold += `<path d="M${x},0 C${x + 8},${40 * U} ${x + 6},${80 * U} ${x + 10},${130 * U}" stroke="#2c0c09" stroke-width="7" opacity=".55" fill="none"/>`; }
  let tas = ''; for (let i = 0; i <= n; i++) { const x = -40 + i * w; tas += `<path d="M${r1(x)},${r1(70 * U)} L${r1(x - 8)},${r1(104 * U)} L${r1(x + 8)},${r1(104 * U)} Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.5"/><circle cx="${r1(x)}" cy="${r1(72 * U)}" r="8" fill="url(#pinG)" stroke="#3b2608" stroke-width="1.5"/>`; }
  VALANCE = await bakeTree([A(`<g filter="url(#sfx)">${piece(d, '#4a1712', { card: false, sho: .6, trim: C.gold, tw: 10, dots: C.goldL, extra: fold })}${tas}</g>`)], 1, 40);
  // curtain half (left), drawn as a heavy red drape with folds, gold hem; mirrored for the right
  const cw = W * .56, ch = H * 1.02; let folds = '';
  for (let i = 0; i < 9; i++) { const x = i * cw / 9; folds += `<path d="M${r1(x)},0 C${r1(x + 14)},${r1(ch * .4)} ${r1(x - 10)},${r1(ch * .7)} ${r1(x + 6)},${r1(ch)}" stroke="#2a0806" stroke-width="${r1(cw / 22)}" opacity=".55" fill="none"/><path d="M${r1(x + cw / 18)},0 C${r1(x + cw / 18 + 10)},${r1(ch * .4)} ${r1(x + cw / 18 - 8)},${r1(ch * .7)} ${r1(x + cw / 18 + 4)},${r1(ch)}" stroke="#c0473a" stroke-width="${r1(cw / 60)}" opacity=".35" fill="none"/>`; }
  const cd = `M0,0 L${r1(cw)},0 L${r1(cw)},${r1(ch * .96)} C${r1(cw * .7)},${r1(ch)} ${r1(cw * .3)},${r1(ch * .98)} 0,${r1(ch)} Z`;
  CURTAIN = await bakeTree([A(piece(cd, '#7a1d18', { card: false, sh: false, trim: C.gold, tw: 18, dots: C.goldL, extra: folds + `<path d="M0,${r1(ch * .9)} C${r1(cw * .3)},${r1(ch * .93)} ${r1(cw * .7)},${r1(ch * .9)} ${r1(cw)},${r1(ch * .88)}" stroke="url(#goldV)" stroke-width="10" fill="none"/>` }))], 1, 10);
}
function drawValance(ctx) { drawTree(ctx, VALANCE, [1, 0, 0, 1, 0, 0], {}, 1, null); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; }
function drawCurtains(ctx, closed) { // closed: 0 open .. 1 shut
  if (closed <= 0) return; const cw = W * .56, off = (1 - closed) * (cw + 40);
  const sway = Math.sin(closed * Math.PI) * 2;
  drawTree(ctx, CURTAIN, [1, 0, sway * .002, 1, -off - (cw - W / 2) * 1, 0], {}, 1, null);
  drawTree(ctx, CURTAIN, [-1, 0, -sway * .002, 1, W + off + (cw - W / 2), 0], {}, 1, null);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
}
function drawCTA(ctx, u, text, sub) {
  if (u <= 0 || !text) return; const e = easeBack(clamp(u, 0, 1)), y = H * .44 - (1 - e) * H * .5, x = W / 2, w = Math.min(W * .78, 640 * Math.max(U, .9)), h = 230 * Math.max(U, .9);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.strokeStyle = 'rgba(232,212,166,.6)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x - w * .36, 0); ctx.lineTo(x - w * .36, y - h / 2); ctx.moveTo(x + w * .36, 0); ctx.lineTo(x + w * .36, y - h / 2); ctx.stroke();
  ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 12;
  ctx.fillStyle = '#161a24'; roundRect(ctx, x - w / 2, y - h / 2, w, h, 26); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.strokeStyle = '#e8d6aa'; ctx.lineWidth = 7; roundRect(ctx, x - w / 2, y - h / 2, w, h, 26); ctx.stroke();
  const g = ctx.createLinearGradient(0, y - h / 2, 0, y + h / 2); g.addColorStop(0, '#f1cd7c'); g.addColorStop(.55, '#c88f34'); g.addColorStop(1, '#8d5d1f');
  ctx.strokeStyle = g; ctx.lineWidth = 3; roundRect(ctx, x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32, 16); ctx.stroke();
  ctx.fillStyle = '#eadbb7'; if (sub) drawSmallCaps(ctx, sub, x, y - h * .14, 30 * Math.max(U, .9), { align: 'center', spacing: 3 });
  ctx.fillStyle = g; drawSmallCaps(ctx, text, x, y + h * (sub ? .2 : .1), 64 * Math.max(U, .9), { align: 'center', spacing: 2 });
  ctx.fillStyle = '#d8a443'; for (const dx of [-1, 1]) { ctx.beginPath(); const px = x + dx * (w / 2 - 40); ctx.moveTo(px, y - 8); ctx.lineTo(px + 8, y); ctx.lineTo(px, y + 8); ctx.lineTo(px - 8, y); ctx.fill(); }
  ctx.restore();
}
function roundRect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

// ---------- timeline ----------
function shotAt(t) { let s = SHOTS[0]; for (const x of SHOTS) if (t >= x.start) s = x; return s; }
function shotIndexAt(t) { let i = 0; SHOTS.forEach((x, k) => { if (t >= x.start) i = k; }); return i; }
function endTimes() { const e = PLAN.end; if (!e || e.type === 'none') return null; const at = e.at != null ? +e.at : PLAN.duration - LOOK.curtainClose - LOOK.ctaHold; return { at, shut: at + LOOK.curtainClose }; }
function renderFrame(f) {
  const t0 = performance.now(), fps = PLAN.fps, t = f / fps;
  const i = shotIndexAt(t), s = SHOTS[i], tau = t - s.start, prev = SHOTS[i - 1];
  const tr = s.transition_in || (i === 0 ? 'curtain_open' : 'cut');
  if (!['cut', 'dissolve', 'slit', 'curtain_open'].includes(tr)) warn(`transition_in "${tr}" unknown; using cut`);
  const ctx = CTX;
  if (tr === 'dissolve' && prev && tau < LOOK.dissolveF / fps) {
    const p = tau / (LOOK.dissolveF / fps); renderWorld(ctx, s, tau, null);
    const A2 = BUF.A, ax = A2.getContext('2d'); renderWorld(ax, prev, t - prev.start, null);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 - sineIO(p); ctx.drawImage(A2, 0, 0); ctx.globalAlpha = 1;
  } else if (tr === 'slit' && prev && tau < LOOK.slitF / fps) {
    const p = tau / (LOOK.slitF / fps); renderWorld(ctx, prev, t - prev.start, null);
    const B = BUF.B, bx = B.getContext('2d'); renderWorld(bx, s, tau, null);
    const half = easeIO(p) * (W / 2 + 40), cx = W / 2;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.rect(cx - half, 0, half * 2, H); ctx.clip(); ctx.drawImage(B, 0, 0); ctx.restore();
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'screen'; const a = Math.sin(Math.PI * Math.min(1, p * 1.2));
    for (const ex of [cx - half, cx + half]) { const g = ctx.createLinearGradient(ex - 60 * U, 0, ex + 60 * U, 0); g.addColorStop(0, 'rgba(255,214,140,0)'); g.addColorStop(.5, `rgba(255,226,170,${.85 * a})`); g.addColorStop(1, 'rgba(255,214,140,0)'); ctx.fillStyle = g; ctx.fillRect(ex - 60 * U, 0, 120 * U, H); }
    ctx.restore();
  } else renderWorld(ctx, s, tau, null);
  drawValance(ctx);
  post(ctx, t, f, s._built.sky);
  drawCaptions(ctx, t);
  // curtains
  let closed = 0;
  if (tr === 'curtain_open') { const p = (tau - .15) / LOOK.curtainOpen; closed = Math.max(closed, 1 - easeIO(p)); }
  const et = endTimes(); let ctaU = 0;
  if (et) { if (t >= et.at) closed = Math.max(closed, easeOut((t - et.at) / LOOK.curtainClose)); if (t >= et.shut - .2) ctaU = (t - et.shut + .2) / .7; }
  if (closed > 0) { drawCurtains(ctx, closed); if (closed > .02) { ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .14; ctx.drawImage(GRAIN[(f + 3) % GRAIN.length], 0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; } }
  if (ctaU > 0) drawCTA(ctx, ctaU, PLAN.end.cta, PLAN.end.cta_line);
  const ms = performance.now() - t0; PS.stats.frames++; PS.stats.ms += ms; return ms;
}

// ---------- public API ----------
PS.ready = (async function init() {
  await Promise.all([document.fonts.load('700 66px Corm'), document.fonts.load('900 40px Cinz'), document.fonts.load('80px Nast', 'جہلم یہ'), document.fonts.load('700 80px Deva', 'लंका'), document.fonts.load('80px DevaSerif', 'लक्ष्मण संजीवनी'), document.fonts.load('80px Yatra', 'संजीवनी')]);
  PS.fontsOK = { Deva: document.fonts.check('700 80px Deva', 'लंका'), DevaSerif: document.fonts.check('80px DevaSerif', 'लक्ष्मण'), Yatra: document.fonts.check('80px Yatra', 'संजीवनी'), Nast: document.fonts.check('80px Nast', 'جہلم') };
  initDefs();
  return true;
})();
PS.load = async function (plan, size) {
  await PS.ready;
  PLAN = normalizePlan(plan, size);
  SHOTS = PLAN.shots; CAP_POS.clear(); BAKES.clear();
  setupCanvases(); await bakeFrameArt();
  return { fps: PLAN.fps, duration: PLAN.duration, frames: PLAN.frames, W, H, fmt: STAGE.fmt, shots: SHOTS.map(s => ({ id: s.id, start: s.start, end: s.end, label: s.label })), warnings: PS.warnings, fonts: PS.fontsOK };
};
PS.prepare = async function (f0, f1) {
  const t0 = performance.now(), a = f0 / PLAN.fps, b = f1 / PLAN.fps;
  for (let i = 0; i < SHOTS.length; i++) { const s = SHOTS[i], nx = SHOTS[i + 1]; const sEnd = nx ? nx.start + LOOK.slitF / PLAN.fps : PLAN.duration; if (sEnd >= a - .01 && s.start <= b + .01) await buildShot(s); }
  // caption auto positions need every shot a card touches
  for (const c of PLAN.captions.cards) if (c.end >= a && c.start <= b) for (const t of [c.start, c.end, ...[0, 1, 2, 3, 4].map(i => c.start + (c.end - c.start) * (i + .5) / 5)]) { const s = shotAt(t); if (s) await buildShot(s); } // every shot the card placement samples
  return { ms: performance.now() - t0, bake: BAKE_STATS };
};
PS.frame = f => renderFrame(f);
PS.shotMid = i => { const s = SHOTS[i]; const t = s.start + Math.min((s.end - s.start) * .62, (s.end - s.start) - .2); return Math.round(t * PLAN.fps); };
// a representative storyboard frame for shot i: near 62% of the shot, but never while a puppet is mid-turn,
// mid-entrance or faded out
PS.goodFrame = async i => {
  const s = SHOTS[i], d = s.end - s.start; await buildShot(s); const b = s._built;
  if (s.board != null && +s.board >= 0) return Math.min(PLAN.frames - 1, Math.round((s.start + Math.min(+s.board, d - .05)) * PLAN.fps)); // plan-chosen frame
  let best = null, bestScore = -1;
  for (const fr of [.62, .52, .72, .42, .82, .34, .9]) {
    const tau = Math.min(d * fr, d - .2); let score = 1;
    for (const a of b.actors) { const st = actorState(a, tau); score = Math.min(score, Math.abs(clamp(st.ch.flip, -1, 1)), clamp(st.ch.alpha, 0, 1), Math.abs(st.ch.dy) < 60 ? 1 : .5); }
    if (score > bestScore + .02) { bestScore = score; best = tau; } if (score > .97) break;
  }
  return Math.min(PLAN.frames - 1, Math.round((s.start + best) * PLAN.fps));
};
PS.canvas = () => CV;
// render [f0, f1) and POST each frame as a JPEG to url (the node renderer pipes them to ffmpeg)
PS.run = async function (f0, f1, url, quality = .94) {
  await PS.prepare(f0, f1);
  let renderMs = 0, encMs = 0, chain = Promise.resolve(), inflight = 0; const t0 = performance.now();
  for (let f = f0; f < f1; f++) {
    renderMs += renderFrame(f);
    const te = performance.now();
    const blob = await CV.convertToBlob({ type: 'image/jpeg', quality });
    encMs += performance.now() - te;
    inflight++; chain = chain.then(() => fetch(url + '&f=' + f, { method: 'POST', body: blob })).then(r => { inflight--; if (!r.ok) throw new Error('post failed ' + r.status); });
    if (inflight > 4) await chain;
  }
  await chain;
  return { frames: f1 - f0, renderMs, encMs, snapMs: 0, wallMs: performance.now() - t0, warnings: PS.warnings };
};
PS.still = async function (f, type = 'image/png', q) { await PS.prepare(f, f + 1); renderFrame(f); const b = await CV.convertToBlob({ type, quality: q }); return await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(b); }); };
PS.sheet = async function (frames, cols, thumbW, labels, type = 'image/jpeg') {
  // labels: "id  12.3s" (small, left) or "id|Name" (a centred small-caps name plate, for line-ups)
  const named = labels.some(l => String(l).includes('|'));
  const th = Math.round(thumbW * H / W), rows = Math.ceil(frames.length / cols), pad = named ? 16 : 10, lab = named ? Math.round(thumbW * .16) : 30;
  const sh = mk(cols * (thumbW + pad) + pad, rows * (th + lab + pad) + pad), sx = sh.getContext('2d'); sx.fillStyle = '#141008'; sx.fillRect(0, 0, sh.width, sh.height);
  for (let k = 0; k < frames.length; k++) {
    await PS.prepare(frames[k], frames[k] + 1); renderFrame(frames[k]);
    const cx = pad + (k % cols) * (thumbW + pad), cy = pad + Math.floor(k / cols) * (th + lab + pad);
    sx.drawImage(CV, cx, cy, thumbW, th);
    const L = String(labels[k] || '');
    if (L.includes('|')) { const name = L.split('|')[1]; sx.fillStyle = '#eadbb7'; drawSmallCaps(sx, name, cx + thumbW / 2, cy + th + lab * .68, Math.round(lab * .5), { align: 'center', spacing: 1.5 }); sx.fillStyle = '#b8964f'; sx.fillRect(cx + thumbW * .3, cy + th + lab * .86, thumbW * .4, 2); }
    else { sx.fillStyle = '#eadbb7'; sx.font = '600 18px Corm'; sx.fillText(L, cx + 4, cy + th + 21); }
  }
  const blob = await sh.convertToBlob(type === 'image/png' ? { type } : { type, quality: .9 });
  return await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(blob); });
};
