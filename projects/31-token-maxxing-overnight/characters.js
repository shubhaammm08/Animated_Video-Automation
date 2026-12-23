// Layered 2.5x Anime Sprite Character Registry for Project 30: Darling in the DevOps
// Style: Darling in the Franxx (Masayoshi Tanaka / Shigeto Koyama / Hiroyuki Imaishi cues)
// Zero Two & Hiro: 1000x1400 RGBA layered anime sprites in assets/characters/ aligned to [-200, -270, 400, 560].
// Strelizia: preserved byte-for-byte from baseline.

window.CHAR_SPRITE_PATHS = [
  "assets/characters/zero_two/hair_back.png",
  "assets/characters/zero_two/body_normal.png",
  "assets/characters/zero_two/head_base.png",
  "assets/characters/zero_two/eyes_normal.png",
  "assets/characters/zero_two/eyes_blink.png",
  "assets/characters/zero_two/eyes_blank_stare.png",
  "assets/characters/zero_two/mouth_closed.png",
  "assets/characters/zero_two/mouth_half.png",
  "assets/characters/zero_two/mouth_open.png",
  "assets/characters/zero_two/mouth_blank.png",
  "assets/characters/zero_two/hair_front_horns.png",
  "assets/characters/zero_two/sunglasses.png",
  "assets/characters/zero_two/prop_hand.png",
  "assets/characters/hiro/hair_back.png",
  "assets/characters/hiro/body_normal.png",
  "assets/characters/hiro/body_slump.png",
  "assets/characters/hiro/head_base.png",
  "assets/characters/hiro/eyes_normal.png",
  "assets/characters/hiro/eyes_blink.png",
  "assets/characters/hiro/eyes_twitch.png",
  "assets/characters/hiro/mouth_closed.png",
  "assets/characters/hiro/mouth_half.png",
  "assets/characters/hiro/mouth_open.png",
  "assets/characters/hiro/hair_front.png",
  "assets/characters/hiro/prop_hand.png"
];

function _spriteImg(el, href, parent, visible) {
  const attrs = {
    x: -200,
    y: -270,
    width: 400,
    height: 560,
    href: href,
    preserveAspectRatio: "none"
  };
  if (visible === false) attrs.display = "none";
  return el("image", attrs, parent);
}

function _buildZeroTwoRig(el, parent) {
  const g = el("g", {transform: "translate(510,1040) scale(2.05)"}, parent);
  const hairBack = _spriteImg(el, "assets/characters/zero_two/hair_back.png", g, true);
  const bodyNormal = _spriteImg(el, "assets/characters/zero_two/body_normal.png", g, true);

  const headG = el("g", {transform: "translate(0,-68) rotate(0) translate(0,68)"}, g);
  _spriteImg(el, "assets/characters/zero_two/head_base.png", headG, true);

  const eyesNormal = _spriteImg(el, "assets/characters/zero_two/eyes_normal.png", headG, true);
  const eyesBlink = _spriteImg(el, "assets/characters/zero_two/eyes_blink.png", headG, false);
  const eyesBlank = _spriteImg(el, "assets/characters/zero_two/eyes_blank_stare.png", headG, false);

  const mouthClosed = _spriteImg(el, "assets/characters/zero_two/mouth_closed.png", headG, true);
  const mouthHalf = _spriteImg(el, "assets/characters/zero_two/mouth_half.png", headG, false);
  const mouthOpen = _spriteImg(el, "assets/characters/zero_two/mouth_open.png", headG, false);
  const mouthBlank = _spriteImg(el, "assets/characters/zero_two/mouth_blank.png", headG, false);

  _spriteImg(el, "assets/characters/zero_two/hair_front_horns.png", headG, true);
  const sgG = el("g", {transform: "translate(0, 0)"}, headG);
  _spriteImg(el, "assets/characters/zero_two/sunglasses.png", sgG, true);

  const propG = el("g", {transform: "translate(0, 0)"}, g);
  _spriteImg(el, "assets/characters/zero_two/prop_hand.png", propG, true);

  return {
    root: g,
    hairBack,
    bodyNormal,
    headG,
    eyesNormal,
    eyesBlink,
    eyesBlank,
    mouthClosed,
    mouthHalf,
    mouthOpen,
    mouthBlank,
    sgG,
    propG
  };
}

