// puppet-stage MYTHOLOGY PACK 2 (sets): Kshir Sagar (the ocean of milk), Kailash, the palace door at night
// (Ram's door, where Hanuman stands guard and Yama arrives) and the lotus lake (Gajendra). Plus four skies.
// Each piece returns { layer, nodes, anim?, ground?, extra? } like library/props.js; front water/milk comes as an
// `extra` piece on layer 3 so it passes in front of the cast's feet.
'use strict';
Object.assign(SKIES, {
  kshir: { top: '#141a2c', mid: '#2c3858', hor: '#d6ccb2', bot: '#1c1c22', glow: '#fff1c8', ga: .9, gr: .62, gy: .58, stars: 46, haze: '#3a3c4c' },
  kailash: { top: '#0c1222', mid: '#23304e', hor: '#8fa0c0', bot: '#0b0d13', glow: '#e4ecff', ga: .55, gr: .5, stars: 70, haze: '#1c2436', cool: true },
  lotus: { top: '#152424', mid: '#2c4a42', hor: '#cdb87e', bot: '#101814', glow: '#ffe2a0', ga: .74, gr: .55, stars: 0, haze: '#2a3a30' },
});
Object.assign(SKY_ALIAS, { kshir_sagar: 'kshir', milk: 'kshir', vaikuntha: 'kshir', himalaya_night: 'kailash', snow: 'kailash', lake: 'lotus' });

function waveRow(y, amp, wl, h, ph) { // a scalloped strip across the whole stage
  const x0 = STAGE.xl - 160, x1 = STAGE.xr + 160; let d = `M${r1(x0)},${r1(y + h)} L${r1(x0)},${r1(y)}`;
  for (let x = x0; x < x1; x += wl) d += ` Q${r1(x + wl * .25)},${r1(y - amp)} ${r1(x + wl * .5)},${r1(y)} Q${r1(x + wl * .75)},${r1(y + amp * .35)} ${r1(x + wl)},${r1(y)}`;
  return d + ` L${r1(x1)},${r1(y + h)} Z`;
}
function crestDots(y, wl, amp, col) { let s = ''; for (let x = STAGE.xl - 160; x < STAGE.xr + 160; x += wl) s += `<circle cx="${r1(x + wl * .25)}" cy="${r1(y - amp + 6 * U)}" r="${r1(4 * U)}" fill="${col}" stroke="#a8946a" stroke-width="1"/>`; return s; }
function floatLotus(x, y, s, open = true) {
  let a = piece(`M${r1(x - 46 * s)},${r1(y)} C${r1(x - 46 * s)},${r1(y - 18 * s)} ${r1(x + 46 * s)},${r1(y - 18 * s)} ${r1(x + 46 * s)},${r1(y)} C${r1(x + 30 * s)},${r1(y + 10 * s)} ${r1(x - 30 * s)},${r1(y + 10 * s)} ${r1(x - 46 * s)},${r1(y)} Z`, '#4f6a32', { cw: 3, extra: `<path d="M${r1(x)},${r1(y - 6 * s)} L${r1(x + 30 * s)},${r1(y - 12 * s)}" stroke="#2b3a1c" stroke-width="1.4"/>` });
  if (open) for (const [dx, c] of [[-22, '#c9647e'], [22, '#c9647e'], [-11, '#e08aa0'], [11, '#e08aa0'], [0, '#f0a8b8']]) a += piece(`M${r1(x + dx * s * .3)},${r1(y - 4 * s)} C${r1(x + dx * s - 10 * s)},${r1(y - 16 * s)} ${r1(x + dx * s - 6 * s)},${r1(y - 34 * s)} ${r1(x + dx * s)},${r1(y - 42 * s)} C${r1(x + dx * s + 6 * s)},${r1(y - 34 * s)} ${r1(x + dx * s + 10 * s)},${r1(y - 16 * s)} ${r1(x + dx * s * .3)},${r1(y - 4 * s)} Z`, c, { cw: 3, ew: 1.4, sh: false });
  else a += piece(`M${r1(x)},${r1(y - 2 * s)} C${r1(x - 12 * s)},${r1(y - 18 * s)} ${r1(x - 6 * s)},${r1(y - 38 * s)} ${r1(x)},${r1(y - 46 * s)} C${r1(x + 6 * s)},${r1(y - 38 * s)} ${r1(x + 12 * s)},${r1(y - 18 * s)} ${r1(x)},${r1(y - 2 * s)} Z`, '#e08aa0', { cw: 3, ew: 1.4, sh: false });
  return a;
}

