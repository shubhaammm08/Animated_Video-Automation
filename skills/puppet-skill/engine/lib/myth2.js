// puppet-stage MYTHOLOGY PACK 2 (cast): Vishnu, Lakshmi, Garuda, Yama, Urmila, Nidra Devi, Ketu, Mohini, Luv, Kush,
// Valmiki, Shani, Shiva, Parvati, Ganesha, Krishna in profile, plus their held items, heads and garments.
// Loads after lib/myth.js, myth_sets.js and myth_war.js and only ADDS: every wrapper captures the function it
// replaces at load time and falls through to it, so pack 1 behaves exactly as before.
// Front (darshan) and seated-meditation poses, the serpents and the new animals live in lib/myth2_rigs.js.
// All gods and revered figures carry respect:true (no fall / trip; see myth.manifest.json). Our own cut-paper designs.
'use strict';

// ---------- palette ----------
Object.assign(SKIN, {
  vishnu_blue: '#3e6aae', krishna_blue: '#33609f', shiva_ash: '#93a6b6', yama_dark: '#384a42', shani_dark: '#2e3448',
  garuda: '#c98a3a', ganesha: '#d49a80', naga: '#3f5a3c', nidra: '#a07e74',
});
Object.assign(CLOTH, {
  lakshmi_red: ['#a3231c', '#f0c75e', '#6e1410'], urmila_teal: ['#1f6a64', '#e6c46a', '#124440'], nidra_indigo: ['#2b2b62', '#c9c9ec', '#17173a'],
  mohini_rose: ['#c0566a', '#f3d38a', '#8a3040'], parvati_green: ['#2f6a3a', '#e8c25a', '#1c4426'], yama_red: ['#6e1612', '#d8a443', '#40100c'],
  shani_blue: ['#1f2f5c', '#c9a050', '#121c3a'], ganesha_red: ['#b0301e', '#f0c75e', '#7a1c12'], ketu_smoke: ['#4a4a52', '#c9a050', '#2a2a30'],
});

// ---------- the cast (profile) ----------
const MYTH2_TYPES = {
  vishnu: { costume: 'dhoti', dhotiColor: 'pitambar', border: 'oxblood', sashColor: 'saffron', headwear: 'mukut', crownH: 1.05, beard: 'none', held: 'gada', heldBack: 'padma', fourArms: ['chakra', 'shankh'], skin: 'vishnu_blue', face: 'calm', tilak: 'u', longHair: true, jewel: true, garland: true, respect: true, scale: 1.04, label: 'Vishnu' },
  lakshmi: { costume: 'dress', sari: true, color: 'lakshmi_red', pattern: 'buti', headwear: 'mukut', crownH: .55, beard: 'none', held: 'padma', skin: 'light', face: 'calm', female: true, jewel: true, respect: true, scale: .93, label: 'Lakshmi' },
  garuda: { costume: 'dhoti', dhotiColor: 'oxblood', border: 'pitambar', short: true, sashColor: 'pitambar', headwear: 'mukut', crownH: .5, beard: 'none', held: 'none', namaskar: true, skin: 'garuda', face: 'garuda', wings: true, jewel: true, respect: true, scale: 1.0, label: 'Garuda' },
  yama: { costume: 'dhoti', dhotiColor: 'yama_red', border: 'pitambar', sashColor: 'pitambar', headwear: 'mukut', crownH: .72, beard: 'none', moustache: true, held: 'gada', heldBack: 'pasha', skin: 'yama_dark', face: 'calm', tilak: true, jewel: true, respect: true, scale: 1.06, label: 'Yama' },
  urmila: { costume: 'dress', sari: true, color: 'urmila_teal', pattern: 'leaf', headwear: 'bun', beard: 'none', held: 'none', skin: 'light', face: 'calm', female: true, jewel: true, respect: true, scale: .9, label: 'Urmila' },
  nidra: { costume: 'dress', sari: true, color: 'nidra_indigo', pattern: 'dots', headwear: 'crescent', beard: 'none', held: 'none', skin: 'nidra', face: 'sleepy', female: true, jewel: true, respect: true, scale: .94, label: 'Nidra Devi' },
  ketu: { costume: 'dhoti', dhotiColor: 'ketu_smoke', border: 'pitambar', sashColor: 'pitambar', headwear: 'none', beard: 'none', held: 'none', skin: 'naga', face: 'naga', jewel: true, respect: true, scale: 1.0, label: 'Ketu' },
  mohini: { costume: 'dress', sari: true, color: 'mohini_rose', pattern: 'buti', headwear: 'bun', beard: 'none', held: 'kalash', skin: 'light', face: 'calm', female: true, jewel: true, respect: true, scale: .93, label: 'Mohini' },
  luv: { costume: 'dhoti', dhotiColor: 'saffron', border: 'teal', short: true, sashColor: 'teal', headwear: 'topknot', beard: 'none', held: 'bow', quiver: true, skin: 'light', face: 'calm', child: true, scale: .64, headScale: 1.3, respect: true, label: 'Luv' },
  kush: { costume: 'dhoti', dhotiColor: 'teal', border: 'saffron', short: true, sashColor: 'saffron', headwear: 'topknot', beard: 'none', held: 'bow', quiver: true, skin: 'fair', face: 'calm', child: true, scale: .66, headScale: 1.3, respect: true, label: 'Kush' },
  valmiki: { costume: 'robe', color: 'saffron', pattern: 'plain', headwear: 'jata_bun', jataLow: true, hair: '#8e8679', beard: 'full', beardColor: '#ece6da', held: 'manuscript', skin: 'medium', face: 'calm', old: true, stoop: 6, respect: true, scale: .98, label: 'Valmiki' },
  shani: { costume: 'dhoti', dhotiColor: 'shani_blue', border: 'pitambar', sashColor: 'pitambar', headwear: 'mukut', crownH: .7, beard: 'none', held: 'sword', swordDown: true, skin: 'shani_dark', face: 'calm', jewel: true, respect: true, scale: 1.0, label: 'Shani' },
  shiva: { costume: 'dhoti', tigerSkin: true, headwear: 'jata_bun', crescent: true, ganga: true, thirdEye: true, tripundra: true, neckSnake: true, rudraksha: true, beard: 'none', held: 'trishul', skin: 'shiva_ash', hair: '#33241a', face: 'calm', longHair: true, respect: true, scale: 1.05, label: 'Shiva' },
  parvati: { costume: 'dress', sari: true, color: 'parvati_green', pattern: 'buti', headwear: 'mukut', crownH: .5, beard: 'none', held: 'padma', skin: 'light', face: 'calm', female: true, jewel: true, respect: true, scale: .93, label: 'Parvati' },
  ganesha: { costume: 'dhoti', dhotiColor: 'ganesha_red', border: 'pitambar', short: true, sashColor: 'pitambar', headwear: 'mukut', crownH: .55, beard: 'none', held: 'modak', skin: 'ganesha', face: 'ganesha', belly: true, broad: true, jewel: true, respect: true, scale: .96, label: 'Ganesha' },
  krishna: { costume: 'dhoti', dhotiColor: 'pitambar', border: 'teal', sashColor: 'teal', headwear: 'peacock', beard: 'none', held: 'none', flute: true, skin: 'krishna_blue', face: 'calm', tilak: 'u', longHair: true, jewel: true, garland: true, respect: true, scale: .98, label: 'Krishna' },
};
Object.assign(PERSON_TYPES, MYTH2_TYPES);
Object.assign(PERSON_ALIAS, { narayan: 'vishnu', narayana: 'vishnu', vishnuji: 'vishnu', laxmi: 'lakshmi', laxmiji: 'lakshmi', garud: 'garuda', yamraj: 'yama', yamaraj: 'yama', yamaraja: 'yama', nidra_devi: 'nidra', yoganidra: 'nidra', lav: 'luv', lava: 'luv', kusha: 'kush', valmiki_rishi: 'valmiki', shanidev: 'shani', shani_dev: 'shani', mahadev: 'shiva', shankar: 'shiva', bholenath: 'shiva', parvathi: 'parvati', uma: 'parvati', ganesh: 'ganesha', ganpati: 'ganesha', ganapati: 'ganesha', vinayak: 'ganesha', kanha: 'krishna', krishn: 'krishna' });

