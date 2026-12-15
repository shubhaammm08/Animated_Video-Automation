"""
100% Open-Source Hot-Swappable Character Renderer for Project 28 (Rajasthan UCC Bill 2026):
- Reads `cast` (CHAR_A / CHAR_B -> character_id / sprite_dir) from timing.json
- Loads modular 4-layer characters from characters.js (Conspiracy Pigeon vs Living Bronze Statue)
- Virtual Camera Rig: WIDE (1.00), PUNCH_LEFT/RIGHT (1.22 -> 1.26), EXTREME_SHOCK (1.42)
- Spring-animated PiP Receipt Stickers (jail_rule, parents_notice, tribal_exempt, terms_apply)
- LAW REPORT #407 badge + Y=1400 stage-floor mask + single-line 3-word captions at Y=1520px
"""
import argparse
import json
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
LORE_PATH = os.path.join(BASE_DIR, "lore.json")
CHARS_JS = os.path.join(BASE_DIR, "characters.js")
STAGE_HTML = os.path.join(BASE_DIR, "stage.html")
RENDERS_DIR = os.path.join(BASE_DIR, "renders", "final")
FINAL_MP4 = os.path.join(RENDERS_DIR, "rajasthan-ucc-hotswap-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #F4EDE0; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 56px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #000000;
    stroke-width: 12px;
    stroke-linejoin: round;
    letter-spacing: 0.5px;
  }
  .upa-title {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 31px;
    text-anchor: middle;
    fill: #1E2022;
  }
  .upa-body {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 37px;
    text-anchor: middle;
    fill: #F4EDE0;
  }
  .lore-txt {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 25px;
    text-anchor: middle;
  }
  .cover-title {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 80px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #1E2022;
    stroke-width: 18px;
    stroke-linejoin: round;
  }
</style>
<script src="characters.js"></script>
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="pipShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#000000" flood-opacity="0.35"/>
    </filter>
  </defs>
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#F4EDE0"/>
    <rect x="-40" y="170" width="520" height="1230" fill="#EAE0CC"/>
    <circle cx="820" cy="460" r="240" fill="#E0A526" opacity="0.22"/>
    <rect x="0" y="1350" width="1080" height="570" fill="#4E6E44" opacity="0.16"/>
    <rect x="0" y="1400" width="1080" height="520" fill="#1E2022"/>
  </g>

  <g id="camWorld">
    <g id="ambientLayer"></g>
    <g id="diagramLayer"></g>
    <g id="charLayer"></g>
    <g id="pipLayer"></g>
  </g>

  <rect id="hitFlash" width="1080" height="1920" fill="#FFFDF5" opacity="0" pointer-events="none"/>
  <g id="hudLayer"></g>
  <g id="captionLayer"></g>
</svg>

<script>
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(n);
  return n;
}

function easeOutBack(t) {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}

function drawAmbientBG(parent, t) {
  const seeds = [[140, 620, 0.7], [310, 480, 1.1], [540, 740, 0.9], [720, 560, 1.3], [910, 680, 0.8], [240, 960, 1.0], [840, 940, 1.2]];
  seeds.forEach(([bx, by, spd], i) => {
    const px = bx + Math.sin(t * spd + i) * 18;
    const py = by - ((t * 16 * spd + i * 40) % 180);
    el("circle", {cx: px, cy: py, r: 4 + (i % 3), fill: "#E0A526", opacity: 0.22}, parent);
  });
}

function drawUPABoard(parent, topLabel, mainTxt, accentCol) {
  const g = el("g", {}, parent);
  el("rect", {x: 110, y: 275, width: 860, height: 275, rx: 14, fill: "#E0A526"}, g);
  el("rect", {x: 132, y: 297, width: 816, height: 231, rx: 10, fill: "#1E2022"}, g);
  el("rect", {x: 170, y: 250, width: 740, height: 54, rx: 10, fill: accentCol}, g);
  const tt = el("text", {x: 540, y: 288, class: "upa-title"}, g);
  tt.textContent = topLabel;
  const mt = el("text", {x: 540, y: 440, class: "upa-body"}, g);
  mt.textContent = mainTxt;
}

