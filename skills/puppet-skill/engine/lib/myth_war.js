// puppet-stage MYTHOLOGY PACK, part 3: the Lanka war and the Sanjeevani episode.
// Loads after lib/myth.js and lib/myth_sets.js. Like the other pack files it only ADDS entries (PERSON_TYPES,
// CLOTH, SKIES, PROPS, PROP_ALIAS) and wraps headwear / headTree / heldArt / torsoArt / personRest / personOpts
// / faceExtra, falling through to the previous version for everything else.
//   cast:   ram_exile, lakshman_exile (jata top-knot, bark-cloth dhoti, bow + quiver, no crown), sushena (old vaidya
//           with a herb pouch), meghnad (rakshasa prince with the shakti spear)
//   poses:  opts.pose 'lie' (on the back, calm) and 'sitg' (seated on the ground); actions sit_up, open_eyes,
//           close_eyes (opts.eyes 'open' | 'closed' gives a calm face live eyelids), throw (strike + let go);
//           opts.tailPose 'low' (tail down and back, for silhouettes)
//   skies:  dawn, predawn, moonlit
//   sets:   himalaya, dronagiri (glowing-herb slope), herbs, herb (one sprig), foreground (fills the bottom of the
//           frame and replaces the stage lip), shakti_bolt (a glowing javelin with a light trail), sunrise, big_moon,
//           birds (small far birds), shadow_ground (silhouette-shot ground with a backlit grass rim)
'use strict';

// ---------- palette ----------
Object.assign(CLOTH, { valkala: ['#7a5434', '#c49a62', '#4e321c'], valkala2: ['#6a5a38', '#bfa66c', '#463a22'], vaidya: ['#c9a46a', '#8a3127', '#9a7a48'] });
Object.assign(SKIES, {
  // first light: warm rose overhead melting into saffron at the horizon; the backlight sits low
  dawn: { top: '#3a1a2a', mid: '#8a3f48', hor: '#f0a050', bot: '#1a0f0a', glow: '#ffcf86', ga: .86, gr: .6, gy: .6, stars: 0, haze: '#4a2a22' },
  // the last of the night: plum blue with a rose line where the sun will come up
  predawn: { top: '#0a0c1e', mid: '#2a2442', hor: '#a85a6a', bot: '#09080c', glow: '#f0a070', ga: .5, gr: .5, gy: .64, stars: 40, haze: '#221c2c', cool: true },
  // a bright moonlit night for the Himalaya and the flight
  moonlit: { top: '#050918', mid: '#0f1a36', hor: '#2c3a5c', bot: '#07070c', glow: '#b4c4e4', ga: .38, gr: .52, stars: 150, haze: '#161c2e', cool: true },
});
Object.assign(SKY_ALIAS, { sunrise: 'dawn', first_light: 'dawn', before_dawn: 'predawn', moonlight: 'moonlit', moon: 'moonlit' });

// ---------- the cast ----------
const WAR_TYPES = {
  ram_exile: { ...MYTH_TYPES.ram, headwear: 'jata', dhotiColor: 'valkala', border: 'saffron', sashColor: 'saffron', jewel: false, mala: true, label: 'Ram (exile)' },
  lakshman_exile: { ...MYTH_TYPES.lakshman, headwear: 'jata', dhotiColor: 'valkala2', border: 'teal', sashColor: 'teal', jewel: false, mala: true, label: 'Lakshman (exile)' },
  sushena: { costume: 'robe', headwear: 'none', beard: 'full', beardColor: 'white', held: 'herb_pouch', pattern: 'plain', color: 'vaidya', skin: 'medium', shawl: true, stoop: 8, old: true, tilakV: true, scale: .95, label: 'Sushena (vaidya)' },
  meghnad: { costume: 'dark_armor', color: 'oxblood', pattern: 'scale', headwear: 'ravan_crown', crownH: .62, beard: 'none', held: 'shakti', skin: 'ravan', face: 'ravan', hair: '#120c0a', jewel: true, scale: 1.0, label: 'Meghnad' },
};
Object.assign(PERSON_TYPES, WAR_TYPES);
Object.assign(MYTH_TYPES, WAR_TYPES);
Object.assign(PERSON_ALIAS, { ram_vanvas: 'ram_exile', rama_exile: 'ram_exile', lakshman_vanvas: 'lakshman_exile', laxman_exile: 'lakshman_exile', sushen: 'sushena', vaidya: 'sushena', meghnath: 'meghnad', indrajit: 'meghnad', indrajeet: 'meghnad' });

// ---------- jata: matted hair gathered in a tall top-knot, tied with a cord of rudraksha beads ----------
function jataArt(c) {
  const lt = shade(c, .28);
  const capD = 'M-30,-48 C-40,-80 -30,-110 0,-116 C24,-120 42,-106 44,-90 C32,-98 16,-98 6,-94 C-2,-86 -6,-72 -12,-56 C-16,-48 -24,-44 -30,-48 Z';
  const knot = 'M-24,-104 C-30,-128 -24,-156 -8,-170 C2,-180 16,-178 22,-166 C34,-146 32,-124 24,-106 C10,-112 -10,-112 -24,-104 Z';
  const coils = '<path d="M-20,-118 C-6,-126 10,-126 26,-118 M-18,-134 C-6,-142 10,-142 24,-134 M-12,-150 C-2,-158 10,-158 18,-150 M-4,-164 C2,-169 10,-169 14,-164" fill="none" stroke="' + lt + '" stroke-width="2.2" stroke-linecap="round" opacity=".85"/>';
  let beads = ''; for (let i = 0; i < 7; i++) { const x = -20 + i * 7.2, y = -110 + Math.abs(i - 3) * 1.2; beads += `<circle cx="${r1(x)}" cy="${r1(y)}" r="3.1" fill="#5a2e18" stroke="#24120a" stroke-width="1"/>`; }
  return piece(capD, c, { cw: 4, sh: false }) + piece(knot, c, { cw: 4, extra: coils }) + beads;
}
const _hwWar = headwear;
headwear = function (p, o, hairC) { if (o.headwear === 'jata') return [A(jataArt(o.hair || '#1c1410'))]; return _hwWar(p, o, hairC); };

