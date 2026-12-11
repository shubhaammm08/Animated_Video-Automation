// puppet-stage MYTHOLOGY PACK (Ramayana): characters, the golden deer, sets and held items.
// Loads after library/people.js, animals.js, props.js and only ADDS to them: new PERSON_TYPES / SKIN / CLOTH /
// ANIMALS / PROPS entries, and wrappers around headTree, headwear, heldArt, torsoArt, lowerArt, legTree, armTree,
// buildPerson and personRest that fall through to the originals for every non-myth character.
// Respectful, traditional iconography in our own cut-paper designs. Deities carry respect:true: the engine
// never plays RESPECT_BLOCKED actions (fall) on them, and lib/myth.manifest.json tells the planner the same.
'use strict';

// ---------- palette additions ----------
Object.assign(SKIN, { ram_blue: '#4f78b4', hanuman: '#c4642f', vanara: '#8a5a36', ravan: '#8a5a3a', rakshasa: '#4f5847' });
Object.assign(CLOTH, {
  pitambar: ['#d2a03a', '#f2d68e', '#a37522'], saffron: ['#c8742e', '#efc27a', '#94511e'],
  sari: ['#8e2a24', '#e2b75c', '#5e1a16'], royal_black: ['#2a2422', '#c9a050', '#161210'],
});
window.RESPECT_BLOCKED = ['fall', 'trip'];

// ---------- the cast ----------
const MYTH_TYPES = {
  ram: { costume: 'dhoti', dhotiColor: 'pitambar', border: 'oxblood', sashColor: 'saffron', headwear: 'mukut', crownH: 1, beard: 'none', held: 'dhanush', quiver: true, skin: 'ram_blue', face: 'calm', longHair: true, jewel: true, tilak: true, respect: true, scale: 1.03, label: 'Ram' },
  lakshman: { costume: 'dhoti', dhotiColor: 'pitambar', border: 'teal', sashColor: 'teal', headwear: 'mukut', crownH: .7, beard: 'none', held: 'dhanush', quiver: true, skin: 'light', face: 'calm', longHair: true, jewel: true, tilak: true, respect: true, scale: .98, label: 'Lakshman' },
  sita: { costume: 'dress', sari: true, color: 'sari', pattern: 'buti', headwear: 'veil', veilColor: 'sari', tiara: false, beard: 'none', held: 'none', skin: 'light', face: 'calm', female: true, jewel: true, respect: true, scale: .93, label: 'Sita' },
  hanuman: { costume: 'dhoti', dhotiColor: 'oxblood', border: 'pitambar', short: true, sashColor: 'pitambar', headwear: 'mukut', crownH: .5, beard: 'none', held: 'gada', skin: 'hanuman', face: 'monkey', fur: '#e2a65a', mask: '#efc39a', tail: true, broad: true, jewel: true, respect: true, pose: 'stand', scale: 1.0, label: 'Hanuman' },
  ravan: { costume: 'dark_armor', color: 'royal_black', pattern: 'scale', headwear: 'ravan_crown', crownH: 1.2, heads: 10, extraArms: true, beard: 'none', held: 'chandrahas', skin: 'ravan', face: 'ravan', hair: '#120c0a', jewel: true, scale: 1.04, label: 'Ravan' },
  rakshasa: { costume: 'dark_armor', color: 'oxblood', pattern: 'scale', headwear: 'wild', beard: 'short', beardColor: '#1a1410', held: 'axe', skin: 'rakshasa', face: 'rakshasa', hair: '#16110d', scale: 1.0, label: 'Rakshasa soldier' },
  vanara: { costume: 'dhoti', dhotiColor: 'brown', border: 'ochre', short: true, sashColor: 'ochre', headwear: 'none', beard: 'none', held: 'rock', skin: 'vanara', face: 'monkey', fur: '#b8895a', mask: '#d8a87e', tail: true, scale: .92, label: 'Vanara soldier' },
};
Object.assign(PERSON_TYPES, MYTH_TYPES);
Object.assign(PERSON_ALIAS, { rama: 'ram', raam: 'ram', laxman: 'lakshman', lakshmana: 'lakshman', seeta: 'sita', hanumaan: 'hanuman', ravana: 'ravan', raavan: 'ravan', demon: 'rakshasa', rakshas: 'rakshasa', monkey_soldier: 'vanara', vanar: 'vanara' });