// ---------- held items (forearm-local: the hand is at (0,100); items point up, -y, from the hand) ----------
const M2 = {};
M2.shankh = () => piece('M-20,-8 C-30,-38 -18,-74 6,-84 C26,-90 36,-74 32,-58 C42,-48 42,-26 30,-14 C16,0 -8,2 -20,-8 Z', '#f4ecda', { cw: 4, card: '#fff8e8', extra:
  '<path d="M6,-84 C14,-70 12,-56 2,-48 C-6,-42 -4,-30 6,-26 M18,-80 C24,-64 22,-50 14,-40 M30,-60 C20,-56 14,-46 16,-36" fill="none" stroke="#b8a888" stroke-width="2.2"/>' }) +
  piece('M-22,-10 C-14,-2 4,0 20,-8 L24,2 C8,12 -14,12 -26,2 Z', GOLD, { cw: 3, extra: '<circle cx="0" cy="2" r="3.4" fill="#9c2a22"/>' });
M2.chakra = (p) => { // Sudarshan: serrated gold disc on the index finger; the disc spins on its own pin (p+'chakra')
  const R = 40; let spokes = ''; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; spokes += `M${r1(Math.cos(a) * 9)},${r1(Math.sin(a) * 9)} L${r1(Math.cos(a) * (R - 10))},${r1(Math.sin(a) * (R - 10))} `; }
  const disc = piece(star(0, 0, R + 9, R, 24), 'url(#flameG)', { cw: 3, card: '#ffe9a8', sh: false, tex: false, ew: 1.6 }) + piece(ell(0, 0, R, R), GOLD, { cw: 3, extra:
    `<circle r="${R - 9}" fill="#7a2a22" stroke="#3b2608" stroke-width="1.6"/><path d="${spokes}" stroke="url(#goldV)" stroke-width="5" stroke-linecap="round"/><circle r="10" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/><circle r="4" fill="#2c6a5a"/>` });
  return [Lv((ctx, pose) => { const k = .85 + .15 * Math.sin((pose._t || 0) * 3.3); const g = ctx.createRadialGradient(0, -66, 0, 0, -66, 92); g.addColorStop(0, `rgba(255,226,140,${.5 * k})`); g.addColorStop(1, 'rgba(255,226,140,0)'); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(-92, -158, 184, 184); ctx.globalCompositeOperation = op; }),
    A('<path d="M0,-4 L0,-24" stroke="#3b2608" stroke-width="7" stroke-linecap="round"/>'), J(p + 'chakra', 0, -66, 0, [T(0, -66, [A(disc)])])];
};
M2.padma = () => { // lotus on a short stem
  let s = '<path d="M0,6 C2,-14 -2,-30 2,-46" stroke="#cdb78a" stroke-width="8" fill="none"/><path d="M0,6 C2,-14 -2,-30 2,-46" stroke="#3e5228" stroke-width="4" fill="none"/>';
  for (const [a, c] of [[-62, '#c9647e'], [62, '#c9647e'], [-30, '#e08aa0'], [30, '#e08aa0'], [0, '#f0a8b8']]) s += `<g transform="translate(2,-48) rotate(${a})">${piece('M0,4 C-14,-10 -10,-32 0,-44 C10,-32 14,-10 0,4 Z', c, { cw: 3, ew: 1.6, sh: false, extra: '<path d="M0,0 V-36" stroke="#a8506a" stroke-width="1.2"/>' })}</g>`;
  return s + '<circle cx="2" cy="-50" r="6" fill="#f0c75e" stroke="#7a5a12" stroke-width="1.2"/>';
};
M2.modak = () => piece('M-34,-14 C-30,4 30,4 34,-14 Z', GOLD, { cw: 4, extra: '<path d="M-30,-10 C-10,-4 10,-4 30,-10" stroke="#8a5f1f" stroke-width="2" fill="none"/>' }) +
  [[-16, -16], [16, -16], [0, -34]].map(([x, y]) => piece(`M${x - 13},${y} C${x - 14},${y - 12} ${x - 6},${y - 22} ${x},${y - 28} C${x + 6},${y - 22} ${x + 14},${y - 12} ${x + 13},${y} C${x + 8},${y + 6} ${x - 8},${y + 6} ${x - 13},${y} Z`, '#f3ead2', { cw: 3, ew: 1.6, extra: `<path d="M${x},${y - 26} V${y + 2} M${x - 6},${y - 18} C${x - 8},${y - 10} ${x - 8},${y - 4} ${x - 6},${y + 2} M${x + 6},${y - 18} C${x + 8},${y - 10} ${x + 8},${y - 4} ${x + 6},${y + 2}" stroke="#c9b48a" stroke-width="1.4" fill="none"/>` })).join('');