function drawPipSticker(parent, propName, progress, speaker) {
  if (!propName || progress <= 0) return;
  const s = 0.88 * Math.max(0.01, easeOutBack(Math.min(1.0, progress * 3.5)));
  const cx = (speaker === "CHAR_B") ? 300 : 780;
  const cy = 650;
  const g = el("g", {
    transform: `translate(${cx}, ${cy}) rotate(-7) scale(${s})`,
    filter: "url(#pipShadow)"
  }, parent);
  el("rect", {x: -130, y: -120, width: 260, height: 240, rx: 16, fill: "#FFFFFF"}, g);
  el("rect", {x: -116, y: -106, width: 232, height: 170, rx: 10, fill: "#1E2022"}, g);
  let label = "LAW FACT";
  if (propName === "jail_rule") {
    label = "3-MONTH JAIL";
    for (let bx = -75; bx <= 75; bx += 30) {
      el("line", {x1: bx, y1: -90, x2: bx, y2: 48, stroke: "#95A5A6", "stroke-width": 8}, g);
    }
    const t1 = el("text", {x: 0, y: -10, class: "upa-body", style: "font-size:28px; fill:#D9534F;"}, g);
    t1.textContent = "UNREGISTERED";
  } else if (propName === "parents_notice") {
    label = "PARENTS NOTICE";
    el("rect", {x: -75, y: -62, width: 150, height: 96, rx: 8, fill: "#E0A526"}, g);
    el("polyline", {points: "-75,-62 0,-8 75,-62", fill: "none", stroke: "#1E2022", "stroke-width": 6}, g);
  } else if (propName === "tribal_exempt") {
    label = "TRIBAL EXEMPT";
    const t1 = el("text", {x: 0, y: -32, class: "upa-body", style: "font-size:28px; fill:#74C69D;"}, g);
    t1.textContent = "ST EXEMPTED";
    const t2 = el("text", {x: 0, y: 14, class: "upa-body", style: "font-size:24px; fill:#E0A526;"}, g);
    t2.textContent = "STATE-WISE UCC";
  } else {
    label = "T&C APPLY*";
    const t1 = el("text", {x: 0, y: -16, class: "upa-body", style: "font-size:44px; fill:#E0A526;"}, g);
    t1.textContent = "*T&C";
  }
  const lb = el("text", {x: 0, y: 102, class: "lore-txt", fill: "#1E2022"}, g);
  lb.textContent = label;
}

function drawLoreBadge(parent, lore, isVerdict) {
  const g = el("g", {transform: "translate(840, 74)"}, parent);
  el("rect", {x: -195, y: -32, width: 390, height: 64, rx: 14, fill: isVerdict ? "#D9534F" : "#1E2022", stroke: "#E0A526", "stroke-width": 4}, g);
  const txt = el("text", {x: 0, y: 10, class: "lore-txt", fill: "#FFFFFF"}, g);
  txt.textContent = isVerdict ? "VERDICT: T&C APPLY" : `${lore.series_title} #${lore.episode_number} | UCC`;
}

function rmsToMouthState(rmsVal) {
  if (rmsVal < 0.06) return 0;
  if (rmsVal < 0.24) return 1;
  return 2;
}

function renderHotSwappedChar(charCfg, opts) {
  const fn = window.CHAR_REGISTRY[charCfg.character_id] || window.CHAR_REGISTRY.sprite_fallback;
  return fn(el, Object.assign({}, opts, {spriteDir: charCfg.sprite_dir}));
}

