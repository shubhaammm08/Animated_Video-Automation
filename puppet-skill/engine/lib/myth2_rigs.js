// puppet-stage MYTHOLOGY PACK 2 (rigs): the FRONT-FACING darshan figure (symmetrical, frontal face, four arms on
// their own pins, halo, lotus pedestal), Shiva's seated meditation, Vishnu reclining, the SERPENT rigs (Sheshnag's
// coils + a 5 or 7 hood fan, Vasuki, Rahu) and the new animals (buffalo, bull, Nandi, mouse, crocodile, crow,
// Jatayu, Gajendra). Loads after lib/myth2.js. Wrappers fall through for every other pose and type.
//   opts.pose 'darshan'  (vishnu | shiva | krishna; any other type shows its profile) - never mirrored
//   opts.pose 'meditate' (shiva) seated in padmasana on a tiger skin, eyes half closed, trishul planted beside
//   opts.pose 'recline'  (vishnu) lying back on Sheshnag's coils, head end raised, chakra and shankh held up
'use strict';

// ---------- the frontal figure ----------
const F2 = {};
F2.eye = (half) => { // the viewer-right eye; the left one is its mirror. Long lotus eye, outer corner lifted
  const eye = 'M5,-77 C9,-83 19,-85 28,-81 C23,-75 13,-72 5,-77 Z';
  let s = `<path d="${eye}" fill="#f2e6c8" stroke="${EDGE}" stroke-width="1.4"/>`;
  if (half) s += '<circle cx="15" cy="-76" r="3.2" fill="#120c08"/><path d="M5,-77 C9,-83 19,-85 28,-81 C21,-78 12,-76 5,-77 Z" fill="#4a3a2e" opacity=".92"/><path d="M5,-77 C12,-75 21,-77 28,-81" stroke="#120c08" stroke-width="2.4" fill="none" stroke-linecap="round"/>';
  else s += '<circle cx="16" cy="-78.5" r="3.6" fill="#120c08"/><circle cx="17" cy="-80" r="1" fill="#fff"/><path d="M5,-77 C9,-83 19,-85 28,-81" stroke="#120c08" stroke-width="2.4" fill="none" stroke-linecap="round"/>';
  return s + '<path d="M28,-81 L35,-85" stroke="#120c08" stroke-width="2" stroke-linecap="round"/><path d="M4,-90 C12,-97 24,-97 32,-91" stroke="#120c08" stroke-width="2.6" fill="none" stroke-linecap="round"/>';
};
F2.face = (o, skin) => {
  const half = o.pose === 'meditate', hair = o.hair || '#1c1410', mir = s => `<g transform="scale(-1,1)">${s}</g>`;
  let s = '';
  s += piece('M-15,4 L-14,-30 L14,-30 L15,4 Z', skin, { cw: 5 });
  for (const sg of [-1, 1]) s += `<g transform="scale(${sg},1)">` + piece('M36,-88 C48,-92 52,-76 48,-64 C46,-58 40,-56 36,-60 Z', shade(skin, -.08), { cw: 4, sh: false }) + '</g>';
  s += piece('M0,-26 C22,-26 38,-44 40,-72 C42,-102 28,-124 0,-126 C-28,-124 -42,-102 -40,-72 C-38,-44 -22,-26 0,-26 Z', skin, { extra:
    F2.eye(half) + mir(F2.eye(half)) + '<path d="M-1,-84 C-2,-72 -5,-62 -7,-56 C-4,-51 4,-51 7,-56" stroke="#3a2418" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="-4" cy="-54" r="1.2" fill="#3a2418"/><circle cx="4" cy="-54" r="1.2" fill="#3a2418"/>' +
    '<path d="M-11,-42 C-6,-46 -2,-44 0,-42 C2,-44 6,-46 11,-42 C6,-37 -6,-37 -11,-42 Z" fill="#9c3a2e" stroke="#5a1a14" stroke-width="1"/><path d="M-11,-42 C-4,-40 4,-40 11,-42" stroke="#5a1a14" stroke-width="1.2" fill="none"/>' +
    '<path d="M-24,-34 C-12,-28 12,-28 24,-34" stroke="#00000022" stroke-width="2" fill="none"/>' });
  // forehead marks
  if (o.tripundra) s += '<path d="M-20,-106 H20 M-21,-101 H21 M-20,-96 H20" stroke="#efeae0" stroke-width="2.4" stroke-linecap="round"/>' + (o.thirdEye ? '<path d="M0,-116 C-4,-110 -4,-102 0,-97 C4,-102 4,-110 0,-116 Z" fill="#f2e6c8" stroke="#120c08" stroke-width="1.4"/><ellipse cx="0" cy="-106" rx="1.8" ry="3" fill="#120c08"/>' : '');
  else if (o.tilak === 'u') s += '<path d="M-6,-114 C-6,-102 -3,-98 0,-98 C3,-98 6,-102 6,-114" stroke="#f1e6cb" stroke-width="2.8" fill="none" stroke-linecap="round"/><path d="M0,-115 V-100" stroke="#c0261e" stroke-width="3" stroke-linecap="round"/>';
  // hair framing the face (a centre parting)
  s += piece('M-40,-76 C-44,-108 -26,-130 0,-132 C26,-130 44,-108 40,-76 C36,-96 22,-114 0,-118 C-22,-114 -36,-96 -40,-76 Z', hair, { cw: 4, sh: false });
  // ear ornaments
  for (const sg of [-1, 1]) s += `<g transform="scale(${sg},1)"><circle cx="46" cy="-56" r="7" fill="none" stroke="url(#goldV)" stroke-width="4"/><path d="M42,-50 L46,-36 L50,-50 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/><circle cx="46" cy="-34" r="2.6" fill="#9c2a22"/></g>`;
  return s;
};
F2.crown = (o, p) => { // headdress drawn over the hair
  if (o.type === 'shiva') { // jata bun with a rudraksha band and the crescent on his right (viewer left)
    let s = piece('M-30,-118 C-42,-150 -36,-196 -18,-226 C-10,-240 10,-240 18,-226 C36,-196 42,-150 30,-118 C10,-126 -10,-126 -30,-118 Z', o.hair || '#33241a', { cw: 4, extra:
      '<path d="M-26,-140 C-10,-148 10,-148 28,-140 M-28,-164 C-10,-172 10,-172 30,-164 M-22,-188 C-8,-196 8,-196 24,-188 M-12,-212 C-4,-218 4,-218 12,-212 M-20,-128 C-28,-160 -22,-196 -8,-228 M18,-128 C26,-160 22,-196 8,-228" stroke="#5a4636" stroke-width="2" fill="none"/>' });
    s += '<path d="M-30,-126 C-10,-136 10,-136 30,-126" stroke="#5a2a1a" stroke-width="7" fill="none" stroke-dasharray="0.1 9" stroke-linecap="round"/>';
    s += piece('M-26,-200 C-48,-196 -58,-172 -52,-150 C-48,-166 -40,-176 -28,-180 C-32,-186 -32,-194 -26,-200 Z', '#f4efdc', { cw: 3, card: '#fffbe8' });
    return [A(s), J(p + 'ganga', 6, -232, 0, [A(piece('M2,-232 C8,-266 34,-286 64,-282 C88,-278 100,-258 102,-236 C94,-250 82,-258 66,-260 C80,-246 86,-228 84,-212 C76,-232 62,-246 42,-250 C26,-252 12,-246 -2,-226 Z', '#a9d0e6', { cw: 4, card: '#e6f4fb', extra: '<path d="M6,-238 C18,-262 40,-274 64,-270" stroke="#fff" stroke-width="2" fill="none" opacity=".8"/>' }) +
      [[96, -222, 4], [86, -206, 3], [102, -208, 3]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#dff1fa" stroke="#3b5a6a" stroke-width="1"/>`).join(''))])];
  }
  if (o.type === 'krishna') { // low crown and a peacock feather standing on his right (viewer left)
    const vane = piece('M0,0 C-10,-14 -14,-34 -12,-52 C-10,-64 -4,-72 0,-74 C4,-72 10,-64 12,-52 C14,-34 10,-14 0,0 Z', '#3f7a4a', { cw: 3, card: '#d8e8c0', extra:
      '<path d="M0,-2 L0,-70" stroke="#d8c898" stroke-width="2"/><path d="M0,-18 l-9,-6 M0,-18 l9,-6 M0,-32 l-10,-6 M0,-32 l10,-6 M0,-46 l-9,-6 M0,-46 l9,-6" stroke="#8ab86a" stroke-width="1.6"/>' }) +
      piece(ell(0, -84, 15, 21), '#2f7a5a', { cw: 3, extra: '<ellipse cx="0" cy="-83" rx="10" ry="14.5" fill="#c9a43a"/><ellipse cx="0" cy="-82" rx="6.6" ry="9.6" fill="#1f5aa8"/><ellipse cx="0" cy="-81" rx="3.2" ry="4.8" fill="#0c1c3a"/>' });
    return [A(`<g transform="translate(-22,-136) rotate(-16) scale(1.1)">${vane}</g>` + // one feather tucked into the crown on his right, leaning out
      piece('M-44,-112 L-40,-140 L-26,-126 L-14,-150 L0,-130 L14,-150 L26,-126 L40,-140 L44,-112 C20,-122 -20,-122 -44,-112 Z', GOLD, { cw: 4, extra: '<path d="M-42,-118 C-14,-128 14,-128 42,-118" stroke="#8a5f1f" stroke-width="2.4" fill="none"/><circle cx="0" cy="-132" r="5" fill="#9c2a22" stroke="#3b2608" stroke-width="1"/><circle cx="-26" cy="-130" r="3" fill="#2c6a5a"/><circle cx="26" cy="-130" r="3" fill="#2c6a5a"/>' }))];
  }
  // Vishnu: a tall kirita mukut, four tiers with lotus-petal edges, jewels, a finial and makara fans at the sides
  let s = '';
  for (const sg of [-1, 1]) s += `<g transform="scale(${sg},1)">` + piece('M40,-112 C62,-118 76,-140 70,-168 C62,-152 54,-146 42,-146 Z', GOLD, { cw: 4, extra: '<circle cx="58" cy="-140" r="4" fill="#9c2a22" stroke="#3b2608" stroke-width="1"/>' }) + '</g>';
  const tiers = 4, base = -132, top = -300, th = (base - top) * .8 / tiers;
  for (let i = 0; i < tiers; i++) {
    const ya = base - i * th, yb = ya - th, wa = 42 - i * 7, wb = 42 - (i + 1) * 7;
    let d = `M${-wa},${r1(ya)} L${-wb},${r1(yb)}`; const n = 4;
    for (let j = 0; j < n; j++) { const x0 = -wb + j * 2 * wb / n, x1 = x0 + 2 * wb / n; d += ` Q${r1((x0 + x1) / 2)},${r1(yb - th * .55)} ${r1(x1)},${r1(yb)}`; }
    d += ` L${wa},${r1(ya)} Z`;
    s += piece(d, GOLD, { cw: 4, extra: `<circle cx="0" cy="${r1(ya - th * .45)}" r="${r1(6 - i * .7)}" fill="${i % 2 ? '#2c6a5a' : '#9c2a22'}" stroke="#3b2608" stroke-width="1.2"/><circle cx="-${r1(wa * .55)}" cy="${r1(ya - th * .4)}" r="2.6" fill="#f3e6c0"/><circle cx="${r1(wa * .55)}" cy="${r1(ya - th * .4)}" r="2.6" fill="#f3e6c0"/><path d="M${-wa + 3},${r1(ya - 3)} L${wa - 3},${r1(ya - 3)}" stroke="#8a5f1f" stroke-width="2"/>` });
  }
  const ys = base - tiers * th;
  s += piece(`M-12,${r1(ys + 2)} C-14,${r1(ys - 24)} -6,${r1(top + 14)} 0,${top} C6,${r1(top + 14)} 14,${r1(ys - 24)} 12,${r1(ys + 2)} Z`, GOLD, { cw: 4 }) + `<circle cx="0" cy="${top - 6}" r="7" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/>`;
  s += piece('M-46,-112 C-20,-124 20,-124 46,-112 L46,-132 C20,-144 -20,-144 -46,-132 Z', GOLD, { cw: 4, extra: [-30, -15, 0, 15, 30].map((x, i) => `<circle cx="${x}" cy="-126" r="${i === 2 ? 6 : 3.6}" fill="${i === 2 ? '#9c2a22' : '#f3e6c0'}" stroke="#3b2608" stroke-width="1"/>`).join('') });
  return [A(s)];
};
F2.torso = (o, skin) => {
  const d = 'M-44,-6 C-48,-50 -56,-100 -68,-138 C-72,-156 -58,-170 -30,-174 L30,-174 C58,-170 72,-156 68,-138 C56,-100 48,-50 44,-6 Z';
  let s = piece(d, skin, { extra: '<path d="M-40,-118 C-24,-104 -8,-106 -2,-116 M40,-118 C24,-104 8,-106 2,-116" stroke="#00000026" stroke-width="2" fill="none"/><circle cx="0" cy="-44" r="3" fill="#00000040"/>' });
  if (o.type === 'shiva') { // rudraksha mala and the cobra around his neck, its hood raised at his left shoulder
    s += '<path d="M-30,-168 C-22,-120 -8,-92 0,-88 C8,-92 22,-120 30,-168" fill="none" stroke="#6a3a1e" stroke-width="6" stroke-dasharray="0.1 8" stroke-linecap="round"/>';
    s += '<path d="M-34,-170 C-20,-150 20,-150 34,-170" stroke="#2a3a28" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M-34,-170 C-20,-150 20,-150 34,-170" stroke="#5d7a4a" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M-34,-170 C-20,-150 20,-150 34,-170" stroke="#d9c58a" stroke-width="3" fill="none" stroke-dasharray="4 6"/>' +
      piece('M34,-170 C46,-186 50,-200 50,-212 C38,-214 32,-228 38,-240 C46,-250 62,-250 68,-238 C74,-226 68,-214 58,-212 C58,-196 52,-182 42,-164 Z', '#5d7a4a', { cw: 4, extra: '<circle cx="53" cy="-236" r="2.4" fill="#e9c84a"/><circle cx="63" cy="-236" r="2.4" fill="#e9c84a"/><path d="M46,-226 C52,-222 58,-222 62,-226" stroke="#d9c58a" stroke-width="2" fill="none"/>' });
  } else {
    s += piece('M-40,-168 C-20,-138 20,-138 40,-168 L44,-158 C20,-124 -20,-124 -44,-158 Z', GOLD, { cw: 4, extra: '<circle cx="0" cy="-136" r="7" fill="#9c2a22" stroke="#3b2608" stroke-width="1.4"/><circle cx="-18" cy="-146" r="3" fill="#2c6a5a"/><circle cx="18" cy="-146" r="3" fill="#2c6a5a"/>' }) +
      '<path d="M-24,-150 C-16,-110 -4,-90 0,-86 C4,-90 16,-110 24,-150" fill="none" stroke="#f0d48e" stroke-width="3.4" stroke-dasharray="0.1 6.5" stroke-linecap="round"/><path d="M-5,-88 L5,-88 L0,-76 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>';
    s += '<path d="M46,-164 C20,-110 -10,-60 -40,-10" stroke="#f1e6cb" stroke-width="2.2" fill="none" opacity=".9"/>';
  }
  s += piece('M-46,-16 C-16,-8 16,-8 46,-16 L46,2 C16,10 -16,10 -46,2 Z', GOLD, { cw: 4, extra: '<circle cx="0" cy="-3" r="6" fill="#2c6a5a" stroke="#3b2608" stroke-width="1.2"/>' });
  return s;
};
F2.garland = () => { // vanamala: from both shoulders down past the knees
  let s = '<path d="M-44,-160 C-52,-40 -40,80 0,140 C40,80 52,-40 44,-160" stroke="#3e5228" stroke-width="3" fill="none"/>';
  for (let i = 0; i <= 22; i++) { const t = i / 22, side = t < .5 ? -1 : 1, u = t < .5 ? t * 2 : (1 - t) * 2; const y = -160 + 300 * u, x = side * (44 + 8 * Math.sin(u * Math.PI)) * (1 - Math.pow(u, 3)); s += `<circle cx="${r1(x)}" cy="${r1(y)}" r="5.4" fill="${['#e0a030', '#c9647e', '#f3ead2'][i % 3]}" stroke="#3b2608" stroke-width="1"/>`; }
  return s;
};
F2.lower = (o, skin) => { // standing: pitambar dhoti with a pleated front panel; Shiva: tiger skin to mid-thigh, bare shins
  let s = '';
  const legs = (y0) => { let l = ''; for (const sg of [-1, 1]) l += `<g transform="scale(${sg},1)">` + piece(`M12,${y0} L36,${y0} L34,196 L14,196 Z`, skin, { cw: 4 }) + piece('M12,194 L36,194 L34,201 L14,201 Z', GOLD, { cw: 3, sh: false }) +
    piece('M12,198 C8,204 10,210 18,210 L44,210 C52,210 54,202 46,198 Z', skin, { cw: 4, extra: '<path d="M22,206 V210 M30,206 V210 M38,206 V210" stroke="#3a2418" stroke-width="1"/>' }) + '</g>'; return l; };
  if (o.type === 'shiva') {
    s += legs(70);
    let st = ''; for (const [x, y, w] of [[-34, 20, 18], [-12, 46, 22], [14, 18, 20], [32, 60, 16], [-30, 84, 18], [6, 90, 18], [-4, 4, 14]]) st += `<path d="M${x - w / 2},${y} C${x - w / 4},${y - 6} ${x + w / 4},${y + 6} ${x + w / 2},${y}" stroke="#1a120c" stroke-width="6" fill="none" stroke-linecap="round"/>`;
    s += piece('M-50,-6 C-56,30 -60,70 -62,110 L-48,100 L-36,116 L-22,104 L-8,118 L6,104 L20,118 L34,104 L48,116 L62,108 C60,70 56,30 50,-6 Z', '#c8782a', { extra: st });
    return s;
  }
  s += legs(150);
  const fab = fabric('plain', o.dhotiColor || 'pitambar'), bd = (CLOTH[o.border || 'oxblood'] || CLOTH.oxblood)[0];
  s += piece('M-50,-6 C-56,50 -60,120 -58,176 C-36,184 36,184 58,176 C60,120 56,50 50,-6 Z', fab, { card: '#efe6cf', extra:
    `<path d="M-58,168 C-30,176 30,176 58,168" stroke="${bd}" stroke-width="10" fill="none"/><path d="M-58,168 C-30,176 30,176 58,168" stroke="${C.gold}" stroke-width="2" fill="none" stroke-dasharray="0.1 7" stroke-linecap="round"/>` +
    '<path d="M-30,10 C-34,60 -36,120 -34,170 M30,10 C34,60 36,120 34,170" stroke="#00000030" stroke-width="2" fill="none"/>' });
  s += piece('M-14,2 C-16,60 -18,130 -22,194 L-12,186 L-4,196 L4,186 L12,196 L22,188 C18,130 16,60 14,2 Z', fab, { cw: 4, extra: `<path d="M-6,8 C-8,70 -9,130 -10,186 M0,8 V188 M6,8 C8,70 9,130 10,186" stroke="#00000035" stroke-width="2" fill="none"/><path d="M-22,190 L-12,182 L-4,192 L4,182 L12,192 L22,184" stroke="${bd}" stroke-width="5" fill="none"/>` });
  for (const sg of [-1, 1]) s += `<g transform="scale(${sg},1)">` + piece('M40,0 C48,30 50,70 46,110 L36,108 C40,70 38,32 32,2 Z', bd, { cw: 3, extra: '<circle cx="42" cy="112" r="5" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>' }) + '</g>';
  return s;
};
F2.pedestal = () => { // lotus pedestal: a flat top on two rows of petals, its base on the ground line (y 232)
  let s = '';
  for (let i = -4; i <= 4; i++) { const x = i * 24; s += piece(`M${x},232 C${x - 16},226 ${x - 16},212 ${x},206 C${x + 16},212 ${x + 16},226 ${x},232 Z`, i % 2 ? '#c9647e' : '#e08aa0', { cw: 3, ew: 1.6, sh: false, extra: `<path d="M${x},228 V210" stroke="#a8506a" stroke-width="1.2"/>` }); }
  s += piece('M-104,212 C-60,202 60,202 104,212 C60,222 -60,222 -104,212 Z', '#f0c0cc', { cw: 3, extra: '<path d="M-90,212 C-50,206 50,206 90,212" stroke="#c9647e" stroke-width="1.6" fill="none"/>' });
  return s;
};
F2.hand = (skin, open) => open
  ? piece('M-12,82 C-14,96 -12,108 -10,114 L10,114 C12,108 14,96 12,82 Z', skin, { cw: 4, shs: .6, extra: '<circle cx="0" cy="98" r="3.4" fill="#c0261e" opacity=".8"/>' }) +
    [-8, -3, 3, 8].map((x, i) => piece(`M${x - 2.6},110 L${x - 2.4},${126 + (i === 1 || i === 2 ? 4 : 0)} C${x - 2},${130 + (i === 1 || i === 2 ? 4 : 0)} ${x + 2},${130 + (i === 1 || i === 2 ? 4 : 0)} ${x + 2.4},${126 + (i === 1 || i === 2 ? 4 : 0)} L${x + 2.6},110 Z`, skin, { cw: 3, sh: false, ew: 1.4 })).join('') +
    piece('M12,90 C20,94 22,104 18,110 L12,104 Z', skin, { cw: 3, sh: false, ew: 1.4 })
  : handArt(skin, 0, 92);
F2.arm = (p, id, o, skin, item, open) => { // one arm on its own shoulder and elbow pins; item from heldArt, held upright by p+id+'held'
  const upper = piece(cap(92, 30, 24), skin) + piece('M-16,34 L16,34 L15,44 L-15,44 Z', GOLD, { cw: 3, sh: false, extra: '<circle cx="0" cy="39" r="3" fill="#9c2a22"/>' });
  const fore = piece(cap(86, 24, 19), skin) + piece('M-12,66 L12,66 L11,72 L-11,72 Z', GOLD, { cw: 3, sh: false }) + piece('M-12,75 L12,75 L11,81 L-11,81 Z', GOLD, { cw: 3, sh: false });
  return J(p + id + 'ua', 0, 0, 0, [A(upper), J(p + id + 'fa', 0, 88, 0, [T(0, 88, [A(fore), item ? J(p + id + 'held', 0, 100, 0, [heldArt(item, o, p + id + '.')]) : null, A(F2.hand(skin, open))]), A(pin(0, 88, 8))]), A(pin(0, 0, 9))]);
};
F2.halo = (cy, r) => [Lv((ctx, pose) => { const k = .85 + .15 * Math.sin((pose._t || 0) * 1.6); const g = ctx.createRadialGradient(0, cy, r * .2, 0, cy, r * 1.9); g.addColorStop(0, `rgba(255,224,150,${.34 * k})`); g.addColorStop(1, 'rgba(255,224,150,0)'); const op = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(-r * 2, cy - r * 2, r * 4, r * 4); ctx.globalCompositeOperation = op; }),
  A(piece(star(0, cy, r + 16, r + 2, 36), 'url(#flameG)', { cw: 3, card: '#ffe9a8', tex: false, ew: 1.6 }) + piece(ell(0, cy, r, r), GOLD, { cw: 4, extra: `<circle cx="0" cy="${cy}" r="${r - 10}" fill="#7a2a22" stroke="#3b2608" stroke-width="1.6"/><circle cx="0" cy="${cy}" r="${r - 18}" fill="none" stroke="url(#goldV)" stroke-width="2" stroke-dasharray="0.1 9" stroke-linecap="round"/>` }))];
// the arms each god shows from the front: [id, shoulder x, shoulder y, item, open palm]; R = his right (viewer left)
const FRONT_ARMS = {
  vishnu: { back: [['R2', -54, -146, 'chakra'], ['L2', 54, -146, 'shankh']], front: [['R', -64, -150, 'padma'], ['L', 64, -150, 'gada']] },
  shiva: { back: [], front: [['R', -64, -150, null, true], ['L', 64, -150, 'trishul']] },
  shiva_meditate: { back: [], front: [['R', -64, -150, null, true], ['L', 64, -150, null, true]] },
  krishna: { back: [], front: [['R', -64, -150, null], ['L', 64, -150, null]] },
};
const FRONT_REST = { // [ua, fa] in degrees (+ swings the arm toward the viewer's left)
  vishnu: { R: [16, 158], L: [-18, -14], R2: [128, 44], L2: [-128, -44] },
  shiva: { R: [14, 162], L: [-24, -6] },
  shiva_meditate: { R: [47, -80], L: [-47, 80] },
  krishna: { R: [68, 109], L: [73, 101] },
};
function frontKey(o) { return o.type === 'shiva' && o.pose === 'meditate' ? 'shiva_meditate' : FRONT_ARMS[o.type] ? o.type : null; }
function buildFront(p, o) {
  const skin = skinColor(o.skin), key = frontKey(o), arms = FRONT_ARMS[key], seat = o.pose === 'meditate' ? 150 : 0;
  const head = T(0, -168, [J(p + 'head', 0, -60, 0, [T(0, 0, [A(F2.face(o, skin)), ...F2.crown(o, p)])])], 1.16);
  const up = [];
  up.push(...F2.halo(-258, o.type === 'vishnu' ? 132 : 118));
  if (o.longHair) up.push(A(piece('M-40,-260 C-62,-230 -68,-180 -62,-120 L-40,-126 C-44,-170 -40,-220 -30,-250 Z', o.hair || '#1c1410', { cw: 4 }) + piece('M40,-260 C62,-230 68,-180 62,-120 L40,-126 C44,-170 40,-220 30,-250 Z', o.hair || '#1c1410', { cw: 4 })));
  for (const [id, x, y, item] of arms.back) up.push(T(x, y, [F2.arm(p, id, o, shade(skin, -.06), item)]));
  up.push(A(F2.torso(o, skin)));
  if (o.garland) up.push(A(F2.garland()));
  up.push(head);
  if (o.type === 'krishna') up.push(T(0, 0, [A(`<g transform="translate(14,-214) rotate(186)">${M2.flute()}</g>`)]));
  for (const [id, x, y, item, open] of arms.front) up.push(T(x, y, [F2.arm(p, id, o, skin, item, open)]));
  const kids = [];
  if (seat) { // padmasana on a tiger skin, the trishul planted at his left
    kids.push(A(piece('M-220,232 C-214,214 -190,200 -150,198 L150,198 C190,200 214,214 220,232 Z', '#c8782a', { extra: [-160, -100, -40, 20, 80, 140].map((x, i) => `<path d="M${x},${206 + (i % 2) * 8} C${x + 8},${214 + (i % 2) * 8} ${x + 18},${214 + (i % 2) * 8} ${x + 26},${206 + (i % 2) * 8}" stroke="#1a120c" stroke-width="5" fill="none"/>`).join('') })));
    kids.push(A(`<g transform="translate(212,70)">${M2.trishul()}</g>`));
    kids.push(T(0, seat, [J(p + 'torso', 0, 0, 0, up)]));
    kids.push(A(piece('M-150,206 C-130,160 -50,146 0,156 C50,146 130,160 150,206 C120,222 -120,222 -150,206 Z', '#c8782a', { extra: '<path d="M-110,178 C-100,172 -90,172 -80,178 M-30,170 C-20,164 -10,164 0,170 M60,176 C70,170 80,170 90,176 M110,190 C116,186 122,186 128,190" stroke="#1a120c" stroke-width="5" fill="none"/>' }) +
      piece(ell(-46, 170, 22, 12), shade(skin, .1), { cw: 3, extra: '<path d="M-60,168 C-50,164 -40,164 -30,168" stroke="#c0261e" stroke-width="2" fill="none"/>' }) + piece(ell(46, 170, 22, 12), shade(skin, .1), { cw: 3, extra: '<path d="M30,168 C40,164 50,164 60,168" stroke="#c0261e" stroke-width="2" fill="none"/>' })));
  } else {
    kids.push(A(F2.pedestal()));
    kids.push(T(0, -4, [A(F2.lower(o, skin))]));
    kids.push(J(p + 'torso', 0, 0, 0, up));
  }
  kids.push(K(p + 'face', 0, -258 + seat, 90));
  return { back: [], main: kids };
}
function frontRest(p, o) {
  const R = FRONT_REST[frontKey(o)] || {}, P = { [p + 'torso']: 0, [p + 'head']: 0 };
  for (const id in R) { const [ua, fa] = R[id]; P[p + id + 'ua'] = ua; P[p + id + 'fa'] = fa; P[p + id + 'held'] = -(ua + fa); }
  return P;
}
const _m2rBuild = buildPerson, _m2rRest = personRest, _m2rOpts = personOpts;
buildPerson = function (p, o) { if ((o.pose === 'darshan' || o.pose === 'meditate') && frontKey(o)) return buildFront(p, o); return _m2rBuild(p, o); };
personRest = function (p, o, mode = 'stand') {
  if ((o.pose === 'darshan' || o.pose === 'meditate') && frontKey(o)) return frontRest(p, o);
  const P = _m2rRest(p, o, mode), set = (k, v) => { P[p + k] = v; };
  if (o.reclining) { // lying back on the coils: near arm along the body, far arm behind the head, chakra and shankh raised to the sky
    set('fua', 14); set('ffa', -26); set('bua', 95); set('bfa', 125); set('head', -16); set('fth', -6); set('fsh', 10);
    if (Array.isArray(o.fourArms)) { const R = [[-112, -10], [-74, 8]]; o.fourArms.forEach((h, i) => { const [a, f] = R[i] || R[0]; set('va' + i, a); set('v' + i + '.fua', 0); set('v' + i + '.ffa', f); set('v' + i + '.held', -(a + f) + (o.lieAngle ?? -80) * -1); }); }
  }
  return P;
};
personOpts = function (type, opts = {}) {
  let op = opts;
  if (opts.pose === 'recline') op = { ...opts, pose: 'lie', lieAngle: opts.lieAngle ?? -80 };
  const o = _m2rOpts(type, op);
  if (opts.pose === 'recline') { o.reclining = true; o.held = 'none'; o.heldBack = null; o.flute = false; o.garland = false; }
  if ((o.pose === 'darshan' || o.pose === 'meditate')) { if (frontKey(o)) { o.noFlip = true; o.quiver = false; } else { o.pose = 'stand'; } }
  return o;
};

// ---------- serpents ----------
const NAGA = { body: '#2f5f6a', scale: '#4f8a8a', belly: '#e8dcb8', hood: '#2a5560' };
function hoodArt(c, big) { // a cobra hood seen from the front, the head on top, a ruby on the brow
  const s = big ? 1.12 : 1;
  return `<g transform="scale(${s})">` + piece('M0,0 C-30,-8 -46,-48 -42,-88 C-38,-118 -20,-134 0,-136 C20,-134 38,-118 42,-88 C46,-48 30,-8 0,0 Z', c.hood, { cw: 5, extra:
    piece('M0,-10 C-18,-18 -28,-48 -26,-80 C-22,-104 -12,-114 0,-116 C12,-114 22,-104 26,-80 C28,-48 18,-18 0,-10 Z', c.belly, { card: false, sh: false, ew: 1.4, extra: '<path d="M-22,-30 C-8,-26 8,-26 22,-30 M-25,-50 C-8,-46 8,-46 25,-50 M-26,-70 C-8,-66 8,-66 26,-70 M-22,-90 C-8,-86 8,-86 22,-90" stroke="#b8a878" stroke-width="1.6" fill="none"/>' }) }) +
    piece('M-15,-128 C-18,-150 -8,-164 0,-164 C8,-164 18,-150 15,-128 C8,-122 -8,-122 -15,-128 Z', c.hood, { cw: 4, extra: '<circle cx="-7" cy="-146" r="3" fill="#e9c84a" stroke="#120c08" stroke-width="1"/><circle cx="7" cy="-146" r="3" fill="#e9c84a" stroke="#120c08" stroke-width="1"/><circle cx="-7" cy="-146" r="1.2" fill="#120c08"/><circle cx="7" cy="-146" r="1.2" fill="#120c08"/><circle cx="0" cy="-156" r="3" fill="#c0261e" stroke="#3b2608" stroke-width="1"/>' }) + '</g>';
}
const SHESH_FAN = n => { const out = [], span = n >= 7 ? 66 : 52; for (let i = 0; i < n; i++) out.push({ i, a: -span + 2 * span * i / (n - 1) }); return out.sort((a, b) => Math.abs(b.a) - Math.abs(a.a)); };
function buildSheshnag(p, o = {}, n = 7) {
  const c = { ...NAGA, ...(o.colors || {}) }, fab = fabric('scale', 'naga_scale');
  // one coil: a thick band bowed up in the middle with rounded ends, a cream belly line along its lower edge
  const coil = (x0, x1, y0, y1) => { const m = (x0 + x1) / 2, b = 10, r = (y1 - y0) / 2;
    return piece(`M${x0 + r},${y0} C${m - 120},${y0 - b} ${m + 120},${y0 - b} ${x1 - r},${y0} C${x1 + r * .4},${y0} ${x1 + r * .4},${y1} ${x1 - r},${y1} C${m + 120},${y1 - b} ${m - 120},${y1 - b} ${x0 + r},${y1} C${x0 - r * .4},${y1} ${x0 - r * .4},${y0} ${x0 + r},${y0} Z`, fab, { cw: 5,
      extra: `<path d="M${x0 + r},${y1 - 8} C${m - 120},${y1 - 8 - b} ${m + 120},${y1 - 8 - b} ${x1 - r},${y1 - 8}" stroke="${c.belly}" stroke-width="8" fill="none" opacity=".9"/><path d="M${x0 + r},${y0 + 6} C${m - 120},${y0 + 6 - b} ${m + 120},${y0 + 6 - b} ${x1 - r},${y0 + 6}" stroke="#9fd0c8" stroke-width="2.4" fill="none" opacity=".5"/>` }); };
  const bed = coil(-340, 340, -58, 0) + coil(-318, 318, -112, -54) + coil(-296, 296, -166, -108);
  // the tail: three segments curling up off the right end
  let tail = null; const ts = [[50, 32, 22], [44, 22, 14], [38, 14, 6]];
  for (let i = ts.length - 1; i >= 0; i--) { const [L, w1, w2] = ts[i]; tail = J(p + 'tl' + (i + 1), 0, 0, 0, [A(piece(cap(L, w1, w2), fab, { cw: 4, sh: false })), tail ? T(0, L - 3, [tail]) : null]); }
  // the neck: thick, rising from the head end of the top coil and leaning forward, then the canopy of hoods over the bed
  const neck = piece('M-338,-130 C-376,-236 -354,-350 -290,-436 L-214,-414 C-266,-336 -282,-236 -256,-136 Z', fab, { cw: 5, extra: piece('M-284,-134 C-304,-236 -290,-330 -242,-406 L-214,-414 C-266,-336 -282,-236 -256,-136 Z', c.belly, { card: false, sh: false, ew: 1.4, extra: '<path d="M-282,-170 L-258,-172 M-288,-212 L-264,-214 M-288,-254 L-266,-258 M-282,-296 L-260,-302 M-270,-336 L-248,-344 M-254,-374 L-232,-384" stroke="#b8a878" stroke-width="1.8"/>' }) });
  const fan = SHESH_FAN(n).map(({ i, a }) => J(p + 'hd' + i, 0, 0, a, [T(0, 0, [A(hoodArt(c, i === (n - 1) / 2))], i === (n - 1) / 2 ? 1 : .92 - Math.abs(a) / 480), A(pin(0, -4, 6))]));
  const head = J(p + 'neck', -300, -140, 0, [A(neck), J(p + 'fan', -252, -420, 0, [T(-252, -420, fan, o.hoodScale || 1.8)])]);
  const main = [A(bed), T(306, -134, [J(p + 'tail', 0, 0, 0, [T(0, 0, [tail])])]), head, K(p + 'face', -150, -660, 170)];
  return { back: [], main, foot: 0, pivot: [0, 0], height: 740 };
}
function sheshRest(p, n = 7) { const o = { [p + 'neck']: 0, [p + 'fan']: 26, [p + 'tail']: -150, [p + 'tl1']: 30, [p + 'tl2']: 40, [p + 'tl3']: 50 }; for (const { i, a } of SHESH_FAN(n)) o[p + 'hd' + i] = a; return o; }
Object.assign(CLOTH, { naga_scale: ['#2f5f6a', '#5f9a96', '#1f4048'], vasuki_scale: ['#34506e', '#6f92b0', '#1f3148'], rahu_scale: ['#2f3a34', '#6a7a60', '#1a2420'] });
function serpentChain(p, N, L, wMax, fabKey, headNode, base = 12) { // a body chain from the tail (left) to the head (right)
  const fab = fabric('scale', fabKey); let node = headNode;
  for (let i = N - 1; i >= 0; i--) {
    const w1 = base + wMax * Math.sin(Math.PI * Math.min(1, (i + 1.5) / (N + 1))), w2 = base + wMax * Math.sin(Math.PI * Math.min(1, (i + 2.5) / (N + 1)));
    const seg = `M0,${r1(-w1 / 2)} L${L},${r1(-w2 / 2)} A${r1(w2 / 2)},${r1(w2 / 2)} 0 0 1 ${L},${r1(w2 / 2)} L0,${r1(w1 / 2)} A${r1(w1 / 2)},${r1(w1 / 2)} 0 0 1 0,${r1(-w1 / 2)} Z`;
    node = J(p + 's' + i, 0, 0, 0, [A(piece(seg, fab, { cw: 4, sho: .3, extra: `<path d="M2,${r1(w1 / 2 - 4)} L${L - 2},${r1(w2 / 2 - 4)}" stroke="#e8dcb8" stroke-width="5" opacity=".85"/>` })), T(L, 0, [node])]);
  }
  return node;
}
function buildVasuki(p, o = {}) { // the serpent king: a long body and one raised hood with a jewel crown (long enough to wrap)
  const c = { hood: '#34506e', belly: '#e8dcb8' };
  const head = J(p + 'head', 0, 0, 0, [T(18, 0, [A(`<g transform="rotate(90)">${hoodArt(c, true)}</g>` + piece('M120,-24 L128,-40 L136,-28 L146,-44 L152,-26 L162,-36 L160,-16 C146,-20 132,-22 120,-24 Z', GOLD, { cw: 3 }))]), K(p + 'face', 150, 0, 40)]);
  return { back: [], main: [T(-15 * 34 / 2, -24, [serpentChain(p, 15, 34, 26, 'vasuki_scale', head)])], foot: 24, pivot: [0, 24], height: 120 };
}
function vasukiRest(p) { const o = {}; const A0 = [0, 6, 4, -6, -8, -2, 6, 2, -14, -20, -22, -20, -14, -6, 4]; A0.forEach((a, i) => o[p + 's' + i] = a); o[p + 'head'] = 12; return o; } // body along the ground, then rising to the raised hood
function buildRahu(p, o = {}) { // a crowned, stern head on a serpent body; clear and dignified, nothing severed shown
  const sk = '#4b4256', hc = '#140e10';
  const face = piece('M-12,6 L-11,-36 L16,-36 L17,6 Z', sk, { cw: 5 }) + piece(RAVAN_HAIR, hc, { cw: 4 }) + piece(FACE_M, sk, { extra: fierceEye(30, -76, 1.06, '#c9a43a') + '<path d="M30,-50 C36,-46 44,-46 50,-50" stroke="#3a1410" stroke-width="2.6" fill="none"/>' }) +
    piece(EAR, shade(sk, -.1), { cw: 4, sh: false }) + kundal(true) + piece('M-30,-96 L-26,-136 L-12,-114 L-2,-146 L10,-116 L22,-144 L30,-114 L42,-132 L44,-90 C20,-98 -8,-100 -30,-96 Z', GOLD, { cw: 5, extra: '<circle cx="-2" cy="-112" r="6" fill="#2c6a5a" stroke="#3b2608" stroke-width="1.2"/><path d="M-30,-104 C-6,-110 22,-110 44,-100" fill="none" stroke="#8a5f1f" stroke-width="2.2"/>' }) +
    '<path d="M-14,4 C2,12 20,12 34,2" stroke="url(#goldV)" stroke-width="7" fill="none"/>';
  const head = J(p + 'head', 0, 0, 0, [T(0, 0, [A(face)], 1.25), K(p + 'face', 24, -90, 70)]);
  return { back: [], main: [T(-10 * 34, -20, [serpentChain(p, 10, 34, 30, 'rahu_scale', T(10, 10, [head]))])], foot: 20, pivot: [0, 20], height: 260 };
}
function rahuRest(p) { const o = {}; const A0 = [0, 10, 8, -4, -10, -6, 4, -8, -24, -30]; A0.forEach((a, i) => o[p + 's' + i] = a); o[p + 'head'] = 64; return o; }

// ---------- quadrupeds (buffalo, bull, Nandi seated, mouse) and the crocodile ----------
function hornPair(c) { return piece('M14,-44 C-10,-74 -62,-84 -90,-62 C-100,-52 -98,-38 -88,-36 C-74,-58 -32,-60 2,-30 Z', c, { cw: 4, extra: '<path d="M-10,-56 L-6,-44 M-30,-64 L-28,-52 M-50,-66 L-50,-54 M-70,-62 L-72,-50" stroke="#7a7262" stroke-width="2"/>' }); }
function buildBuffalo(p, o = {}) { // Yama's mount: slate-black, swept-back horns, a red and gold neck band with a bell
  const c = '#2e2b2c', cd = '#1c1a1b', hl = '#4c4748';
  const body = 'M176,-40 C184,-96 150,-128 96,-130 C36,-136 -64,-130 -142,-118 C-194,-108 -216,-70 -208,-20 C-200,20 -170,38 -130,38 C-40,46 60,46 142,32 C164,24 172,0 176,-40 Z';
  const head = J(p + 'head', 160, -70, 0, [T(160, -70, [A(hornPair('#bdb6a4') + piece('M-12,-40 C8,-62 52,-62 74,-40 C90,-22 96,4 88,24 C82,38 66,42 52,36 C28,30 4,18 -8,-2 C-16,-16 -18,-30 -12,-40 Z', c, { extra:
    '<path d="M58,4 C72,2 86,10 88,24 C80,36 64,38 52,32 Z" fill="#3e3a3b"/><circle cx="76" cy="22" r="2.4" fill="#0c0a0a"/>' + eyeArt(30, -22, .9, { brow: '#0c0a0a' }) }) + piece('M-6,-36 C-26,-50 -36,-40 -30,-28 Z', cd, { cw: 4 })),
    K(p + 'face', 40, -10, 60)]), A(pin(160, -70, 9))]);
  const band = piece('M128,-96 C144,-60 150,-20 146,10 L128,12 C132,-18 126,-58 112,-92 Z', '#8e2a24', { cw: 4, trim: C.gold, tw: 4, extra: '<circle cx="136" cy="22" r="10" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/><path d="M130,28 L142,28" stroke="#3b2608" stroke-width="2"/>' });
  const tail = J(p + 'tail', -204, -60, 0, [T(-204, -60, [A(piece('M0,-4 C-18,20 -22,60 -16,100 L-8,100 C-12,62 -6,24 6,2 Z', c, { cw: 4 }) + piece('M-22,94 C-30,112 -20,126 -12,128 C-4,120 -2,106 -8,94 Z', cd, { cw: 4 }))])]);
  const main = [tail, A(piece(body, c, { extra: `<path d="M-180,-20 C-80,0 60,4 150,-10" stroke="${hl}" stroke-width="3" fill="none" opacity=".6"/>` }) + band),
    T(110, 22, [horseLeg(p, 'fn', c, false)]), T(-150, 12, [horseLeg(p, 'hn', c, true)]), head];
  const back = [T(84, 20, [horseLeg(p, 'ff', cd, false)]), T(-176, 10, [horseLeg(p, 'hf', cd, true)])];
  return { back, main, foot: 210, seat: [-20, -118, .84], pivot: [-150, 210], height: 420 };
}
function quadRest(p) { const P = { head: 0, tail: 8, fnu: -4, fnl: 2, ffu: 6, ffl: -2, hnu: 5, hnl: -3, hfu: -5, hfl: 3, ear: 0 }; const o = {}; for (const k in P) o[p + k] = P[k]; return o; }
function bullHead(p, c, cd, x, y) {
  return J(p + 'head', x, y, 0, [T(x, y, [A(piece('M2,-40 C-4,-64 6,-80 14,-82 C14,-70 18,-58 26,-50 Z', '#d8cfb4', { cw: 4, extra: '<path d="M4,-74 L16,-74" stroke="#9c2a22" stroke-width="4"/><circle cx="14" cy="-82" r="4" fill="url(#goldV)"/>' }) +
    piece('M-10,-40 C10,-58 48,-56 68,-36 C82,-20 88,4 80,22 C74,34 60,38 48,32 C26,26 4,14 -6,-4 C-14,-18 -16,-30 -10,-40 Z', c, { extra: `<path d="M56,4 C70,4 82,12 80,22 C72,32 58,34 48,28 Z" fill="${shade(c, -.12)}"/><circle cx="70" cy="20" r="2.2" fill="#3a2a1a"/>` + eyeArt(30, -20, .85) + '<path d="M28,-40 C32,-34 32,-28 30,-22" stroke="#c0261e" stroke-width="3" fill="none"/>' }) +
    piece('M-6,-34 C-30,-48 -40,-36 -32,-24 C-22,-24 -12,-26 -6,-34 Z', cd, { cw: 4 })), K(p + 'face', 40, -10, 56)]), A(pin(x, y, 9))]);
}
function bullTrappings(x0, x1, y0) { // a red saddle cloth with a gold border and fringe, neck bells and a marigold garland
  let fr = ''; for (let x = x0 + 8; x < x1 - 4; x += 12) fr += `<path d="M${x},${y0 + 70} L${x + 4},${y0 + 84}" stroke="#f0c75e" stroke-width="3"/>`;
  return piece(`M${x0},${y0} C${(x0 + x1) / 2},${y0 - 14} ${(x0 + x1) / 2},${y0 - 14} ${x1},${y0} L${x1 - 6},${y0 + 72} C${(x0 + x1) / 2},${y0 + 80} ${(x0 + x1) / 2},${y0 + 80} ${x0 + 6},${y0 + 72} Z`, '#8e2a24', { cw: 4, trim: C.gold, tw: 7, dots: C.goldL, extra: `<path d="${star((x0 + x1) / 2, y0 + 34, 18, 7, 8)}" fill="url(#goldV)" stroke="#5f3e12" stroke-width="1.2"/>` }) + fr;
}
function buildBull(p, o = {}) { // a white bull standing (hump, dewlap, painted horns, trappings)
  const c = '#e6dfcf', cd = '#cfc6b2';
  const body = 'M176,-40 C184,-92 158,-118 120,-124 C110,-150 80,-160 60,-140 C20,-136 -64,-132 -142,-120 C-194,-110 -214,-70 -206,-20 C-198,20 -170,38 -130,38 C-40,46 60,46 142,32 C164,24 172,0 176,-40 Z';
  const dew = piece('M150,-40 C160,-10 156,20 140,36 L126,30 C138,10 140,-14 136,-40 Z', c, { cw: 4 });
  const tail = J(p + 'tail', -200, -60, 0, [T(-200, -60, [A(piece('M0,-4 C-18,20 -22,60 -16,100 L-8,100 C-12,62 -6,24 6,2 Z', c, { cw: 4 }) + piece('M-22,94 C-30,112 -20,126 -12,128 C-4,120 -2,106 -8,94 Z', '#5a4a3a', { cw: 4 }))])]);
  const main = [tail, A(piece(body, c, { extra: '<path d="M-180,-20 C-80,0 60,4 150,-10" stroke="#00000018" stroke-width="3" fill="none"/>' }) + dew + bullTrappings(-110, 70, -122) +
    '<path d="M120,-110 C140,-60 150,-20 146,6" stroke="#e0a030" stroke-width="9" fill="none" stroke-dasharray="0.1 11" stroke-linecap="round"/>' + `<circle cx="146" cy="22" r="9" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/>`),
    T(110, 22, [horseLeg(p, 'fn', c, false)]), T(-150, 12, [horseLeg(p, 'hn', c, true)]), bullHead(p, c, cd, 164, -84)];
  const back = [T(84, 20, [horseLeg(p, 'ff', cd, false)]), T(-176, 10, [horseLeg(p, 'hf', cd, true)])];
  return { back, main, foot: 210, seat: [-20, -126, .84], pivot: [-150, 210], height: 420 };
}
function buildNandi(p, o = {}) { // Nandi seated with his legs folded, head raised, facing his lord
  const c = '#e9e2d2', cd = '#d0c7b2';
  const body = 'M170,-70 C176,-118 150,-146 112,-150 C100,-176 72,-184 52,-164 C10,-160 -64,-156 -140,-144 C-188,-136 -208,-96 -202,-46 C-198,-14 -184,0 -150,0 L150,0 C166,-12 170,-40 170,-70 Z';
  const fold = piece('M80,-10 C110,-26 160,-24 196,-12 C206,-6 204,2 194,4 L90,4 C80,2 76,-4 80,-10 Z', cd, { cw: 4, extra: piece('M184,-12 L206,-10 L206,4 L184,4 Z', '#3a2a1a', { cw: 3, sh: false }) }) +
    piece('M-160,-12 C-130,-26 -90,-24 -60,-12 C-54,-4 -58,2 -66,4 L-156,4 C-166,2 -168,-6 -160,-12 Z', cd, { cw: 4 });
  const tail = J(p + 'tail', -196, -96, 0, [T(-196, -96, [A(piece('M0,-4 C-14,16 -16,50 -10,80 L-2,80 C-6,52 -2,20 6,2 Z', c, { cw: 4 }) + piece('M-16,76 C-22,92 -14,104 -6,106 C2,98 4,86 -2,76 Z', '#5a4a3a', { cw: 4 }))])]);
  const main = [tail, A(piece(body, c, { extra: '<path d="M-180,-50 C-80,-30 60,-26 150,-40" stroke="#00000018" stroke-width="3" fill="none"/>' }) + bullTrappings(-110, 70, -150) +
    '<path d="M120,-136 C140,-90 150,-50 146,-24" stroke="#e0a030" stroke-width="9" fill="none" stroke-dasharray="0.1 11" stroke-linecap="round"/>' + `<circle cx="146" cy="-12" r="9" fill="url(#goldV)" stroke="#3b2608" stroke-width="1.4"/>` + fold),
    bullHead(p, c, cd, 162, -128)];
  return { back: [], main, foot: 4, pivot: [0, 4], height: 300 };
}
function nandiRest(p) { return { [p + 'head']: -6, [p + 'tail']: 6 }; }
function buildMouse(p, o = {}) { // Ganesha's mouse: small, big ear, a red saddle cloth, a modak in its paws
  const c = '#8a7a6a', cd = shade(c, -.15);
  const body = 'M60,-24 C64,-50 40,-66 6,-66 C-26,-66 -56,-50 -62,-22 C-64,-4 -52,6 -36,6 L44,6 C58,4 62,-8 60,-24 Z';
  const head = J(p + 'head', 50, -40, 0, [T(50, -40, [A(piece('M-10,-20 C4,-36 34,-30 52,-10 C58,-4 56,4 48,6 C30,10 6,10 -8,4 C-16,-4 -16,-14 -10,-20 Z', c, { extra: eyeArt(22, -12, .7) + '<circle cx="54" cy="-4" r="3" fill="#2a1a10"/><path d="M44,0 L70,-6 M44,2 L70,6 M44,4 L66,14" stroke="#3a2a1a" stroke-width="1"/>' }) +
    piece('M-4,-22 C-14,-44 4,-58 18,-46 C26,-38 20,-24 8,-20 Z', cd, { cw: 4, extra: '<path d="M2,-28 C0,-38 8,-46 14,-40" stroke="#c98a7a" stroke-width="4" fill="none"/>' })), K(p + 'face', 30, -10, 30)])]);
  const tail = J(p + 'tail', -60, -14, 0, [T(-60, -14, [A('<path d="M0,0 C-30,6 -60,-10 -84,-34" stroke="#3a2a1a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M0,0 C-30,6 -60,-10 -84,-34" stroke="#b8a898" stroke-width="4" fill="none" stroke-linecap="round"/>')])]);
  const legs = [[-40, 1], [-24, 0], [30, 1], [44, 0]].map(([x, b]) => A(piece(`M${x - 6},0 L${x + 6},0 L${x + 6},18 L${x + 12},22 L${x - 6},22 Z`, b ? cd : c, { cw: 3, sh: false })));
  const main = [tail, ...legs, A(piece(body, c) + piece('M-30,-62 C-10,-70 20,-70 36,-60 L32,-20 C10,-14 -12,-14 -30,-20 Z', '#8e2a24', { cw: 3, trim: C.gold, tw: 4 }) +
    `<g transform="translate(70,-8) scale(.7)">${M2.modak()}</g>`), head];
  return { back: [], main, foot: 22, pivot: [0, 22], height: 110 };
}
function mouseRest(p) { return { [p + 'head']: 0, [p + 'tail']: 0 }; }
function buildCrocodile(p, o = {}) { // the crocodile of the lotus lake: long and low, ridged back, jaw on a pin
  const c = '#566a3a', cd = '#3e4e28', belly = '#c9c08a';
  const body = 'M130,-30 C110,-60 20,-66 -60,-60 C-120,-54 -164,-44 -196,-32 C-164,-6 -100,6 -40,8 C40,10 104,4 130,-30 Z';
  let ridge = ''; for (let x = -170; x <= 100; x += 18) ridge += `<path d="M${x - 7},${-48 - Math.sin((x + 170) / 270 * Math.PI) * 12} L${x},${-60 - Math.sin((x + 170) / 270 * Math.PI) * 12} L${x + 7},${-48 - Math.sin((x + 170) / 270 * Math.PI) * 12} Z" fill="${cd}" stroke="#1a2010" stroke-width="1.4"/>`;
  let teeth = ''; for (let x = 30; x < 140; x += 14) teeth += `<path d="M${x},-6 L${x + 4},4 L${x + 8},-6 Z" fill="#f3ead2" stroke="#3a2a1a" stroke-width=".8"/>`;
  const head = J(p + 'head', 120, -26, 0, [T(120, -26, [J(p + 'jaw', 6, -2, 0, [A(piece('M0,-2 L150,-6 C156,0 152,8 142,8 C94,10 40,10 0,8 Z', belly, { cw: 4, extra: teeth.replace(/-6/g, '-2') }))]),
    A(piece('M-4,-26 C30,-40 110,-36 154,-20 C162,-14 158,-6 148,-6 L0,-4 Z', c, { extra: teeth + '<circle cx="40" cy="-30" r="9" fill="' + cd + '" stroke="#1a2010" stroke-width="1.4"/>' + eyeArt(40, -32, .7, { brow: '#1a2010' }) + '<circle cx="146" cy="-18" r="2" fill="#1a2010"/>' })),
    K(p + 'face', 60, -20, 40)])]);
  let tail = null; const ts = [[60, 40, 30], [56, 30, 20], [50, 20, 12], [44, 12, 4]];
  for (let i = ts.length - 1; i >= 0; i--) { const [L, w1, w2] = ts[i]; tail = J(p + 'tl' + (i + 1), 0, 0, 0, [A(piece(`M0,${-w1 / 2} L${-L},${-w2 / 2} L${-L},${w2 / 2} L0,${w1 / 2} Z`, c, { cw: 4, extra: `<path d="M-6,${-w1 / 2 - 6} L${-L + 6},${-w2 / 2 - 4}" stroke="${cd}" stroke-width="5" stroke-dasharray="6 6"/>` })), tail ? T(-L + 3, 0, [tail]) : null]); }
  const leg = (id, col) => J(p + id + 'u', 0, 0, 0, [A(piece('M-12,-4 C-14,-12 14,-12 12,-4 L10,28 L-10,28 Z', col, { cw: 4 })), J(p + id + 'l', 0, 26, 0, [T(0, 26, [A(piece('M-8,0 L8,0 L10,14 L28,18 L28,26 L-10,26 Z', col, { cw: 4 }))])])]);
  const main = [T(-190, -28, [tail]), A(piece(body, c, { extra: ridge + `<path d="M-160,-10 C-80,4 40,6 120,-12" stroke="${belly}" stroke-width="8" fill="none" opacity=".8"/>` })), T(70, -6, [leg('fn', c)]), T(-120, -10, [leg('hn', c)]), head];
  const back = [T(50, -10, [leg('ff', cd)]), T(-140, -14, [leg('hf', cd)])];
  return { back, main, foot: 46, pivot: [0, 46], height: 120 };
}
function crocRest(p) { const o = { [p + 'head']: 0, [p + 'jaw']: 0 }; [8, 6, 4, 2].forEach((a, i) => o[p + 'tl' + (i + 1)] = a); for (const l of ['fn', 'ff', 'hn', 'hf']) { o[p + l + 'u'] = 0; o[p + l + 'l'] = 0; } return o; }

// ---------- birds: crow (Shani's mount) and Jatayu (the noble vulture) on the eagle's wing rig ----------
function buildBird(p, o, k) { // stands upright on its legs with wings folded; opts.pose 'fly' levels the body and beats the wings
  const wingIn = 'M0,0 C-20,-40 -60,-80 -100,-96 C-110,-70 -96,-36 -70,-14 C-50,0 -24,8 0,8 Z';
  const wingOut = 'M0,0 C-24,-10 -60,-30 -110,-34 L-118,-26 L-100,-20 L-120,-12 L-100,-6 L-116,4 L-92,6 C-60,10 -26,10 0,8 Z';
  const wing = (id, col) => J(p + id + '1', 0, 0, 0, [A(piece(wingIn, col, { extra: `<path d="M-20,-10 C-40,-30 -60,-50 -84,-70 M-30,0 C-50,-14 -70,-26 -90,-40" fill="none" stroke="${k.line}" stroke-width="2"/>` })),
    J(p + id + '2', -96, -90, 0, [T(-96, -90, [A(piece(wingOut, col, { extra: `<path d="M-20,0 L-100,-24 M-20,4 L-104,-8" stroke="${k.line}" stroke-width="2"/>` + (k.tips ? '<path d="M-110,-34 L-118,-26 L-100,-20 L-120,-12 L-100,-6 L-116,4" stroke="' + k.tips + '" stroke-width="4" fill="none"/>' : '') }))]), A(pin(-96, -90, 6))]), A(pin(0, 0, 8))]);
  const body = 'M70,-4 C60,-24 24,-32 -20,-26 C-60,-20 -92,-8 -104,0 C-92,12 -60,22 -20,24 C24,28 60,18 70,-4 Z';
  const head = J(p + 'head', 60, -10, 0, [A((k.ruff ? piece('M40,-24 C52,-36 62,-30 66,-18 C70,-4 64,10 50,12 C40,6 36,-10 40,-24 Z', k.ruff, { cw: 4, extra: '<path d="M46,-20 L52,-10 M50,0 L58,4" stroke="#c9bca0" stroke-width="1.6"/>' }) : '') +
    piece(k.headD, k.headC, { extra: eyeArt(k.eye[0], k.eye[1], .7) + (k.crown ? `<path d="M64,-36 L68,-46 L74,-38 L80,-48 L84,-36 C76,-38 70,-38 64,-36 Z" fill="url(#goldV)" stroke="#3b2608" stroke-width="1"/>` : '') }) + piece(k.beakD, k.beakC, { cw: 4 })), K(p + 'face', k.eye[0], k.eye[1], 26)]);
  // legs and toes stand on the floor, outside the tilting body
  const legs = piece('M-8,8 L-2,8 L2,66 L-4,66 Z M12,8 L18,8 L22,66 L16,66 Z', k.feet, { cw: 3 }) + piece('M-14,64 L10,64 L14,72 L-18,72 Z M6,64 L30,64 L34,72 L2,72 Z', k.feet, { cw: 3, sh: false });
  const back = [J(p + 'body', 0, 0, 0, [T(-6, -14, [wing('wf', k.far)])])];
  const main = [A(legs), J(p + 'body', 0, 0, 0, [A(piece('M-96,-6 L-150,-24 L-160,-10 L-150,2 L-160,14 L-148,24 L-96,10 Z', k.tail, { cw: 5 })), A(piece(body, k.body, { extra: (k.collar ? `<path d="M40,-18 C48,-4 48,10 40,20" stroke="url(#goldV)" stroke-width="6" fill="none"/><circle cx="46" cy="2" r="4" fill="#9c2a22"/>` : '') })),
    head, T(10, -12, [wing('wn', k.near)])])];
  return { back, main, foot: 72, pivot: [0, 72], height: 230, flies: true };
}
const CROW = { body: '#1f1d21', near: '#2c2a30', far: '#141216', line: '#4a4652', tail: '#1a181c', headC: '#2a282e', headD: 'M50,-4 C54,-30 80,-40 98,-30 C110,-24 112,-12 104,-4 C96,6 70,10 50,-4 Z', eye: [86, -22], beakC: '#2e2e30', beakD: 'M100,-26 L134,-16 L102,-6 Z', feet: '#3a3a3a' };
const JATAYU = { body: '#4a3020', near: '#5a3a24', far: '#3a2418', line: '#8a6a4a', tips: '#efe4c8', tail: '#e8dcc0', headC: '#d9a88a', headD: 'M52,-6 C52,-30 76,-42 96,-34 C108,-28 110,-16 104,-6 C94,4 70,8 52,-6 Z', eye: [84, -24], beakC: '#e8d498', beakD: 'M100,-30 C116,-30 128,-20 126,-4 C124,4 118,6 114,0 C116,-8 110,-14 100,-14 Z', feet: '#c9a43a', ruff: '#efe6d2', crown: true, collar: true };
const birdRest = p => ({ [p + 'body']: -16, [p + 'wf1']: -34, [p + 'wf2']: 24, [p + 'wn1']: -34, [p + 'wn2']: 24, [p + 'head']: 8 }); // standing, head up, wings folded

// ---------- Gajendra: the elephant king, his trunk raised with a lotus ----------
function buildGajendra(p, o = {}) {
  const M = buildElephant(p, { howdah: false, armor: false, ...o, tone: o.tone || 'dark' }), tip = (function f(n) { if (!n) return null; if (n.k === 'J' && n.name === p + 'tr6') return n; for (const k of n.kids || []) { const r = f(k); if (r) return r; } return null; })({ kids: M.main });
  if (tip) tip.kids.push(T(0, 30, [A(`<g transform="rotate(180)">${M2.padma()}</g>`)], 1.1, 1.1));
  return M;
}
function gajendraRest(p) { const P = elephantRest(p); [-96, -14, -14, -12, -10, -8].forEach((a, i) => P[p + 'tr' + (i + 1)] = a); P[p + 'head'] = -8; return P; }

Object.assign(ANIMALS, {
  sheshnag: { build: (p, o) => buildSheshnag(p, o, 7), rest: p => sheshRest(p, 7), scale: 1.0, respect: true }, // seven hoods
  sheshnag5: { build: (p, o) => buildSheshnag(p, o, 5), rest: p => sheshRest(p, 5), scale: 1.0, respect: true }, // five hoods
  vasuki: { build: buildVasuki, rest: vasukiRest, scale: 1.0, respect: true },
  rahu: { build: buildRahu, rest: rahuRest, scale: 1.0, respect: true },
  buffalo: { build: buildBuffalo, rest: quadRest, scale: 1.0 },
  bull: { build: buildBull, rest: quadRest, scale: 1.0 },
  nandi: { build: buildNandi, rest: nandiRest, scale: 1.0, respect: true },
  mouse: { build: buildMouse, rest: mouseRest, scale: .5, respect: true },
  crocodile: { build: buildCrocodile, rest: crocRest, scale: 1.0 },
  crow: { build: (p, o) => buildBird(p, o, CROW), rest: birdRest, scale: .55, respect: true },
  jatayu: { build: (p, o) => buildBird(p, o, JATAYU), rest: birdRest, scale: 1.3, respect: true },
  gajendra: { build: buildGajendra, rest: gajendraRest, scale: .86, respect: true },
});
ANIMALS.vulture = ANIMALS.jatayu; ANIMALS.sesh = ANIMALS.shesha = ANIMALS.sheshnaga = ANIMALS.sheshnag; ANIMALS.mushak = ANIMALS.mushika = ANIMALS.mouse;
ANIMALS.gaja = ANIMALS.gajendra; ANIMALS.makara = ANIMALS.crocodile; ANIMALS.kaka = ANIMALS.crow; ANIMALS.mahisha = ANIMALS.buffalo;

// idle life for pack 2 rigs (animal joints carry the 'm.' prefix; the darshan figure uses 'r.')
PS_HOOKS.idle.push((a, P, tau, add, sn, ch) => {
  const t = a.type, mp = 'm.', rp = 'r.', ph = a.phase, S = (per, o = 0) => Math.sin(2 * Math.PI * tau / per + ph + o);
  if (a.po && (a.po.pose === 'darshan' || a.po.pose === 'meditate') && frontKey(a.po)) {
    const amp = a.po.type === 'krishna' ? 1 : a.po.pose === 'meditate' ? .6 : 2.4; // Krishna's hands stay on the flute; the four-armed darshan sways enough to read on a phone
    for (const [id, k] of [['R', 0], ['L', 1.3], ['R2', 2.1], ['L2', 3.4]]) { const u = 2.6 * amp * S(2.7 + k * .23, k), f = 1.6 * amp * S(2.2 + k * .19, k + .7); add(rp + id + 'ua', u); add(rp + id + 'fa', f); add(rp + id + 'held', -.75 * (u + f)); } // items stay nearly upright
    P[rp + 'R2.chakra'] = (tau * 120) % 360; add(rp + 'ganga', 3 * S(1.3));
    return;
  }
  if (a.po) return;
  if (t === 'sheshnag' || t === 'sheshnag5' || t === 'sesh' || t === 'shesha' || t === 'sheshnaga') { for (let i = 0; i < (t === 'sheshnag5' ? 5 : 7); i++) add(mp + 'hd' + i, 4 * S(2.4 + i * .17, i * .9)); add(mp + 'fan', 2.5 * S(3.1)); add(mp + 'neck', 1.2 * S(3.6, .5)); add(mp + 'tail', 6 * S(2.2)); for (let i = 1; i <= 3; i++) add(mp + 'tl' + i, (3 + i * 2) * S(2.2, -i * .6)); }
  if (t === 'vasuki' || t === 'rahu') { const n = t === 'vasuki' ? 15 : 10; for (let i = 0; i < n; i++) add(mp + 's' + i, 5 * Math.sin(2 * Math.PI * tau / 2.4 - i * .6 + ph)); add(mp + 'head', 3 * S(2.4, 1.2)); }
  if ((t === 'crow' || t === 'kaka' || t === 'jatayu' || t === 'vulture') && !((a.opts || {}).pose === 'fly' || (a.opts || {}).fly)) { add(mp + 'head', 4 * S(2.3)); add(mp + 'body', 1.5 * S(3.1)); add(mp + 'wn2', 2 * S(2.7)); }
  if ((t === 'crow' || t === 'kaka' || t === 'jatayu' || t === 'vulture') && ((a.opts || {}).pose === 'fly' || (a.opts || {}).fly)) { add(mp + 'body', 16); add(mp + 'wn1', 28); add(mp + 'wn2', -20); add(mp + 'wf1', 24); add(mp + 'wf2', -20); add(mp + 'head', -8); const per = t === 'crow' || t === 'kaka' ? .9 : 1.5, f = Math.sin(2 * Math.PI * tau / per + ph); add(mp + 'wn1', 24 * f); add(mp + 'wn2', 12 * Math.sin(2 * Math.PI * tau / per + ph - .6)); add(mp + 'wf1', -20 * f); add(mp + 'wf2', -10 * Math.sin(2 * Math.PI * tau / per + ph - .6)); if (ch) ch.dy += 8 * Math.sin(2 * Math.PI * tau / per + ph + 1.6); add(mp + 'head', 2 * S(2.1)); }
  if (t === 'gajendra' || t === 'gaja') { for (let i = 1; i <= 6; i++) add(mp + 'tr' + i, (1.5 + i * .8) * Math.sin(2 * Math.PI * tau / 2.8 - i * .5 + ph)); add(mp + 'ear', 7 * S(1.5)); add(mp + 'tail', 8 * S(1.2)); }
  if (t === 'buffalo' || t === 'bull' || t === 'mahisha') { add(mp + 'head', 2 * S(2.6)); add(mp + 'tail', 8 * S(1.4)); }
  if (t === 'nandi') { add(mp + 'head', 1.5 * S(3.2)); add(mp + 'tail', 6 * S(1.6)); }
  if (t === 'mouse' || t === 'mushak' || t === 'mushika') { add(mp + 'head', 3 * S(1.1)); add(mp + 'tail', 6 * S(1.3)); }
  if (t === 'crocodile' || t === 'makara') { for (let i = 1; i <= 4; i++) add(mp + 'tl' + i, (2 + i) * Math.sin(2 * Math.PI * tau / 2.6 - i * .6 + ph)); add(mp + 'jaw', 3 + 3 * S(2.2) + ((a.opts || {}).bite ? 13 : 0)); if ((a.opts || {}).bite) add(mp + 'head', -6); } // opts.bite: jaws open on Gajendra's leg
});
