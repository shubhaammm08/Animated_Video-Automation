// puppet-stage library: skies, set pieces and props. Every piece is a cut card drawn in code.
// A piece builder gets (o = plan entry, S = STAGE, P = unique joint prefix, rnd = seeded random) and returns
// { layer, nodes, anim(t, pose)?, ground?, hangs? }. x / y in the plan are fractions of the frame.
'use strict';

// ---------- skies ----------
const SKIES = {
  amber: { top: '#151513', mid: '#2b281f', hor: '#5a4630', bot: '#140f0a', glow: '#f2b766', ga: .78, gr: .52, stars: 0, haze: '#3a2a18' },
  night: { top: '#03050b', mid: '#090f1c', hor: '#1a2132', bot: '#07070a', glow: '#8fa2c4', ga: .24, gr: .44, warm: .30, stars: 110, haze: '#141a28', cool: true },
  sea: { top: '#0b1615', mid: '#183230', hor: '#3c5c55', bot: '#0b1312', glow: '#e3c88e', ga: .55, gr: .5, stars: 0, haze: '#1c2c2a' },
  dusk: { top: '#17121f', mid: '#33233a', hor: '#9a5638', bot: '#170f0b', glow: '#f2a35c', ga: .72, gr: .5, stars: 18, haze: '#3a2224' },
  ember: { top: '#170a07', mid: '#36140e', hor: '#8a3a1c', bot: '#150a06', glow: '#ff8a3c', ga: .72, gr: .55, stars: 0, haze: '#3a160c', smoke: true },
  void: { top: '#040302', mid: '#0a0806', hor: '#16110a', bot: '#040302', glow: '#f2b766', ga: .5, gr: .34, stars: 0, haze: '#140e08' },
};
const SKY_ALIAS = { day: 'amber', storm: 'night', teal: 'sea', sunset: 'dusk', fire: 'ember', battle: 'ember', black: 'void', dark: 'void' };
function skyPreset(name) { return SKIES[SKY_ALIAS[name] || name] || null; }
// paint sky + backlight + spot beam + stars into the back canvas (world coords already set on ctx)
function paintSky(ctx, sky, box, seed) {
  const [x0, y0, x1, y1] = box, gx = W * (sky.gx ?? .5), gy = H * (sky.gy ?? .44);
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  const f = v => (v - y0) / (y1 - y0);
  g.addColorStop(0, sky.top); g.addColorStop(clamp(f(H * .42), 0, 1), sky.mid); g.addColorStop(clamp(f(H * .56), 0, 1), sky.hor); g.addColorStop(clamp(f(H * .64), 0, 1), sky.mid); g.addColorStop(1, sky.bot);
  ctx.fillStyle = g; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
  const glow = (cx, cy, r, col, a) => { const rg = ctx.createRadialGradient(cx, cy, 0, cx, cy, r); rg.addColorStop(0, hexA(col, a)); rg.addColorStop(.45, hexA(col, a * .42)); rg.addColorStop(1, hexA(col, 0)); ctx.fillStyle = rg; ctx.fillRect(cx - r, cy - r, r * 2, r * 2); };
  const R = Math.max(W, H) * sky.gr;
  ctx.save(); ctx.translate(gx, gy); ctx.scale(1, 1.25); glow(0, 0, R, sky.glow, sky.ga); ctx.restore();
  if (sky.warm) glow(gx, H * .66, R * .62, '#f2b766', sky.warm);
  // spot beam from the fly gallery
  ctx.save(); ctx.filter = `blur(${20 * U}px)`; const bg = ctx.createLinearGradient(0, 0, 0, gy + 520 * U);
  bg.addColorStop(0, hexA(sky.cool ? '#c8d6f0' : '#ffe3a8', 0)); bg.addColorStop(.25, hexA(sky.cool ? '#c8d6f0' : '#ffe3a8', .07)); bg.addColorStop(1, hexA('#ffe3a8', 0));
  ctx.fillStyle = bg; ctx.beginPath(); ctx.moveTo(gx - 70 * U, y0); ctx.lineTo(gx + 70 * U, y0); ctx.lineTo(gx + 380 * U, gy + 520 * U); ctx.lineTo(gx - 380 * U, gy + 520 * U); ctx.fill(); ctx.restore();
  if (sky.stars) { const rnd = mulberry(seed + 5); for (let i = 0; i < sky.stars; i++) { const x = x0 + rnd() * (x1 - x0), y = y0 + rnd() * (H * .55 - y0), r = (.6 + rnd() * 1.6) * U; ctx.fillStyle = `rgba(236,232,214,${.25 + rnd() * .55})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } }
}
function hexA(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${a})`; }

// ---------- helpers ----------
const fx = s => `<g filter="url(#sfx)">${s}</g>`;
function hangSwing(P, x, nodes, amp = 2, per = 3.2, rnd) {
  const ph = (rnd ? rnd() : .3) * 6.28;
  return { node: J(P + 'sw', x, STAGE.flyY, 0, nodes), anim: (t, pose) => { pose[P + 'sw'] = amp * Math.sin(2 * Math.PI * t / per + ph); } };
}
function cloudPath(w, h) {
  const l = -w / 2, r = w / 2;
  return `M${r1(l)},0 C${r1(l - h * .34)},0 ${r1(l - h * .3)},${r1(-h * .62)} ${r1(l + w * .1)},${r1(-h * .52)} C${r1(l + w * .06)},${r1(-h)} ${r1(l + w * .32)},${r1(-h * 1.12)} ${r1(l + w * .4)},${r1(-h * .74)} C${r1(l + w * .44)},${r1(-h * 1.32)} ${r1(l + w * .74)},${r1(-h * 1.3)} ${r1(l + w * .72)},${r1(-h * .76)} C${r1(l + w * .84)},${r1(-h * 1.02)} ${r1(r + h * .12)},${r1(-h * .76)} ${r1(r - w * .05)},${r1(-h * .44)} C${r1(r + h * .36)},${r1(-h * .44)} ${r1(r + h * .34)},0 ${r1(r)},0 Z`;
}
const X = (o, d) => (o.x ?? d) * W, Y = (o, d) => (o.y ?? d) * H, SC = o => (o.scale ?? 1) * U;
function liveGlow(x, y, r, col, a, P, key) { // additive flickering glow, drawn every frame
  return Lv((ctx, pose) => { const k = pose[key] ?? 1; const g = ctx.createRadialGradient(x, y, 0, x, y, r * k); g.addColorStop(0, hexA(col, a)); g.addColorStop(.4, hexA(col, a * .35)); g.addColorStop(1, hexA(col, 0)); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(x - r * k, y - r * k, 2 * r * k, 2 * r * k); ctx.globalCompositeOperation = op; });
}
function flame(x, y, s, P, id) {
  return J(P + id, x, y, 0, [A(piece(`M${x - 28 * s},${y} C${x - 34 * s},${y - 40 * s} ${x - 10 * s},${y - 50 * s} ${x - 4 * s},${y - 90 * s} C${x + 6 * s},${y - 60 * s} ${x + 30 * s},${y - 46 * s} ${x + 28 * s},${y} Z`, 'url(#flameG)', { card: '#ffe3a0', cw: 5, sh: false, tex: false, ew: 1.6,
    extra: `<path d="M${x - 14 * s},${y} C${x - 16 * s},${y - 26 * s} ${x - 2 * s},${y - 36 * s} ${x},${y - 54 * s} C${x + 6 * s},${y - 34 * s} ${x + 16 * s},${y - 24 * s} ${x + 14 * s},${y} Z" fill="#ffe9a8"/>` }))]);
}
function flick(P, id, t, i = 0) { return { a: 3 * Math.sin(t * 11 + i), sy: 1 + .12 * Math.sin(t * 9.3 + i * 1.7) * Math.sin(t * 5.1 + i), sx: 1 + .05 * Math.sin(t * 7 + i) }; }

// ---------- pieces ----------
const PROPS = {};
PROPS.sun = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .2), r = 62 * SC(o); let rays = '';
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, L = i % 2 ? r * 1.5 : r * 1.85, w = i % 2 ? .1 : .13; rays += `M${r1(x + Math.cos(a - w) * r * .9)},${r1(y + Math.sin(a - w) * r * .9)} L${r1(x + Math.cos(a) * L)},${r1(y + Math.sin(a) * L)} L${r1(x + Math.cos(a + w) * r * .9)},${r1(y + Math.sin(a + w) * r * .9)} Z `; }
  const sw = hangSwing(P, x, [liveGlow(x, y, r * 3.4, '#ffd892', .32, P, P + 'g'), A(fx(stringLine(x, S.flyY, y - r * 1.85) + piece(rays, 'url(#goldV)', { cw: 6 }) + piece(ell(x, y, r, r), '#e9c77c', { cw: 7, extra: `<circle cx="${x}" cy="${y}" r="${r * .7}" fill="none" stroke="#a8762c" stroke-width="2.5" stroke-dasharray="0.1 9" stroke-linecap="round"/><circle cx="${x}" cy="${y}" r="${r * .42}" fill="#d9a443" stroke="#8a5f1f" stroke-width="2"/>` })))], 1.6, 3.2, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: (t, p) => { sw.anim(t, p); p[P + 'g'] = 1 + .04 * Math.sin(t * 1.3); } };
};
PROPS.moon = (o, S, P, rnd) => {
  const x = X(o, .25), y = Y(o, .18), r = 84 * SC(o), cres = o.phase === 'crescent';
  const disc = cres ? `M${x},${y - r} A${r},${r} 0 1 0 ${x},${y + r} A${r * .78},${r} 0 1 1 ${x},${y - r} Z` : ell(x, y, r, r);
  const craters = cres ? '' : `<circle cx="${x - r * .3}" cy="${y - r * .15}" r="${r * .16}" fill="none" stroke="#b8945c" stroke-width="2" opacity=".55"/><circle cx="${x + r * .25}" cy="${y + r * .3}" r="${r * .11}" fill="none" stroke="#b8945c" stroke-width="2" opacity=".55"/><circle cx="${x + r * .1}" cy="${y - r * .45}" r="${r * .07}" fill="#c9a66a" opacity=".5"/>`;
  const sw = hangSwing(P, x, [liveGlow(x, y, r * 3, '#dfe6f2', .2, P, P + 'g'), A(fx(stringLine(x, S.flyY, y - r + 4) + piece(disc, 'url(#moonG)', { card: '#f4e6c2', cw: 8, extra: craters }) + pin(x, y - r + 10, 6)))], 1.2, 3.6, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: sw.anim };
};
PROPS.star = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .2), s = SC(o) * (o.size ?? 1);
  const sw = hangSwing(P, x, [A(fx(stringLine(x, S.flyY, y - 16 * s, .45) + piece(star(x, y, 18 * s, 7 * s, 4, -90), 'url(#goldV)', { cw: 4, sh: false, ew: 1.6 })))], 3.2, 2.6 + rnd() * .8, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: sw.anim };
};
PROPS.stars = (o, S, P, rnd) => {
  const n = o.count ?? 5, nodes = [], anims = [];
  for (let i = 0; i < n; i++) { const r = PROPS.star({ x: (o.x0 ?? .06) + (i + rnd() * .6) / n * ((o.x1 ?? .96) - (o.x0 ?? .06)), y: (o.y ?? .14) + rnd() * (o.spread ?? .22), size: .7 + rnd() * .4 }, S, P + i, rnd); nodes.push(...r.nodes); anims.push(r.anim); }
  return { layer: 'hang', nodes, anim: (t, p) => anims.forEach(a => a(t, p)) };
};
PROPS.cloud = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, .2), s = SC(o), w = (o.w ?? 210) * s, h = (o.h ?? w / 2.6), tone = o.tone || (o.dark ? '#6f6a5c' : '#a99d80');
  const inner = `<g transform="translate(${r1(x)},${r1(yb)})">` + piece(cloudPath(w, h), tone, { card: o.dark ? '#9a927c' : '#cfc09a', cw: 8, extra:
    `<path d="${cloudPath(w * .84, h * .72)}" transform="translate(0,${r1(-h * .12)})" fill="none" stroke="#f3e7c8" stroke-width="2.2" stroke-dasharray="7 6" opacity=".7"/>` +
    `<path d="M${r1(-w * .3)},${r1(-h * .2)} C${r1(-w * .1)},${r1(-h * .32)} ${r1(w * .12)},${r1(-h * .3)} ${r1(w * .3)},${r1(-h * .18)}" fill="none" stroke="#7f7660" stroke-width="2" opacity=".6"/>` }) + `<circle cx="0" cy="${r1(-h * 1.05)}" r="4" fill="#2a1d12"/></g>`;
  const sw = hangSwing(P, x, [A(fx(stringLine(x, S.flyY, yb - h * 1.15) + inner))], 2, 3.2 + rnd() * .6, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: (t, p) => { sw.anim(t, p); } };
};
PROPS.clouds = (o, S, P, rnd) => {
  const n = o.count ?? 3, nodes = [], anims = [];
  for (let i = 0; i < n; i++) { const r = PROPS.cloud({ x: (i + .3 + rnd() * .4) / n, y: (o.y ?? .17) + rnd() * (o.spread ?? .2), w: 180 + rnd() * 110, dark: o.dark, tone: o.tone }, S, P + i, rnd); nodes.push(...r.nodes); anims.push(r.anim); }
  return { layer: 'hang', nodes, anim: (t, p) => anims.forEach(a => a(t, p)) };
};
function hillsArt(y, amp, rnd, fill, stitch = true) {
  let d = `M${r1(STAGE.xl - 40)},${H * 1.2} L${r1(STAGE.xl - 40)},${r1(y)}`, x = STAGE.xl - 40;
  while (x < STAGE.xr + 40) { const nx = x + (140 + rnd() * 160) * U, ny = y - rnd() * amp; d += ` Q${r1((x + nx) / 2)},${r1(ny - amp * .5)} ${r1(nx)},${r1(y - rnd() * amp * .3)}`; x = nx; }
  d += ` L${r1(x)},${H * 1.2} Z`;
  return piece(d, fill, { card: '#6d6450', cw: 5, sh: false, to: .8, extra: stitch ? `<path d="${d}" transform="translate(0,18)" fill="none" stroke="#e6d3a8" stroke-width="2" stroke-dasharray="8 7" opacity=".2"/>` : '' });
}
PROPS.hills = (o, S, P, rnd) => ({ layer: 0, static: true, nodes: [A(`<g filter="url(#sfx)" opacity="${o.opacity ?? .9}">${hillsArt(Y(o, .55), (o.amp ?? 100) * U, rnd, o.tone || '#262b27')}</g>`)] });
PROPS.mountain = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, .6), s = SC(o) * 1.4, w = 420 * s, h = 360 * s, tone = o.tone || '#3a3a33';
  const d = `M${r1(x - w / 2)},${yb} L${r1(x - w * .18)},${r1(yb - h * .72)} L${r1(x - w * .08)},${r1(yb - h * .62)} L${r1(x + w * .04)},${r1(yb - h)} L${r1(x + w * .2)},${r1(yb - h * .66)} L${r1(x + w / 2)},${yb} Z`;
  const snow = `M${r1(x - w * .08)},${r1(yb - h * .62)} L${r1(x + w * .04)},${r1(yb - h)} L${r1(x + w * .14)},${r1(yb - h * .75)} L${r1(x + w * .06)},${r1(yb - h * .8)} L${r1(x)},${r1(yb - h * .7)} Z`;
  return { layer: o.layer ?? 0, static: true, nodes: [A(fx(piece(d, tone, { card: '#7c7258', cw: 6, extra: `<path d="${snow}" fill="#d9cfb4" opacity=".85"/><path d="M${r1(x - w * .3)},${r1(yb - h * .3)} L${r1(x - w * .1)},${r1(yb - h * .2)} M${r1(x + w * .12)},${r1(yb - h * .4)} L${r1(x + w * .3)},${r1(yb - h * .25)}" stroke="#00000033" stroke-width="2"/>` })))] };
};
PROPS.mountains = (o, S, P, rnd) => { const nodes = []; for (let i = 0; i < (o.count ?? 3); i++) nodes.push(...PROPS.mountain({ x: .1 + i * .4 + rnd() * .1, y: o.y ?? .6, scale: (o.scale ?? 1) * (.8 + rnd() * .5), tone: o.tone }, S, P + i, rnd).nodes); return { layer: 0, static: true, nodes }; };
PROPS.dunes = (o, S, P, rnd) => {
  const y = Y(o, .62), n = 3, nodes = [];
  const cols = ['#5a4630', '#6d5436', '#806240'];
  let s = '';
  for (let k = 0; k < n; k++) { let d = `M${STAGE.xl - 40},${H * 1.2} L${STAGE.xl - 40},${r1(y + k * 60 * U)}`, x = STAGE.xl - 40; while (x < STAGE.xr + 40) { const nx = x + (300 + rnd() * 260) * U; d += ` C${r1(x + (nx - x) * .3)},${r1(y + k * 60 * U - (50 + rnd() * 60) * U)} ${r1(x + (nx - x) * .7)},${r1(y + k * 60 * U - (40 + rnd() * 50) * U)} ${r1(nx)},${r1(y + k * 60 * U + rnd() * 20 * U)}`; x = nx; } d += ` L${r1(x)},${H * 1.2} Z`;
    s += piece(d, cols[k], { card: '#b89a66', cw: 5, sh: k > 0, extra: `<path d="${d}" transform="translate(0,${14 + k * 4})" fill="none" stroke="#e6d3a8" stroke-width="2" stroke-dasharray="10 8" opacity=".18"/>` }); }
  return { layer: o.layer ?? 1, static: o.layer === 0, ground: true, nodes: [A(fx(s))] };
};
function waveStripArt(y, period, col) {
  const x0 = STAGE.xl - 200, x1 = STAGE.xr + 200; let d = `M${r1(x0)},${r1(y + 300 * U)} L${r1(x0)},${r1(y)}`;
  for (let x = x0; x < x1; x += period) d += ` A${r1(period / 2)},${r1(period * .3)} 0 0 1 ${r1(x + period)},${r1(y)}`;
  d += ` L${r1(x1 + period)},${r1(y + 300 * U)} Z`;
  let curls = '';
  for (let x = x0; x < x1; x += period) { const p = period; curls += `M${r1(x + p * .22)},${r1(y - 3)} C${r1(x + p * .3)},${r1(y - p * .26)} ${r1(x + p * .66)},${r1(y - p * .26)} ${r1(x + p * .7)},${r1(y - p * .07)} C${r1(x + p * .7)},${r1(y + 6)} ${r1(x + p * .52)},${r1(y + 4)} ${r1(x + p * .55)},${r1(y - p * .1)} `; }
  return fx(piece(d, col, { card: '#9a9a86', cw: 5, sh: false, extra: `<path d="${curls}" fill="none" stroke="#d9cba6" stroke-width="3" stroke-linecap="round" opacity=".55"/><path d="M${x0},${r1(y + 40 * U)} H${x1}" stroke="#0e1d26" stroke-width="2" stroke-dasharray="14 10" opacity=".5"/>` }));
}
function waterPiece(o, S, P, rnd, cols, periods, gap, amp) {
  const y = Y(o, .6), nodes = [];
  cols.forEach((c, i) => nodes.push(J(P + 'w' + i, 0, 0, 0, [A(waveStripArt(y + i * gap * U, periods[i] * U, c))])));
  return { layer: o.layer ?? 1, nodes, anim: (t, p) => cols.forEach((c, i) => { p[P + 'w' + i] = { x: (i % 2 ? -1 : 1) * amp * (1 + i * .3) * U * Math.sin(2 * Math.PI * t / 4 + i * .6), y: 3 * U * Math.sin(2 * Math.PI * t / 2.6 + i) }; }) };
}
PROPS.river = (o, S, P, rnd) => {
  const night = o.night, c = night ? ['#16263a', '#1c3046', '#223a54'] : ['#1b2d36', '#203743', '#26414f'];
  const w = waterPiece({ ...o, y: o.y ?? (STAGE.floorY / H - .135) }, S, P, rnd, c, [120, 140, 160], 52, 16);
  if (o.bank !== false) { const b = PROPS.bank({ y: (o.y ?? (STAGE.floorY / H - .135)) + .095 }, S, P + 'b', rnd); w.nodes.push(...b.nodes); w.ground = true; }
  return w;
};
PROPS.waves = (o, S, P, rnd) => waterPiece({ ...o, y: o.y ?? .6 }, S, P, rnd, ['#21403d', '#2a4f4a', '#335c55', '#3c6a62'], [150, 180, 200, 230], 70, 22);
PROPS.sea = PROPS.waves;
PROPS.bank = (o, S, P, rnd) => {
  const y = Y(o, STAGE.floorY / H - .04), x0 = STAGE.xl - 80, x1 = STAGE.xr + 80;
  const d = `M${x0},${r1(y + 30 * U)} C${r1(W * .2)},${r1(y - 18 * U)} ${r1(W * .5)},${r1(y + 6 * U)} ${r1(W * .7)},${r1(y - 8 * U)} C${r1(W * .85)},${r1(y - 16 * U)} ${r1(W)},${r1(y + 4 * U)} ${x1},${r1(y + 20 * U)} L${x1},${H * 1.3} L${x0},${H * 1.3} Z`;
  let tufts = '';
  for (let i = 0; i < 16; i++) { const x = x0 + rnd() * (x1 - x0), yy = y + (4 + rnd() * 26) * U, h = (16 + rnd() * 22) * U; tufts += piece(`M${r1(x - 10 * U)},${r1(yy)} L${r1(x - 6 * U)},${r1(yy - h)} L${r1(x - U)},${r1(yy - 4 * U)} L${r1(x + 4 * U)},${r1(yy - h * 1.2)} L${r1(x + 7 * U)},${r1(yy - 3 * U)} L${r1(x + 12 * U)},${r1(yy - h * .8)} L${r1(x + 13 * U)},${r1(yy)} Z`, '#45472f', { card: '#7d7452', cw: 3, sh: false, ew: 1.4 }); }
  return { layer: o.layer ?? 1, ground: true, nodes: [A(fx(piece(d, o.tone || '#3a3426', { card: '#8c7c5c', cw: 6, sh: false, extra: `<path d="M${x0},${r1(y + 60 * U)} C${r1(W * .25)},${r1(y + 30 * U)} ${r1(W * .6)},${r1(y + 56 * U)} ${x1},${r1(y + 50 * U)}" fill="none" stroke="#e6d3a8" stroke-width="2" stroke-dasharray="9 8" opacity=".18"/>` }) + tufts))] };
};
PROPS.ground = PROPS.bank;
PROPS.floor = (o, S, P, rnd) => {
  const y = Y(o, STAGE.floorY / H - .03), x0 = STAGE.xl - 80, x1 = STAGE.xr + 80, d = `M${x0},${y} L${x1},${y} L${x1},${H * 1.3} L${x0},${H * 1.3} Z`;
  let boards = ''; for (let i = -12; i <= 12; i++) boards += `<path d="M${r1(W / 2 + i * 70 * U)},${y} L${r1(W / 2 + i * 150 * U)},${H * 1.3}" stroke="#1a1009" stroke-width="2.5" opacity=".7"/>`;
  return { layer: o.layer ?? 1, ground: true, nodes: [A(fx(piece(d, o.tone || '#3a2716', { card: '#8c6a40', cw: 5, sh: false, extra: boards + `<path d="M${x0},${y + 2} H${x1}" stroke="${C.gold}" stroke-width="3" opacity=".6"/>` })) +
    `<ellipse cx="${W / 2}" cy="${r1(y + 90 * U)}" rx="${r1(420 * U)}" ry="${r1(70 * U)}" fill="#f2b766" opacity=".12" filter="url(#soft20)"/>`)] };
};
PROPS.reeds = (o, S, P, rnd) => {
  const x0 = X(o, .8), yb = Y(o, o.layer === 1 ? STAGE.floorY / H - .02 : .7), n = o.count ?? 8, hmax = (o.h ?? 250) * SC(o), dark = o.dark ?? ((o.layer ?? 3) === 3 && (o.y ?? 0) > .78);
  const nodes = [];
  for (let i = 0; i < n; i++) {
    const x = x0 + (i * 22 + rnd() * 10) * SC(o), h = hmax * (.6 + rnd() * .4), lean = (rnd() - .5) * 40 * SC(o); let s = piece(`M${r1(x - 5)},${yb} C${r1(x - 4 + lean * .3)},${r1(yb - h * .5)} ${r1(x + lean * .7)},${r1(yb - h * .85)} ${r1(x + lean)},${r1(yb - h)} C${r1(x + 4 + lean * .7)},${r1(yb - h * .8)} ${r1(x + 6 + lean * .3)},${r1(yb - h * .5)} ${r1(x + 7)},${yb} Z`, dark ? '#1d1a12' : '#4d5236', { card: dark ? '#3a3322' : '#a89a6e', cw: 3, shs: .6, ew: 1.4 });
    if (rnd() < .5) { const cx = x + lean * .8, cy = yb - h * .82; s += piece(`M${r1(cx - 6)},${r1(cy)} C${r1(cx - 7)},${r1(cy - 34)} ${r1(cx + 7)},${r1(cy - 34)} ${r1(cx + 6)},${r1(cy)} C${r1(cx + 5)},${r1(cy + 8)} ${r1(cx - 5)},${r1(cy + 8)} ${r1(cx - 6)},${r1(cy)} Z`, dark ? '#24170e' : '#5b3a22', { card: '#a89a6e', cw: 3, shs: .5, ew: 1.4 }); }
    nodes.push(J(P + 'r' + i, x, yb, 0, [A(fx(s))]));
  }
  return { layer: o.layer ?? 3, nodes, anim: (t, p) => { for (let i = 0; i < n; i++) p[P + 'r' + i] = 2.2 * Math.sin(2 * Math.PI * t / 3.4 + i * .7); } };
};
PROPS.palm = (o, S, P, rnd) => {
  const x = X(o, .15), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.1, h = 520 * s;
  let trunk = ''; for (let i = 0; i < 10; i++) { const y = yb - i * h / 10; trunk += `<path d="M${r1(x - 16 * s + i * 2 * s)},${r1(y)} L${r1(x + 16 * s + i * 2 * s)},${r1(y - 8 * s)}" stroke="#2d2016" stroke-width="2"/>`; }
  const trunkD = `M${r1(x - 20 * s)},${yb} C${r1(x - 18 * s)},${r1(yb - h * .5)} ${r1(x)},${r1(yb - h * .8)} ${r1(x + 22 * s)},${r1(yb - h)} L${r1(x + 38 * s)},${r1(yb - h + 6 * s)} C${r1(x + 20 * s)},${r1(yb - h * .8)} ${r1(x + 6 * s)},${r1(yb - h * .5)} ${r1(x + 18 * s)},${yb} Z`;
  const cx = x + 30 * s, cy = yb - h, fronds = [];
  for (let i = 0; i < 7; i++) {
    const a = -170 + i * 28, L = (190 + rnd() * 60) * s, rad = a * Math.PI / 180, ex = cx + Math.cos(rad) * L, ey = cy + Math.sin(rad) * L * .6 + L * .35;
    const mx = cx + Math.cos(rad) * L * .5, my = cy + Math.sin(rad) * L * .5 - 30 * s;
    let leaf = `M${r1(cx)},${r1(cy)} Q${r1(mx)},${r1(my - 26 * s)} ${r1(ex)},${r1(ey)} Q${r1(mx)},${r1(my + 22 * s)} ${r1(cx)},${r1(cy + 8 * s)} Z`;
    fronds.push(J(P + 'f' + i, cx, cy, 0, [A(piece(leaf, i % 2 ? '#4d5a36' : '#56643c', { card: '#a89a6e', cw: 4, extra: `<path d="M${r1(cx)},${r1(cy + 3 * s)} Q${r1(mx)},${r1(my)} ${r1(ex)},${r1(ey)}" fill="none" stroke="#2f3a22" stroke-width="2"/>` }))]));
  }
  return { layer: o.layer ?? 2, nodes: [A(fx(piece(trunkD, 'url(#pBark)', { card: '#8a7a58', cw: 5, extra: trunk }))), ...fronds, A(fx(piece(ell(cx, cy + 6 * s, 18 * s, 14 * s), '#6a4a2a', { cw: 4 })))],
    anim: (t, p) => { for (let i = 0; i < 7; i++) p[P + 'f' + i] = 2.5 * Math.sin(2 * Math.PI * t / 3.6 + i * .5); } };
};
PROPS.tree = (o, S, P, rnd) => {
  const x = X(o, .8), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.1, h = 300 * s;
  const trunk = `M${r1(x - 26 * s)},${yb} C${r1(x - 16 * s)},${r1(yb - h * .4)} ${r1(x - 18 * s)},${r1(yb - h * .7)} ${r1(x - 40 * s)},${r1(yb - h)} L${r1(x - 20 * s)},${r1(yb - h - 6 * s)} C${r1(x)},${r1(yb - h * .8)} ${r1(x + 8 * s)},${r1(yb - h * .8)} ${r1(x + 30 * s)},${r1(yb - h - 10 * s)} L${r1(x + 40 * s)},${r1(yb - h)} C${r1(x + 18 * s)},${r1(yb - h * .7)} ${r1(x + 16 * s)},${r1(yb - h * .4)} ${r1(x + 26 * s)},${yb} Z`;
  const blobs = [[-90, -h - 60, 120], [40, -h - 90, 130], [-20, -h - 170, 120], [120, -h - 20, 90], [-150, -h + 20, 80]].map(([dx, dy, r]) => [x + dx * s, yb + dy * s, r * s]);
  const leaf = blobs.map(([cx, cy, r], i) => J(P + 'c' + i, cx, cy + r, 0, [A(piece(`M${r1(cx - r)},${r1(cy)} C${r1(cx - r)},${r1(cy - r * 1.1)} ${r1(cx + r)},${r1(cy - r * 1.1)} ${r1(cx + r)},${r1(cy)} C${r1(cx + r)},${r1(cy + r * .7)} ${r1(cx - r)},${r1(cy + r * .7)} ${r1(cx - r)},${r1(cy)} Z`, i % 2 ? '#4a5636' : '#56623e', { card: '#a89a6e', cw: 5,
    extra: `<path d="M${r1(cx - r * .5)},${r1(cy - r * .2)} q${r1(r * .2)},${r1(-r * .2)} ${r1(r * .4)},0 M${r1(cx)},${r1(cy + r * .2)} q${r1(r * .2)},${r1(-r * .2)} ${r1(r * .4)},0" fill="none" stroke="#2f3a22" stroke-width="2"/>` }))]));
  return { layer: o.layer ?? 2, nodes: [A(fx(piece(trunk, 'url(#pBark)', { card: '#8a7a58', cw: 5 }))), ...leaf], anim: (t, p) => blobs.forEach((b, i) => { p[P + 'c' + i] = 1.4 * Math.sin(2 * Math.PI * t / 3.8 + i); }) };
};
PROPS.tent = (o, S, P, rnd) => {
  const x = X(o, .7), yb = Y(o, STAGE.floorY / H), s = SC(o), w = 300 * s, h = 230 * s, fab = fabric(o.pattern || 'stripes', o.color || 'oxblood');
  const body = `M${r1(x - w / 2)},${yb} L${r1(x - w * .32)},${r1(yb - h * .6)} L${r1(x)},${r1(yb - h)} L${r1(x + w * .32)},${r1(yb - h * .6)} L${r1(x + w / 2)},${yb} Z`;
  const door = `M${r1(x - w * .1)},${yb} L${r1(x)},${r1(yb - h * .55)} L${r1(x + w * .1)},${yb} Z`;
  const flag = J(P + 'flag', x, yb - h - 60 * s, 0, [A(piece(`M${r1(x)},${r1(yb - h - 60 * s)} L${r1(x + 60 * s)},${r1(yb - h - 48 * s)} L${r1(x)},${r1(yb - h - 32 * s)} Z`, o.flag || C.gold, { cw: 4 }))]);
  return { layer: o.layer ?? 1, nodes: [A(fx(`<path d="M${r1(x)},${r1(yb - h)} V${r1(yb - h - 64 * s)}" stroke="#5a3a20" stroke-width="${r1(5 * s)}"/>` + piece(body, fab, { trim: C.gold, tw: 8, extra: `<path d="M${r1(x - w * .32)},${r1(yb - h * .6)} L${r1(x + w * .32)},${r1(yb - h * .6)}" stroke="${C.gold}" stroke-width="4"/>` }) + piece(door, '#1a120a', { cw: 4, sh: false }))), flag],
    anim: (t, p) => { p[P + 'flag'] = { sx: 1 + .08 * Math.sin(t * 4.2), a: 2 * Math.sin(t * 3) }; } };
};
PROPS.hut = (o, S, P, rnd) => {
  const x = X(o, .75), yb = Y(o, STAGE.floorY / H), s = SC(o), w = 280 * s, h = 170 * s;
  const wall = `M${r1(x - w / 2)},${yb} L${r1(x - w / 2)},${r1(yb - h)} L${r1(x + w / 2)},${r1(yb - h)} L${r1(x + w / 2)},${yb} Z`;
  const roof = `M${r1(x - w * .62)},${r1(yb - h + 6 * s)} L${r1(x)},${r1(yb - h - 140 * s)} L${r1(x + w * .62)},${r1(yb - h + 6 * s)} C${r1(x + w * .3)},${r1(yb - h - 10 * s)} ${r1(x - w * .3)},${r1(yb - h - 10 * s)} ${r1(x - w * .62)},${r1(yb - h + 6 * s)} Z`;
  return { layer: o.layer ?? 1, nodes: [A(fx(piece(wall, '#9a7a52', { card: '#cdb78a', extra: `<path d="M${r1(x - w * .12)},${yb} L${r1(x - w * .12)},${r1(yb - h * .62)} Q${r1(x)},${r1(yb - h * .8)} ${r1(x + w * .12)},${r1(yb - h * .62)} L${r1(x + w * .12)},${yb} Z" fill="#1a120a"/>` + `<path d="M${r1(x + w * .26)},${r1(yb - h * .6)} h${r1(36 * s)} v${r1(30 * s)} h${r1(-36 * s)} Z" fill="#f2c26a" opacity=".8"/>` }) + piece(roof, 'url(#pThatch)', { card: '#cdb78a', cw: 6 })))] };
};
// ancient pillared hall (no domes, no spires): stepped plinth, a colonnade with bell bases and twin-bull capitals,
// a carved frieze, a stepped parapet, a carved central gate and two hanging banners. Sits back at the horizon so
// people stand in front of it on the floor. opts: x, y (base), scale, color (banner cloth), banners:false.
PROPS.palace = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, STAGE.floorY / H - .045), s = SC(o) * 1.05, w = 760 * s;
  const stone = o.tone || '#b49a70', stoneL = '#d9c7a0', dark = '#2a1c12';
  const plH = 54 * s, colH = 300 * s, entH = 70 * s, parH = 46 * s, top = yb - plH - colH - entH;
  const R = (x0, y0, x1, y1) => `M${r1(x0)},${r1(y0)} L${r1(x1)},${r1(y0)} L${r1(x1)},${r1(y1)} L${r1(x0)},${r1(y1)} Z`;
  // back wall (shadowed interior between columns)
  let a = piece(R(x - w * .46, yb - plH - colH, x + w * .46, yb - plH), '#5a4632', { card: '#8a7454', cw: 5, extra: (() => { let e = ''; for (let i = 0; i < 5; i++) { const lx = x - w * .36 + i * w * .18; e += `<path d="${R(lx - 22 * s, yb - plH - colH * .72, lx + 22 * s, yb - plH - colH * .3)}" fill="#3a2a1c" stroke="${C.gold}" stroke-width="2" opacity=".8"/>`; } return e; })() });
  // stepped plinth (3 steps)
  for (let k = 0; k < 3; k++) { const ww = w * (1.04 - k * .04), y0 = yb - (k + 1) * plH / 3, y1 = yb - k * plH / 3; a += piece(R(x - ww / 2, y0, x + ww / 2, y1), k === 2 ? stoneL : stone, { cw: 5, extra: `<path d="M${r1(x - ww / 2 + 6)},${r1(y0 + 5 * s)} H${r1(x + ww / 2 - 6)}" stroke="#00000030" stroke-width="2"/>` }); }
  // columns: bell base, fluted shaft, twin-bull capital
  const n = 8, cw = 30 * s;
  for (let i = 0; i < n; i++) {
    const cx = x - w * .43 + i * (w * .86) / (n - 1); if (Math.abs(cx - x) < w * .1) continue; // leave the gate bay open
    const yB = yb - plH, yT = yB - colH;
    a += piece(`M${r1(cx - cw * 1.1)},${r1(yB)} C${r1(cx - cw * 1.1)},${r1(yB - 22 * s)} ${r1(cx - cw * .5)},${r1(yB - 30 * s)} ${r1(cx - cw * .5)},${r1(yB - 36 * s)} L${r1(cx + cw * .5)},${r1(yB - 36 * s)} C${r1(cx + cw * .5)},${r1(yB - 30 * s)} ${r1(cx + cw * 1.1)},${r1(yB - 22 * s)} ${r1(cx + cw * 1.1)},${r1(yB)} Z`, 'url(#goldV)', { cw: 4 });
    a += piece(R(cx - cw / 2, yT + 30 * s, cx + cw / 2, yB - 34 * s), stoneL, { cw: 5, extra: `<path d="M${r1(cx - cw * .2)},${r1(yT + 34 * s)} V${r1(yB - 38 * s)} M${r1(cx + cw * .2)},${r1(yT + 34 * s)} V${r1(yB - 38 * s)}" stroke="#00000030" stroke-width="2"/>` });
    a += piece(`M${r1(cx - cw * 1.4)},${r1(yT)} C${r1(cx - cw * 1.6)},${r1(yT + 14 * s)} ${r1(cx - cw * 1.2)},${r1(yT + 26 * s)} ${r1(cx - cw * .9)},${r1(yT + 24 * s)} L${r1(cx - cw * .5)},${r1(yT + 32 * s)} L${r1(cx + cw * .5)},${r1(yT + 32 * s)} L${r1(cx + cw * .9)},${r1(yT + 24 * s)} C${r1(cx + cw * 1.2)},${r1(yT + 26 * s)} ${r1(cx + cw * 1.6)},${r1(yT + 14 * s)} ${r1(cx + cw * 1.4)},${r1(yT)} Z`, 'url(#goldV)', { cw: 4, extra: `<circle cx="${r1(cx - cw)}" cy="${r1(yT + 12 * s)}" r="${r1(3 * s)}" fill="#3b2608"/><circle cx="${r1(cx + cw)}" cy="${r1(yT + 12 * s)}" r="${r1(3 * s)}" fill="#3b2608"/>` });
  }
  // carved central gate
  const gw = w * .17, gT = yb - plH - colH * .82;
  a += piece(R(x - gw / 2 - 18 * s, gT - 16 * s, x + gw / 2 + 18 * s, yb - plH), stone, { cw: 5, trim: C.gold, tw: 6, extra: `<path d="M${r1(x - gw / 2 - 10 * s)},${r1(gT - 6 * s)} H${r1(x + gw / 2 + 10 * s)}" stroke="#7a2a22" stroke-width="${r1(6 * s)}"/>` });
  a += piece(R(x - gw / 2, gT + 10 * s, x + gw / 2, yb - plH), dark, { cw: 4, extra: `<path d="M${r1(x)},${r1(gT + 14 * s)} V${r1(yb - plH)}" stroke="#5a3a20" stroke-width="3"/>` + (() => { let e = ''; for (let k = 0; k < 4; k++) for (const sx of [-1, 1]) e += `<circle cx="${r1(x + sx * gw * .25)}" cy="${r1(gT + 50 * s + k * 50 * s)}" r="${r1(5 * s)}" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`; return e; })() });
  a += `<path d="${star(x, gT - 34 * s, 20 * s, 8 * s, 12)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.4"/>`;
  // entablature with rosette frieze
  a += piece(R(x - w * .5, top, x + w * .5, top + entH), stone, { cw: 6, extra: (() => { let e = `<path d="M${r1(x - w * .5)},${r1(top + entH * .32)} H${r1(x + w * .5)} M${r1(x - w * .5)},${r1(top + entH * .82)} H${r1(x + w * .5)}" stroke="${C.gold}" stroke-width="4"/>`; for (let i = 0; i < 13; i++) { const rx = x - w * .46 + i * w * .92 / 12; e += `<circle cx="${r1(rx)}" cy="${r1(top + entH * .57)}" r="${r1(9 * s)}" fill="#7a2a22" stroke="#e7c574" stroke-width="2"/><circle cx="${r1(rx)}" cy="${r1(top + entH * .57)}" r="${r1(3 * s)}" fill="#e7c574"/>`; } return e; })() });
  // stepped parapet (merlons with three steps)
  let par = `M${r1(x - w * .5)},${r1(top)}`; const m = 12, mw = w / m;
  for (let i = 0; i < m; i++) { const x0 = x - w * .5 + i * mw, st = parH / 3; par += ` L${r1(x0 + mw * .12)},${r1(top)} L${r1(x0 + mw * .12)},${r1(top - st)} L${r1(x0 + mw * .26)},${r1(top - st)} L${r1(x0 + mw * .26)},${r1(top - 2 * st)} L${r1(x0 + mw * .4)},${r1(top - 2 * st)} L${r1(x0 + mw * .4)},${r1(top - parH)} L${r1(x0 + mw * .6)},${r1(top - parH)} L${r1(x0 + mw * .6)},${r1(top - 2 * st)} L${r1(x0 + mw * .74)},${r1(top - 2 * st)} L${r1(x0 + mw * .74)},${r1(top - st)} L${r1(x0 + mw * .88)},${r1(top - st)} L${r1(x0 + mw * .88)},${r1(top)}`; }
  par += ` L${r1(x + w * .5)},${r1(top)} L${r1(x + w * .5)},${r1(top + 8 * s)} L${r1(x - w * .5)},${r1(top + 8 * s)} Z`;
  a += piece(par, stoneL, { cw: 5 });
  const nodes = [A(fx(a))];
  // two banners hanging from the roof beam (sway on their own joints)
  if (o.banners !== false) for (const k of [-1, 1]) {
    const bx = x + k * w * .3, bw = 56 * s, bh = 190 * s, by = top + entH, fill = (CLOTH[o.color] || CLOTH.oxblood)[0];
    const d = `M${r1(bx - bw / 2)},${r1(by)} L${r1(bx + bw / 2)},${r1(by)} L${r1(bx + bw / 2)},${r1(by + bh)} L${r1(bx)},${r1(by + bh - bw * .4)} L${r1(bx - bw / 2)},${r1(by + bh)} Z`;
    nodes.push(J(P + 'bn' + (k > 0 ? 1 : 0), bx, by, 0, [A(fx(piece(d, fill, { trim: C.gold, tw: 6, dots: C.goldL, extra: `<path d="${star(bx, by + bh * .4, 16 * s, 6 * s, 10)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.2"/>` }) + pin(bx, by + 4 * s, 5)))]));
  }
  const ph = rnd() * 6;
  return { layer: o.layer ?? 0, nodes, anim: (t, p) => { p[P + 'bn0'] = 1.6 * Math.sin(2 * Math.PI * t / 3.4 + ph); p[P + 'bn1'] = 1.6 * Math.sin(2 * Math.PI * t / 3.1 + ph + 1.3); } };
};
PROPS.city_gate = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.1, w = 520 * s, h = 420 * s;
  let s1 = piece(`M${r1(x - w / 2)},${yb} L${r1(x - w / 2)},${r1(yb - h)} L${r1(x + w / 2)},${r1(yb - h)} L${r1(x + w / 2)},${yb} L${r1(x + w * .16)},${yb} L${r1(x + w * .16)},${r1(yb - h * .5)} Q${r1(x)},${r1(yb - h * .72)} ${r1(x - w * .16)},${r1(yb - h * .5)} L${r1(x - w * .16)},${yb} Z`, 'url(#pBrick)', { card: '#d9c49a', cw: 6, extra: `<path d="M${r1(x - w * .16)},${r1(yb - h * .5)} Q${r1(x)},${r1(yb - h * .72)} ${r1(x + w * .16)},${r1(yb - h * .5)}" fill="none" stroke="${C.gold}" stroke-width="6"/>` });
  let crenel = `M${r1(x - w / 2)},${r1(yb - h)}`; for (let i = 0; i < 9; i++) { const cx = x - w / 2 + i * w / 9; crenel += ` L${r1(cx)},${r1(yb - h - 30 * s)} L${r1(cx + w / 18)},${r1(yb - h - 30 * s)} L${r1(cx + w / 18)},${r1(yb - h)} L${r1(cx + w / 9)},${r1(yb - h)}`; } crenel += ` L${r1(x + w / 2)},${r1(yb - h + 20 * s)} L${r1(x - w / 2)},${r1(yb - h + 20 * s)} Z`;
  s1 += piece(crenel, '#9a7c52', { cw: 5 });
  return { layer: o.layer ?? 1, nodes: [A(fx(s1))] };
};
PROPS.arch = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.1, w = 380 * s, h = 460 * s, t = 46 * s;
  const d = `M${r1(x - w / 2)},${yb} L${r1(x - w / 2)},${r1(yb - h * .6)} C${r1(x - w / 2)},${r1(yb - h * .9)} ${r1(x - w * .12)},${r1(yb - h)} ${r1(x)},${r1(yb - h * 1.08)} C${r1(x + w * .12)},${r1(yb - h)} ${r1(x + w / 2)},${r1(yb - h * .9)} ${r1(x + w / 2)},${r1(yb - h * .6)} L${r1(x + w / 2)},${yb} L${r1(x + w / 2 - t)},${yb} L${r1(x + w / 2 - t)},${r1(yb - h * .6)} C${r1(x + w / 2 - t)},${r1(yb - h * .84)} ${r1(x + w * .1)},${r1(yb - h * .9)} ${r1(x)},${r1(yb - h * .96)} C${r1(x - w * .1)},${r1(yb - h * .9)} ${r1(x - w / 2 + t)},${r1(yb - h * .84)} ${r1(x - w / 2 + t)},${r1(yb - h * .6)} L${r1(x - w / 2 + t)},${yb} Z`;
  return { layer: o.layer ?? 2, nodes: [A(fx(piece(d, '#b8996a', { card: '#e0cfa4', cw: 6, trim: C.gold, tw: 8, dots: C.goldL })))] };
};
PROPS.banner = (o, S, P, rnd) => {
  const x = X(o, .12), ytop = Y(o, .08), s = SC(o), w = 150 * s, h = (o.h ?? 760) * s, fill = (CLOTH[o.color] || CLOTH.oxblood)[0];
  const d = `M${r1(x - w / 2)},${r1(ytop)} L${r1(x + w / 2)},${r1(ytop)} L${r1(x + w / 2)},${r1(ytop + h)} L${r1(x)},${r1(ytop + h - w * .45)} L${r1(x - w / 2)},${r1(ytop + h)} Z`;
  const em = o.emblem === 'elephant' ? elephantEmblem(x - 10 * s, ytop + h * .4, .95 * s) : o.emblem === 'none' ? '' : `<path d="${star(x, ytop + h * .4, 52 * s, 20 * s, 16)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.6"/><circle cx="${r1(x)}" cy="${r1(ytop + h * .4)}" r="${r1(14 * s)}" fill="#7a2a22" stroke="#e7c574" stroke-width="2"/>`;
  const art = fx(stringLine(x - w / 2 - 10 * s, S.flyY, ytop - 6 * s) + stringLine(x + w / 2 + 10 * s, S.flyY, ytop - 6 * s) + piece(`M${r1(x - w / 2 - 22 * s)},${r1(ytop - 10 * s)} L${r1(x + w / 2 + 22 * s)},${r1(ytop - 10 * s)} L${r1(x + w / 2 + 22 * s)},${r1(ytop + 4 * s)} L${r1(x - w / 2 - 22 * s)},${r1(ytop + 4 * s)} Z`, '#5a3a20', { cw: 4 }) +
    pin(x - w / 2 - 12 * s, ytop - 3 * s, 7) + pin(x + w / 2 + 12 * s, ytop - 3 * s, 7) + piece(d, fill, { trim: C.gold, tw: 12, dots: C.goldL, extra: em }));
  const sw = hangSwing(P, x, [A(art)], 1.4, 3.4, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: sw.anim };
};
function elephantEmblem(x, y, s) {
  return `<g transform="translate(${r1(x)},${r1(y)}) scale(${r1(s * 100) / 100})" stroke="#5f3e12" stroke-width="2"><g fill="url(#goldV)"><path d="M-50,0 C-50,-30 -20,-38 6,-36 C30,-34 44,-24 46,-4 L46,22 L-48,22 Z"/><path d="M-42,14 h14 v34 h-14 Z M-18,14 h14 v34 h-14 Z M14,14 h14 v34 h-14 Z M32,14 h13 v34 h-13 Z"/><path d="M30,-30 C40,-48 66,-48 74,-30 C80,-16 78,0 72,10 C76,26 78,42 70,56 C66,62 58,60 60,54 C66,40 62,26 56,16 C46,10 36,-4 30,-30 Z"/></g><path d="M38,-24 C26,-24 22,-6 28,8 C36,10 44,0 44,-12 Z" fill="#a8762c"/><path d="M64,10 C72,18 82,18 90,12 C84,24 70,26 60,18 Z" fill="#efe4c8"/><circle cx="60" cy="-22" r="2.5" fill="#3b2608" stroke="none"/></g>`;
}
PROPS.torch = (o, S, P, rnd) => {
  const x = X(o, .9), y = Y(o, STAGE.floorY / H + .02), s = SC(o);
  const pole = piece(`M${r1(x - 6 * s)},${r1(y)} L${r1(x + 6 * s)},${r1(y)} L${r1(x + 4 * s)},${r1(y - 150 * s)} L${r1(x - 4 * s)},${r1(y - 150 * s)} Z`, '#3a2416', { cw: 4 }) + piece(`M${r1(x - 34 * s)},${r1(y - 160 * s)} L${r1(x + 34 * s)},${r1(y - 160 * s)} L${r1(x + 22 * s)},${r1(y - 136 * s)} L${r1(x - 22 * s)},${r1(y - 136 * s)} Z`, 'url(#bronze)', { cw: 5 });
  return { layer: o.layer ?? 2, nodes: [liveGlow(x, y - 190 * s, 170 * s, '#ffb24d', .34, P, P + 'g'), A(fx(pole)), flame(x, y - 158 * s, s, P, 'fl')],
    anim: (t, p) => { p[P + 'fl'] = flick(P, 'fl', t, x); p[P + 'g'] = 1 + .08 * Math.sin(t * 9 + x) * Math.sin(t * 5.3); } };
};
PROPS.brazier = PROPS.torch;
PROPS.fire = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, STAGE.floorY / H + .01), s = SC(o) * 1.3;
  let logs = piece(`M${r1(x - 60 * s)},${r1(y)} L${r1(x + 50 * s)},${r1(y - 26 * s)} L${r1(x + 56 * s)},${r1(y - 12 * s)} L${r1(x - 54 * s)},${r1(y + 14 * s)} Z`, '#4a3020', { cw: 4 }) + piece(`M${r1(x + 60 * s)},${r1(y)} L${r1(x - 50 * s)},${r1(y - 26 * s)} L${r1(x - 56 * s)},${r1(y - 12 * s)} L${r1(x + 54 * s)},${r1(y + 14 * s)} Z`, '#5a3a24', { cw: 4 });
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI; logs += piece(ell(x - Math.cos(a) * 70 * s, y + 8 * s, 14 * s, 10 * s), '#5c5444', { cw: 3, sh: false }); }
  return { layer: o.layer ?? 2, nodes: [liveGlow(x, y - 60 * s, 260 * s, '#ff9a3c', .36, P, P + 'g'), A(fx(logs)), flame(x - 18 * s, y - 10 * s, s * .9, P, 'f1'), flame(x + 14 * s, y - 14 * s, s * 1.15, P, 'f2'), flame(x, y - 6 * s, s * .7, P, 'f3')],
    anim: (t, p) => { p[P + 'f1'] = flick(P, 'f1', t, 1); p[P + 'f2'] = flick(P, 'f2', t, 2); p[P + 'f3'] = flick(P, 'f3', t, 3); p[P + 'g'] = 1 + .1 * Math.sin(t * 8) * Math.sin(t * 4.7); } };
};
PROPS.ship = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .62), s = SC(o) * 1.1, w = 420 * s, sailC = o.sail || '#e3d2a9';
  const hull = `M${r1(x - w / 2)},${r1(y - 40 * s)} C${r1(x - w * .4)},${r1(y + 20 * s)} ${r1(x + w * .35)},${r1(y + 30 * s)} ${r1(x + w / 2)},${r1(y - 50 * s)} L${r1(x + w * .42)},${r1(y - 34 * s)} L${r1(x - w * .44)},${r1(y - 26 * s)} Z`;
  const mast = `M${r1(x - 5 * s)},${r1(y - 30 * s)} L${r1(x + 5 * s)},${r1(y - 30 * s)} L${r1(x + 4 * s)},${r1(y - 330 * s)} L${r1(x - 4 * s)},${r1(y - 330 * s)} Z`;
  const sail = `M${r1(x - 130 * s)},${r1(y - 300 * s)} L${r1(x + 130 * s)},${r1(y - 300 * s)} C${r1(x + 150 * s)},${r1(y - 200 * s)} ${r1(x + 140 * s)},${r1(y - 120 * s)} ${r1(x + 130 * s)},${r1(y - 80 * s)} L${r1(x - 130 * s)},${r1(y - 80 * s)} C${r1(x - 120 * s)},${r1(y - 140 * s)} ${r1(x - 120 * s)},${r1(y - 220 * s)} ${r1(x - 130 * s)},${r1(y - 300 * s)} Z`;
  let oars = ''; for (let i = 0; i < 6; i++) { const ox = x - w * .3 + i * w * .12; oars += `<path d="M${r1(ox)},${r1(y - 14 * s)} L${r1(ox - 30 * s)},${r1(y + 50 * s)}" stroke="#5a3a20" stroke-width="${r1(5 * s)}"/>`; }
  const art = fx(oars + piece(mast, '#5a3a20', { cw: 4 }) + piece(sail, sailC, { trim: C.oxblood, tw: 10, extra: `<path d="M${r1(x - 128 * s)},${r1(y - 190 * s)} H${r1(x + 140 * s)}" stroke="${C.oxblood}" stroke-width="6"/><circle cx="${r1(x)}" cy="${r1(y - 190 * s)}" r="${r1(34 * s)}" fill="none" stroke="${C.gold}" stroke-width="5"/>` }) +
    piece(hull, '#5a3a24', { trim: C.gold, tw: 7, extra: `<path d="M${r1(x - w * .44)},${r1(y - 14 * s)} C${r1(x)},${r1(y)} ${r1(x + w * .3)},${r1(y - 4 * s)} ${r1(x + w * .46)},${r1(y - 30 * s)}" fill="none" stroke="#2b1a0e" stroke-width="3"/>` }) +
    piece(`M${r1(x + w / 2)},${r1(y - 50 * s)} C${r1(x + w / 2 + 30 * s)},${r1(y - 80 * s)} ${r1(x + w / 2 + 20 * s)},${r1(y - 120 * s)} ${r1(x + w / 2 - 4 * s)},${r1(y - 110 * s)} C${r1(x + w / 2 + 6 * s)},${r1(y - 90 * s)} ${r1(x + w / 2 - 6 * s)},${r1(y - 64 * s)} ${r1(x + w * .42)},${r1(y - 34 * s)} Z`, 'url(#goldV)', { cw: 5 }));
  return { layer: o.layer ?? 1, nodes: [J(P + 'bob', x, y, 0, [A(art)])], anim: (t, p) => { p[P + 'bob'] = { a: 2.2 * Math.sin(2 * Math.PI * t / 3.2), y: 6 * U * Math.sin(2 * Math.PI * t / 2.4) }; } };
};
PROPS.boat = PROPS.ship;
PROPS.throne = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.25;
  const back = `M${r1(x - 70 * s)},${r1(yb - 110 * s)} L${r1(x - 70 * s)},${r1(yb - 330 * s)} C${r1(x - 70 * s)},${r1(yb - 390 * s)} ${r1(x + 70 * s)},${r1(yb - 390 * s)} ${r1(x + 70 * s)},${r1(yb - 330 * s)} L${r1(x + 70 * s)},${r1(yb - 110 * s)} Z`;
  const seat = `M${r1(x - 100 * s)},${r1(yb - 130 * s)} L${r1(x + 100 * s)},${r1(yb - 130 * s)} L${r1(x + 96 * s)},${r1(yb - 96 * s)} L${r1(x - 96 * s)},${r1(yb - 96 * s)} Z`;
  const legs = `M${r1(x - 92 * s)},${r1(yb - 96 * s)} L${r1(x - 70 * s)},${r1(yb - 96 * s)} L${r1(x - 74 * s)},${r1(yb)} L${r1(x - 96 * s)},${r1(yb)} Z M${r1(x + 70 * s)},${r1(yb - 96 * s)} L${r1(x + 92 * s)},${r1(yb - 96 * s)} L${r1(x + 96 * s)},${r1(yb)} L${r1(x + 74 * s)},${r1(yb)} Z`;
  return { layer: o.layer ?? 2, nodes: [A(fx(piece(back, fabric('lozenge', o.color || 'oxblood'), { trim: C.gold, tw: 12, dots: C.goldL, extra: `<path d="${star(x, yb - 300 * s, 30 * s, 12 * s, 12)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.4"/>` }) + piece(legs, 'url(#goldV)', { cw: 5 }) + piece(seat, 'url(#goldV)', { cw: 5 }) +
    piece(ell(x - 82 * s, yb - 140 * s, 16 * s, 16 * s), 'url(#goldV)', { cw: 4 }) + piece(ell(x + 82 * s, yb - 140 * s, 16 * s, 16 * s), 'url(#goldV)', { cw: 4 })))] };
};
PROPS.chains = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .5), s = SC(o), n = o.links ?? 9, nodes = [];
  let art = stringLine(x, S.flyY, y - 10 * s, .5);
  for (let i = 0; i < n; i++) { const cy = y + i * 26 * s; art += i % 2 ? piece(ell(x, cy, 6 * s, 15 * s), 'none', { card: '#8d8676', cw: 9 * s, sh: false, tex: false, ew: 2, extra: '' }) : piece(ell(x, cy, 13 * s, 15 * s), 'none', { card: '#bdb5a2', cw: 9 * s, sh: false, tex: false, ew: 2 }); }
  art += piece(`M${r1(x - 30 * s)},${r1(y + n * 26 * s)} C${r1(x - 30 * s)},${r1(y + n * 26 * s + 40 * s)} ${r1(x + 30 * s)},${r1(y + n * 26 * s + 40 * s)} ${r1(x + 30 * s)},${r1(y + n * 26 * s)} L${r1(x + 20 * s)},${r1(y + n * 26 * s)} C${r1(x + 20 * s)},${r1(y + n * 26 * s + 26 * s)} ${r1(x - 20 * s)},${r1(y + n * 26 * s + 26 * s)} ${r1(x - 20 * s)},${r1(y + n * 26 * s)} Z`, 'url(#steel)', { cw: 4 });
  const sw = hangSwing(P, x, [A(fx(art))], 2.4, 2.8, rnd);
  return { layer: o.layer === 3 ? 3 : 'hang', nodes: [sw.node], anim: sw.anim };
};
PROPS.lamp = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .3), s = SC(o) * 1.2;
  const body = piece(`M${r1(x - 40 * s)},${r1(y)} C${r1(x - 40 * s)},${r1(y - 40 * s)} ${r1(x + 40 * s)},${r1(y - 40 * s)} ${r1(x + 40 * s)},${r1(y)} C${r1(x + 30 * s)},${r1(y + 50 * s)} ${r1(x - 30 * s)},${r1(y + 50 * s)} ${r1(x - 40 * s)},${r1(y)} Z`, 'url(#goldV)', { cw: 5, extra: `<path d="M${r1(x - 30 * s)},${r1(y)} H${r1(x + 30 * s)}" stroke="#8a5f1f" stroke-width="3"/><path d="M${r1(x - 20 * s)},${r1(y + 14 * s)} l6,-8 6,8 6,-8 6,8 6,-8 6,8" fill="none" stroke="#f3cd7a" stroke-width="2"/>` }) +
    piece(`M${r1(x - 8 * s)},${r1(y + 36 * s)} L${r1(x + 8 * s)},${r1(y + 36 * s)} L${r1(x)},${r1(y + 64 * s)} Z`, 'url(#goldV)', { cw: 3 });
  const sw = hangSwing(P, x, [liveGlow(x, y - 40 * s, 200 * s, '#ffc46a', .3, P, P + 'g'), A(fx(`<path d="M${r1(x)},${r1(S.flyY)} V${r1(y - 34 * s)} M${r1(x - 30 * s)},${r1(y - 20 * s)} L${r1(x)},${r1(y - 70 * s)} L${r1(x + 30 * s)},${r1(y - 20 * s)}" stroke="#c9a050" stroke-width="2" fill="none" opacity=".8"/>` + body)), flame(x, y - 30 * s, s * .45, P, 'fl')], 2, 3.2, rnd);
  return { layer: 'hang', nodes: [sw.node], anim: (t, p) => { sw.anim(t, p); p[P + 'fl'] = flick(P, 'fl', t, 4); p[P + 'g'] = 1 + .07 * Math.sin(t * 8.3) * Math.sin(t * 4.1); } };
};
PROPS.camp = (o, S, P, rnd) => {
  const y = Y(o, STAGE.floorY / H - .2), tone = o.tone || '#1f2321'; let s = '', fires = [];
  for (let i = 0; i < 14; i++) {
    const x = STAGE.xl + 60 * U + i * 118 * U + rnd() * 40 * U, h = (34 + rnd() * 26) * U, w = h * 1.3;
    s += `<path d="M${r1(x - w / 2)},${r1(y)} L${r1(x)},${r1(y - h)} L${r1(x + w / 2)},${r1(y)} Z M${r1(x)},${r1(y - h)} L${r1(x)},${r1(y - h - 22 * U)} L${r1(x + 16 * U)},${r1(y - h - 16 * U)} L${r1(x)},${r1(y - h - 12 * U)}" fill="${tone}"/>`;
    if (i % 2 === 0) fires.push([x + w * .7, y - 6 * U]);
  }
  if (o.elephants) for (let i = 0; i < (o.elephants === true ? 5 : o.elephants); i++) { const x = STAGE.xl + 200 * U + i * 330 * U + rnd() * 60 * U, sc = .16 * U; s += `<g transform="translate(${r1(x)},${r1(y - 40 * sc * 6)}) scale(${sc})" fill="${tone}"><path d="M-250,-20 C-262,-120 -200,-190 -100,-198 C-20,-204 80,-200 150,-176 C210,-156 250,-110 290,-60 C320,-10 330,60 320,140 L300,140 C300,80 290,30 260,10 C236,40 222,70 200,96 L200,230 L150,230 L150,110 L-140,110 L-140,230 L-190,230 L-190,100 C-232,88 -248,40 -250,-20 Z"/></g>`; }
  const glows = fires.map(([fx_, fy], i) => Lv((ctx, pose) => { const k = .75 + .25 * Math.sin((pose._t || 0) * 9 + i * 1.7) * Math.sin((pose._t || 0) * 5.3 + i); const g = ctx.createRadialGradient(fx_, fy, 0, fx_, fy, 34 * U); g.addColorStop(0, `rgba(255,207,110,${.75 * k})`); g.addColorStop(.4, `rgba(240,154,58,${.25 * k})`); g.addColorStop(1, 'rgba(240,154,58,0)'); ctx.fillStyle = g; ctx.fillRect(fx_ - 34 * U, fy - 34 * U, 68 * U, 68 * U); ctx.fillStyle = `rgba(246,199,102,${k})`; ctx.beginPath(); ctx.moveTo(fx_ - 5 * U, fy + 4 * U); ctx.quadraticCurveTo(fx_, fy - 16 * U, fx_ + 5 * U, fy + 4 * U); ctx.fill(); }));
  return { layer: 0, nodes: [A(`<g opacity=".85" filter="url(#haze)">${s}</g>`), ...glows] };
};
PROPS.army = (o, S, P, rnd) => {
  const y = Y(o, STAGE.floorY / H - .12), tone = o.tone || '#262420'; let s = '';
  for (let i = 0; i < 46; i++) { const x = STAGE.xl + rnd() * (STAGE.xr - STAGE.xl), a = (rnd() - .5) * 14, h = (110 + rnd() * 80) * U; s += `<path transform="rotate(${r1(a)} ${r1(x)} ${r1(y)})" d="M${r1(x - 1.6 * U)},${r1(y)} L${r1(x - 1.6 * U)},${r1(y - h)} L${r1(x)},${r1(y - h - 16 * U)} L${r1(x + 1.6 * U)},${r1(y - h)} L${r1(x + 1.6 * U)},${r1(y)} Z"/>`; }
  for (let i = 0; i < 30; i++) { const x = STAGE.xl + i * (STAGE.xr - STAGE.xl) / 30 + rnd() * 20 * U, r = (14 + rnd() * 6) * U; s += `<path d="M${r1(x - r)},${r1(y)} C${r1(x - r)},${r1(y - r * 2.6)} ${r1(x + r)},${r1(y - r * 2.6)} ${r1(x + r)},${r1(y)} Z"/><path d="M${r1(x - r * 1.2)},${r1(y + 30 * U)} L${r1(x - r * 1.1)},${r1(y)} L${r1(x + r * 1.1)},${r1(y)} L${r1(x + r * 1.2)},${r1(y + 30 * U)} Z"/>`; }
  return { layer: o.layer ?? 0, static: (o.layer ?? 0) === 0, nodes: [A(`<g fill="${tone}" opacity=".9" filter="url(#haze)">${s}</g>`)] };
};
PROPS.spears = PROPS.army;
PROPS.smoke = (o, S, P, rnd) => {
  const cols = [], n = o.count ?? 4;
  for (let i = 0; i < n; i++) cols.push([STAGE.xl + (i + .5) / n * (STAGE.xr - STAGE.xl) + rnd() * 80 * U, (30 + rnd() * 20) * U, rnd() * 6]);
  return { layer: o.layer ?? 0, nodes: [Lv((ctx, pose) => { const t = pose._t || 0; ctx.save(); ctx.filter = `blur(${18 * U}px)`; ctx.strokeStyle = o.color || '#8b7d63'; ctx.lineCap = 'round';
    for (const [x, w, ph] of cols) { ctx.globalAlpha = .13; ctx.lineWidth = w; ctx.beginPath(); const yb = Y(o, .62); ctx.moveTo(x, yb); ctx.bezierCurveTo(x - 30 * U + 20 * U * Math.sin(t * .6 + ph), yb - 120 * U, x + 40 * U, yb - 220 * U, x + 20 * U * Math.sin(t * .5 + ph), yb - 340 * U); ctx.bezierCurveTo(x - 30 * U, yb - 420 * U, x + 20 * U, yb - 480 * U, x + 10 * U + 30 * U * Math.sin(t * .4 + ph), yb - 560 * U); ctx.stroke(); }
    ctx.restore(); })] };
};
// rain: cut-paper drops sliding down hanging strings + slanting paper strips falling over the whole stage
// (two depths). opts: count (strings, 12), strips (70), slant (deg, 14; negative = other way), heavy (bool),
// lightning (true | [t1, t2..] shot-local seconds): adds a bolt on a string + a sky flash at those times.
PROPS.rain = (o, S, P, rnd) => {
  const n = o.count ?? 12, strings = [], heavy = !!o.heavy, slant = (o.slant ?? 14) * Math.PI / 180;
  for (let i = 0; i < n; i++) { const x = STAGE.xl * .3 + rnd() * (W * 1.3), yEnd = (.25 + rnd() * .3) * H; strings.push([x, yEnd]); }
  const art = strings.map(([x, ye]) => stringLine(x, S.flyY, ye, .28)).join('');
  const dropShape = (ctx, x, y, s) => { ctx.beginPath(); ctx.moveTo(x, y - 9 * s); ctx.bezierCurveTo(x + 5 * s, y - 1 * s, x + 5 * s, y + 5 * s, x, y + 5 * s); ctx.bezierCurveTo(x - 5 * s, y + 5 * s, x - 5 * s, y - 1 * s, x, y - 9 * s); ctx.fill(); };
  const r2 = mulberry(77 + (o.seed || 0)), strips = [];
  const nS = o.strips ?? o.streaks ?? (heavy ? 120 : 80);
  for (let i = 0; i < nS; i++) { const far = i % 3 === 0; strips.push({ x: r2(), y: r2(), len: (far ? 44 : 64 + r2() * 40) * U, wd: (far ? 3.4 : 5.2) * U, sp: (far ? 700 : 1000 + r2() * 400) * U, a: far ? .36 : .72 }); }
  const sx = Math.sin(slant), cy = Math.cos(slant), tn = Math.tan(slant), bx0 = STAGE.xl + Math.min(0, H * 1.3 * tn), spanX = (STAGE.xr - STAGE.xl) + Math.abs(H * 1.3 * tn);
  const live = Lv((ctx, pose) => { const t = pose._t || 0; ctx.fillStyle = 'rgba(217,224,216,.62)';
    strings.forEach(([x, ye], i) => { for (let k = 0; k < 5; k++) { const span = ye - 140 * U, ph = ((t * .35 + k / 5 + i * .13) % 1), y = 140 * U + ph * span; dropShape(ctx, x, y, U * 1.1); } });
    // slanting paper strips: a light sliver with a darker cut edge, moving along the slant
    for (const st of strips) {
      const d = (st.y * H * 1.3 + t * st.sp) % (H * 1.3), x = bx0 + st.x * spanX - d * tn, y = d - H * .15;
      const ex = -sx * st.len, ey = cy * st.len, nx = cy * st.wd / 2, ny = sx * st.wd / 2;
      ctx.beginPath(); ctx.moveTo(x - nx, y - ny); ctx.lineTo(x + ex - nx * .4, y + ey - ny * .4); ctx.lineTo(x + ex + nx * .4, y + ey + ny * .4); ctx.lineTo(x + nx, y + ny); ctx.closePath();
      ctx.fillStyle = `rgba(222,228,224,${st.a})`; ctx.fill(); ctx.strokeStyle = `rgba(30,32,36,${st.a * .5})`; ctx.lineWidth = 1; ctx.stroke();
    } });
  const out = { layer: o.layer ?? 3, nodes: [A(art), live] };
  if (o.lightning) {
    const at = Array.isArray(o.lightning) ? o.lightning : [0.5, 2.0];
    const lt = PROPS.lightning({ x: o.bolt_x ?? .72, y: .08, at }, S, P + 'lt.', rnd);
    out.flash = lt.flash; out.extra = [lt];
  }
  return out;
};
PROPS.storm = (o, S, P, rnd) => PROPS.rain({ heavy: true, lightning: true, ...o }, S, P, rnd);
PROPS.lightning = (o, S, P, rnd) => {
  const x = X(o, .7), y = Y(o, .1), s = SC(o) * 1.2, at = o.at || [0.4, 1.9];
  let d = `M${r1(x)},${r1(y)}`, cx = x, cy = y; for (let i = 0; i < 6; i++) { cx += (i % 2 ? 40 : -50) * s; cy += 70 * s; d += ` L${r1(cx)},${r1(cy)}`; }
  d += ` L${r1(cx - 10 * s)},${r1(cy + 60 * s)} L${r1(cx + 24 * s)},${r1(cy - 20 * s)}`; for (let i = 5; i >= 0; i--) { cx += (i % 2 ? -40 : 50) * s * .96 + 6 * s; cy -= 70 * s; d += ` L${r1(cx)},${r1(cy)}`; } d += ' Z';
  const flash = t => { let v = 0; for (const a of at) { const dt = t - a; if (dt >= 0 && dt < .5) v = Math.max(v, dt < .08 ? 1 : dt < .16 ? .35 : dt < .22 ? .9 : Math.max(0, 1 - (dt - .22) / .28) * .5); } return v; };
  return { layer: 'hang', flash, nodes: [J(P + 'bolt', x, y, 0, [A(fx(stringLine(x, S.flyY, y, .4) + piece(d, '#f6efc8', { card: '#fffbe0', cw: 6, sh: false })))])], anim: (t, p) => { p[P + 'bolt'] = { o: flash(t) }; } };
};
PROPS.ground_mist = (o, S, P, rnd) => ({ layer: o.layer ?? 2, nodes: [Lv((ctx, pose) => { const t = pose._t || 0, y = Y(o, STAGE.floorY / H); const g = ctx.createLinearGradient(0, y - 120 * U, 0, y + 60 * U); g.addColorStop(0, 'rgba(200,200,190,0)'); g.addColorStop(.6, 'rgba(200,200,190,.12)'); g.addColorStop(1, 'rgba(200,200,190,0)'); ctx.fillStyle = g; ctx.fillRect(STAGE.xl + 30 * U * Math.sin(t * .4), y - 120 * U, STAGE.xr - STAGE.xl, 180 * U); })] });
const PROP_ALIAS = { suns: 'sun', moons: 'moon', cloud_row: 'clouds', river_waves: 'river', trees: 'tree', desert: 'dunes', desert_dunes: 'dunes', gate: 'city_gate', citygate: 'city_gate', hall: 'palace', court: 'palace', darbar: 'palace', flag: 'banner', torches: 'torch', bonfire: 'fire', campfire: 'fire', chain: 'chains', oil_lamp: 'lamp', mist: 'ground_mist', stage: 'floor', mountain_range: 'mountains' };