// ---------- live eyelids for the calm face (opts.eyes 'open' | 'closed') ----------
function closedEye(x, y, s = 1) { // a lowered lotus lid: one calm curve, short lashes, the same brow as the open eye
  return `<path d="M${r1(x - 11 * s)},${r1(y)} C${r1(x - 5 * s)},${r1(y + 4.6 * s)} ${r1(x + 5 * s)},${r1(y + 4.4 * s)} ${r1(x + 11 * s)},${r1(y - .6 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.8 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - 6 * s)},${r1(y + 3 * s)} l-1.5,4 M${r1(x)},${r1(y + 3.6 * s)} l0,4.2 M${r1(x + 6 * s)},${r1(y + 2.8 * s)} l1.5,4" stroke="#120c08" stroke-width="1.6" stroke-linecap="round"/>` +
    `<path d="M${r1(x - 11 * s)},${r1(y)} L${r1(x - 17 * s)},${r1(y - 2 * s)}" stroke="#120c08" stroke-width="${r1(2 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - 12 * s)},${r1(y - 8 * s)} Q${r1(x)},${r1(y - 14 * s)} ${r1(x + 12 * s)},${r1(y - 8.5 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.4 * s)}" stroke-linecap="round"/>`;
}
const _faceExtraWar = faceExtra;
faceExtra = function (o) { // with live eyes the face card carries no eye: the two eye states sit on their own joints
  if (o.face === 'calm' && o.eyes && !o.female) return LIPS_M + (o.tilak ? TILAK : '');
  return _faceExtraWar(o);
};
const _headTreeWar = headTree;
headTree = function (p, o) {
  const kids = _headTreeWar(p, o);
  if (o.face === 'calm' && o.eyes && !o.female) kids.splice(kids.length - 1, 0, J(p + 'eyeO', 30, -74, 0, [A(calmEye(30, -74, 1))]), J(p + 'eyeC', 30, -74, 0, [A(closedEye(30, -74, 1))]));
  if (o.tilakV) kids.splice(kids.length - 1, 0, A('<path d="M33,-96 L34,-86 M38,-96 L37,-86" stroke="#f1e6cb" stroke-width="2.4" stroke-linecap="round"/><circle cx="35.5" cy="-90" r="2.2" fill="#b3261e"/>'));
  return kids;
};

// ---------- garments: rudraksha mala + sacred thread over a bare chest (no gold for the exile years) ----------
const _torsoWar = torsoArt;
torsoArt = function (o) {
  let s = _torsoWar(o);
  if (o.costume === 'dhoti' && o.mala) {
    let beads = ''; const n = 15;
    for (let i = 0; i <= n; i++) { const u = i / n, x = (1 - u) * (1 - u) * -24 + 2 * (1 - u) * u * 10 + u * u * 40, y = (1 - u) * (1 - u) * -156 + 2 * (1 - u) * u * -66 + u * u * -154; beads += `<circle cx="${r1(x)}" cy="${r1(y)}" r="3.4" fill="#5a2e18" stroke="#24120a" stroke-width="1"/>`; }
    s += beads + '<path d="M8,-90 L12,-80" stroke="#5a2e18" stroke-width="3"/><circle cx="12" cy="-77" r="4.2" fill="#6a3a1e" stroke="#24120a" stroke-width="1"/>' +
      (o.tilak ? '<path d="M-30,-162 C-6,-110 18,-60 38,-8" fill="none" stroke="#f1e6cb" stroke-width="2" opacity=".9"/>' : '');
  }
  return s;
};

// ---------- held items ----------
function herbPouchArt() { // a cloth bundle on a short cord, leaves and a root peeping out of the knot
  const bag = 'M-30,44 C-40,72 -34,104 -6,112 C14,118 34,108 36,84 C38,64 28,46 18,38 C8,44 -16,44 -30,44 Z';
  return `<path d="M0,0 C-2,12 2,24 0,36" stroke="#5a3a20" stroke-width="3.2" fill="none"/>` +
    piece('M-12,30 L-24,6 L-6,18 L0,-2 L8,18 L24,8 L14,32 Z', '#5f7a3a', { cw: 3, sh: false, extra: '<path d="M0,0 L2,28 M-20,8 L-6,28 M22,10 L10,30" stroke="#33461e" stroke-width="1.4"/>' }) +
    piece(bag, '#b8894a', { cw: 4, extra: '<path d="M-22,58 C-8,64 12,64 28,56 M-26,80 C-6,88 16,86 32,80" fill="none" stroke="#7a5426" stroke-width="2"/><path d="M-30,44 C-16,50 8,50 18,38" fill="none" stroke="#8a3127" stroke-width="4"/>' }) +
    piece('M-8,36 C-14,30 -10,24 -2,26 C6,22 12,30 6,36 Z', '#8a3127', { cw: 3, sh: false });
}
function shaktiArt() { // Meghnad's shakti: a dark shaft, a gold flame-blade, a red jewel; glows faintly
  return piece('M-5,-250 L5,-250 L5,150 L-5,150 Z', '#2a1a10', { cw: 4, extra: '<path d="M-5,-200 H5 M-5,-150 H5 M-5,100 H5" stroke="#d8a443" stroke-width="4"/>' }) +
    piece('M0,-372 C10,-340 24,-310 20,-284 C18,-268 10,-258 6,-250 L-6,-250 C-10,-258 -18,-268 -20,-284 C-24,-310 -10,-340 0,-372 Z', 'url(#goldV)', { cw: 5, card: '#ffe9b0', extra: '<path d="M0,-360 C4,-330 6,-290 0,-256" stroke="#8a5f1f" stroke-width="2" fill="none"/><circle cx="0" cy="-286" r="6" fill="#b3261e" stroke="#3b2608" stroke-width="1.2"/>' }) +
    piece('M-16,-252 L16,-252 L12,-240 L-12,-240 Z', 'url(#goldV)', { cw: 3 });
}
const SHAKTI_GLOW = Lv((ctx, pose) => { const t = pose._t || 0, k = .75 + .25 * Math.sin(t * 6.3); const g = ctx.createRadialGradient(0, -310, 0, 0, -310, 90); g.addColorStop(0, `rgba(255,214,120,${.55 * k})`); g.addColorStop(1, 'rgba(255,170,60,0)'); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(-90, -400, 180, 180); ctx.globalCompositeOperation = op; });
function herbSprigArt(s = 1) { // one Sanjeevani plant: a stem, paired leaves and a bud (the same plant everywhere: they all look alike)
  const L = (x, y, a, l) => { const r = a * Math.PI / 180, c = Math.cos(r), sn = Math.sin(r), px = (u, v) => `${r1(x + (u * c - v * sn) * s)},${r1(y + (u * sn + v * c) * s)}`; return `M${px(0, 0)} C${px(l * .3, -l * .3)} ${px(l * .8, -l * .22)} ${px(l, 0)} C${px(l * .8, l * .2)} ${px(l * .3, l * .26)} ${px(0, 0)} Z`; };
  let leaves = '';
  for (const [y, a, l] of [[-20, -150, 34], [-20, -30, 34], [-46, -140, 28], [-46, -40, 28], [-68, -130, 22], [-68, -50, 22]]) leaves += L(0, y, a, l) + ' ';
  return `<path d="M0,0 C${r1(-2 * s)},${r1(-30 * s)} ${r1(2 * s)},${r1(-60 * s)} 0,${r1(-86 * s)}" stroke="#2f4a22" stroke-width="${r1(4 * s)}" fill="none"/>` +
    piece(leaves, '#7fae4a', { cw: 3, sh: false, ew: 1.6, extra: `<path d="${leaves}" fill="none" stroke="#cfe89a" stroke-width="1.2" opacity=".6"/>` }) +
    piece(`M0,${r1(-86 * s)} C${r1(-9 * s)},${r1(-96 * s)} ${r1(-6 * s)},${r1(-112 * s)} 0,${r1(-116 * s)} C${r1(6 * s)},${r1(-112 * s)} ${r1(9 * s)},${r1(-96 * s)} 0,${r1(-86 * s)} Z`, '#ffe48a', { cw: 3, sh: false, ew: 1.6, card: '#fff4c4' });
}
const _heldWar = heldArt;
heldArt = function (kind, o, p = '') {
  if (kind === 'herb_pouch') return T(0, 100, [A(herbPouchArt())]);
  if (kind === 'shakti') return T(0, 100, [SHAKTI_GLOW, A(shaktiArt())]);
  if (kind === 'herb') return T(0, 100, [T(0, 0, [A(herbSprigArt(1))], 1, -1)]);
  return _heldWar(kind, o, p);
};