window.renderFrame = function(state) {
  const t = state.t;
  const revT = state.reveal_t;
  const dtRev = t - revT;

  const ambLayer = document.getElementById("ambientLayer");
  const diagLayer = document.getElementById("diagramLayer");
  const charLayer = document.getElementById("charLayer");
  const pipLayer = document.getElementById("pipLayer");
  const hudLayer = document.getElementById("hudLayer");
  const capLayer = document.getElementById("captionLayer");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  ambLayer.innerHTML = "";
  diagLayer.innerHTML = "";
  charLayer.innerHTML = "";
  pipLayer.innerHTML = "";
  hudLayer.innerHTML = "";
  capLayer.innerHTML = "";

  drawAmbientBG(ambLayer, t);

  const bMod = t % 3.4;
  const blink = (bMod < 0.10) ? 0.12 : 1.0;

  const spk = state.activeSpeaker;
  let leftScale = 1.0, leftOp = 0.92, leftDy = 0;
  let rightScale = 1.0, rightOp = 0.92, rightDy = 0;

  if (state.inDeadpan) {
    if (spk === "CHAR_A") { leftScale = 1.06; leftOp = 1.0; leftDy = -4; rightScale = 0.95; rightOp = 0.72; }
    else { rightScale = 1.06; rightOp = 1.0; rightDy = -4; leftScale = 0.95; leftOp = 0.72; }
  } else if (spk === "CHAR_A") {
    leftScale = 1.06; leftOp = 1.0; leftDy = -4;
    rightScale = 0.95; rightOp = 0.72;
  } else if (spk === "CHAR_B") {
    rightScale = 1.06; rightOp = 1.0; rightDy = -4;
    leftScale = 0.95; leftOp = 0.72;
  }

  const mState = rmsToMouthState(state.rms);
  const leftMouth = (spk === "CHAR_A" && !state.inDeadpan) ? mState : 0;
  const rightMouth = (spk === "CHAR_B" && !state.inDeadpan) ? mState : 0;
  const leftTilt = (spk === "CHAR_A" && !state.inDeadpan && state.rms > 0.35) ? state.rms * 3.5 * Math.sin(2 * Math.PI * 6.0 * t) : 0;
  const rightTilt = (spk === "CHAR_B" && !state.inDeadpan && state.rms > 0.35) ? state.rms * 3.5 * Math.sin(2 * Math.PI * 6.0 * t) : 0;

  const leftBob = 3.0 * Math.sin(2 * Math.PI * 1.4 * t);
  const rightBob = 3.0 * Math.sin(2 * Math.PI * 1.4 * t + 1.5);

  const castA = state.cast.CHAR_A;
  const castB = state.cast.CHAR_B;

  if (state.isCover) {
    drawUPABoard(diagLayer, "RAJASTHAN UCC BILL 2026", "LIVE-IN JAIL RULE?!", "#E0A526");
    charLayer.appendChild(renderHotSwappedChar(castA, {x: 295, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, eyesShock: true, t: 1}));
    charLayer.appendChild(renderHotSwappedChar(castB, {x: 785, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, smugBrows: true, t: 1}));
    const t1 = el("text", {x: 540, y: 140, class: "cover-title", fill: "#E0A526"}, capLayer);
    t1.textContent = "LAW REPORT #407";
  } else {
    drawUPABoard(diagLayer, state.cardTop, state.cardMain, state.cardAccent);
    charLayer.appendChild(renderHotSwappedChar(castA, {
      x: 295, y: 1020 + leftDy + leftBob, scale: leftScale, opacity: leftOp,
      mouthState: leftMouth, blink, headTilt: leftTilt,
      eyesShock: (!state.inDeadpan && (state.sceneRole === "hook_ucc" || state.sceneRole === "chara_age_q")),
      eyesUnimpressed: (state.inDeadpan || state.sceneRole === "chara_sarcasm" || state.sceneRole === "finale_chara"), t
    }));
    charLayer.appendChild(renderHotSwappedChar(castB, {
      x: 785, y: 1020 + rightDy + rightBob, scale: rightScale, opacity: rightOp,
      mouthState: rightMouth, blink, headTilt: rightTilt,
      readingScanner: (spk === "CHAR_B"),
      smugBrows: (spk === "CHAR_B" && state.sceneRole !== "charb_exempt"), t
    }));

    if (state.pipProp) {
      drawPipSticker(pipLayer, state.pipProp, state.pipProg || 0, spk);
    }
    if (state.lore) {
      drawLoreBadge(hudLayer, state.lore, state.sceneRole === "finale_chara" || state.sceneRole === "finale_loop");
    }
    el("rect", {x: 0, y: 1400, width: 1080, height: 520, fill: "#1E2022"}, hudLayer);
  }

  if (!state.isCover) {
    if (state.shotMode === "EXTREME_SHOCK") {
      const cx = (spk === "CHAR_A") ? 295 : 785;
      camWorld.setAttribute("transform", `translate(${cx}, 860) scale(1.42) translate(-${cx}, -860)`);
    } else if (state.shotMode === "PUNCH_LEFT") {
      const s = 1.15 + 0.08 * Math.min(1, state.shotProg || 0);
      camWorld.setAttribute("transform", `translate(330, 920) scale(${s}) translate(-330, -920)`);
    } else if (state.shotMode === "PUNCH_RIGHT") {
      const s = 1.22 + 0.04 * Math.min(1, state.shotProg || 0);
      camWorld.setAttribute("transform", `translate(750, 920) scale(${s}) translate(-750, -920)`);
    } else {
      camWorld.setAttribute("transform", "");
    }
  } else {
    camWorld.setAttribute("transform", "");
  }

  if (!state.isCover && dtRev >= 0 && dtRev < 0.14) {
    hitFlash.setAttribute("opacity", dtRev < 0.07 ? "0.52" : "0");
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  if (!state.isCover && state.captionWords && state.captionWords.length > 0) {
    const cg = el("g", {}, capLayer);
    const txt = el("text", {x: 540, y: 1520, class: "cap-text"}, cg);
    state.captionWords.forEach((w, idx) => {
      const isSpoken = (t >= w.start && t <= w.end);
      const sp = el("tspan", {fill: isSpoken ? "#FFE600" : "#FFFFFF"}, txt);
      sp.textContent = (idx > 0 ? " " : "") + w.word;
    });
  }
};
</script>
</body>
</html>
"""


def get_chunk_for_time(scenes, t):
    for sc in scenes:
        if sc["scene_start"] <= t <= sc["scene_end"]:
            words = sc["words"]
            for i in range(0, len(words), 3):
                chunk = words[i : i + 3]
                c_start = chunk[0]["start"]
                c_end = chunk[-1]["end"] + 0.14
                if c_start <= t <= c_end:
                    return sc, chunk, c_start
            return sc, [], t
    return scenes[-1], [], t


def eval_visual_cues(visual_cues, sc, t):
    in_deadpan, deadpan_prog = False, 0.0
    pip_prop, pip_prog = "", 0.0
    for vc in visual_cues:
        if vc["start_s"] <= t <= vc["end_s"]:
            prog = (t - vc["start_s"]) / max(0.1, vc["end_s"] - vc["start_s"])
            ctype = vc.get("type")
            if ctype == "DEADPAN_STARE":
                in_deadpan, deadpan_prog = True, prog
            elif ctype == "PIP_STICKER":
                pip_prop, pip_prog = vc.get("prop", ""), prog

    sc_elapsed = t - sc["scene_start"]
    sc_dur = max(0.1, sc["scene_dur"])
    shot_mode, shot_prog = "WIDE", 0.0
    if in_deadpan or sc["role"] == "charb_exempt":
        shot_mode = "EXTREME_SHOCK"
    elif sc["role"] == "hook_ucc":
        shot_mode = "PUNCH_LEFT"
        shot_prog = sc_elapsed / sc_dur
    elif sc["speaker"] == "CHAR_B" and sc_dur > 2.2 and sc_elapsed > 0.7:
        shot_mode = "PUNCH_RIGHT"
        shot_prog = (sc_elapsed - 0.7) / max(0.5, sc_dur - 0.7)
    elif sc["speaker"] == "CHAR_A" and sc_dur > 2.2 and sc_elapsed > 0.7:
        shot_mode = "PUNCH_LEFT"
        shot_prog = (sc_elapsed - 0.7) / max(0.5, sc_dur - 0.7)

    return in_deadpan, deadpan_prog, pip_prop, pip_prog, shot_mode, shot_prog


def stitch_qa_sheet(frame_paths, out_path):
    subprocess.run(
        [
            "ffmpeg", "-y",
            *[arg for p in frame_paths for arg in ("-i", p)],
            "-filter_complex",
            "xstack=inputs=12:layout=0_0|w0_0|w0+w1_0|w0+w1+w2_0|w0+w1+w2+w3_0|w0+w1+w2+w3+w4_0|0_h0|w0_h0|w0+w1_h0|w0+w1+w2_h0|w0+w1+w2+w3_h0|w0+w1+w2+w3+w4_h0,scale=1920:-1",
            out_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa-only", action="store_true")
    args = parser.parse_args()

    os.makedirs(RENDERS_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)
    with open(LORE_PATH, "r", encoding="utf-8") as f:
        lore = json.load(f)

    with open(STAGE_HTML, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    total_dur = timing["total_duration"]
    fps = timing["fps"]
    reveal_t = timing["reveal_t"]
    cast = timing["cast"]
    scenes = timing["scenes"]
    visual_cues = timing.get("visual_cues", [])
    rms_arr = timing["lip_sync_rms"]
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        if args.qa_only:
            qa_times = [round(total_dur * (i + 0.5) / 12.0, 2) for i in range(12)]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                in_d, dp, pp, pprog, sm, sp = eval_visual_cues(visual_cues, sc, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "reveal_t": reveal_t, "rms": rms_arr[fidx],
                        "cast": cast,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "cardTop": sc["card_top"], "cardMain": sc["card_main"], "cardAccent": sc["card_accent"],
                        "inDeadpan": in_d, "deadpanProg": dp,
                        "pipProp": pp, "pipProg": pprog,
                        "shotMode": sm, "shotProg": sp,
                        "lore": lore,
                        "captionWords": chunk, "chunkStart": c_start, "isCover": False,
                    },
                )
                fp = os.path.join(RENDERS_DIR, f"_qa_{idx:02d}.png")
                page.screenshot(path=fp)
                tmp_frames.append(fp)

            stitch_qa_sheet(tmp_frames, PRE_QA_PNG)
            for fp in tmp_frames:
                os.remove(fp)

            page.evaluate(
                "(s) => window.renderFrame(s)",
                {"t": reveal_t, "reveal_t": reveal_t, "rms": 0.0, "cast": cast, "sceneRole": "finale", "activeSpeaker": "CHAR_A", "captionWords": [], "chunkStart": 0, "isCover": True},
            )
            page.screenshot(path=COVER_PNG)
            browser.close()
            print(f"Pre-render QA saved: {PRE_QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
            "-i", timing["master_wav"],
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0", "-preset", "medium", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            FINAL_MP4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
            for fidx in range(n_frames):
                t = fidx / fps
                rms = rms_arr[min(fidx, len(rms_arr) - 1)]
                sc, chunk, c_start = get_chunk_for_time(scenes, t)
                in_d, dp, pp, pprog, sm, sp = eval_visual_cues(visual_cues, sc, t)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": t, "reveal_t": reveal_t, "rms": rms,
                        "cast": cast,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "cardTop": sc["card_top"], "cardMain": sc["card_main"], "cardAccent": sc["card_accent"],
                        "inDeadpan": in_d, "deadpanProg": dp,
                        "pipProp": pp, "pipProg": pprog,
                        "shotMode": sm, "shotProg": sp,
                        "lore": lore,
                        "captionWords": chunk, "chunkStart": c_start, "isCover": False,
                    },
                )
                proc.stdin.write(page.screenshot(type="png"))
            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(f"FFmpeg failed ({ret}); see {FFMPEG_LOG}")

        browser.close()
        print(f"Rendered {n_frames} frames -> {FINAL_MP4}")


if __name__ == "__main__":
    main()
