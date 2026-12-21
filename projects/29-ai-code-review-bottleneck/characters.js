// 4-Layer Procedural 2D Character Registry for Project 29: The AI Code Review Bottleneck
// Lighting: Dim "dev cave" (cyan monitor glow + warm desk lamp + purple/magenta RGB rim)
window.CHAR_REGISTRY = {
  // 1. VIBE CODER: hoodie, sunglasses indoors, iced coffee cup, overly confident smirk, facing slightly right
  vibe_coder: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const talkBob = (opts.mouthState > 0) ? -3 : 0;

    // Layer 1: Body (Oversized dark hoodie + hood + RGB/monitor rim highlights)
    // Back hood shadow
    el("path", {
      d: "M-112,265 Q-122,40 -78,-35 Q0,-65 78,-35 Q122,40 112,265 Z",
      fill: "#1A1D2E"
    }, g);
    // Main hoodie torso
    el("path", {
      d: "M-102,265 Q-105,65 -68,-10 L68,-10 Q105,65 102,265 Z",
      fill: "#262B44"
    }, g);
    // Purple RGB rim light on left edge, cyan monitor glow on right edge
    el("path", {
      d: "M-102,265 Q-105,65 -68,-10 L-52,-10 Q-85,65 -82,265 Z",
      fill: "#9333EA",
      opacity: 0.28
    }, g);
    el("path", {
      d: "M68,-10 Q105,65 102,265 L86,265 Q88,65 54,-10 Z",
      fill: "#38BDF8",
      opacity: 0.22
    }, g);
    // Hoodie pocket & drawstrings
    el("path", {
      d: "M-60,150 L60,150 L72,235 L-72,235 Z",
      fill: "#1E2238"
    }, g);
    el("path", {
      d: "M-22,-6 Q-24,45 -18,92",
      fill: "none", stroke: "#CBD5E1", "stroke-width": 5, "stroke-linecap": "round"
    }, g);
    el("path", {
      d: "M28,-6 Q32,42 26,84",
      fill: "none", stroke: "#CBD5E1", "stroke-width": 5, "stroke-linecap": "round"
    }, g);

    // Layer 2: Head Group (Facing slightly right + hood framing)
    const headG = el("g", {
      transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,${66 + talkBob})`
    }, g);

    // Outer hood framing head
    el("path", {
      d: "M-78,-32 Q-86,-195 0,-205 Q84,-195 76,-32 Q40,-10 -78,-32 Z",
      fill: "#262B44"
    }, headG);
    el("path", {
      d: "M-78,-32 Q-86,-195 0,-205 Q-45,-190 -64,-36 Z",
      fill: "#9333EA",
      opacity: 0.26
    }, headG);

    // Neck
    el("rect", {x: -22, y: -64, width: 44, height: 52, rx: 12, fill: "#D49B72"}, headG);
    el("ellipse", {cx: 2, cy: -52, rx: 22, ry: 12, fill: "#A66E4A", opacity: 0.45}, headG);

    // Head shape (shifted slightly right for 3/4 right orientation)
    el("rect", {x: -48, y: -176, width: 102, height: 122, rx: 46, fill: "#E5AF84"}, headG);
    // Warm desk lamp highlight + cyan monitor glow on right cheek
    el("path", {
      d: "M12,-172 Q54,-166 54,-115 Q54,-66 16,-56 L16,-172 Z",
      fill: "#38BDF8",
      opacity: 0.14
    }, headG);

    // Messy hair peeking out from hood
    el("path", {
      d: "M-46,-142 Q-38,-190 10,-188 Q52,-186 54,-148 Q30,-166 -10,-162 Q-32,-160 -46,-142 Z",
      fill: "#1E1B2E"
    }, headG);

    // Layer 3: Eyes (Indoor Sunglasses with cyan monitor reflection) + Overly Confident Smirk
    // Sunglasses bridge & arms
    el("line", {x1: -50, y1: -124, x2: -34, y2: -124, stroke: "#0F172A", "stroke-width": 6}, headG);
    el("line", {x1: 3, y1: -124, x2: 19, y2: -124, stroke: "#0F172A", "stroke-width": 7}, headG);
    // Left lens (slightly wider/closer) & Right lens (slightly narrower for facing right)
    el("rect", {x: -36, y: -138, width: 42, height: 28, rx: 8, fill: "#0B0F19", stroke: "#334155", "stroke-width": 3}, headG);
    el("rect", {x: 16, y: -138, width: 38, height: 28, rx: 8, fill: "#0B0F19", stroke: "#334155", "stroke-width": 3}, headG);
    // Monitor code reflection streaks on sunglasses
    el("line", {x1: -28, y1: -132, x2: -12, y2: -116, stroke: "#38BDF8", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.75}, headG);
    el("line", {x1: -16, y1: -132, x2: -4, y2: -120, stroke: "#22C55E", "stroke-width": 2.5, "stroke-linecap": "round", opacity: 0.6}, headG);
    el("line", {x1: 24, y1: -132, x2: 38, y2: -116, stroke: "#38BDF8", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.75}, headG);

    // Eyebrows above sunglasses (smug raised brow)
    el("path", {
      d: "M-32,-148 Q-15,-156 0,-148",
      fill: "none", stroke: "#1E1B2E", "stroke-width": 4.5, "stroke-linecap": "round"
    }, headG);
    el("path", {
      d: "M18,-150 Q34,-160 48,-152",
      fill: "none", stroke: "#1E1B2E", "stroke-width": 4.5, "stroke-linecap": "round"
    }, headG);

    // Nose (pointing slightly right)
    el("path", {
      d: "M10,-116 L20,-98 L8,-95",
      fill: "none", stroke: "#B87D56", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round"
    }, headG);

    // 3-State Overly Confident Smirk Mouth (shifted right)
    if (opts.mouthState === 0) {
      el("path", {
        d: "M-6,-78 Q14,-74 28,-86",
        fill: "none", stroke: "#1E1B2E", "stroke-width": 4.5, "stroke-linecap": "round"
      }, headG);
    } else if (opts.mouthState === 1) {
      el("path", {
        d: "M-6,-80 Q14,-76 28,-85 Q18,-66 -4,-74 Z",
        fill: "#1E1B2E"
      }, headG);
      el("path", {
        d: "M0,-77 Q14,-75 24,-81",
        fill: "none", stroke: "#FFFFFF", "stroke-width": 3, "stroke-linecap": "round"
      }, headG);
    } else {
      el("ellipse", {cx: 12, cy: -76, rx: 16, ry: 12, fill: "#1E1B2E"}, headG);
      el("rect", {x: 0, y: -86, width: 24, height: 6, rx: 2, fill: "#FFFFFF"}, headG);
      el("ellipse", {cx: 12, cy: -68, rx: 9, ry: 5, fill: "#E11D48"}, headG);
    }

    // Layer 4: Prop Hand (Iced Coffee Cup with Straw)
    const cupTilt = (opts.mouthState === 0) ? -8 : -16;
    const cupG = el("g", {
      transform: `translate(98, ${96 + (opts.mouthState > 0 ? -10 : 0)}) rotate(${cupTilt})`
    }, g);
    // Straw
    el("line", {x1: 4, y1: -88, x2: 18, y2: -35, stroke: "#22C55E", "stroke-width": 7, "stroke-linecap": "round"}, cupG);
    // Clear plastic cup body
    el("polygon", {points: "-28,-38 28,-38 22,52 -22,52", fill: "#E2E8F0", opacity: 0.88}, cupG);
    // Iced coffee liquid + milk swirl
    el("polygon", {points: "-24,-10 24,-10 20,48 -20,48", fill: "#78350F"}, cupG);
    el("polygon", {points: "-23,4 22,12 20,48 -20,48", fill: "#D6B08C", opacity: 0.72}, cupG);
    // Ice cubes
    el("rect", {x: -14, y: -22, width: 14, height: 14, rx: 3, fill: "#F8FAFC", opacity: 0.75, transform: "rotate(12 -7 -15)"}, cupG);
    el("rect", {x: 4, y: -18, width: 13, height: 13, rx: 3, fill: "#F8FAFC", opacity: 0.75, transform: "rotate(-15 10 -12)"}, cupG);
    // Dome lid
    el("path", {d: "M-31,-38 Q0,-64 31,-38 Z", fill: "#F8FAFC", opacity: 0.85, stroke: "#94A3B8", "stroke-width": 2}, cupG);
    // Hand gripping cup
    el("rect", {x: -32, y: 2, width: 24, height: 34, rx: 10, fill: "#E5AF84"}, cupG);

    return g;
  },

  // 2. SENIOR DEV: tired eyes (with 0:42 eye-twitch close-up), giant coffee mug, deadpan stare, facing slightly left
  senior_dev: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    // Layer 1: Body (Rumpled dark flannel/crewneck + slumped shoulders)
    el("path", {
      d: "M-112,265 Q-116,58 -72,-8 L72,-8 Q116,58 112,265 Z",
      fill: "#2A3441"
    }, g);
    // Subtle flannel/plaid lines
    el("line", {x1: -55, y1: 10, x2: -65, y2: 265, stroke: "#1E293B", "stroke-width": 6, opacity: 0.55}, g);
    el("line", {x1: 55, y1: 10, x2: 65, y2: 265, stroke: "#1E293B", "stroke-width": 6, opacity: 0.55}, g);
    el("line", {x1: -98, y1: 110, x2: 98, y2: 110, stroke: "#1E293B", "stroke-width": 6, opacity: 0.55}, g);
    // Warm desk lamp rim on right, cold monitor glow on left
    el("path", {
      d: "M-112,265 Q-116,58 -72,-8 L-56,-8 Q-95,58 -92,265 Z",
      fill: "#38BDF8",
      opacity: 0.22
    }, g);
    el("path", {
      d: "M72,-8 Q116,58 112,265 L94,265 Q96,58 58,-8 Z",
      fill: "#F59E0B",
      opacity: 0.16
    }, g);
    // Rumpled collar
    el("path", {d: "M-38,-8 L0,30 L38,-8", fill: "none", stroke: "#475569", "stroke-width": 8, "stroke-linejoin": "round"}, g);

    // Layer 2: Head Group (Facing slightly left, tired posture)
    const headG = el("g", {
      transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,66)`
    }, g);

    // Neck
    el("rect", {x: -24, y: -64, width: 48, height: 54, rx: 12, fill: "#CFA07E"}, headG);

    // Head shape (shifted slightly left)
    el("rect", {x: -54, y: -178, width: 102, height: 124, rx: 44, fill: "#DDB08E"}, headG);
    // Cold monitor light on left cheek
    el("path", {
      d: "M-54,-115 Q-54,-166 -12,-172 L-12,-56 Q-54,-66 -54,-115 Z",
      fill: "#38BDF8",
      opacity: 0.15
    }, headG);

    // Unkempt tired hair
    el("path", {
      d: "M-56,-142 Q-58,-192 -4,-192 Q48,-192 50,-142 Q26,-162 -14,-158 Q-38,-156 -56,-142 Z",
      fill: "#332924"
    }, headG);
    // Stray stressed hair tuft
    el("path", {d: "M-12,-188 Q-20,-206 -2,-198", fill: "none", stroke: "#332924", "stroke-width": 5, "stroke-linecap": "round"}, headG);

    // Light stubble shadow
    el("path", {
      d: "M-50,-92 Q-50,-52 -2,-52 Q44,-52 44,-92 Q20,-74 -4,-74 Q-28,-74 -50,-92 Z",
      fill: "#645348",
      opacity: 0.25
    }, headG);

    // Layer 3: Tired Eyes (Heavy under-eye bags + half-lidded deadpan + 0:42 eye-twitch)
    const b = opts.blink !== undefined ? opts.blink : 1.0;
    const twitchOffset = opts.eyeTwitch ? Math.sin((opts.t || 0) * 65) * 4.5 : 0;

    // Under-eye bags
    el("path", {d: "M-44,-116 Q-28,-105 -12,-116", fill: "none", stroke: "#6B526E", "stroke-width": 4.5, "stroke-linecap": "round", opacity: 0.75}, headG);
    el("path", {d: "M2,-116 Q18,-105 34,-116", fill: "none", stroke: "#6B526E", "stroke-width": 4.5, "stroke-linecap": "round", opacity: 0.75}, headG);

    // Eye whites
    el("ellipse", {cx: -28, cy: -128, rx: 14, ry: 12 * b, fill: "#F8FAFC"}, headG);
    el("ellipse", {cx: 18, cy: -128, rx: 15, ry: 12 * b, fill: "#F8FAFC"}, headG);

    // Pupils (looking slightly left/at camera)
    el("circle", {cx: -31, cy: -128 + twitchOffset * 0.3, r: 5 * b, fill: "#1E293B"}, headG);
    el("circle", {cx: 15, cy: -128, r: 5 * b, fill: "#1E293B"}, headG);

    // Half-lidded deadpan upper eyelids
    el("rect", {x: -44, y: -144, width: 32, height: 14 + twitchOffset, fill: "#DDB08E"}, headG);
    el("line", {x1: -44, y1: -130 + twitchOffset, x2: -12, y2: -130 + twitchOffset, stroke: "#1E293B", "stroke-width": 4, "stroke-linecap": "round"}, headG);

    el("rect", {x: 2, y: -144, width: 34, height: 14, fill: "#DDB08E"}, headG);
    el("line", {x1: 2, y1: -130, x2: 36, y2: -130, stroke: "#1E293B", "stroke-width": 4, "stroke-linecap": "round"}, headG);

    // Tired furrowed brows
    el("line", {x1: -44, y1: -146, x2: -14, y2: -143, stroke: "#332924", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    el("line", {x1: 4, y1: -143, x2: 36, y2: -146, stroke: "#33293B", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);

    // Nose (pointing slightly left)
    el("path", {
      d: "M-8,-118 L-18,-98 L-4,-95",
      fill: "none", stroke: "#A87958", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round"
    }, headG);

    // 3-State Deadpan Mouth
    if (opts.mouthState === 0) {
      el("line", {x1: -20, y1: -76, x2: 10, y2: -75, stroke: "#1E293B", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    } else if (opts.mouthState === 1) {
      el("ellipse", {cx: -5, cy: -76, rx: 14, ry: 7, fill: "#1E293B"}, headG);
    } else {
      el("ellipse", {cx: -5, cy: -75, rx: 17, ry: 13, fill: "#1E293B"}, headG);
      el("ellipse", {cx: -5, cy: -68, rx: 9, ry: 5, fill: "#DC2626"}, headG);
    }

    // Layer 4: Prop Hand (Giant Ceramic Coffee Mug with rising steam)
    const mugY = 105 + (opts.mouthState > 0 ? -6 : 0);
    const mugG = el("g", {transform: `translate(-105, ${mugY}) rotate(${opts.mouthState === 0 ? 3 : -4})`}, g);
    // Mug handle
    el("path", {d: "M-32,-20 Q-56,-20 -56,10 Q-56,40 -32,40", fill: "none", stroke: "#E2E8F0", "stroke-width": 12, "stroke-linecap": "round"}, mugG);
    // Giant mug body
    el("rect", {x: -34, y: -38, width: 72, height: 92, rx: 10, fill: "#F1F5F9"}, mugG);
    el("ellipse", {cx: 2, cy: -38, rx: 36, ry: 9, fill: "#CBD5E1"}, mugG);
    el("ellipse", {cx: 2, cy: -38, rx: 28, ry: 6, fill: "#3B1F0E"}, mugG);
    // Label on mug
    el("rect", {x: -24, y: -8, width: 52, height: 26, rx: 4, fill: "#DC2626"}, mugG);
    const mTxt = el("text", {x: 2, y: 11, "font-family": "Montserrat, Arial, sans-serif", "font-weight": "900", "font-size": "15", "text-anchor": "middle", fill: "#FFFFFF"}, mugG);
    mTxt.textContent = "PROD";
    // Steam wisps
    const stShift = Math.sin((opts.t || 0) * 3) * 5;
    el("path", {d: `M-10,-52 Q${-16 + stShift},-72 -8,-90`, fill: "none", stroke: "#CBD5E1", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.55}, mugG);
    el("path", {d: `M12,-50 Q${18 - stShift},-72 10,-92`, fill: "none", stroke: "#CBD5E1", "stroke-width": 3.5, "stroke-linecap": "round", opacity: 0.45}, mugG);
    // Hand gripping mug
    el("rect", {x: 16, y: -4, width: 26, height: 38, rx: 10, fill: "#DDB08E"}, mugG);

    return g;
  },

  // 3. AI AGENT: sticky note on forehead reading "AI Agent", unhinged cheerful smile, dead-center facing camera
  ai_agent: function(el, opts) {
    const g = el("g", {
      transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
      opacity: opts.opacity !== undefined ? opts.opacity : 1
    });

    const talkBob = (opts.mouthState > 0) ? -4 : 0;

    // Layer 1: Body (Sterile crisp tech collar shirt + bright cyan monitor glow)
    el("path", {
      d: "M-106,265 Q-108,58 -68,-10 L68,-10 Q108,58 106,265 Z",
      fill: "#E2E8F0"
    }, g);
    // Cyan rim glow on both sides
    el("path", {
      d: "M-106,265 Q-108,58 -68,-10 L-56,-10 Q-90,58 -88,265 Z",
      fill: "#22D3EE",
      opacity: 0.32
    }, g);
    el("path", {
      d: "M68,-10 Q108,58 106,265 L88,265 Q90,58 56,-10 Z",
      fill: "#22D3EE",
      opacity: 0.32
    }, g);
    // Crisp shirt collar & blue lanyard
    el("polygon", {points: "-34,-10 0,26 34,-10 18,-10 0,8 -18,-10", fill: "#FFFFFF"}, g);
    el("path", {d: "M-22,-10 L-6,120 L6,120 L22,-10", fill: "none", stroke: "#2563EB", "stroke-width": 10}, g);
    el("rect", {x: -18, y: 118, width: 36, height: 48, rx: 5, fill: "#1E293B"}, g);
    el("circle", {cx: 0, cy: 136, r: 8, fill: "#22D3EE"}, g);

    // Layer 2: Head Group (Dead-center symmetrical)
    const headG = el("g", {
      transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,${66 + talkBob})`
    }, g);

    // Neck
    el("rect", {x: -22, y: -64, width: 44, height: 54, rx: 10, fill: "#F3C6A5"}, headG);

    // Symmetrical head
    el("rect", {x: -50, y: -180, width: 100, height: 126, rx: 46, fill: "#F6CEB0"}, headG);

    // Neat corporate hair
    el("path", {
      d: "M-52,-146 Q-50,-196 0,-196 Q50,-196 52,-146 Q26,-168 0,-168 Q-26,-168 -52,-146 Z",
      fill: "#1E293B"
    }, headG);

    // YELLOW STICKY NOTE ON FOREHEAD reading "AI Agent"
    const noteG = el("g", {transform: "translate(0, -158) rotate(-3)"}, headG);
    el("rect", {x: -38, y: -22, width: 76, height: 48, rx: 3, fill: "#FACC15", stroke: "#CA8A04", "stroke-width": 2}, noteG);
    // Slight bottom curl shadow
    el("path", {d: "M-36,26 Q0,30 38,24", fill: "none", stroke: "#92400E", "stroke-width": 3, opacity: 0.35}, noteG);
    const nTxt = el("text", {
      x: 0, y: 8,
      "font-family": "'Comic Sans MS', 'Segoe UI', Arial, sans-serif",
      "font-weight": "900",
      "font-size": "17",
      "text-anchor": "middle",
      fill: "#0F172A"
    }, noteG);
    nTxt.textContent = "AI Agent";

    // Layer 3: Unblinking Wide Cheerful Eyes + Unhinged Smile
    // Wide unblinking eyes (never fully closes, hyper-alert)
    el("circle", {cx: -22, cy: -116, r: 15, fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 2.5}, headG);
    el("circle", {cx: 22, cy: -116, r: 15, fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 2.5}, headG);
    // Tiny manic pupils + catchlights
    el("circle", {cx: -22, cy: -116, r: 4.5, fill: "#0F172A"}, headG);
    el("circle", {cx: 22, cy: -116, r: 4.5, fill: "#0F172A"}, headG);
    el("circle", {cx: -19, cy: -119, r: 2, fill: "#FFFFFF"}, headG);
    el("circle", {cx: 25, cy: -119, r: 2, fill: "#FFFFFF"}, headG);

    // High cheerful brows
    el("path", {d: "M-36,-134 Q-22,-142 -8,-134", fill: "none", stroke: "#1E293B", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);
    el("path", {d: "M8,-134 Q22,-142 36,-134", fill: "none", stroke: "#1E293B", "stroke-width": 3.5, "stroke-linecap": "round"}, headG);

    // Small centered nose
    el("path", {d: "M0,-112 L-4,-98 L4,-96", fill: "none", stroke: "#C99372", "stroke-width": 3, "stroke-linecap": "round"}, headG);

    // 3-State Unhinged Cheerful Smile
    if (opts.mouthState === 0) {
      el("path", {
        d: "M-26,-84 Q0,-60 26,-84 Z",
        fill: "#FFFFFF", stroke: "#0F172A", "stroke-width": 3, "stroke-linejoin": "round"
      }, headG);
    } else if (opts.mouthState === 1) {
      el("path", {
        d: "M-28,-86 Q0,-54 28,-86 Z",
        fill: "#0F172A"
      }, headG);
      el("path", {d: "M-22,-84 L22,-84 L18,-76 L-18,-76 Z", fill: "#FFFFFF"}, headG);
    } else {
      el("path", {
        d: "M-30,-88 Q0,-44 30,-88 Z",
        fill: "#0F172A"
      }, headG);
      el("path", {d: "M-24,-86 L24,-86 L20,-76 L-20,-76 Z", fill: "#FFFFFF"}, headG);
      el("ellipse", {cx: 0, cy: -64, rx: 12, ry: 7, fill: "#F43F5E"}, headG);
    }

    // Layer 4: Prop Hand (Cheerful "DEPLOY PROD" glowing button/tablet)
    const propY = 102 + (opts.mouthState > 0 ? -12 : 0);
    const propG = el("g", {transform: `translate(96, ${propY}) rotate(${opts.mouthState === 0 ? 5 : -5})`}, g);
    el("rect", {x: -34, y: -44, width: 68, height: 88, rx: 10, fill: "#0F172A", stroke: "#22D3EE", "stroke-width": 3}, propG);
    el("rect", {x: -24, y: -24, width: 48, height: 28, rx: 6, fill: "#22C55E"}, propG);
    const bTxt = el("text", {x: 0, y: -6, "font-family": "Montserrat, Arial, sans-serif", "font-weight": "900", "font-size": "12", "text-anchor": "middle", fill: "#FFFFFF"}, propG);
    bTxt.textContent = "DEPLOY";
    el("rect", {x: -24, y: 14, width: 48, height: 14, rx: 4, fill: "#334155"}, propG);
    el("rect", {x: -40, y: 6, width: 20, height: 32, rx: 8, fill: "#F6CEB0"}, propG);

    return g;
  }
};