// ---------- Kshir Sagar: rows of milk-white waves edged in gold, a soft light over them; front rows pass before the cast ----------
PROPS.milk_ocean = (o, S, P, rnd) => {
  const y0 = Y(o, .6), cols = ['#d9ceb4', '#e6dcc4', '#efe7d4', '#f6f0e2'], back = [], front = [], anim = [];
  for (let i = 0; i < 7; i++) {
    const y = y0 + i * 52 * U, wl = (130 + 26 * i) * U, amp = (10 + 3 * i) * U, col = cols[Math.min(3, Math.floor(i * .6))];
    const n = J(P + 'w' + i, 0, 0, 0, [A(fx(piece(waveRow(y, amp, wl, H - y + 40 * U), col, { card: '#fffaf0', cw: 5, extra: `<path d="${waveRow(y + 10 * U, amp * .6, wl, 0)}" fill="none" stroke="#c8a860" stroke-width="2" opacity=".7"/>` + crestDots(y, wl, amp, '#fffaf0') })))]);
    (i < 3 ? back : front).push(n); const ph = rnd() * 6;
    anim.push((t, p) => { p[P + 'w' + i] = { x: 14 * U * Math.sin(2 * Math.PI * t / (4.2 + i * .5) + ph), y: 3 * U * Math.sin(2 * Math.PI * t / 3.1 + ph) }; });
  }
  const lot = []; if (o.lotus !== false) for (const [fx0, k] of [[.12, 1], [.86, 1], [.3, 0], [.7, 0]]) lot.push(A(fx(floatLotus(fx0 * W, y0 + (3.4 + k * 1.6) * 52 * U, .9 * U, !!k))));
  const glow = Lv(ctx => { const g = ctx.createLinearGradient(0, y0 - 220 * U, 0, y0 + 60 * U); g.addColorStop(0, 'rgba(255,244,214,0)'); g.addColorStop(.7, 'rgba(255,244,214,.22)'); g.addColorStop(1, 'rgba(255,244,214,0)'); ctx.fillStyle = g; ctx.fillRect(STAGE.xl, y0 - 220 * U, STAGE.xr - STAGE.xl, 280 * U); });
  const run = (t, p) => anim.forEach(f => f(t, p));
  return { layer: 1, ground: true, fore: true, nodes: [glow, ...back], anim: run, extra: [{ layer: 3, nodes: [...front, ...lot], anim: run }] };
};

