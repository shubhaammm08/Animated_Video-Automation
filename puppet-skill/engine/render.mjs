#!/usr/bin/env node
// puppet-stage renderer: plan.json -> silent H.264 MP4 (and/or storyboard stills).
// usage: node render.mjs plan.json --out film_silent.mp4 [--size 9x16|16x9] [--stills N] [--workers K]
//        [--from S] [--to S] [--shot ID] [--quality 0.94] [--no-video] [--crf 21] [--maxrate 4M ("0" = no cap)] [--preset medium]
// Encoder default (tested 2026-12-04 on a 12 s dark night segment): x264 preset medium, CRF 21, capped at 4 Mbit/s with a 1x bufsize,
// yuv420p, BT.709 range/matrix/primaries/transfer set on the frames (ffmpeg 9 drops output-only tags). The paper grain costs ~15 Mbit/s uncapped, so the cap sets the size: ~28 MB video for 54 s (+1.7 MB audio). Grain softens slightly at 100% in dark skies, no banding; --maxrate 6M keeps more grain (~42 MB).
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..'); // puppet-stage/ (serves engine/ and library/)

// ---------- encoder defaults (see header) ----------
const ENC = { crf: 21, maxrate: '4M', buf: 1 }; // buf = bufsize as a multiple of maxrate (1x keeps each worker segment's start burst small)
function scaleRate(r, k) { // '4.5M' x 2 -> '9M'; '4500k' x 2 -> '9000k'; a plain number is bits/s
  const m = /^([\d.]+)\s*([kKmM]?)$/.exec(String(r));
  if (!m) { console.error(`bad --maxrate "${r}" (use e.g. 4.5M or 4500k)`); process.exit(2); }
  return String(Math.round(+m[1] * k * 1000) / 1000) + m[2];
}

// ---------- args ----------
const argv = process.argv.slice(2);
const opt = { workers: 3, quality: .94 };
const pos = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i], nx = () => argv[++i];
  if (a === '--out') opt.out = nx(); else if (a === '--size') opt.size = nx(); else if (a === '--workers') opt.workers = +nx();
  else if (a === '--stills') { const v = argv[i + 1]; opt.stills = v && /^\d+$/.test(v) ? +nx() : 1; }
  else if (a === '--from') opt.from = +nx(); else if (a === '--to') opt.to = +nx(); else if (a === '--shot') opt.shot = nx();
  else if (a === '--sheet-png') opt.sheetPng = true; else if (a === '--cols') opt.cols = +nx(); else if (a === '--thumb') opt.thumb = +nx();
  else if (a === '--crf') opt.crf = +nx(); else if (a === '--maxrate') opt.maxrate = nx(); else if (a === '--preset') opt.preset = nx();
  else if (a === '--quality') opt.quality = +nx(); else if (a === '--no-video') opt.noVideo = true; else if (a === '--chrome') opt.chrome = nx();
  else if (a === '-h' || a === '--help') { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 4).join('\n')); process.exit(0); }
  else pos.push(a);
}
if (!pos[0]) { console.error('usage: node render.mjs plan.json --out film_silent.mp4 [--size 9x16|16x9] [--stills N] [--workers K]'); process.exit(2); }
const planPath = path.resolve(pos[0]);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const size = opt.size || (plan.format === '16x9' ? '16x9' : '9x16');
const outPath = path.resolve(opt.out || path.join(path.dirname(planPath), 'film_silent.mp4'));
const outDir = path.dirname(outPath); fs.mkdirSync(outDir, { recursive: true });

