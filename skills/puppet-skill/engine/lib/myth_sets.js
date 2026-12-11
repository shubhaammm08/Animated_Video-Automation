// puppet-stage MYTHOLOGY PACK, part 2: the golden deer and the Ramayana sets (Lanka, the throne room, the forest
// ashram, Ram Setu, the Pushpak vimana). Loads after lib/myth.js. Only ADDS ANIMALS / PROPS / PROP_ALIAS entries.
'use strict';

// ======================= the golden deer (Maricha's disguise) =======================
// gold coat with silver spots, jewelled antlers, slender jointed legs named like the horse's (fn/ff/hn/hf + u/l/h),
// so the engine's four-leg walk drives it; a few live glints twinkle on the coat.
const DEER_FOOT = 196;
function deerLeg(p, id, col, hind, card) {
  const up = hind ? 'M-24,-10 C-26,-34 22,-34 22,-8 C20,22 12,50 6,76 L-6,76 C-14,50 -24,20 -24,-10 Z'
    : 'M-13,-6 C-14,-18 13,-18 13,-6 C13,22 9,50 6,76 L-6,76 C-9,50 -13,22 -13,-6 Z';
  const hoof = piece('M-6,-2 L6,-2 L10,16 L-8,16 Z', '#2a1c10', { cw: 3, card, extra: `<path d="M-6,1 H7" stroke="${C.gold}" stroke-width="2.4"/>` });
  return J(p + id + 'u', 0, 0, 0, [A(piece(up, col, { card, cw: 5 })),
    J(p + id + 'l', 0, 76, 0, [T(0, 76, [A(piece('M-6,-4 C-6,-10 6,-10 6,-4 L5,74 L-5,74 Z', col, { card, cw: 4 })),
      J(p + id + 'h', 0, 74, 0, [T(0, 74, [A(hoof)])]), A(pin(0, 74, 4))]), A(pin(0, 76, 5))]),
    A(pin(0, 0, 7))]);
}
function deerGlints() {
  return Lv((ctx, pose) => {
    const t = pose._t || 0;
    [[-84, -38], [8, -20], [92, -34], [-24, 18], [40, -46]].forEach(([x, y], i) => {
      const k = Math.max(0, Math.sin(t * 2.3 + i * 1.9)) ** 2; if (k < .04) return; const r = 15 * k;
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(255,244,205,${.9 * k})`; ctx.beginPath();
      ctx.moveTo(x, y - r); ctx.lineTo(x + r * .2, y - r * .2); ctx.lineTo(x + r, y); ctx.lineTo(x + r * .2, y + r * .2); ctx.lineTo(x, y + r);
      ctx.lineTo(x - r * .2, y + r * .2); ctx.lineTo(x - r, y); ctx.lineTo(x - r * .2, y - r * .2); ctx.closePath(); ctx.fill(); ctx.restore();
    });
  });
}
function buildGoldenDeer(p, o = {}) {
  const gold = o.coat || '#d9a43c', goldD = shade(gold, -.18), card = '#f3dfa6', spot = '#efeadf';
  const body = 'M150,-24 C160,-48 138,-66 104,-64 C60,-60 -20,-56 -92,-58 C-138,-60 -164,-36 -160,-4 C-156,26 -132,40 -102,40 C-40,46 40,46 100,40 C132,36 146,4 150,-24 Z';
  const SP = [[-122, -22, 7], [-98, 2, 6], [-72, -32, 8], [-50, 0, 6], [-28, -38, 7], [-6, -8, 8], [20, -38, 6], [42, -6, 7], [66, -32, 7], [88, 0, 6], [112, -32, 6], [-112, 24, 5], [-24, 24, 5], [62, 24, 5], [-142, -8, 5]];
  const spots = SP.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${spot}" stroke="#8d8676" stroke-width="1.2"/>`).join('');
  const antler = (dx, col) => {
    const d = `M${6 + dx},-22 C${dx},-56 ${-8 + dx},-86 ${-28 + dx},-116 M${-2 + dx},-62 C${10 + dx},-76 ${18 + dx},-94 ${20 + dx},-114 M${-14 + dx},-90 C${-24 + dx},-98 ${-34 + dx},-102 ${-46 + dx},-100 M${-20 + dx},-104 C${-16 + dx},-120 ${-12 + dx},-132 ${-4 + dx},-144`;
    return `<path d="${d}" fill="none" stroke="${card}" stroke-width="13" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#3b2608" stroke-width="9.5" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${col}" stroke-width="6" stroke-linecap="round"/>`;
  };
  const jewels = [[-28, -116, '#9c2a22'], [20, -114, '#2f6f6a'], [-46, -100, '#2f6f6a'], [-4, -144, '#9c2a22']].map(([x, y, c]) => `<circle cx="${x}" cy="${y}" r="5" fill="${c}" stroke="#f3dfa6" stroke-width="1.6"/>`).join('');
  const head = 'M-18,-10 C-8,-30 20,-30 38,-18 C56,-6 76,10 88,22 C94,30 88,40 76,40 C56,40 30,36 8,30 C-10,24 -22,8 -18,-10 Z';
  const eye = '<path d="M16,-6 C22,-15 36,-15 41,-6 C35,1 23,2 16,-6 Z" fill="#1a120a"/><circle cx="26" cy="-8" r="2.4" fill="#fff6d6"/><path d="M14,-6 C8,-8 4,-6 0,-2" stroke="#1a120a" stroke-width="2" fill="none"/>';
  const headG = J(p + 'head', 44, -138, 0, [T(44, -138, [
    A(antler(16, '#a77a26') + piece('M-4,-18 C-22,-42 -44,-46 -48,-38 C-40,-24 -22,-12 -4,-8 Z', goldD, { cw: 4, card, extra: '<path d="M-10,-18 C-22,-32 -34,-36 -40,-36" stroke="#c46a4e" stroke-width="3" fill="none" opacity=".6"/>' }) + antler(0, 'url(#goldV)') + jewels +
      piece(head, gold, { card, extra: eye + '<ellipse cx="85" cy="28" rx="5" ry="4" fill="#1a120a"/><path d="M70,38 C76,40 82,38 86,36" stroke="#5a3a1a" stroke-width="1.8" fill="none"/><circle cx="52" cy="8" r="3" fill="#efeadf"/><circle cx="64" cy="16" r="2.4" fill="#efeadf"/>' })),
    K(p + 'face', 40, 6, 60)]), A(pin(44, -138, 6))]);
  const neck = 'M-30,14 C-24,-36 -4,-96 24,-138 C34,-152 54,-152 64,-140 C54,-100 44,-50 36,18 C10,30 -18,28 -30,14 Z';
  const collar = '<path d="M-26,-2 C-4,10 20,10 36,0" stroke="url(#goldV)" stroke-width="8" fill="none"/><path d="M-26,-2 C-4,10 20,10 36,0" stroke="#3b2608" stroke-width="1.2" fill="none"/>' +
    [[-14, 6], [4, 9], [22, 6]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4" fill="#9c2a22" stroke="#f3dfa6" stroke-width="1.2"/>`).join('');
  const neckG = J(p + 'neck', 112, -46, 0, [T(112, -46, [A(piece(neck, gold, { card, extra: collar + '<path d="M-4,-24 C6,-62 18,-100 36,-130" stroke="#f6ead0" stroke-width="2.4" fill="none" opacity=".55"/>' })), headG]), A(pin(112, -46, 8))]);
  const tail = J(p + 'tail', -150, -40, 0, [T(-150, -40, [A(piece('M4,4 C-10,-6 -22,-22 -26,-40 C-16,-40 -4,-28 10,-8 Z', '#f4eee0', { cw: 4, card }))]), A(pin(-150, -40, 5))]);
  const back = [T(84, 30, [deerLeg(p, 'ff', goldD, false, card)]), T(-130, 30, [deerLeg(p, 'hf', goldD, true, card)])];
  const main = [tail, neckG,
    A(piece(body, gold, { card, extra: '<path d="M-136,22 C-60,40 40,40 112,30 C96,42 -80,48 -136,22 Z" fill="#f6e6bc" opacity=".85"/>' + spots + '<path d="M-150,-20 C-120,-50 -40,-50 40,-50 C80,-52 120,-56 140,-44" stroke="#f6ead0" stroke-width="2.4" fill="none" opacity=".5"/>' })),
    deerGlints(),
    T(104, 30, [deerLeg(p, 'fn', gold, false, card)]), T(-112, 30, [deerLeg(p, 'hn', gold, true, card)])];
  return { back, main, foot: DEER_FOOT, pivot: [-112, DEER_FOOT], height: 380 };
}
function deerRest(p) {
  const P = { neck: -2, head: 4, tail: 0, fnu: -3, fnl: 2, fnh: 0, ffu: 5, ffl: -2, ffh: 0, hnu: 5, hnl: -4, hnh: 0, hfu: -5, hfl: 3, hfh: 0 };
  const o = {}; for (const k in P) o[p + k] = P[k]; return o;
}
ANIMALS.golden_deer = { build: buildGoldenDeer, rest: deerRest, scale: .9, label: 'Golden deer' };
ANIMALS.deer = ANIMALS.golden_deer; ANIMALS.maricha = ANIMALS.golden_deer;

// ======================= sets =======================
const RR = (x0, y0, x1, y1) => `M${r1(x0)},${r1(y0)} L${r1(x1)},${r1(y0)} L${r1(x1)},${r1(y1)} L${r1(x0)},${r1(y1)} Z`;
function rrect(x0, y0, x1, y1, r) { return `M${r1(x0 + r)},${r1(y0)} L${r1(x1 - r)},${r1(y0)} Q${r1(x1)},${r1(y0)} ${r1(x1)},${r1(y0 + r)} L${r1(x1)},${r1(y1 - r)} Q${r1(x1)},${r1(y1)} ${r1(x1 - r)},${r1(y1)} L${r1(x0 + r)},${r1(y1)} Q${r1(x0)},${r1(y1)} ${r1(x0)},${r1(y1 - r)} L${r1(x0)},${r1(y0 + r)} Q${r1(x0)},${r1(y0)} ${r1(x0 + r)},${r1(y0)} Z`; }
function kalash(cx, cy, s) { // a small gold finial pot with a spike, sitting on (cx, cy)
  return piece(`M${r1(cx - 10 * s)},${r1(cy)} C${r1(cx - 16 * s)},${r1(cy - 12 * s)} ${r1(cx - 8 * s)},${r1(cy - 22 * s)} ${r1(cx)},${r1(cy - 22 * s)} C${r1(cx + 8 * s)},${r1(cy - 22 * s)} ${r1(cx + 16 * s)},${r1(cy - 12 * s)} ${r1(cx + 10 * s)},${r1(cy)} Z`, 'url(#goldV)', { cw: 3, ew: 1.6 }) +
    `<path d="M${r1(cx)},${r1(cy - 22 * s)} L${r1(cx)},${r1(cy - 40 * s)}" stroke="#8d5d1f" stroke-width="${r1(3 * s)}" stroke-linecap="round"/><circle cx="${r1(cx)}" cy="${r1(cy - 42 * s)}" r="${r1(3.4 * s)}" fill="#f1cd7c" stroke="#3b2608" stroke-width="1"/>`;
}
// sloped, tiered gold roof (no domes): flared eaves, tile pattern, a finial on top. Returns svg + the top y.
function tieredRoof(cx, yBase, w, tiers, s) {
  let svg = '', y = yBase; const th = 26 * s;
  for (let t = 0; t < tiers; t++) {
    const wt = w * 1.3 * (1 - t * .24), up = th * (t === tiers - 1 ? 1.35 : 1);
    svg += piece(`M${r1(cx - wt / 2 - 9 * s)},${r1(y)} Q${r1(cx - wt / 2)},${r1(y - 4 * s)} ${r1(cx - wt * .3)},${r1(y - up)} L${r1(cx + wt * .3)},${r1(y - up)} Q${r1(cx + wt / 2)},${r1(y - 4 * s)} ${r1(cx + wt / 2 + 9 * s)},${r1(y)} Z`, 'url(#pScaleGold)', { cw: 4, ew: 2, card: '#f3dfa6', sh: false });
    y -= up;
    if (t < tiers - 1) { svg += piece(RR(cx - wt * .24, y - 8 * s, cx + wt * .24, y + 1), '#7a2a22', { ew: 1.4, sh: false, card: false, tex: false }); y -= 8 * s; }
  }
  return { svg: svg + kalash(cx, y, s * .9), top: y - 40 * s };
}

// a tapered bent strip along a quadratic curve P0 -> P2 (control P1), width w0 -> w1: limbs, roots
function taper(P0, P1, P2, w0, w1, n = 12) {
  const Lp = [], Rp = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, mt = 1 - t, x = mt * mt * P0[0] + 2 * mt * t * P1[0] + t * t * P2[0], y = mt * mt * P0[1] + 2 * mt * t * P1[1] + t * t * P2[1];
    const dx = 2 * mt * (P1[0] - P0[0]) + 2 * t * (P2[0] - P1[0]), dy = 2 * mt * (P1[1] - P0[1]) + 2 * t * (P2[1] - P1[1]), l = Math.hypot(dx, dy) || 1, w = (w0 + (w1 - w0) * t) / 2;
    Lp.push(`${r1(x - dy / l * w)},${r1(y + dx / l * w)}`); Rp.push(`${r1(x + dy / l * w)},${r1(y - dx / l * w)}`);
  }
  return 'M' + Lp.join(' L') + ' L' + Rp.reverse().join(' L') + ' Z';
}
// banyan: a thick flared trunk, limbs rising into a broad canopy of leaf clumps that sway, aerial roots in bundles
PROPS.banyan = (o, S, P, rnd) => {
  const x = X(o, .15), yb = Y(o, STAGE.floorY / H), s = SC(o) * 1.05, h = 340 * s, ty = yb - h * .72;
  const trunk = `M${r1(x - 80 * s)},${r1(yb)} C${r1(x - 42 * s)},${r1(yb - 30 * s)} ${r1(x - 46 * s)},${r1(yb - h * .5)} ${r1(x - 40 * s)},${r1(ty)} L${r1(x + 44 * s)},${r1(ty)} C${r1(x + 50 * s)},${r1(yb - h * .5)} ${r1(x + 46 * s)},${r1(yb - 30 * s)} ${r1(x + 84 * s)},${r1(yb)} Z`;
  const pt = (dx, k) => [x + dx * s, yb - k * h];
  const limbs = [[pt(-24, .7), pt(-120, .86), pt(-236, 1.0), 46, 16], [pt(24, .7), pt(130, .84), pt(246, .98), 46, 16], [pt(-6, .72), pt(-20, 1.0), pt(20, 1.22), 50, 18], [pt(10, .74), pt(90, .98), pt(130, 1.16), 30, 12]];
  let wood = limbs.map(([a0, a1, a2, w0, w1]) => piece(taper(a0, a1, a2, w0 * s, w1 * s), 'url(#pBark)', { card: '#8a7a58', cw: 5, sh: false })).join('');
  wood += piece(trunk, 'url(#pBark)', { card: '#8a7a58', cw: 5, extra: `<path d="M${r1(x - 22 * s)},${r1(yb - 30 * s)} C${r1(x - 28 * s)},${r1(yb - h * .3)} ${r1(x - 12 * s)},${r1(yb - h * .5)} ${r1(x - 18 * s)},${r1(ty + 10 * s)}" stroke="#2d2016" stroke-width="3" fill="none"/>` });
  let roots = '';
  for (const [dx, full] of [[-224, 1], [-170, 0], [-120, 1], [116, 0], [160, 1], [214, 0]]) {
    for (let k = 0; k < (full ? 2 : 1); k++) {
      const rx = x + (dx + k * 12) * s, y0 = yb - h * .96, y1 = full ? yb : yb - h * (.32 + rnd() * .2), wob = (rnd() - .5) * 26 * s;
      roots += piece(taper([rx, y0], [rx + wob, (y0 + y1) / 2], [rx - wob * .4, y1], 7 * s, 4.5 * s, 10), '#4a3624', { card: '#a8946a', cw: 3, sh: false, ew: 1.4, tex: false });
    }
    if (full) roots += piece(`M${r1(x + dx * s - 14 * s)},${r1(yb)} C${r1(x + dx * s - 4 * s)},${r1(yb - 14 * s)} ${r1(x + dx * s + 16 * s)},${r1(yb - 14 * s)} ${r1(x + dx * s + 26 * s)},${r1(yb)} Z`, '#4a3624', { cw: 3, sh: false });
  }
  const blobs = [[-250, 1.0, 96], [-160, 1.16, 118], [-44, 1.26, 136], [90, 1.22, 128], [214, 1.04, 106], [-96, .98, 92], [60, .98, 96], [150, .92, 70], [-200, .9, 66], [0, 1.08, 110]].map(([dx, k, r]) => [x + dx * s, yb - k * h, r * s]);
  const leaf = blobs.map(([cx, cy, r], i) => {
    let marks = '';
    for (let k = 0; k < 7; k++) { const mx = cx + (rnd() - .5) * r * 1.3, my = cy + (rnd() - .65) * r * .8; marks += `<path d="M${r1(mx)},${r1(my)} c${r1(6 * s)},${r1(-8 * s)} ${r1(14 * s)},${r1(-4 * s)} ${r1(12 * s)},${r1(4 * s)} c${r1(-4 * s)},${r1(6 * s)} ${r1(-10 * s)},${r1(4 * s)} ${r1(-12 * s)},${r1(-4 * s)} Z" fill="#86a056" opacity=".75"/>`; }
    return J(P + 'c' + i, cx, cy + r * .5, 0, [A(piece(`M${r1(cx - r)},${r1(cy)} C${r1(cx - r)},${r1(cy - r * 1.05)} ${r1(cx + r)},${r1(cy - r * 1.05)} ${r1(cx + r)},${r1(cy)} C${r1(cx + r)},${r1(cy + r * .58)} ${r1(cx - r)},${r1(cy + r * .58)} ${r1(cx - r)},${r1(cy)} Z`, ['#3f5a32', '#4a6438', '#55703e'][i % 3], { card: '#a89a6e', cw: 5, extra: marks }))]);
  });
  return { layer: o.layer ?? 2, nodes: [A(fx(roots + wood)), ...leaf], anim: (t, p) => blobs.forEach((b, i) => { p[P + 'c' + i] = 1.2 * Math.sin(2 * Math.PI * t / 4 + i * .8); }) };
};

// parnakuti: the forest leaf hut. Woven reed walls, a steep roof of overlapping leaves, crossed bamboo poles, a clay pot
PROPS.parnakuti = (o, S, P, rnd) => {
  const x = X(o, .74), yb = Y(o, STAGE.floorY / H), s = SC(o), w = 300 * s, wh = 150 * s, rh = 196 * s, yt = yb - wh;
  const poleD = `M${r1(x - w * .58)},${r1(yt + 14 * s)} L${r1(x + 34 * s)},${r1(yt - rh - 44 * s)} M${r1(x + w * .58)},${r1(yt + 14 * s)} L${r1(x - 34 * s)},${r1(yt - rh - 44 * s)}`;
  const poles = `<path d="${poleD}" stroke="#2a1c10" stroke-width="${r1(13 * s)}" stroke-linecap="round"/><path d="${poleD}" stroke="#c29a5a" stroke-width="${r1(8 * s)}" stroke-linecap="round"/>`;
  let reeds = ''; for (let i = 0; i < 16; i++) { const rx = x - w * .42 + (i + .5) * w * .84 / 16; reeds += `<path d="M${r1(rx)},${r1(yt)} V${r1(yb)}" stroke="#6d5330" stroke-width="2"/>`; }
  reeds += `<path d="M${r1(x - w * .42)},${r1(yt + wh * .35)} H${r1(x + w * .42)} M${r1(x - w * .42)},${r1(yt + wh * .7)} H${r1(x + w * .42)}" stroke="#4a3620" stroke-width="${r1(5 * s)}"/>`;
  const roof = `M${r1(x - w * .64)},${r1(yt + 18 * s)} L${r1(x)},${r1(yt - rh)} L${r1(x + w * .64)},${r1(yt + 18 * s)} Z`;
  let leaves = ''; const rows = 6;
  for (let r = 0; r < rows; r++) {
    const f = (r + 1) / (rows + .2), yy = yt - rh + f * (rh + 18 * s), half = w * .64 * f + 10 * s, n = Math.max(2, Math.round(half * 2 / (30 * s)));
    for (let i = 0; i < n; i++) {
      const lx = x - half + (i + .5) * 2 * half / n, ly = yy, c = ['#4f6a32', '#5e7a3a', '#6a8440', '#47602c'][(r + i) % 4];
      leaves += `<path d="M${r1(lx)},${r1(ly - 32 * s)} C${r1(lx + 17 * s)},${r1(ly - 18 * s)} ${r1(lx + 14 * s)},${r1(ly + 2 * s)} ${r1(lx)},${r1(ly + 9 * s)} C${r1(lx - 14 * s)},${r1(ly + 2 * s)} ${r1(lx - 17 * s)},${r1(ly - 18 * s)} ${r1(lx)},${r1(ly - 32 * s)} Z" fill="${c}" stroke="#25321a" stroke-width="1.6"/><path d="M${r1(lx)},${r1(ly - 28 * s)} V${r1(ly + 5 * s)}" stroke="#2b3a1c" stroke-width="1.2"/>`;
    }
  }
  const cid = uid('pk');
  const door = `M${r1(x - 34 * s)},${r1(yb)} L${r1(x - 34 * s)},${r1(yt + 28 * s)} L${r1(x + 34 * s)},${r1(yt + 28 * s)} L${r1(x + 34 * s)},${r1(yb)} Z`;
  let fringe = ''; for (let i = 0; i < 7; i++) { const fx0 = x - 30 * s + i * 10 * s; fringe += `<path d="M${r1(fx0)},${r1(yt + 30 * s)} L${r1(fx0 + 4 * s)},${r1(yt + 56 * s)} L${r1(fx0 + 8 * s)},${r1(yt + 30 * s)} Z" fill="#5e7a3a" stroke="#25321a" stroke-width="1"/>`; }
  const px = x + w * .5, pot = piece(`M${r1(px - 22 * s)},${r1(yb)} C${r1(px - 34 * s)},${r1(yb - 20 * s)} ${r1(px - 26 * s)},${r1(yb - 44 * s)} ${r1(px - 12 * s)},${r1(yb - 46 * s)} L${r1(px - 12 * s)},${r1(yb - 54 * s)} L${r1(px + 12 * s)},${r1(yb - 54 * s)} L${r1(px + 12 * s)},${r1(yb - 46 * s)} C${r1(px + 26 * s)},${r1(yb - 44 * s)} ${r1(px + 34 * s)},${r1(yb - 20 * s)} ${r1(px + 22 * s)},${r1(yb)} Z`, '#a5532e', { cw: 4, extra: `<path d="M${r1(px - 26 * s)},${r1(yb - 26 * s)} H${r1(px + 26 * s)}" stroke="#f1e6cb" stroke-width="2.4" stroke-dasharray="4 4"/>` });
  return { layer: o.layer ?? 1, nodes: [A(fx(poles + piece(RR(x - w * .42, yt, x + w * .42, yb), '#a88a56', { card: '#d9c7a0', extra: reeds }) + piece(door, '#1a120a', { cw: 4, sh: false, extra: fringe }) +
    piece(roof, '#3e5228', { card: '#cdb78a', cw: 6, extra: `<clipPath id="${cid}"><path d="${roof}"/></clipPath><g clip-path="url(#${cid})">${leaves}</g>` }) + pot))] };
};

// flowers along the front: lotus, marigold and jasmine on stems that sway
PROPS.flowers = (o, S, P, rnd) => {
  const n = o.count ?? 9, x0 = o.x0 ?? .03, x1 = o.x1 ?? .97, yb = Y(o, STAGE.floorY / H + .035), s = SC(o) * .9, nodes = [];
  for (let i = 0; i < n; i++) {
    const x = (x0 + (i + .5) / n * (x1 - x0) + (rnd() - .5) * .03) * W, h = (46 + rnd() * 34) * s, kind = i % 3, hy = yb - h;
    const stem = `M${r1(x)},${r1(yb)} C${r1(x - 6 * s)},${r1(yb - h * .5)} ${r1(x + 4 * s)},${r1(yb - h * .8)} ${r1(x)},${r1(hy)}`;
    let a = `<path d="${stem}" stroke="#cdb78a" stroke-width="${r1(6 * s)}" fill="none"/><path d="${stem}" stroke="#3e5228" stroke-width="${r1(3 * s)}" fill="none"/>`;
    a += piece(`M${r1(x)},${r1(yb - h * .35)} C${r1(x + 14 * s)},${r1(yb - h * .5)} ${r1(x + 26 * s)},${r1(yb - h * .42)} ${r1(x + 30 * s)},${r1(yb - h * .3)} C${r1(x + 18 * s)},${r1(yb - h * .26)} ${r1(x + 8 * s)},${r1(yb - h * .28)} ${r1(x)},${r1(yb - h * .35)} Z`, '#55703e', { cw: 3, ew: 1.6, sh: false });
    if (kind === 0) { for (const [dx, dy] of [[-12, 4], [12, 4], [0, -4]]) { const px = x + dx * s; a += piece(`M${r1(px)},${r1(hy + 8 * s)} C${r1(px - 12 * s)},${r1(hy - 6 * s)} ${r1(px - 6 * s)},${r1(hy - 22 * s + dy * s)} ${r1(px)},${r1(hy - 28 * s + dy * s)} C${r1(px + 6 * s)},${r1(hy - 22 * s + dy * s)} ${r1(px + 12 * s)},${r1(hy - 6 * s)} ${r1(px)},${r1(hy + 8 * s)} Z`, dx ? '#d97a92' : '#ec9fb2', { cw: 3, ew: 1.6, sh: false }); } }
    else if (kind === 1) a += `<path d="${star(x, hy, 16 * s, 10 * s, 12)}" fill="#ef9a22" stroke="#2a1a0c" stroke-width="1.6"/><circle cx="${r1(x)}" cy="${r1(hy)}" r="${r1(7 * s)}" fill="#d0661a" stroke="#2a1a0c" stroke-width="1.2"/>`;
    else for (const [dx, dy] of [[-9, 2], [9, 0], [0, -10]]) a += `<path d="${star(x + dx * s, hy + dy * s, 9 * s, 4 * s, 5)}" fill="#f6efdc" stroke="#2a1a0c" stroke-width="1.4"/><circle cx="${r1(x + dx * s)}" cy="${r1(hy + dy * s)}" r="${r1(2 * s)}" fill="#e2b75c"/>`;
    nodes.push(J(P + 'f' + i, x, yb, 0, [A(fx(a))]));
  }
  return { layer: o.layer ?? 3, nodes, anim: (t, p) => { for (let i = 0; i < n; i++) p[P + 'f' + i] = 3 * Math.sin(2 * Math.PI * t / 3 + i * .9); } };
};

// the throne room of golden Lanka: dark lattice wall, gold pillars with bracket capitals, a frieze with bead
// strings, red swags that sway, a polished floor with a red runner. Provides its own floor (ground).
Object.assign(CLOTH, { lanka_wall: ['#3c1512', '#7a5a22', '#240a08'] });
PROPS.lanka_hall = (o, S, P, rnd) => {
  const xl = STAGE.xl - 40, xr = STAGE.xr + 40, fy = STAGE.floorY, s = SC(o), fz = H * (o.frieze ?? .17), fh = 64 * s;
  let a = piece(RR(xl, -H * .2, xr, fy + 6), fabric('lozenge', 'lanka_wall'), { card: false, sh: false, to: .8 });
  const cols = (o.columns || [-.34, -.1, .1, .3, .7, .9, 1.1, 1.34]).map(f => f * W), cw = 46 * s;
  for (let i = 0; i < cols.length - 1; i++) { // dark recessed bays between the pillars
    const m = (cols[i] + cols[i + 1]) / 2, half = (cols[i + 1] - cols[i]) / 2 - cw;
    if (half < 30 * s) continue;
    a += piece(RR(m - half, fz + fh + 40 * s, m + half, fy - 30 * s), '#1e0a08', { card: '#7a5a22', cw: 4, sh: false, extra: `<path d="M${r1(m - half + 12 * s)},${r1(fz + fh + 52 * s)} H${r1(m + half - 12 * s)}" stroke="${C.gold}" stroke-width="2" opacity=".6"/>` });
  }
  // floor: dark polished stone with gold inlay lines running to the throne, a red runner
  const vx = W / 2, vy = fy - 520 * s;
  let inl = ''; for (let k = -8; k <= 8; k++) { const bx = vx + k * 170 * U, tx = vx + (bx - vx) * ((fy - vy) / (H - vy)); inl += `<path d="M${r1(tx)},${r1(fy)} L${r1(bx)},${r1(H)}" stroke="#c9a050" stroke-width="2" opacity=".35"/>`; }
  for (const yy of [fy + 60 * U, fy + 150 * U, fy + 270 * U]) inl += `<path d="M${r1(xl)},${r1(yy)} H${r1(xr)}" stroke="#c9a050" stroke-width="2" opacity=".3"/>`;
  a += piece(RR(xl, fy, xr, H * 1.1), '#22140e', { card: false, sh: false, extra: inl + `<path d="M${r1(xl)},${r1(fy)} H${r1(xr)}" stroke="${C.gold}" stroke-width="5"/>` });
  a += piece(`M${r1(W * .4)},${r1(fy)} L${r1(W * .6)},${r1(fy)} L${r1(W * .82)},${r1(H * 1.1)} L${r1(W * .18)},${r1(H * 1.1)} Z`, '#7a1e18', { card: false, sh: false, trim: C.gold, tw: 10, dots: C.goldL, to: .7 });
  for (const cx of cols) { // pillars: lotus base, banded gold shaft, bracket capital
    a += piece(`M${r1(cx - cw * 1.2)},${r1(fy)} C${r1(cx - cw * 1.2)},${r1(fy - 26 * s)} ${r1(cx - cw * .6)},${r1(fy - 34 * s)} ${r1(cx - cw * .56)},${r1(fy - 44 * s)} L${r1(cx + cw * .56)},${r1(fy - 44 * s)} C${r1(cx + cw * .6)},${r1(fy - 34 * s)} ${r1(cx + cw * 1.2)},${r1(fy - 26 * s)} ${r1(cx + cw * 1.2)},${r1(fy)} Z`, 'url(#goldV)', { cw: 4 });
    let bands = ''; for (let k = 1; k < 6; k++) { const by = fy - 44 * s - k * (fy - fz - fh - 104 * s) / 6; bands += `<path d="M${r1(cx - cw / 2)},${r1(by)} H${r1(cx + cw / 2)}" stroke="#7a2a22" stroke-width="${r1(6 * s)}"/><circle cx="${r1(cx)}" cy="${r1(by)}" r="${r1(5 * s)}" fill="#2f6f6a" stroke="#f3dfa6" stroke-width="1.2"/>`; }
    a += piece(RR(cx - cw / 2, fz + fh + 60 * s, cx + cw / 2, fy - 44 * s), 'url(#goldV)', { cw: 5, extra: bands + `<path d="M${r1(cx - cw * .22)},${r1(fz + fh + 66 * s)} V${r1(fy - 50 * s)}" stroke="#f6e3a8" stroke-width="2" opacity=".6"/>` });
    a += piece(`M${r1(cx - cw * 1.6)},${r1(fz + fh)} L${r1(cx + cw * 1.6)},${r1(fz + fh)} L${r1(cx + cw * 1.3)},${r1(fz + fh + 22 * s)} C${r1(cx + cw * 1.3)},${r1(fz + fh + 44 * s)} ${r1(cx + cw * .8)},${r1(fz + fh + 40 * s)} ${r1(cx + cw * .6)},${r1(fz + fh + 60 * s)} L${r1(cx - cw * .6)},${r1(fz + fh + 60 * s)} C${r1(cx - cw * .8)},${r1(fz + fh + 40 * s)} ${r1(cx - cw * 1.3)},${r1(fz + fh + 44 * s)} ${r1(cx - cw * 1.3)},${r1(fz + fh + 22 * s)} Z`, 'url(#goldV)', { cw: 4, extra: `<circle cx="${r1(cx)}" cy="${r1(fz + fh + 30 * s)}" r="${r1(7 * s)}" fill="#9c2a22" stroke="#f3dfa6" stroke-width="1.4"/>` });
  }
  // frieze with rosettes and hanging bead strings
  let fr = `<path d="M${r1(xl)},${r1(fz + fh * .22)} H${r1(xr)} M${r1(xl)},${r1(fz + fh * .8)} H${r1(xr)}" stroke="#7a2a22" stroke-width="${r1(5 * s)}"/>`;
  for (let rx = xl + 40 * s; rx < xr; rx += 74 * s) fr += `<path d="${star(rx, fz + fh * .51, 13 * s, 6 * s, 8)}" fill="#9c2a22" stroke="#3b2608" stroke-width="1.2"/><circle cx="${r1(rx)}" cy="${r1(fz + fh * .51)}" r="${r1(3.4 * s)}" fill="#f1cd7c"/>`;
  let beads = '', bi = 0; for (let bx = xl + 20 * s; bx < xr; bx += 37 * s, bi++) { const L = (18 + (bi % 3) * 10) * s; beads += `<path d="M${r1(bx)},${r1(fz + fh)} V${r1(fz + fh + L)}" stroke="#c9a050" stroke-width="1.6"/><circle cx="${r1(bx)}" cy="${r1(fz + fh + L + 4 * s)}" r="${r1(4.4 * s)}" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`; }
  a += piece(RR(xl, fz, xr, fz + fh), 'url(#goldV)', { cw: 6, extra: fr }) + beads;
  const swags = []; // swags between pillars on their own joints
  for (let i = 0; i < cols.length - 1; i++) {
    const x0 = cols[i] + cw * 1.2, x1 = cols[i + 1] - cw * 1.2, m = (x0 + x1) / 2, y0 = fz + fh + 10 * s, dep = Math.min(150 * s, (x1 - x0) * .32);
    if (x1 - x0 < 60 * s) continue;
    const d = `M${r1(x0)},${r1(y0)} Q${r1(m)},${r1(y0 + dep * 2)} ${r1(x1)},${r1(y0)} L${r1(x1)},${r1(y0 + 34 * s)} Q${r1(m)},${r1(y0 + dep * 2 + 40 * s)} ${r1(x0)},${r1(y0 + 34 * s)} Z`;
    const tas = [x0, x1].map(tx => `<path d="M${r1(tx)},${r1(y0 + 30 * s)} V${r1(y0 + 60 * s)}" stroke="#c9a050" stroke-width="2"/>` + piece(`M${r1(tx - 7 * s)},${r1(y0 + 58 * s)} L${r1(tx + 7 * s)},${r1(y0 + 58 * s)} L${r1(tx + 10 * s)},${r1(y0 + 86 * s)} L${r1(tx - 10 * s)},${r1(y0 + 86 * s)} Z`, 'url(#goldV)', { cw: 3, ew: 1.4 })).join('');
    swags.push(J(P + 'sw' + i, m, y0, 0, [A(fx(piece(d, '#8e2a24', { card: '#e2b75c', cw: 5, trim: C.gold, tw: 7, extra: `<path d="M${r1(x0 + 10 * s)},${r1(y0 + 16 * s)} Q${r1(m)},${r1(y0 + dep * 2 + 18 * s)} ${r1(x1 - 10 * s)},${r1(y0 + 16 * s)}" stroke="#5e1a16" stroke-width="3" fill="none"/>` }) + tas))]));
  }
  const ph = rnd() * 6;
  return { layer: o.layer ?? 0, ground: true, nodes: [A(fx(a)), ...swags], anim: (t, p) => swags.forEach((_, i) => { p[P + 'sw' + i] = .9 * Math.sin(2 * Math.PI * t / 3.6 + ph + i * .9); }) };
};

// the throne: tall stepped back of black-and-gold lattice, a sunburst crest, lion armrests, red cushion, footstool.
// seat = height of the seat above the floor in px at scale 1 (match the sitter's hip); the footstool sits at half that.
function lionHeadArt(cx, cy, s, dir) {
  let rays = ''; const n = 14;
  for (let i = 0; i < n; i++) { const a0 = i / n * 6.283, a1 = (i + .5) / n * 6.283, a2 = (i + 1) / n * 6.283; rays += `${i ? 'L' : 'M'}${r1(cx + Math.cos(a0) * 34 * s)},${r1(cy + Math.sin(a0) * 34 * s)} Q${r1(cx + Math.cos(a1) * 54 * s)},${r1(cy + Math.sin(a1) * 54 * s)} ${r1(cx + Math.cos(a2) * 34 * s)},${r1(cy + Math.sin(a2) * 34 * s)} `; }
  const f = (dx, dy) => `${r1(cx + dir * dx * s)},${r1(cy + dy * s)}`;
  return piece(rays + 'Z', '#a9772c', { cw: 4, card: '#f3dfa6' }) + piece(`M${f(-16, -26)} C${f(4, -34)} ${f(30, -22)} ${f(38, -4)} C${f(42, 8)} ${f(34, 20)} ${f(22, 22)} C${f(8, 26)} ${f(-14, 22)} ${f(-22, 8)} C${f(-28, -6)} ${f(-26, -20)} ${f(-16, -26)} Z`, 'url(#goldV)', {
    cw: 4, extra: `<circle cx="${r1(cx + dir * 12 * s)}" cy="${r1(cy - 10 * s)}" r="${r1(4.4 * s)}" fill="#1a120a"/><circle cx="${r1(cx + dir * 11 * s)}" cy="${r1(cy - 11 * s)}" r="${r1(1.4 * s)}" fill="#fff6d6"/><path d="M${f(22, 10)} C${f(28, 14)} ${f(34, 12)} ${f(38, 6)}" stroke="#3b2608" stroke-width="2.4" fill="none"/><circle cx="${r1(cx + dir * 37 * s)}" cy="${r1(cy - 3 * s)}" r="${r1(4 * s)}" fill="#3b2608"/>` });
}
PROPS.lanka_throne = (o, S, P, rnd) => {
  const x = X(o, .5), yb = Y(o, STAGE.floorY / H), s = SC(o), seat = (o.seat ?? 262) * s, w = (o.width ?? 460) * s, ys = yb - seat;
  const bw = w * .5, bt = ys - (o.back ?? 560) * s, st = 46 * s;
  const backD = `M${r1(x - bw)},${r1(ys)} L${r1(x - bw)},${r1(bt + 2 * st)} L${r1(x - bw * .72)},${r1(bt + 2 * st)} L${r1(x - bw * .72)},${r1(bt + st)} L${r1(x - bw * .42)},${r1(bt + st)} L${r1(x - bw * .42)},${r1(bt)} L${r1(x + bw * .42)},${r1(bt)} L${r1(x + bw * .42)},${r1(bt + st)} L${r1(x + bw * .72)},${r1(bt + st)} L${r1(x + bw * .72)},${r1(bt + 2 * st)} L${r1(x + bw)},${r1(bt + 2 * st)} L${r1(x + bw)},${r1(ys)} Z`;
  let a = piece(backD, 'url(#goldV)', { cw: 6, card: '#f3dfa6' });
  a += piece(RR(x - bw + 26 * s, bt + 2 * st + 22 * s, x + bw - 26 * s, ys), fabric('lozenge', 'royal_black'), { cw: 3, card: false, sh: false, trim: '#7a2a22', tw: 8 });
  for (const [fx0, fyy] of [[x - bw * .86, bt + 2 * st], [x - bw * .57, bt + st], [x + bw * .57, bt + st], [x + bw * .86, bt + 2 * st]]) a += kalash(fx0, fyy, s * 1.1);
  a += `<path d="${star(x, bt + 40 * s, 52 * s, 24 * s, 16)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.6"/><circle cx="${r1(x)}" cy="${r1(bt + 40 * s)}" r="${r1(18 * s)}" fill="#9c2a22" stroke="#f3dfa6" stroke-width="2.4"/>` + kalash(x, bt, s * 1.3);
  // legs, recess, seat block, cushion
  a += piece(RR(x - w * .62, ys + 70 * s, x - w * .48, yb), 'url(#goldV)', { cw: 4 }) + piece(RR(x + w * .48, ys + 70 * s, x + w * .62, yb), 'url(#goldV)', { cw: 4 });
  a += piece(RR(x - w * .48, ys + 70 * s, x + w * .48, yb - 10 * s), '#1c0c0a', { card: false, sh: false });
  let gems = `<path d="M${r1(x - w * .62)},${r1(ys + 20 * s)} H${r1(x + w * .62)} M${r1(x - w * .62)},${r1(ys + 54 * s)} H${r1(x + w * .62)}" stroke="#7a2a22" stroke-width="${r1(5 * s)}"/>`;
  for (let k = 0; k < 9; k++) gems += `<circle cx="${r1(x - w * .55 + k * w * 1.1 / 8)}" cy="${r1(ys + 37 * s)}" r="${r1(6 * s)}" fill="${k % 2 ? '#2f6f6a' : '#9c2a22'}" stroke="#f3dfa6" stroke-width="1.4"/>`;
  a += piece(RR(x - w * .62, ys, x + w * .62, ys + 70 * s), 'url(#goldV)', { cw: 6, card: '#f3dfa6', extra: gems });
  a += piece(`M${r1(x - w * .5)},${r1(ys)} C${r1(x - w * .5)},${r1(ys - 30 * s)} ${r1(x + w * .5)},${r1(ys - 30 * s)} ${r1(x + w * .5)},${r1(ys)} Z`, '#8e2a24', { cw: 4, trim: C.gold, tw: 5, dots: C.goldL });
  for (const d of [-1, 1]) { // lion armrests facing out
    const lx = x + d * w * .56;
    a += piece(RR(lx - 34 * s, ys - 70 * s, lx + 34 * s, ys + 6 * s), 'url(#goldV)', { cw: 4, extra: `<path d="M${r1(lx - 34 * s)},${r1(ys - 30 * s)} H${r1(lx + 34 * s)}" stroke="#7a2a22" stroke-width="3"/>` });
    a += piece(`M${r1(lx + d * 10 * s)},${r1(ys - 20 * s)} L${r1(lx + d * 30 * s)},${r1(ys + 66 * s)} L${r1(lx + d * 50 * s)},${r1(ys + 66 * s)} L${r1(lx + d * 40 * s)},${r1(ys - 20 * s)} Z`, 'url(#goldV)', { cw: 4 });
    a += lionHeadArt(lx + d * 22 * s, ys - 96 * s, s * 1.05, d);
  }
  const fh = seat * .5, sx = x + (o.stool ?? 0) * s; // footstool
  a += piece(RR(sx - 120 * s, yb - fh, sx + 120 * s, yb), 'url(#goldV)', { cw: 5, card: '#f3dfa6', extra: `<path d="M${r1(sx - 120 * s)},${r1(yb - fh + 14 * s)} H${r1(sx + 120 * s)}" stroke="#7a2a22" stroke-width="${r1(6 * s)}"/>` + [-80, -40, 0, 40, 80].map(dx => `<circle cx="${r1(sx + dx * s)}" cy="${r1(yb - fh * .45)}" r="${r1(5 * s)}" fill="#9c2a22" stroke="#f3dfa6" stroke-width="1.2"/>`).join('') });
  return { layer: o.layer ?? 1, nodes: [A(fx(a))] };
};

// golden Lanka on Trikuta: a three-peaked hill, a gold wall and a crowd of towers with tiered tile roofs
// (no domes, no copy of any real temple), lit windows and a warm glow. Base y sits on the horizon / sea line.
PROPS.lanka = (o, S, P, rnd) => {
  const x = X(o, .82), yb = Y(o, .6), s = SC(o), win = o.night ? '#ffe9a0' : '#ffd78a';
  const q = (dx, dy) => `${r1(x + dx * s)},${r1(yb + dy * s)}`;
  const hill = `M${q(-360, 20)} C${q(-300, -60)} ${q(-220, -200)} ${q(-150, -236)} C${q(-110, -250)} ${q(-70, -230)} ${q(-40, -260)} C${q(-10, -300)} ${q(40, -300)} ${q(70, -262)} C${q(110, -236)} ${q(150, -250)} ${q(190, -224)} C${q(260, -180)} ${q(320, -60)} ${q(370, 20)} Z`;
  let a = piece(hill, '#2e2a1e', { card: '#8c7c5c', cw: 6, extra: `<path d="M${q(-250, -80)} C${q(-200, -120)} ${q(-160, -150)} ${q(-130, -200)} M${q(230, -90)} C${q(200, -130)} ${q(170, -170)} ${q(150, -210)}" stroke="#4a4232" stroke-width="3" fill="none"/>` });
  const B = [[-250, -96, 58, 56, 1], [-196, -170, 66, 84, 2], [-120, -226, 74, 110, 3], [-48, -262, 62, 96, 2], [32, -292, 92, 158, 4], [112, -250, 70, 112, 3], [184, -200, 66, 88, 2], [256, -120, 58, 60, 2], [-10, -200, 66, 70, 2], [90, -170, 60, 62, 1], [-170, -110, 64, 54, 1], [190, -110, 62, 54, 1]];
  B.sort((p0, q0) => (p0[1] - p0[3]) - (q0[1] - q0[3]));
  for (const [dx, dy, bw0, bh0, tiers] of B) {
    const cx = x + dx * s, top = yb + dy * s, bw = bw0 * s, bh = bh0 * s, by = top + bh;
    let wins = ''; const nr = Math.max(1, Math.floor(bh / (30 * s)));
    for (let r = 0; r < nr; r++) for (const fx0 of [-.22, .22]) wins += `<path d="${RR(cx + fx0 * bw - 6 * s, top + 14 * s + r * 30 * s, cx + fx0 * bw + 6 * s, top + 30 * s + r * 30 * s)}" fill="${win}" stroke="#5a3a14" stroke-width="1.2"/>`;
    a += piece(RR(cx - bw / 2, top, cx + bw / 2, by), 'url(#goldV)', { cw: 4, card: '#f3dfa6', ew: 2.2, extra: wins + `<path d="M${r1(cx - bw / 2)},${r1(top + 6 * s)} H${r1(cx + bw / 2)}" stroke="#7a2a22" stroke-width="${r1(5 * s)}"/>` });
    a += tieredRoof(cx, top + 2 * s, bw, tiers, s).svg;
  }
  const wy = yb - 40 * s; // gold city wall with merlons and a gate along the hill foot
  let wall = `M${q(-330, 10)} L${q(-330, -40)}`;
  for (let i = 0; i < 22; i++) { const d0 = -330 + i * 30; wall += ` L${q(d0 + 8, -40)} L${q(d0 + 8, -56)} L${q(d0 + 22, -56)} L${q(d0 + 22, -40)}`; }
  wall += ` L${q(330, -40)} L${q(330, 10)} Z`;
  a += piece(wall, 'url(#goldV)', { cw: 5, card: '#f3dfa6', extra: `<path d="M${q(-26, 10)} L${q(-26, -34)} L${q(26, -34)} L${q(26, 10)} Z" fill="#2a1408" stroke="#3b2608" stroke-width="2"/>` });
  return { layer: o.layer ?? 0, nodes: [liveGlow(x, wy - 150 * s, 470 * s, '#f2b766', o.night ? .42 : .3, P, P + 'g'), A(fx(a))], anim: (t, p) => { p[P + 'g'] = 1 + .05 * Math.sin(t * 1.7); } };
};

// Ram Setu: a causeway of floating stones across the sea, every other front stone marked राम in vermilion
// (drawn live in the Devanagari font). y = the walking surface (where feet stand).
PROPS.setu = (o, S, P, rnd) => {
  const yf = Y(o, .64), yt = yf - 44 * U, yb = yf + (o.depth ?? 120) * U, x0 = STAGE.xl - 40, x1 = STAGE.xr + 40;
  const tones = ['#9a8f78', '#a89c82', '#8c826c', '#b0a488', '#958a70'];
  let a = piece(RR(x0, yt + 6 * U, x1, yb), '#4a4438', { card: '#cdbd97', cw: 5 });
  for (const [r0, ry1, wMin] of [[yt, yt + 22 * U, 60], [yt + 20 * U, yf + 2 * U, 74]]) {
    let cx = x0 - rnd() * 40 * U;
    while (cx < x1) { const ww = (wMin + rnd() * 40) * U; a += piece(rrect(cx + 2 * U, r0, cx + ww - 2 * U, ry1, 8 * U), shade(tones[(rnd() * 5) | 0], .12), { cw: 3, ew: 2, card: '#e0d2ae', sh: false }); cx += ww; }
  }
  const marks = []; let cx = x0 - rnd() * 60 * U, k = 0;
  while (cx < x1) {
    const ww = (118 + rnd() * 40) * U, y0 = yf + 4 * U + rnd() * 6 * U, y1 = yb - 2 * U - rnd() * 8 * U;
    a += piece(rrect(cx + 3 * U, y0, cx + ww - 3 * U, y1, 18 * U), tones[(rnd() * 5) | 0], { cw: 4, ew: 2.6, card: '#e0d2ae', extra: `<path d="M${r1(cx + 14 * U)},${r1(y0 + 10 * U)} Q${r1(cx + ww * .5)},${r1(y0 + 4 * U)} ${r1(cx + ww - 14 * U)},${r1(y0 + 10 * U)}" stroke="#efe6cc" stroke-width="2" fill="none" opacity=".6"/>` });
    if (k % 2 === 0) marks.push([cx + ww / 2, (y0 + y1) / 2 + 4 * U]);
    cx += ww; k++;
  }
  const live = Lv(ctx => {
    ctx.save(); ctx.font = `700 ${r1(40 * U)}px Deva`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr';
    for (const [mx, my] of marks) { ctx.fillStyle = 'rgba(40,20,10,.35)'; ctx.fillText('राम', mx + 2 * U, my + 3 * U); ctx.fillStyle = 'rgba(184,64,30,.92)'; ctx.fillText('राम', mx, my); }
    ctx.restore();
  });
  return { layer: o.layer ?? 1, ground: true, nodes: [A(fx(a)), live] };
};

// Pushpak vimana: a golden flying chariot with a swan prow, a feathered wing, a pillared pavilion with a tiered
// roof and a pennant. Hangs on two strings and bobs.
PROPS.pushpak = (o, S, P, rnd) => {
  const x = X(o, .5), y = Y(o, .5), s = SC(o), L = (dx, dy) => `${r1(x + dx * s)},${r1(y + dy * s)}`;
  let a = '';
  for (const dx of [-130, 130]) a += piece(`M${L(dx - 40, -168)} L${L(dx + 40, -168)} L${L(dx + 34, -10)} C${L(dx + 10, -40)} ${L(dx - 10, -40)} ${L(dx - 34, -10)} Z`, '#8e2a24', { cw: 4, trim: C.gold, tw: 5, extra: `<path d="M${L(dx - 20, -160)} C${L(dx - 14, -100)} ${L(dx - 22, -60)} ${L(dx - 18, -24)}" stroke="#5e1a16" stroke-width="2.4" fill="none"/>` });
  a += piece(`M${L(-90, -170)} L${L(90, -170)} L${L(90, -10)} L${L(-90, -10)} Z`, '#2a1414', { card: false, sh: false });
  for (const dx of [-170, -90, 90, 170]) a += piece(`M${L(dx - 9, -172)} L${L(dx + 9, -172)} L${L(dx + 9, -8)} L${L(dx - 9, -8)} Z`, 'url(#goldV)', { cw: 4, extra: `<path d="M${L(dx - 9, -120)} L${L(dx + 9, -120)} M${L(dx - 9, -60)} L${L(dx + 9, -60)}" stroke="#7a2a22" stroke-width="3"/>` });
  a += piece(`M${L(-200, -168)} L${L(200, -168)} L${L(200, -186)} L${L(-200, -186)} Z`, 'url(#goldV)', { cw: 4, extra: [-160, -80, 0, 80, 160].map(dx => `<circle cx="${r1(x + dx * s)}" cy="${r1(y - 177 * s)}" r="${r1(4 * s)}" fill="#9c2a22"/>`).join('') });
  const roof = tieredRoof(x, y - 184 * s, 260 * s, 3, s * 1.2); a += roof.svg;
  // swan prow (front, right) and tail feathers (back, left)
  a += piece(`M${L(204, 6)} C${L(256, -40)} ${L(226, -110)} ${L(250, -160)} C${L(260, -188)} ${L(296, -190)} ${L(306, -168)} L${L(334, -160)} L${L(304, -150)} C${L(286, -150)} ${L(272, -142)} ${L(268, -120)} C${L(260, -80)} ${L(276, -36)} ${L(252, 8)} Z`, 'url(#goldV)', {
    cw: 5, card: '#f3dfa6', extra: `<circle cx="${r1(x + 284 * s)}" cy="${r1(y - 172 * s)}" r="${r1(4.4 * s)}" fill="#1a120a"/><path d="M${L(306, -168)} L${L(334, -160)} L${L(304, -150)} Z" fill="#c4642f"/><path d="M${L(236, -60)} C${L(246, -90)} ${L(240, -120)} ${L(252, -150)}" stroke="#f6e3a8" stroke-width="2.4" fill="none" opacity=".7"/>` });
  for (const [tx, ty] of [[-318, -120], [-288, -156], [-250, -170]]) a += piece(`M${L(-226, 4)} C${L(-250, -30)} ${L(tx - 10, ty + 30)} ${L(tx, ty)} C${L(tx + 24, ty + 10)} ${L(-214, -40)} ${L(-200, 4)} Z`, 'url(#goldV)', { cw: 4, card: '#f3dfa6', extra: `<path d="M${L(-214, 0)} C${L(-230, -40)} ${L(tx + 4, ty + 20)} ${L(tx + 6, ty + 6)}" stroke="#8d5d1f" stroke-width="2" fill="none"/>` });
  let rail = ''; for (let dx = -200; dx <= 200; dx += 25) rail += `<path d="M${L(dx, -4)} L${L(dx, -36)}" stroke="#8d5d1f" stroke-width="${r1(5 * s)}"/>`;
  a += rail + piece(`M${L(-210, -40)} L${L(210, -40)} L${L(210, -30)} L${L(-210, -30)} Z`, 'url(#goldV)', { cw: 3, ew: 2 });
  a += piece(`M${L(-250, -6)} C${L(-240, 40)} ${L(-190, 76)} ${L(-110, 82)} L${L(120, 82)} C${L(190, 76)} ${L(240, 40)} ${L(256, -6)} Z`, 'url(#goldV)', {
    cw: 7, card: '#f3dfa6', extra: `<path d="M${L(-236, 22)} C${L(-120, 34)} ${L(120, 34)} ${L(240, 22)}" stroke="#8e2a24" stroke-width="${r1(14 * s)}" fill="none"/>` +
      [-180, -120, -60, 0, 60, 120, 180].map(dx => `<circle cx="${r1(x + dx * s)}" cy="${r1(y + 29 * s)}" r="${r1(5 * s)}" fill="#f1cd7c" stroke="#3b2608" stroke-width="1.2"/>`).join('') +
      `<path d="M${L(-200, 56)} C${L(-100, 66)} ${L(100, 66)} ${L(200, 56)}" stroke="#8d5d1f" stroke-width="2.4" fill="none"/>` });
  const wing = J(P + 'wing', x - 30 * s, y + 10 * s, 0, [A(fx(piece(`M${L(-30, 10)} C${L(-90, -30)} ${L(-170, -70)} ${L(-250, -110)} C${L(-240, -84)} ${L(-226, -70)} ${L(-214, -62)} C${L(-216, -44)} ${L(-204, -32)} ${L(-190, -28)} C${L(-190, -12)} ${L(-176, 0)} ${L(-160, 2)} C${L(-150, 16)} ${L(-120, 26)} ${L(-90, 30)} C${L(-60, 34)} ${L(-40, 26)} ${L(-30, 10)} Z`, 'url(#goldV)', {
    cw: 5, card: '#f3dfa6', extra: `<path d="M${L(-50, 14)} C${L(-110, -10)} ${L(-170, -50)} ${L(-230, -96)} M${L(-70, 22)} C${L(-120, 4)} ${L(-170, -20)} ${L(-200, -44)} M${L(-90, 26)} C${L(-130, 18)} ${L(-160, 4)} ${L(-176, -6)}" stroke="#8d5d1f" stroke-width="2" fill="none"/>` })))]);
  const fy0 = roof.top - 70 * s;
  const pole = `<path d="M${r1(x)},${r1(roof.top + 30 * s)} L${r1(x)},${r1(fy0)}" stroke="#5a3a20" stroke-width="${r1(4 * s)}"/>`;
  const flag = J(P + 'flag', x, fy0, 0, [A(fx(piece(`M${r1(x)},${r1(fy0)} L${r1(x + 70 * s)},${r1(fy0 + 12 * s)} L${r1(x + 50 * s)},${r1(fy0 + 20 * s)} L${r1(x + 70 * s)},${r1(fy0 + 30 * s)} L${r1(x)},${r1(fy0 + 34 * s)} Z`, '#8e2a24', { cw: 4, trim: C.gold, tw: 4 })))]);
  const strings = stringLine(x - 150 * s, S.flyY, y - 180 * s, .45) + stringLine(x + 150 * s, S.flyY, y - 180 * s, .45);
  const ph = rnd() * 6;
  return { layer: 'hang', nodes: [J(P + 'b', x, y - 180 * s, 0, [liveGlow(x, y - 40 * s, 360 * s, '#f2c26a', .22, P, P + 'g'), A(strings), A(fx(pole + a)), wing, flag])],
    anim: (t, p) => { p[P + 'b'] = { a: 1.4 * Math.sin(2 * Math.PI * t / 3.4 + ph), y: 9 * U * Math.sin(2 * Math.PI * t / 2.3 + ph) }; p[P + 'wing'] = 5 * Math.sin(2 * Math.PI * t / 1.6 + ph); p[P + 'flag'] = { sx: 1 + .08 * Math.sin(t * 4.2), a: 2 * Math.sin(t * 3) }; p[P + 'g'] = 1 + .05 * Math.sin(t * 2.1); } };
};
Object.assign(PROP_ALIAS, { vimana: 'pushpak', pushpaka: 'pushpak', pushpak_vimana: 'pushpak', ram_setu: 'setu', bridge: 'setu', lanka_city: 'lanka', throne_room: 'lanka_hall', simhasan: 'lanka_throne', ravan_throne: 'lanka_throne', ashram: 'parnakuti', leaf_hut: 'parnakuti', panchavati: 'parnakuti', vat: 'banyan', banyan_tree: 'banyan', flower: 'flowers' });

// idle life for the golden deer: tail flicks, the head turns a little, the coat glints (pose._t drives the glints)
PS_HOOKS.idle.push((a, P, tau, add, sn) => {
  if (a.type !== 'golden_deer' && a.type !== 'deer' && a.type !== 'maricha') return;
  add('m.tail', 22 * Math.max(0, Math.sin(2 * Math.PI * tau / 1.9 + a.phase)) ** 6); add('m.head', 3 * sn(2.6, .5)); add('m.neck', 1.6 * sn(2.6));
});
