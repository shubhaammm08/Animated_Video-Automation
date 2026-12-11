// puppet-stage core: seeded random, baked textures, SVG defs, cut-out piece helpers,
// rig nodes, the SVG -> sprite-atlas baker and the per-frame rig drawer.
'use strict';

// ---------- stage geometry (set by the engine when a plan loads) ----------
let W = 1080, H = 1920, U = 1;           // frame size and unit scale (1 = 9:16 reference)
const FLOOR = 0.71;                        // floor line as a fraction of H
const STAGE = { fmt: '9x16', W, H, U, floorY: H * FLOOR, flyY: -260, spanL: -0.42, spanR: 1.42 };
function setStage(fmt) {
  if (fmt === '16x9') { W = 1920; H = 1080; U = 0.74; } else { W = 1080; H = 1920; U = 1; fmt = '9x16'; }
  Object.assign(STAGE, { fmt, W, H, U, floorY: Math.round(H * FLOOR), flyY: -260 * U, xl: STAGE.spanL * W, xr: STAGE.spanR * W });
}
setStage('9x16');

// ---------- seeded random ----------
function mulberry(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function makeNoise(cells, rnd) {
  const g = []; for (let i = 0; i < cells * cells; i++) g.push(rnd());
  const at = (i, j) => g[((j % cells + cells) % cells) * cells + ((i % cells + cells) % cells)];
  const s = t => t * t * (3 - 2 * t);
  return (u, v) => { const x = u * cells, y = v * cells, i = Math.floor(x), j = Math.floor(y), fx = s(x - i), fy = s(y - j);
    const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1); return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy; };
}
const r1 = v => Math.round(v * 10) / 10;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const easeIO = t => { t = clamp(t, 0, 1); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const sineIO = t => { t = clamp(t, 0, 1); return .5 - .5 * Math.cos(Math.PI * t); };
const easeOut = t => { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); };
const easeBack = t => { t = clamp(t, 0, 1); const c = 1.4; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

// ---------- baked textures ----------
function paperTextureURL(size = 384, seed = 7) {
  const rnd = mulberry(seed);
  const cv = document.createElement('canvas'); cv.width = cv.height = size;
  const x = cv.getContext('2d');
  const n1 = makeNoise(5, rnd), n2 = makeNoise(18, rnd), n3 = makeNoise(72, rnd);
  const img = x.createImageData(size, size), d = img.data;
  for (let j = 0; j < size; j++) for (let i = 0; i < size; i++) {
    const u = i / size, v = j / size, m = n1(u, v) * .5 + n2(u, v) * .3 + n3(u, v) * .2, g = rnd(), k = (j * size + i) * 4;
    const dark = (m - .5) * 2 + (g - .5) * .9;
    if (dark > 0) { d[k] = 40; d[k + 1] = 26; d[k + 2] = 12; d[k + 3] = Math.min(255, dark * 58); }
    else { d[k] = 255; d[k + 1] = 240; d[k + 2] = 205; d[k + 3] = Math.min(255, -dark * 40); }
  }
  x.putImageData(img, 0, 0);
  x.lineCap = 'round';
  for (let f = 0; f < 1000; f++) {
    const px = rnd() * size, py = rnd() * size, a = rnd() * Math.PI * 2, L = 6 + rnd() * 24, bend = (rnd() - .5) * 10, light = rnd() < .55;
    x.strokeStyle = light ? `rgba(255,244,214,${.05 + rnd() * .08})` : `rgba(45,30,15,${.04 + rnd() * .07})`; x.lineWidth = .6 + rnd() * .9;
    for (const ox of [-size, 0, size]) for (const oy of [-size, 0, size]) {
      x.beginPath(); x.moveTo(px + ox, py + oy);
      x.quadraticCurveTo(px + ox + Math.cos(a) * L / 2 - Math.sin(a) * bend, py + oy + Math.sin(a) * L / 2 + Math.cos(a) * bend, px + ox + Math.cos(a) * L, py + oy + Math.sin(a) * L); x.stroke();
    }
  }
  return cv.toDataURL('image/png');
}
// scrim (backcloth) stains + weave, drawn straight onto a canvas
function scrimCanvas(w, h, seed = 11) {
  const rnd = mulberry(seed), cv = new OffscreenCanvas(w, h), x = cv.getContext('2d');
  for (let i = 0; i < 420; i++) {
    const px = rnd() * w, py = rnd() * h, r = 40 + rnd() * 260, dark = rnd() < .6, g = x.createRadialGradient(px, py, 0, px, py, r);
    g.addColorStop(0, dark ? `rgba(20,12,6,${.04 + rnd() * .06})` : `rgba(255,226,170,${.025 + rnd() * .04})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g; x.fillRect(px - r, py - r, r * 2, r * 2);
  }
  for (let y = 0; y < h; y += 3) { x.fillStyle = `rgba(0,0,0,${.035 + rnd() * .03})`; x.fillRect(0, y, w, 1); }
  for (let xx = 0; xx < w; xx += 3) { x.fillStyle = `rgba(255,235,200,${.018 + rnd() * .02})`; x.fillRect(xx, 0, 1, h); }
  x.lineWidth = 1.2;
  for (let i = 0; i < 9; i++) { const y0 = rnd() * h; x.strokeStyle = `rgba(0,0,0,${.06 + rnd() * .05})`; x.beginPath(); x.moveTo(-20, y0); x.bezierCurveTo(w * .3, y0 + (rnd() - .5) * 120, w * .7, y0 + (rnd() - .5) * 120, w + 20, y0 + (rnd() - .5) * 80); x.stroke(); }
  return cv;
}
function grainCanvases(count = 8, seed = 99, w = 540, h = 960) {
  const rnd = mulberry(seed), out = [];
  for (let f = 0; f < count; f++) {
    const cv = new OffscreenCanvas(w, h), x = cv.getContext('2d'), img = x.createImageData(w, h), d = img.data;
    for (let k = 0; k < d.length; k += 4) { const v = rnd() * 255; d[k] = d[k + 1] = d[k + 2] = v; d[k + 3] = 255; }
    x.putImageData(img, 0, 0); out.push(cv);
  }
  return out;
}

// ---------- palette (reference family + our one gold accent) ----------
const C = {
  ink: '#2a2018', ink2: '#1b170d', brown: '#3d3025', ochre: '#936e47', terra: '#802a22', terraD: '#601f21', sage: '#777e5b', teal: '#4a6e6a', cream: '#a79d7e',
  ivory: '#eadbb7', ivory2: '#d9c79f', gold: '#d8a443', goldL: '#f3cd7a', goldD: '#8a5f1f',
  oxblood: '#7a2a22', oxbloodD: '#5a1d18', indigo: '#2c3a62', indigoD: '#1f2947',
  horse: '#221d1f', ele: '#7b746b', eleD: '#5f5951',
};
const CLOTH = { // base, light, dark for block-print fabrics
  indigo: ['#2c3a62', '#d9b56a', '#1f2947'], oxblood: ['#7a2a22', '#d6a34a', '#5a1d18'], terracotta: ['#802a22', '#e0b25c', '#601f21'],
  teal: ['#3f625e', '#e2c27a', '#2c4643'], sage: ['#6b7252', '#efdcab', '#4e543b'], ochre: ['#936e47', '#f1d9a0', '#6d4f30'],
  cream: ['#d9c9a0', '#8a3127', '#b5a37a'], brown: ['#4a3a2a', '#d8a443', '#33281d'], black: ['#26211c', '#c9a050', '#16120e'], white: ['#e8dcc0', '#b9a57c', '#cdbd97'],
};
const SKIN = { light: '#d6ad84', fair: '#c99b70', medium: '#b48660', olive: '#a97852', brown: '#94643f', dark: '#6f4a30' };
function skinColor(v) { return SKIN[v] || (typeof v === 'string' && v[0] === '#' ? v : SKIN.fair); }
function shade(hex, f) { // f<0 darker, f>0 lighter
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, g = n >> 8 & 255, b = n & 255;
  if (f < 0) { r *= 1 + f; g *= 1 + f; b *= 1 + f; } else { r += (255 - r) * f; g += (255 - g) * f; b += (255 - b) * f; }
  return '#' + [r, g, b].map(v => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
}

// ---------- SVG defs registry (only the ids a bake references are emitted) ----------
const DEFS = {};
let TEX_URL = '';
function def(id, s) { DEFS[id] = s; }
function initDefs() {
  TEX_URL = paperTextureURL();
  def('tex', `<pattern id="tex" patternUnits="userSpaceOnUse" width="384" height="384"><image href="${TEX_URL}" width="384" height="384" opacity=".95"/></pattern>`);
  def('pinG', '<radialGradient id="pinG" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fbe2a0"/><stop offset=".45" stop-color="#d39b3c"/><stop offset="1" stop-color="#6e4513"/></radialGradient>');
  def('goldV', '<linearGradient id="goldV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1cd7c"/><stop offset=".55" stop-color="#c88f34"/><stop offset="1" stop-color="#8d5d1f"/></linearGradient>');
  def('bronze', '<linearGradient id="bronze" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0cf86"/><stop offset=".5" stop-color="#c58d3a"/><stop offset="1" stop-color="#7e521a"/></linearGradient>');
  def('steel', '<linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e4ddcb"/><stop offset=".5" stop-color="#bdb5a2"/><stop offset="1" stop-color="#8f8876"/></linearGradient>');
  def('moonG', '<radialGradient id="moonG" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#fff3d2"/><stop offset=".7" stop-color="#ecd7a6"/><stop offset="1" stop-color="#c9ab72"/></radialGradient>');
  def('flameG', '<linearGradient id="flameG" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e2762c"/><stop offset=".5" stop-color="#f3b148"/><stop offset="1" stop-color="#ffe7a0"/></linearGradient>');
  def('waterG', '<linearGradient id="waterG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a4f66"/><stop offset="1" stop-color="#1b3140"/></linearGradient>');
  // fixed patterns
  def('pScaleGold', `<pattern id="pScaleGold" patternUnits="userSpaceOnUse" width="16" height="12"><rect width="16" height="12" fill="#a9772c"/><path d="M0,0 A8,8 0 0 0 16,0" fill="#e2b45c" stroke="#5f3e12" stroke-width="1.2"/><path d="M-8,6 A8,8 0 0 0 8,6 M8,6 A8,8 0 0 0 24,6" fill="#d4a14a" stroke="#5f3e12" stroke-width="1.2"/></pattern>`);
  def('pLinen', '<pattern id="pLinen" patternUnits="userSpaceOnUse" width="10" height="10"><rect width="10" height="10" fill="#e3d2a9"/><path d="M0,5 H10 M5,0 V10" stroke="#c9b282" stroke-width=".8" opacity=".7"/></pattern>');
  def('pHair', '<pattern id="pHair" patternUnits="userSpaceOnUse" width="7" height="40" patternTransform="rotate(18)"><rect width="7" height="40" fill="#8c2a22"/><path d="M3.5,0 V40" stroke="#c4473a" stroke-width="1.4" opacity=".8"/></pattern>');
  def('pPlank', '<pattern id="pPlank" patternUnits="userSpaceOnUse" width="1080" height="46"><rect width="1080" height="46" fill="#2b1d12"/><path d="M0,45 H1080" stroke="#120b06" stroke-width="3"/><path d="M140,0 V46 M520,0 V46 M860,0 V46" stroke="#120b06" stroke-width="2.5"/></pattern>');
  def('pThatch', '<pattern id="pThatch" patternUnits="userSpaceOnUse" width="14" height="22"><rect width="14" height="22" fill="#9a7a45"/><path d="M2,0 L5,22 M8,0 L11,22" stroke="#6d5330" stroke-width="1.6"/><path d="M0,11 H14" stroke="#b89a5e" stroke-width="1"/></pattern>');
  def('pBrick', '<pattern id="pBrick" patternUnits="userSpaceOnUse" width="40" height="24"><rect width="40" height="24" fill="#a9895c"/><path d="M0,0 H40 M0,12 H40 M10,0 V12 M30,12 V24" stroke="#6e5434" stroke-width="1.6"/></pattern>');
  def('pBark', '<pattern id="pBark" patternUnits="userSpaceOnUse" width="16" height="30"><rect width="16" height="30" fill="#4a3624"/><path d="M4,0 C2,10 6,20 4,30 M11,0 C13,8 9,18 12,30" stroke="#2d2016" stroke-width="1.6" fill="none"/></pattern>');
  def('pCanvas', '<pattern id="pCanvas" patternUnits="userSpaceOnUse" width="30" height="30"><rect width="30" height="30" fill="#cdb98e"/><path d="M0,15 H30" stroke="#a8915f" stroke-width="2"/><path d="M15,0 V30" stroke="#b9a274" stroke-width="1"/></pattern>');
  def('pScaleRed', `<pattern id="pScaleRed" patternUnits="userSpaceOnUse" width="26" height="20"><rect width="26" height="20" fill="#5c1f1a"/><path d="M0,0 A13,13 0 0 0 26,0" fill="#7e2b23" stroke="#2a0f0b" stroke-width="1.4"/><path d="M-13,10 A13,13 0 0 0 13,10 M13,10 A13,13 0 0 0 39,10" fill="#8a3127" stroke="#2a0f0b" stroke-width="1.4"/><circle cx="13" cy="7" r="2.2" fill="#e8bb62"/><circle cx="0" cy="17" r="2.2" fill="#e8bb62"/><circle cx="26" cy="17" r="2.2" fill="#e8bb62"/></pattern>`);
  // filters (applied only at bake time, never per frame)
  def('psh', '<filter id="psh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>');
  def('soft6', '<filter id="soft6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>');
  def('soft20', '<filter id="soft20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>');
  def('haze', '<filter id="haze" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.6"/></filter>');
  def('sfx', `<filter id="sfx" x="-10%" y="-20%" width="120%" height="140%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="7" result="b"/><feOffset in="b" dx="6" dy="10" result="bo"/>
    <feFlood flood-color="#050302" flood-opacity=".32"/><feComposite in2="bo" operator="in" result="drop"/>
    <feOffset in="SourceAlpha" dx="2" dy="4" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/>
    <feGaussianBlur in="edge" stdDeviation="1.2" result="eb"/><feFlood flood-color="#ffdfa8" flood-opacity=".55"/><feComposite in2="eb" operator="in" result="rimc"/>
    <feComposite in="rimc" in2="SourceAlpha" operator="in" result="rim"/>
    <feMerge><feMergeNode in="drop"/><feMergeNode in="SourceGraphic"/><feMergeNode in="rim"/></feMerge></filter>`);
  def('fireHalo', '<radialGradient id="fireHalo"><stop offset="0" stop-color="#ffcf6e" stop-opacity=".75"/><stop offset=".4" stop-color="#f09a3a" stop-opacity=".25"/><stop offset="1" stop-color="#f09a3a" stop-opacity="0"/></radialGradient>');
}
// block-print fabric pattern, generated on demand per (kind, colour)
function fabric(kind = 'buti', color = 'indigo') {
  const [b, l, d] = CLOTH[color] || CLOTH.indigo; const id = `f_${kind}_${color}`;
  if (DEFS[id]) return `url(#${id})`;
  let s;
  if (kind === 'buti') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="34" height="34"><rect width="34" height="34" fill="${b}"/><g fill="${l}"><circle cx="8.5" cy="8.5" r="2.4"/><circle cx="8.5" cy="3.6" r="1.6"/><circle cx="8.5" cy="13.4" r="1.6"/><circle cx="3.6" cy="8.5" r="1.6"/><circle cx="13.4" cy="8.5" r="1.6"/></g><g fill="#e9dcb8" opacity=".8"><circle cx="25.5" cy="25.5" r="2.2"/><circle cx="25.5" cy="21" r="1.3"/><circle cx="25.5" cy="30" r="1.3"/><circle cx="21" cy="25.5" r="1.3"/><circle cx="30" cy="25.5" r="1.3"/></g></pattern>`;
  else if (kind === 'lozenge') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="28" height="28"><rect width="28" height="28" fill="${b}"/><path d="M14,2 L26,14 L14,26 L2,14 Z" fill="none" stroke="${l}" stroke-width="1.6"/><circle cx="14" cy="14" r="2.6" fill="#ead7a8"/></pattern>`;
  else if (kind === 'stripes') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="24" height="24"><rect width="24" height="24" fill="${b}"/><path d="M4,0 V24" stroke="${l}" stroke-width="3"/><path d="M12,0 V24" stroke="${d}" stroke-width="5"/><path d="M19,0 V24" stroke="${l}" stroke-width="1.2" stroke-dasharray="2 3"/></pattern>`;
  else if (kind === 'checks') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="26" height="26"><rect width="26" height="26" fill="${b}"/><path d="M0,6.5 H26 M0,19.5 H26" stroke="${d}" stroke-width="6" opacity=".8"/><path d="M6.5,0 V26 M19.5,0 V26" stroke="${d}" stroke-width="6" opacity=".55"/><path d="M0,13 H26 M13,0 V26" stroke="${l}" stroke-width="1.2" opacity=".8"/></pattern>`;
  else if (kind === 'leaf') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="36" height="36"><rect width="36" height="36" fill="${b}"/><path d="M9,4 C15,8 15,16 9,20 C3,16 3,8 9,4 Z M27,22 C33,26 33,34 27,38 C21,34 21,26 27,22 Z M27,-14 C33,-10 33,-2 27,2 C21,-2 21,-10 27,-14 Z" fill="${l}" opacity=".9"/><path d="M9,5 V19 M27,23 V37" stroke="${d}" stroke-width="1"/></pattern>`;
  else if (kind === 'scale') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="26" height="20"><rect width="26" height="20" fill="${d}"/><path d="M0,0 A13,13 0 0 0 26,0" fill="${b}" stroke="#1a0f0b" stroke-width="1.4"/><path d="M-13,10 A13,13 0 0 0 13,10 M13,10 A13,13 0 0 0 39,10" fill="${shade(b, .08)}" stroke="#1a0f0b" stroke-width="1.4"/><circle cx="13" cy="7" r="2.2" fill="${l}"/><circle cx="0" cy="17" r="2.2" fill="${l}"/><circle cx="26" cy="17" r="2.2" fill="${l}"/></pattern>`;
  else if (kind === 'dots') s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="18" height="18"><rect width="18" height="18" fill="${b}"/><circle cx="4.5" cy="4.5" r="2" fill="${l}"/><circle cx="13.5" cy="13.5" r="2" fill="${l}" opacity=".7"/></pattern>`;
  else s = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="12" height="12"><rect width="12" height="12" fill="${b}"/><path d="M0,6 H12" stroke="${d}" stroke-width=".8" opacity=".5"/></pattern>`;
  def(id, s); return `url(#${id})`;
}
function defsFor(svg) {
  const seen = new Set(), out = []; const re = /url\(#([\w-]+)\)/g;
  const visit = str => { let m; const r = new RegExp(re.source, 'g'); while ((m = r.exec(str))) { const id = m[1]; if (seen.has(id) || !DEFS[id]) continue; seen.add(id); out.push(DEFS[id]); visit(DEFS[id]); } };
  visit(svg); return out.join('');
}

// ---------- SVG piece helpers ----------
let UID = 0; const uid = p => `${p}${++UID}`;
let SHX = 5; // baked piece-shadow x offset; flipped while baking a mirrored puppet
const EDGE = '#2a2018';
// one cut-out card: soft shadow on what is behind, card edge, colour, trim, paper tooth, dark contour
function piece(d, fill, o = {}) {
  const ew = o.ew ?? 3.2;
  let s = '';
  if (o.sh !== false) s += `<path d="${d}" transform="translate(${SHX * (o.shs ?? 1)},${7 * (o.shs ?? 1)})" fill="#0b0704" opacity="${o.sho ?? .4}" filter="url(#psh)"/>`;
  if (o.card !== false) s += `<path d="${d}" fill="none" stroke="${o.card ?? '#cdb78a'}" stroke-width="${o.cw ?? 7}" stroke-linejoin="round"/>`;
  s += `<path d="${d}" fill="${fill}"/>`;
  if (o.trim) { const id = uid('cp'); s += `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="none" stroke="${o.trim}" stroke-width="${o.tw ?? 7}" clip-path="url(#${id})"/>`; if (o.dots) s += `<path d="${d}" fill="none" stroke="${o.dots}" stroke-width="2.6" stroke-dasharray="0.1 9" stroke-linecap="round" clip-path="url(#${id})"/>`; }
  if (o.extra) s += o.extra;
  if (o.tex !== false) s += `<path d="${d}" fill="url(#tex)" opacity="${o.to ?? 1}"/>`;
  s += `<path d="${d}" fill="none" stroke="${o.edge ?? EDGE}" stroke-width="${ew}" stroke-linejoin="round"/>`;
  return s;
}
function cap(L, w1, w2) { const a = w1 / 2, b = w2 / 2; return `M${-a},0 A${a},${a} 0 0 1 ${a},0 L${b},${L} A${b},${b} 0 0 1 ${-b},${L} Z`; }
function pin(x, y, r = 9) {
  return `<g><circle cx="${x + 1.5}" cy="${y + 2.5}" r="${r}" fill="#000" opacity=".45" filter="url(#psh)"/>` +
    `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#pinG)" stroke="#3b2608" stroke-width="1.6"/>` +
    `<circle cx="${x}" cy="${y}" r="${r * .62}" fill="none" stroke="#7a5214" stroke-width="1" opacity=".8"/>` +
    `<path d="M${x - r * .35},${y + r * .1} L${x + r * .35},${y - r * .1}" stroke="#3b2608" stroke-width="1.6" stroke-linecap="round"/>` +
    `<circle cx="${x - r * .38}" cy="${y - r * .4}" r="${r * .22}" fill="#fff6d6" opacity=".85"/></g>`;
}
function stringLine(x, y0, y1, o = .55) {
  return `<line x1="${r1(x)}" y1="${r1(y0)}" x2="${r1(x)}" y2="${r1(y1)}" stroke="#e8d4a6" stroke-width="1.6" opacity="${o}"/><line x1="${r1(x + 1.2)}" y1="${r1(y0)}" x2="${r1(x + 1.2)}" y2="${r1(y1)}" stroke="#000" stroke-width="1" opacity=".35"/>`;
}
function star(cx, cy, R, r, n, rot = -90) {
  let d = ''; for (let i = 0; i < n * 2; i++) { const a = (rot + i * 180 / n) * Math.PI / 180, rr = i % 2 ? r : R; d += (i ? 'L' : 'M') + r1(cx + Math.cos(a) * rr) + ',' + r1(cy + Math.sin(a) * rr); }
  return d + 'Z';
}
function ell(cx, cy, rx, ry) { return `M${r1(cx - rx)},${r1(cy)} A${r1(rx)},${r1(ry)} 0 1 0 ${r1(cx + rx)},${r1(cy)} A${r1(rx)},${r1(ry)} 0 1 0 ${r1(cx - rx)},${r1(cy)} Z`; }

// ---------- rig nodes ----------
// J: rotating joint (pivot px,py, rest angle a); A: SVG art; T: static transform; L: live canvas draw; K: screen anchor
const J = (name, px, py, a, kids) => ({ k: 'J', name, px, py, a: a || 0, kids: kids.filter(Boolean) });
const A = svg => ({ k: 'A', svg });
const T = (dx, dy, kids, sx = 1, sy = sx) => ({ k: 'T', m: [sx, 0, 0, sy, dx, dy], kids: kids.filter(Boolean) });
const Lv = (draw, name) => ({ k: 'L', draw, name });
const K = (name, x, y, r = 60) => ({ k: 'K', name, x, y, r });

// ---------- 2D affine helpers ----------
const MI = [1, 0, 0, 1, 0, 0];
function mmul(m, n) { return [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]]; }
function mapp(m, x, y) { return [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]]; }
function mscale(m) { return Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2])); }
function jointM(px, py, a, x = 0, y = 0, sx = 1, sy = 1) {
  const r = a * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  // translate(px+x,py+y) rotate(a) scale(sx,sy) translate(-px,-py)
  const m = [c * sx, s * sx, -s * sy, c * sy, 0, 0];
  m[4] = px + x - (m[0] * px + m[2] * py); m[5] = py + y - (m[1] * px + m[3] * py);
  return m;
}

