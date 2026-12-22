// 4-Layer Procedural 2D Character Registry for Project 30: Darling in the DevOps
// Style: Darling in the Franxx (Masayoshi Tanaka / Shigeto Koyama / Hiroyuki Imaishi cues)
window.CHAR_REGISTRY = {
  // 1. ZERO TWO (Vibe Coder): asymmetric tapered framing bangs, curved red horns integrated into white headband,
  //    oversized dark hoodie over red suit collar with slight shoulder/collar tilt, indoor sunglasses (pushed down 0:00-0:08),
  //    smug half-lids, raised brows over sunglasses, iced coffee, facing slightly right.
  zero_two: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -3 : 0;
    const pushedDown = Boolean(opts.sunglassesPushedDown || t <= 8.0);
    const blankStare = Boolean(opts.blankStare);

    // Layer 1: Asymmetric Flowing Back Hair + Oversized Dark Hoodie with Slight Shoulder/Collar Tilt
    // Flowing tapered pink back hair (asymmetric Masayoshi Tanaka silhouette)
    el("path", {
      d: "M-84,-138 Q-116,-35 -114,98 Q-108,142 -88,162 Q-76,125 -68,95 L56,105 Q74,148 94,158 Q112,115 106,45 Q104,-55 82,-135 Z",
      fill: "#DB2777",
      stroke: "#831843",
      "stroke-width": 2.5
    }, g);
    // Tapered left/right back-hair strands
    el("path", {
      d: "M-82,-128 Q-106,-25 -98,128 Q-84,112 -74,78 L-66,-98 Z",
      fill: "#F472B6"
    }, g);
    el("path", {
      d: "M78,-124 Q98,-20 92,122 Q80,108 70,74 L62,-96 Z",
      fill: "#F472B6",
      opacity: 0.78
    }, g);

    // Slight smug shoulder/collar tilt (-2.5 deg)
    const torsoG = el("g", {transform: "rotate(-2.5 0 40)"}, g);

    // Oversized dark hoodie torso (relaxed drop-shoulder silhouette)
    el("path", {
      d: "M-114,265 Q-116,52 -74,-18 L70,-10 Q114,58 110,265 Z",
      fill: "#1E2235",
      stroke: "#090D16",
      "stroke-width": 4
    }, torsoG);
    // Hoodie shoulder & sleeve folds
    el("path", {
      d: "M-88,54 Q-68,78 -56,118 M84,58 Q66,84 58,120",
      fill: "none",
      stroke: "#0F172A",
      "stroke-width": 3,
      "stroke-linecap": "round",
      opacity: 0.7
    }, torsoG);
    // Magenta RGB rim on left, cyan monitor glow on right
    el("path", {
      d: "M-114,265 Q-116,52 -74,-18 L-56,-16 Q-92,52 -90,265 Z",
      fill: "#EC4899",
      opacity: 0.28
    }, torsoG);
    el("path", {
      d: "M70,-10 Q114,58 110,265 L92,265 Q94,58 54,-10 Z",
      fill: "#38BDF8",
      opacity: 0.22
    }, torsoG);
    // Red Franxx pilot suit high collar peeking out of hoodie (tilted slightly)
    el("path", {
      d: "M-46,-22 L-28,28 L2,42 L30,24 L46,-18 L26,-26 L0,-8 L-26,-28 Z",
      fill: "#DC2626",
      stroke: "#7F1D1D",
      "stroke-width": 3
    }, torsoG);
    el("path", {
      d: "M-34,-17 L-18,17 L1,26 L20,16 L34,-14",
      fill: "none",
      stroke: "#FACC15",
      "stroke-width": 2.5
    }, torsoG);
    // Hoodie drawstrings
    el("path", {
      d: "M-20,16 Q-22,68 -16,108",
      fill: "none", stroke: "#E2E8F0", "stroke-width": 4.5, "stroke-linecap": "round"
    }, torsoG);
    el("path", {
      d: "M24,20 Q28,66 22,102",
      fill: "none", stroke: "#E2E8F0", "stroke-width": 4.5, "stroke-linecap": "round"
    }, torsoG);

    // Layer 2: Head Group (Facing slightly right)
    const headG = el("g", {
      transform: `translate(0,-68) rotate(${opts.headTilt || 0}) translate(0,${68 + talkBob})`
    }, g);

    // Neck
    el("rect", {x: -18, y: -64, width: 36, height: 48, rx: 12, fill: "#FDE2D2"}, headG);
    // Chin shadow on neck
    el("path", {d: "M-16,-60 Q2,-48 18,-60 L18,-46 Q0,-38 -16,-48 Z", fill: "#F3C6B1", opacity: 0.65}, headG);

    // Anime Head (tapered chin, facing slightly right)
    el("path", {
      d: "M-50,-152 Q-52,-194 4,-194 Q58,-194 58,-144 Q58,-86 40,-66 Q12,-46 -16,-56 Q-48,-76 -50,-152 Z",
      fill: "#FFE8DA",
      stroke: "#2D1E2F",
      "stroke-width": 3.5
    }, headG);
    // Anime cheek blush
    el("ellipse", {cx: -24, cy: -94, rx: 11, ry: 5.5, fill: "#FB7185", opacity: 0.42}, headG);
    el("ellipse", {cx: 38, cy: -94, rx: 9.5, ry: 5.5, fill: "#FB7185", opacity: 0.42}, headG);

    // White Headband (integrated cleanly with horn sockets)
    el("path", {
      d: "M-50,-164 Q4,-188 56,-162 L52,-147 Q4,-172 -46,-149 Z",
      fill: "#F8FAFC",
      stroke: "#94A3B8",
      "stroke-width": 2.2
    }, headG);

    // Curved Red Horns integrated cleanly into the white headband
    el("path", {
      d: "M-34,-166 Q-48,-194 -46,-222 Q-30,-200 -18,-171 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 2.5,
      "stroke-linejoin": "round"
    }, headG);
    el("path", {
      d: "M-34,-168 Q-43,-192 -43,-214 Q-34,-195 -26,-172 Z",
      fill: "#FCA5A5",
      opacity: 0.35
    }, headG);
    el("path", {
      d: "M34,-166 Q50,-194 48,-222 Q30,-200 18,-171 Z",
      fill: "#EF4444",
      stroke: "#7F1D1D",
      "stroke-width": 2.5,
      "stroke-linejoin": "round"
    }, headG);
    el("path", {
      d: "M34,-168 Q44,-192 44,-214 Q35,-195 26,-172 Z",
      fill: "#FCA5A5",
      opacity: 0.35
    }, headG);

    // Asymmetric, Tapered Framing Bangs (Masayoshi Tanaka cues)
    // Crown & hair base above headband
    el("path", {
      d: "M-54,-154 Q-52,-200 4,-200 Q58,-200 60,-152 Q32,-172 4,-174 Q-26,-172 -54,-154 Z",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.5
    }, headG);
    // Long asymmetric tapered side-framing locks + swept forehead strands
    el("path", {
      d: "M-56,-156 Q-64,-108 -54,-56 Q-44,-82 -44,-122 L-38,-146 Q-32,-120 -26,-106 Q-20,-128 -16,-148 Q-6,-126 2,-112 Q8,-132 14,-150 Q24,-128 30,-116 Q38,-134 42,-148 Q50,-118 54,-66 Q64,-108 58,-154 Q30,-170 4,-170 Q-26,-170 -56,-156 Z",
      fill: "#F472B6",
      stroke: "#831843",
      "stroke-width": 2.3,
      "stroke-linejoin": "round"
    }, headG);
    // Glossy anime hair highlight arc
    el("path", {
      d: "M-32,-180 Q4,-190 36,-178",
      fill: "none", stroke: "#FCE7F3", "stroke-width": 4.5, "stroke-linecap": "round", opacity: 0.85
    }, headG);

    // Layer 3: Smug Half-Lidded Anime Eyes + Indoor Sunglasses (pushed down in 0:00-0:08) + Raised Brows + Smirk
    const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
    const eyeY = -117;
    [-16, 26].forEach((ex, idx) => {
      const ew = idx === 0 ? 15 : 13.5;
      const eyeG = el("g", {
        transform: `translate(${ex},${eyeY}) scale(1,${blinkScale}) translate(${-ex},${-eyeY})`
      }, headG);
      el("ellipse", {cx: ex, cy: eyeY, rx: ew, ry: 14, fill: "#FFFFFF", stroke: "#1E1B2E", "stroke-width": 2.5}, eyeG);
      if (blankStare) {
        el("circle", {cx: ex + 2, cy: eyeY + 1, r: 4, fill: "#0F766E"}, eyeG);
      } else {
        el("circle", {cx: ex + 2, cy: eyeY + 2, r: 9, fill: "#14B8A6"}, eyeG);
        el("circle", {cx: ex + 2, cy: eyeY + 2.5, r: 4.5, fill: "#0F172A"}, eyeG);
        el("circle", {cx: ex - 2, cy: eyeY - 2, r: 3.2, fill: "#FFFFFF"}, eyeG);
        // Smug half-lid upper eyelid
        el("path", {
          d: `M${ex - ew - 1},${eyeY - 14} L${ex + ew + 1},${eyeY - 14} L${ex + ew + 1},${eyeY - 3} Q${ex},${eyeY - 6} ${ex - ew - 1},${eyeY - 2} Z`,
          fill: "#FFE8DA"
        }, eyeG);
      }
      // Crisp red eyeliner wing (Zero Two signature)
      el("path", {
        d: `M${ex - ew},${eyeY - 3} Q${ex},${eyeY - 8} ${ex + ew + 5},${eyeY - 6}`,
        fill: "none", stroke: "#E11D48", "stroke-width": 3.8, "stroke-linecap": "round"
      }, eyeG);
    });

    // Sunglasses (shifted down by +15px in 0:00-0:08 so eyes & smug half-lids peek over!)
    const sgOffsetY = pushedDown ? 15 : 0;
    const sgG = el("g", {transform: `translate(0, ${sgOffsetY})`}, headG);
    el("line", {x1: -44, y1: -120, x2: -34, y2: -120, stroke: "#0F172A", "stroke-width": 5}, sgG);
    el("line", {x1: 3, y1: -120, x2: 14, y2: -120, stroke: "#0F172A", "stroke-width": 6}, sgG);
    el("rect", {x: -36, y: -132, width: 41, height: 24, rx: 7, fill: "#0B0F19", stroke: "#EC4899", "stroke-width": 2.5}, sgG);
    el("rect", {x: 12, y: -132, width: 37, height: 24, rx: 7, fill: "#0B0F19", stroke: "#EC4899", "stroke-width": 2.5}, sgG);
    el("line", {x1: -28, y1: -127, x2: -14, y2: -114, stroke: "#38BDF8", "stroke-width": 3, "stroke-linecap": "round", opacity: 0.8}, sgG);
    el("line", {x1: 20, y1: -127, x2: 33, y2: -114, stroke: "#F472B6", "stroke-width": 3, "stroke-linecap": "round", opacity: 0.8}, sgG);

    // Raised smug eyebrows clearly above sunglasses
    el("path", {d: "M-30,-143 Q-15,-152 0,-143", fill: "none", stroke: "#9D174D", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);
    el("path", {d: "M15,-147 Q30,-158 43,-145", fill: "none", stroke: "#9D174D", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);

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

  // 2. HIRO (Senior Dev): softened layered anime tufts, posture slump (chin-to-chest fatigue) on tired beats,
  //    micro-tremor / eye-twitch on Rust & failing CI reveals, subtle cyan/blue rim lighting on grey hoodie edges,
  //    steaming "LGTM?" mug, facing slightly left.
  hiro: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const t = opts.t || 0;
    const talkBob = (opts.mouthState > 0) ? -2 : 0;
    const slump = Boolean(opts.slump);
    const microTremor = Boolean(opts.microTremor || opts.eyeTwitch);
    const tremorX = microTremor ? Math.sin(t * 78) * 1.8 : 0;
    const tremorY = microTremor ? Math.cos(t * 64) * 1.2 : 0;

    // Layer 1: Grey Hoodie Body with Subtle Cyan/Blue Rim Lighting
    const shoulderY = slump ? 12 : 0;
    el("path", {
      d: `M-106,265 Q-110,${58 + shoulderY} -68,${-12 + shoulderY} L68,${-12 + shoulderY} Q110,${58 + shoulderY} 106,265 Z`,
      fill: "#475569",
      stroke: "#0F172A",
      "stroke-width": 4
    }, g);
    // Subtle cyan/blue rim lighting on grey hoodie edges to separate from dark BG
    el("path", {
      d: `M-105,260 Q-109,${58 + shoulderY} -68,${-12 + shoulderY} L-52,${-12 + shoulderY} Q-88,${58 + shoulderY} -86,260 Z`,
      fill: "#38BDF8",
      opacity: 0.28
    }, g);
    el("path", {
      d: `M-105,262 Q-109,${58 + shoulderY} -68,${-12 + shoulderY} L68,${-12 + shoulderY} Q109,${58 + shoulderY} 105,262`,
      fill: "none",
      stroke: "#38BDF8",
      "stroke-width": 2.8,
      opacity: 0.55
    }, g);
    el("path", {
      d: `M68,${-12 + shoulderY} Q108,${58 + shoulderY} 104,265 L86,265 Q88,${58 + shoulderY} 54,${-12 + shoulderY} Z`,
      fill: "#0EA5E9",
      opacity: 0.16
    }, g);
    // Hoodie hood collar & drawstrings
    el("path", {
      d: `M-58,${-16 + shoulderY} Q0,${24 + shoulderY} 58,${-16 + shoulderY} Q30,${-38 + shoulderY} -30,${-38 + shoulderY} Z`,
      fill: "#334155",
      stroke: "#1E293B",
      "stroke-width": 3
    }, g);
    el("line", {x1: -18, y1: 6 + shoulderY, x2: -22, y2: 74 + shoulderY, stroke: "#CBD5E1", "stroke-width": 4.5, "stroke-linecap": "round"}, g);
    el("line", {x1: 18, y1: 6 + shoulderY, x2: 20, y2: 68 + shoulderY, stroke: "#CBD5E1", "stroke-width": 4.5, "stroke-linecap": "round"}, g);

    // Layer 2: Head Group (Facing slightly left, with chin-to-chest slump on tired beats + micro-tremor)
    const slumpY = slump ? 18 : 0;
    const slumpTilt = slump ? -5.5 : 0;
    const headG = el("g", {
      transform: `translate(${tremorX.toFixed(2)},${(-68 + slumpY + tremorY).toFixed(2)}) rotate(${(opts.headTilt || 0) + slumpTilt}) translate(0,${68 + talkBob})`
    }, g);

    // Neck (tucked in when slumped)
    if (!slump) {
      el("rect", {x: -20, y: -64, width: 40, height: 48, rx: 12, fill: "#F3D2BE"}, headG);
    }

    // Anime Head (shifted slightly left)
    el("path", {
      d: "M-58,-146 Q-58,-192 -2,-192 Q54,-192 52,-152 Q50,-74 18,-56 Q-10,-46 -42,-66 Q-58,-86 -58,-146 Z",
      fill: "#FDE2D2",
      stroke: "#0F172A",
      "stroke-width": 3.5
    }, headG);

    // Softened Layered Anime Hair Tufts (dark blue-black)
    el("path", {
      d: "M-64,-138 Q-68,-182 -44,-198 Q-24,-208 0,-206 Q28,-208 48,-194 Q66,-176 62,-136 Q52,-158 38,-142 Q26,-166 12,-140 Q0,-168 -14,-138 Q-28,-166 -42,-138 Q-54,-154 -64,-138 Z",
      fill: "#0F172A",
      stroke: "#020617",
      "stroke-width": 2.5,
      "stroke-linejoin": "round"
    }, headG);
    // Soft curved anime crown tufts (replacing rigid triangles)
    el("path", {
      d: "M-46,-184 Q-58,-204 -36,-198 Q-22,-216 -6,-198 Q10,-214 24,-198 Q44,-206 44,-184 Z",
      fill: "#0F172A"
    }, headG);
    // Subtle cyan/slate hair sheen
    el("path", {
      d: "M-32,-178 Q0,-188 32,-176",
      fill: "none", stroke: "#38BDF8", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.42
    }, headG);

    // Layer 3: Tired Teal Eyes + Dark Circles + Eye Twitch / Micro-Tremor + Deadpan Mouth
    const blinkScale = opts.blink !== undefined ? opts.blink : 1.0;
    const twitchOffset = opts.eyeTwitch ? Math.sin(t * 62) * 3.5 : 0;

    [-28, 14].forEach((ex, idx) => {
      const ew = idx === 0 ? 13.5 : 15;
      const ey = -114 + (idx === 0 ? twitchOffset : 0);
      // Dark under-eye circles
      el("path", {
        d: `M${ex - ew + 2},${ey + 14} Q${ex},${ey + 24} ${ex + ew - 2},${ey + 14}`,
        fill: "none", stroke: "#475569", "stroke-width": 4, "stroke-linecap": "round", opacity: 0.78
      }, headG);

      const eyeG = el("g", {
        transform: `translate(${ex},${ey}) scale(1,${blinkScale}) translate(${-ex},${-ey})`
      }, headG);
      el("ellipse", {cx: ex, cy: ey, rx: ew, ry: 13, fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 2.5}, eyeG);
      const pupilJit = microTremor ? Math.sin(t * 88) * 1.4 : 0;
      el("circle", {cx: ex - 2 + pupilJit, cy: ey + 1, r: 8.5, fill: "#0D9488"}, eyeG);
      el("circle", {cx: ex - 2 + pupilJit, cy: ey + 1, r: 4, fill: "#0F172A"}, eyeG);
      el("circle", {cx: ex - 5, cy: ey - 3, r: 2.5, fill: "#FFFFFF"}, eyeG);
      // Heavy deadpan upper eyelid
      el("rect", {x: ex - ew - 1, y: ey - 15, width: ew * 2 + 2, height: 11, fill: "#FDE2D2"}, eyeG);
      el("line", {x1: ex - ew, y1: ey - 4, x2: ex + ew, y2: ey - 4, stroke: "#0F172A", "stroke-width": 3.5}, eyeG);
    });

    // Anime stress cross-vein on forehead during eye-twitch / micro-tremor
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
      x: -4, y: 10,
      fill: "#0F172A",
      "font-family": "Consolas, Arial, sans-serif",
      "font-weight": "900",
      "font-size": "20",
      "text-anchor": "middle"
    }, mugG);
    mugTxt.textContent = "LGTM?";
    el("circle", {cx: 42, cy: 18, r: 19, fill: "#FDE2D2", stroke: "#0F172A", "stroke-width": 3}, mugG);

    return g;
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
