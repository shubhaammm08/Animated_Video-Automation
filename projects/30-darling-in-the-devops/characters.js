// 4-Layer Procedural 2D Character Registry for Project 30: Darling in the DevOps
// Style: Darling in the Franxx Chibi / Manga-Panel Comedy in dim dev-cave lighting
window.CHAR_REGISTRY = {
  // 1. ZERO TWO (Vibe Coder): pink hair, red horns, white headband, oversized dark hoodie over red suit collar,
  //    indoor sunglasses (pushed down slightly in 0:00-0:08), iced coffee, facing slightly right.
  zero_two: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -3 : 0;
    const pushedDown = Boolean(opts.sunglassesPushedDown || t <= 8.0);
    const blankStare = Boolean(opts.blankStare);

    // Layer 1: Back Hair + Oversized Dark Hoodie over Red Pilot Suit Collar
    // Long flowing pink back hair
    el("path", {
      d: "M-92,-130 Q-118,-20 -106,145 Q-72,165 -55,110 L55,110 Q75,165 108,140 Q118,-20 90,-130 Z",
      fill: "#DB2777"
    }, g);
    el("path", {
      d: "M-86,-125 Q-108,-15 -98,132 Q-78,142 -66,105 L-62,-95 Z",
      fill: "#F472B6"
    }, g);

    // Oversized dark hoodie torso
    el("path", {
      d: "M-108,265 Q-112,55 -72,-14 L72,-14 Q112,55 108,265 Z",
      fill: "#1E2235",
      stroke: "#090D16",
      "stroke-width": 4
    }, g);
    // Magenta RGB rim on left, cyan monitor glow on right
    el("path", {
      d: "M-108,265 Q-112,55 -72,-14 L-54,-14 Q-88,55 -86,265 Z",
      fill: "#EC4899",
      opacity: 0.25
    }, g);
    el("path", {
      d: "M72,-14 Q112,55 108,265 L90,265 Q92,55 56,-14 Z",
      fill: "#38BDF8",
      opacity: 0.20
    }, g);
    // Red Franxx pilot suit high collar peeking out of hoodie
    el("path", {
      d: "M-44,-20 L-28,28 L0,42 L28,28 L44,-20 L26,-28 L0,-10 L-26,-28 Z",
      fill: "#DC2626",
      stroke: "#7F1D1D",
      "stroke-width": 3
    }, g);
    el("path", {
      d: "M-32,-16 L-18,18 L0,26 L18,18 L32,-16",
      fill: "none",
      stroke: "#FACC15",
      "stroke-width": 2.5
    }, g);
    // Hoodie drawstrings
    el("path", {
      d: "M-20,18 Q-22,68 -16,105",
      fill: "none", stroke: "#E2E8F0", "stroke-width": 5, "stroke-linecap": "round"
    }, g);
    el("path", {
      d: "M24,18 Q28,65 22,98",
      fill: "none", stroke: "#E2E8F0", "stroke-width": 5, "stroke-linecap": "round"
    }, g);

    // Layer 2: Head Group (Facing slightly right)
    const headG = el("g", {
      transform: `translate(0,-68) rotate(${opts.headTilt || 0}) translate(0,${68 + talkBob})`
    }, g);

    // Neck
    el("rect", {x: -20, y: -64, width: 40, height: 48, rx: 12, fill: "#FDE2D2"}, headG);

    // Chibi Anime Head (shifted slightly right)
    el("path", {
      d: "M-52,-152 Q-54,-192 2,-192 Q58,-192 58,-146 Q58,-86 42,-66 Q10,-46 -18,-56 Q-50,-74 -52,-152 Z",
      fill: "#FFE8DA",
      stroke: "#2D1E2F",
      "stroke-width": 3.5
    }, headG);
    // Anime cheek blush
    el("ellipse", {cx: -24, cy: -94, rx: 11, ry: 6, fill: "#FB7185", opacity: 0.45}, headG);
    el("ellipse", {cx: 38, cy: -94, rx: 10, ry: 6, fill: "#FB7185", opacity: 0.45}, headG);

    // Pink bangs & side locks
    el("path", {
      d: "M-58,-142 Q-56,-198 4,-198 Q62,-198 64,-138 Q50,-166 34,-154 Q20,-172 6,-146 Q-8,-172 -22,-146 Q-38,-168 -58,-142 Z",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);
    // Glossy anime hair highlight arc
    el("path", {
      d: "M-34,-174 Q2,-186 38,-172",
      fill: "none", stroke: "#FCE7F3", "stroke-width": 5, "stroke-linecap": "round", opacity: 0.8
    }, headG);

    // White Headband
    el("path", {
      d: "M-50,-164 Q4,-186 56,-162 L52,-148 Q4,-170 -46,-150 Z",
      fill: "#F8FAFC",
      stroke: "#94A3B8",
      "stroke-width": 2
    }, headG);

    // Red Horns poking through hair
    el("path", {
      d: "M-32,-176 L-48,-222 L-14,-184 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 2.5,
      "stroke-linejoin": "round"
    }, headG);
    el("path", {
      d: "M34,-176 L54,-222 L18,-184 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 2.5,
      "stroke-linejoin": "round"
    }, headG);

    // Layer 3: Anime Eyes + Indoor Sunglasses (pushed down slightly in 0:00-0:08) + Smirk
    const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
    const eyeY = -118;
    // Draw anime eyes behind/above sunglasses so they peek out when pushedDown
    [-16, 26].forEach((ex, idx) => {
      const ew = idx === 0 ? 15 : 13.5;
      const eyeG = el("g", {
        transform: `translate(${ex},${eyeY}) scale(1,${blinkScale}) translate(${-ex},${-eyeY})`
      }, headG);
      el("ellipse", {cx: ex, cy: eyeY, rx: ew, ry: 15, fill: "#FFFFFF", stroke: "#1E1B2E", "stroke-width": 2.5}, eyeG);
      if (blankStare) {
        // Tiny deadpan dot pupils for 0:45 blank stare
        el("circle", {cx: ex + 2, cy: eyeY, r: 4, fill: "#0F766E"}, eyeG);
      } else {
        el("circle", {cx: ex + 2, cy: eyeY + 1, r: 9.5, fill: "#14B8A6"}, eyeG);
        el("circle", {cx: ex + 2, cy: eyeY + 2, r: 4.5, fill: "#0F172A"}, eyeG);
        el("circle", {cx: ex - 2, cy: eyeY - 4, r: 3.5, fill: "#FFFFFF"}, eyeG);
      }
      // Red eyeliner wing (Zero Two signature)
      el("path", {
        d: `M${ex - ew},${eyeY - 6} Q${ex},${eyeY - 18} ${ex + ew + 4},${eyeY - 9}`,
        fill: "none", stroke: "#E11D48", "stroke-width": 3.5, "stroke-linecap": "round"
      }, eyeG);
    });

    // Sunglasses (shifted down by +15px in 0:00-0:08 so eyes peek over!)
    const sgOffsetY = pushedDown ? 15 : 0;
    const sgG = el("g", {transform: `translate(0, ${sgOffsetY})`}, headG);
    el("line", {x1: -44, y1: -120, x2: -34, y2: -120, stroke: "#0F172A", "stroke-width": 5}, sgG);
    el("line", {x1: 3, y1: -120, x2: 14, y2: -120, stroke: "#0F172A", "stroke-width": 6}, sgG);
    el("rect", {x: -36, y: -133, width: 41, height: 25, rx: 8, fill: "#0B0F19", stroke: "#EC4899", "stroke-width": 2.5}, sgG);
    el("rect", {x: 12, y: -133, width: 37, height: 25, rx: 8, fill: "#0B0F19", stroke: "#EC4899", "stroke-width": 2.5}, sgG);
    el("line", {x1: -28, y1: -128, x2: -14, y2: -114, stroke: "#38BDF8", "stroke-width": 3, "stroke-linecap": "round", opacity: 0.8}, sgG);
    el("line", {x1: 20, y1: -128, x2: 33, y2: -114, stroke: "#F472B6", "stroke-width": 3, "stroke-linecap": "round", opacity: 0.8}, sgG);

    // Eyebrows
    el("path", {d: "M-30,-142 Q-14,-150 0,-142", fill: "none", stroke: "#9D174D", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);
    el("path", {d: "M16,-144 Q30,-153 42,-144", fill: "none", stroke: "#9D174D", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);

    // Nose
    el("path", {d: "M8,-102 L14,-93 L6,-90", fill: "none", stroke: "#D99B82", "stroke-width": 2.5, "stroke-linecap": "round"}, headG);

    // 3-State Teasing Mouth
    if (blankStare) {
      el("line", {x1: -4, y1: -74, x2: 18, y2: -74, stroke: "#831843", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);
    } else if (opts.mouthState === 0) {
      el("path", {d: "M-6,-76 Q10,-70 24,-82", fill: "none", stroke: "#831843", "stroke-width": 3.8, "stroke-linecap": "round"}, headG);
    } else if (opts.mouthState === 1) {
      el("path", {d: "M-6,-78 Q10,-72 24,-82 Q14,-62 -4,-70 Z", fill: "#9F1239", stroke: "#4C0519", "stroke-width": 2.5}, headG);
    } else {
      el("path", {d: "M-8,-80 Q10,-74 26,-84 Q18,-54 -6,-62 Z", fill: "#881337", stroke: "#4C0519", "stroke-width": 2.5}, headG);
      el("ellipse", {cx: 8, cy: -65, rx: 10, ry: 5, fill: "#FB7185"}, headG);
    }

    // Layer 4: Iced Coffee Cup with Straw in Foreground Right Hand
    const cupG = el("g", {transform: `translate(64, ${102 + talkBob * 0.5}) rotate(-8)`}, g);
    el("line", {x1: 6, y1: -54, x2: 20, y2: -94, stroke: "#EC4899", "stroke-width": 7, "stroke-linecap": "round"}, cupG);
    el("path", {d: "M-32,-48 L32,-48 L24,48 L-24,48 Z", fill: "#D97706", opacity: 0.9, stroke: "#F8FAFC", "stroke-width": 3}, cupG);
    el("path", {d: "M-29,-22 L29,-22 L24,48 L-24,48 Z", fill: "#78350F", opacity: 0.72}, cupG);
    el("rect", {x: -16, y: -36, width: 14, height: 14, rx: 3, fill: "#E0F2FE", opacity: 0.72, transform: "rotate(12 -9 -29)"}, cupG);
    el("rect", {x: 4, y: -30, width: 13, height: 13, rx: 3, fill: "#E0F2FE", opacity: 0.72, transform: "rotate(-15 10 -24)"}, cupG);
    el("path", {d: "M-34,-48 Q0,-76 34,-48 Z", fill: "#F8FAFC", opacity: 0.92, stroke: "#CBD5E1", "stroke-width": 2.5}, cupG);
    el("circle", {cx: -56, cy: 20, r: 22, fill: "#FFE8DA", stroke: "#2D1E2F", "stroke-width": 3}, cupG);
    el("circle", {cx: -26, cy: 10, r: 17, fill: "#FFE8DA", stroke: "#2D1E2F", "stroke-width": 3}, cupG);

    return g;
  },

  // 2. HIRO (Senior Dev): messy dark blue-black hair, grey hoodie, dark circles under teal eyes
  //    (with 0:42 eye-twitch close-up), steaming mug labeled "LGTM?", facing slightly left.
  hiro: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -2 : 0;

    // Layer 1: Grey Hoodie Body
    el("path", {
      d: "M-104,265 Q-108,58 -68,-12 L68,-12 Q108,58 104,265 Z",
      fill: "#475569",
      stroke: "#0F172A",
      "stroke-width": 4
    }, g);
    // Cyan monitor glow on left (facing slightly left), warm desk lamp rim on right
    el("path", {
      d: "M-104,265 Q-108,58 -68,-12 L-50,-12 Q-86,58 -84,265 Z",
      fill: "#38BDF8",
      opacity: 0.25
    }, g);
    el("path", {
      d: "M68,-12 Q108,58 104,265 L86,265 Q88,58 54,-12 Z",
      fill: "#F59E0B",
      opacity: 0.16
    }, g);
    // Hoodie hood collar & drawstrings
    el("path", {
      d: "M-58,-16 Q0,24 58,-16 Q30,-38 -30,-38 Z",
      fill: "#334155",
      stroke: "#1E293B",
      "stroke-width": 3
    }, g);
    el("line", {x1: -18, y1: 6, x2: -22, y2: 74, stroke: "#CBD5E1", "stroke-width": 4.5, "stroke-linecap": "round"}, g);
    el("line", {x1: 18, y1: 6, x2: 20, y2: 68, stroke: "#CBD5E1", "stroke-width": 4.5, "stroke-linecap": "round"}, g);

    // Layer 2: Head Group (Facing slightly left)
    const headG = el("g", {
      transform: `translate(0,-68) rotate(${opts.headTilt || 0}) translate(0,${68 + talkBob})`
    }, g);

    // Neck
    el("rect", {x: -20, y: -64, width: 40, height: 48, rx: 12, fill: "#F3D2BE"}, headG);

    // Chibi Head (shifted slightly left)
    el("path", {
      d: "M-58,-146 Q-58,-192 -2,-192 Q54,-192 52,-152 Q50,-74 18,-56 Q-10,-46 -42,-66 Q-58,-86 -58,-146 Z",
      fill: "#FDE2D2",
      stroke: "#0F172A",
      "stroke-width": 3.5
    }, headG);

    // Messy dark blue-black anime hair
    el("path", {
      d: "M-66,-138 Q-68,-204 0,-204 Q66,-202 62,-136 Q52,-160 36,-142 Q22,-170 6,-138 Q-10,-172 -26,-136 Q-44,-162 -66,-138 Z",
      fill: "#0F172A",
      stroke: "#020617",
      "stroke-width": 2.5
    }, headG);
    // Hair spikes at top/sides
    el("path", {
      d: "M-48,-182 L-64,-208 L-28,-192 L-10,-214 L8,-194 L32,-210 L42,-182",
      fill: "#0F172A"
    }, headG);
    el("path", {
      d: "M-32,-178 Q0,-188 32,-176",
      fill: "none", stroke: "#334155", "stroke-width": 4, "stroke-linecap": "round"
    }, headG);

    // Layer 3: Tired Teal Eyes + Dark Circles + 0:42 Eye Twitch + Deadpan Mouth
    const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
    const twitchOffset = opts.eyeTwitch ? Math.sin(t * 62) * 3.5 : 0;

    [-28, 14].forEach((ex, idx) => {
      const ew = idx === 0 ? 13.5 : 15;
      const ey = -114 + (idx === 0 ? twitchOffset : 0);
      // Dark under-eye circles
      el("path", {
        d: `M${ex - ew + 2},${ey + 14} Q${ex},${ey + 24} ${ex + ew - 2},${ey + 14}`,
        fill: "none", stroke: "#475569", "stroke-width": 4, "stroke-linecap": "round", opacity: 0.75
      }, headG);

      const eyeG = el("g", {
        transform: `translate(${ex},${ey}) scale(1,${blinkScale}) translate(${-ex},${-ey})`
      }, headG);
      el("ellipse", {cx: ex, cy: ey, rx: ew, ry: 13, fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 2.5}, eyeG);
      el("circle", {cx: ex - 2, cy: ey + 1, r: 8.5, fill: "#0D9488"}, eyeG);
      el("circle", {cx: ex - 2, cy: ey + 1, r: 4, fill: "#0F172A"}, eyeG);
      el("circle", {cx: ex - 5, cy: ey - 3, r: 2.5, fill: "#FFFFFF"}, eyeG);
      // Heavy deadpan upper eyelid
      el("rect", {x: ex - ew - 1, y: ey - 15, width: ew * 2 + 2, height: 11, fill: "#FDE2D2"}, eyeG);
      el("line", {x1: ex - ew, y1: ey - 4, x2: ex + ew, y2: ey - 4, stroke: "#0F172A", "stroke-width": 3.5}, eyeG);
    });

    // Anime stress cross-vein on forehead during 0:42 eye-twitch
    if (opts.eyeTwitch) {
      const vg = el("g", {transform: `translate(${-44 + twitchOffset * 0.5}, -146)`}, headG);
      el("path", {d: "M-8,-4 Q-2,-2 -4,-10 M8,-4 Q2,-2 4,-10 M-8,4 Q-2,2 -4,10 M8,4 Q2,2 4,10", fill: "none", stroke: "#EF4444", "stroke-width": 3, "stroke-linecap": "round"}, vg);
    }

    // Eyebrows (exhausted flat/tilted)
    el("path", {d: "M-42,-134 Q-28,-132 -14,-138", fill: "none", stroke: "#0F172A", "stroke-width": 4, "stroke-linecap": "round"}, headG);
    el("path", {d: "M2,-138 Q16,-132 30,-134", fill: "none", stroke: "#0F172A", "stroke-width": 4, "stroke-linecap": "round"}, headG);

    // Nose
    el("path", {d: "M-10,-102 L-16,-92 L-8,-90", fill: "none", stroke: "#C9967B", "stroke-width": 2.5, "stroke-linecap": "round"}, headG);

    // 3-State Deadpan Mouth
    if (opts.mouthState === 0) {
      el("path", {d: "M-22,-74 Q-6,-76 8,-72", fill: "none", stroke: "#0F172A", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);
    } else if (opts.mouthState === 1) {
      el("ellipse", {cx: -8, cy: -74, rx: 11, ry: 5, fill: "#7F1D1D", stroke: "#0F172A", "stroke-width": 2.5}, headG);
    } else {
      el("rect", {x: -20, y: -80, width: 24, height: 14, rx: 6, fill: "#7F1D1D", stroke: "#0F172A", "stroke-width": 2.5}, headG);
    }

    // Layer 4: Steaming Mug labeled "LGTM?" in Foreground Left Hand
    const mugG = el("g", {transform: `translate(-70, ${116 + talkBob * 0.5})`}, g);
    // Animated rising steam wisps
    for (let i = 0; i < 3; i++) {
      const sy = -58 - ((t * 28 + i * 18) % 45);
      const sx = -14 + i * 14 + Math.sin(t * 4 + i) * 5;
      el("path", {
        d: `M${sx},${sy} Q${sx - 6},${sy - 12} ${sx + 4},${sy - 24}`,
        fill: "none", stroke: "#E2E8F0", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.5
      }, mugG);
    }
    el("path", {d: "M-44,-26 Q-64,-26 -64,-2 Q-64,22 -44,22", fill: "none", stroke: "#CBD5E1", "stroke-width": 10, "stroke-linecap": "round"}, mugG);
    el("rect", {x: -44, y: -44, width: 88, height: 92, rx: 10, fill: "#F8FAFC", stroke: "#334155", "stroke-width": 3}, mugG);
    el("ellipse", {cx: 0, cy: -44, rx: 44, ry: 10, fill: "#3B1D0A"}, mugG);
    const mugTxt = el("text", {
      x: 0, y: 10,
      fill: "#0F172A",
      "font-family": "Consolas, Arial, sans-serif",
      "font-weight": "900",
      "font-size": "22",
      "text-anchor": "middle"
    }, mugG);
    mugTxt.textContent = "LGTM?";
    el("circle", {cx: 38, cy: 14, r: 22, fill: "#FDE2D2", stroke: "#0F172A", "stroke-width": 3}, mugG);

    return g;
  },

  // 3. STRELIZIA (AI Agent Mecha): white-and-pink chibi mecha head with red horns, glowing cyan eyes,
  //    wide maniacal grin, sticky note taped to forehead reading "AI AGENT", double thumbs-up, dead-center facing camera.
  strelizia: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -4 : 0;

    // Layer 1: Chibi Mecha Body (White & Pink armor plates + Cyan core)
    el("path", {
      d: "M-100,265 L-84,12 L-38,-22 L38,-22 L84,12 L100,265 Z",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 4
    }, g);
    // Pink Franxx chest armor & shoulder pauldrons
    el("path", {
      d: "M-92,38 L-40,0 L0,36 L40,0 L92,38 L78,130 L0,104 L-78,130 Z",
      fill: "#EC4899",
      stroke: "#831843",
      "stroke-width": 3
    }, g);
    // Glowing cyan mecha core
    el("polygon", {
      points: "0,18 22,46 0,74 -22,46",
      fill: "#22D3EE",
      stroke: "#FFFFFF",
      "stroke-width": 3
    }, g);

    // Layer 2: White-and-Pink Chibi Mecha Head (Dead-center facing camera)
    const headG = el("g", {
      transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,${66 + talkBob})`
    }, g);

    // Mecha neck joint
    el("rect", {x: -22, y: -56, width: 44, height: 42, rx: 8, fill: "#334155"}, headG);

    // White & Pink Mecha Helmet Silhouette
    el("path", {
      d: "M-68,-140 Q-70,-206 0,-206 Q70,-206 68,-140 L62,-82 Q34,-48 0,-48 Q-34,-48 -62,-82 Z",
      fill: "#F8FAFC",
      stroke: "#1E293B",
      "stroke-width": 4
    }, headG);
    // Pink cheek armor plates & visor brow
    el("path", {
      d: "M-66,-116 L-40,-104 L-44,-66 L-62,-82 Z",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);
    el("path", {
      d: "M66,-116 L40,-104 L44,-66 L62,-82 Z",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);
    // Red Mecha Horns
    el("path", {
      d: "M-44,-184 L-72,-242 L-22,-196 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 3,
      "stroke-linejoin": "round"
    }, headG);
    el("path", {
      d: "M44,-184 L72,-242 L22,-196 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 3,
      "stroke-linejoin": "round"
    }, headG);

    // Layer 3: Glowing Cyan Eyes + Wide Maniacal Grin + Yellow "AI AGENT" Sticky Note
    // Dark visor recess
    el("rect", {x: -48, y: -136, width: 96, height: 34, rx: 10, fill: "#0F172A"}, headG);
    // Glowing cyan eyes
    const glowR = 12 + Math.sin(t * 10) * 1.5;
    [-24, 24].forEach(ex => {
      el("circle", {cx: ex, cy: -119, r: glowR + 4, fill: "#22D3EE", opacity: 0.35}, headG);
      el("ellipse", {cx: ex, cy: -119, rx: 12, ry: 9, fill: "#22D3EE"}, headG);
      el("ellipse", {cx: ex, cy: -119, rx: 6, ry: 4.5, fill: "#ECFEFF"}, headG);
    });

    // Wide Maniacal Grin (3-state)
    if (opts.mouthState === 0) {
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
    // Tape strip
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
    [-108, 108].forEach((hx, idx) => {
      const sign = idx === 0 ? 1 : -1;
      const handG = el("g", {transform: `translate(${hx}, ${92 + talkBob * 0.6}) rotate(${sign * -12})`}, g);
      // Thumbs-up thumb
      el("rect", {x: -10, y: -48, width: 20, height: 38, rx: 10, fill: "#F8FAFC", stroke: "#1E293B", "stroke-width": 3.5}, handG);
      // Curled mecha fist
      el("rect", {x: -24, y: -16, width: 48, height: 48, rx: 14, fill: "#F472B6", stroke: "#1E293B", "stroke-width": 3.5}, handG);
      el("line", {x1: -18, y1: 0, x2: 18, y2: 0, stroke: "#831843", "stroke-width": 2.5}, handG);
      el("line", {x1: -18, y1: 14, x2: 18, y2: 14, stroke: "#831843", "stroke-width": 2.5}, handG);
    });

    return g;
  }
};
