// puppet-stage library: parametric jointed people. Drawn facing RIGHT, hip centre at (0,0), feet at y=FOOT.
// Ten main joints: torso, head, fua/ffa (front shoulder/elbow), bua/bfa, fth/fsh (front hip/knee), bth/bsh.
// Extras: held (item in front hand), jaw (beard), crest/aig/veil/cloak (sway pieces).
'use strict';
const PERSON_FOOT = 232;

const PERSON_TYPES = {
  king: { costume: 'robe', headwear: 'crown', beard: 'full', held: 'staff', pattern: 'buti', color: 'indigo', skin: 'olive', sash: true },
  warrior: { costume: 'armor', headwear: 'helmet_plume', beard: 'none', held: 'spear', pattern: 'scale', color: 'oxblood', skin: 'fair', scale: .97 },
  queen: { costume: 'dress', headwear: 'veil', beard: 'none', held: 'none', pattern: 'leaf', color: 'terracotta', skin: 'medium', female: true, tiara: true, scale: .95 },
  sage: { costume: 'robe', headwear: 'turban', beard: 'full', beardColor: 'white', held: 'staff', pattern: 'plain', color: 'white', skin: 'medium', shawl: true, stoop: 7, old: true },
  child: { costume: 'tunic', headwear: 'none', beard: 'none', held: 'none', pattern: 'stripes', color: 'ochre', skin: 'medium', scale: .64, headScale: 1.32, child: true },
  villager: { costume: 'tunic', headwear: 'turban', beard: 'short', held: 'none', pattern: 'checks', color: 'sage', skin: 'brown' },
  messenger: { costume: 'tunic', headwear: 'cap', beard: 'none', held: 'scroll', pattern: 'stripes', color: 'teal', skin: 'medium', scale: .96 },
};
// warrior sides: opts.side picks a whole preset (any other opt still overrides it).
//   indian     = turban, bare chest + sash, white dhoti with a red border, long bow, short beard, brown skin, no plume
//   macedonian = bronze helmet with red crest + plume, linen-and-scale armour, spear (the default warrior)
const WARRIOR_SIDES = {
  indian: { costume: 'dhoti', headwear: 'turban', turbanColor: 'terracotta', beard: 'short', held: 'bow', pattern: 'plain', color: 'white', border: 'oxblood', skin: 'brown', sashColor: 'oxblood', scale: .97 },
  macedonian: { costume: 'armor', headwear: 'helmet_plume', beard: 'none', held: 'spear', pattern: 'scale', color: 'oxblood', skin: 'fair', scale: .97 },
};
const SIDE_ALIAS = { india: 'indian', paurava: 'indian', porus: 'indian', local: 'indian', greek: 'macedonian', greeks: 'macedonian', macedon: 'macedonian', alexander: 'macedonian', hoplite: 'macedonian' };
PERSON_TYPES.indian_warrior = { ...WARRIOR_SIDES.indian };
PERSON_TYPES.macedonian = { ...WARRIOR_SIDES.macedonian };
const PERSON_ALIAS = { soldier: 'warrior', woman: 'queen', oldman: 'sage', old_man: 'sage', man: 'villager', boy: 'child', girl: 'child',
  indian_soldier: 'indian_warrior', archer: 'indian_warrior', macedonian_soldier: 'macedonian', greek_soldier: 'macedonian', hoplite: 'macedonian' };
function personOpts(type, opts = {}) {
  const t = PERSON_ALIAS[type] || type; let base = PERSON_TYPES[t] || PERSON_TYPES.villager;
  const side = opts.side ? (SIDE_ALIAS[opts.side] || opts.side) : null;
  if (side && WARRIOR_SIDES[side]) base = t === 'warrior' || t === 'indian_warrior' || t === 'macedonian' ? { ...WARRIOR_SIDES[side] }
    : { ...base, ...(side === 'indian' ? { skin: base.skin === 'fair' ? 'brown' : base.skin } : {}) }; // non-warriors keep their costume
  const o = { ...base, ...opts, type: t };
  if (t === 'indian_warrior' || t === 'macedonian') o.type = 'warrior';
  if (type === 'woman') { o.tiara = opts.tiara ?? false; o.pattern = opts.pattern ?? 'dots'; o.color = opts.color ?? 'teal'; }
  if (type === 'girl') { o.female = true; o.headwear = opts.headwear ?? 'veil'; o.costume = opts.costume ?? 'dress'; o.tiara = false; }
  if (o.headwear === 'helmet') o.headwear = 'helmet_plume';
  return o;
}

// ---------- small parts ----------
function handArt(skin, x = 0, y = 0) {
  const d = `M${x - 11},${y - 4} C${x - 14},${y + 10} ${x - 9},${y + 22} ${x + 1},${y + 24} C${x + 11},${y + 24} ${x + 15},${y + 14} ${x + 12},${y + 2} C${x + 10},${y - 4} ${x - 6},${y - 6} ${x - 11},${y - 4} Z`;
  return piece(d, skin, { cw: 5, shs: .6 }) + `<path d="M${x + 9},${y + 2} C${x + 16},${y + 4} ${x + 18},${y + 10} ${x + 14},${y + 14}" fill="none" stroke="${EDGE}" stroke-width="2"/>`;
}
function eyeArt(x, y, s = 1, o = {}) {
  const brow = o.brow || '#120c08';
  return `<path d="M${x - 8 * s},${y} Q${x},${y - 6.5 * s} ${x + 8 * s},${y} Q${x},${y + 4 * s} ${x - 8 * s},${y} Z" fill="#f1e4c4" stroke="${EDGE}" stroke-width="1.8"/>` +
    `<circle cx="${x + 2.6 * s}" cy="${y - .6 * s}" r="${2.9 * s}" fill="#120c08"/>` +
    (o.lash ? `<path d="M${x + 7 * s},${y - 1} l5,-4 M${x + 4 * s},${y - 3.5 * s} l4,-5" stroke="#120c08" stroke-width="1.6" stroke-linecap="round"/>` : '') +
    `<path d="M${x - 9 * s},${y - 1 - (o.browUp || 0)} Q${x},${y - 9 * s - (o.browUp || 0)} ${x + 9 * s},${y - 2}" fill="none" stroke="${brow}" stroke-width="${o.browW || 2.6}" stroke-linecap="round"/>`;
}