function _applyZeroTwoState(rig, opts) {
  const t = opts.t || 0;
  const talkBob = (opts.mouthState > 0) ? -3 : 0;
  const pushedDown = Boolean(opts.sunglassesPushedDown || t <= 8.0);
  const blankStare = Boolean(opts.blankStare);
  const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
  const isBlinking = !blankStare && blinkScale < 0.5;

  rig.root.setAttribute("transform", `translate(${opts.x},${opts.y}) scale(${opts.scale})`);
  rig.root.setAttribute("opacity", opts.opacity !== undefined ? opts.opacity : 1);

  rig.headG.setAttribute("transform", `translate(0,-68) rotate(${opts.headTilt || 0}) translate(0,${68 + talkBob})`);

  rig.eyesBlank.setAttribute("display", blankStare ? "inline" : "none");
  rig.eyesBlink.setAttribute("display", (!blankStare && isBlinking) ? "inline" : "none");
  rig.eyesNormal.setAttribute("display", (!blankStare && !isBlinking) ? "inline" : "none");

  const ms = opts.mouthState || 0;
  rig.mouthBlank.setAttribute("display", blankStare ? "inline" : "none");
  rig.mouthClosed.setAttribute("display", (!blankStare && ms === 0) ? "inline" : "none");
  rig.mouthHalf.setAttribute("display", (!blankStare && ms === 1) ? "inline" : "none");
  rig.mouthOpen.setAttribute("display", (!blankStare && ms === 2) ? "inline" : "none");

  rig.sgG.setAttribute("transform", `translate(0, ${pushedDown ? 15 : 0})`);
  rig.propG.setAttribute("transform", `translate(0, ${(talkBob * 0.5).toFixed(2)})`);
}

function _buildHiroRig(el, parent) {
  const g = el("g", {transform: "translate(570,1040) scale(2.05)"}, parent);
  const hairBack = _spriteImg(el, "assets/characters/hiro/hair_back.png", g, true);
  const bodyNormal = _spriteImg(el, "assets/characters/hiro/body_normal.png", g, true);
  const bodySlump = _spriteImg(el, "assets/characters/hiro/body_slump.png", g, false);

  const headG = el("g", {transform: "translate(0,-68) rotate(0) translate(0,68)"}, g);
  _spriteImg(el, "assets/characters/hiro/head_base.png", headG, true);

  const eyeJitterG = el("g", {transform: "translate(0,0)"}, headG);
  const eyesNormal = _spriteImg(el, "assets/characters/hiro/eyes_normal.png", eyeJitterG, true);
  const eyesBlink = _spriteImg(el, "assets/characters/hiro/eyes_blink.png", eyeJitterG, false);
  const eyesTwitch = _spriteImg(el, "assets/characters/hiro/eyes_twitch.png", eyeJitterG, false);

  const mouthClosed = _spriteImg(el, "assets/characters/hiro/mouth_closed.png", headG, true);
  const mouthHalf = _spriteImg(el, "assets/characters/hiro/mouth_half.png", headG, false);
  const mouthOpen = _spriteImg(el, "assets/characters/hiro/mouth_open.png", headG, false);

  _spriteImg(el, "assets/characters/hiro/hair_front.png", headG, true);

  const veinG = el("g", {transform: "translate(-44, -146)", display: "none"}, headG);
  el("path", {
    d: "M-8,-4 Q-2,-2 -4,-10 M8,-4 Q2,-2 4,-10 M-8,4 Q-2,2 -4,10 M8,4 Q2,2 4,10",
    fill: "none",
    stroke: "#EF4444",
    "stroke-width": 3,
    "stroke-linecap": "round"
  }, veinG);

  const propG = el("g", {transform: "translate(0, 0)"}, g);
  const steamG = el("g", {transform: "translate(-70, 90)"}, propG);
  const steamPaths = [];
  for (let i = 0; i < 3; i++) {
    steamPaths.push(el("path", {
      d: "M0,-58 Q-6,-70 4,-82",
      fill: "none",
      stroke: "#E2E8F0",
      "stroke-width": 3.2,
      "stroke-linecap": "round",
      opacity: 0.45
    }, steamG));
  }
  _spriteImg(el, "assets/characters/hiro/prop_hand.png", propG, true);

  return {
    root: g,
    hairBack,
    bodyNormal,
    bodySlump,
    headG,
    eyeJitterG,
    eyesNormal,
    eyesBlink,
    eyesTwitch,
    mouthClosed,
    mouthHalf,
    mouthOpen,
    veinG,
    propG,
    steamPaths
  };
}

