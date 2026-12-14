"""
Render 41.31s @MythologyRetold-x8r Style Short using HTML5/SVG + Playwright Chromium:
- True SVG Bezier curves, linear/radial gradients, soft drop shadows & vertical
  split-tone lighting matching @MythologyRetold-x8r keyframes_sheet.png
- Real articulated mace-swing -> pillar smash -> flying debris -> splitting pillar
- Non-clashing Lower-Third (y=1580) Big Bold English Word-Pop Captions
"""
import json
import math
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "narasimha-mythology-retold-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_lower_third_ass(timing: dict) -> None:
    """Big Bold English Word-Pop Captions in Lower-Third Safe Zone (y=1580, zero character clash)."""
    header = """[Script Info]
Title: Narasimha SVG - Lower-Third English Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LowerBig,Poppins,68,&H00FFFFFF,&H00FFFFFF,&H0006040C,&H00000000,-1,0,0,0,100,100,1,0,1,8,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        words = sc["words"]
        chunks = [words[i : i + 3] for i in range(0, len(words), 3)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.14
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038D4FF&\\fscx116\\fscy116\\t(0,80,\\fscx105\\fscy105)}}{item['word']}{{\\r}}"
                        )
                    elif item["is_power"]:
                        parts.append(f"{{\\c&H0078E5FF&}}{item['word']}{{\\r}}")
                    else:
                        parts.append(item["word"])
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},LowerBig,,0,0,0,,{{\\pos(540,1600)}}{' '.join(parts)}"
                )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { width: 1080px; height: 1920px; overflow: hidden; background: #0a0d22; }
  svg { width: 1080px; height: 1920px; display: block; }
</style>
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="glowBg" cx="50%" cy="42%" r="55%">
      <stop id="gStop1" offset="0%" stop-color="#3a68d8" stop-opacity="0.95"/>
      <stop id="gStop2" offset="55%" stop-color="#141c48" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#070918" stop-opacity="1"/>
    </radialGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffe57f"/>
      <stop offset="50%" stop-color="#ffb300"/>
      <stop offset="100%" stop-color="#c67100"/>
    </linearGradient>
    <linearGradient id="pillarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6d4c41"/>
      <stop offset="50%" stop-color="#4e342e"/>
      <stop offset="100%" stop-color="#2c1b18"/>
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="16" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="rightHalf"><rect x="0" y="-600" width="500" height="1400"/></clipPath>
  </defs>
  <rect width="1080" height="1920" fill="url(#glowBg)"/>
  <g id="skyBands" opacity="0.12">
    <path d="M0,340 Q360,260 720,350 T1080,310 L1080,1920 L0,1920 Z" fill="#ffffff"/>
    <path d="M0,620 Q340,560 700,640 T1080,590 L1080,1920 L0,1920 Z" fill="#ffffff"/>
  </g>
  <g id="stars"></g>
  <g id="archway" style="display:none">
    <rect x="0" y="200" width="150" height="1720" fill="#0d1128"/>
    <rect x="930" y="200" width="150" height="1720" fill="#0d1128"/>
    <path d="M210,1750 L210,560 A330,330 0 0,1 870,560 L870,1750" fill="none" stroke="url(#goldGrad)" stroke-width="14"/>
    <path d="M225,1750 L225,560 A315,315 0 0,1 855,560 L855,1750 Z" fill="#ffb74d" fill-opacity="0.14"/>
  </g>
  <g id="haloGroup"></g>
  <g id="pillarLeft"><rect x="475" y="280" width="65" height="1460" fill="url(#pillarGrad)"/></g>
  <g id="pillarRight"><rect x="540" y="280" width="65" height="1460" fill="#3e2723"/></g>
  <path id="cracks" d="" fill="none" stroke="#ffd54f" stroke-width="8" filter="url(#softGlow)" style="display:none"/>
  <g id="debris"></g>
  <g id="cast"></g>
  <rect id="flash" width="1080" height="1920" fill="#fff5d6" opacity="0"/>
</svg>
<script>
function charSVG(opts) {
  const {cx, cy, s, skin, cloth, lion, namaste, tear, blink, mouth, maceAngle} = opts;
  const mane = lion ? Array.from({length:16}, (_,i)=>{
    const a = -Math.PI*1.15 + (i/15)*Math.PI*1.3;
    const x1 = Math.cos(a)*205, y1 = -160 + Math.sin(a)*220;
    const x2 = Math.cos(a+0.2)*150, y2 = -160 + Math.sin(a+0.2)*160;
    return `<polygon points="0,-150 ${x1},${y1} ${x2},${y2}" fill="${x1<0?'#ffb300':'#b26a00'}"/>`;
  }).join('') : '';

  const eyeR = blink ? 'ry="2"' : 'ry="10"';
  const tearEl = tear ? `<line x1="-45" y1="-152" x2="-45" y2="${-142 + (opts.t*70)%48}" stroke="#b3e5fc" stroke-width="4" stroke-linecap="round"/>` : '';
  const mouthEl = mouth > 0.14
    ? `<ellipse cx="0" cy="-94" rx="18" ry="${4 + 14*mouth}" fill="#2b090d"/>`
    : `<path d="M-18,-94 Q0,-86 18,-94" fill="none" stroke="#1b0c14" stroke-width="4" stroke-linecap="round"/>`;

  const namasteEl = namaste ? `
    <polygon points="-24,210 0,125 0,210" fill="${skin}"/>
    <polygon points="0,125 24,210 0,210" fill="${skin}" opacity="0.65"/>` : '';

  const maceEl = maceAngle !== null ? `
    <g transform="translate(135,60) rotate(${maceAngle})">
      <path d="M0,0 L70,-75 L125,-180" fill="none" stroke="${skin}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="125" y1="-180" x2="125" y2="-330" stroke="url(#goldGrad)" stroke-width="12" stroke-linecap="round"/>
      <circle cx="125" cy="-350" r="34" fill="url(#goldGrad)"/>
    </g>` : '';

  const beads = Array.from({length:11}, (_,i)=>{
    const a = 0.35 + (i/10)*(Math.PI - 0.7);
    return `<circle cx="${Math.cos(a)*92}" cy="${28 + Math.sin(a)*68}" r="7" fill="#7f2b14"/>`;
  }).join('');

  return `<g transform="translate(${cx},${cy}) scale(${s})">
    ${mane}
    <g>
      <path d="M-155,40 L155,40 L195,380 L-195,380 Z" fill="${skin}"/>
      <path d="M-125,65 L-15,65 L-28,145 Z" fill="#000" opacity="0.12"/>
      <path d="M125,65 L15,65 L28,145 Z" fill="#000" opacity="0.18"/>
      <line x1="-95" y1="28" x2="135" y2="370" stroke="#fff3e0" stroke-width="6"/>
      <polygon points="-150,45 -65,45 165,380 75,380" fill="${cloth}"/>
      <line x1="-30" y1="108" x2="30" y2="108" stroke="#f5f8ff" stroke-width="4"/>
      <line x1="-30" y1="124" x2="30" y2="124" stroke="#f5f8ff" stroke-width="4"/>
      <line x1="-30" y1="140" x2="30" y2="140" stroke="#f5f8ff" stroke-width="4"/>
      <rect x="-38" y="-45" width="76" height="75" fill="${skin}"/>
      ${beads}
      <path d="M0,-275 L-95,-230 L-102,-132 L-58,-58 L0,-32 L58,-58 L102,-132 L95,-230 Z" fill="${skin}"/>
      <polygon points="0,-420 -75,-265 0,-255 75,-265" fill="url(#goldGrad)"/>
      <polygon points="-8,-246 8,-246 0,-202" fill="#fff3e0"/>
      <ellipse cx="-46" cy="-174" rx="20" ${eyeR} fill="#fffde7"/>
      <ellipse cx="46" cy="-174" rx="20" ${eyeR} fill="#fffde7"/>
      ${blink ? '' : `<circle cx="-46" cy="-174" r="7" fill="${lion?'#ffab00':'#181018'}"/><circle cx="46" cy="-174" r="7" fill="${lion?'#ffab00':'#181018'}"/>`}
      <path d="M-70,-196 Q-46,-208 -22,-194" fill="none" stroke="#180c18" stroke-width="6" stroke-linecap="round"/>
      <path d="M22,-194 Q46,-208 70,-196" fill="none" stroke="#180c18" stroke-width="6" stroke-linecap="round"/>
      ${tearEl}
      ${mouthEl}
    </g>
    <g clip-path="url(#rightHalf)">
      <path d="M-155,40 L155,40 L195,380 L-195,380 Z" fill="#070410" opacity="0.36"/>
      <rect x="-38" y="-45" width="76" height="75" fill="#070410" opacity="0.36"/>
      <path d="M0,-275 L-95,-230 L-102,-132 L-58,-58 L0,-32 L58,-58 L102,-132 L95,-230 Z" fill="#070410" opacity="0.36"/>
      <polygon points="0,-420 -75,-265 0,-255 75,-265" fill="#070410" opacity="0.36"/>
    </g>
    <line x1="-185" y1="155" x2="-142" y2="155" stroke="url(#goldGrad)" stroke-width="12"/>
    <line x1="142" y1="155" x2="185" y2="155" stroke="url(#goldGrad)" stroke-width="12"/>
    <circle cx="-104" cy="-136" r="14" fill="none" stroke="url(#goldGrad)" stroke-width="5"/>
    <circle cx="104" cy="-136" r="14" fill="none" stroke="url(#goldGrad)" stroke-width="5"/>
    ${namasteEl}
    ${maceEl}
  </g>`;
}

window.renderFrame = function(state) {
  document.getElementById('gStop1').setAttribute('stop-color', state.glowColor);
  document.getElementById('gStop2').setAttribute('stop-color', state.midColor);
  document.getElementById('archway').style.display = state.arch ? 'block' : 'none';
  document.getElementById('pillarLeft').style.display = state.pillar ? 'block' : 'none';
  document.getElementById('pillarRight').style.display = state.pillar ? 'block' : 'none';
  document.getElementById('pillarLeft').setAttribute('transform', `translate(${-340*state.split},0)`);
  document.getElementById('pillarRight').setAttribute('transform', `translate(${340*state.split},0)`);

  const cr = document.getElementById('cracks');
  if (state.crack > 0.02) {
    cr.style.display = 'block';
    cr.setAttribute('d', `M540,1150 L515,960 L565,780 L525,${780 - 380*state.crack}`);
  } else { cr.style.display = 'none'; }

  let debHtml = '';
  if (state.crack > 0.05) {
    for (let i=0;i<8;i++) {
      const a = (i/8)*Math.PI*2;
      const d = 240*state.crack;
      const dx = 540 + Math.cos(a)*d, dy = 980 + Math.sin(a)*d + 120*state.crack*state.crack;
      debHtml += `<polygon points="${dx-14},${dy-10} ${dx+16},${dy-4} ${dx+6},${dy+16}" fill="#795548" stroke="#1a0e0a" stroke-width="2"/>`;
    }
  }
  document.getElementById('debris').innerHTML = debHtml;

  let haloHtml = '';
  if (state.halo) {
    for (let k=0;k<4;k++) {
      const r = 210 + ((state.t*55 + k*90)%340);
      const op = Math.max(0, 0.55*(1 - (r-210)/340));
      haloHtml += `<circle cx="${state.hx}" cy="${state.hy}" r="${r}" fill="none" stroke="${state.haloColor}" stroke-width="4" opacity="${op}"/>`;
    }
  }
  document.getElementById('haloGroup').innerHTML = haloHtml;
  document.getElementById('cast').innerHTML = state.chars.map(charSVG).join('');
  document.getElementById('flash').setAttribute('opacity', state.flash);
};
</script>
</body>
</html>"""


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_lower_third_ass(timing)
    html_path = os.path.join(BASE_DIR, "stage.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]
    rms_arr = timing["lip_sync_rms"]

    ass_esc = ASS_PATH.replace("\\", "/").replace(":", "\\:")
    fonts_esc = FONTS_DIR.replace("\\", "/").replace(":", "\\:")
    vf = f"subtitles='{ass_esc}':fontsdir='{fonts_esc}'"

    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS),
        "-i", "-",
        "-i", timing["master_wav"],
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", f"{total_dur:.3f}",
        OUT_MP4,
    ]

    print(f"Rendering {total_frames} SVG frames ({total_dur:.2f}s @ {FPS}fps) via Playwright -> {OUT_MP4}")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        page.goto("file:///" + html_path.replace("\\", "/"))

        with open(LOG_PATH, "w", encoding="utf-8") as log_f:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_f)
            try:
                for fidx in range(total_frames):
                    t = fidx / FPS
                    mouth = rms_arr[fidx] if fidx < len(rms_arr) else 0.0
                    blink = (t % 3.2) < 0.14

                    cur_idx = 0
                    for idx, sc in enumerate(scenes):
                        if t >= sc["scene_start"]:
                            cur_idx = idx
                    sc = scenes[cur_idx]
                    sid = sc["id"]
                    p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                    dt_hit = t - impact_t
                    flash = max(0.0, 0.85 * (1.0 - dt_hit / 0.18)) if 0.0 <= dt_hit <= 0.18 else 0.0

                    pals = {
                        1: ("#3a68d8", "#141c48", "#64b5f6"),
                        2: ("#e65100", "#311b47", "#ffb74d"),
                        3: ("#00838f", "#0d2238", "#4dd0e1"),
                        4: ("#ffb300", "#3e1c0a", "#ffe082"),
                        5: ("#ab47bc", "#1c0e38", "#f48fb1"),
                    }
                    gc, mc, hc = pals[sid]
                    state = {"t": t, "glowColor": gc, "midColor": mc, "haloColor": hc, "arch": False, "pillar": False, "split": 0.0, "crack": 0.0, "halo": True, "hx": 540, "hy": 820, "flash": flash, "chars": []}

                    h_skin, h_cloth = "#a94438", "#d89c28"
                    p_skin, p_cloth = "#4a8fe7", "#ffca28"
                    n_skin, n_cloth = "#f6a623", "#c62828"

                    if sid == 1:
                        state["chars"] = [{"cx": 540, "cy": 1000, "s": 1.25 + 0.08*p, "skin": h_skin, "cloth": h_cloth, "lion": False, "namaste": False, "tear": False, "blink": blink, "mouth": mouth, "maceAngle": None, "t": t}]
                    elif sid == 2:
                        state["arch"] = True; state["pillar"] = True; state["halo"] = False
                        state["chars"] = [
                            {"cx": 760, "cy": 1060, "s": 0.88, "skin": h_skin, "cloth": h_cloth, "lion": False, "namaste": False, "tear": False, "blink": blink, "mouth": mouth, "maceAngle": -35*min(1.0, p*1.5), "t": t},
                            {"cx": 300, "cy": 1160, "s": 0.72, "skin": p_skin, "cloth": p_cloth, "lion": False, "namaste": True, "tear": True, "blink": blink, "mouth": 0.0, "maceAngle": None, "t": t},
                        ]
                    elif sid == 3:
                        if p < 0.48:
                            state["chars"] = [{"cx": 540, "cy": 1000, "s": 1.22 + 0.08*p, "skin": p_skin, "cloth": p_cloth, "lion": False, "namaste": True, "tear": True, "blink": blink, "mouth": mouth, "maceAngle": None, "t": t}]
                        else:
                            sp = (p - 0.48) / 0.52
                            ang = -45 - 35*min(1.0, sp*2.0) if sp < 0.5 else -80 + 115*min(1.0, (sp-0.5)*2.5)
                            state["arch"] = True; state["pillar"] = True; state["halo"] = False
                            state["crack"] = max(0.0, (sp - 0.55) / 0.45)
                            state["chars"] = [{"cx": 730, "cy": 1040, "s": 0.98, "skin": h_skin, "cloth": h_cloth, "lion": False, "namaste": False, "tear": False, "blink": blink, "mouth": 0.0, "maceAngle": ang, "t": t}]
                    elif sid == 4:
                        state["arch"] = True; state["pillar"] = True
                        state["split"] = min(1.0, p * 2.2)
                        state["chars"] = [{"cx": 540, "cy": 1000, "s": 0.95 + 0.35*min(1.0, p*1.8), "skin": n_skin, "cloth": n_cloth, "lion": True, "namaste": False, "tear": False, "blink": blink, "mouth": mouth, "maceAngle": None, "t": t}]
                    else:
                        state["hy"] = 760
                        state["chars"] = [
                            {"cx": 540, "cy": 840, "s": 1.02, "skin": n_skin, "cloth": n_cloth, "lion": True, "namaste": False, "tear": False, "blink": blink, "mouth": 0.0, "maceAngle": None, "t": t},
                            {"cx": 540, "cy": 1240, "s": 0.65, "skin": p_skin, "cloth": p_cloth, "lion": False, "namaste": True, "tear": False, "blink": blink, "mouth": mouth, "maceAngle": None, "t": t},
                        ]

                    page.evaluate("s => window.renderFrame(s)", state)
                    png_bytes = page.screenshot(type="png")
                    proc.stdin.write(png_bytes)
                    if fidx % 150 == 0:
                        print(f"  Frame {fidx}/{total_frames} ({100.0 * fidx / total_frames:.0f}%)", flush=True)
            finally:
                proc.stdin.close()
            ret = proc.wait()
        browser.close()

    if ret != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {ret}; see {LOG_PATH}")
    print("Render complete:", OUT_MP4)


if __name__ == "__main__":
    main()