// ---------- baking: compile a tree, measure, pack into atlases, rasterise once ----------
let MEASURE = null;
function measureRoot() {
  if (!MEASURE) { MEASURE = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); MEASURE.setAttribute('width', '10'); MEASURE.setAttribute('height', '10'); MEASURE.style.cssText = 'position:absolute;left:-9999px;top:0;visibility:hidden'; document.body.appendChild(MEASURE); }
  return MEASURE;
}
// merge runs of consecutive art leaves into sprite jobs
function compileTree(nodes, scale, jobs, pad) {
  const out = []; let buf = [];
  const flush = () => { if (buf.length) { const job = { svg: buf.join(''), scale, pad }; jobs.push(job); out.push({ k: 'S', job }); buf = []; } };
  for (const n of nodes) {
    if (!n) continue;
    if (n.k === 'A') { buf.push(n.svg); continue; }
    flush();
    if (n.k === 'J') out.push({ ...n, kids: compileTree(n.kids, scale, jobs, pad) });
    else if (n.k === 'T') out.push({ ...n, kids: compileTree(n.kids, scale * mscale(n.m), jobs, pad) });
    else out.push(n);
  }
  flush(); return out;
}
const BAKE_STATS = { bakes: 0, ms: 0, px: 0 };
async function bakeTree(nodes, density, pad = 30) {
  const t0 = performance.now();
  const jobs = [], tree = compileTree(nodes, 1, jobs, pad);
  if (!jobs.length) return tree;
  // measure
  const root = measureRoot();
  root.innerHTML = jobs.map((j, i) => `<g id="mz${i}">${j.svg}</g>`).join('');
  jobs.forEach((j, i) => {
    let b; try { b = root.querySelector('#mz' + i).getBBox(); } catch (e) { b = { x: 0, y: 0, width: 0, height: 0 }; }
    const p = j.pad; j.bx = b.x - p; j.by = b.y - p; j.bw = Math.max(1, b.width + 2 * p); j.bh = Math.max(1, b.height + 2 * p);
    j.d = Math.min(density * j.scale, 4096 / Math.max(j.bw, j.bh)) / j.scale; // px per local unit
    j.pw = Math.ceil(j.bw * j.d * j.scale); j.ph = Math.ceil(j.bh * j.d * j.scale);
  });
  root.innerHTML = '';
  // shelf-pack into pages of at most 4096 x 4096
  const MAXW = 4096, MAXH = 4096, pages = [];
  const order = jobs.slice().sort((a, b) => b.ph - a.ph);
  let page = null, x = 0, y = 0, rowH = 0;
  const newPage = () => { page = { jobs: [], w: 0, h: 0 }; pages.push(page); x = 0; y = 0; rowH = 0; };
  newPage();
  for (const j of order) {
    if (x + j.pw > MAXW) { x = 0; y += rowH + 2; rowH = 0; }
    if (y + j.ph > MAXH) newPage();
    j.page = page; j.sx = x; j.sy = y; page.jobs.push(j);
    x += j.pw + 2; rowH = Math.max(rowH, j.ph); page.w = Math.max(page.w, x); page.h = Math.max(page.h, y + j.ph);
  }
  for (const pg of pages) {
    const body = pg.jobs.map(j => { const k = j.d * j.scale; return `<g transform="translate(${j.sx},${j.sy}) scale(${k}) translate(${-j.bx},${-j.by})">${j.svg}</g>`; }).join('');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${pg.w}" height="${pg.h}" viewBox="0 0 ${pg.w} ${pg.h}"><defs>${defsFor(body)}</defs>${body}</svg>`;
    const url = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
    const img = new Image(); img.src = url;
    try { await img.decode(); } catch (e) { console.warn('bake decode failed', e && e.message); }
    const cv = new OffscreenCanvas(Math.max(1, pg.w), Math.max(1, pg.h)); cv.getContext('2d').drawImage(img, 0, 0);
    URL.revokeObjectURL(url);
    for (const j of pg.jobs) j.src = cv;
    BAKE_STATS.px += pg.w * pg.h;
  }
  for (const j of jobs) delete j.svg;
  BAKE_STATS.bakes++; BAKE_STATS.ms += performance.now() - t0;
  return tree;
}