// ---------- poses on the ground ----------
// The root of a lying or seated person turns about the HIP (opts.hipPivot), so 'sit_up' only swings the torso up
// while the legs stay flat on the ground. initRot / initDy place the body on the floor line (actor units).
const LIE_DY = 184, SITG_DY = 188, SITUP_DY = 206;
const _optsWar = personOpts;
personOpts = function (type, opts = {}) {
  const o = _optsWar(type, opts);
  if (o.pose === 'lie') { o.hipPivot = true; o.initRot = opts.lieAngle ?? -90; o.initDy = opts.lieDy ?? LIE_DY; o.quiver = false; if (!opts.held) o.held = 'none'; }
  if (o.pose === 'sitg' || o.pose === 'sit_ground') { o.pose = 'sitg'; o.hipPivot = true; o.initDy = opts.sitDy ?? SITG_DY; if (!opts.held) o.held = 'none'; }
  if (o.held === 'herb_pouch') { o.heldWorld = true; o.heldWorldAngle = 0; }
  return o;
};
const _restWar = personRest;
personRest = function (p, o, mode = 'stand') {
  const P = _restWar(p, o, mode), set = (k, v) => { P[p + k] = v; };
  if (o.pose === 'lie') { set('fth', 0); set('fsh', 3); set('bth', 2); set('bsh', 3); set('torso', 0); set('head', -4); set('fua', 6); set('ffa', -8); set('bua', 10); set('bfa', -6); set('skirt', 1); }
  if (o.pose === 'sitg') { set('fth', -86); set('fsh', 172); set('bth', -80); set('bsh', 174); set('torso', 6); set('head', 10); set('fua', -34); set('ffa', -44); set('bua', 12); set('bfa', -50); set('skirt', .3); }
  if (o.eyes) set('eyes', o.eyes === 'closed' ? 0 : 1);
  if (o.held === 'herb_pouch' && mode === 'stand' && !o.pose) { set('fua', -16); set('ffa', -42); }
  if (o.held === 'shakti' && mode === 'stand') { set('fua', -18); set('ffa', -36); set('held', 30); }
  // opts.tailPose 'low': the tail sweeps down and back, tip curling up, instead of over the head. In a silhouette
  // the high curl merges with the head outline and reads as a hand on the head.
  if (o.tail && o.tailPose === 'low') [-122, 10, 14, 18, 16, 14].forEach((a, i) => set('tl' + (i + 1), a));
  return P;
};
// eyelids follow the numeric 'eyes' channel (0 shut .. 1 open); a thrown item vanishes from the hand
(window.PS_HOOKS = window.PS_HOOKS || { idle: [] }).idle.push((a, P, tau) => {
  const o = a.po, rp = 'r.'; if (!o) return;
  if (o.eyes) { const v = clamp(+(P[rp + 'eyes'] ?? 1), 0, 1); P[rp + 'eyeO'] = { a: 0, o: v, sy: .35 + .65 * v }; P[rp + 'eyeC'] = { a: 0, o: 1 - v }; }
});