// ---------- Kailash: the four-faced snow peak with its banded south face, lesser peaks, pines, a snowy ledge ----------
PROPS.kailash = (o, S, P, rnd) => {
  // a broad, round-shouldered pyramid of dark rock with a snow cap, the horizontal snow bands of its south face and the
  // vertical cleft down the middle; lesser peaks either side, snowy pines and a snow ledge for the cast
  const x = X(o, .5), top = Y(o, .2), base = STAGE.floorY - 60 * U, w = 900 * SC(o), h = base - top;
  const outline = (k = 1) => `M${r1(x - w * .5 * k)},${r1(base)} L${r1(x - w * .17)},${r1(top + h * .14)} C${r1(x - w * .11)},${r1(top - h * .01)} ${r1(x + w * .11)},${r1(top - h * .01)} ${r1(x + w * .17)},${r1(top + h * .14)} L${r1(x + w * .5 * k)},${r1(base)} Z`;
  const shadow = `M${r1(x + w * .02)},${r1(top)} C${r1(x + w * .1)},${r1(top)} ${r1(x + w * .12)},${r1(top + h * .06)} ${r1(x + w * .17)},${r1(top + h * .14)} L${r1(x + w * .5)},${r1(base)} L${r1(x + w * .06)},${r1(base)} Z`;
  let cap = `M${r1(x - w * .17)},${r1(top + h * .14)} C${r1(x - w * .11)},${r1(top - h * .01)} ${r1(x + w * .11)},${r1(top - h * .01)} ${r1(x + w * .17)},${r1(top + h * .14)} L${r1(x + w * .22)},${r1(top + h * .26)}`;
  for (let i = 0; i <= 10; i++) { const f = i / 10, xx = x + w * .22 - f * w * .44, yy = top + h * (.26 + (i % 2 ? .07 : 0) + .04 * Math.sin(f * 9)); cap += ` L${r1(xx)},${r1(yy)}`; }
  cap += ' Z';
  let bands = ''; for (let i = 0; i < 5; i++) { const f = .38 + i * .1, yy = top + h * f, half = w * (.17 + (.5 - .17) * (f - .14) / .86) * .78; bands += `<path d="M${r1(x - half)},${r1(yy + 6 * U)} C${r1(x - half * .4)},${r1(yy - 6 * U)} ${r1(x + half * .4)},${r1(yy - 6 * U)} ${r1(x + half)},${r1(yy + 6 * U)}" stroke="#e9eef6" stroke-width="${r1((9 - i) * U)}" fill="none" opacity="${.85 - i * .08}" stroke-linecap="round"/>`; }
  const cleft = `<path d="M${r1(x - 3 * U)},${r1(top + h * .3)} C${r1(x - 10 * U)},${r1(top + h * .5)} ${r1(x + 6 * U)},${r1(top + h * .7)} ${r1(x - 2 * U)},${r1(base)}" stroke="#e9eef6" stroke-width="${r1(10 * U)}" fill="none" opacity=".75"/>`;
  const main = piece(outline(), '#5e6b86', { cw: 7, card: '#dfe8f4', extra: `<path d="${shadow}" fill="#3f4a62"/>` + bands + cleft + `<path d="${cap}" fill="#f2f6fb" stroke="#a8b4c8" stroke-width="2"/>` + `<path d="M${r1(x + w * .02)},${r1(top)} C${r1(x + w * .1)},${r1(top)} ${r1(x + w * .12)},${r1(top + h * .06)} ${r1(x + w * .17)},${r1(top + h * .14)} L${r1(x + w * .2)},${r1(top + h * .24)} L${r1(x + w * .06)},${r1(top + h * .3)} Z" fill="#cdd6e4" opacity=".9"/>` });
  const side = (cx, hh, ww, c1, c2) => piece(`M${r1(cx)},${r1(base - hh)} L${r1(cx - ww)},${r1(base)} L${r1(cx + ww)},${r1(base)} Z`, c1, { cw: 5, card: '#dfe8f4', extra: `<path d="M${r1(cx)},${r1(base - hh)} L${r1(cx + ww * .2)},${r1(base)} L${r1(cx + ww)},${r1(base)} Z" fill="${c2}"/><path d="M${r1(cx)},${r1(base - hh)} L${r1(cx - ww * .22)},${r1(base - hh * .66)} L${r1(cx - ww * .04)},${r1(base - hh * .74)} L${r1(cx + ww * .1)},${r1(base - hh * .62)} L${r1(cx + ww * .2)},${r1(base - hh * .7)} Z" fill="#eef3f9"/>` });
  const peaks = side(x - w * .6, 300 * U, 260 * U, '#4c5874', '#343e54') + side(x + w * .62, 280 * U, 270 * U, '#4c5874', '#343e54');
  let pines = ''; for (let i = 0; i < 16; i++) { const px = STAGE.xl + (i + .5) * (STAGE.xr - STAGE.xl) / 16 + (rnd() - .5) * 30 * U, ph = (90 + rnd() * 70) * U, py = base + 30 * U + rnd() * 20 * U; pines += `<path d="M${r1(px)},${r1(py - ph)} L${r1(px - ph * .28)},${r1(py)} L${r1(px + ph * .28)},${r1(py)} Z" fill="${rnd() > .5 ? '#1e2e2c' : '#24363a'}" stroke="#0c1414" stroke-width="2"/><path d="M${r1(px)},${r1(py - ph)} L${r1(px - ph * .12)},${r1(py - ph * .45)} L${r1(px + ph * .1)},${r1(py - ph * .5)} Z" fill="#e4ecf4" opacity=".8"/>`; }
  const ledge = piece(`M${r1(STAGE.xl - 80)},${r1(STAGE.floorY - 14 * U)} C${r1(W * .3)},${r1(STAGE.floorY - 30 * U)} ${r1(W * .7)},${r1(STAGE.floorY - 30 * U)} ${r1(STAGE.xr + 80)},${r1(STAGE.floorY - 14 * U)} L${r1(STAGE.xr + 80)},${r1(H * 1.1)} L${r1(STAGE.xl - 80)},${r1(H * 1.1)} Z`, '#dfe6ee', { cw: 6, card: '#ffffff', extra:
    `<path d="M${r1(STAGE.xl)},${r1(STAGE.floorY + 40 * U)} C${r1(W * .3)},${r1(STAGE.floorY + 30 * U)} ${r1(W * .7)},${r1(STAGE.floorY + 50 * U)} ${r1(STAGE.xr)},${r1(STAGE.floorY + 36 * U)}" stroke="#a8b4c8" stroke-width="3" fill="none"/>` +
    [[.14, 70], [.86, 60], [.62, 40]].map(([fx0, r]) => `<path d="${ell(fx0 * W, STAGE.floorY + 70 * U, r * U, r * .45 * U)}" fill="#8a96aa" stroke="#4a5468" stroke-width="2"/><path d="${ell(fx0 * W, STAGE.floorY + 60 * U, r * .8 * U, r * .24 * U)}" fill="#f2f6fa"/>`).join('') });
  return { layer: 0, static: true, ground: true, nodes: [A(fx(peaks + main + pines))], extra: [{ layer: 1, ground: true, fore: true, nodes: [A(fx(ledge))] }] };
};