M2.kalash = (p) => [Lv((ctx, pose) => { const k = .8 + .2 * Math.sin((pose._t || 0) * 2.7); const g = ctx.createRadialGradient(0, -70, 0, 0, -70, 80); g.addColorStop(0, `rgba(255,240,180,${.45 * k})`); g.addColorStop(1, 'rgba(255,240,180,0)'); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(-80, -150, 160, 160); ctx.globalCompositeOperation = op; }),
  A(piece('M-26,-6 C-42,-20 -40,-50 -18,-60 L-14,-70 L14,-70 L18,-60 C40,-50 42,-20 26,-6 C14,2 -14,2 -26,-6 Z', GOLD, { cw: 5, extra: '<path d="M-36,-34 C-12,-28 12,-28 36,-34" stroke="#8a5f1f" stroke-width="2.4" fill="none"/><path d="M-30,-22 C-10,-16 10,-16 30,-22" stroke="#9c2a22" stroke-width="3" fill="none" stroke-dasharray="0.1 7" stroke-linecap="round"/><circle cx="0" cy="-40" r="5" fill="#2c6a5a" stroke="#3b2608" stroke-width="1"/>' }) +
    piece('M-18,-70 L18,-70 L14,-80 L-14,-80 Z', GOLD, { cw: 3 }) + piece('M-14,-80 C-10,-96 10,-96 14,-80 Z', '#f3ead2', { cw: 3, extra: '<circle cx="0" cy="-90" r="3" fill="#fff8e0"/>' }))];
M2.pasha = () => '<path d="M0,0 C-6,-20 -2,-40 0,-50" stroke="#2a1a0c" stroke-width="9" fill="none"/><path d="M0,0 C-6,-20 -2,-40 0,-50" stroke="#c9a86a" stroke-width="5.5" fill="none" stroke-dasharray="4 3"/>' +
  `<ellipse cx="0" cy="-92" rx="34" ry="42" fill="none" stroke="#2a1a0c" stroke-width="10"/><ellipse cx="0" cy="-92" rx="34" ry="42" fill="none" stroke="#c9a86a" stroke-width="6" stroke-dasharray="5 3"/>` +
  '<path d="M0,0 C10,30 4,60 -6,84" stroke="#2a1a0c" stroke-width="9" fill="none"/><path d="M0,0 C10,30 4,60 -6,84" stroke="#c9a86a" stroke-width="5.5" fill="none" stroke-dasharray="4 3"/>' +
  piece('M-8,-56 L8,-56 L6,-44 L-6,-44 Z', GOLD, { cw: 3, sh: false });
M2.manuscript = () => piece('M-70,-16 L70,-16 L70,10 L-70,10 Z', '#d9c08a', { cw: 4, extra: '<path d="M-66,-10 H66 M-66,-4 H66 M-66,2 H66 M-66,7 H66" stroke="#a88a52" stroke-width="1.2"/>' }) +
  piece('M-76,-20 L76,-20 L76,-14 L-76,-14 Z', '#6a4526', { cw: 3, sh: false }) + piece('M-76,10 L76,10 L76,16 L-76,16 Z', '#6a4526', { cw: 3, sh: false }) +
  '<path d="M-30,-20 V16 M30,-20 V16" stroke="#9c2a22" stroke-width="3"/><circle cx="-30" cy="-2" r="3" fill="#f0c75e"/><circle cx="30" cy="-2" r="3" fill="#f0c75e"/>';
M2.damru = () => piece('M-20,-24 L20,-24 L4,0 L20,24 L-20,24 L-4,0 Z', '#8a5a2a', { cw: 3, extra: '<path d="M-20,-24 L20,-24 M-20,24 L20,24" stroke="#efe4c8" stroke-width="4"/><path d="M-10,-24 L6,0 L-10,24 M10,-24 L-6,0 L10,24" stroke="#3a2410" stroke-width="1.4" fill="none"/>' }) +
  '<path d="M-4,0 C-20,8 -26,22 -22,36 M4,0 C16,10 20,24 16,38" stroke="#9c2a22" stroke-width="3" fill="none"/><circle cx="-22" cy="38" r="4" fill="#f0c75e"/><circle cx="16" cy="40" r="4" fill="#f0c75e"/>';
M2.trishul = () => piece('M-5,-330 L5,-330 L5,160 L-5,160 Z', '#5a3a20', { cw: 4, extra: '<path d="M-5,-300 H5 M-5,-200 H5 M-5,140 H5" stroke="#d8a443" stroke-width="4"/>' }) +
  piece('M0,-470 C10,-440 12,-400 8,-350 L-8,-350 C-12,-400 -10,-440 0,-470 Z', 'url(#steel)', { cw: 4, extra: '<path d="M0,-462 V-354" stroke="#8d8676" stroke-width="1.6"/>' }) +
  piece('M-8,-352 C-30,-352 -52,-374 -56,-418 C-50,-404 -40,-392 -30,-388 C-40,-410 -42,-430 -38,-448 C-30,-414 -18,-388 -6,-376 Z', 'url(#steel)', { cw: 4 }) +
  piece('M8,-352 C30,-352 52,-374 56,-418 C50,-404 40,-392 30,-388 C40,-410 42,-430 38,-448 C30,-414 18,-388 6,-376 Z', 'url(#steel)', { cw: 4 }) +
  piece('M-26,-356 L26,-356 L20,-340 L-20,-340 Z', GOLD, { cw: 3, extra: '<circle cx="0" cy="-348" r="4" fill="#9c2a22"/>' }) + `<g transform="translate(0,-292)">${M2.damru()}</g>` +
  '<path d="M-5,-316 C-14,-306 -10,-296 -2,-290" stroke="#9c2a22" stroke-width="3" fill="none"/>';
M2.flute = () => piece('M0,-5 L176,-5 L176,5 L0,5 Z', '#7a4a24', { cw: 4, extra: '<path d="M20,-5 V5 M150,-5 V5 M164,-5 V5" stroke="#d8a443" stroke-width="4"/>' + [60, 78, 96, 114, 132].map(x => `<circle cx="${x}" cy="0" r="2.4" fill="#2a1a0c"/>`).join('') }) +
  '<path d="M150,5 C152,20 146,34 150,46 M158,5 C162,22 160,36 164,46" stroke="#9c2a22" stroke-width="3" fill="none"/><circle cx="150" cy="48" r="4" fill="#f0c75e"/><circle cx="164" cy="48" r="4" fill="#f0c75e"/>';
const _m2heldArt = heldArt;
heldArt = function (kind, o, p = '') {
  if (kind === 'shankh') return T(0, 100, [A(M2.shankh())]);
  if (kind === 'chakra') return T(0, 100, M2.chakra(p));
  if (kind === 'padma' || kind === 'lotus') return T(0, 100, [A(M2.padma())]);
  if (kind === 'modak') return T(0, 100, [A(M2.modak())]);
  if (kind === 'kalash' || kind === 'amrit') return T(0, 100, M2.kalash(p));
  if (kind === 'pasha' || kind === 'noose') return T(0, 100, [A(M2.pasha())]);
  if (kind === 'manuscript' || kind === 'palm_leaf') return T(0, 100, [A(M2.manuscript())]);
  if (kind === 'trishul') return T(0, 100, [A(M2.trishul())]);
  if (kind === 'damru') return T(0, 100, [A(`<g transform="translate(0,-30)">${M2.damru()}</g>`)]);
  return _m2heldArt(kind, o, p);
};