// ---------- sets ----------
// moonlit Himalaya: a range of snow peaks, cold blue rock, moonlight on the snow (static, back layer)
PROPS.himalaya = (o, S, P, rnd) => {
  const y = Y(o, .58), s = SC(o), night = o.night ?? true, rock = night ? ['#1c2333', '#232c40', '#2c364c'] : ['#5a5a58', '#6a6a66', '#7a7872'], snow = night ? '#c9d4ea' : '#f1ece0';
  let a = '';
  for (let k = 0; k < 3; k++) {
    let x = STAGE.xl - 80, d = `M${r1(x)},${r1(H * 1.1)} L${r1(x)},${r1(y + k * 70 * U)}`, peaks = [];
    while (x < STAGE.xr + 80) {
      const w = (150 + rnd() * 170) * s, h = (k === 0 ? 420 : k === 1 ? 300 : 200) * s * (.7 + rnd() * .5), px = x + w * (.4 + rnd() * .2), yb = y + k * 70 * U;
      d += ` L${r1(px - w * .12)},${r1(yb - h * .7)} L${r1(px)},${r1(yb - h)} L${r1(px + w * .14)},${r1(yb - h * .74)} L${r1(x + w)},${r1(yb - rnd() * 40 * s)}`; peaks.push([px, yb - h, w, h]); x += w;
    }
    d += ` L${r1(x)},${r1(H * 1.1)} Z`;
    let caps = '';
    for (const [px, py, w, h] of peaks) caps += `<path d="M${r1(px - w * .1)},${r1(py + h * .26)} L${r1(px)},${r1(py)} L${r1(px + w * .11)},${r1(py + h * .24)} L${r1(px + w * .05)},${r1(py + h * .2)} L${r1(px + w * .02)},${r1(py + h * .3)} L${r1(px - w * .04)},${r1(py + h * .2)} Z" fill="${snow}" opacity="${.9 - k * .2}"/><path d="M${r1(px)},${r1(py)} L${r1(px + w * .18)},${r1(py + h * .5)}" stroke="#0a0e18" stroke-width="2" opacity=".45"/>`;
    a += piece(d, rock[k], { card: night ? '#56607a' : '#9c9478', cw: 5, sh: k > 0, to: .8, extra: caps });
  }
  return { layer: 0, static: true, nodes: [A(fx(a))] };
};
// one herb plant per position, every glow on the SAME pulse (they all look alike: that is the point)
function herbField(list, s, P, alpha = .5) {
  let art = ''; for (const [x, y, sc] of list) art += `<g transform="translate(${r1(x)},${r1(y)}) scale(${r1(sc * s * 100) / 100})">${herbSprigArt(1)}</g>`;
  const glow = Lv((ctx, pose) => {
    const t = pose._t || 0, k = .78 + .22 * Math.sin(t * 2.4); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter';
    for (const [x, y, sc] of list) { const r = 70 * sc * s * k, cy = y - 80 * sc * s; const g = ctx.createRadialGradient(x, cy, 0, x, cy, r); g.addColorStop(0, `rgba(255,232,140,${alpha * k})`); g.addColorStop(.45, `rgba(255,214,110,${alpha * .35 * k})`); g.addColorStop(1, 'rgba(255,214,110,0)'); ctx.fillStyle = g; ctx.fillRect(x - r, cy - r, 2 * r, 2 * r); }
    ctx.globalCompositeOperation = op;
  });
  return [A(fx(art)), glow];
}
// Dronagiri slope: snowy rock ground with glowing herbs; actors stand on it (the floor line)
PROPS.dronagiri = (o, S, P, rnd) => {
  const y = Y(o, STAGE.floorY / H - .03), x0 = STAGE.xl - 80, x1 = STAGE.xr + 80, s = SC(o);
  const d = `M${x0},${r1(y + 40 * U)} C${r1(W * .1)},${r1(y - 30 * U)} ${r1(W * .3)},${r1(y + 10 * U)} ${r1(W * .5)},${r1(y - 14 * U)} C${r1(W * .72)},${r1(y - 34 * U)} ${r1(W * .9)},${r1(y + 6 * U)} ${x1},${r1(y - 10 * U)} L${x1},${H * 1.3} L${x0},${H * 1.3} Z`;
  let rocks = '';
  for (let i = 0; i < 9; i++) { const rx = x0 + rnd() * (x1 - x0), ry = y + (10 + rnd() * 60) * U, rw = (40 + rnd() * 50) * U, rh = rw * .55; rocks += piece(`M${r1(rx - rw)},${r1(ry)} C${r1(rx - rw * .8)},${r1(ry - rh)} ${r1(rx + rw * .5)},${r1(ry - rh * 1.2)} ${r1(rx + rw)},${r1(ry)} Z`, '#3a4258', { card: '#7c86a0', cw: 3, sh: false, ew: 1.8, extra: `<path d="M${r1(rx - rw * .5)},${r1(ry - rh * .7)} C${r1(rx)},${r1(ry - rh * 1.05)} ${r1(rx + rw * .4)},${r1(ry - rh * .95)} ${r1(rx + rw * .7)},${r1(ry - rh * .5)}" stroke="#d6e0f2" stroke-width="3" fill="none" opacity=".7"/>` }); }
  const herbs = [];
  if (o.herbs !== false) { const n = o.count ?? 9; for (let i = 0; i < n; i++) herbs.push([STAGE.xl + 60 * U + (i + .5 + (rnd() - .5) * .5) / n * (STAGE.xr - STAGE.xl - 120 * U), y + (6 + rnd() * 40) * U, (.75 + rnd() * .25) * (o.herbScale ?? 1)]); }
  const ground = A(fx(piece(d, '#28304a', { card: '#6a7490', cw: 6, sh: false, extra: `<path d="M${x0},${r1(y + 26 * U)} C${r1(W * .2)},${r1(y - 20 * U)} ${r1(W * .45)},${r1(y + 2 * U)} ${r1(W * .6)},${r1(y - 18 * U)} C${r1(W * .8)},${r1(y - 30 * U)} ${r1(W * .95)},${r1(y)} ${x1},${r1(y - 4 * U)} L${x1},${r1(y + 18 * U)} C${r1(W * .7)},${r1(y + 4 * U)} ${r1(W * .3)},${r1(y + 30 * U)} ${x0},${r1(y + 50 * U)} Z" fill="#cdd8ec" opacity=".55"/>` }) + rocks));
  return { layer: o.layer ?? 1, ground: true, keepLight: true, nodes: [ground, ...(herbs.length ? herbField(herbs, s, P, o.glow ?? .5) : [])] };
};
// a field of identical glowing herbs (layer 2 or 3), or one big sprig (o.one) as a hanging hero prop
PROPS.herbs = (o, S, P, rnd) => {
  const n = o.count ?? 7, y = Y(o, STAGE.floorY / H + .02), list = [];
  for (let i = 0; i < n; i++) list.push([X({ x: (o.x0 ?? .06) + (i + .5 + (rnd() - .5) * .4) / n * ((o.x1 ?? .94) - (o.x0 ?? .06)) }, .5), y + (rnd() - .3) * (o.spread ?? 50) * U, (.85 + rnd() * .3) * (o.size ?? 1.3)]);
  return { layer: o.layer ?? 2, keepLight: true, nodes: herbField(list, SC(o), P, o.glow ?? .55) };
};
PROPS.herb = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .42), s = SC(o) * (o.size ?? 3.2);
  const glow = Lv((ctx, pose) => { const t = pose._t || 0, k = .8 + .2 * Math.sin(t * 2.4); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; const r = 150 * s * k, cy = y - 60 * s; const g = ctx.createRadialGradient(x, cy, 0, x, cy, r); g.addColorStop(0, `rgba(255,232,150,${.5 * k})`); g.addColorStop(.4, `rgba(255,210,110,${.18 * k})`); g.addColorStop(1, 'rgba(255,210,110,0)'); ctx.fillStyle = g; ctx.fillRect(x - r, cy - r, 2 * r, 2 * r); ctx.globalCompositeOperation = op; });
  const sw = hangSwing(P, x, [glow, A(fx(stringLine(x, S.flyY, y - 116 * s) + `<g transform="translate(${r1(x)},${r1(y)}) scale(${r1(s * 100) / 100})">${herbSprigArt(1)}</g>` + pin(x, y - 112 * s, 6)))], 2.2, 3.4, rnd);
  return { layer: 'hang', keepLight: true, nodes: [sw.node], anim: sw.anim };
};
// foreground: a band of ground, grass, rocks and plants across the bottom of the frame (in front of everyone).
// It replaces the stage lip. kind: grass | rocks | snow | shore | battle. top = where the band starts (fraction of H).
PROPS.foreground = (o, S, P, rnd) => {
  const kind = o.kind || 'grass', top = Y(o, .8), x0 = STAGE.xl - 120, x1 = STAGE.xr + 120;
  if (kind === 'clouds') { // flight shots: two rows of moonlit cloud tops instead of ground
    const rows = [['#3a4560', '#9aa6c4', 0], ['#26304a', '#7c88a8', 70 * U]]; const nodes = [];
    rows.forEach(([c, card, dy], k) => { let d = `M${x0},${H * 1.4} L${x0},${r1(top + dy + 30 * U)}`, x = x0;
      while (x < x1) { const w = (120 + rnd() * 160) * U, h = (40 + rnd() * 60) * U; d += ` C${r1(x + w * .1)},${r1(top + dy - h)} ${r1(x + w * .9)},${r1(top + dy - h)} ${r1(x + w)},${r1(top + dy + 10 * U)}`; x += w; }
      d += ` L${r1(x)},${H * 1.4} Z`; nodes.push(J(P + 'c' + k, 0, 0, 0, [A(fx(piece(d, c, { card, cw: 6, sh: k > 0, to: .8, extra: `<path d="${d}" transform="translate(0,${r1(16 * U)})" fill="none" stroke="#dfe6f4" stroke-width="2" stroke-dasharray="9 8" opacity=".25"/>` })))])); });
    return { layer: 3, fore: true, nodes, anim: (t, p) => { p[P + 'c0'] = { x: 14 * U * Math.sin(t * .5), y: 0 }; p[P + 'c1'] = { x: -20 * U * Math.sin(t * .4), y: 0 }; } };
  }
  const base = { grass: '#1d2116', rocks: '#1c1a17', snow: '#1a2030', shore: '#2a2418', battle: '#211a12' }[kind] || '#1d2116';
  const edge = { grass: '#4f5a34', rocks: '#4a4438', snow: '#8a96b0', shore: '#7a6a48', battle: '#5a4a30' }[kind] || '#4f5a34';
  let d = `M${x0},${H * 1.4} L${x0},${r1(top + 20 * U)}`, x = x0;
  while (x < x1) { const nx = x + (90 + rnd() * 140) * U; d += ` Q${r1((x + nx) / 2)},${r1(top - (10 + rnd() * 34) * U)} ${r1(nx)},${r1(top + (rnd() * 26 - 6) * U)}`; x = nx; }
  d += ` L${r1(x)},${H * 1.4} Z`;
  let s = piece(d, base, { card: edge, cw: 6, sh: false, to: .9 });
  // rocks along the band
  const nR = kind === 'grass' ? 4 : 7;
  for (let i = 0; i < nR; i++) {
    const rx = x0 + 120 * U + rnd() * (x1 - x0 - 240 * U), ry = top + (24 + rnd() * 120) * U, rw = (50 + rnd() * 90) * U, rh = rw * (.5 + rnd() * .3);
    const rc = kind === 'snow' ? '#3a4560' : kind === 'shore' ? '#5a5040' : '#34302a';
    s += piece(`M${r1(rx - rw)},${r1(ry + rh * .3)} C${r1(rx - rw * .9)},${r1(ry - rh * .8)} ${r1(rx + rw * .4)},${r1(ry - rh * 1.1)} ${r1(rx + rw)},${r1(ry + rh * .3)} Z`, rc, { card: kind === 'snow' ? '#a8b4cc' : '#7c705a', cw: 4, sh: false, ew: 2.2,
      extra: kind === 'snow' ? `<path d="M${r1(rx - rw * .6)},${r1(ry - rh * .5)} C${r1(rx - rw * .1)},${r1(ry - rh * 1)} ${r1(rx + rw * .4)},${r1(ry - rh * .9)} ${r1(rx + rw * .8)},${r1(ry - rh * .2)}" stroke="#dfe7f4" stroke-width="7" fill="none" stroke-linecap="round"/>` : `<path d="M${r1(rx - rw * .5)},${r1(ry - rh * .4)} C${r1(rx)},${r1(ry - rh * .8)} ${r1(rx + rw * .3)},${r1(ry - rh * .7)} ${r1(rx + rw * .6)},${r1(ry - rh * .2)}" stroke="#8a806a" stroke-width="2" fill="none" opacity=".6"/>` });
  }
  // grass tufts and leafy plants (groups on joints so they sway)
  const groups = [], nG = kind === 'snow' ? 6 : kind === 'rocks' ? 9 : 16;
  for (let i = 0; i < nG; i++) {
    const gx = x0 + 80 * U + (i + rnd() * .8) / nG * (x1 - x0 - 160 * U), gy = top + (8 + rnd() * 60) * U, h = (60 + rnd() * 90) * U * (kind === 'snow' ? .6 : 1);
    const col = kind === 'snow' ? '#46506a' : kind === 'battle' ? (rnd() < .5 ? '#6a5a32' : '#4e4a2a') : (rnd() < .5 ? '#3e4a26' : '#4d5a2c');
    let g = '';
    if (rnd() < .65 || kind === 'battle') { // grass blades
      let bl = ''; const nb = 5 + (rnd() * 4 | 0);
      for (let b = 0; b < nb; b++) { const bx = gx + (b - nb / 2) * 7 * U, lean = (b - nb / 2) * 9 * U + (rnd() - .5) * 14 * U, bh = h * (.55 + rnd() * .45); bl += `M${r1(bx - 4 * U)},${r1(gy)} Q${r1(bx + lean * .4)},${r1(gy - bh * .6)} ${r1(bx + lean)},${r1(gy - bh)} Q${r1(bx + lean * .3 + 3 * U)},${r1(gy - bh * .5)} ${r1(bx + 4 * U)},${r1(gy)} Z `; }
      g = piece(bl, col, { card: shade(col, .45), cw: 3, sh: false, ew: 1.4 });
    } else { // a leafy plant (fern-like fronds)
      let fr = ''; for (const a0 of [-60, -25, 10, 45]) { const r = a0 * Math.PI / 180, L = h * (.7 + rnd() * .3), ex = gx + Math.sin(r) * L, ey = gy - Math.cos(r) * L; fr += `M${r1(gx)},${r1(gy)} Q${r1(gx + Math.sin(r) * L * .5 - 14 * U)},${r1(gy - Math.cos(r) * L * .6)} ${r1(ex)},${r1(ey)} Q${r1(gx + Math.sin(r) * L * .5 + 14 * U)},${r1(gy - Math.cos(r) * L * .45)} ${r1(gx)},${r1(gy)} Z `; }
      g = piece(fr, col, { card: shade(col, .45), cw: 3, sh: false, ew: 1.4, extra: `<path d="${fr}" fill="none" stroke="#0e120a" stroke-width="1" opacity=".5"/>` });
    }
    if (kind === 'battle' && i % 5 === 2) g += `<path d="M${r1(gx - 30 * U)},${r1(gy + 10 * U)} L${r1(gx + 50 * U)},${r1(gy - 70 * U)}" stroke="#5a3a20" stroke-width="${r1(4 * U)}"/><path d="M${r1(gx + 50 * U)},${r1(gy - 70 * U)} l${r1(-14 * U)},${r1(2 * U)} l${r1(8 * U)},${r1(-12 * U)} Z" fill="#9a9080"/>`;
    groups.push(J(P + 'g' + i, gx, gy, 0, [A(fx(g))]));
  }
  // a closer row: a few big, darker plants and rocks cut off by the bottom edge (fills the band, adds depth)
  const nB = o.big ?? 5;
  for (let i = 0; i < nB; i++) {
    const bx = x0 + 200 * U + (i + .2 + rnd() * .6) / nB * (x1 - x0 - 400 * U), by = H * (.95 + rnd() * .04), sz = (1.8 + rnd() * .9) * U;
    const col = kind === 'snow' ? '#2a3248' : kind === 'battle' ? '#3a3020' : kind === 'shore' ? '#3a3424' : '#26301a';
    let g;
    if (i % 2 === 0 && kind !== 'snow') { let fr = ''; for (const a0 of [-70, -40, -12, 16, 44, 72]) { const r = a0 * Math.PI / 180, L = 150 * sz * (.7 + rnd() * .3), ex = bx + Math.sin(r) * L, ey = by - Math.cos(r) * L; fr += `M${r1(bx)},${r1(by)} Q${r1(bx + Math.sin(r) * L * .5 - 22 * sz)},${r1(by - Math.cos(r) * L * .62)} ${r1(ex)},${r1(ey)} Q${r1(bx + Math.sin(r) * L * .5 + 22 * sz)},${r1(by - Math.cos(r) * L * .42)} ${r1(bx)},${r1(by)} Z `; }
      g = piece(fr, col, { card: shade(col, .5), cw: 4, sh: false, ew: 2, extra: `<path d="${fr}" fill="none" stroke="#0a0c06" stroke-width="1.4" opacity=".5"/>` }); }
    else { const rw = 120 * sz, rh = 80 * sz; g = piece(`M${r1(bx - rw)},${r1(by + rh)} C${r1(bx - rw * .95)},${r1(by - rh * .6)} ${r1(bx + rw * .3)},${r1(by - rh * 1.1)} ${r1(bx + rw)},${r1(by + rh)} Z`, shade(col, .1), { card: kind === 'snow' ? '#9aa6c0' : '#6a604c', cw: 5, sh: false, ew: 2.4,
      extra: kind === 'snow' ? `<path d="M${r1(bx - rw * .7)},${r1(by - rh * .1)} C${r1(bx - rw * .2)},${r1(by - rh * .85)} ${r1(bx + rw * .3)},${r1(by - rh * .8)} ${r1(bx + rw * .75)},${r1(by - rh * .05)}" stroke="#d6e0f0" stroke-width="12" fill="none" stroke-linecap="round" opacity=".8"/>` : '' }); }
    groups.push(J(P + 'g' + groups.length, bx, by, 0, [A(fx(g))]));
  }
  if (kind === 'snow') for (let i = 0; i < 10; i++) { const sx = x0 + rnd() * (x1 - x0), sy = top + (30 + rnd() * 200) * U, sw = (60 + rnd() * 120) * U; s += `<path d="M${r1(sx - sw)},${r1(sy)} Q${r1(sx)},${r1(sy - 22 * U)} ${r1(sx + sw)},${r1(sy)} Z" fill="#d6e0f0" opacity=".55"/>`; }
  const n = groups.length;
  return { layer: 3, fore: true, nodes: [A(fx(s)), ...groups], anim: (t, p) => { for (let i = 0; i < n; i++) p[P + 'g' + i] = 1.8 * Math.sin(2 * Math.PI * t / 3.1 + i * .9); } };
};
// the shakti in flight: a glowing javelin (dark shaft, gold leaf-blade with a white-hot edge, a red jewel) with a
// short light trail, from (x0,y0) to (x1,y1) between shot-local t0..t1, then a burst of light. o.len = spear length,
// o.trail = trail length (px at 1080 wide). flash() lights the whole stage at the impact.
PROPS.shakti_bolt = (o, S, P, rnd) => {
  const ax = X({ x: o.x0 }, .2), ay = Y({ y: o.y0 }, .4), bx = X({ x: o.x1 }, .75), by = Y({ y: o.y1 }, .5), t0 = o.t0 ?? .2, t1 = o.t1 ?? .7;
  const ang = Math.atan2(by - ay, bx - ax), dist = Math.hypot(bx - ax, by - ay), L = (o.len ?? 240) * U, TR = (o.trail ?? 240) * U;
  const live = Lv((ctx, pose) => {
    const t = pose._t || 0; const op = ctx.globalCompositeOperation; ctx.save();
    if (t >= t0 && t <= t1 + .03) {
      const u = clamp((t - t0) / (t1 - t0), 0, 1), e = .25 * u * u + .75 * u, hx = lerp(ax, bx, e), hy = lerp(ay, by, e), tr = Math.min(TR, dist * e);
      ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang); ctx.globalCompositeOperation = 'lighter';
      const tg = ctx.createLinearGradient(-L - tr, 0, -L * .3, 0); tg.addColorStop(0, 'rgba(255,180,80,0)'); tg.addColorStop(1, 'rgba(255,218,150,.5)');
      ctx.fillStyle = tg; ctx.beginPath(); ctx.moveTo(-L * .3, -8 * U); ctx.lineTo(-L - tr, 0); ctx.lineTo(-L * .3, 8 * U); ctx.closePath(); ctx.fill(); // the light trail
      ctx.lineCap = 'round'; ctx.strokeStyle = 'rgba(255,206,120,.32)'; ctx.lineWidth = 20 * U; ctx.beginPath(); ctx.moveTo(-L, 0); ctx.lineTo(0, 0); ctx.stroke(); // glow along the shaft
      const hg = ctx.createRadialGradient(-30 * U, 0, 0, -30 * U, 0, 56 * U); hg.addColorStop(0, 'rgba(255,240,190,.55)'); hg.addColorStop(1, 'rgba(255,200,100,0)'); ctx.fillStyle = hg; ctx.fillRect(-86 * U, -56 * U, 112 * U, 112 * U);
      ctx.globalCompositeOperation = 'source-over';
      ctx.lineCap = 'butt'; ctx.strokeStyle = '#3a2412'; ctx.lineWidth = 7 * U; ctx.beginPath(); ctx.moveTo(-L, 0); ctx.lineTo(-62 * U, 0); ctx.stroke(); // shaft
      ctx.strokeStyle = '#e0b050'; for (const q of [-L * .8, -L * .55, -84 * U]) { ctx.beginPath(); ctx.moveTo(q - 3 * U, 0); ctx.lineTo(q + 3 * U, 0); ctx.stroke(); } // gold bands
      ctx.beginPath(); ctx.moveTo(4 * U, 0); ctx.quadraticCurveTo(-24 * U, -16 * U, -64 * U, -5 * U); ctx.lineTo(-64 * U, 5 * U); ctx.quadraticCurveTo(-24 * U, 16 * U, 4 * U, 0); ctx.closePath(); // leaf blade
      const bg = ctx.createLinearGradient(0, -16 * U, 0, 16 * U); bg.addColorStop(0, '#fff3c8'); bg.addColorStop(.5, '#f4c560'); bg.addColorStop(1, '#b8802c'); ctx.fillStyle = bg; ctx.fill();
      ctx.strokeStyle = 'rgba(255,252,236,.95)'; ctx.lineWidth = 2.2 * U; ctx.stroke();
      ctx.fillStyle = '#b3261e'; ctx.beginPath(); ctx.arc(-56 * U, 0, 4.5 * U, 0, 6.2832); ctx.fill();
      ctx.restore();
    }
    ctx.globalCompositeOperation = 'lighter';
    if (t > t1 && t < t1 + .7) { // burst of light: a ring and rays
      const v = (t - t1) / .7, r = (50 + 220 * easeOut(v)) * U, a = (1 - v) * .85;
      const rg = ctx.createRadialGradient(bx, by, r * .2, bx, by, r); rg.addColorStop(0, `rgba(255,236,170,${a})`); rg.addColorStop(.6, `rgba(255,190,90,${a * .4})`); rg.addColorStop(1, 'rgba(255,170,60,0)'); ctx.fillStyle = rg; ctx.fillRect(bx - r, by - r, 2 * r, 2 * r);
      ctx.strokeStyle = `rgba(255,236,180,${a})`; ctx.lineWidth = 4 * U; for (let k = 0; k < 12; k++) { const an = k / 12 * 6.283 + .2, r0 = r * .35, r2 = r * .8; ctx.beginPath(); ctx.moveTo(bx + Math.cos(an) * r0, by + Math.sin(an) * r0); ctx.lineTo(bx + Math.cos(an) * r2, by + Math.sin(an) * r2); ctx.stroke(); }
    }
    ctx.restore(); ctx.globalCompositeOperation = op;
  });
  return { layer: o.layer ?? 2, keepLight: true, nodes: [live], flash: tau => tau > t1 && tau < t1 + .5 ? (1 - (tau - t1) / .5) * (o.flash ?? .8) : 0 };
};
// the sun at the horizon (static, back layer: list it BEFORE the hills/himalaya so they cover its lower half)
PROPS.sunrise = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .6), r = (o.r ?? 120) * SC(o);
  let rays = ''; for (let i = 0; i < 18; i++) { const a = -Math.PI + i / 17 * Math.PI, w = .05; rays += `M${r1(x + Math.cos(a - w) * r * 1.15)},${r1(y + Math.sin(a - w) * r * 1.15)} L${r1(x + Math.cos(a) * r * (i % 2 ? 2.1 : 2.8))},${r1(y + Math.sin(a) * r * (i % 2 ? 2.1 : 2.8))} L${r1(x + Math.cos(a + w) * r * 1.15)},${r1(y + Math.sin(a + w) * r * 1.15)} Z `; }
  const gid = 'sg' + P.replace(/\W/g, '_') + uid('');
  const glow = `<radialGradient id="${gid}"><stop offset="0" stop-color="#ffe0a0" stop-opacity=".75"/><stop offset=".35" stop-color="#ffb060" stop-opacity=".35"/><stop offset="1" stop-color="#ff9040" stop-opacity="0"/></radialGradient>`;
  return { layer: 0, static: true, nodes: [A(`<defs>${glow}</defs><circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r * 5)}" fill="url(#${gid})"/>` + fx(`<path d="${rays}" fill="#ffd48a" opacity=".55"/>` + piece(ell(x, y, r, r), '#ffcf70', { card: '#fff0c0', cw: 8, sh: false, extra: `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r * .72)}" fill="#ffe2a0"/>` })))] };
};
// a huge moon behind a shadow-play shot (static, back layer)
PROPS.big_moon = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .4), r = (o.r ?? 360) * SC(o);
  const gid = 'mg' + P.replace(/\W/g, '_') + uid('');
  const glow = `<radialGradient id="${gid}"><stop offset="0" stop-color="#f6f0dc" stop-opacity=".55"/><stop offset=".5" stop-color="#c8d4f0" stop-opacity=".18"/><stop offset="1" stop-color="#9fb2e0" stop-opacity="0"/></radialGradient>`;
  const craters = [[-.35, -.2, .18], [.28, .3, .12], [.1, -.45, .08], [-.1, .4, .1], [.45, -.1, .07]].map(([dx, dy, cr]) => `<circle cx="${r1(x + dx * r)}" cy="${r1(y + dy * r)}" r="${r1(cr * r)}" fill="#d8cca8" opacity=".55"/>`).join('');
  return { layer: 0, static: true, nodes: [A(`<defs>${glow}</defs><circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r * 1.9)}" fill="url(#${gid})"/>` + fx(piece(ell(x, y, r, r), '#f1e8cc', { card: '#fff8e4', cw: 10, sh: false, extra: craters + `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r * .96)}" fill="none" stroke="#fffbe8" stroke-width="6" opacity=".5"/>` })))] };
};
// a few small birds far off (dawn): thin dark V shapes that flap and drift; keep it subtle (count 3-6)
PROPS.birds = (o, S, P, rnd) => {
  const n = o.count ?? 4, dir = o.dir ?? -1, v = (o.speed ?? 24) * U, list = [];
  for (let i = 0; i < n; i++) list.push({ x: X({ x: (o.x0 ?? .55) + (i + rnd() * .7) / n * ((o.x1 ?? .9) - (o.x0 ?? .55)) }, .5), y: Y({ y: (o.y ?? .22) + (rnd() - .5) * (o.spread ?? .07) }, .22), s: (o.size ?? 1) * (.7 + rnd() * .5) * U, ph: rnd() * 6.28, f: 1.6 + rnd() * .7 });
  const live = Lv((ctx, pose) => {
    const t = pose._t || 0; ctx.save(); ctx.strokeStyle = o.color || 'rgba(46,24,22,.78)'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const b of list) {
      const x = b.x + dir * v * t, y = b.y + 5 * b.s * Math.sin(t * .9 + b.ph), fl = Math.sin(t * b.f * 6.2832 + b.ph), w = 17 * b.s, h = 8 * b.s * fl;
      ctx.lineWidth = 2.8 * b.s; ctx.beginPath(); ctx.moveTo(x - w, y - h); ctx.quadraticCurveTo(x - w * .45, y - h * .3 - 3 * b.s, x, y + 2 * b.s); ctx.quadraticCurveTo(x + w * .45, y - h * .3 - 3 * b.s, x + w, y - h); ctx.stroke();
    }
    ctx.restore();
  });
  return { layer: o.layer ?? 1, nodes: [live] };
};
// shadow-play ground for silhouette shots: a near-black band across the bottom (top = o.y, default .78 = the bottom
// 22%) with grass tufts on its edge and a faint backlit rim (o.rim colour, o.rimAlpha), so it never reads as a dead
// black block. Actors stand on its edge (give them y = the same value). keepLight: it paints its own tones.
PROPS.shadow_ground = (o, S, P, rnd) => {
  const top = Y(o, .78), x0 = STAGE.xl - 120, x1 = STAGE.xr + 120, rim = o.rim || '#f2dcae', ra = o.rimAlpha ?? .4, fill = o.tone || '#0d0907';
  let edge = `M${x0},${r1(top + 6 * U)}`, x = x0; const pts = [];
  while (x < x1) { const nx = x + (110 + rnd() * 150) * U, ey = top + (rnd() * 12 - 4) * U; edge += ` Q${r1((x + nx) / 2)},${r1(top - (8 + rnd() * 18) * U)} ${r1(nx)},${r1(ey)}`; pts.push([x, nx]); x = nx; }
  const body = `${edge} L${r1(x)},${r1(H * 1.4)} L${x0},${r1(H * 1.4)} Z`;
  let tufts = '';
  for (let i = 0; i < (o.tufts ?? 22); i++) {
    const gx = x0 + 60 * U + (i + rnd() * .8) / (o.tufts ?? 22) * (x1 - x0 - 120 * U), gy = top + 10 * U, h = (26 + rnd() * 52) * U, nb = 4 + (rnd() * 4 | 0);
    for (let b = 0; b < nb; b++) { const bx = gx + (b - nb / 2) * 6 * U, lean = (b - nb / 2) * 8 * U + (rnd() - .5) * 12 * U, bh = h * (.5 + rnd() * .5); tufts += `M${r1(bx - 3 * U)},${r1(gy)} Q${r1(bx + lean * .4)},${r1(gy - bh * .6)} ${r1(bx + lean)},${r1(gy - bh)} Q${r1(bx + lean * .3 + 2 * U)},${r1(gy - bh * .5)} ${r1(bx + 3 * U)},${r1(gy)} Z `; }
  }
  const art = `<path d="${body}" fill="${fill}"/><path d="${tufts}" fill="${fill}"/>` +
    `<path d="${edge}" fill="none" stroke="${rim}" stroke-width="${r1(2.6 * U)}" opacity="${ra}"/>` +
    `<path d="${tufts}" fill="none" stroke="${rim}" stroke-width="${r1(1.2 * U)}" opacity="${r1(ra * 55) / 100}"/>` +
    `<path d="${edge}" transform="translate(0,${r1(26 * U)})" fill="none" stroke="${rim}" stroke-width="2" stroke-dasharray="8 7" opacity="${r1(ra * 25) / 100}"/>`;
  return { layer: o.layer ?? 1, ground: true, fore: true, keepLight: true, nodes: [A(fx(art))] };
};
Object.assign(PROP_ALIAS, { himalayas: 'himalaya', himalaya_range: 'himalaya', drona: 'dronagiri', dronagiri_slope: 'dronagiri', herb_field: 'herbs', sanjeevani: 'herb', sanjeevani_herb: 'herb', fg: 'foreground', front: 'foreground', shakti: 'shakti_bolt', bolt: 'shakti_bolt', rising_sun: 'sunrise', dawn_sun: 'sunrise', full_moon: 'big_moon', moon_disc: 'big_moon' });