function _applyHiroState(rig, opts) {
  const t = opts.t || 0;
  const talkBob = (opts.mouthState > 0) ? -2 : 0;
  const slump = Boolean(opts.slump);
  const microTremor = Boolean(opts.microTremor || opts.eyeTwitch);
  const tremorX = microTremor ? Math.sin(t * 78) * 1.8 : 0;
  const tremorY = microTremor ? Math.cos(t * 64) * 1.2 : 0;
  const slumpY = slump ? 18 : 0;
  const slumpTilt = slump ? -5.5 : 0;
  const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
  const isBlinking = !opts.eyeTwitch && blinkScale < 0.5;

  rig.root.setAttribute("transform", `translate(${opts.x},${opts.y}) scale(${opts.scale})`);
  rig.root.setAttribute("opacity", opts.opacity !== undefined ? opts.opacity : 1);

  rig.bodyNormal.setAttribute("display", slump ? "none" : "inline");
  rig.bodySlump.setAttribute("display", slump ? "inline" : "none");
  rig.hairBack.setAttribute("transform", slump ? `translate(${tremorX.toFixed(2)}, ${(slumpY + tremorY).toFixed(2)})` : `translate(${tremorX.toFixed(2)}, ${tremorY.toFixed(2)})`);

  rig.headG.setAttribute(
    "transform",
    `translate(${tremorX.toFixed(2)},${(-68 + slumpY + tremorY).toFixed(2)}) rotate(${(opts.headTilt || 0) + slumpTilt}) translate(0,${68 + talkBob})`
  );

  const twitchOffset = opts.eyeTwitch ? Math.sin(t * 62) * 1.8 : 0;
  rig.eyeJitterG.setAttribute("transform", `translate(0, ${twitchOffset.toFixed(2)})`);
  rig.veinG.setAttribute("display", opts.eyeTwitch ? "inline" : "none");
  if (opts.eyeTwitch) {
    rig.veinG.setAttribute("transform", `translate(${(-44 + twitchOffset * 0.5).toFixed(2)}, -146)`);
  }

  rig.eyesTwitch.setAttribute("display", opts.eyeTwitch ? "inline" : "none");
  rig.eyesBlink.setAttribute("display", (!opts.eyeTwitch && isBlinking) ? "inline" : "none");
  rig.eyesNormal.setAttribute("display", (!opts.eyeTwitch && !isBlinking) ? "inline" : "none");

  const ms = opts.mouthState || 0;
  rig.mouthClosed.setAttribute("display", ms === 0 ? "inline" : "none");
  rig.mouthHalf.setAttribute("display", ms === 1 ? "inline" : "none");
  rig.mouthOpen.setAttribute("display", ms === 2 ? "inline" : "none");

  rig.propG.setAttribute("transform", `translate(0, ${(talkBob * 0.5).toFixed(2)})`);
  for (let i = 0; i < rig.steamPaths.length; i++) {
    const sy = -58 - ((t * 28 + i * 18) % 45);
    const sx = -14 + i * 14 + Math.sin(t * 4 + i) * 5;
    rig.steamPaths[i].setAttribute("d", `M${sx.toFixed(1)},${sy.toFixed(1)} Q${(sx - 6).toFixed(1)},${(sy - 12).toFixed(1)} ${(sx + 4).toFixed(1)},${(sy - 24).toFixed(1)}`);
  }
}

