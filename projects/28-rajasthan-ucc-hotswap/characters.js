// Modular 4-Layer Hot-Swappable Character Registry (SVG Procedural + 5-PNG Sprite Fallback)
window.CHAR_REGISTRY = {
  conspiracy_pigeon: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity
    });
    // Layer 1: Body (Plump slate-grey pigeon torso + tiny red conspiracy tie)
    el("ellipse", {cx: 0, cy: 115, rx: 92, ry: 145, fill: "#6C7A89"}, g);
    el("ellipse", {cx: 18, cy: 115, rx: 68, ry: 120, fill: "#8594A3"}, g);
    el("polygon", {points: "-95,210 -140,255 -65,245", fill: "#4A5568"}, g);
    // Iridescent neck band
    el("rect", {x: -36, y: -36, width: 72, height: 28, rx: 10, fill: "#4E6E44"}, g);
    el("polygon", {points: "-10,-8 10,-8 14,55 0,72 -14,55", fill: "#D9534F"}, g);
    // Pigeon feet
    el("path", {d: "M-32,255 L-32,285 M-32,285 L-52,295 M-32,285 L-14,295", stroke: "#E07A26", "stroke-width": 7, "stroke-linecap": "round"}, g);
    el("path", {d: "M32,255 L32,285 M32,285 L14,295 M32,285 L52,295", stroke: "#E07A26", "stroke-width": 7, "stroke-linecap": "round"}, g);

    // Layer 4: Prop Hand (Wing + TOP SECRET Folder)
    const propTilt = (opts.mouthState === 0) ? 5 : -6;
    const propG = el("g", {transform: `translate(88, 95) rotate(${propTilt})`}, g);
    el("rect", {x: -34, y: -48, width: 68, height: 90, rx: 6, fill: "#E0A526"}, propG);
    el("rect", {x: -24, y: -30, width: 48, height: 14, rx: 3, fill: "#D9534F"}, propG);
    el("line", {x1: -22, y1: 0, x2: 22, y2: 0, stroke: "#1E2022", "stroke-width": 4}, propG);
    el("line", {x1: -22, y1: 18, x2: 14, y2: 18, stroke: "#1E2022", "stroke-width": 4}, propG);

    // Layer 2: Head Group (RMS-driven micro-tilt)
    const headG = el("g", {transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,66)`}, g);
    el("circle", {cx: 0, cy: -118, r: 58, fill: "#7A8999"}, headG);
    // Tiny foil/detective cap
    el("polygon", {points: "-42,-160 0,-212 42,-160", fill: "#CBD5E0"}, headG);
    el("line", {x1: -42, y1: -160, x2: 42, y2: -160, stroke: "#1E2022", "stroke-width": 4}, headG);

    // Layer 3: Eyes (Paranoid wide or Deadpan half-lidded + 100ms auto-blink)
    const b = opts.blink;
    const eyeR = opts.eyesShock ? 20 : 16;
    el("ellipse", {cx: -22, cy: -128, rx: eyeR, ry: eyeR * b, fill: "#FFFDF5"}, headG);
    el("ellipse", {cx: 22, cy: -128, rx: eyeR, ry: eyeR * b, fill: "#FFFDF5"}, headG);
    el("circle", {cx: -19, cy: -128, r: (opts.eyesShock ? 5 : 6.5) * b, fill: "#1E2022"}, headG);
    el("circle", {cx: 25, cy: -128, r: (opts.eyesShock ? 5 : 6.5) * b, fill: "#1E2022"}, headG);
    if (opts.eyesUnimpressed) {
      el("rect", {x: -40, y: -148, width: 36, height: 20, fill: "#7A8999"}, headG);
      el("rect", {x: 4, y: -148, width: 36, height: 20, fill: "#7A8999"}, headG);
      el("line", {x1: -38, y1: -128, x2: -6, y2: -128, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
      el("line", {x1: 6, y1: -128, x2: 38, y2: -128, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    }

    // 3-State Beak Mouth
    if (opts.mouthState === 0) {
      el("polygon", {points: "-14,-96 22,-90 -14,-82", fill: "#E07A26"}, headG);
    } else if (opts.mouthState === 1) {
      el("polygon", {points: "-14,-98 22,-94 -14,-88", fill: "#E07A26"}, headG);
      el("polygon", {points: "-14,-86 16,-82 -14,-76", fill: "#C86418"}, headG);
    } else {
      el("polygon", {points: "-14,-102 24,-96 -14,-88", fill: "#E07A26"}, headG);
      el("ellipse", {cx: 0, cy: -84, rx: 12, ry: 8, fill: "#D9534F"}, headG);
      el("polygon", {points: "-14,-80 20,-72 -14,-68", fill: "#C86418"}, headG);
    }
    return g;
  },

  bronze_statue: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity
    });
    // Layer 1: Classical Stone Pedestal + Patina Bronze Torso
    el("rect", {x: -95, y: 195, width: 190, height: 85, rx: 8, fill: "#7F8C8D"}, g);
    el("rect", {x: -108, y: 185, width: 216, height: 22, rx: 4, fill: "#95A5A6"}, g);
    el("polygon", {points: "-92,185 -74,-18 74,-18 92,185", fill: "#4A7C6B"}, g);
    el("polygon", {points: "0,-18 74,-18 92,185 0,185", fill: "#2E5246", opacity: 0.35}, g);
    // Draped toga sash
    el("polygon", {points: "-74,-18 -20,-18 85,185 35,185", fill: "#B8863B"}, g);

    // Layer 4: Prop Hand (Bronze Law Scroll rises -12px when citing)
    const scrRise = opts.readingScanner ? -12 : 0;
    const scrTilt = (opts.gestAngle || 0) + ((opts.mouthState === 0) ? 4 : -4);
    const scrG = el("g", {transform: `translate(-92, ${85 + scrRise}) rotate(${scrTilt})`}, g);
    el("rect", {x: -28, y: -52, width: 56, height: 104, rx: 6, fill: "#D4A359"}, scrG);
    el("rect", {x: -34, y: -58, width: 68, height: 14, rx: 7, fill: "#8D5B34"}, scrG);
    el("rect", {x: -34, y: 44, width: 68, height: 14, rx: 7, fill: "#8D5B34"}, scrG);
    el("line", {x1: -16, y1: -24, x2: 16, y2: -24, stroke: "#1E2022", "stroke-width": 4}, scrG);
    el("line", {x1: -16, y1: -4, x2: 16, y2: -4, stroke: "#1E2022", "stroke-width": 4}, scrG);

    // Layer 2: Head Group (Chiseled Bronze Head + Laurel Wreath)
    const headG = el("g", {transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,66)`}, g);
    el("rect", {x: -24, y: -66, width: 48, height: 52, fill: "#4A7C6B"}, headG);
    el("polygon", {points: "-52,-182 52,-182 44,-64 -44,-64", fill: "#4A7C6B"}, headG);
    el("polygon", {points: "0,-182 52,-182 44,-64 0,-64", fill: "#1E2022", opacity: 0.18}, headG);
    // Curly bronze hair + golden laurel wreath
    el("ellipse", {cx: 0, cy: -185, rx: 56, ry: 28, fill: "#3B6657"}, headG);
    el("path", {d: "M-54,-168 Q-35,-195 0,-198 Q35,-195 54,-168", fill: "none", stroke: "#E0A526", "stroke-width": 8, "stroke-linecap": "round"}, headG);

    // Layer 3: Eyes (Auto-blink + Smug/Unimpressed)
    const b = opts.blink;
    el("ellipse", {cx: -22, cy: -136, rx: 14, ry: 12 * b, fill: "#F4EDE0"}, headG);
    el("ellipse", {cx: 22, cy: -136, rx: 14, ry: 12 * b, fill: "#F4EDE0"}, headG);
    el("circle", {cx: -22, cy: -136, r: 5.5 * b, fill: "#1E2022"}, headG);
    el("circle", {cx: 22, cy: -136, r: 5.5 * b, fill: "#1E2022"}, headG);
    if (opts.smugBrows) {
      el("line", {x1: -36, y1: -152, x2: -10, y2: -158, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
      el("line", {x1: 10, y1: -158, x2: 36, y2: -152, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    }

    // 3-State Mouth
    if (opts.mouthState === 0) {
      el("line", {x1: -12, y1: -88, x2: 12, y2: -88, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    } else if (opts.mouthState === 1) {
      el("ellipse", {cx: 0, cy: -88, rx: 14, ry: 7, fill: "#1E2022"}, headG);
    } else {
      el("ellipse", {cx: 0, cy: -88, rx: 16, ry: 13, fill: "#1E2022"}, headG);
      el("ellipse", {cx: 0, cy: -83, rx: 9, ry: 5, fill: "#D9534F"}, headG);
    }
    return g;
  },

  // Generic 5-Sprite PNG Fallback Loader (idle, mouth_half, mouth_open, shock, smug)
  sprite_fallback: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity
    });
    let fname = "idle.png";
    if (opts.eyesShock) fname = "shock.png";
    else if (opts.mouthState === 2) fname = "mouth_open.png";
    else if (opts.mouthState === 1) fname = "mouth_half.png";
    else if (opts.smugBrows) fname = "smug.png";
    el("image", {
      href: `${opts.spriteDir}/${fname}`,
      x: -160, y: -260, width: 320, height: 520,
      preserveAspectRatio: "xMidYMid meet"
    }, g);
    return g;
  }
};