// ---------- eyes, faces ----------
function halfEye(x, y, s = 1) { // heavy-lidded (sleep, meditation): lid down over most of the eye, lashes curving down
  const w = 11 * s;
  const eye = `M${r1(x - w)},${r1(y + 1)} C${r1(x - 6 * s)},${r1(y - 5.5 * s)} ${r1(x + 5 * s)},${r1(y - 6 * s)} ${r1(x + w)},${r1(y - 1 * s)} C${r1(x + 5 * s)},${r1(y + 3.5 * s)} ${r1(x - 5 * s)},${r1(y + 4 * s)} ${r1(x - w)},${r1(y + 1)} Z`;
  return `<path d="${eye}" fill="#e9dcc0" stroke="${EDGE}" stroke-width="1.4"/><circle cx="${r1(x + 3 * s)}" cy="${r1(y + 2 * s)}" r="${r1(2.6 * s)}" fill="#120c08"/>` +
    `<path d="M${r1(x - w)},${r1(y + 1)} C${r1(x - 6 * s)},${r1(y - 5.5 * s)} ${r1(x + 5 * s)},${r1(y - 6 * s)} ${r1(x + w)},${r1(y - 1 * s)} C${r1(x + 4 * s)},${r1(y + 1.6 * s)} ${r1(x - 5 * s)},${r1(y + 2.2 * s)} ${r1(x - w)},${r1(y + 1)} Z" fill="#5a4436" opacity=".9"/>` +
    `<path d="M${r1(x - w)},${r1(y + 1)} C${r1(x - 5 * s)},${r1(y + 2.6 * s)} ${r1(x + 4 * s)},${r1(y + 2 * s)} ${r1(x + w)},${r1(y - 1 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.6 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - w)},${r1(y + 1)} L${r1(x - w - 6 * s)},${r1(y + 1 * s)}" stroke="#120c08" stroke-width="${r1(2 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - 12 * s)},${r1(y - 8 * s)} Q${r1(x)},${r1(y - 14 * s)} ${r1(x + 12 * s)},${r1(y - 8.5 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.2 * s)}" stroke-linecap="round"/>`;
}
const TILAK_U = '<path d="M30,-98 C30,-88 34,-84 36,-84 C38,-84 42,-88 42,-98" fill="none" stroke="#f1e6cb" stroke-width="2.6" stroke-linecap="round"/><path d="M36,-99 L36,-86" stroke="#c0261e" stroke-width="2.8" stroke-linecap="round"/>';
const _m2faceExtra = faceExtra;
faceExtra = function (o) {
  if (o.face === 'sleepy') return halfEye(30, -74, o.female ? 1.05 : 1) + (o.female ? LIPS_F : LIPS_M) + '<circle cx="36" cy="-94" r="3" fill="#c9c9ec" stroke="#3b2608" stroke-width="1"/>' +
    (o.female ? '<circle cx="47" cy="-60" r="4.5" fill="none" stroke="#d8d8e8" stroke-width="2.4"/>' : '');
  // only the pack-2 calm faces come here; every other calm face (pack 1, the live-eye rig in myth_war.js) keeps its own art
  if (o.face !== 'calm' || !(o.eyes === 'half' || o.tilak === 'u' || o.tripundra || o.thirdEye || o.moustache)) return _m2faceExtra(o);
  const half = o.eyes === 'half', liveEyes = o.eyes && !half && !o.female; // live eyes sit on their own joints (myth_war.js)
  let s = (liveEyes ? '' : half ? halfEye(30, -74, o.female ? 1.05 : 1) : calmEye(30, -74, o.female ? 1.05 : 1)) + (o.female ? LIPS_F : LIPS_M);
  if (o.tilak === 'u') s += TILAK_U; else if (o.tilak && !o.tripundra) s += TILAK;
  if (o.tripundra) s += '<path d="M22,-100 L40,-100 M21,-95 L41,-95 M22,-90 L40,-90" stroke="#efeae0" stroke-width="2.2" stroke-linecap="round"/>';
  if (o.thirdEye) s += '<path d="M33,-104 C30,-98 30,-92 33,-87 C36,-92 36,-98 33,-104 Z" fill="#f1e4c4" stroke="#120c08" stroke-width="1.6"/><circle cx="33" cy="-95.5" r="2" fill="#120c08"/><circle cx="33" cy="-80" r="0" />';
  if (o.female) s += '<circle cx="47" cy="-60" r="4.5" fill="none" stroke="url(#goldV)" stroke-width="2.4"/><circle cx="51" cy="-57" r="1.8" fill="#9c2a22"/>';
  if (o.moustache) s += '<path d="M30,-56 C36,-60 44,-59 50,-55 C54,-58 58,-62 58,-66 C62,-58 56,-50 48,-50 C42,-50 36,-52 30,-56 Z" fill="#120c0a" stroke="#120c0a" stroke-width="1"/>';
  return s;
};