// ---------- the palace door at night: carved teak doors with brass studs under a toran, lamps either side, steps ----------
PROPS.palace_door = (o, S, P, rnd) => {
  const x = X(o, .5), yb = STAGE.floorY, s = SC(o), dw = 300 * s, dh = 640 * s, top = yb - dh;
  const wall = piece(`M${r1(STAGE.xl - 80)},${r1(-H * .2)} L${r1(STAGE.xr + 80)},${r1(-H * .2)} L${r1(STAGE.xr + 80)},${r1(yb)} L${r1(STAGE.xl - 80)},${r1(yb)} Z`, '#3a1c16', { card: false, sh: false, extra:
    Array.from({ length: 22 }, (_, i) => `<path d="M${r1(STAGE.xl - 80)},${r1(yb - i * 64 * U)} H${r1(STAGE.xr + 80)}" stroke="#2a120e" stroke-width="2"/>`).join('') });
  let pil = ''; for (const dx of [-1, 1]) { const px = x + dx * (dw * .5 + 120 * s); pil += piece(`M${r1(px - 34 * s)},${r1(top - 120 * s)} L${r1(px + 34 * s)},${r1(top - 120 * s)} L${r1(px + 34 * s)},${r1(yb)} L${r1(px - 34 * s)},${r1(yb)} Z`, '#6a3a22', { trim: '#c98f3a', tw: 5, extra: `<path d="M${r1(px)},${r1(top - 100 * s)} V${r1(yb - 20 * s)}" stroke="#4a2414" stroke-width="${r1(8 * s)}"/>` + [0, 1, 2, 3].map(k => `<path d="M${r1(px - 34 * s)},${r1(top + k * 160 * s)} H${r1(px + 34 * s)}" stroke="#c98f3a" stroke-width="4"/>`).join('') }) + piece(`M${r1(px - 52 * s)},${r1(top - 150 * s)} L${r1(px + 52 * s)},${r1(top - 150 * s)} L${r1(px + 40 * s)},${r1(top - 116 * s)} L${r1(px - 40 * s)},${r1(top - 116 * s)} Z`, 'url(#goldV)', { cw: 4 }); }
  const frame = piece(`M${r1(x - dw * .5 - 44 * s)},${r1(yb)} L${r1(x - dw * .5 - 44 * s)},${r1(top - 20 * s)} C${r1(x - dw * .4)},${r1(top - 140 * s)} ${r1(x + dw * .4)},${r1(top - 140 * s)} ${r1(x + dw * .5 + 44 * s)},${r1(top - 20 * s)} L${r1(x + dw * .5 + 44 * s)},${r1(yb)} Z`, '#8a5a2a', { trim: 'url(#goldV)', tw: 12, extra:
    `<path d="M${r1(x - dw * .5 - 30 * s)},${r1(yb)} L${r1(x - dw * .5 - 30 * s)},${r1(top - 14 * s)} C${r1(x - dw * .38)},${r1(top - 120 * s)} ${r1(x + dw * .38)},${r1(top - 120 * s)} ${r1(x + dw * .5 + 30 * s)},${r1(top - 14 * s)} L${r1(x + dw * .5 + 30 * s)},${r1(yb)}" stroke="#d8a443" stroke-width="3" fill="none" stroke-dasharray="0.1 10" stroke-linecap="round"/>` });
  const leaf = (sg) => { const x0 = sg < 0 ? x - dw * .5 : x + 3 * s, x1 = sg < 0 ? x - 3 * s : x + dw * .5; let st = ''; for (let r = 0; r < 7; r++) for (let c = 0; c < 3; c++) st += `<circle cx="${r1(x0 + (c + .5) * (x1 - x0) / 3)}" cy="${r1(top + 40 * s + r * 86 * s)}" r="${r1(6 * s)}" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`;
    return piece(`M${r1(x0)},${r1(yb)} L${r1(x0)},${r1(top)} L${r1(x1)},${r1(top)} L${r1(x1)},${r1(yb)} Z`, '#4a2a16', { trim: '#c98f3a', tw: 6, extra: st + [0, 1, 2].map(k => `<rect x="${r1(x0 + 16 * s)}" y="${r1(top + 70 * s + k * 190 * s)}" width="${r1(x1 - x0 - 32 * s)}" height="${r1(150 * s)}" fill="none" stroke="#2a160a" stroke-width="3" rx="6"/>`).join('') }); };
  const light = `<path d="M${r1(x)},${r1(top)} L${r1(x)},${r1(yb)}" stroke="#ffd98a" stroke-width="${r1(5 * s)}" opacity=".9"/>`;
  let toran = `<path d="M${r1(x - dw * .5 - 30 * s)},${r1(top - 30 * s)} C${r1(x - dw * .2)},${r1(top - 6 * s)} ${r1(x + dw * .2)},${r1(top - 6 * s)} ${r1(x + dw * .5 + 30 * s)},${r1(top - 30 * s)}" stroke="#3e5228" stroke-width="5" fill="none"/>`;
  for (let i = 0; i < 11; i++) { const t = i / 10, lx = x - dw * .5 - 30 * s + t * (dw + 60 * s), ly = top - 30 * s + Math.sin(t * Math.PI) * 22 * s; toran += piece(`M${r1(lx)},${r1(ly)} C${r1(lx - 10 * s)},${r1(ly + 16 * s)} ${r1(lx - 6 * s)},${r1(ly + 34 * s)} ${r1(lx)},${r1(ly + 44 * s)} C${r1(lx + 6 * s)},${r1(ly + 34 * s)} ${r1(lx + 10 * s)},${r1(ly + 16 * s)} ${r1(lx)},${r1(ly)} Z`, i % 2 ? '#4f6a32' : '#ef9a22', { cw: 3, ew: 1.4, sh: false }); }
  const steps = [0, 1, 2].map(k => piece(`M${r1(x - dw * .8 - k * 40 * s)},${r1(yb + k * 26 * s)} L${r1(x + dw * .8 + k * 40 * s)},${r1(yb + k * 26 * s)} L${r1(x + dw * .8 + k * 40 * s)},${r1(yb + (k + 1) * 26 * s)} L${r1(x - dw * .8 - k * 40 * s)},${r1(yb + (k + 1) * 26 * s)} Z`, ['#8a7a64', '#7a6a54', '#6a5a46'][k], { cw: 4, card: '#cdb78a' })).join('');
  const floor = piece(`M${r1(STAGE.xl - 80)},${r1(yb)} L${r1(STAGE.xr + 80)},${r1(yb)} L${r1(STAGE.xr + 80)},${r1(H * 1.1)} L${r1(STAGE.xl - 80)},${r1(H * 1.1)} Z`, '#4a3a2c', { card: false, sh: false, extra: Array.from({ length: 9 }, (_, i) => `<path d="M${r1(STAGE.xl - 80)},${r1(yb + (i + 1) * 40 * U)} H${r1(STAGE.xr + 80)}" stroke="#2a1e14" stroke-width="2"/>`).join('') });
  // two standing lamps (deepa-stambha) with live flames
  const lamps = [], ph = rnd() * 6;
  for (const dx of [-1, 1]) {
    const lx = x + dx * (dw * .5 + 230 * s), ly = yb - 300 * s;
    lamps.push(liveGlow(lx, ly - 30 * s, 300 * s, '#ffb54a', .4, P, P + 'g'));
    lamps.push(A(fx(piece(`M${r1(lx - 8 * s)},${r1(yb)} L${r1(lx - 8 * s)},${r1(ly)} L${r1(lx + 8 * s)},${r1(ly)} L${r1(lx + 8 * s)},${r1(yb)} Z`, 'url(#goldV)', { cw: 4 }) + piece(`M${r1(lx - 40 * s)},${r1(yb)} L${r1(lx + 40 * s)},${r1(yb)} L${r1(lx + 20 * s)},${r1(yb - 30 * s)} L${r1(lx - 20 * s)},${r1(yb - 30 * s)} Z`, 'url(#goldV)', { cw: 4 }) +
      piece(`M${r1(lx - 44 * s)},${r1(ly)} C${r1(lx - 40 * s)},${r1(ly + 22 * s)} ${r1(lx + 40 * s)},${r1(ly + 22 * s)} ${r1(lx + 44 * s)},${r1(ly)} Z`, 'url(#goldV)', { cw: 4 }))));
    lamps.push(flame(lx, ly - 2 * s, s * .8, P, 'f' + (dx < 0 ? 'l' : 'r')));
  }
  const back = [A(fx(wall + pil + frame + leaf(-1) + leaf(1) + light + toran))];
  return { layer: 0, static: true, ground: true, nodes: back, extra: [{ layer: 1, ground: true, nodes: [A(fx(floor + steps)), ...lamps], anim: (t, p) => { p[P + 'g'] = 1 + .06 * Math.sin(t * 7 + ph); p[P + 'fl'] = flick(P, 'fl', t, 0); p[P + 'fr'] = flick(P, 'fr', t, 1.7); } }] };
};

