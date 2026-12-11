// puppet-stage library: jointed animals, all drawn facing RIGHT with body centre near (0,0).
// Each builder returns { back, main, rail?, foot, seat?, pivot } where foot = ground y, seat = rider transform,
// pivot = ground point the whole animal tips about (rear / fall).
'use strict';

const COATS = {
  black: ['#221d1f', '#151113', '#30282a', '#7d6c50'], bay: ['#5b3523', '#432617', '#1e1612', '#9a7a52'], chestnut: ['#7a4428', '#5a311c', '#4a2616', '#a98a5e'],
  grey: ['#bdb6a6', '#9a9384', '#e6e0d2', '#e0d4b2'], white: ['#ddd6c6', '#bab3a3', '#f0ebdf', '#e9dfc4'], dun: ['#a7814f', '#86663c', '#3a2a1a', '#c8ad7e'],
};

// ============ HORSE (rideable) ============
const HORSE_FOOT = 222;
function horseLeg(p, id, col, hind, card) {
  const ul = hind ? 96 : 86;
  const upper = hind
    ? 'M-32,-8 C-34,-38 30,-42 32,-8 C34,24 22,58 14,96 C8,103 -8,103 -12,96 C-20,62 -30,30 -32,-8 Z'
    : 'M-24,-6 C-26,-26 24,-28 24,-6 C26,16 20,48 12,86 C7,92 -8,92 -11,86 C-16,52 -22,22 -24,-6 Z';
  const lower = hind
    ? 'M-15,-6 C-22,-4 -20,8 -13,12 L-8,22 L-7,56 C-12,60 -12,70 -8,74 L9,74 C13,70 12,60 8,56 L9,16 C12,8 12,-4 8,-8 C2,-12 -8,-10 -15,-6 Z'
    : 'M-12,-4 C-12,-14 12,-14 12,-4 C11,8 9,14 8,20 L7,56 C12,60 13,70 9,74 L-8,74 C-12,70 -12,60 -7,56 L-8,20 C-10,14 -12,8 -12,-4 Z';
  const hoof = piece('M-8,-2 L8,-2 L13,15 L-1,17 Z', col, { cw: 4, card }) +
    piece('M-5,13 L17,13 C21,19 23,25 23,30 L-7,30 C-7,24 -6,18 -5,13 Z', '#0d0b0a', { cw: 4, card, extra: `<path d="M-5,15 H18" stroke="${C.gold}" stroke-width="3"/>` });
  return J(p + id + 'u', 0, 0, 0, [
    A(piece(upper, col, { card, extra: hind ? '<path d="M-18,6 C-12,30 -4,56 2,80" fill="none" stroke="#ffffff18" stroke-width="2"/>' : '' })),
    J(p + id + 'l', 0, ul, 0, [T(0, ul, [
      A(piece(lower, col, { card })),
      J(p + id + 'h', 0, 72, 0, [T(0, 72, [A(hoof)])]),
      A(pin(0, 72, 5.5))]),
    A(pin(0, ul, 7))]),
    A(pin(0, 0, 9))]);
}
function buildHorse(p, o = {}) {
  const co = COATS[o.coat] || COATS.black, H1 = co[0], H2 = co[1], MANE = co[2], card = co[3];
  const capC = CLOTH[o.color] || CLOTH.oxblood;
  const body = 'M148,46 C172,30 186,-4 178,-38 C170,-70 146,-94 110,-98 C72,-92 34,-80 -8,-82 C-56,-84 -96,-106 -140,-100 C-178,-94 -198,-58 -194,-20 C-190,14 -174,40 -146,50 C-110,60 -70,56 -40,58 C20,62 90,60 148,46 Z';
  const neck = 'M-40,-14 C-30,-66 -4,-118 34,-156 C48,-170 64,-178 80,-176 L96,-150 C90,-128 80,-104 72,-80 C62,-44 58,-6 54,34 C20,44 -24,28 -40,-14 Z';
  const head = 'M-10,-6 C2,-20 22,-18 34,-8 C54,10 78,46 96,78 C104,92 104,106 94,112 C84,117 72,112 64,104 C56,96 48,92 38,90 C16,86 -8,68 -16,44 C-21,26 -19,6 -10,-6 Z';
  const tail = 'M0,0 C-30,10 -50,46 -56,96 C-60,136 -50,166 -34,186 C-42,148 -34,106 -18,66 C-8,42 0,22 12,8 Z';
  const P0 = [-34, -26], P1 = [-2, -140], P2 = [78, -178];
  const B = t => [(1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * P1[0] + t * t * P2[0], (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * P1[1] + t * t * P2[1]];
  const N = t => { const tx = 2 * (1 - t) * (P1[0] - P0[0]) + 2 * t * (P2[0] - P1[0]), ty = 2 * (1 - t) * (P1[1] - P0[1]) + 2 * t * (P2[1] - P1[1]), l = Math.hypot(tx, ty); return [ty / l, -tx / l]; };
  const out = [], inn = [];
  for (let i = 0; i <= 14; i++) { const t = i / 14, b = B(t), nn = N(t), len = (i % 2 ? 26 : 10) * (1 - t * .35); out.push(`${r1(b[0] + nn[0] * len)},${r1(b[1] + nn[1] * len)}`); inn.push(`${r1(b[0] - nn[0] * 14)},${r1(b[1] - nn[1] * 14)}`); }
  const mane = 'M' + out.join(' L') + ' L' + inn.reverse().join(' L') + ' Z';
  const light = o.coat === 'white' || o.coat === 'grey';
  const lineC = light ? '#8d8676' : shade(H1, .18);
  const headG = J(p + 'head', 78, -168, 0, [T(78, -168, [
    A(piece('M4,-10 L8,-48 L20,-14 Z', H1, { cw: 5, card }) + piece('M-8,-8 L-6,-44 L6,-10 Z', H1, { cw: 5, card }) +
      piece('M-2,-14 C-10,-34 4,-44 10,-32 C12,-24 8,-16 -2,-14 Z', capC[0], { cw: 4, sh: false }) +
      piece(head, H1, { card, extra: eyeArt(30, 16, .95) + `<path d="${star(41, 3, 9, 3.5, 4)}" fill="#f4e8cc"/>` +
        `<circle cx="89" cy="97" r="3.4" fill="#0a0808"/><path d="M78,108 C86,111 92,111 98,108" stroke="#0a0808" stroke-width="2" fill="none"/>` +
        `<path d="M6,-8 C18,22 36,54 56,86 M16,-12 C24,-2 32,4 42,2 M50,74 C64,70 80,74 92,82 M58,100 C70,92 84,92 98,98" fill="none" stroke="${C.gold}" stroke-width="4" stroke-linecap="round"/>` +
        `<circle cx="56" cy="86" r="5" fill="url(#pinG)" stroke="#3b2608" stroke-width="1"/>` })),
    K(p + 'face', 40, 40, 70)]), A(pin(78, -168, 8))]);
  const back = [T(104, 34, [horseLeg(p, 'ff', H2, false, card)]), T(-156, 24, [horseLeg(p, 'hf', H2, true, card)])];
  const main = [
    J(p + 'tail', -184, -64, 0, [T(-184, -64, [A(piece(tail, MANE, { card, extra: `<path d="M-4,14 C-28,42 -38,102 -36,164 M0,24 C-20,62 -24,112 -20,152" fill="none" stroke="${shade(MANE, .25)}" stroke-width="1.8"/>` }))]), A(pin(-184, -64, 8))]),
    J(p + 'neck', 120, -70, 0, [T(120, -70, [
      A(piece(mane, MANE, { cw: 5, card }) + piece(neck, H1, { card, extra: `<path d="M-22,-36 C-4,-88 22,-130 60,-160" fill="none" stroke="${lineC}" stroke-width="2"/>` }) +
        `<path d="M-14,26 C14,30 40,26 62,16" stroke="${C.gold}" stroke-width="5" fill="none"/><circle cx="24" cy="30" r="9" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.5"/>`),
      headG]), A(pin(120, -70, 10))]),
    A(piece(body, H1, { card, extra: `<path d="M-160,16 C-100,36 40,38 150,22 M-150,-60 C-140,-30 -146,0 -160,18" fill="none" stroke="${lineC}" stroke-width="2"/>` }) +
      (o.caparison === false ? '' : piece('M-82,-90 C-42,-80 18,-80 56,-92 C64,-60 66,-28 60,0 L46,12 L31,2 L16,14 L0,4 L-16,14 L-32,4 L-48,14 L-64,4 C-76,-28 -82,-58 -82,-90 Z', fabric(o.pattern || 'lozenge', o.color || 'oxblood'), {
        trim: C.gold, tw: 7, dots: '#f0d48e', extra: [46, 16, -16, -48].map(x => `<circle cx="${x}" cy="${x === 46 ? 16 : 18}" r="4" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`).join('') }))),
    T(130, 34, [horseLeg(p, 'fn', H1, false, card)]),
    T(-132, 24, [horseLeg(p, 'hn', H1, true, card)]),
  ];
  return { back, main, foot: HORSE_FOOT, seat: [-16, -92, .84], pivot: [-140, HORSE_FOOT], height: 420 };
}
function horseRest(p) {
  const P = { neck: -4, head: 6, tail: 8, fnu: -6, fnl: 4, fnh: 2, ffu: 10, ffl: -6, ffh: -2, hnu: 8, hnl: -4, hnh: 0, hfu: -8, hfl: 6, hfh: 0 };
  const o = {}; for (const k in P) o[p + k] = P[k]; return o;
}

// ============ WAR ELEPHANT (with howdah) ============
const ELE_FOOT = 236;
function eleLeg(p, id, col) {
  const lineC = shade(col, -.35);
  const upper = 'M-40,0 A40,40 0 0 1 40,0 C41,30 37,60 33,86 C20,93 -20,93 -33,86 C-37,60 -41,30 -40,0 Z';
  const lower = 'M-33,-4 C-20,-10 20,-10 33,-4 C31,20 28,40 29,54 C33,62 38,68 39,78 L-39,78 C-38,68 -33,62 -29,54 C-28,40 -31,20 -33,-4 Z';
  const nails = `<path d="M-30,78 a8,6 0 0 1 16,0 M-8,78 a8,6 0 0 1 16,0 M14,78 a8,6 0 0 1 16,0" fill="#e8dcc0" stroke="${EDGE}" stroke-width="1.6"/>`;
  return J(p + id + 'u', 0, 0, 0, [
    A(piece(upper, col, { extra: `<path d="M-30,30 C-20,34 -6,34 4,30 M-28,56 C-16,60 0,60 10,56" fill="none" stroke="${lineC}" stroke-width="1.8"/>` })),
    J(p + id + 'l', 0, 84, 0, [T(0, 84, [A(piece(lower, col, { extra:
      `<path d="M-26,4 C-12,10 12,10 26,4 M-24,12 C-10,17 10,17 24,12" fill="none" stroke="${lineC}" stroke-width="2"/>` +
      `<path d="M-30,40 H30 M-30,50 H30" stroke="url(#goldV)" stroke-width="6"/>` + nails }))]), A(pin(0, 84, 8))]),
    A(pin(0, 0, 10))]);
}
function buildElephant(p, o = {}) {
  const E = o.tone === 'dark' ? '#5e5850' : '#7b746b', ED = shade(E, -.22);
  const capFill = fabric(o.pattern || 'scale', o.color || 'oxblood');
  const body = 'M-250,-20 C-262,-120 -200,-190 -100,-198 C-20,-204 80,-200 150,-176 C210,-156 240,-110 238,-40 C236,20 222,70 190,96 C120,120 -100,124 -190,100 C-232,88 -248,40 -250,-20 Z';
  const headP = 'M-50,-40 C-40,-110 30,-132 82,-112 C122,-96 138,-52 134,0 C132,40 122,70 106,90 L62,96 C22,80 -20,50 -40,20 C-52,4 -54,-20 -50,-40 Z';
  const ear = 'M0,-80 C-40,-86 -72,-52 -74,0 C-76,50 -52,92 -10,94 C10,82 20,40 22,0 C24,-40 18,-70 0,-80 Z';
  const segs = [[46, 50, 42], [42, 42, 34], [38, 34, 28], [34, 28, 22], [30, 22, 17], [26, 17, 13]];
  let trunk = null;
  for (let i = segs.length - 1; i >= 0; i--) {
    const [L, w1, w2] = segs[i];
    const art = A(piece(cap(L, w1, w2), E, { cw: 5, shs: .6, extra: `<path d="M${-w1 * .4},${L * .35} H${w1 * .4} M${-w2 * .4},${L * .7} H${w2 * .4}" stroke="#3e3934" stroke-width="1.6"/>` + (i === segs.length - 1 ? `<path d="M-6,${L + 4} C0,${L + 14} 10,${L + 12} 12,${L + 2}" fill="${ED}" stroke="${EDGE}" stroke-width="1.6"/>` : '') }));
    trunk = J(p + 'tr' + (i + 1), 0, 0, 0, [art, trunk ? T(0, L - 4, [trunk]) : null, A(pin(0, 0, i < 2 ? 8 : 6))]);
  }
  const tusk = 'M-6,-6 C14,18 46,30 76,22 C62,40 22,44 -6,20 Z';
  let bells = ''; for (let i = 0; i < 6; i++) bells += `<circle cx="${r1(101 + i * .6)}" cy="${-20 + i * 15}" r="4" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`;
  const headG = J(p + 'head', 196, -118, 0, [T(196, -118, [
    T(108, 82, [trunk]),
    A(piece(headP, E, { extra: eyeArt(80, -26, 1.05) + '<path d="M60,-20 C66,-6 80,0 96,-6 M40,10 C54,20 74,24 92,20" fill="none" stroke="#3e3934" stroke-width="1.8"/>' }) +
      (o.armor === false ? '' : piece('M66,-122 C98,-116 126,-92 134,-58 C140,-22 134,22 122,62 L100,66 C104,30 104,-8 98,-40 C92,-72 82,-102 66,-122 Z', capFill, { trim: C.gold, tw: 6, dots: C.goldL, extra: `<path d="${star(116, -40, 11, 4, 8)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.2"/>` }) + bells) +
      `<g transform="translate(96,70)">${piece(tusk, '#efe4c8', { cw: 5, extra: '<path d="M30,24 L34,40 M38,26 L42,38" stroke="url(#goldV)" stroke-width="6"/>' })}</g>`),
    J(p + 'ear', 8, -64, 0, [T(8, -10, [A(piece(ear, E, { extra: '<path d="M-10,-60 C-44,-40 -56,10 -40,60 M0,-50 C-24,-20 -30,30 -16,70" fill="none" stroke="#5a544d" stroke-width="2"/>' }))]), A(pin(8, -64, 9))]),
    A(`<path d="M80,104 C80,120 72,128 64,128 C56,128 50,120 50,104" fill="url(#goldV)" stroke="#3b2608" stroke-width="2"/>`),
    K(p + 'face', 80, -26, 80)]), A(pin(196, -118, 11))]);
  const howdah = o.howdah !== false;
  const parasol = howdah && o.parasol !== false ? J(p + 'para', -96, -250, 0, [A(
    piece('M-100,-250 L-92,-250 L-92,-700 L-100,-700 Z', '#5a3a20', { cw: 4 }) +
    `<g transform="translate(0,-60)">` + piece('M-196,-600 C-180,-680 -12,-680 4,-600 Z', C.oxblood, { trim: C.gold, tw: 8, extra:
      (() => { let s = ''; for (let i = 0; i < 11; i++) { const x = -192 + i * 19.2; s += `<path d="M${r1(x)},-600 l4,22 l4,-22" fill="${C.goldL}" stroke="#5f3e12" stroke-width="1.2"/>`; } return s; })() +
      '<path d="M-96,-672 C-120,-650 -150,-626 -176,-604 M-96,-672 C-72,-650 -42,-626 -16,-604 M-96,-672 V-602" stroke="#4a1611" stroke-width="2" fill="none"/>' }) +
    `<circle cx="-96" cy="-680" r="9" fill="url(#pinG)" stroke="#3b2608" stroke-width="1.5"/></g>`)]) : null;
  const back = [T(126, 70, [eleLeg(p, 'ff', ED)]), T(-140, 66, [eleLeg(p, 'hf', ED)]), parasol,
    howdah ? A(piece('M-120,-186 L104,-186 L98,-300 L-114,-300 Z', '#3b2616')) : null];
  let tassels = ''; for (let i = 0; i < 8; i++) { const x = 162 - i * 45 - 22.5; tassels += `<path d="M${x},70 L${x},94" stroke="#5f3e12" stroke-width="2"/><path d="M${x - 6},92 L${x + 6},92 L${x + 3},108 L${x - 3},108 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/>`; }
  const capD = (() => { let d = 'M-198,-146 C-110,-176 60,-180 158,-150 C170,-90 170,-20 162,52'; for (let i = 0; i < 8; i++) { const x0 = 162 - i * 45, x1 = x0 - 45; d += ` Q${x0 - 22.5},88 ${x1},52`; } return d + ' C-200,0 -204,-80 -198,-146 Z'; })();
  const main = [
    J(p + 'tail', -246, -60, 0, [T(-246, -60, [A(piece('M0,0 C-14,30 -18,80 -14,130 L-6,130 C-6,80 -2,40 8,6 Z', E, { cw: 4 }) + piece('M-20,126 C-26,150 -16,170 -10,174 C-4,166 2,150 -2,126 Z', '#2e2a26', { cw: 4 }))]), A(pin(-246, -60, 7))]),
    A(piece(body, E, { extra: '<path d="M-200,40 C-120,60 60,64 200,40 M-220,-40 C-200,-10 -196,30 -206,70" fill="none" stroke="#5a544d" stroke-width="2"/>' }) +
      (o.caparison === false ? '' : piece(capD, capFill, { trim: C.gold, tw: 12, dots: C.goldL, extra: tassels + `<path d="${star(-16, -50, 34, 14, 12)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.6"/>` }))),
    headG,
    T(150, 74, [eleLeg(p, 'fn', E)]),
    T(-164, 70, [eleLeg(p, 'hn', E)]),
  ];
  const rail = howdah ? [A(piece('M-130,-186 L120,-186 L112,-262 L-122,-262 Z', '#6a4524', { trim: C.gold, tw: 7, extra:
      (() => { let s = ''; for (let i = 0; i < 6; i++) { const x = -96 + i * 40; s += `<path d="M${x},-252 C${x - 10},-230 ${x - 10},-214 ${x},-196 C${x + 10},-214 ${x + 10},-230 ${x},-252 Z" fill="#2b1a0e" stroke="${C.gold}" stroke-width="2"/>`; } return s; })() }) +
    piece('M-136,-274 L128,-274 L126,-260 L-134,-260 Z', 'url(#goldV)', { cw: 5 }))] : [];
  return { back, main, rail, foot: ELE_FOOT, seat: howdah ? [-6, -210, 1.12] : [-20, -230, 1.0], seatMode: howdah ? 'sit' : 'ride', riderBehindRail: howdah, pivot: [-150, ELE_FOOT], height: 560 };
}
function elephantRest(p) {
  const P = { head: 2, ear: 6, tr1: -6, tr2: -8, tr3: -10, tr4: -14, tr5: -20, tr6: -26, tail: 6, fnu: -4, fnl: 2, hnu: 4, hnl: -2, ffu: 6, ffl: -3, hfu: -4, hfl: 2 };
  const o = {}; for (const k in P) o[p + k] = P[k]; return o;
}

// ============ CAMEL ============
const CAMEL_FOOT = 250;
function camelLeg(p, id, col, hind) {
  const up = hind ? 'M-26,-8 C-28,-30 24,-32 24,-8 C24,30 14,70 9,110 L-9,110 C-14,70 -24,30 -26,-8 Z' : 'M-18,-4 C-20,-20 18,-20 18,-4 C17,34 12,74 9,110 L-9,110 C-12,74 -16,34 -18,-4 Z';
  return J(p + id + 'u', 0, 0, 0, [A(piece(up, col)),
    J(p + id + 'l', 0, 108, 0, [T(0, 108, [A(piece('M-13,-6 C-14,-16 14,-16 13,-6 C10,0 8,6 7,12 L6,96 L-6,96 L-7,12 C-8,6 -10,0 -13,-6 Z', col) +
      piece('M-13,94 L14,94 C24,98 28,108 22,112 L-14,112 C-20,108 -18,98 -13,94 Z', shade(col, -.3), { cw: 4 }))]), A(pin(0, 108, 7))]),
    A(pin(0, 0, 9))]);
}
function buildCamel(p, o = {}) {
  const c = o.coat === 'dark' ? '#8a6a44' : '#b8915e', cd = shade(c, -.2), fab = fabric(o.pattern || 'stripes', o.color || 'terracotta');
  const body = 'M150,10 C168,-10 168,-40 150,-58 C136,-70 116,-72 100,-66 C88,-104 60,-150 14,-152 C-34,-154 -64,-112 -84,-82 C-114,-82 -142,-66 -152,-40 C-162,-10 -152,18 -130,28 C-60,42 60,40 150,10 Z';
  const neck1 = 'M-24,-14 C8,-34 52,-14 72,26 C80,46 76,60 64,64 C48,40 18,22 -16,26 Z';
  const neck2 = 'M-14,12 C-16,-30 -8,-72 4,-104 L30,-98 C22,-70 18,-30 16,12 Z';
  const head = 'M-16,-10 C-8,-28 20,-30 42,-18 C58,-10 70,4 68,18 C66,28 54,30 44,26 C42,32 34,36 26,32 C14,28 0,22 -8,14 C-18,6 -20,-2 -16,-10 Z';
  const headG = J(p + 'head', 18, -96, 0, [T(18, -96, [
    A(piece('M-10,-14 L-4,-32 L4,-16 Z', c, { cw: 4 }) + piece(head, c, { extra: eyeArt(16, -8, .85, { lash: true }) + '<circle cx="60" cy="6" r="2.6" fill="#1a120a"/><path d="M44,26 C50,24 58,22 64,20" fill="none" stroke="#1a120a" stroke-width="2"/>' +
      `<path d="M-6,0 C10,-6 30,-8 50,-4" fill="none" stroke="${C.oxblood}" stroke-width="4"/><circle cx="20" cy="-6" r="4" fill="url(#goldV)"/>` }) ),
    K(p + 'face', 24, -6, 50)]), A(pin(18, -96, 7))]);
  const neckG = J(p + 'neck', 136, -40, 0, [T(136, -40, [A(piece(neck1, c)), J(p + 'neck2', 62, 46, 0, [T(62, 46, [A(piece(neck2, c, { extra: '<path d="M2,0 C2,-40 8,-70 14,-96" fill="none" stroke="#00000022" stroke-width="2"/>' })), headG]), A(pin(62, 46, 8))])]), A(pin(136, -40, 9))]);
  let tas = ''; for (let i = 0; i < 6; i++) { const x = -60 + i * 26; tas += `<path d="M${x},36 l0,16" stroke="#5f3e12" stroke-width="2"/><circle cx="${x}" cy="56" r="5" fill="${C.oxblood}" stroke="#3b2608" stroke-width="1.2"/>`; }
  const main = [
    J(p + 'tail', -150, -40, 0, [T(-150, -40, [A(piece('M0,0 C-10,20 -14,50 -12,80 L-4,80 C-4,50 -2,24 6,4 Z', cd, { cw: 4 }) + piece('M-16,76 C-20,96 -12,108 -8,110 C-2,104 2,92 -2,76 Z', '#3a2a1a', { cw: 4 }))]), A(pin(-150, -40, 6))]),
    neckG,
    A(piece(body, c, { extra: '<path d="M-130,10 C-60,24 60,22 140,4" fill="none" stroke="#00000022" stroke-width="2"/>' }) +
      piece('M-70,-110 C-40,-150 60,-150 84,-100 C90,-60 86,-10 80,30 L-74,32 C-80,-10 -80,-70 -70,-110 Z', fab, { trim: C.gold, tw: 8, dots: C.goldL, extra: tas }) +
      piece('M-30,-150 C-10,-170 34,-170 50,-146 L44,-132 C24,-150 -6,-150 -24,-136 Z', 'url(#goldV)', { cw: 4 })),
    T(110, 24, [camelLeg(p, 'fn', c, false)]),
    T(-112, 18, [camelLeg(p, 'hn', c, true)]),
  ];
  const back = [T(88, 22, [camelLeg(p, 'ff', cd, false)]), T(-134, 16, [camelLeg(p, 'hf', cd, true)])];
  return { back, main, foot: CAMEL_FOOT - 18, seat: [0, -190, .84], pivot: [-112, CAMEL_FOOT - 18], height: 480 };
}
function camelRest(p) { const P = { neck: 0, neck2: 0, head: 4, tail: 6, fnu: -4, fnl: 2, ffu: 6, ffl: -2, hnu: 5, hnl: -3, hfu: -5, hfl: 3 }; const o = {}; for (const k in P) o[p + k] = P[k]; return o; }

// ============ LION ============
const LION_FOOT = 150;
function lionLeg(p, id, col, hind) {
  const up = hind ? 'M-30,-10 C-32,-36 28,-38 30,-10 C30,20 20,50 12,70 L-12,70 C-20,46 -30,18 -30,-10 Z' : 'M-22,-8 C-24,-26 22,-26 22,-8 C22,20 18,46 14,70 L-12,70 C-16,46 -22,20 -22,-8 Z';
  return J(p + id + 'u', 0, 0, 0, [A(piece(up, col)),
    J(p + id + 'l', 0, 68, 0, [T(0, 68, [A(piece('M-13,-6 C-14,-16 14,-16 13,-6 L11,50 L-11,50 Z', col) +
      piece('M-14,46 C-16,58 -10,64 0,64 L24,64 C32,64 32,54 24,50 L12,44 C4,42 -8,42 -14,46 Z', col, { extra: '<path d="M8,64 V56 M16,64 V56" stroke="#1a120a" stroke-width="1.6"/>' }))]), A(pin(0, 68, 7))]),
    A(pin(0, 0, 9))]);
}
function buildLion(p, o = {}) {
  const c = '#c08a48', cd = shade(c, -.2), mc = o.mane || '#7a4a22';
  const body = 'M150,-10 C158,-46 136,-74 96,-78 C40,-84 -40,-78 -100,-70 C-150,-64 -170,-30 -162,6 C-152,36 -122,44 -92,42 C-20,48 60,48 120,36 C138,30 148,14 150,-10 Z';
  let rays = '';
  const n = 18, R1 = 72, R2 = 104;
  for (let i = 0; i < n; i++) { const a0 = (i / n) * Math.PI * 2, a1 = ((i + .5) / n) * Math.PI * 2, a2 = ((i + 1) / n) * Math.PI * 2; rays += `${i ? 'L' : 'M'}${r1(Math.cos(a0) * R1)},${r1(Math.sin(a0) * R1)} Q${r1(Math.cos(a1) * R2 * 1.1)},${r1(Math.sin(a1) * R2 * 1.1)} ${r1(Math.cos(a2) * R1)},${r1(Math.sin(a2) * R1)} `; }
  const maneD = rays + 'Z';
  const face = 'M-30,-40 C-20,-62 20,-66 44,-50 C60,-40 70,-20 68,0 C66,16 56,26 44,28 C30,32 10,30 -6,24 C-26,16 -36,-10 -30,-40 Z';
  const headG = J(p + 'head', 130, -70, 0, [T(130, -70, [
    T(10, -10, [A(piece(maneD, mc, { cw: 6, extra: `<circle r="80" fill="none" stroke="${shade(mc, .25)}" stroke-width="2" stroke-dasharray="6 8"/>` }))]),
    A(piece('M-20,-48 C-24,-64 -10,-70 -4,-58 Z', c, { cw: 4 }) + piece(face, c, { extra: eyeArt(28, -26, 1) + '<path d="M58,-6 C64,-6 68,-2 66,4 C62,8 56,6 54,2 Z" fill="#3a2416"/>' + '<path d="M40,8 C46,14 54,14 60,8" fill="none" stroke="#3a2416" stroke-width="2.2"/><circle cx="44" cy="-2" r="1.6" fill="#3a2416"/><circle cx="50" cy="0" r="1.6" fill="#3a2416"/>' })),
    J(p + 'jaw', 20, 14, 0, [A(piece('M10,14 C24,22 40,26 56,20 C56,30 44,38 30,38 C18,38 10,30 10,14 Z', shade(c, -.06), { cw: 4, sh: false }))]),
    K(p + 'face', 24, -10, 80)]), A(pin(130, -70, 9))]);
  const tail = J(p + 'tail', -160, -40, 0, [T(-160, -40, [A(piece('M0,-4 C-30,-10 -60,0 -80,24 L-74,32 C-56,12 -30,4 2,6 Z', c, { cw: 4 })),
    J(p + 'tail2', -77, 28, 0, [T(-77, 28, [A(piece('M-4,-4 C-14,20 -16,40 -12,60 L-4,60 C-6,40 -2,20 6,0 Z', c, { cw: 4 }) + piece('M-16,56 C-24,74 -14,90 -6,92 C2,84 4,70 -2,56 Z', mc, { cw: 4 }))])])]), A(pin(-160, -40, 7))]);
  const main = [tail, A(piece(body, c, { extra: '<path d="M-140,0 C-60,20 60,20 130,0" fill="none" stroke="#00000022" stroke-width="2"/>' })),
    T(104, 14, [lionLeg(p, 'fn', c, false)]), T(-118, 8, [lionLeg(p, 'hn', c, true)]), headG];
  const back = [T(84, 12, [lionLeg(p, 'ff', cd, false)]), T(-138, 6, [lionLeg(p, 'hf', cd, true)])];
  return { back, main, foot: 14 + 68 + 64, pivot: [-118, 146], height: 260 };
}
function lionRest(p) { const P = { head: 0, jaw: 0, tail: 6, tail2: -10, fnu: -4, fnl: 2, ffu: 6, ffl: -2, hnu: 4, hnl: -2, hfu: -4, hfl: 2 }; const o = {}; for (const k in P) o[p + k] = P[k]; return o; }

// ============ EAGLE (flies; hang it on a string or let it glide) ============
function buildEagle(p, o = {}) {
  const c = o.color === 'golden' ? '#8a5a2a' : '#4a3424', cl = shade(c, .25), white = '#ece2c8';
  const body = 'M70,-4 C60,-24 24,-32 -20,-26 C-60,-20 -92,-8 -104,0 C-92,12 -60,22 -20,24 C24,28 60,18 70,-4 Z';
  const wingIn = 'M0,0 C-20,-40 -60,-80 -100,-96 C-110,-70 -96,-36 -70,-14 C-50,0 -24,8 0,8 Z';
  const wingOut = 'M0,0 C-24,-10 -60,-30 -110,-34 L-118,-26 L-100,-20 L-120,-12 L-100,-6 L-116,4 L-92,6 C-60,10 -26,10 0,8 Z';
  const wing = (id, col) => J(p + id + '1', 0, 0, 0, [A(piece(wingIn, col, { extra: '<path d="M-20,-10 C-40,-30 -60,-50 -84,-70 M-30,0 C-50,-14 -70,-26 -90,-40" fill="none" stroke="#00000033" stroke-width="2"/>' })),
    J(p + id + '2', -96, -90, 0, [T(-96, -90, [A(piece(wingOut, col, { extra: '<path d="M-20,0 L-100,-24 M-20,4 L-104,-8" stroke="#00000033" stroke-width="2"/>' }))]), A(pin(-96, -90, 6))]), A(pin(0, 0, 8))]);
  const head = J(p + 'head', 60, -10, 0, [A(piece('M50,-4 C54,-30 80,-40 98,-30 C110,-24 112,-12 104,-4 C96,6 70,10 50,-4 Z', white, { extra: eyeArt(86, -22, .75) }) +
    piece('M100,-26 C114,-26 124,-16 122,-4 C120,4 114,6 110,0 C112,-8 108,-12 100,-12 Z', '#e0a83c', { cw: 4 })), K(p + 'face', 88, -20, 30)]);
  const back = [T(-6, -14, [wing('wf', shade(c, -.25))])];
  const main = [A(piece('M-96,-6 L-150,-24 L-160,-10 L-150,2 L-160,14 L-148,24 L-96,10 Z', white, { cw: 5 })),
    A(piece(body, c, { extra: '<path d="M-60,0 C-30,6 0,8 40,2" fill="none" stroke="#00000022" stroke-width="2"/>' }) +
      piece('M-10,20 L-4,40 L4,40 L8,22 Z M10,20 L16,40 L24,40 L26,20 Z', '#e0a83c', { cw: 3 })),
    head, T(10, -12, [wing('wn', cl)])];
  return { back, main, foot: 44, pivot: [0, 0], height: 200, flies: true };
}
function eagleRest(p) { const P = { wf1: 10, wf2: -10, wn1: -6, wn2: 6, head: 0 }; const o = {}; for (const k in P) o[p + k] = P[k]; return o; }

// ============ SNAKE ============
function buildSnake(p, o = {}) {
  const c = o.color === 'black' ? '#2a2a22' : '#5d6a3a', fab = fabric('lozenge', o.color === 'black' ? 'black' : 'sage');
  const N = 11, L = 34; let node = null;
  for (let i = N - 1; i >= 0; i--) {
    const w1 = 12 + 14 * Math.sin(Math.PI * Math.min(1, (i + 1.5) / N)) , w2 = 12 + 14 * Math.sin(Math.PI * Math.min(1, (i + 2.5) / N));
    const seg = `M0,${-w1 / 2} L${L},${-w2 / 2} A${w2 / 2},${w2 / 2} 0 0 1 ${L},${w2 / 2} L0,${w1 / 2} A${w1 / 2},${w1 / 2} 0 0 1 0,${-w1 / 2} Z`;
    const head = i === N - 1 ? T(L - 4, 0, [A(piece('M-6,-14 C10,-22 34,-16 44,-4 C48,2 44,8 36,10 C20,14 4,14 -6,10 Z', c, { extra: eyeArt(22, -6, .7) }) +
      `<path d="M44,0 L60,0 L66,-5 M60,0 L66,5" fill="none" stroke="#a8322a" stroke-width="2.4" stroke-linecap="round"/>`), K(p + 'face', 24, -4, 30)]) : null;
    node = J(p + 's' + i, 0, 0, 0, [A(piece(r1Path(seg), i % 2 ? fab : c, { cw: 4, sho: .3 })), node ? T(L, 0, [node]) : head]);
  }
  return { back: [], main: [T(-N * L / 2, -12, [node])], foot: 12, pivot: [0, 12], height: 40 };
}
function r1Path(d) { return d.replace(/-?\d+\.\d+/g, v => r1(+v)); }
function snakeRest(p) { const o = {}; for (let i = 0; i < 11; i++) o[p + 's' + i] = 0; return o; }

const ANIMALS = {
  horse: { build: buildHorse, rest: horseRest, scale: 1.0 },
  elephant: { build: buildElephant, rest: elephantRest, scale: .86 },
  camel: { build: buildCamel, rest: camelRest, scale: 1.0 },
  lion: { build: buildLion, rest: lionRest, scale: 1.05 },
  eagle: { build: buildEagle, rest: eagleRest, scale: .9 },
  snake: { build: buildSnake, rest: snakeRest, scale: 1.0 },
};