// ---------- headwear ----------
function jataBunArt(o, p) { // headwear 'jata_bun' (pack 1's 'jata' top-knot in myth_war.js is left alone): matted locks piled into a tall bun, rudraksha band; Shiva adds the crescent and Ganga
  const hc = o.hair || '#33241a', hl = shade(hc, .25);
  let s = piece('M-30,-92 C-40,-118 -34,-150 -22,-176 C-14,-196 0,-212 14,-214 C30,-212 40,-196 40,-176 C40,-150 34,-118 26,-96 C10,-104 -14,-104 -30,-92 Z', hc, { cw: 4, extra:
    `<path d="M-24,-110 C-10,-118 10,-118 30,-110 M-22,-134 C-8,-142 10,-142 32,-134 M-16,-158 C-4,-166 12,-166 30,-158 M-8,-182 C2,-190 14,-190 26,-182 M-20,-100 C-26,-130 -18,-170 0,-204 M14,-100 C20,-130 22,-170 14,-208" fill="none" stroke="${hl}" stroke-width="2"/>` });
  s += '<path d="M-28,-104 C-8,-114 14,-114 34,-104" fill="none" stroke="#5a2a1a" stroke-width="7" stroke-dasharray="0.1 9" stroke-linecap="round"/>';
  if (o.jataLow) s = `<g transform="translate(0,-96) scale(1.08,.6) translate(0,96)">${s}</g>`; // a sage's low matted bun (a tall pale one reads as a mitre)
  if (o.crescent) s += piece('M30,-170 C50,-164 58,-142 50,-124 C46,-138 38,-150 26,-154 C30,-158 32,-164 30,-170 Z', '#f4efdc', { cw: 3, card: '#fffbe8', extra: '<path d="M44,-150 C48,-142 48,-134 46,-128" stroke="#cfc6a8" stroke-width="1.4" fill="none"/>' });
  return s;
}
function gangaJet(p) { // the Ganga springing from the jata: a cut-paper water ribbon on its own pin, with spray beads
  const water = 'M10,-206 C4,-240 -20,-262 -50,-262 C-78,-262 -96,-244 -104,-220 C-98,-232 -84,-242 -66,-244 C-80,-232 -88,-214 -88,-196 C-80,-216 -66,-230 -46,-236 C-30,-240 -12,-232 0,-206 Z';
  return J(p + 'ganga', 6, -206, 0, [A(piece(water, '#a9d0e6', { cw: 4, card: '#e6f4fb', extra: '<path d="M4,-212 C-6,-238 -30,-252 -58,-250 M-8,-218 C-20,-236 -40,-244 -62,-242" stroke="#ffffff" stroke-width="2" fill="none" opacity=".8"/>' }) +
    [[-96, -206, 4], [-86, -190, 3], [-104, -194, 3], [-92, -178, 2.6]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#dff1fa" stroke="#3b5a6a" stroke-width="1"/>`).join(''))]);
}
function peacockCrown() { // Krishna: low gold crown band with one peacock feather tucked in behind it, leaning back
  // the feather: a soft green vane (not a bare spine) ending in the eye, drawn upright then tilted back from the crown
  const vane = piece('M0,0 C-10,-14 -14,-34 -12,-52 C-10,-64 -4,-72 0,-74 C4,-72 10,-64 12,-52 C14,-34 10,-14 0,0 Z', '#3f7a4a', { cw: 3, card: '#d8e8c0', extra:
    '<path d="M0,-2 L0,-70" stroke="#d8c898" stroke-width="2"/><path d="M0,-18 l-9,-6 M0,-18 l9,-6 M0,-32 l-10,-6 M0,-32 l10,-6 M0,-46 l-9,-6 M0,-46 l9,-6" stroke="#8ab86a" stroke-width="1.6"/>' }) +
    piece(ell(0, -84, 15, 21), '#2f7a5a', { cw: 3, extra: '<ellipse cx="0" cy="-83" rx="10" ry="14.5" fill="#c9a43a"/><ellipse cx="0" cy="-82" rx="6.6" ry="9.6" fill="#1f5aa8"/><ellipse cx="0" cy="-81" rx="3.2" ry="4.8" fill="#0c1c3a"/>' });
  return `<g transform="translate(-12,-104) rotate(-24)">${vane}</g>` + piece('M-34,-96 L-28,-122 L-14,-108 L0,-128 L14,-110 L26,-126 L36,-106 L44,-112 L44,-92 C20,-100 -10,-100 -34,-96 Z', GOLD, { cw: 4, extra: '<path d="M-34,-102 C-8,-108 20,-108 44,-100" stroke="#8a5f1f" stroke-width="2.2" fill="none"/><circle cx="0" cy="-114" r="4.5" fill="#9c2a22" stroke="#3b2608" stroke-width="1"/>' });
}
const _m2headwear = headwear;
headwear = function (p, o, hairC) {
  if (o.headwear === 'jata_bun') { const out = [A(jataBunArt(o, p))]; if (o.ganga) out.unshift(gangaJet(p)); return out; }
  if (o.headwear === 'peacock') return [A(hairCapPiece(hairC) + peacockCrown())];
  if (o.headwear === 'bun') return [A(piece(ell(-34, -96, 22, 20), hairC, { cw: 4, extra: '<path d="M-52,-96 C-44,-110 -26,-112 -16,-100" stroke="#f6efdc" stroke-width="5" fill="none" stroke-dasharray="0.1 7" stroke-linecap="round"/>' }) + hairCapPiece(hairC) +
    piece('M-14,-98 L-6,-116 L4,-100 L14,-120 L24,-100 L34,-112 L40,-92 C20,-96 0,-97 -14,-98 Z', GOLD, { cw: 4, extra: '<circle cx="14" cy="-104" r="4" fill="#2c6a5a"/>' }))];
  if (o.headwear === 'crescent') return [A(piece(ell(-30, -100, 20, 18), hairC, { cw: 4 }) + hairCapPiece(hairC) +
    piece('M-18,-104 C-18,-132 4,-150 26,-142 C8,-140 -4,-128 -4,-110 Z', '#e8e8f4', { cw: 3, card: '#fbfbff', extra: '<circle cx="14" cy="-124" r="3" fill="#c9c9ec"/>' }) +
    `<path d="${star(30, -132, 7, 3, 5)}" fill="#f0e8c0" stroke="#3b2608" stroke-width="1"/>` +
    '<path d="M-24,-96 C-4,-104 20,-104 40,-96" stroke="#c9c9ec" stroke-width="4" fill="none" stroke-dasharray="0.1 8" stroke-linecap="round"/>')];
  if (o.headwear === 'topknot') return [A(hairCapPiece(hairC) + piece('M-12,-104 C-18,-126 0,-142 16,-132 C26,-124 20,-108 6,-104 Z', hairC, { cw: 4, extra: '<path d="M-10,-110 C0,-104 12,-104 20,-110" stroke="url(#goldV)" stroke-width="4" fill="none"/>' }))];
  return _m2headwear(p, o, hairC);
};

// ---------- new heads: Garuda (eagle face on a man), Ganesha (elephant head), Ketu (a cobra head) ----------
function garudaHead(p, o) {
  const kids = [], neck = skinColor(o.skin), face = '#efe6d2', beak = '#e2a83c';
  kids.push(A(piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', neck, { cw: 5 })));
  // a red feather crest at the back of the head
  kids.push(A(piece('M-20,-100 C-50,-104 -74,-86 -84,-60 C-70,-66 -60,-64 -52,-58 C-66,-46 -70,-30 -66,-14 C-54,-30 -40,-40 -24,-44 Z', '#b4402a', { cw: 4, extra: '<path d="M-24,-90 L-70,-70 M-24,-70 L-60,-40" stroke="#e0a83c" stroke-width="2.2"/>' })));
  const skull = 'M-24,-40 C-30,-66 -26,-98 0,-108 C22,-114 40,-102 44,-88 C48,-80 46,-70 42,-62 C34,-50 24,-44 12,-40 C0,-34 -16,-30 -24,-40 Z';
  const bk = 'M36,-92 C56,-96 78,-86 84,-64 C86,-54 82,-46 74,-46 C74,-56 66,-62 56,-62 L46,-56 C40,-62 36,-74 36,-92 Z';
  const jaw = 'M44,-56 C54,-58 64,-56 70,-50 C60,-44 50,-44 42,-48 Z';
  kids.push(A(piece(skull, face, { extra: '<path d="M-14,-60 C-2,-56 10,-56 22,-62 M-18,-76 C-6,-70 8,-70 20,-76" stroke="#c9bca0" stroke-width="1.8" fill="none"/>' +
    `<circle cx="26" cy="-78" r="7" fill="#f2c64a" stroke="${EDGE}" stroke-width="1.8"/><circle cx="28" cy="-78" r="3.4" fill="#120c08"/><path d="M14,-90 C22,-94 32,-92 38,-86" stroke="#120c08" stroke-width="3" fill="none" stroke-linecap="round"/>` }) +
    piece(bk, beak, { cw: 4, extra: '<path d="M44,-84 C60,-84 72,-76 78,-62" stroke="#a8742a" stroke-width="1.6" fill="none"/><circle cx="52" cy="-80" r="2" fill="#3a2410"/>' }) + piece(jaw, shade(beak, -.08), { cw: 3, sh: false })));
  if (o.jewel) kids.push(A(kundal(true)));
  kids.push(...headwear(p, o, '#b4402a'));
  kids.push(K(p + 'face', 20, -70, 70));
  return kids;
}
function ganeshaHead(p, o) {
  const sk = skinColor(o.skin), sd = shade(sk, -.12), kids = [];
  kids.push(A(piece('M-14,6 L-13,-36 L18,-36 L19,6 Z', sk, { cw: 5 })));
  // the big ear behind (on its own pin: it fans)
  kids.push(J(p + 'gear', -6, -88, 0, [A(piece('M-6,-118 C-56,-128 -88,-94 -84,-48 C-80,-8 -48,10 -18,0 C-8,-30 -6,-74 -6,-118 Z', sd, { cw: 5, extra: '<path d="M-14,-108 C-50,-110 -72,-84 -70,-50 C-68,-20 -46,-6 -24,-10" fill="none" stroke="#c97a6a" stroke-width="5" opacity=".7"/><path d="M-30,-90 C-46,-70 -48,-40 -34,-18" stroke="#a87060" stroke-width="1.6" fill="none"/>' }))]));
  // the far tusk (whole) behind the trunk
  kids.push(A(piece('M40,-46 C58,-30 82,-22 104,-30 C92,-14 64,-12 40,-30 Z', '#d9cfb4', { cw: 4, sh: false })));
  // the head
  const head = 'M-30,-34 C-46,-70 -38,-120 2,-134 C42,-144 74,-118 78,-84 C80,-68 76,-56 70,-48 L46,-30 C24,-22 -14,-20 -30,-34 Z';
  kids.push(A(piece(head, sk, { extra: calmEye(40, -88, .95) + '<path d="M44,-112 C50,-116 56,-114 58,-108" stroke="#c0261e" stroke-width="3" fill="none"/><path d="M50,-122 C54,-112 54,-104 52,-98" stroke="#f1e6cb" stroke-width="2.4" fill="none"/>' +
    '<path d="M20,-120 C10,-90 14,-60 30,-42" stroke="#b8806a" stroke-width="1.6" fill="none"/><path d="M40,-36 C46,-30 54,-30 58,-36" stroke="#7a2e26" stroke-width="2.4" fill="none" stroke-linecap="round"/>' })));
  // trunk: five segments on pins, hanging down and curling forward at the tip
  const segs = [[36, 46, 37], [32, 37, 29], [28, 29, 22], [25, 22, 15], [22, 15, 10]]; let trunk = null; // thick at the brow, tapering hard: a trunk, never an arm
  for (let i = segs.length - 1; i >= 0; i--) {
    const [L, w1, w2] = segs[i];
    const art = A(piece(cap(L, w1, w2), sk, { cw: 4, shs: .5, extra: [.22, .44, .66, .88].map(f => { const w = (w1 + (w2 - w1) * f) * .42; return `<path d="M${r1(-w)},${r1(L * f)} Q0,${r1(L * f + 4)} ${r1(w)},${r1(L * f)}" stroke="${shade(sk, -.3)}" stroke-width="1.5" fill="none"/>`; }).join('') + (i === segs.length - 1 ? `<path d="M-6,${L + 2} C0,${L + 10} 8,${L + 8} 10,${L}" fill="${sd}" stroke="${EDGE}" stroke-width="1.4"/>` : '') }));
    trunk = J(p + 'gt' + (i + 1), 0, 0, 0, [art, trunk ? T(0, L - 3, [trunk]) : null, A(pin(0, 0, i < 2 ? 5 : 3.6))]);
  }
  kids.push(T(64, -50, [trunk]));
  // the near tusk: broken (Ekadanta), a short ivory stub with a ragged end
  kids.push(A(piece('M48,-44 L66,-38 L70,-32 L64,-28 L66,-24 L48,-30 Z', '#efe4c8', { cw: 4, extra: '<path d="M52,-40 L52,-32" stroke="url(#goldV)" stroke-width="4"/>' })));
  if (o.jewel) kids.push(A('<g transform="translate(-26,-28)">' + kundal(true) + '</g>'));
  kids.push(T(-2, -32, headwear(p, { ...o, crownH: o.crownH ?? .55 }, '#1c1410'))); // seated on the dome, clear of the eye
  kids.push(K(p + 'face', 30, -80, 80));
  return kids;
}
function nagaHead(p, o) { // Ketu: the head of a hooded cobra on a man's neck, crowned
  const c = skinColor(o.skin), belly = '#d9c58a', kids = [];
  kids.push(A(piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', c, { cw: 5, extra: '<path d="M-8,-4 H12 M-8,-16 H12 M-8,-28 H12" stroke="#2a3a28" stroke-width="1.6"/>' })));
  const hood = 'M2,-30 C-34,-44 -52,-86 -40,-120 C-30,-144 -6,-154 14,-150 C40,-144 58,-118 56,-86 C54,-56 36,-36 2,-30 Z';
  kids.push(A(piece(hood, c, { extra: piece('M4,-42 C-18,-54 -28,-84 -20,-110 C-12,-128 4,-134 18,-130 C36,-124 44,-100 42,-80 C40,-58 26,-44 4,-42 Z', belly, { card: false, sh: false, ew: 1.6, extra:
    '<path d="M-14,-60 C2,-56 22,-56 38,-62 M-18,-80 C0,-76 24,-76 42,-82 M-14,-100 C2,-96 22,-96 38,-102 M-6,-118 C6,-114 20,-114 30,-120" stroke="#a8945a" stroke-width="1.6" fill="none"/>' }) })));
  const snout = 'M20,-118 C34,-132 62,-128 74,-112 C80,-104 78,-96 70,-94 C52,-90 32,-94 20,-102 Z';
  kids.push(A(piece(snout, c, { extra: `<circle cx="46" cy="-112" r="5.4" fill="#e9c84a" stroke="${EDGE}" stroke-width="1.6"/><path d="M46,-116 V-108" stroke="#120c08" stroke-width="2.4"/><path d="M32,-122 C40,-126 50,-124 56,-118" stroke="#120c08" stroke-width="2.6" fill="none" stroke-linecap="round"/>` +
    '<path d="M74,-100 L90,-100 L96,-104 M90,-100 L96,-96" fill="none" stroke="#a8322a" stroke-width="2.2" stroke-linecap="round"/><circle cx="70" cy="-106" r="1.6" fill="#120c08"/>' })));
  kids.push(A(piece('M-4,-140 L2,-164 L12,-148 L22,-170 L30,-148 L40,-160 L42,-136 C26,-142 10,-144 -4,-140 Z', GOLD, { cw: 4, extra: '<circle cx="22" cy="-150" r="4" fill="#9c2a22"/>' })));
  kids.push(K(p + 'face', 40, -100, 60));
  return kids;
}
const _m2headTree = headTree;
headTree = function (p, o) {
  if (o.face === 'garuda') return garudaHead(p, o);
  if (o.face === 'ganesha') return ganeshaHead(p, o);
  if (o.face === 'naga') return nagaHead(p, o);
  if (o.face === 'sleepy') return humanMythHead(p, o);
  return _m2headTree(p, o);
};

// ---------- garments ----------
function tigerSkin() { // Shiva's tiger skin: ochre with black stripes, a ragged hem, tied at the waist
  const d = 'M-46,-6 C-54,30 -60,70 -62,104 L-48,96 L-40,112 L-26,100 L-12,114 L2,100 L16,114 L30,100 L44,112 L56,98 L66,104 C62,70 56,30 48,-6 Z';
  let st = ''; for (const [x, y, w] of [[-40, 18, 18], [-20, 40, 22], [10, 16, 20], [30, 50, 18], [-36, 70, 16], [0, 76, 20], [40, 84, 14], [-10, 0, 14]]) st += `<path d="M${x - w / 2},${y} C${x - w / 4},${y - 6} ${x + w / 4},${y + 6} ${x + w / 2},${y}" stroke="#1a120c" stroke-width="6" fill="none" stroke-linecap="round"/>`;
  return piece(d, '#c8782a', { extra: st + '<path d="M-46,-2 C-14,6 18,6 48,-2" stroke="#3a2a1a" stroke-width="7" fill="none"/>' });
}
const _m2lowerArt = lowerArt;
lowerArt = function (o) { if (o.tigerSkin) return tigerSkin(); return _m2lowerArt(o); };
function neckSnake() { // a cobra around the neck, its hood raised beside the chin
  return '<path d="M-26,-172 C-10,-160 20,-160 40,-170" stroke="#2a3a28" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M-26,-172 C-10,-160 20,-160 40,-170" stroke="#5d7a4a" stroke-width="10" fill="none" stroke-linecap="round"/>' +
    '<path d="M-26,-172 C-10,-160 20,-160 40,-170" stroke="#d9c58a" stroke-width="3" fill="none" stroke-dasharray="4 6"/>' +
    piece('M40,-170 C46,-186 50,-200 52,-214 C40,-216 32,-230 40,-244 C50,-254 64,-252 70,-240 C76,-228 70,-216 60,-214 C60,-198 56,-184 48,-166 Z', '#5d7a4a', { cw: 4, extra: '<circle cx="62" cy="-236" r="2.6" fill="#e9c84a"/><path d="M44,-232 C50,-226 58,-226 64,-230" stroke="#d9c58a" stroke-width="2" fill="none"/>' });
}
function vanamala() { // a long garland of flowers from the shoulders to the knees
  let s = '<path d="M-26,-160 C-30,-80 -10,0 20,60 C40,0 46,-80 40,-160" stroke="#3e5228" stroke-width="3" fill="none"/>';
  for (let i = 0; i <= 14; i++) { const t = i / 14, x = t < .5 ? -26 + (46) * Math.pow(t * 2, 1.4) * .5 - 4 * Math.sin(t * 6) : 20 + (40 - 20) * ((t - .5) * 2) - 4 * Math.sin(t * 6), y = t < .5 ? -160 + 220 * (t * 2) : 60 - 220 * ((t - .5) * 2); s += `<circle cx="${r1(x)}" cy="${r1(y)}" r="5" fill="${['#e0a030', '#c9647e', '#f3ead2'][i % 3]}" stroke="#3b2608" stroke-width="1"/>`; }
  return s;
}
function rudraksha() { return '<path d="M-24,-164 C-14,-120 10,-96 24,-90 C34,-110 40,-140 42,-162" fill="none" stroke="#6a3a1e" stroke-width="5" stroke-dasharray="0.1 7" stroke-linecap="round"/>'; }
const _m2torsoArt = torsoArt;
torsoArt = function (o) {
  let s = _m2torsoArt(o);
  if (o.belly) s += piece('M-30,-110 C-10,-128 40,-128 62,-90 C76,-60 66,-20 36,-8 C10,0 -20,-6 -34,-24 Z', skinColor(o.skin), { cw: 4, extra: '<circle cx="36" cy="-52" r="3.4" fill="#7a3a2a"/><path d="M-20,-110 C14,-70 34,-40 50,-14" stroke="#f1e6cb" stroke-width="2" fill="none"/>' });
  if (o.rudraksha) s += rudraksha();
  if (o.garland) s += vanamala();
  if (o.neckSnake) s += neckSnake();
  return s;
};

// ---------- profile wings (Garuda), four arms (Vishnu), a held item in the back hand, Krishna's flute ----------
function wingArt(col, light) {
  const d = 'M10,6 C-10,-50 -60,-130 -150,-210 C-170,-226 -196,-238 -214,-236 L-200,-214 L-228,-208 L-206,-188 L-232,-176 L-206,-160 L-226,-142 L-198,-132 L-212,-110 L-182,-104 L-188,-80 L-158,-80 C-120,-50 -60,-14 10,6 Z';
  return piece(d, col, { cw: 5, card: '#f0d9a0', extra: `<path d="M-10,-24 C-60,-80 -110,-140 -160,-190 M-30,-10 C-80,-50 -130,-100 -180,-140 M-50,0 C-100,-30 -150,-60 -190,-90" stroke="${light}" stroke-width="2.4" fill="none"/>` +
    `<path d="M0,-6 C-30,-50 -70,-100 -110,-140 C-90,-100 -60,-60 -26,-20 Z" fill="${light}" opacity=".55"/>` + '<path d="M-150,-210 L-200,-214 M-160,-180 L-206,-188 M-166,-152 L-206,-160 M-168,-122 L-198,-132 M-160,-96 L-182,-104" stroke="#f0c75e" stroke-width="2"/>' });
}
const _m2armTree = armTree;
armTree = function (p, side, o, skin) {
  const t = _m2armTree(p, side, o, skin);
  if (side === 'b' && o.heldBack) { // put the item in the far hand too (Vishnu's lotus, Yama's noose)
    const ua = t.k === 'J' ? t : t.kids && t.kids[0], fa = ua && ua.kids && ua.kids.find(n => n.k === 'J' && n.name === p + 'bfa'), inner = fa && fa.kids && fa.kids[0];
    if (inner && inner.kids) inner.kids.splice(1, 0, J(p + 'heldB', 0, 100, 0, [heldArt(o.heldBack, o, p + 'B.')]));
  }
  return t;
};
const _m2buildPerson = buildPerson;
buildPerson = function (p, o) {
  const b = _m2buildPerson(p, o), skin = skinColor(o.skin);
  if (o.wings) {
    b.back.unshift(J(p + 'torso', 0, 0, 0, [J(p + 'gw1', -4, -150, 0, [T(-4, -150, [A(wingArt('#8e2e20', '#c9603a'))], .96, .96)])]));
    b.main.unshift(J(p + 'torso', 0, 0, 0, [J(p + 'gw2', 2, -152, 0, [T(2, -152, [A(wingArt('#b4402a', '#e8884a'))])])]));
  }
  if (Array.isArray(o.fourArms)) b.back.push(J(p + 'torso', 0, 0, 0, o.fourArms.map((h, i) => J(p + 'va' + i, -2, -142, 0, [T(-2, -142, [armTree(p + 'v' + i + '.', 'f', { ...o, held: h, heldBack: null, sari: false }, shade(skin, -.08))], .94, .94)]))));
  if (o.flute) { const last = b.main[b.main.length - 1]; const hj = findJ(last, p + 'head'); if (hj) hj.kids.push(T(26, -50, [A(M2.flute())], .9, .9)); }
  return b;
};
function findJ(n, name) { if (!n) return null; if (n.k === 'J' && n.name === name) return n; for (const k of n.kids || []) { const r = findJ(k, name); if (r) return r; } return null; }
const _m2personRest = personRest;
personRest = function (p, o, mode = 'stand') {
  const P = _m2personRest(p, o, mode), set = (k, v) => { P[p + k] = v; }, stand = mode === 'stand' && (!o.pose || o.pose === 'stand');
  const lift = ['padma', 'lotus', 'kalash', 'amrit', 'modak', 'manuscript', 'palm_leaf'];
  if (stand && lift.includes(o.held)) { set('fua', -22); set('ffa', -70); set('held', 92); }
  if (o.held === 'trishul') { if (stand) { set('fua', -30); set('ffa', -22); } set('held', stand ? 52 : 40); } // planted well ahead of the face
  if (o.held === 'sword' && stand && o.swordDown) { set('fua', -8); set('ffa', -18); set('held', -142); } // calm: the blade rests point-down by the leg
  if (o.namaskar && stand) { set('fua', -40); set('ffa', -104); set('bua', -34); set('bfa', -106); }
  if (o.flute && stand) { set('fua', -58); set('ffa', -92); set('bua', -62); set('bfa', -78); set('head', 4); }
  if (o.heldBack && stand) { set('bua', -36); set('bfa', -58); set('heldB', 94); }
  if (o.held === 'modak' && stand) set('head', 0);
  if (Array.isArray(o.fourArms)) { // chakra raised forward, shankh raised behind; items stay upright
    const R = [[-96, -58], [102, 52]];
    o.fourArms.forEach((h, i) => { const [a, f] = R[i] || R[0]; set('va' + i, a); set('v' + i + '.fua', 0); set('v' + i + '.ffa', f); set('v' + i + '.held', -(a + f)); });
  }
  if (o.wings) { set('gw1', -8); set('gw2', 4); }
  if (o.face === 'ganesha') { [-8, -4, -10, -30, -48].forEach((a, i) => set('gt' + (i + 1), a)); set('gear', 0); } // hangs in front, the tip curling forward to the modak
  return P;
};
// the darshan / meditation builders in myth2_rigs.js wrap buildPerson and personRest again for those poses

// idle life: Vishnu's extra arms drift on their own pins, the chakra spins, wings breathe, Ganesha's ear fans and trunk sways
(window.PS_HOOKS = window.PS_HOOKS || { idle: [] }).idle.push((a, P, tau, add) => {
  const o = a.po, rp = 'r.'; if (!o) return;
  if (Array.isArray(o.fourArms)) o.fourArms.forEach((h, i) => { add(rp + 'va' + i, 3.4 * Math.sin(2 * Math.PI * tau / (2.9 + i * .4) + i * 1.7 + a.phase)); add(rp + 'v' + i + '.ffa', 2 * Math.sin(2 * Math.PI * tau / (2.3 + i * .3) + i + a.phase)); });
  if (Array.isArray(o.fourArms) && o.fourArms.includes('chakra')) { const i = o.fourArms.indexOf('chakra'); P[rp + 'v' + i + '.chakra'] = (tau * 120) % 360; }
  if (o.held === 'chakra') P[rp + 'chakra'] = (tau * 120) % 360;
  if (o.wings && !o.flap) { add(rp + 'gw1', 5 * Math.sin(2 * Math.PI * tau / 1.9 + a.phase)); add(rp + 'gw2', 6 * Math.sin(2 * Math.PI * tau / 1.9 + a.phase + .4)); }
  if (o.wings && o.flap) { const f = Math.sin(2 * Math.PI * tau / 1.15 + a.phase); add(rp + 'gw1', -22 + 26 * f); add(rp + 'gw2', 16 + 30 * Math.sin(2 * Math.PI * tau / 1.15 + a.phase - .5)); } // opts.flap: full wing beats in flight
  if (o.face === 'ganesha') { add(rp + 'gear', 5 * Math.sin(2 * Math.PI * tau / 1.7 + a.phase)); for (let i = 1; i <= 5; i++) add(rp + 'gt' + i, (1 + i * .8) * Math.sin(2 * Math.PI * tau / 2.8 - i * .5 + a.phase)); }
  if (o.ganga) add(rp + 'ganga', 3 * Math.sin(2 * Math.PI * tau / 1.3 + a.phase));
});