// ---------- small shared parts ----------
const GOLD = 'url(#goldV)';
function calmEye(x, y, s = 1) { // lotus eye: long almond, heavy upper lid, pupil half under the lid, kohl wing
  const w = 11 * s;
  const eye = `M${r1(x - w)},${r1(y + 1)} C${r1(x - 6 * s)},${r1(y - 5.5 * s)} ${r1(x + 5 * s)},${r1(y - 6 * s)} ${r1(x + w)},${r1(y - 1 * s)} C${r1(x + 5 * s)},${r1(y + 3.5 * s)} ${r1(x - 5 * s)},${r1(y + 4 * s)} ${r1(x - w)},${r1(y + 1)} Z`;
  const lid = `M${r1(x - w)},${r1(y + 1)} C${r1(x - 6 * s)},${r1(y - 5.5 * s)} ${r1(x + 5 * s)},${r1(y - 6 * s)} ${r1(x + w)},${r1(y - 1 * s)} C${r1(x + 4 * s)},${r1(y - 2.4 * s)} ${r1(x - 5 * s)},${r1(y - 2.2 * s)} ${r1(x - w)},${r1(y + 1)} Z`;
  return `<path d="${eye}" fill="#f1e4c4" stroke="${EDGE}" stroke-width="1.6"/><circle cx="${r1(x + 3.4 * s)}" cy="${r1(y)}" r="${r1(3.3 * s)}" fill="#120c08"/>` +
    `<path d="${lid}" fill="#3a2a1e" opacity=".55"/><path d="M${r1(x - w)},${r1(y + 1)} C${r1(x - 6 * s)},${r1(y - 5.5 * s)} ${r1(x + 5 * s)},${r1(y - 6 * s)} ${r1(x + w)},${r1(y - 1 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.6 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - w)},${r1(y + 1)} L${r1(x - w - 7 * s)},${r1(y - 2.5 * s)}" stroke="#120c08" stroke-width="${r1(2.2 * s)}" stroke-linecap="round"/>` +
    `<path d="M${r1(x - 12 * s)},${r1(y - 8 * s)} Q${r1(x)},${r1(y - 15 * s)} ${r1(x + 12 * s)},${r1(y - 8.5 * s)}" fill="none" stroke="#120c08" stroke-width="${r1(2.4 * s)}" stroke-linecap="round"/>`;
}
function fierceEye(x, y, s = 1, iris = '#120c08') { // wide eye, round pupil, brow slanting down to the nose
  return `<path d="M${r1(x - 9 * s)},${r1(y)} Q${r1(x)},${r1(y - 8 * s)} ${r1(x + 9 * s)},${r1(y - 1 * s)} Q${r1(x)},${r1(y + 5 * s)} ${r1(x - 9 * s)},${r1(y)} Z" fill="#f4e8c8" stroke="${EDGE}" stroke-width="1.8"/>` +
    `<circle cx="${r1(x + 2.5 * s)}" cy="${r1(y - 1 * s)}" r="${r1(3.4 * s)}" fill="${iris}"/><circle cx="${r1(x + 2.5 * s)}" cy="${r1(y - 1 * s)}" r="${r1(1.5 * s)}" fill="#120c08"/>` +
    `<path d="M${r1(x - 12 * s)},${r1(y - 13 * s)} L${r1(x + 11 * s)},${r1(y - 6 * s)}" stroke="#120c08" stroke-width="${r1(4.6 * s)}" stroke-linecap="round"/>`;
}
const LIPS_M = '<path d="M36,-50 C39,-47 43,-47 46,-50" fill="none" stroke="#7a2e26" stroke-width="2.6" stroke-linecap="round"/>';
const LIPS_F = '<path d="M35,-51 C38,-48 41,-48 44,-51" fill="none" stroke="#9c2f28" stroke-width="3" stroke-linecap="round"/><circle cx="20" cy="-58" r="6" fill="#c46a4e" opacity=".25"/>';
const TILAK = '<path d="M33,-95 L34,-83 M39,-96 L38,-83" stroke="#f1e6cb" stroke-width="2.4" stroke-linecap="round"/><path d="M36,-97 L36,-84" stroke="#b3261e" stroke-width="2.4" stroke-linecap="round"/>';
const EAR = 'M-4,-80 C-14,-82 -18,-70 -14,-60 C-12,-52 -4,-50 0,-56 Z';
function kundal(big) { const r = big ? 8 : 6; return `<g stroke="#3b2608" stroke-width="1.2"><circle cx="-9" cy="-48" r="${r}" fill="none" stroke="url(#goldV)" stroke-width="4"/><circle cx="-9" cy="-48" r="${r + 2}" fill="none"/><path d="M-13,${-48 + r} L-9,${-38 + r} L-5,${-48 + r} Z" fill="url(#goldV)"/><circle cx="-9" cy="${-36 + r}" r="2.6" fill="#9c2a22"/></g>`; }

// ---------- crowns ----------
// kirita mukut: a tall tiered cone of gold with lotus-petal edges, jewels, a spire and a fan behind the ear.
function mukutArt(o) {
  const k = o.crownH ?? 1, cx = 8, y0 = -100, Hh = 150 * k, tiers = k < .65 ? 3 : 4, tierH = Hh * .72 / tiers, spiky = o.headwear === 'ravan_crown';
  let s = piece('M-14,-98 C-42,-112 -64,-98 -70,-74 C-62,-78 -54,-76 -48,-70 C-54,-62 -54,-52 -48,-44 C-38,-56 -28,-66 -16,-74 Z', GOLD, { cw: 4, extra: '<path d="M-18,-92 L-58,-82 M-18,-86 L-52,-64 M-18,-80 L-46,-50" stroke="#8a5f1f" stroke-width="2"/><circle cx="-40" cy="-80" r="4" fill="#9c2a22" stroke="#3b2608" stroke-width="1"/>' });
  for (let i = 0; i < tiers; i++) {
    const ya = y0 - 10 - i * tierH, yb = ya - tierH, wa = 40 - i * (30 / tiers), wb = 40 - (i + 1) * (30 / tiers);
    let d = `M${r1(cx - wa)},${r1(ya)} L${r1(cx - wb)},${r1(yb)}`; const n = 3;
    for (let j = 0; j < n; j++) { const x0 = cx - wb + j * 2 * wb / n, x1 = x0 + 2 * wb / n; d += spiky ? ` L${r1((x0 + x1) / 2)},${r1(yb - tierH * .8)} L${r1(x1)},${r1(yb)}` : ` Q${r1((x0 + x1) / 2)},${r1(yb - tierH * .6)} ${r1(x1)},${r1(yb)}`; }
    d += ` L${r1(cx + wa)},${r1(ya)} Z`;
    s += piece(d, GOLD, { cw: 4, extra: `<circle cx="${cx}" cy="${r1(ya - tierH * .42)}" r="${r1(5 - i * .6)}" fill="${i % 2 ? '#2c6a5a' : '#9c2a22'}" stroke="#3b2608" stroke-width="1.2"/><path d="M${r1(cx - wa + 3)},${r1(ya - 3)} L${r1(cx + wa - 3)},${r1(ya - 3)}" stroke="#8a5f1f" stroke-width="2"/>` });
  }
  const ys = y0 - 10 - tiers * tierH, top = y0 - 10 - Hh;
  s += piece(`M${cx - 9},${r1(ys + 2)} C${cx - 11},${r1(ys - (ys - top) * .5)} ${cx - 4},${r1(top + 12)} ${cx},${r1(top)} C${cx + 4},${r1(top + 12)} ${cx + 11},${r1(ys - (ys - top) * .5)} ${cx + 9},${r1(ys + 2)} Z`, GOLD, { cw: 4, extra: `<path d="M${cx},${r1(ys)} V${r1(top + 10)}" stroke="#8a5f1f" stroke-width="1.6"/>` });
  s += `<circle cx="${cx}" cy="${r1(top - 4)}" r="5.5" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/>`;
  s += piece(`M-30,${y0 + 8} C-6,${y0} 24,${y0 - 2} 48,${y0 + 6} L48,${y0 - 10} C24,${y0 - 18} -6,${y0 - 16} -30,${y0 - 8} Z`, GOLD, { cw: 4, extra: [-14, 4, 22, 38].map((x, i) => `<circle cx="${x}" cy="${y0 - 3}" r="${i === 2 ? 5 : 3.4}" fill="${i === 2 ? '#9c2a22' : '#f3e6c0'}" stroke="#3b2608" stroke-width="1"/>`).join('') });
  return s;
}
const SMALL_CROWN = 'M-30,-96 L-26,-128 L-14,-110 L-4,-136 L8,-112 L20,-134 L28,-110 L40,-126 L42,-90 C20,-98 -8,-100 -30,-96 Z';
function wildHair(c) { // rakshasa: a spiky mane and a top knot, no crown
  let d = 'M-30,-30'; const pts = [[-48, -40], [-40, -54], [-62, -62], [-44, -76], [-64, -94], [-36, -96], [-46, -122], [-14, -112], [-8, -140], [12, -116], [30, -132], [34, -108], [50, -114], [42, -96]];
  for (const [x, y] of pts) d += ` L${x},${y}`; d += ' C30,-100 6,-102 -10,-96 C-20,-80 -24,-60 -20,-40 Z';
  return piece(d, c, { cw: 4, extra: '<path d="M-30,-80 L-52,-84 M-26,-100 L-40,-112 M0,-110 L2,-128" stroke="#3a2c22" stroke-width="2"/>' }) + piece('M-4,-112 C-10,-130 10,-140 18,-126 C22,-116 12,-108 -4,-112 Z', c, { cw: 4, extra: '<path d="M-6,-116 C2,-112 12,-112 18,-118" stroke="url(#goldV)" stroke-width="4" fill="none"/>' });
}