window.CHAR_REGISTRY = {
  _mountPersistent: function(charLayer, el) {
    const ztRig = _buildZeroTwoRig(el, charLayer);
    const hiroRig = _buildHiroRig(el, charLayer);
    const streliziaSlot = el("g", {display: "none"}, charLayer);
    ztRig.root.setAttribute("display", "none");
    hiroRig.root.setAttribute("display", "none");
    return {
      zeroTwoRig: ztRig,
      hiroRig: hiroRig,
      streliziaSlot: streliziaSlot,
      applyZeroTwo: _applyZeroTwoState,
      applyHiro: _applyHiroState
    };
  },

  // 1. ZERO TWO (Vibe Coder): 2.5x layered anime sprite rig
  zero_two: function(el, opts) {
    const rig = _buildZeroTwoRig(el, null);
    _applyZeroTwoState(rig, opts);
    return rig.root;
  },

  // 2. HIRO (Senior Dev): 2.5x layered anime sprite rig
  hiro: function(el, opts) {
    const rig = _buildHiroRig(el, null);
    _applyHiroState(rig, opts);
    return rig.root;
  },

  // 3. STRELIZIA (AI Agent Mecha): tightened angular Shigeto Koyama mecha-collar silhouette (non-boxy jaw/torso),
  //    cyan visor flicker/scanlines, "AI AGENT" forehead sticky note, red horns, double thumbs-up,
  //    and sharp grin-to-glitch transition on final production/hotfix lines.
  strelizia: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -4 : 0;
    const glitchMode = Boolean(opts.glitchMode || t >= 69.0);
    const glitchPulse = glitchMode && (Math.sin(t * 53) > 0.25);

    // Layer 1: Tightened Angular Shigeto Koyama Mecha Torso & Collar Silhouette
    el("polygon", {
      points: "-68,265 -58,125 -96,24 -42,-26 42,-26 96,24 58,125 68,265",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 4,
      "stroke-linejoin": "round"
    }, g);
    // Angular high mecha-collar trim & tapered V-chest armor
    el("polygon", {
      points: "-92,26 -44,-22 -22,6 0,34 22,6 44,-22 92,26 68,94 0,122 -68,94",
      fill: "#EC4899",
      stroke: "#831843",
      "stroke-width": 3,
      "stroke-linejoin": "round"
    }, g);
    // Sharp white collar lapels
    el("polygon", {
      points: "-56,-20 -26,-34 -14,12 -38,14",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 2.5
    }, g);
    el("polygon", {
      points: "56,-20 26,-34 14,12 38,14",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 2.5
    }, g);
    // Glowing cyan mecha core
    el("polygon", {
      points: "0,24 20,52 0,80 -20,52",
      fill: glitchPulse ? "#F43F5E" : "#22D3EE",
      stroke: "#FFFFFF",
      "stroke-width": 3
    }, g);

    // Layer 2: Angular White-and-Pink Mecha Head (Non-boxy tapered jaw)
    const headG = el("g", {
      transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,${66 + talkBob})`
    }, g);

    // Mecha neck joint
    el("polygon", {points: "-18,-58 18,-58 24,-16 -24,-16", fill: "#334155", stroke: "#0F172A", "stroke-width": 2.5}, headG);

    // Tapered angular mecha helmet silhouette
    el("path", {
      d: "M-64,-146 L-50,-196 Q0,-212 50,-196 L64,-146 L52,-86 L24,-54 L0,-46 L-24,-54 L-52,-86 Z",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 4,
      "stroke-linejoin": "round"
    }, headG);
    // Angular pink cheek armor plates
    el("polygon", {
      points: "-62,-132 -36,-116 -38,-74 -52,-86",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);
    el("polygon", {
      points: "62,-132 36,-116 38,-74 52,-86",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);

    // Red Mecha Horns (curved/angular Franxx silhouette)
    el("path", {
      d: "M-40,-184 Q-64,-214 -72,-246 Q-44,-220 -20,-194 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 3,
      "stroke-linejoin": "round"
    }, headG);
    el("path", {
      d: "M40,-184 Q64,-214 72,-246 Q44,-220 20,-194 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 3,
      "stroke-linejoin": "round"
    }, headG);

    // Layer 3: Cyan Visor Flicker / Scanlines + Grin-to-Glitch Transition + "AI AGENT" Sticky Note
    // Angular dark visor recess
    el("polygon", {
      points: "-48,-136 48,-136 42,-104 -42,-104",
      fill: "#090D16",
      stroke: "#334155",
      "stroke-width": 2
    }, headG);

    // Subtle cyan visor flicker & scanline optics
    const visorFlicker = 0.78 + 0.22 * Math.sin(t * 42);
    [-22, 22].forEach((ex, idx) => {
      const sign = idx === 0 ? -1 : 1;
      el("polygon", {
        points: `${ex - 15},${-126} ${ex + 15},${-126} ${ex + 12 * sign + 10},${-113} ${ex - 12},${-113}`,
        fill: glitchPulse ? "#FB7185" : "#22D3EE",
        opacity: visorFlicker.toFixed(2)
      }, headG);
      // Crisp horizontal scanlines across optics
      for (let sy = -124; sy <= -114; sy += 4) {
        el("line", {
          x1: ex - 15, y1: sy + ((Math.floor(t * 24)) % 2),
          x2: ex + 15, y2: sy + ((Math.floor(t * 24)) % 2),
          stroke: "#ECFEFF",
          "stroke-width": 1.4,
          opacity: 0.75
        }, headG);
      }
    });

    // Wide Maniacal Grin -> Sharp Glitch Transition on final production/hotfix lines
    if (glitchPulse) {
      const gx = Math.sin(t * 97) * 6;
      // RGB-split glitch ghost grins
      el("path", {d: `M${-38 + gx},-88 L${38 + gx},-88 L${26 + gx},-66 L${-26 + gx},-66 Z`, fill: "#22D3EE", opacity: 0.65}, headG);
      el("path", {d: `M${-38 - gx},-84 L${38 - gx},-84 L${26 - gx},-62 L${-26 - gx},-62 Z`, fill: "#EC4899", opacity: 0.65}, headG);
      el("polygon", {
        points: "-38,-88 38,-88 28,-64 -28,-64",
        fill: "#0F172A",
        stroke: "#22D3EE",
        "stroke-width": 2.5
      }, headG);
      // Jagged digital glitch teeth bars
      for (let tx = -28; tx <= 22; tx += 12) {
        el("rect", {x: tx, y: -85, width: 7, height: 16, fill: "#FFFFFF"}, headG);
      }
    } else if (opts.mouthState === 0) {
      el("path", {d: "M-34,-86 Q0,-60 34,-86 Z", fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 3.5}, headG);
      el("line", {x1: -20, y1: -80, x2: -20, y2: -72, stroke: "#0F172A", "stroke-width": 2}, headG);
      el("line", {x1: 0, y1: -78, x2: 0, y2: -69, stroke: "#0F172A", "stroke-width": 2}, headG);
      el("line", {x1: 20, y1: -80, x2: 20, y2: -72, stroke: "#0F172A", "stroke-width": 2}, headG);
    } else if (opts.mouthState === 1) {
      el("path", {d: "M-36,-88 Q0,-50 36,-88 Q0,-76 -36,-88 Z", fill: "#EC4899", stroke: "#0F172A", "stroke-width": 3.5}, headG);
      el("path", {d: "M-32,-87 Q0,-72 32,-87 L24,-78 Q0,-68 -24,-78 Z", fill: "#FFFFFF"}, headG);
    } else {
      el("path", {d: "M-40,-90 Q0,-40 40,-90 Q0,-74 -40,-90 Z", fill: "#BE185D", stroke: "#0F172A", "stroke-width": 3.5}, headG);
      el("path", {d: "M-35,-88 Q0,-70 35,-88 L26,-76 Q0,-64 -26,-76 Z", fill: "#FFFFFF"}, headG);
    }

    // Yellow Sticky Note taped to forehead reading "AI AGENT"
    const noteG = el("g", {transform: "translate(0, -172) rotate(-4)"}, headG);
    el("rect", {x: -48, y: -24, width: 96, height: 50, rx: 4, fill: "#FDE047", stroke: "#CA8A04", "stroke-width": 2.5}, noteG);
    el("rect", {x: -22, y: -32, width: 44, height: 14, rx: 2, fill: "#E2E8F0", opacity: 0.85}, noteG);
    const noteTxt = el("text", {
      x: 0, y: 10,
      fill: "#0F172A",
      "font-family": "Montserrat, Arial, sans-serif",
      "font-weight": "900",
      "font-size": "18",
      "text-anchor": "middle"
    }, noteG);
    noteTxt.textContent = "AI AGENT";

    // Layer 4: Double Thumbs-Up Mecha Hands
    [-104, 104].forEach((hx, idx) => {
      const sign = idx === 0 ? 1 : -1;
      const handG = el("g", {transform: `translate(${hx}, ${92 + talkBob * 0.6}) rotate(${sign * -12})`}, g);
      el("rect", {x: -10, y: -48, width: 20, height: 38, rx: 10, fill: "#F8FAFC", stroke: "#1E293B", "stroke-width": 3.5}, handG);
      el("rect", {x: -24, y: -16, width: 48, height: 48, rx: 14, fill: "#F472B6", stroke: "#1E293B", "stroke-width": 3.5}, handG);
      el("line", {x1: -18, y1: 0, x2: 18, y2: 0, stroke: "#831843", "stroke-width": 2.5}, handG);
      el("line", {x1: -18, y1: 14, x2: 18, y2: 14, stroke: "#831843", "stroke-width": 2.5}, handG);
    });

    return g;
  }
};