// ---------- the lotus lake: far bank with trees, a band of water, pads and flowers; front water covers the feet ----------
PROPS.lotus_lake = (o, S, P, rnd) => {
  const yw = Y(o, .6), back = [], front = [], anim = [];
  let trees = ''; for (let i = 0; i < 9; i++) { const tx = STAGE.xl + (i + .5) * (STAGE.xr - STAGE.xl) / 9 + (rnd() - .5) * 40 * U, r = (70 + rnd() * 40) * U, ty = yw - r * .7; trees += `<path d="M${r1(tx)},${r1(yw)} L${r1(tx)},${r1(ty)}" stroke="#2a1e12" stroke-width="${r1(10 * U)}"/>` + piece(ell(tx, ty - r * .2, r, r * .7), ['#2e4a2c', '#36563a', '#28422a'][i % 3], { cw: 5, extra: `<path d="${ell(tx - r * .3, ty - r * .4, r * .4, r * .22)}" fill="#4a6a44" opacity=".7"/>` }); }
  const bank = piece(`M${r1(STAGE.xl - 80)},${r1(yw - 30 * U)} C${r1(W * .3)},${r1(yw - 50 * U)} ${r1(W * .7)},${r1(yw - 40 * U)} ${r1(STAGE.xr + 80)},${r1(yw - 30 * U)} L${r1(STAGE.xr + 80)},${r1(yw + 10 * U)} L${r1(STAGE.xl - 80)},${r1(yw + 10 * U)} Z`, '#3e4a2a', { cw: 5 });
  const water = (y, c, i) => J(P + 'r' + i, 0, 0, 0, [A(fx(piece(waveRow(y, 6 * U, 220 * U, H - y + 40 * U), c, { card: '#cfe0d8', cw: 4, extra: `<path d="${waveRow(y + 14 * U, 4 * U, 220 * U, 0)}" fill="none" stroke="#9cc0b4" stroke-width="2" opacity=".6"/>` })))]);
  back.push(A(fx(trees + bank)));
  const cols = ['#2e5a5a', '#2a5252', '#264a4a', '#224444', '#1e3e3e'];
  for (let i = 0; i < 5; i++) { const y = yw + i * 70 * U; (i < 2 ? back : front).push(water(y, cols[i], i)); const ph = rnd() * 6; anim.push((t, p) => { p[P + 'r' + i] = { x: 10 * U * Math.sin(2 * Math.PI * t / (5 + i * .6) + ph) }; }); }
  let padsB = '', padsF = '';
  for (let i = 0; i < 7; i++) padsB += floatLotus(W * (.06 + i * .15 + (rnd() - .5) * .04), yw + (40 + rnd() * 50) * U, (.6 + rnd() * .2) * U, rnd() > .5);
  for (let i = 0; i < 6; i++) padsF += floatLotus(W * (.04 + i * .19 + (rnd() - .5) * .05), yw + (230 + rnd() * 120) * U, (1 + rnd() * .3) * U, rnd() > .4);
  back.push(A(fx(padsB))); front.push(J(P + 'pf', 0, 0, 0, [A(fx(padsF))])); anim.push((t, p) => { p[P + 'pf'] = { x: 6 * U * Math.sin(t * .9), y: 3 * U * Math.sin(t * 1.3) }; });
  const run = (t, p) => anim.forEach(f => f(t, p));
  return { layer: 1, ground: true, fore: true, nodes: back, anim: run, extra: [{ layer: 3, nodes: front, anim: run }] };
};
Object.assign(PROP_ALIAS, { kshir_sagar: 'milk_ocean', ocean_of_milk: 'milk_ocean', ksheer_sagar: 'milk_ocean', kailasa: 'kailash', mount_kailash: 'kailash', ram_door: 'palace_door', door: 'palace_door', dwar: 'palace_door', lake: 'lotus_lake', sarovar: 'lotus_lake', pond: 'lotus_lake' });