// ---------- heads ----------
const LOCKS = 'M-14,-98 C-40,-94 -52,-62 -48,-30 C-46,-8 -38,8 -24,18 C-20,4 -16,-16 -14,-36 C-12,-60 -10,-80 -14,-98 Z';
const RAVAN_HAIR = 'M-14,-100 C-44,-96 -58,-64 -54,-30 C-52,-10 -44,8 -30,20 C-26,10 -24,-6 -20,-24 C-16,-48 -12,-76 -14,-100 Z';
function bigMustache(c) {
  return piece('M30,-56 C38,-61 48,-60 54,-55 C62,-58 70,-64 72,-72 C76,-62 70,-50 60,-47 C52,-46 46,-50 42,-51 C38,-51 34,-52 30,-56 Z', c, { cw: 3, sh: false, ew: 2, extra: `<path d="M36,-55 C44,-57 52,-55 58,-52" fill="none" stroke="${shade(c, .45)}" stroke-width="1.4"/>` }) +
    '<path d="M46,-47 C43,-45 40,-45 37,-46" fill="none" stroke="#5a1e18" stroke-width="3" stroke-linecap="round"/>';
}
function faceExtra(o) {
  const F = o.female;
  if (o.face === 'calm') return calmEye(30, -74, F ? 1.05 : 1) + (F ? LIPS_F : LIPS_M) + (o.tilak ? TILAK : '') +
    (F ? '<circle cx="47" cy="-60" r="4.5" fill="none" stroke="url(#goldV)" stroke-width="2.4"/><circle cx="51" cy="-57" r="1.8" fill="#9c2a22"/>' : '');
  if (o.face === 'ravan') return fierceEye(30, -76, 1.06) + '<path d="M26,-90 C30,-92 34,-92 38,-90" stroke="#f1e6cb" stroke-width="2.6" stroke-linecap="round"/><path d="M14,-62 C18,-56 22,-52 26,-50" fill="none" stroke="#3a2418" stroke-width="1.6" opacity=".7"/>';
  if (o.face === 'rakshasa') return '<circle cx="30" cy="-75" r="7.5" fill="#f4e8c8" stroke="#1a120c" stroke-width="1.8"/><circle cx="32" cy="-75" r="4" fill="#b3261e"/><circle cx="32" cy="-75" r="1.8" fill="#120c08"/>' +
    '<path d="M18,-90 L42,-82" stroke="#120c08" stroke-width="5" stroke-linecap="round"/><path d="M36,-47 L40,-58 L43,-47 Z" fill="#f4ecd8" stroke="#1a120c" stroke-width="1.2"/><path d="M33,-50 C38,-47 44,-47 48,-50" fill="none" stroke="#3a0c0a" stroke-width="2.6"/>';
  return '';
}
function humanMythHead(p, o) {
  const skin = skinColor(o.skin), F = o.female, kids = [], hairC = o.hair || '#1c1410';
  const beardC = o.beardColor && o.beardColor[0] === '#' ? o.beardColor : '#2a2018';
  kids.push(A(piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', skin, { cw: 5, extra: o.jewel ? '' : '' })));
  if (o.headwear === 'veil') kids.push(J(p + 'veil', -10, -100, 0, [A(veilBack(o))]));
  if (o.longHair) kids.push(A(piece(LOCKS, hairC, { cw: 4, extra: '<path d="M-26,-80 C-34,-56 -34,-30 -30,0 M-18,-70 C-22,-50 -24,-30 -22,-10" fill="none" stroke="#4a3a2c" stroke-width="1.6"/>' })));
  if (o.face === 'ravan' || o.face === 'rakshasa' && o.headwear !== 'wild') kids.push(A(piece(RAVAN_HAIR, hairC, { cw: 4, extra: '<path d="M-36,-70 C-44,-44 -42,-20 -34,4 M-26,-60 C-30,-40 -30,-20 -26,0" fill="none" stroke="#3a2c22" stroke-width="1.6"/>' })));
  if (F) kids.push(A(piece('M-30,-78 C-46,-70 -50,-40 -40,-14 C-30,-6 -18,-14 -16,-30 C-14,-50 -18,-66 -30,-78 Z', hairC, { cw: 5 })));
  kids.push(A(piece(F ? FACE_F : FACE_M, skin, { extra: faceExtra(o) })));
  if (o.headwear !== 'veil') kids.push(A(piece(EAR, shade(skin, -.1), { cw: 4, sh: false, extra: '<path d="M-8,-74 C-12,-70 -10,-62 -6,-60" fill="none" stroke="#3a2418" stroke-width="1.6"/>' })));
  if (o.jewel && !(F && o.headwear === 'veil')) kids.push(A(kundal(o.face === 'ravan' || o.face === 'calm')));
  if (o.beard === 'full' || o.beard === 'short') { kids.push(J(p + 'jaw', -4, -62, 0, [A(beardArt(o.beard, beardC))])); kids.push(A(mustache(beardC))); }
  if (o.face === 'ravan') kids.push(A(bigMustache(o.hair || '#120c0a')));
  kids.push(...headwear(p, o, hairC));
  if (F && o.jewel && o.headwear === 'veil') kids.push(A('<path d="M18,-100 L18,-92" stroke="url(#goldV)" stroke-width="2.4"/><path d="M14,-92 L22,-92 L18,-82 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/><circle cx="18" cy="-88" r="2" fill="#9c2a22"/>'));
  kids.push(K(p + 'face', 14, -68, 70));
  return kids;
}
// monkey head (Hanuman, vanara): round furred skull, a golden ruff, a pale mask with a full jaw (hanu), calm eye
function monkeyHead(p, o) {
  const fur = skinColor(o.skin), ruff = o.fur || '#e2a65a', mask = o.mask || '#efc39a', kids = [];
  kids.push(A(piece('M-14,6 L-13,-36 L18,-36 L19,6 Z', fur, { cw: 5 })));
  // ruff of fur behind the face (scalloped)
  let d = 'M-30,-24'; const pts = [[-44, -36], [-40, -50], [-54, -60], [-44, -72], [-56, -86], [-40, -94], [-44, -110], [-22, -108], [-14, -124], [4, -114], [18, -124], [26, -108], [42, -112], [40, -96]];
  for (const [x, y] of pts) d += ` Q${x - 6},${y + 2} ${x},${y}`; d += ' C30,-90 10,-60 0,-30 C-10,-22 -22,-20 -30,-24 Z';
  kids.push(A(piece(d, ruff, { cw: 4, extra: '<path d="M-36,-60 L-26,-58 M-38,-84 L-26,-80 M-24,-100 L-16,-92" stroke="#00000030" stroke-width="2"/>' })));
  // skull + muzzle (the face profile)
  const head = 'M-26,-36 C-32,-60 -28,-96 -2,-106 C20,-114 40,-102 44,-86 C48,-80 54,-74 62,-68 C72,-62 74,-50 68,-42 C62,-34 50,-30 40,-32 C30,-30 18,-26 4,-26 C-10,-26 -22,-28 -26,-36 Z';
  const maskD = 'M14,-94 C30,-98 42,-90 44,-80 C50,-74 60,-70 66,-62 C72,-54 70,-44 62,-38 C52,-32 36,-32 26,-38 C14,-44 8,-58 8,-72 C8,-84 10,-90 14,-94 Z';
  const jaw = 'M10,-56 C18,-40 34,-30 50,-32 C60,-33 66,-38 68,-44 C60,-40 48,-38 38,-40 C26,-42 16,-48 10,-56 Z';
  kids.push(A(piece(head, fur, { extra: piece(maskD, mask, { card: false, sh: false, ew: 2, extra: piece(jaw, shade(mask, -.06), { card: false, sh: false, ew: 1.6 }) }) +
    calmEye(32, -78, .9) + `<path d="M20,-88 C28,-94 40,-92 46,-86" fill="none" stroke="${shade(fur, -.45)}" stroke-width="4" stroke-linecap="round"/>` +
    '<circle cx="64" cy="-60" r="2.2" fill="#2a1a10"/><path d="M68,-48 C60,-45 52,-45 46,-47" fill="none" stroke="#5a2a1c" stroke-width="2.4" stroke-linecap="round"/>' })));
  // round monkey ear + earring
  kids.push(A(piece('M-2,-80 C-18,-84 -24,-66 -16,-56 C-10,-50 -2,-52 2,-58 Z', shade(mask, -.12), { cw: 4, sh: false, extra: '<path d="M-6,-74 C-12,-70 -12,-62 -6,-58" fill="none" stroke="#5a3a22" stroke-width="1.8"/>' })));
  if (o.jewel) kids.push(A(kundal(true)));
  if (o.headwear === 'none') kids.push(A(piece('M-14,-104 C-6,-120 10,-122 18,-110 C10,-112 2,-110 -4,-104 Z', ruff, { cw: 3, sh: false })));
  kids.push(...headwear(p, o, ruff));
  kids.push(K(p + 'face', 18, -68, 72));
  return kids;
}
// one of Ravan's nine extra heads (a single rigid piece; its joint is its own neck)
function extraHead(o, k) {
  const skin = shade(skinColor(o.skin), -.03 - .03 * k), hc = o.hair || '#120c0a';
  return piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', skin, { cw: 5 }) + piece(RAVAN_HAIR, hc, { cw: 4 }) +
    piece(FACE_M, skin, { extra: fierceEye(30, -76, 1.06) }) + piece(EAR, shade(skin, -.1), { cw: 4, sh: false }) + kundal(false) + bigMustache(hc) +
    piece(SMALL_CROWN, GOLD, { cw: 5, extra: '<circle cx="6" cy="-104" r="5" fill="#9c2a22" stroke="#3b2608" stroke-width="1.2"/><path d="M-30,-100 C-6,-106 20,-106 42,-98" fill="none" stroke="#8a5f1f" stroke-width="2.2"/>' });
}
// the fan: 9 heads on their own pins, outermost first; back-side heads face back, front-side heads face forward,
// heights staggered and back heads darker so every crown reads on its own
const RAVAN_FAN = [[-5, -334, 20, .8, -1], [4, 272, 6, .82, 1], [-4, -268, 2, .82, -1], [3, 204, 2, .84, 1], [-3, -200, 0, .84, -1], [2, 138, -12, .86, 1], [-2, -134, -10, .86, -1], [1, 70, -4, .88, 1], [-1, -68, -6, .88, -1]];
function ravanFan(p, o) {
  const k = o.fanSpread || 1; // the stage widens the fan when Ravan is drawn small, so the heads never crowd
  return RAVAN_FAN.map(([i, x0, y, sc, dir]) => { const x = x0 * k; return J(p + 'h' + (i < 0 ? 'b' + (-i) : 'f' + i), x, y, 0, [T(x, y, [A(extraHead(o, Math.abs(i)))], sc * dir, sc), A(pin(x, y - 4, 6))]); });
}

// ---------- held items (forearm-local, pivot at the hand (0,100)) ----------
function dhanushArt(p) { // Ram's bow: gold-tipped recurve with a live string the 'pull' channel draws back
  const bow = 'M-26,-238 C-12,-236 -4,-226 2,-212 C24,-150 34,-80 30,-12 L30,12 C34,80 24,150 2,212 C-4,226 -12,236 -26,238 L-28,230 C-18,226 -12,218 -8,206 C12,150 20,80 20,12 L20,-12 C20,-80 12,-150 -8,-206 C-12,-218 -18,-226 -28,-230 Z';
  const art = piece(bow, '#5a3418', { cw: 4, trim: '#d8a443', tw: 3, extra: '<path d="M8,-200 C22,-140 28,-80 26,-14 M26,14 C28,80 22,140 8,200" fill="none" stroke="#2b190c" stroke-width="1.4"/><path d="M14,-160 l12,-3 M20,-120 l12,-2 M14,160 l12,3 M20,120 l12,2" stroke="#d8a443" stroke-width="3.4"/>' }) +
    piece('M16,-22 L34,-22 L34,22 L16,22 Z', '#7a2a22', { cw: 3, extra: '<path d="M16,-11 H34 M16,0 H34 M16,11 H34" stroke="#d8a443" stroke-width="1.8"/>' }) +
    `<circle cx="-27" cy="-234" r="5" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/><circle cx="-27" cy="234" r="5" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>`;
  const string = Lv((ctx, pose) => { const k = clamp(+(pose[p + 'pull'] || 0), 0, 1), mx = -27 - 230 * k;
    ctx.strokeStyle = '#efe4c8'; ctx.lineWidth = 2.2; ctx.globalAlpha = .95; ctx.beginPath(); ctx.moveTo(-27, -234); ctx.lineTo(mx, 0); ctx.lineTo(-27, 234); ctx.stroke();
    if (k > .3) { ctx.strokeStyle = '#6a4526'; ctx.lineWidth = 4.5; ctx.beginPath(); ctx.moveTo(mx, 0); ctx.lineTo(mx + 290, 0); ctx.stroke(); ctx.fillStyle = '#c9c2b0'; ctx.beginPath(); ctx.moveTo(mx + 312, 0); ctx.lineTo(mx + 288, -10); ctx.lineTo(mx + 288, 10); ctx.closePath(); ctx.fill(); ctx.fillStyle = '#e8dcc0'; ctx.fillRect(mx - 2, -7, 16, 14); }
    ctx.globalAlpha = 1; });
  return T(0, 100, [T(0, 0, [string, A(art)], .82, .82)]);
}
function gadaArt() { // mace: a ribbed gold head on a banded shaft
  return piece('M-6,-150 L6,-150 L7,40 L-7,40 Z', '#6a4526', { cw: 4, extra: '<path d="M-6,-120 H6 M-6,-60 H6 M-6,0 H6" stroke="#d8a443" stroke-width="5"/>' }) +
    piece('M0,-262 C34,-262 52,-232 52,-200 C52,-166 30,-144 0,-144 C-30,-144 -52,-166 -52,-200 C-52,-232 -34,-262 0,-262 Z', GOLD, { cw: 5, extra: '<path d="M-48,-214 C-16,-206 16,-206 48,-214 M-50,-186 C-16,-178 16,-178 50,-186 M0,-262 V-144" fill="none" stroke="#8a5f1f" stroke-width="2.4"/><circle cx="0" cy="-200" r="9" fill="#9c2a22" stroke="#3b2608" stroke-width="1.4"/>' }) +
    piece('M-8,-274 L8,-274 L5,-260 L-5,-260 Z', GOLD, { cw: 3 }) + `<circle cx="0" cy="-280" r="7" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/>` + piece('M-14,-148 L14,-148 L10,-136 L-10,-136 Z', GOLD, { cw: 3 });
}
function mountainArt() { // Dronagiri: three rocky peaks over forested slopes, herbs that glow; base sits on the palm
  const rock = 'M-150,0 C-146,-30 -132,-60 -112,-88 L-96,-120 L-80,-104 L-58,-168 L-40,-150 L-14,-236 L8,-204 L22,-218 L44,-150 L60,-166 L84,-112 L104,-128 L126,-74 C138,-50 148,-24 152,0 C70,12 -70,12 -150,0 Z';
  const snow = 'M-24,-206 L-14,-236 L8,-204 L22,-218 L30,-196 L18,-200 L6,-186 L-6,-208 Z';
  const forest = 'M-150,0 C-140,-30 -120,-52 -96,-60 C-60,-70 -30,-58 0,-66 C30,-74 70,-66 100,-60 C124,-54 142,-30 152,0 C70,12 -70,12 -150,0 Z';
  let trees = ''; for (let i = 0; i < 11; i++) { const x = -128 + i * 25, y = -44 - (i % 3) * 8; trees += `<path d="M${x},${y + 16} L${x + 9},${y - 14} L${x + 18},${y + 16} Z" fill="#2f4a2a" stroke="#1a2a16" stroke-width="1.4"/>`; }
  return piece(rock, '#8a7358', { card: '#e0cfa4', cw: 7, extra:
    '<path d="M-14,-236 C-20,-170 -40,-110 -70,-60 M22,-218 C20,-160 30,-110 50,-62 M-58,-168 C-66,-130 -84,-96 -104,-70 M84,-112 C82,-90 90,-76 104,-62" fill="none" stroke="#4a4234" stroke-width="2.6"/>' +
    '<path d="M-14,-236 L-40,-150 L-30,-150 L-14,-200 Z M22,-218 L44,-150 L34,-160 Z" fill="#6a604e"/>' + piece(snow, '#efe8d6', { card: false, sh: false, ew: 1.6 }) +
    piece(forest, '#4a6a3c', { card: false, sh: false, ew: 2, extra: trees }) +
    [[-110, -26], [-70, -34], [-30, -22], [10, -36], [50, -24], [90, -32], [124, -16], [-50, -52], [30, -56]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5.5" fill="#fbe98a" stroke="#6a5a12" stroke-width="1"/>`).join('') });
}
const HERB_GLOW = (p) => Lv((ctx, pose) => { const t = pose._t || 0, k = .8 + .2 * Math.sin(t * 3.1); const g = ctx.createRadialGradient(0, -60, 0, 0, -60, 260); g.addColorStop(0, `rgba(255,236,150,${.4 * k})`); g.addColorStop(1, 'rgba(255,236,150,0)'); ctx.fillStyle = g; ctx.fillRect(-260, -320, 520, 520); });
const _heldArt = heldArt;
heldArt = function (kind, o, p = '') {
  if (kind === 'dhanush') return dhanushArt(p);
  if (kind === 'gada') return T(0, 100, [A(gadaArt())]);
  if (kind === 'mountain') return T(0, 100, [T(110, -14, [HERB_GLOW(p), A(mountainArt())], 1.05, 1.05)]);
  if (kind === 'chandrahas') return T(0, 100, [A(piece('M-5,-34 L5,-34 L5,0 L-5,0 Z', '#2a1a10', { cw: 4, sh: false }) + piece('M-22,0 L22,0 L18,10 L-18,10 Z', GOLD, { cw: 4 }) +
    piece('M-6,10 C-10,60 -4,120 22,176 C30,190 38,196 44,196 C30,160 20,110 16,60 C14,40 10,22 6,10 Z', 'url(#steel)', { cw: 4, extra: '<path d="M0,20 C0,70 10,130 34,186" fill="none" stroke="#8d8676" stroke-width="1.6"/>' }) +
    `<circle cx="0" cy="-38" r="7" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/>`)]);
  if (kind === 'axe') return T(0, 100, [A(piece('M-5,-200 L5,-200 L6,60 L-6,60 Z', '#4a2c18', { cw: 4, extra: '<path d="M-5,-150 H5 M-5,40 H5" stroke="#d8a443" stroke-width="4"/>' }) +
    piece('M4,-196 C40,-214 70,-200 80,-170 C84,-150 76,-128 60,-118 C44,-130 26,-140 4,-142 Z', 'url(#steel)', { cw: 5, extra: '<path d="M60,-118 C74,-140 76,-170 66,-192" fill="none" stroke="#e0dccf" stroke-width="2"/>' }) +
    piece('M-4,-188 C-20,-186 -30,-176 -32,-164 C-22,-166 -12,-162 -4,-154 Z', 'url(#steel)', { cw: 4 }))]);
  if (kind === 'shield') return T(0, 100, [A(piece(ell(0, 0, 62, 62), 'url(#bronze)', { cw: 6, extra: `<circle cx="0" cy="0" r="46" fill="none" stroke="#6b4512" stroke-width="3"/><path d="${star(0, 0, 30, 12, 8)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.4"/><circle cx="0" cy="0" r="9" fill="#9c2a22" stroke="#3b2608" stroke-width="1.4"/>` }))]);
  if (kind === 'rock') return T(0, 74, [A(piece('M-62,-14 C-70,-50 -52,-82 -20,-92 C4,-100 34,-94 52,-76 C70,-58 72,-30 62,-8 C50,14 20,22 -12,18 C-40,14 -58,4 -62,-14 Z', '#8f8573', { card: '#e0cfa4', cw: 6, extra: '<path d="M-40,-70 C-30,-54 -24,-36 -24,-12 M14,-92 C18,-70 30,-54 50,-46 M-6,-40 C8,-30 20,-26 36,-26" fill="none" stroke="#4a443a" stroke-width="2.4"/><path d="M-20,-86 C0,-92 24,-88 40,-78" fill="none" stroke="#c9bfa8" stroke-width="3" opacity=".7"/>' }))]);
  if (kind === 'bow_x') return _heldArt('bow', o, p);
  return _heldArt(kind, o, p);
};

// ---------- garments ----------
const _torsoArt = torsoArt, _lowerArt = lowerArt, _legTree = legTree, _armTree = armTree, _headwear = headwear, _headTree = headTree;
headTree = function (p, o) { if (o.face === 'monkey') return monkeyHead(p, o); if (o.face === 'calm' || o.face === 'ravan' || o.face === 'rakshasa') return humanMythHead(p, o); return _headTree(p, o); };
headwear = function (p, o, hairC) {
  if (o.headwear === 'mukut' || o.headwear === 'ravan_crown') return [A(mukutArt(o))];
  if (o.headwear === 'wild') return [A(wildHair(hairC))];
  return _headwear(p, o, hairC);
};
function jewelChest(o) { // gold collar + a long necklace; Ram/Lakshman add the sacred thread
  return piece('M-30,-164 C-10,-140 22,-140 42,-160 L44,-150 C22,-126 -10,-126 -32,-152 Z', GOLD, { cw: 4, extra: '<circle cx="8" cy="-138" r="5" fill="#9c2a22" stroke="#3b2608" stroke-width="1.2"/>' }) +
    '<path d="M-22,-150 C-14,-110 4,-86 14,-82 C24,-90 34,-120 38,-150" fill="none" stroke="#f0d48e" stroke-width="3.4" stroke-dasharray="0.1 6.5" stroke-linecap="round"/><path d="M10,-86 L18,-86 L14,-74 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>' +
    (o.tilak ? '<path d="M-30,-162 C-6,-110 18,-60 38,-8" fill="none" stroke="#f1e6cb" stroke-width="2" opacity=".9"/>' : '');
}
torsoArt = function (o) {
  if (o.sari) { // blouse + the pallu across the chest
    const sk = skinColor(o.skin), fab = fabric(o.pattern || 'buti', o.color || 'sari');
    const torso = 'M-32,8 C-40,-40 -44,-104 -38,-142 C-34,-162 -18,-172 2,-172 C22,-171 36,-160 40,-136 C44,-110 38,-60 32,8 Z';
    return piece(torso, sk) + piece('M-38,-142 C-34,-162 -18,-172 2,-172 C22,-171 36,-160 40,-136 C42,-120 40,-104 38,-96 C10,-90 -16,-94 -36,-100 C-38,-116 -39,-130 -38,-142 Z', '#c8963c', { cw: 4, trim: '#8e2a24', tw: 4 }) +
      piece('M-36,-160 C-20,-172 0,-170 12,-160 C26,-120 34,-60 38,-4 L18,4 C12,-50 2,-104 -24,-140 C-30,-146 -34,-152 -36,-160 Z', fab, { trim: C.gold, tw: 7, dots: C.goldL }) +
      (o.jewel ? piece('M-26,-160 C-8,-140 20,-140 38,-156 L40,-148 C20,-128 -8,-128 -28,-150 Z', GOLD, { cw: 4, extra: '<circle cx="8" cy="-136" r="4.5" fill="#9c2a22" stroke="#3b2608" stroke-width="1"/>' }) : '');
  }
  if (o.costume === 'dark_armor') {
    const fab = fabric(o.pattern || 'scale', o.color || 'royal_black'), cl = CLOTH[o.color] || CLOTH.royal_black;
    const torso = 'M-42,8 C-50,-40 -54,-110 -46,-150 C-40,-172 -18,-184 4,-184 C30,-183 46,-170 52,-142 C58,-104 52,-52 44,8 Z';
    return piece(torso, fab, { trim: C.gold, tw: 7, extra:
      piece('M-30,-150 C-10,-164 24,-164 44,-146 L40,-116 C20,-130 -10,-130 -34,-116 Z', GOLD, { card: false, sh: false, ew: 1.6, extra: '<circle cx="8" cy="-134" r="7" fill="#9c2a22" stroke="#3b2608" stroke-width="1.4"/>' }) +
      `<path d="${star(10, -84, 20, 8, 12)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.4"/><circle cx="10" cy="-84" r="6" fill="#2c6a5a" stroke="#3b2608" stroke-width="1.2"/>` +
      piece('M-42,-150 C-60,-150 -70,-134 -66,-116 C-56,-124 -46,-126 -36,-124 Z', GOLD, { card: false, sh: false, ew: 1.6 }) +
      piece('M-44,-22 C-14,-12 18,-12 48,-24 L48,-4 C18,6 -14,6 -44,-4 Z', cl[0] === '#2a2422' ? '#7a2a22' : '#2a2422', { card: false, sh: false, ew: 1.6, trim: C.gold, tw: 3 }) });
  }
  let s = _torsoArt(o);
  if (o.costume === 'dhoti' && o.jewel) s += jewelChest(o);
  if (o.broad) s = `<g transform="translate(4,0) scale(1.12,1)">${s}</g>`;
  return s;
};
lowerArt = function (o) {
  if (o.sari) { // to the ankle, fan pleats at the front, gold border
    const fab = fabric(o.pattern || 'buti', o.color || 'sari');
    return piece('M-36,-4 C-56,70 -80,160 -92,226 C-40,236 40,236 98,226 C86,160 64,70 40,-4 Z', fab, { trim: C.gold, tw: 16, dots: '#f0d48e', extra:
      '<path d="M14,0 C18,80 30,160 44,230 M24,0 C30,80 44,160 60,228 M34,0 C42,80 58,160 76,226" fill="none" stroke="#00000040" stroke-width="2.2"/>' }) +
      piece('M10,-4 L40,-4 C48,70 66,150 84,226 L48,230 C34,150 18,70 10,-4 Z', fab, { card: false, sh: false, ew: 2, extra: '<path d="M10,-4 C18,70 34,150 48,230" fill="none" stroke="url(#goldV)" stroke-width="6"/>' });
  }
  if (o.costume === 'dark_armor') {
    const cl = CLOTH[o.color] || CLOTH.royal_black; let s = piece('M-46,-8 L48,-8 L56,70 C20,80 -24,80 -54,70 Z', '#2a2320', { trim: C.gold, tw: 5 });
    for (let i = 0; i < 6; i++) { const x = -46 + i * 16; s += piece(`M${x},-8 L${x + 15},-8 L${x + 17},64 Q${x + 8},76 ${x - 1},64 Z`, cl[0] === '#2a2422' ? '#5e1a16' : cl[0], { cw: 3, shs: .4, sho: .3, trim: C.gold, tw: 3 }); }
    return s;
  }
  if (o.costume === 'dhoti' && (o.dhotiColor || o.short)) {
    const bd = (CLOTH[o.border || 'oxblood'] || CLOTH.oxblood)[0], fill = o.dhotiColor ? fabric('plain', o.dhotiColor) : 'url(#pLinen)', L = o.short ? 104 : 150;
    return piece(`M-44,-6 C-52,40 -58,${L * .64} -60,${L} C-36,${L + 10} -8,${L + 6} 4,${L - 4} C14,${L + 8} 44,${L + 10} 64,${L} C60,${L * .64} 54,40 46,-6 Z`, fill, { card: '#efe6cf', extra:
      `<path d="M-58,${L - 12} C-36,${L - 2} -8,${L - 6} 4,${L - 16} C14,${L - 4} 44,${L - 2} 62,${L - 12}" fill="none" stroke="${bd}" stroke-width="9"/><path d="M-58,${L - 12} C-36,${L - 2} -8,${L - 6} 4,${L - 16} C14,${L - 4} 44,${L - 2} 62,${L - 12}" fill="none" stroke="${C.gold}" stroke-width="2" stroke-dasharray="0.1 7" stroke-linecap="round"/>` +
      `<path d="M8,0 C10,40 6,${L * .6} 4,${L - 10} M16,0 C20,40 18,${L * .6} 16,${L - 4} M24,0 C30,40 30,${L * .6} 28,${L - 2}" fill="none" stroke="#00000035" stroke-width="2"/>` });
  }
  return _lowerArt(o);
};
legTree = function (p, side, o, skin) {
  if (o.costume !== 'dark_armor') return _legTree(p, side, o, skin);
  const back = side === 'b', legC = back ? '#3a1412' : '#5e1a16', bootC = back ? '#1a1210' : '#2a1d16';
  let shin = piece(cap(104, 27, 20), legC) + piece('M-14,52 L14,52 L13,104 L-13,104 Z', bootC, { cw: 4, extra: '<path d="M-13,62 H13 M-13,74 H13" stroke="#c98f3a" stroke-width="2.4"/>' }) +
    piece('M-12,98 C-14,114 -10,124 0,126 L34,126 C42,126 42,117 35,113 L12,102 Z', bootC, { cw: 5, extra: '<path d="M30,118 C34,112 40,110 44,112" stroke="#d8a443" stroke-width="2.4" fill="none"/>' });
  return J(p + side + 'th', 0, 0, 0, [A(piece(cap(112, 34, 28), legC)), J(p + side + 'sh', 0, 106, 0, [T(0, 106, [A(shin)]), A(pin(0, 106, 8))]), A(pin(0, 0, 9))]);
};
armTree = function (p, side, o, skin) {
  if (o.sari) return _armTree(p, side, { ...o, costume: 'dhoti' }, skin); // bare arms, armlets, bangles
  if (o.face === 'monkey' && o.broad) return T(0, 0, [_armTree(p, side, o, skin)], 1.08, 1.02);
  return _armTree(p, side, o, skin);
};

// ---------- whole-body additions: quiver, tail, Ravan's heads and arms ----------
function quiverArt() {
  return piece('M-52,-176 L-30,-186 L-2,-10 L-24,-2 Z', '#7a2a22', { trim: C.gold, tw: 5, extra: '<path d="M-44,-150 L-18,-160 M-34,-80 L-10,-88" stroke="url(#goldV)" stroke-width="5"/>' }) +
    [[-50, -180, -62, -232], [-42, -184, -48, -238], [-34, -188, -34, -240]].map(([x0, y0, x1, y1]) => `<path d="M${x0},${y0} L${x1},${y1}" stroke="#6a4526" stroke-width="4"/>` + piece(`M${x1},${y1} l-9,-4 l6,-18 l8,6 Z`, '#e8dcc0', { cw: 3, sh: false, ew: 1.6 })).join('');
}
function tailTree(p, o) { // six jointed segments, base behind the hip, curling up and over; a fur tuft at the tip
  const fur = skinColor(o.skin), n = 6, L = 46; let node = A(piece('M-12,4 C-24,-10 -20,-36 0,-44 C20,-36 24,-10 12,4 Z', o.fur || '#e2a65a', { cw: 4, sh: false, extra: '<path d="M-6,-6 L0,-34 M6,-6 L2,-30" stroke="#00000030" stroke-width="2"/>' }));
  for (let i = n; i >= 1; i--) {
    const w0 = 24 - i * 2, w1 = 22 - i * 2, seg = piece(`M${-w0 / 2},4 L${-w1 / 2},${-L} A${w1 / 2},${w1 / 2} 0 0 1 ${w1 / 2},${-L} L${w0 / 2},4 Z`, fur, { cw: 4, extra: `<path d="M${r1(-w0 / 2 + 3)},-4 L${r1(-w1 / 2 + 3)},${-L + 6}" stroke="${shade(fur, -.25)}" stroke-width="2"/>` });
    node = J(p + 'tl' + i, 0, 0, 0, [A(seg), T(0, -L, [node]), A(pin(0, 0, 5))]);
  }
  return T(-30, -8, [node]);
}
function ravanArms(p, o, skin) { // six extra arms fanned behind the shoulders, each with a secular weapon
  const W6 = [['spear', -150], ['axe', -118], ['shield', -88], ['bow_x', 150], ['gada', 118], ['sword', 88]];
  return W6.map(([w, a], i) => J(p + 'xa' + i, -2, -140, 0, [T(-2, -140, [_armTree(p + 'x' + i + '.', 'f', { ...o, held: w }, shade(skin, -.12))], .9, .9)]));
}
const _buildPerson = buildPerson;
buildPerson = function (p, o) {
  const b = _buildPerson(p, o), skin = skinColor(o.skin);
  if (o.quiver) b.main.unshift(J(p + 'torso', 0, 0, 0, [A(quiverArt())]));
  if (o.tail) b.back.unshift(tailTree(p, o));
  if (o.extraArms) b.back.push(J(p + 'torso', 0, 0, 0, ravanArms(p, o, skin)));
  if (o.heads > 1) { const last = b.main.pop(); b.main.push(J(p + 'torso', 0, 0, 0, [T(8, -168, ravanFan(p, o), 1.16)]), last); }
  return b;
};
const _personRest = personRest;
personRest = function (p, o, mode = 'stand') {
  const sit = o.pose === 'sit' || mode === 'sit'; const P = _personRest(p, o, sit ? 'sit' : mode), set = (k, v) => { P[p + k] = v; };
  if (o.held === 'dhanush') { if (!sit && mode === 'stand') { set('fua', -8); set('ffa', -34); } set('held', mode === 'stand' ? 46 : 62); set('pull', 0); }
  if (o.held === 'gada' && !o.pose || o.held === 'gada' && o.pose === 'stand') { set('fua', -19); set('ffa', -129); set('held', 71); } // mace laid back over the shoulder, its head behind the neck, clear of the face
  if (o.held === 'rock') { set('fua', -158); set('ffa', -16); set('bua', -150); set('bfa', -24); set('head', -6); set('held', 0); }
  if (o.held === 'chandrahas') { set('fua', -20); set('ffa', -40); set('held', -30); }
  if (o.held === 'axe') { set('fua', -10); set('ffa', -40); set('held', 50); }
  if (o.tail) { const A0 = [-58, 22, 24, 22, 18, 14]; A0.forEach((a, i) => set('tl' + (i + 1), a)); }
  if (o.extraArms) {
    const ang = [-150, -118, -88, 150, 118, 88], hv = [180, 180, 0, 90, 180, 0]; // spear, axe, shield, bow, mace, sword point outward
    ang.forEach((a, i) => { set('x' + i + '.fua', 0); set('xa' + i, a); set('x' + i + '.ffa', i < 3 ? -18 : 18); set('x' + i + '.held', hv[i]); });
  }
  if (o.pose === 'lift') { set('fua', -146); set('ffa', -14); set('torso', -4); set('head', -10); set('bua', 16); set('bfa', -20); }
  if (o.pose === 'fly') { set('fua', 146); set('ffa', 4); set('bua', -164); set('bfa', -10); set('fth', 8); set('fsh', 26); set('bth', -14); set('bsh', 40); set('head', -60); set('torso', 0); }
  return P;
};
// Hanuman lifting / flying keeps the mountain level with the world
const _personOpts = personOpts;
personOpts = function (type, opts = {}) {
  const o = _personOpts(type, opts);
  if (o.pose === 'lift' || (o.pose === 'fly' && o.held !== 'gada' && o.held !== 'none')) { o.held = opts.held || 'mountain'; }
  if (o.held === 'mountain' || o.held === 'rock') o.heldWorld = true;
  if (o.pose === 'fly') o.flyAngle = opts.flyAngle ?? 74;
  return o;
};

// idle life for the pack: Ravan's heads sway on their pins, extra arms drift, tails swing
(window.PS_HOOKS = window.PS_HOOKS || { idle: [] }).idle.push((a, P, tau, add, sn) => {
  const o = a.po, rp = 'r.'; if (!o) return;
  if (o.heads > 1) RAVAN_FAN.forEach(([i], k) => add(rp + 'h' + (i < 0 ? 'b' + (-i) : 'f' + i), 4.2 * Math.sin(2 * Math.PI * tau / (2.3 + k * .13) + k * 1.37 + a.phase)));
  if (o.extraArms) for (let i = 0; i < 6; i++) add(rp + 'xa' + i, 3 * Math.sin(2 * Math.PI * tau / (2.8 + i * .2) + i * 1.1 + a.phase));
  if (o.tail) for (let i = 1; i <= 6; i++) add(rp + 'tl' + i, (2 + i * .8) * Math.sin(2 * Math.PI * tau / 2.6 - i * .55 + a.phase));
});