// ---------- head ----------
const FACE_M = 'M-24,-40 C-30,-62 -26,-94 -2,-106 C18,-114 38,-102 41,-86 L42,-78 C45,-73 48,-68 52,-62 C53,-58 49,-56 45,-57 L45,-52 C47,-50 45,-47 42,-47 C44,-44 44,-40 41,-37 C37,-32 28,-30 18,-30 C6,-30 -16,-28 -24,-40 Z';
const FACE_F = 'M-22,-40 C-28,-62 -24,-94 -2,-106 C18,-113 37,-102 40,-86 L41,-78 C43,-73 46,-68 48,-63 C49,-60 46,-58 43,-58 L43,-53 C45,-51 43,-48 41,-48 C42,-45 42,-41 39,-38 C35,-33 27,-31 18,-31 C6,-31 -14,-29 -22,-40 Z';

function headTree(p, o) {
  const skin = skinColor(o.skin), F = o.female || o.child, face = F ? FACE_F : FACE_M;
  const hairC = o.old ? '#d9d2c2' : (o.hair || '#241a14');
  const beardC = o.beardColor === 'white' ? '#cfc8b8' : o.beardColor === 'grey' ? '#7d756a' : (o.beardColor && o.beardColor[0] === '#' ? o.beardColor : '#4a3b30');
  const kids = [];
  // neck
  kids.push(A(piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', skin, { cw: 5 })));
  // back-of-head pieces under the headwear
  if (o.headwear === 'veil') kids.push(J(p + 'veil', -10, -100, 0, [A(veilBack(o))]));
  if (o.female && o.headwear !== 'helmet_plume') kids.push(A(piece('M-30,-78 C-46,-70 -50,-40 -40,-14 C-30,-6 -18,-14 -16,-30 C-14,-50 -18,-66 -30,-78 Z', hairC, { cw: 5 })));
  // ear (hidden under helmet and veil)
  const ear = o.headwear !== 'helmet_plume' && o.headwear !== 'veil';
  // face
  let fx = eyeArt(30, -74, F ? 1.08 : 1, { lash: F, brow: o.old ? '#e8e2d4' : '#120c08', browW: o.old ? 4 : 2.6, browUp: o.beard === 'full' ? 1 : 0 });
  if (F) fx += `<path d="M42,-51 C40,-49 38,-49 36,-50" fill="none" stroke="#8e3328" stroke-width="2.6" stroke-linecap="round"/><circle cx="20" cy="-56" r="6" fill="#c46a4e" opacity=".28"/>`;
  else if (o.beard === 'none') fx += `<path d="M44,-50 L36,-50" stroke="${EDGE}" stroke-width="2.2" stroke-linecap="round"/>`;
  if (o.old) fx += `<path d="M14,-82 C18,-86 24,-88 30,-88 M10,-60 C14,-54 16,-48 18,-44" fill="none" stroke="#6a4a32" stroke-width="1.6" opacity=".7"/>`;
  if (o.headwear === 'none' && !F) fx += hairCap(hairC, o.old);
  kids.push(A(piece(face, skin, { extra: fx })));
  if (ear) kids.push(A(piece('M-4,-80 C-14,-82 -18,-70 -14,-60 C-12,-52 -4,-50 0,-56 Z', shade(skin, -.08), { cw: 4, sh: false, extra: '<path d="M-8,-74 C-12,-70 -10,-62 -6,-60" fill="none" stroke="#5a3a22" stroke-width="1.6"/>' })));
  if (F && ear) kids.push(A(`<circle cx="-8" cy="-50" r="5" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/>`));
  // beard on its own jaw joint so 'speak' moves it; mustache stays on the lip
  if (o.beard === 'full' || o.beard === 'short') {
    kids.push(J(p + 'jaw', -4, -62, 0, [A(beardArt(o.beard, beardC))]));
    kids.push(A(mustache(beardC)));
  }
  // headwear
  kids.push(...headwear(p, o, hairC));
  kids.push(K(p + 'face', 14, -68, 70));
  return kids;
}
function hairCap(c, old) {
  if (old) return `<path d="M-26,-48 C-32,-62 -30,-76 -22,-86 C-16,-74 -12,-64 -12,-54 C-16,-46 -22,-44 -26,-48 Z" fill="${c}" stroke="${EDGE}" stroke-width="2"/>`;
  return `<path d="M-26,-50 C-34,-80 -24,-108 2,-112 C24,-116 40,-104 42,-90 C30,-96 14,-96 4,-92 C-2,-84 -6,-70 -10,-56 C-14,-48 -20,-44 -26,-50 Z" fill="${c}" stroke="${EDGE}" stroke-width="2.4"/>`;
}
// beard: starts below a visible lower lip, leaves the cheek showing, scalloped hair-cut edge, strands in a lighter tone
function beardArt(kind, c) {
  const lt = shade(c, .35), dk = shade(c, -.3);
  if (kind === 'short') {
    const d = 'M-6,-72 C-4,-62 -2,-54 4,-48 C12,-42 24,-40 34,-43 L40,-45 C44,-40 44,-34 40,-29 C36,-24 30,-22 26,-24 C22,-20 16,-20 12,-23 C8,-20 2,-22 -2,-26 C-8,-32 -12,-46 -12,-60 C-12,-66 -10,-70 -6,-72 Z';
    return piece(d, c, { cw: 4, sho: .3, extra: `<path d="M2,-52 C4,-44 8,-36 12,-30 M14,-40 C16,-34 18,-30 20,-27 M26,-40 C28,-34 30,-30 32,-27" fill="none" stroke="${lt}" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>` });
  }
  // full: hangs to the chest in tiers of curls
  const d = 'M-6,-74 C-4,-62 0,-52 6,-46 C14,-40 26,-39 36,-42 L41,-45 C45,-40 47,-30 46,-20 C48,-12 46,-4 42,2 C42,8 38,14 32,16 C30,22 24,26 18,24 C14,28 8,28 4,22 C-2,22 -6,16 -6,10 C-12,6 -14,-2 -12,-10 C-16,-20 -16,-34 -14,-46 C-14,-60 -12,-70 -6,-74 Z';
  let curls = '';
  const pts = [[2, -30], [14, -30], [26, -30], [38, -28], [-6, -16], [6, -16], [18, -14], [30, -12], [40, -10], [0, -2], [12, 0], [24, 2], [34, 2], [8, 12], [20, 14]];
  for (const [x, y] of pts) curls += `<path d="M${x - 5},${y} C${x - 4},${y - 6} ${x + 4},${y - 6} ${x + 5},${y} C${x + 3},${y + 3} ${x - 1},${y + 2} ${x},${y - 1}" fill="none" stroke="${lt}" stroke-width="1.8" stroke-linecap="round"/>`;
  return piece(d, c, { cw: 5, sho: .32, extra: curls + `<path d="M-8,-60 C-6,-50 -2,-44 6,-40" fill="none" stroke="${dk}" stroke-width="1.6" opacity=".7"/>` });
}
function mustache(c) {
  return piece('M30,-55 C36,-60 46,-60 52,-56 C56,-54 58,-50 56,-46 C54,-50 50,-52 46,-51 C40,-50 34,-50 30,-55 Z', c, { cw: 3, sh: false, ew: 2, extra: `<path d="M34,-55 C40,-57 46,-57 50,-54" fill="none" stroke="${shade(c, .4)}" stroke-width="1.4"/>` }) +
    `<path d="M45,-48 C43,-46 40,-46 37,-47" fill="none" stroke="#7a3a2a" stroke-width="3" stroke-linecap="round"/>`;
}
function veilBack(o) {
  const c = CLOTH[o.veilColor || o.color] || CLOTH.terracotta, col = o.veilColor === 'white' ? '#e8dcc0' : shade(c[0], .12);
  return piece('M-8,-112 C-40,-110 -62,-86 -66,-50 C-72,0 -78,60 -90,120 C-60,130 -36,118 -22,96 C-20,40 -14,-20 -10,-50 Z', col, { trim: C.gold, tw: 5, dots: C.goldL, extra: '<path d="M-40,-80 C-52,-30 -58,30 -70,100" fill="none" stroke="#000" stroke-width="1.6" opacity=".25"/>' });
}
function headwear(p, o, hairC) {
  const h = o.headwear, out = [];
  if (h === 'helmet_plume') {
    const helmet = 'M48,-80 C50,-110 31,-132 2,-132 C-27,-132 -43,-110 -41,-80 L-43,-56 C-47,-48 -51,-42 -47,-38 C-39,-35 -31,-40 -25,-46 L-17,-70 C-9,-80 10,-83 48,-80 Z';
    const crest = 'M46,-112 C54,-152 20,-182 -22,-184 C-70,-186 -106,-152 -118,-104 C-124,-78 -120,-52 -110,-30 C-102,-46 -98,-64 -94,-82 C-86,-112 -62,-136 -28,-140 C2,-142 28,-132 46,-112 Z';
    const plume = 'M-26,-178 C-36,-214 -42,-256 -34,-308 C-18,-268 -10,-222 -12,-178 Z';
    const crestFill = o.crestColor === 'white' ? '#e8dcc0' : 'url(#pHair)';
    out.push(J(p + 'crest', -10, -138, 0, [A(
      piece(plume, '#f3e8cc', { extra: '<path d="M-19,-182 C-25,-220 -30,-262 -32,-300" fill="none" stroke="#b8a37a" stroke-width="1.8"/>' }) +
      piece(crest, crestFill, { trim: '#e9c46e', tw: 4, extra: '<path d="M38,-122 C20,-160 -40,-176 -92,-120" fill="none" stroke="#f0cf86" stroke-width="2" stroke-dasharray="0.1 8" stroke-linecap="round"/>' }) +
      piece('M-6,-136 L10,-136 L8,-148 L-4,-148 Z', 'url(#bronze)', { cw: 3, sh: false }))]));
    out.push(A(piece(helmet, 'url(#bronze)', { extra: '<path d="M46,-86 C24,-92 -4,-92 -22,-80" fill="none" stroke="#6b4512" stroke-width="3"/><path d="M2,-130 C4,-112 4,-98 2,-88" fill="none" stroke="#fbe7b0" stroke-width="2.2" opacity=".7"/>' }) +
      piece('M44,-86 L60,-81 L46,-75 Z', 'url(#bronze)', { cw: 4 })));
    out.push(J(p + 'cheek', 8, -80, 0, [A(piece('M0,-80 L18,-80 C22,-66 24,-52 20,-40 C16,-34 6,-32 -2,-36 C-6,-50 -6,-66 0,-80 Z', 'url(#bronze)', { cw: 5, extra: '<circle cx="10" cy="-50" r="3" fill="#6b4512"/>' }) + pin(8, -80, 6))]));
  } else if (h === 'turban') {
    const royal = o.type === 'king' || o.royal;
    const cl = o.turbanColor ? (CLOTH[o.turbanColor] || CLOTH.white)[0] : (royal || o.old ? '#e8dcc0' : (CLOTH[o.color] || CLOTH.white)[1] === '#efdcab' ? '#d9c9a0' : shade((CLOTH[o.color] || CLOTH.ochre)[0], .25));
    const turban = 'M50,-84 C54,-114 42,-140 10,-146 C-22,-150 -46,-128 -48,-98 C-50,-80 -44,-66 -34,-58 C-22,-66 -8,-76 8,-80 C24,-84 40,-86 50,-84 Z';
    out.push(A(piece('M-44,-96 C-62,-78 -68,-36 -64,-4 L-50,-8 C-50,-40 -44,-72 -32,-92 Z', cl, { extra: '<path d="M-48,-80 L-60,-60 M-46,-60 L-58,-36" stroke="#00000044" stroke-width="1.6"/>' })));
    if (royal) out.push(J(p + 'aig', 40, -114, 0, [A(piece('M36,-112 C26,-150 6,-182 -24,-198 C-2,-176 16,-148 28,-110 Z', '#f1e6cb', { extra: '<path d="M32,-114 C20,-148 4,-172 -18,-190" fill="none" stroke="#b9a57c" stroke-width="1.4"/>' }))]));
    out.push(A(piece(turban, cl, { extra: `<path d="M-44,-120 C-10,-100 24,-96 50,-100 M-46,-104 C-10,-86 22,-84 50,-90 M-30,-140 C0,-118 30,-114 48,-116" fill="none" stroke="#00000033" stroke-width="2"/>` + (royal ? '<path d="M50,-92 C24,-98 -20,-96 -44,-82" fill="none" stroke="url(#goldV)" stroke-width="6"/>' : '') })));
    if (royal) out.push(A(piece('M34,-128 C40,-136 50,-132 50,-122 C50,-112 42,-104 40,-100 C36,-106 30,-118 34,-128 Z', 'url(#goldV)', { cw: 4, extra: '<circle cx="42" cy="-120" r="4" fill="#9c2a22"/>' })));
  } else if (h === 'crown') {
    out.push(A(hairCapPiece(hairC)));
    let pts = 'M-34,-96 L-30,-140 L-16,-118 L-4,-150 L10,-120 L24,-148 L32,-118 L46,-136 L46,-92 C20,-100 -10,-100 -34,-96 Z';
    out.push(A(piece(pts, 'url(#goldV)', { cw: 5, extra: '<path d="M-34,-106 C-8,-112 22,-112 46,-104" stroke="#8a5f1f" stroke-width="2.4" fill="none"/><circle cx="-4" cy="-150" r="5" fill="#f3cd7a" stroke="#3b2608" stroke-width="1.2"/><circle cx="24" cy="-148" r="5" fill="#f3cd7a" stroke="#3b2608" stroke-width="1.2"/><circle cx="6" cy="-104" r="6" fill="#9c2a22" stroke="#3b2608" stroke-width="1.4"/><circle cx="-20" cy="-102" r="4" fill="#2c6a5a" stroke="#3b2608" stroke-width="1.2"/><circle cx="30" cy="-103" r="4" fill="#2c6a5a" stroke="#3b2608" stroke-width="1.2"/>' })));
  } else if (h === 'veil') {
    const c = CLOTH[o.veilColor || o.color] || CLOTH.terracotta, col = o.veilColor === 'white' ? '#e8dcc0' : shade(c[0], .12);
    out.push(A(piece('M44,-88 C46,-112 30,-130 4,-132 C-24,-134 -42,-116 -44,-90 C-46,-70 -42,-56 -36,-44 C-30,-60 -26,-74 -16,-84 C0,-92 22,-92 44,-88 Z', col, { trim: C.gold, tw: 5, dots: C.goldL })));
    if (o.tiara) out.push(A(piece('M-14,-92 L-6,-112 L4,-96 L14,-116 L24,-96 L34,-110 L40,-90 C20,-94 0,-95 -14,-92 Z', 'url(#goldV)', { cw: 4, extra: '<circle cx="14" cy="-100" r="4" fill="#9c2a22"/>' })));
  } else if (h === 'cap') {
    out.push(A(hairCapPiece(hairC)));
    out.push(A(piece('M44,-92 C44,-118 26,-134 2,-134 C-22,-134 -38,-118 -40,-94 C-10,-100 18,-100 44,-92 Z', shade((CLOTH[o.color] || CLOTH.teal)[0], .1), { trim: C.gold, tw: 5, extra: '<path d="M-38,-100 C-8,-106 20,-106 44,-98" fill="none" stroke="url(#goldV)" stroke-width="4"/>' })));
  }
  return out;
}
function hairCapPiece(c) { return piece('M-26,-50 C-34,-80 -24,-108 2,-112 C24,-116 40,-104 42,-90 C30,-96 14,-96 4,-92 C-2,-84 -6,-70 -10,-56 C-14,-48 -20,-44 -26,-50 Z', c, { cw: 4, sh: false }); }

// ---------- held items (pivot at the hand: forearm-local (0,100)) ----------
function heldArt(kind, o, p = '') {
  if (kind === 'sword') return T(0, 100, [A(
    piece('M-4,-30 L4,-30 L4,0 L-4,0 Z', '#3a2416', { cw: 4, sh: false }) + piece('M-16,0 L16,0 L14,8 L-14,8 Z', 'url(#bronze)', { cw: 4 }) +
    piece('M-6,8 C-12,50 -10,100 0,150 C10,100 12,50 6,8 Z', 'url(#steel)', { cw: 4, extra: '<path d="M0,12 V138" stroke="#8d8676" stroke-width="1.6"/>' }) +
    `<circle cx="0" cy="-32" r="6" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.2"/>`)]);
  if (kind === 'spear') return T(0, 100, [A(
    piece('M-4.5,-330 L4.5,-330 L4.5,200 L-4.5,200 Z', '#5a3a20', { cw: 4, extra: '<path d="M-4,-320 H4 M-4,-300 H4" stroke="#d8a443" stroke-width="3"/>' }) +
    piece('M0,-430 C14,-400 16,-360 8,-330 L-8,-330 C-16,-360 -14,-400 0,-430 Z', 'url(#steel)', { cw: 4, extra: '<path d="M0,-424 V-334" stroke="#8d8676" stroke-width="1.6"/>' }) +
    piece('M-10,-334 L10,-334 L8,-318 L-8,-318 Z', 'url(#bronze)', { cw: 4 }) +
    `<path d="M2,-318 C18,-300 22,-280 14,-262 M-2,-318 C10,-296 10,-276 4,-262" stroke="${C.oxblood}" stroke-width="5" fill="none" stroke-linecap="round"/>`)], 1, 1);
  if (kind === 'bow') return T(0, 100, [A(
    `<path d="M-30,-250 C-34,-120 -34,120 -30,250" fill="none" stroke="#efe4c8" stroke-width="2.2" opacity=".9"/>` +
    piece('M-30,-252 C20,-200 34,-90 30,-10 L30,10 C34,90 20,200 -30,252 L-36,246 C10,190 22,90 20,10 L20,-10 C22,-90 10,-190 -36,-246 Z', '#6a4526', { cw: 4, extra: '<path d="M-26,-240 C16,-190 28,-90 25,-10 M25,10 C28,90 16,190 -26,240" fill="none" stroke="#3b2616" stroke-width="1.4"/><path d="M14,-150 l10,-4 M22,-110 l10,-3 M14,150 l10,4 M22,110 l10,3" stroke="#d8a443" stroke-width="3"/>' }) +
    piece('M16,-18 L34,-18 L34,18 L16,18 Z', '#7a2a22', { cw: 3, extra: '<path d="M16,-8 H34 M16,0 H34 M16,8 H34" stroke="#d8a443" stroke-width="1.6"/>' }))], .8, .8);
  if (kind === 'staff') return T(0, 100, [A(
    piece('M-5,-280 C-6,-120 -4,40 -5,190 L5,190 C6,40 4,-120 5,-280 Z', '#6a4526', { cw: 4, extra: '<path d="M0,-260 C-2,-100 2,60 0,180" stroke="#3b2616" stroke-width="1.4" fill="none"/>' }) +
    piece(ell(0, -290, 15, 15), 'url(#goldV)', { cw: 4, extra: '<circle cx="0" cy="-290" r="6" fill="#9c2a22"/>' }) +
    piece('M-8,-276 L8,-276 L6,-262 L-6,-262 Z', 'url(#goldV)', { cw: 3 }))]);
  if (kind === 'scroll') return T(0, 100, [A(
    piece('M-34,-8 L34,-8 L34,14 L-34,14 Z', '#e8dcc0', { cw: 5, extra: '<path d="M-30,0 H30 M-30,6 H22" stroke="#b9a57c" stroke-width="1.4"/>' }) +
    piece(ell(-36, 3, 7, 13), '#d9c9a0', { cw: 4, sh: false }) + piece(ell(36, 3, 7, 13), '#d9c9a0', { cw: 4, sh: false }) +
    `<path d="M-4,14 L-8,34 M4,14 L8,34" stroke="${C.oxblood}" stroke-width="4" stroke-linecap="round"/>`)], 1, 1);
  if (kind === 'lamp') return T(0, 100, [
    A(`<path d="M0,-6 L0,-40" stroke="#5a3a20" stroke-width="3"/>` + piece('M-30,-40 C-30,-60 30,-60 30,-40 C24,-30 -24,-30 -30,-40 Z', 'url(#goldV)', { cw: 5, extra: '<path d="M30,-46 L44,-54" stroke="#8a5f1f" stroke-width="5" stroke-linecap="round"/>' })),
    J(p + 'flame', 44, -58, 0, [A(piece('M38,-58 C34,-72 42,-84 46,-96 C52,-84 58,-72 52,-58 C48,-54 42,-54 38,-58 Z', 'url(#flameG)', { card: '#ffe3a0', cw: 4, sh: false, tex: false, ew: 1.4 }))]),
    K(p + 'glow', 46, -74, 40)]);
  return null;
}

// ---------- limbs ----------
function legTree(p, side, o, skin) {
  const back = side === 'b', cost = o.costume;
  const bare = cost === 'armor' || cost === 'dhoti';
  const legC = bare ? (back ? shade(skin, -.2) : skin) : (back ? '#cdbd97' : '#e4d6b3');
  const thighC = cost === 'dhoti' ? (back ? '#cdbd97' : '#e8dcc0') : legC;
  const shoe = cost === 'armor' || cost === 'dhoti' ? 'sandal' : cost === 'robe' || cost === 'dress' ? 'jutti' : 'boot';
  const footD = shoe === 'jutti' ? 'M-12,102 C-14,116 -8,124 2,124 L40,124 C50,124 54,114 48,104 C46,112 42,114 36,112 L12,102 Z'
    : 'M-12,98 C-14,114 -10,124 0,126 L34,126 C42,126 42,117 35,113 L12,102 Z';
  const footC = shoe === 'jutti' ? (back ? '#4a1611' : C.oxblood) : (back ? '#24160d' : '#3a2416');
  let shin = piece(cap(104, 27, 20), legC, bare ? {} : { extra: '<path d="M-12,40 H12 M-11,56 H11 M-11,72 H11" stroke="#b9a57c" stroke-width="1.6"/>' });
  shin += piece(footD, footC, { cw: 5, ...(shoe === 'jutti' ? { trim: C.gold, tw: 5 } : {}) });
  if (cost === 'armor') shin += piece('M-15,8 C-17,40 -14,78 -11,100 L11,100 C14,78 17,40 15,8 C8,4 -8,4 -15,8 Z', 'url(#bronze)', { cw: 5, extra: '<path d="M-9,22 H9 M-8,60 H8" stroke="#6b4512" stroke-width="2"/>' });
  if (cost === 'dhoti') shin += piece('M-14,88 L14,88 L14,96 L-14,96 Z', 'url(#goldV)', { cw: 3, sh: false });
  if (shoe === 'boot') shin += piece('M-14,62 L14,62 L13,104 L-13,104 Z', footC, { cw: 4, extra: '<path d="M-13,74 H13" stroke="#c98f3a" stroke-width="2"/>' });
  return J(p + side + 'th', 0, 0, 0, [
    A(piece(cap(112, 34, 28), thighC)),
    J(p + side + 'sh', 0, 106, 0, [T(0, 106, [A(shin)]), A(pin(0, 106, 8))]),
    A(pin(0, 0, 9))]);
}
function armTree(p, side, o, skin) {
  const front = side === 'f', sk = front ? skin : shade(skin, -.2);
  const cl = CLOTH[o.color] || CLOTH.indigo, fab = fabric(o.pattern === 'plain' ? 'plain' : o.pattern, o.color);
  const sleeveFill = o.costume === 'armor' ? (front ? C.oxblood : C.oxbloodD) : fab;
  const dhoti = o.costume === 'dhoti', longSleeve = o.costume !== 'armor' && !dhoti;
  const upper = longSleeve ? piece(cap(100, 32, 27), sleeveFill)
    : dhoti ? piece(cap(100, 30, 25), sk) + piece('M-16,40 L16,40 L15,50 L-15,50 Z', 'url(#goldV)', { cw: 3, sh: false })
    : piece(cap(100, 30, 25), sk) + piece('M-18,-4 A18,18 0 0 1 18,-4 L17,40 C6,46 -6,46 -17,40 Z', sleeveFill, { cw: 5, trim: C.gold, tw: 5 });
  let fore = longSleeve ? piece(cap(88, 26, 22), sleeveFill) + piece('M-14,70 L14,70 L13,88 L-13,88 Z', 'url(#goldV)', { cw: 4 })
    : dhoti ? piece(cap(90, 24, 19), sk) + piece('M-12,74 L12,74 L11,82 L-11,82 Z', 'url(#goldV)', { cw: 3, sh: false }) + piece('M-12,64 L12,64 L11,70 L-11,70 Z', 'url(#goldV)', { cw: 3, sh: false })
    : piece(cap(90, 24, 19), sk) + piece('M-13,50 L13,50 L11,84 L-11,84 Z', '#4a2c18', { cw: 5, extra: '<path d="M-12,60 H12 M-12,72 H12" stroke="#c98f3a" stroke-width="2"/>' });
  const held = front && o.held && o.held !== 'none' ? heldArt(o.held, o, p) : null;
  return J(p + side + 'ua', 0, 0, 0, [
    A(upper),
    J(p + side + 'fa', 0, 96, 0, [T(0, 96, [
      A(fore),
      held ? J(p + 'held', 0, 100, 0, [held]) : null,
      A(handArt(sk, 0, 92)),
      front ? K(p + 'hand', 0, 104, 20) : null]),
    A(pin(0, 96, 8))]),
    A(pin(0, 0, 9))]);
}

// ---------- garments ----------
function torsoArt(o) {
  const cl = CLOTH[o.color] || CLOTH.indigo, fab = fabric(o.pattern === 'plain' ? 'plain' : o.pattern, o.color);
  if (o.costume === 'armor') {
    const torso = 'M-36,6 C-44,-40 -50,-100 -42,-140 C-38,-160 -20,-172 2,-172 C24,-171 40,-158 46,-132 C52,-100 46,-52 38,6 Z';
    return piece(torso, 'url(#pLinen)', { trim: C.gold, tw: 6, extra:
      piece('M-38,-64 C-12,-56 18,-56 44,-66 L40,-12 C14,-6 -14,-6 -38,-10 Z', 'url(#pScaleGold)', { card: false, sh: false, ew: 1.6 }) +
      piece('M-40,-16 C-12,-8 16,-8 42,-18 L41,-4 C14,4 -14,4 -40,-2 Z', cl[0], { card: false, sh: false, ew: 1.6 }) +
      `<path d="${star(12, -108, 15, 6, 8)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.4"/>` +
      piece('M-42,-148 C-22,-168 20,-170 42,-150 L38,-128 C16,-140 -16,-140 -40,-128 Z', 'url(#pLinen)', { card: false, sh: false, trim: C.gold, tw: 4 }) });
  }
  if (o.costume === 'dhoti') {
    const sk = skinColor(o.skin), sc = (CLOTH[o.sashColor || 'oxblood'] || CLOTH.oxblood);
    const torso = 'M-38,8 C-46,-40 -50,-110 -42,-150 C-36,-170 -16,-180 4,-180 C26,-179 42,-166 48,-140 C54,-104 48,-52 40,8 Z';
    return piece(torso, sk, { extra: '<path d="M30,-118 C22,-104 10,-100 -2,-104 M28,-70 C30,-60 28,-52 24,-46" fill="none" stroke="#00000040" stroke-width="2"/><circle cx="26" cy="-30" r="2.4" fill="#00000044"/>' }) +
      piece('M-40,-160 C-20,-172 0,-170 14,-160 C30,-120 40,-70 46,-24 L30,-14 C22,-62 6,-112 -18,-146 C-26,-150 -34,-152 -40,-160 Z', sc[0], { trim: C.gold, tw: 4, dots: '#f0d48e', extra: '<path d="M-10,-156 C10,-120 24,-74 36,-22" fill="none" stroke="#00000040" stroke-width="1.8"/>' }) +
      piece('M-30,-164 C-10,-140 22,-140 42,-160 L44,-150 C22,-128 -10,-128 -32,-152 Z', 'url(#goldV)', { cw: 4, extra: '<circle cx="8" cy="-138" r="5" fill="#9c2a22" stroke="#3b2608" stroke-width="1.2"/>' });
  }
  const F = o.female || o.costume === 'dress';
  const torso = F ? 'M-32,8 C-40,-40 -44,-104 -38,-142 C-34,-162 -18,-172 2,-172 C22,-171 36,-160 40,-136 C44,-110 38,-60 32,8 Z'
    : 'M-40,8 C-48,-40 -52,-110 -44,-150 C-38,-170 -18,-182 4,-182 C28,-181 44,-168 50,-140 C56,-104 50,-52 42,8 Z';
  let extra = '';
  if (o.costume === 'robe') extra = '<path d="M-8,-176 C12,-150 30,-120 48,-96" fill="none" stroke="url(#goldV)" stroke-width="5"/><circle cx="20" cy="-136" r="3" fill="#e8dcc0"/><circle cx="34" cy="-116" r="3" fill="#e8dcc0"/>' +
    (o.type === 'king' || o.royal ? '<path d="M-26,-170 C-10,-136 22,-134 40,-160" fill="none" stroke="#f1e6cb" stroke-width="4" stroke-dasharray="0.1 7" stroke-linecap="round"/><path d="M-30,-168 C-14,-124 26,-122 44,-156" fill="none" stroke="#f1e6cb" stroke-width="4" stroke-dasharray="0.1 7" stroke-linecap="round"/><path d="M8,-128 l6,8 -6,8 -6,-8 Z" fill="#9c2a22" stroke="#f3cd7a" stroke-width="2"/>' : '');
  else if (o.costume === 'tunic') extra = '<path d="M-2,-180 L6,-140" stroke="#00000055" stroke-width="2"/><circle cx="7" cy="-150" r="2.6" fill="#e8dcc0"/><circle cx="8" cy="-138" r="2.6" fill="#e8dcc0"/>';
  else if (F) extra = '<path d="M-30,-150 C-8,-132 20,-132 38,-150" fill="none" stroke="url(#goldV)" stroke-width="6"/><circle cx="4" cy="-134" r="5" fill="#9c2a22" stroke="#f3cd7a" stroke-width="1.6"/>';
  let s = piece(torso, fab, { extra });
  if (o.shawl) s += piece('M-46,-150 C-20,-176 30,-170 50,-140 C40,-110 20,-80 -8,-60 C-30,-80 -44,-110 -46,-150 Z', '#d9c9a0', { trim: '#8a3127', tw: 5, extra: '<path d="M-30,-140 C-10,-120 10,-100 30,-130" fill="none" stroke="#00000033" stroke-width="1.6"/>' });
  return s;
}
function lowerArt(o) {
  const cl = CLOTH[o.color] || CLOTH.indigo, fab = fabric(o.pattern === 'plain' ? 'plain' : o.pattern, o.color);
  if (o.costume === 'armor') {
    let s = piece('M-44,-8 L46,-8 L50,46 C20,54 -22,54 -48,46 Z', cl[0], { trim: C.gold, tw: 5, shs: .6 });
    for (let i = 0; i < 7; i++) { const x = -43 + i * 12.6; s += piece(`M${r1(x)},-8 L${r1(x + 12)},-8 L${r1(x + 12)},30 Q${r1(x + 6)},38 ${r1(x)},30 Z`, 'url(#pLinen)', { cw: 3, shs: .4, sho: .3, extra: `<path d="M${r1(x)},25 H${r1(x + 12)}" stroke="${C.gold}" stroke-width="3"/>` }); }
    return s;
  }
  if (o.costume === 'dhoti') {
    const bd = (CLOTH[o.border || 'oxblood'] || CLOTH.oxblood)[0];
    return piece('M-44,-6 C-52,40 -58,96 -60,150 C-36,160 -8,156 4,146 C14,158 44,160 64,150 C60,96 54,40 46,-6 Z', 'url(#pLinen)', { card: '#efe6cf', extra:
      `<path d="M-58,138 C-36,148 -8,144 4,134 C14,146 44,148 62,138" fill="none" stroke="${bd}" stroke-width="9"/><path d="M-58,138 C-36,148 -8,144 4,134 C14,146 44,148 62,138" fill="none" stroke="${C.gold}" stroke-width="2" stroke-dasharray="0.1 7" stroke-linecap="round"/>` +
      '<path d="M8,0 C10,40 6,90 4,140 M16,0 C20,40 18,90 16,146 M24,0 C30,40 30,90 28,148" fill="none" stroke="#00000035" stroke-width="2"/><path d="M-34,10 C-20,30 -4,40 8,40" fill="none" stroke="#00000030" stroke-width="2"/>' });
  }
  if (o.costume === 'robe') return piece('M-46,-2 C-62,60 -84,140 -102,206 C-40,216 40,216 104,206 C86,140 64,60 48,-2 Z', fab, { trim: C.gold, tw: 12, dots: o.type === 'king' || o.royal ? C.oxblood : C.goldL, extra: `<path d="M-10,0 C-14,60 -20,140 -24,208" fill="none" stroke="${cl[2]}" stroke-width="2"/>` });
  if (o.costume === 'dress') return piece('M-36,-4 C-56,70 -86,160 -98,226 C-40,236 40,236 100,226 C84,160 60,70 40,-4 Z', fab, { trim: C.gold, tw: 14, dots: C.goldL, extra: `<path d="M-6,0 C-10,80 -14,160 -18,228 M18,0 C22,80 30,160 38,228" fill="none" stroke="${cl[2]}" stroke-width="2" opacity=".7"/>` });
  // tunic: knee length
  return piece('M-42,-4 C-52,40 -62,90 -68,128 C-24,138 30,138 70,128 C62,90 54,40 44,-4 Z', fab, { trim: C.gold, tw: 7, extra: `<path d="M2,0 L4,132" stroke="${cl[2]}" stroke-width="2"/>` });
}
function beltArt(o) {
  if (o.costume === 'dhoti') { const sc = (CLOTH[o.sashColor || 'oxblood'] || CLOTH.oxblood); return piece('M-44,-14 C-14,-6 18,-6 46,-14 L46,6 C18,14 -14,14 -44,6 Z', sc[0], { cw: 5, trim: C.gold, tw: 3, extra: '' }) + piece('M30,0 L42,0 L48,52 L36,58 L28,50 Z', sc[0], { cw: 4, trim: C.gold, tw: 3 }); }
  let s = piece('M-44,-14 C-14,-6 18,-6 46,-14 L46,8 C18,16 -14,16 -44,8 Z', 'url(#goldV)', { cw: 5, extra: '<path d="M-44,-3 C-14,5 18,5 46,-3" stroke="#7a2a22" stroke-width="3" fill="none"/>' });
  if (o.sash) s += piece('M18,4 L36,4 L42,112 L30,122 L16,112 Z', 'url(#goldV)', { cw: 5, extra: '<path d="M17,90 L41,90 M17,98 L41,98" stroke="#7a2a22" stroke-width="3"/>' });
  return s;
}
function cloakArt(o) {
  const c = CLOTH[o.cloakColor || 'oxblood'] || CLOTH.oxblood;
  return piece('M-18,-164 C-52,-162 -80,-132 -98,-82 C-114,-36 -130,12 -156,44 C-124,54 -88,44 -62,26 C-44,-10 -34,-62 -30,-102 C-28,-132 -22,-152 -18,-164 Z', c[0], { trim: C.gold, tw: 7, dots: '#f0d48e', extra: '<path d="M-40,-120 C-60,-80 -80,-20 -110,30 M-34,-70 C-44,-30 -60,10 -80,36" fill="none" stroke="#00000055" stroke-width="2.2" opacity=".7"/>' });
}

// ---------- the whole person ----------
// returns a node list in the person's own frame (hip at 0,0). p = joint-name prefix.
function buildPerson(p, opts) {
  const o = opts, skin = skinColor(o.skin), hs = o.headScale || 1;
  const long = o.costume === 'robe' || o.costume === 'dress';
  const head = T(8, -168, [J(p + 'head', 0, 0, 0, headTree(p, o))], 1.16 * hs);
  const kids = [
    T(-8, 0, [legTree(p, 'b', o, skin)]),
    J(p + 'torso', 0, 0, 0, [T(-14, -144, [armTree(p, 'b', o, skin)])]),
    o.cloak ? J(p + 'torso', 0, 0, 0, [J(p + 'cloak', -24, -156, 0, [A(cloakArt(o))])]) : null,
  ];
  const skirt = J(p + 'skirt', 0, 0, 0, [A(lowerArt(o))]);
  if (!long) kids.push(J(p + 'torso', 0, 0, 0, [A(torsoArt(o))]), T(6, 2, [legTree(p, 'f', o, skin)]), skirt);
  else kids.push(T(6, 2, [legTree(p, 'f', o, skin)]), skirt, J(p + 'torso', 0, 0, 0, [A(torsoArt(o))]));
  kids.push(J(p + 'torso', 0, 0, 0, [
    o.costume === 'armor' ? null : A(beltArt(o)),
    head,
    T(10, -142, [armTree(p, 'f', o, skin)])]));
  return { back: kids.slice(0, 2), main: kids.slice(2) }; // back = far leg + far arm (go behind a mount)
}
// rest pose for a standing person (absolute joint angles)
function personRest(p, o, mode = 'stand') {
  const P = {};
  if (mode === 'ride') Object.assign(P, { bth: -64, bsh: 70, fth: -60, fsh: 66, bua: 18, bfa: -40, fua: -24, ffa: -58 });
  else if (mode === 'sit') Object.assign(P, { bth: -84, bsh: 84, fth: -80, fsh: 80, bua: 20, bfa: -30, fua: -18, ffa: -60 });
  else Object.assign(P, { bth: 4, bsh: -2, fth: -6, fsh: 4, bua: 10, bfa: -14, fua: -10, ffa: -24 });
  P.torso = o.stoop || 0; P.head = o.old ? 4 : -2;
  if (o.held === 'spear') { if (mode === 'stand') { P.fua = -6; P.ffa = -36; } P.held = 42; }
  else if (o.held === 'bow') { if (mode === 'stand') { P.fua = -8; P.ffa = -34; } P.held = mode === 'stand' ? 54 : 70; }
  else if (o.held === 'staff') { P.fua = mode === 'stand' ? -4 : P.fua; P.ffa = mode === 'stand' ? -40 : P.ffa; P.held = 40; }
  else if (o.held === 'sword') P.held = mode === 'ride' ? -100 : -60;
  else if (o.held === 'scroll') { P.ffa = -70; P.held = 70; }
  else if (o.held === 'lamp') { P.fua = -20; P.ffa = -70; P.held = 90; }
  const out = {}; for (const k in P) out[p + k] = P[k]; return out;
}