// ---------- per-frame drawing of a compiled tree ----------
let BB = null; // when set, drawTree grows this screen-space bbox [x0,y0,x1,y1]
let PARTS = null; // when set, drawTree also lists the screen-space bbox of every drawn part (caption placement)
// pose: { jointName: angle | {a,x,y,sx,sy,o} };  rec: anchors are written here in screen space
function drawTree(ctx, nodes, m, pose, alpha, rec) {
  for (const n of nodes) {
    if (n.k === 'S') {
      const j = n.job; if (!j.src) continue;
      ctx.setTransform(m[0], m[1], m[2], m[3], m[4], m[5]); ctx.globalAlpha = alpha;
      ctx.drawImage(j.src, j.sx, j.sy, j.pw, j.ph, j.bx, j.by, j.bw, j.bh);
      if (BB) for (const [px, py] of [[j.bx, j.by], [j.bx + j.bw, j.by], [j.bx, j.by + j.bh], [j.bx + j.bw, j.by + j.bh]]) { const x = m[0] * px + m[2] * py + m[4], y = m[1] * px + m[3] * py + m[5]; if (x < BB[0]) BB[0] = x; if (y < BB[1]) BB[1] = y; if (x > BB[2]) BB[2] = x; if (y > BB[3]) BB[3] = y; }
      if (PARTS && alpha > .2) { const b = [Infinity, Infinity, -Infinity, -Infinity]; for (const [px, py] of [[j.bx, j.by], [j.bx + j.bw, j.by], [j.bx, j.by + j.bh], [j.bx + j.bw, j.by + j.bh]]) { const x = m[0] * px + m[2] * py + m[4], y = m[1] * px + m[3] * py + m[5]; if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (x > b[2]) b[2] = x; if (y > b[3]) b[3] = y; } PARTS.push(b); }
    } else if (n.k === 'J') {
      const p = pose[n.name]; let mm, al = alpha;
      if (p == null) mm = n.a ? jointM(n.px, n.py, n.a) : null;
      else if (typeof p === 'number') mm = jointM(n.px, n.py, p);
      else { mm = jointM(n.px, n.py, p.a ?? n.a, p.x || 0, p.y || 0, p.sx ?? 1, p.sy ?? 1); if (p.o != null) al *= p.o; }
      if (al <= 0.003) continue;
      drawTree(ctx, n.kids, mm ? mmul(m, mm) : m, pose, al, rec);
    } else if (n.k === 'T') drawTree(ctx, n.kids, mmul(m, n.m), pose, alpha, rec);
    else if (n.k === 'L') { ctx.setTransform(m[0], m[1], m[2], m[3], m[4], m[5]); ctx.globalAlpha = alpha; n.draw(ctx, pose, m); }
    else if (n.k === 'K') { if (rec) { const [x, y] = mapp(m, n.x, n.y); (rec[n.name] = rec[n.name] || []).push({ x, y, r: n.r * mscale(m), a: alpha }); } }
  }
}