// ---------- playwright + chrome ----------
// order: PUPPET_STAGE_NODE_MODULES, engine/node_modules (from engine/package.json: `npm install` in engine/),
// normal Node resolution, then the global npm root. playwright-core is enough (we launch an existing Chrome/Chromium).
function findPlaywright() {
  const tryReq = rq => { for (const name of ['playwright-core', 'playwright']) { try { return rq(name); } catch (e) { } } return null; };
  const reqs = [process.env.PUPPET_STAGE_NODE_MODULES, path.join(HERE, 'node_modules')].filter(Boolean).map(d => createRequire(path.join(d, 'x.js')));
  reqs.push(createRequire(import.meta.url));
  for (const rq of reqs) { const m = tryReq(rq); if (m) return m; }
  try { const g = spawnSync('npm root -g', { encoding: 'utf8', shell: true, timeout: 15000 }); const d = (g.stdout || '').trim(); if (d) { const m = tryReq(createRequire(path.join(d, 'x.js'))); if (m) return m; } } catch (e) { }
  console.error('playwright not found. Run `npm install` inside engine/ (puppet-stage/engine/package.json),\nor set PUPPET_STAGE_NODE_MODULES to a node_modules folder that has playwright-core.'); process.exit(3);
}
function findChrome() {
  const home = os.homedir(), c = [opt.chrome, process.env.PUPPET_STAGE_CHROME, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
  try { for (const d of fs.readdirSync(path.join(home, 'AppData/Local/ms-playwright')).filter(d => /^chromium-\d+$/.test(d)).sort().reverse()) c.push(path.join(home, 'AppData/Local/ms-playwright', d, 'chrome-win64/chrome.exe'), path.join(home, 'AppData/Local/ms-playwright', d, 'chrome-win/chrome.exe')); } catch (e) { }
  c.push('/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome');
  return c.filter(Boolean).find(p => { try { return fs.existsSync(p); } catch (e) { return false; } });
}
const { chromium } = findPlaywright();
const chromePath = findChrome();
const FFMPEG = process.env.FFMPEG || 'ffmpeg';

// ---------- local server: serves the engine, receives frames ----------
const sinks = new Map(); // worker id -> writable (ffmpeg stdin)
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  if (req.method === 'POST' && u.pathname === '/frame') {
    const w = +u.searchParams.get('w'), sink = sinks.get(w), chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => { const buf = Buffer.concat(chunks); if (sink && !sink.destroyed) { if (!sink.write(buf)) sink.once('drain', () => res.end('ok')); else res.end('ok'); } else res.end('ok'); });
    return;
  }
  if (u.pathname === '/plan.json') { res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify(plan)); return; }
  if (u.pathname === '/favicon.ico') { res.writeHead(204); res.end(); return; }
  const fp = path.join(ROOT, decodeURIComponent(u.pathname)); if (!fp.startsWith(ROOT) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': MIME[path.extname(fp)] || 'application/octet-stream' }); fs.createReadStream(fp).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

async function openPage(browser) {
  const ctx = await browser.newContext({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('  page error:', m.text()); });
  page.on('pageerror', e => console.log('  page exception:', e.message));
  await page.goto(BASE + '/' + path.basename(HERE) + '/stage.html'); // engine/ or a copy such as engine-myth/
  await page.waitForFunction('window.PS && window.PS.load', null, { timeout: 60000 });
  const info = await page.evaluate(async ([p, s]) => await PS.load(p, s), [plan, size]);
  return { page, info };
}
const launch = () => chromium.launch({ executablePath: chromePath, args: ['--allow-file-access-from-files', '--hide-scrollbars', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-renderer-backgrounding', '--disable-background-timer-throttling'] });
const fmtMs = v => v.toFixed(1);
const T0 = Date.now();
console.log(`puppet-stage: ${path.basename(planPath)}  size ${size}  chrome ${chromePath ? path.basename(path.dirname(chromePath)) : 'bundled'}`);

// ---------- stills / storyboard ----------
const browsers = [];
try {
  const main = await launch(); browsers.push(main);
  const { page, info } = await openPage(main);
  if (info.warnings.length) console.log('  warnings:\n   - ' + info.warnings.join('\n   - '));
  if (info.fonts) console.log('  fonts loaded: ' + Object.entries(info.fonts).map(([k, v]) => `${k} ${v ? 'yes' : 'NO'}`).join(', '));
  console.log(`  ${info.shots.length} shots, ${info.duration.toFixed(2)} s, ${info.frames} frames @ ${info.fps} fps, ${info.W}x${info.H}`);

  if (opt.stills || opt.shot) {
    const sdir = opt.shot ? outDir : path.join(outDir, 'storyboard'); fs.mkdirSync(sdir, { recursive: true });
    const idxs = opt.shot ? [info.shots.findIndex(s => s.id === opt.shot)] : info.shots.map((_, i) => i);
    if (idxs[0] < 0) { console.error(`shot ${opt.shot} not found`); process.exit(4); }
    const per = Math.max(1, opt.stills || 1), frames = [], labels = [];
    for (const i of idxs) {
      const s = info.shots[i], d = s.end - s.start;
      for (let k = 0; k < per; k++) {
        const f = per === 1 ? await page.evaluate(async j => await PS.goodFrame(j), i) : Math.min(info.frames - 1, Math.round((s.start + d * (k + .5) / per) * info.fps));
        frames.push(f); labels.push(s.label ? `${s.id}|${s.label}` : `${s.id}  ${(f / info.fps).toFixed(2)}s`);
      }
    }
    const t1 = Date.now();
    for (let k = 0; k < frames.length; k++) {
      const url = await page.evaluate(async f => await PS.still(f), frames[k]);
      const name = opt.shot ? `${path.basename(outPath, path.extname(outPath))}_${opt.shot}_${size}.png` : `${labels[k].split(/[ |]/)[0]}${per > 1 ? '_' + (k % per + 1) : ''}.png`;
      fs.writeFileSync(path.join(sdir, name), Buffer.from(url.split(',')[1], 'base64'));
    }
    if (!opt.shot) {
      const cols = opt.cols || (size === '16x9' ? 4 : 6), tw = opt.thumb || (size === '16x9' ? 420 : 300);
      const sheetName = opt.sheetPng ? 'storyboard.png' : 'storyboard.jpg';
      const sheet = await page.evaluate(async ([f, c, w, l, ty]) => await PS.sheet(f, c, w, l, ty), [frames, cols, tw, labels, opt.sheetPng ? 'image/png' : 'image/jpeg']);
      fs.writeFileSync(path.join(outDir, sheetName), Buffer.from(sheet.split(',')[1], 'base64'));
      console.log(`  storyboard: ${frames.length} stills -> ${path.join(outDir, sheetName)} (${((Date.now() - t1) / 1000).toFixed(1)} s)`);
    } else console.log(`  still -> ${path.join(sdir, `${path.basename(outPath, path.extname(outPath))}_${opt.shot}_${size}.png`)}`);
    { const late = (await page.evaluate(() => PS.warnings)).filter(w => !info.warnings.includes(w)); // shots build lazily: report their warnings too
      if (late.length) { console.log('  warnings (while building shots):\n   - ' + late.join('\n   - ')); info.warnings.push(...late); } }
    if (opt.shot || opt.noVideo || (opt.stills && !opt.out)) { await main.close(); server.close(); process.exit(0); }
  }
  await page.context().close();

  // ---------- video: K workers, contiguous ranges, one ffmpeg segment each ----------
  const f0 = Math.max(0, Math.round((opt.from ?? 0) * info.fps)), f1 = Math.min(info.frames, Math.round((opt.to ?? info.duration) * info.fps));
  const total = f1 - f0, K = Math.max(1, Math.min(opt.workers || 3, Math.ceil(total / 30)));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pstage-'));
  const ranges = []; for (let k = 0; k < K; k++) ranges.push([f0 + Math.round(total * k / K), f0 + Math.round(total * (k + 1) / K)]);
  console.log(`  rendering frames ${f0}..${f1 - 1} (${total}) with ${K} worker(s)`);
  const tR = Date.now();
  const results = await Promise.all(ranges.map(async ([a, b], k) => {
    const br = k === 0 ? main : await launch(); if (k) browsers.push(br);
    const { page: pg } = await openPage(br);
    const seg = path.join(tmp, `seg${k}.mp4`);
    const ff = spawn(FFMPEG, ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(info.fps), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709', '-c:v', 'libx264', '-preset', opt.preset || process.env.PUPPET_STAGE_X264 || 'medium', '-crf', String(opt.crf ?? ENC.crf), ...(String(opt.maxrate) === '0' ? [] : ['-maxrate', opt.maxrate || ENC.maxrate, '-bufsize', scaleRate(opt.maxrate || ENC.maxrate, ENC.buf)]), '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', String(info.fps), '-movflags', '+faststart', seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    sinks.set(k, ff.stdin);
    const done = new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg exit ' + c))));
    const tp = Date.now(); const prep = await pg.evaluate(async ([a, b]) => await PS.prepare(a, b), [a, b]);
    console.log(`  worker ${k}: ready in ${((Date.now() - tR) / 1000).toFixed(1)} s (bake ${(prep.ms / 1000).toFixed(1)} s)`);
    const r = await pg.evaluate(async ([a, b, url, q]) => await PS.run(a, b, url, q), [a, b, `${BASE}/frame?w=${k}`, opt.quality]);
    const tf = Date.now(); ff.stdin.end(); await done; r.ffTail = Date.now() - tf;
    console.log(`  worker ${k}: ${r.frames} frames, draw ${fmtMs(r.renderMs / r.frames)} ms/f, gpu+jpeg ${fmtMs(r.encMs / r.frames)} ms/f, wall ${fmtMs(r.wallMs / r.frames)} ms/f, ffmpeg tail ${(r.ffTail / 1000).toFixed(1)} s`);
    return { seg, ...r };
  }));
  const wall = (Date.now() - tR) / 1000;
  const list = path.join(tmp, 'list.txt'); fs.writeFileSync(list, results.map(r => `file '${r.seg.replace(/\\/g, '/')}'`).join('\n'));
  const cc = spawnSync(FFMPEG, ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', outPath], { stdio: 'inherit' });
  if (cc.status !== 0) throw new Error('concat failed');
  fs.rmSync(tmp, { recursive: true, force: true });
  const drawAvg = results.reduce((s, r) => s + r.renderMs, 0) / total, perFrame = results.reduce((s, r) => s + r.wallMs, 0) / total;
  console.log(`  TIMING: draw ${fmtMs(drawAvg)} ms/frame, per-worker wall ${fmtMs(perFrame)} ms/frame, effective ${fmtMs(wall * 1000 / total)} ms/frame with ${K} workers (${wall.toFixed(1)} s for ${(total / info.fps).toFixed(1)} s of film)`);
  console.log(`  wrote ${outPath}  (total ${((Date.now() - T0) / 1000).toFixed(1)} s)`);
} catch (e) {
  console.error('render failed:', e && e.stack || e); process.exitCode = 1;
} finally {
  for (const b of browsers) await b.close().catch(() => { });
  server.close();
}
